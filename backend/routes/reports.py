"""
Reports Routes — invoice history + cost aggregation
"""
from datetime import datetime, time

from flask import Blueprint, request, jsonify
from sqlalchemy import func, or_

from database.db import db
from models.invoice import Invoice
from models.invoice_group import InvoiceGroup
from models.invoice_item import InvoiceItem

reports_bp = Blueprint('reports', __name__, url_prefix='/api/reports')


def _parse_iso_date(value, end_of_day=False):
    """Accept either 'YYYY-MM-DD' or full ISO datetime ('...Z' or '+HH:MM').
    Returns a naive UTC datetime so it can be compared against
    Invoice.created_at (which is naive UTC from datetime.utcnow)."""
    if not value:
        return None
    try:
        if 'T' in value:
            dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
            if dt.tzinfo is not None:
                dt = (dt - dt.utcoffset()).replace(tzinfo=None)
            return dt
        d = datetime.strptime(value, '%Y-%m-%d').date()
        return datetime.combine(d, time.max if end_of_day else time.min)
    except (ValueError, TypeError):
        return None


def _apply_common_filters(query, start_date, end_date, currency):
    if start_date:
        query = query.filter(Invoice.created_at >= start_date)
    if end_date:
        query = query.filter(Invoice.created_at <= end_date)
    if currency and currency.lower() != 'all':
        query = query.filter(Invoice.currency == currency.upper())
    return query


@reports_bp.route('/invoices', methods=['GET'])
def list_invoices():
    """
    Paginated invoice history.
    Query params:
      page, per_page, q, start_date, end_date, currency,
      nguoi_de_xuat, loai_dich_vu, classification_code, thuong_hieu, domain,
      sort_by (created_at|total_amount), sort_dir (asc|desc)
    """
    page = max(int(request.args.get('page', 1)), 1)
    per_page = min(max(int(request.args.get('per_page', 20)), 1), 200)

    q = (request.args.get('q') or '').strip()
    start_date = _parse_iso_date(request.args.get('start_date'))
    end_date = _parse_iso_date(request.args.get('end_date'), end_of_day=True)
    currency = request.args.get('currency')

    nguoi_de_xuat = (request.args.get('nguoi_de_xuat') or '').strip()
    loai_dich_vu = (request.args.get('loai_dich_vu') or '').strip()
    classification_code = (request.args.get('classification_code') or '').strip()
    thuong_hieu = (request.args.get('thuong_hieu') or '').strip()
    domain = (request.args.get('domain') or '').strip()
    site_dich_vu = (request.args.get('site_dich_vu') or '').strip()

    sort_by = request.args.get('sort_by', 'created_at')
    sort_dir = request.args.get('sort_dir', 'desc')

    query = Invoice.query
    query = _apply_common_filters(query, start_date, end_date, currency)

    if nguoi_de_xuat:
        query = query.filter(Invoice.nguoi_de_xuat == nguoi_de_xuat)
    if loai_dich_vu:
        query = query.filter(Invoice.loai_dich_vu == loai_dich_vu)

    # Item / group level filters require joins
    needs_item_join = any([thuong_hieu, domain, site_dich_vu, q])
    needs_group_join = bool(classification_code)

    if needs_group_join or needs_item_join:
        query = query.join(InvoiceGroup, InvoiceGroup.invoice_id == Invoice.id)

    if needs_item_join:
        query = query.join(InvoiceItem, InvoiceItem.invoice_group_id == InvoiceGroup.id)

    if classification_code:
        query = query.filter(InvoiceGroup.classification_code == classification_code)
    if thuong_hieu:
        query = query.filter(InvoiceItem.thuong_hieu == thuong_hieu)
    if domain:
        query = query.filter(InvoiceItem.domain == domain)
    if site_dich_vu:
        query = query.filter(InvoiceItem.site_dich_vu == site_dich_vu)

    if q:
        like = f'%{q}%'
        query = query.filter(or_(
            Invoice.nguoi_de_xuat.ilike(like),
            InvoiceItem.thuong_hieu.ilike(like),
            InvoiceItem.domain.ilike(like),
            InvoiceItem.site_dich_vu.ilike(like),
        ))

    if needs_group_join or needs_item_join:
        query = query.distinct()

    sort_col = Invoice.total_amount if sort_by == 'total_amount' else Invoice.created_at
    query = query.order_by(sort_col.asc() if sort_dir == 'asc' else sort_col.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'invoices': [inv.to_dict() for inv in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages,
    }), 200


