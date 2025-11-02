"""
Brand Service - Handle brand code mapping
"""
from models.brand_mapping import BrandMapping

class BrandService:
    """Service to handle brand code mappings"""

    @staticmethod
    def get_brand_code(brand_name):
        """
        Get classification code for a brand name
        Returns the code if found, otherwise returns the original brand name
        """
        if not brand_name:
            return brand_name

        # Clean brand name
        brand_name_clean = brand_name.strip().upper()

        # Query database for mapping
        mapping = BrandMapping.query.filter(
            BrandMapping.group_name == brand_name_clean,
            BrandMapping.is_active == True
        ).first()

        if mapping:
            return mapping.classification_code

        # If not found, return original name
        return brand_name

    @staticmethod
    def get_brand_name(classification_code):
        """
        Get brand name from classification code
        Returns the name if found, otherwise returns the original code
        """
        if not classification_code:
            return classification_code

        # Clean code
        code_clean = classification_code.strip().upper()

        # Query database for mapping
        mapping = BrandMapping.query.filter(
            BrandMapping.classification_code == code_clean,
            BrandMapping.is_active == True
        ).first()

        if mapping:
            return mapping.group_name

        # If not found, return original code
        return classification_code

    @staticmethod
    def get_all_mappings():
        """Get all active brand mappings"""
        mappings = BrandMapping.query.filter_by(is_active=True).all()
        return [m.to_dict() for m in mappings]

    @staticmethod
    def create_mapping(classification_code, group_name, user_id):
        """Create a new brand mapping"""
        from database.db import db

        # Check if code already exists
        existing = BrandMapping.query.filter_by(
            classification_code=classification_code
        ).first()

        if existing:
            raise ValueError(f"Classification code '{classification_code}' already exists")

        mapping = BrandMapping(
            classification_code=classification_code.upper(),
            group_name=group_name.upper(),
            is_active=True,
            created_by_user_id=user_id
        )

        db.session.add(mapping)
        db.session.commit()

        return mapping.to_dict()

    @staticmethod
    def update_mapping(mapping_id, classification_code=None, group_name=None, is_active=None):
        """Update an existing brand mapping"""
        from database.db import db

        mapping = BrandMapping.query.get(mapping_id)
        if not mapping:
            raise ValueError(f"Mapping with id {mapping_id} not found")

        if classification_code is not None:
            mapping.classification_code = classification_code.upper()
        if group_name is not None:
            mapping.group_name = group_name.upper()
        if is_active is not None:
            mapping.is_active = is_active

        db.session.commit()

        return mapping.to_dict()

# Singleton instance
_brand_service = None

def get_brand_service():
    """Get singleton instance of BrandService"""
    global _brand_service
    if _brand_service is None:
        _brand_service = BrandService()
    return _brand_service
