"""
Invoice Management Routes
"""
import os
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from models.user import User
from models.invoice import Invoice
from models.invoice_group import InvoiceGroup
from models.invoice_item import InvoiceItem
from models.brand_mapping import BrandMapping
from models.activity_log import create_activity_log
from services.csv_parser import CSVParser
from services.grouping_service import GroupingService
from services.invoice_generator import InvoiceGenerator
from database.db import db
from utils.constants import ROLE_ADMIN
from utils.helpers import parse_date

invoice_bp = Blueprint('invoice', __name__, url_prefix='/api/invoices')

UPLOAD_FOLDER = '/tmp/uploads'

@invoice_bp.route('/manual', methods=['POST'])
# @jwt_required()  # Disabled for testing
def create_manual_invoice():
    """Create new invoice from manual JSON data"""
    print("=== CREATE MANUAL INVOICE CALLED ===")
    user_id = 1  # get_jwt_identity()  # Hardcoded for testing

    # Get client info for logging
    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent', '')[:255]
    print(f"User info: user_id={user_id}, ip={ip_address}")

    try:
        # Get JSON data
        data = request.get_json()
        print(f"Request data received: {type(data)}")
        if data:
            print(f"Data keys: {data.keys()}")
            print(f"Items count: {len(data.get('items', []))}")

        if not data or 'items' not in data:
            create_activity_log(
                action='create_manual_invoice',
                status='error',
                user_id=user_id,
                error_message='Không có dữ liệu được gửi',
                error_type='ValidationError',
                ip_address=ip_address,
                user_agent=user_agent
            )
            return jsonify({'error': 'Không có dữ liệu được gửi'}), 400

        items = data['items']
        metadata = data.get('metadata', {})

        if not items or len(items) == 0:
            return jsonify({'error': 'Không có dòng dữ liệu nào'}), 400

        # Get brand mappings
        brand_mappings = BrandMapping.query.filter_by(is_active=True).all()

        # Group items
        grouping = GroupingService(items, brand_mappings)
        groups_data = grouping.prepare_groups_data()
        domains = grouping.get_all_domains()

        # Calculate totals with currency conversion
        use_api_rate = current_app.config.get('USE_REALTIME_EXCHANGE_RATE', True)
        currency_totals = grouping.calculate_total_with_conversion(use_api_rate=use_api_rate)
        total_amount = currency_totals['total_original']

        # Get metadata
        nguoi_de_xuat = items[0].get('nguoi_de_xuat', '')
        loai_dich_vu = items[0].get('loai_dich_vu', '')
        link_nghiem_thu = metadata.get('link_nghiem_thu', '')
        nghiem_thu_type = metadata.get('nghiem_thu_type', 'Nghiệm thu trước')
        payment_wallet_type = metadata.get('payment_wallet_type', 'USDT - BEP20')
        payment_address_raw = metadata.get('payment_address', 'Chưa cung cấp')
        link_bao_gia = metadata.get('link_bao_gia', '')

        # Combine payment_wallet_type and payment_address into full format
        # Format: "USDT - BEP20 - 0x48778..."
        if payment_address_raw and payment_address_raw != 'Chưa cung cấp':
            # Check if already has full format (has " - " separator)
            if ' - ' in payment_address_raw:
                payment_address = payment_address_raw
            else:
                # Single value, combine with wallet type
                payment_address = f"{payment_wallet_type} - {payment_address_raw}"
        else:
            payment_address = payment_address_raw

        # Generate invoice text
        generator = InvoiceGenerator(
            nguoi_de_xuat=nguoi_de_xuat,
            loai_dich_vu=loai_dich_vu,
            groups_data=groups_data,
            link_nghiem_thu=link_nghiem_thu,
            nghiem_thu_type=nghiem_thu_type,
            link_bao_gia=link_bao_gia,
            payment_wallet_type=payment_wallet_type,
            payment_address=payment_address,
            domains=domains,
            currency_info=currency_totals
        )
        invoice_text = generator.generate()

        # Create invoice
        invoice = Invoice(
            user_id=user_id,
            nguoi_de_xuat=nguoi_de_xuat,
            loai_dich_vu=loai_dich_vu,
            link_nghiem_thu=link_nghiem_thu,
            nghiem_thu_type=nghiem_thu_type,
            link_bao_gia=link_bao_gia,
            payment_wallet_type=payment_wallet_type,
            payment_address=payment_address,
            total_amount=total_amount,
            invoice_text=invoice_text
        )
        db.session.add(invoice)
        db.session.flush()

        # Create groups and items
        for group_data in groups_data:
            group = InvoiceGroup(
                invoice_id=invoice.id,
                classification_code=group_data['classification_code'],
                group_name=group_data['group_name'],
                textlink_count=group_data['totals']['count'],
                total_price=group_data['totals']['total_price'],
                total_discount=group_data['totals']['total_discount'],
                total_amount=group_data['totals']['total_amount'],
                discount_percentage=group_data['totals']['discount_percentage']
            )
            db.session.add(group)
            db.session.flush()

            # Create items
            for item_data in group_data['items']:
                item = InvoiceItem(
                    invoice_group_id=group.id,
                    thuong_hieu=item_data.get('thuong_hieu', ''),
                    domain=item_data.get('domain', ''),
                    site_dich_vu=item_data.get('site_dich_vu', ''),
                    muc_dich=item_data.get('muc_dich', ''),
                    ngay_len_text=parse_date(item_data.get('ngay_len_text')) if item_data.get('ngay_len_text') else None,
                    ngay_het_han=parse_date(item_data.get('ngay_het_han')) if item_data.get('ngay_het_han') else None,
                    nguyen_gia=item_data.get('nguyen_gia', 0),
                    chiet_khau=item_data.get('chiet_khau', 0),
                    thanh_tien=item_data.get('thanh_tien', 0)
                )
                db.session.add(item)

        db.session.commit()

        # Log successful invoice creation
        create_activity_log(
            action='create_manual_invoice',
            status='success',
            user_id=user_id,
            resource_type='invoice',
            resource_id=invoice.id,
            items_count=len(items),
            total_amount=total_amount,
            currency=currency_totals.get('currency', 'USDT'),
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                'nguoi_de_xuat': nguoi_de_xuat,
                'loai_dich_vu': loai_dich_vu,
                'groups_count': len(groups_data),
                'domains_count': len(domains),
                'exchange_rate': currency_totals.get('exchange_rate', 0),
                'total_vnd': currency_totals.get('total_vnd', 0),
                'total_usdt': currency_totals.get('total_usdt', 0)
            }
        )

        return jsonify({
            'message': 'Tạo invoice thành công',
            'invoice': invoice.to_dict(include_text=True)
        }), 201

    except Exception as e:
        db.session.rollback()

        # Print detailed error for debugging
        import traceback
        print(f"ERROR in create_manual_invoice: {str(e)}")
        print(traceback.format_exc())

        # Log error
        create_activity_log(
            action='create_manual_invoice',
            status='error',
            user_id=user_id,
            error_message=str(e),
            error_type=type(e).__name__,
            ip_address=ip_address,
            user_agent=user_agent
        )

        return jsonify({'error': f'Lỗi tạo invoice: {str(e)}'}), 500