@reports_bp.route('/invoices/<int:invoice_id>', methods=['GET'])
def get_invoice_detail(invoice_id):
    """Get single invoice with text + groups for preview."""
    invoice = Invoice.query.get(invoice_id)
    if not invoice:
        return jsonify({'error': 'Invoice không tồn tại'}), 404
    return jsonify(invoice.to_dict(include_text=True)), 200


@reports_bp.route('/invoices/<int:invoice_id>', methods=['DELETE'])
def delete_invoice(invoice_id):
    invoice = Invoice.query.get(invoice_id)
    if not invoice:
        return jsonify({'error': 'Invoice không tồn tại'}), 404
    db.session.delete(invoice)
    db.session.commit()
    return jsonify({'message': 'Đã xoá'}), 200


# Map group_by key → (label, join requirement, group expression, name column)
# For Invoice-level groupings we just group on Invoice columns.
# For item-level groupings we join InvoiceItem and sum item.thanh_tien
# scaled-by-currency via the parent Invoice. To keep aggregation consistent
# in original currency, we use Invoice.total_amount when grouping by invoice
# columns, and sum(InvoiceItem.thanh_tien) when grouping by item columns
# (filtered to a single currency for correctness).
_INVOICE_GROUPABLE = {
    'nguoi_de_xuat': Invoice.nguoi_de_xuat,
    'loai_dich_vu': Invoice.loai_dich_vu,
    'payment_wallet_type': Invoice.payment_wallet_type,
}
_GROUP_LEVEL = {
    'classification_code': InvoiceGroup.classification_code,
    'group_name': InvoiceGroup.group_name,
}
_ITEM_LEVEL = {
    'thuong_hieu': InvoiceItem.thuong_hieu,
    'domain': InvoiceItem.domain,
    'site_dich_vu': InvoiceItem.site_dich_vu,
    'muc_dich': InvoiceItem.muc_dich,
}


