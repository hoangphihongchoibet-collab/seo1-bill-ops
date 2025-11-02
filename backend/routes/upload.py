"""
Upload and Validation Routes
"""
import os
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename
from services.csv_parser import CSVParser
from services.validator import CSVValidator
from services.grouping_service import GroupingService
from models.brand_mapping import BrandMapping

upload_bp = Blueprint('upload', __name__, url_prefix='/api/upload')

UPLOAD_FOLDER = '/tmp/uploads'
ALLOWED_EXTENSIONS = {'csv'}

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@upload_bp.route('/validate', methods=['POST'])
# @jwt_required()  # Disabled for testing
def upload_and_validate():
    """Upload CSV file and validate"""
    
    # Check if file in request
    if 'file' not in request.files:
        return jsonify({'error': 'Không có file được upload'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'Không có file được chọn'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Chỉ chấp nhận file CSV'}), 400
    
    # Save file
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    try:
        # Parse CSV
        parser = CSVParser(filepath)
        if not parser.parse():
            return jsonify({
                'valid': False,
                'errors': parser.errors,
                'warnings': []
            }), 400
        
        items = parser.extract_data()
        
        if not items:
            return jsonify({
                'valid': False,
                'errors': ['File CSV không có dữ liệu hợp lệ'],
                'warnings': []
            }), 400
        
        # Get brand mappings
        brand_mappings = BrandMapping.query.filter_by(is_active=True).all()
        
        # Validate
        validator = CSVValidator(items, brand_mappings)
        is_valid = validator.validate()
        
        # Get metadata
        nguoi_de_xuat_list = parser.get_unique_values(items, 'nguoi_de_xuat')
        loai_dich_vu_list = parser.get_unique_values(items, 'loai_dich_vu')
        phan_loai_brand_list = parser.get_unique_values(items, 'phan_loai_brand')
        
        # Get link báo giá (first non-empty)
        link_bao_gia = None
        for item in items:
            if item.get('link_bao_gia'):
                link_bao_gia = item['link_bao_gia']
                break
        
        # Prepare groups preview
        grouping = GroupingService(items, brand_mappings)
        groups_preview = grouping.prepare_groups_data()
        
        # Calculate totals
        total_amount = grouping.get_total_amount()
        
        # Get all domains
        domains = grouping.get_all_domains()
        
        response = {
            'valid': is_valid,
            'errors': validator.errors,
            'warnings': validator.warnings,
            'metadata': {
                'total_items': len(items),
                'nguoi_de_xuat': nguoi_de_xuat_list,
                'loai_dich_vu': loai_dich_vu_list,
                'phan_loai_brand': phan_loai_brand_list,
                'link_bao_gia': link_bao_gia,
                'total_amount': total_amount
            },
            'groups_preview': [
                {
                    'classification_code': g['classification_code'],
                    'group_name': g['group_name'],
                    'count': g['totals']['count'],
                    'total_amount': g['totals']['total_amount']
                }
                for g in groups_preview
            ],
            'domains': domains,
            'temp_file': filename  # For later use
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({
            'valid': False,
            'errors': [f'Lỗi xử lý file: {str(e)}'],
            'warnings': []
        }), 500
    finally:
        # Clean up
        if os.path.exists(filepath):
            os.remove(filepath)