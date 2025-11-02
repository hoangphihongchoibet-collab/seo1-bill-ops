"""
Activity Log Routes - View activity logs for debugging
"""
from flask import Blueprint, request, jsonify
from models.activity_log import ActivityLog
from models.user import User
from database.db import db

activity_log_bp = Blueprint('activity_log', __name__, url_prefix='/api/activity-logs')

@activity_log_bp.route('', methods=['GET'])
# No JWT required - accessible for debugging
def list_activity_logs():
    """Get activity logs with filters"""
    # Get query params
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 50))
    action = request.args.get('action')  # Filter by action
    status = request.args.get('status')  # Filter by status
    user_id = request.args.get('user_id', type=int)  # Filter by user

    # Build query
    query = ActivityLog.query

    if action:
        query = query.filter_by(action=action)
    if status:
        query = query.filter_by(status=status)
    if user_id:
        query = query.filter_by(user_id=user_id)

    # Order by created_at desc (newest first)
    query = query.order_by(ActivityLog.created_at.desc())

    # Paginate
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    logs = [log.to_dict() for log in pagination.items]

    return jsonify({
        'logs': logs,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@activity_log_bp.route('/stats', methods=['GET'])
def get_log_stats():
    """Get statistics about activity logs"""
    from sqlalchemy import func

    # Total logs
    total_logs = ActivityLog.query.count()

    # Count by status
    status_counts = db.session.query(
        ActivityLog.status,
        func.count(ActivityLog.id)
    ).group_by(ActivityLog.status).all()

    # Count by action
    action_counts = db.session.query(
        ActivityLog.action,
        func.count(ActivityLog.id)
    ).group_by(ActivityLog.action).all()

    # Recent errors (last 24 hours)
    from datetime import datetime, timedelta
    yesterday = datetime.utcnow() - timedelta(days=1)
    recent_errors = ActivityLog.query.filter(
        ActivityLog.status == 'error',
        ActivityLog.created_at >= yesterday
    ).count()

    return jsonify({
        'total_logs': total_logs,
        'status_counts': {status: count for status, count in status_counts},
        'action_counts': {action: count for action, count in action_counts},
        'recent_errors_24h': recent_errors
    }), 200

@activity_log_bp.route('/<int:log_id>', methods=['GET'])
def get_activity_log(log_id):
    """Get single activity log detail"""
    log = ActivityLog.query.get(log_id)

    if not log:
        return jsonify({'error': 'Log không tồn tại'}), 404

    return jsonify(log.to_dict()), 200

@activity_log_bp.route('/recent-errors', methods=['GET'])
def get_recent_errors():
    """Get recent errors for quick debugging"""
    limit = int(request.args.get('limit', 10))

    errors = ActivityLog.query.filter_by(status='error')\
        .order_by(ActivityLog.created_at.desc())\
        .limit(limit)\
        .all()

    return jsonify({
        'errors': [log.to_dict() for log in errors]
    }), 200