@reports_bp.route('/aggregate', methods=['GET'])
def aggregate():
    """
    Aggregate cost by a chosen dimension.
    Query params:
      group_by (required) — one of: nguoi_de_xuat, loai_dich_vu, payment_wallet_type,
                            classification_code, group_name,
                            thuong_hieu, domain, site_dich_vu, muc_dich
      currency (required) — USDT | VND | USD
      start_date, end_date — YYYY-MM-DD
      limit — max rows (default 50)
    """
    group_by = (request.args.get('group_by') or '').strip()
    currency = (request.args.get('currency') or 'USDT').upper()
    start_date = _parse_iso_date(request.args.get('start_date'))
    end_date = _parse_iso_date(request.args.get('end_date'), end_of_day=True)
    limit = min(max(int(request.args.get('limit', 50)), 1), 500)

    if not group_by:
        return jsonify({'error': 'group_by là bắt buộc'}), 400

    if group_by in _INVOICE_GROUPABLE:
        col = _INVOICE_GROUPABLE[group_by]
        q = db.session.query(
            col.label('name'),
            func.sum(Invoice.total_amount).label('total_amount'),
            func.count(func.distinct(Invoice.id)).label('invoice_count'),
        )
        q = _apply_common_filters(q, start_date, end_date, currency)
        q = q.group_by(col).order_by(func.sum(Invoice.total_amount).desc()).limit(limit)
        rows = [
            {
                'name': r.name or '(trống)',
                'total_amount': float(r.total_amount or 0),
                'invoice_count': int(r.invoice_count or 0),
                'item_count': None,
            }
            for r in q.all()
        ]

    elif group_by in _GROUP_LEVEL:
        col = _GROUP_LEVEL[group_by]
        q = db.session.query(
            col.label('name'),
            func.sum(InvoiceGroup.total_amount).label('total_amount'),
            func.count(func.distinct(Invoice.id)).label('invoice_count'),
            func.sum(InvoiceGroup.textlink_count).label('item_count'),
        ).join(Invoice, InvoiceGroup.invoice_id == Invoice.id)
        q = _apply_common_filters(q, start_date, end_date, currency)
        q = q.group_by(col).order_by(func.sum(InvoiceGroup.total_amount).desc()).limit(limit)
        rows = [
            {
                'name': r.name or '(trống)',
                'total_amount': float(r.total_amount or 0),
                'invoice_count': int(r.invoice_count or 0),
                'item_count': int(r.item_count or 0),
            }
            for r in q.all()
        ]

    elif group_by in _ITEM_LEVEL:
        col = _ITEM_LEVEL[group_by]
        q = (
            db.session.query(
                col.label('name'),
                func.sum(InvoiceItem.thanh_tien).label('total_amount'),
                func.count(func.distinct(Invoice.id)).label('invoice_count'),
                func.count(InvoiceItem.id).label('item_count'),
            )
            .join(InvoiceGroup, InvoiceItem.invoice_group_id == InvoiceGroup.id)
            .join(Invoice, InvoiceGroup.invoice_id == Invoice.id)
        )
        q = _apply_common_filters(q, start_date, end_date, currency)
        q = q.group_by(col).order_by(func.sum(InvoiceItem.thanh_tien).desc()).limit(limit)
        rows = [
            {
                'name': r.name or '(trống)',
                'total_amount': float(r.total_amount or 0),
                'invoice_count': int(r.invoice_count or 0),
                'item_count': int(r.item_count or 0),
            }
            for r in q.all()
        ]

    else:
        return jsonify({'error': f'group_by không hợp lệ: {group_by}'}), 400

    grand_total = sum(r['total_amount'] for r in rows)
    return jsonify({
        'group_by': group_by,
        'currency': currency,
        'items': rows,
        'total_amount': grand_total,
        'count': len(rows),
    }), 200


@reports_bp.route('/summary', methods=['GET'])
def summary():
    """
    Headline KPI numbers for the dashboard cards.
    Query params: currency, start_date, end_date
    """
    currency = (request.args.get('currency') or 'USDT').upper()
    start_date = _parse_iso_date(request.args.get('start_date'))
    end_date = _parse_iso_date(request.args.get('end_date'), end_of_day=True)

    q = db.session.query(
        func.count(Invoice.id).label('invoice_count'),
        func.coalesce(func.sum(Invoice.total_amount), 0).label('total_amount'),
    )
    q = _apply_common_filters(q, start_date, end_date, currency)
    row = q.one()

    # Distinct counts (people, brands, domains)
    item_q = db.session.query(
        func.count(func.distinct(Invoice.nguoi_de_xuat)).label('people_count'),
        func.count(func.distinct(InvoiceItem.thuong_hieu)).label('brand_count'),
        func.count(func.distinct(InvoiceItem.domain)).label('domain_count'),
    ).select_from(Invoice).outerjoin(InvoiceGroup, InvoiceGroup.invoice_id == Invoice.id) \
     .outerjoin(InvoiceItem, InvoiceItem.invoice_group_id == InvoiceGroup.id)
    item_q = _apply_common_filters(item_q, start_date, end_date, currency)
    item_row = item_q.one()

    return jsonify({
        'currency': currency,
        'invoice_count': int(row.invoice_count or 0),
        'total_amount': float(row.total_amount or 0),
        'people_count': int(item_row.people_count or 0),
        'brand_count': int(item_row.brand_count or 0),
        'domain_count': int(item_row.domain_count or 0),
    }), 200
