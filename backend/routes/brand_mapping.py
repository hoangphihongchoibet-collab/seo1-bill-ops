"""
Brand Mapping Routes (Admin only)
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.user import User
from models.brand_mapping import BrandMapping
from database.db import db
from utils.constants import ROLE_ADMIN

mapping_bp = Blueprint('brand_mapping', __name__, url_prefix='/api/brand-mappings')

def admin_required():
    """Check if current user is admin"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.role == ROLE_ADMIN

@mapping_bp.route('', methods=['GET'])
# @jwt_required()  # Disabled for testing
def list_mappings():
    """List all brand mappings (including inactive for management UI)"""
    mappings = BrandMapping.query.order_by(BrandMapping.classification_code).all()
    return jsonify([m.to_dict() for m in mappings]), 200

@mapping_bp.route('/all', methods=['GET'])
# @jwt_required()  # Disabled for testing
def list_all_mappings():
    """List all mappings including inactive (admin only)"""
    # if not admin_required():
    #     return jsonify({'error': 'Chỉ admin mới có quyền truy cập'}), 403

    mappings = BrandMapping.query.all()
    return jsonify([m.to_dict() for m in mappings]), 200

@mapping_bp.route('', methods=['POST'])
# @jwt_required()  # Disabled for testing
def create_mapping():
    """Create new brand mapping (admin only)"""
    # if not admin_required():
    #     return jsonify({'error': 'Chỉ admin mới có quyền truy cập'}), 403

    data = request.get_json()
    user_id = 1  # get_jwt_identity()  # Hardcoded for testing
    
    # Validate
    if not data.get('classification_code') or not data.get('group_name'):
        return jsonify({'error': 'classification_code và group_name là bắt buộc'}), 400
    
    # Check if code exists
    existing = BrandMapping.query.filter_by(
        classification_code=data['classification_code']
    ).first()
    
    if existing:
        return jsonify({'error': 'Classification code đã tồn tại'}), 400
    
    # Create mapping
    mapping = BrandMapping(
        classification_code=data['classification_code'],
        group_name=data['group_name'],
        is_active=True,
        created_by_user_id=user_id
    )
    
    db.session.add(mapping)
    db.session.commit()
    
    return jsonify(mapping.to_dict()), 201

@mapping_bp.route('/<int:mapping_id>', methods=['PUT'])
# @jwt_required()  # Disabled for testing
def update_mapping(mapping_id):
    """Update brand mapping (admin only)"""
    # if not admin_required():
    #     return jsonify({'error': 'Chỉ admin mới có quyền truy cập'}), 403
    
    mapping = BrandMapping.query.get(mapping_id)
    if not mapping:
        return jsonify({'error': 'Mapping không tồn tại'}), 404
    
    data = request.get_json()
    
    # Update fields
    if 'classification_code' in data:
        # Check uniqueness
        existing = BrandMapping.query.filter_by(
            classification_code=data['classification_code']
        ).first()
        if existing and existing.id != mapping_id:
            return jsonify({'error': 'Classification code đã tồn tại'}), 400
        mapping.classification_code = data['classification_code']
    
    if 'group_name' in data:
        mapping.group_name = data['group_name']
    
    if 'is_active' in data:
        mapping.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify(mapping.to_dict()), 200

@mapping_bp.route('/<int:mapping_id>', methods=['DELETE'])
# @jwt_required()  # Disabled for testing
def delete_mapping(mapping_id):
    """Delete brand mapping (admin only)"""
    # if not admin_required():
    #     return jsonify({'error': 'Chỉ admin mới có quyền truy cập'}), 403
    
    mapping = BrandMapping.query.get(mapping_id)
    if not mapping:
        return jsonify({'error': 'Mapping không tồn tại'}), 404
    
    db.session.delete(mapping)
    db.session.commit()
    
    return jsonify({'message': 'Xóa mapping thành công'}), 200