@invoice_bp.route('', methods=['POST'])
# @jwt_required()  # Disabled for testing
def create_invoice():
    """Create new invoice from CSV"""
    user_id = 1  # get_jwt_identity()  # Hardcoded for testing

    # Get client info for logging
    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent', '')[:255]  # Truncate to 255 chars

    # Check if file in request
    if 'file' not in request.files:
        create_activity_log(
            action='upload_csv',
            status='error',
            user_id=user_id,
            error_message='Không có file được upload',
            error_type='ValidationError',
            ip_address=ip_address,
            user_agent=user_agent
        )
        return jsonify({'error': 'Không có file được upload'}), 400

    file = request.files['file']

    # Get form data (optional - will fallback to CSV data)
    link_nghiem_thu = request.form.get('link_nghiem_thu', '')
    nghiem_thu_type = request.form.get('nghiem_thu_type', 'Nghiệm thu trước')
    payment_wallet_type = request.form.get('payment_wallet_type', 'USDT - BEP20')
    payment_address = request.form.get('payment_address', '')

    # Save file temporarily
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    # Get file size
    file_size = os.path.getsize(filepath)
    
    try:
        # Parse CSV
        parser = CSVParser(filepath)
        if not parser.parse():
            return jsonify({'error': 'Lỗi parse CSV', 'details': parser.errors}), 400
        
        items = parser.extract_data()
        if not items:
            return jsonify({'error': 'File CSV không có dữ liệu'}), 400
        
        # Get brand mappings
        brand_mappings = BrandMapping.query.filter_by(is_active=True).all()
        
        # Group items
        grouping = GroupingService(items, brand_mappings)
        groups_data = grouping.prepare_groups_data()
        domains = grouping.get_all_domains()

        # Calculate totals with currency conversion
        # Check config to see if we should use real-time exchange rate
        use_api_rate = current_app.config.get('USE_REALTIME_EXCHANGE_RATE', True)
        currency_totals = grouping.calculate_total_with_conversion(use_api_rate=use_api_rate)
        total_amount = currency_totals['total_original']

        # Get metadata from first item
        nguoi_de_xuat = items[0].get('nguoi_de_xuat', '')
        loai_dich_vu = items[0].get('loai_dich_vu', '')

        # Get link_bao_gia from CSV (first non-empty)
        link_bao_gia = ''
        for item in items:
            if item.get('link_bao_gia'):
                link_bao_gia = item['link_bao_gia']
                break

        # Get payment info from CSV if not provided by user
        csv_payment_info = items[0].get('thong_tin_thanh_toan', '')
        if not payment_address and csv_payment_info:
            # Parse payment info from CSV
            # Format: "USDT - BEP20 - 0x48778..."
            payment_address = csv_payment_info

        # Set default payment address if still empty
        if not payment_address:
            payment_address = 'Chưa cung cấp'

        # Generate invoice text
        generator = InvoiceGenerator(
            nguoi_de_xuat=nguoi_de_xuat,
            loai_dich_vu=loai_dich_vu,
            groups_data=groups_data,
            link_nghiem_thu=link_nghiem_thu,
            nghiem_thu_type=nghiem_thu_type,
            link_bao_gia=link_bao_gia,
            payment_wallet_type=payment_wallet_type,
            payment_address=payment_address,
            domains=domains,
            currency_info=currency_totals
        )
        invoice_text = generator.generate()
        
        # Create invoice
        invoice = Invoice(
            user_id=user_id,
            nguoi_de_xuat=nguoi_de_xuat,
            loai_dich_vu=loai_dich_vu,
            link_nghiem_thu=link_nghiem_thu,
            nghiem_thu_type=nghiem_thu_type,
            link_bao_gia=link_bao_gia,
            payment_wallet_type=payment_wallet_type,
            payment_address=payment_address,
            total_amount=total_amount,
            invoice_text=invoice_text
        )
        db.session.add(invoice)
        db.session.flush()  # Get invoice.id
        
        # Create groups and items
        for group_data in groups_data:
            group = InvoiceGroup(
                invoice_id=invoice.id,
                classification_code=group_data['classification_code'],
                group_name=group_data['group_name'],
                textlink_count=group_data['totals']['count'],
                total_price=group_data['totals']['total_price'],
                total_discount=group_data['totals']['total_discount'],
                total_amount=group_data['totals']['total_amount'],
                discount_percentage=group_data['totals']['discount_percentage']
            )
            db.session.add(group)
            db.session.flush()  # Get group.id
            
            # Create items
            for item_data in group_data['items']:
                item = InvoiceItem(
                    invoice_group_id=group.id,
                    thuong_hieu=item_data.get('thuong_hieu', ''),
                    domain=item_data.get('domain', ''),
                    site_dich_vu=item_data.get('site_dich_vu', ''),
                    muc_dich=item_data.get('muc_dich', ''),
                    ngay_len_text=parse_date(item_data.get('ngay_len_text')) if item_data.get('ngay_len_text') else None,
                    ngay_het_han=parse_date(item_data.get('ngay_het_han')) if item_data.get('ngay_het_han') else None,
                    nguyen_gia=item_data.get('nguyen_gia', 0),
                    chiet_khau=item_data.get('chiet_khau', 0),
                    thanh_tien=item_data.get('thanh_tien', 0)
                )
                db.session.add(item)
        
        db.session.commit()

        # Log successful invoice creation
        create_activity_log(
            action='create_invoice',
            status='success',
            user_id=user_id,
            resource_type='invoice',
            resource_id=invoice.id,
            filename=filename,
            file_size=file_size,
            items_count=len(items),
            total_amount=total_amount,
            currency=currency_totals.get('currency', 'USDT'),
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                'nguoi_de_xuat': nguoi_de_xuat,
                'loai_dich_vu': loai_dich_vu,
                'groups_count': len(groups_data),
                'domains_count': len(domains),
                'exchange_rate': currency_totals.get('exchange_rate', 0),
                'total_vnd': currency_totals.get('total_vnd', 0),
                'total_usdt': currency_totals.get('total_usdt', 0)
            }
        )

        return jsonify({
            'message': 'Tạo invoice thành công',
            'invoice': invoice.to_dict(include_text=True)
        }), 201

    except Exception as e:
        db.session.rollback()

        # Log error
        create_activity_log(
            action='create_invoice',
            status='error',
            user_id=user_id,
            filename=filename,
            file_size=file_size,
            error_message=str(e),
            error_type=type(e).__name__,
            ip_address=ip_address,
            user_agent=user_agent
        )

        return jsonify({'error': f'Lỗi tạo invoice: {str(e)}'}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

@invoice_bp.route('', methods=['GET'])
# @jwt_required()  # Disabled for testing
def list_invoices():
    """List invoices with filter"""
    user_id = 1  # get_jwt_identity()  # Hardcoded for testing
    current_user = User.query.get(user_id)
    
    # Get query params
    filter_type = request.args.get('filter', 'all')  # 'all' or 'my'
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    
    # Build query
    query = Invoice.query
    
    if filter_type == 'my':
        query = query.filter_by(user_id=user_id)
    
    # Order by created_at desc
    query = query.order_by(Invoice.created_at.desc())
    
    # Paginate
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    invoices = [invoice.to_dict() for invoice in pagination.items]
    
    return jsonify({
        'invoices': invoices,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@invoice_bp.route('/<int:invoice_id>', methods=['GET'])
@jwt_required()
def get_invoice(invoice_id):
    """Get invoice detail"""
    invoice = Invoice.query.get(invoice_id)
    
    if not invoice:
        return jsonify({'error': 'Invoice không tồn tại'}), 404
    
    return jsonify(invoice.to_dict(include_text=True)), 200

@invoice_bp.route('/<int:invoice_id>', methods=['DELETE'])
@jwt_required()
def delete_invoice(invoice_id):
    """Delete invoice (owner or admin only)"""
    user_id = get_jwt_identity()
    current_user = User.query.get(user_id)
    
    invoice = Invoice.query.get(invoice_id)
    
    if not invoice:
        return jsonify({'error': 'Invoice không tồn tại'}), 404
    
    # Check permission
    if invoice.user_id != user_id and current_user.role != ROLE_ADMIN:
        return jsonify({'error': 'Bạn không có quyền xóa invoice này'}), 403
    
    db.session.delete(invoice)
    db.session.commit()
    
    return jsonify({'message': 'Xóa invoice thành công'}), 200