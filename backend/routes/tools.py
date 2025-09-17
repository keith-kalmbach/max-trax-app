from flask import Blueprint, request, jsonify
from database import db
from models.tools import Tool
from models.calibration import Calibration
from utils.qr_generator import generate_tool_qr
import qrcode
from io import BytesIO
import base64

tools_bp = Blueprint('tools', __name__)

@tools_bp.route('/', methods=['GET'])
def get_tools():
    """Get all tools with optional filtering"""
    try:
        # Query parameters for filtering
        location_code = request.args.get('location_code')
        status = request.args.get('status')
        category = request.args.get('category')
        requires_calibration = request.args.get('requires_calibration')
        
        query = Tool.query
        
        # Apply filters
        if location_code:
            query = query.filter(Tool.location_code == location_code)
        if status:
            query = query.filter(Tool.status == status)
        if category:
            query = query.filter(Tool.category == category)
        if requires_calibration is not None:
            query = query.filter(Tool.requires_calibration == (requires_calibration.lower() == 'true'))
        
        tools = query.all()
        return jsonify([tool.to_dict() for tool in tools])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/<string:tool_id>', methods=['GET'])
def get_tool(tool_id):
    """Get a specific tool by tool_id"""
    try:
        tool = Tool.query.filter_by(tool_id=tool_id).first()
        if not tool:
            return jsonify({'error': 'Tool not found'}), 404
        
        return jsonify(tool.to_dict())
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/', methods=['POST'])
def create_tool():
    """Create a new tool"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['tool_id', 'name', 'category']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate tool_id format (9 digits)
        tool_id = data['tool_id']
        if len(tool_id) != 9 or not tool_id.isdigit():
            return jsonify({'error': 'Tool ID must be exactly 9 digits'}), 400
        
        # Check if tool already exists
        existing_tool = Tool.query.filter_by(tool_id=tool_id).first()
        if existing_tool:
            return jsonify({'error': 'Tool with this ID already exists'}), 409
        
        # Extract location code from tool_id (first 4 digits)
        location_code = tool_id[:4]
        
        # Create new tool
        tool = Tool(
            tool_id=tool_id,
            name=data['name'],
            description=data.get('description'),
            category=data['category'],
            manufacturer=data.get('manufacturer'),
            model=data.get('model'),
            serial_number=data.get('serial_number'),
            location_code=location_code,
            status=data.get('status', 'available'),
            quality_control_status=data.get('quality_control_status', 'serviceable'),
            requires_calibration=data.get('requires_calibration', False),
            calibration_interval_days=data.get('calibration_interval_days'),
            condition=data.get('condition', 'good'),
            value=data.get('value')
        )
        
        db.session.add(tool)
        db.session.commit()
        
        return jsonify(tool.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/<string:tool_id>', methods=['PUT'])
def update_tool(tool_id):
    """Update an existing tool"""
    try:
        tool = Tool.query.filter_by(tool_id=tool_id).first()
        if not tool:
            return jsonify({'error': 'Tool not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        updatable_fields = [
            'name', 'description', 'category', 'manufacturer', 'model',
            'serial_number', 'status', 'quality_control_status',
            'requires_calibration', 'calibration_interval_days',
            'condition', 'value'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(tool, field, data[field])
        
        db.session.commit()
        return jsonify(tool.to_dict())
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/<string:tool_id>', methods=['DELETE'])
def delete_tool(tool_id):
    """Delete a tool"""
    try:
        tool = Tool.query.filter_by(tool_id=tool_id).first()
        if not tool:
            return jsonify({'error': 'Tool not found'}), 404
        
        # Check if tool is currently checked out
        if tool.status == 'checked_out':
            return jsonify({'error': 'Cannot delete tool that is currently checked out'}), 409
        
        db.session.delete(tool)
        db.session.commit()
        
        return jsonify({'message': 'Tool deleted successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/<string:tool_id>/qr', methods=['GET'])
def get_tool_qr(tool_id):
    """Generate QR code for a tool"""
    try:
        tool = Tool.query.filter_by(tool_id=tool_id).first()
        if not tool:
            return jsonify({'error': 'Tool not found'}), 404
        
        # Generate QR code data
        qr_data = {
            'tool_id': tool.tool_id,
            'name': tool.name,
            'location': tool.location_code,
            'type': 'tool'
        }
        
        # Create QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(str(qr_data))
        qr.make(fit=True)
        
        # Generate image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return jsonify({
            'tool_id': tool_id,
            'qr_code': f"data:image/png;base64,{img_str}",
            'qr_data': qr_data
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/search', methods=['GET'])
def search_tools():
    """Search tools by various criteria"""
    try:
        query_param = request.args.get('q', '').strip()
        
        if not query_param:
            return jsonify({'error': 'Search query required'}), 400
        
        # Search in multiple fields
        from sqlalchemy import or_
        tools = Tool.query.filter(
            or_(
                Tool.tool_id.ilike(f'%{query_param}%'),
                Tool.name.ilike(f'%{query_param}%'),
                Tool.description.ilike(f'%{query_param}%'),
                Tool.category.ilike(f'%{query_param}%'),
                Tool.manufacturer.ilike(f'%{query_param}%'),
                Tool.model.ilike(f'%{query_param}%'),
                Tool.serial_number.ilike(f'%{query_param}%')
            )
        ).all()
        
        return jsonify([tool.to_dict() for tool in tools])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/available', methods=['GET'])
def get_available_tools():
    """Get all tools that are available for checkout"""
    try:
        available_tools = Tool.query.filter_by(status='available').all()
        return jsonify([tool.to_dict() for tool in available_tools])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/available-for-kits', methods=['GET'])
def get_available_tools_for_kits():
    """Get all tools that are available and not already assigned to any kit"""
    try:
        from models.kits import KitTool
        
        # Get tools that are available for checkout
        available_tools = Tool.query.filter_by(status='available').all()
        
        # Get all tool IDs that are currently in kits
        tools_in_kits = db.session.query(KitTool.tool_id).distinct().all()
        tools_in_kits_ids = {tool_id[0] for tool_id in tools_in_kits}
        
        # Filter out tools that are already in kits
        available_for_kits = [
            tool for tool in available_tools 
            if tool.id not in tools_in_kits_ids
        ]
        
        return jsonify([tool.to_dict() for tool in available_for_kits])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/expired-calibration', methods=['GET'])
def get_expired_calibration_tools():
    """Get tools with expired calibration"""
    try:
        tools = Tool.query.filter(Tool.requires_calibration == True).all()
        expired_tools = [tool for tool in tools if tool.is_calibration_expired]
        
        return jsonify([tool.to_dict() for tool in expired_tools])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
