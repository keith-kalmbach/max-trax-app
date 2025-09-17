from flask import Blueprint, request, jsonify
from database import db
from models.kits import Kit, KitTool
from models.tools import Tool
from models.users import User
from models.workorders import WorkOrder
from datetime import datetime

kits_bp = Blueprint('kits', __name__)

@kits_bp.route('/', methods=['GET'])
def get_kits():
    """Get all kits with optional filtering"""
    try:
        status = request.args.get('status')
        kit_type = request.args.get('kit_type')
        assigned_to_edipi = request.args.get('assigned_to_edipi')
        work_order_id = request.args.get('work_order_id')
        
        query = Kit.query
        
        if status:
            query = query.filter(Kit.status == status)
        if kit_type:
            query = query.filter(Kit.kit_type == kit_type)
        if assigned_to_edipi:
            query = query.filter(Kit.assigned_to_edipi == assigned_to_edipi)
        if work_order_id:
            query = query.filter(Kit.work_order_id == work_order_id)
        
        kits = query.order_by(Kit.created_at.desc()).all()
        return jsonify([kit.to_dict() for kit in kits])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@kits_bp.route('/', methods=['POST'])
def create_kit():
    """Create a new kit"""
    try:
        data = request.get_json()
        
        required_fields = ['kit_number', 'name', 'created_by_edipi']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Find creator user
        creator = User.query.filter_by(edipi=data['created_by_edipi']).first()
        if not creator:
            return jsonify({'error': 'Creator user not found'}), 404
        
        # Check if kit number already exists
        existing_kit = Kit.query.filter_by(kit_number=data['kit_number']).first()
        if existing_kit:
            return jsonify({'error': 'Kit with this number already exists'}), 409
        
        kit = Kit(
            kit_number=data['kit_number'],
            name=data['name'],
            description=data.get('description'),
            status=data.get('status', 'draft'),
            kit_type=data.get('kit_type', 'work_order'),
            work_order_id=data.get('work_order_id'),
            assigned_to_edipi=data.get('assigned_to_edipi'),
            created_by_id=creator.id,
            location_code=data.get('location_code'),
            storage_location=data.get('storage_location'),
            notes=data.get('notes')
        )
        
        db.session.add(kit)
        db.session.commit()
        
        return jsonify(kit.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@kits_bp.route('/<string:kit_number>', methods=['GET'])
def get_kit(kit_number):
    """Get a specific kit with its tools"""
    try:
        kit = Kit.query.filter_by(kit_number=kit_number).first()
        if not kit:
            return jsonify({'error': 'Kit not found'}), 404
        
        kit_data = kit.to_dict()
        kit_data['tools'] = [kt.to_dict() for kt in kit.kit_tools]
        
        return jsonify(kit_data)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@kits_bp.route('/<string:kit_number>', methods=['PUT'])
def update_kit(kit_number):
    """Update an existing kit"""
    try:
        kit = Kit.query.filter_by(kit_number=kit_number).first()
        if not kit:
            return jsonify({'error': 'Kit not found'}), 404

        data = request.get_json()
        updatable_fields = [
            'name', 'description', 'status', 'kit_type', 'work_order_id',
            'assigned_to_edipi', 'location_code', 'storage_location', 'notes',
            'expected_return_date', 'actual_return_date', 'prepared_date', 'checkout_date'
        ]

        for field in updatable_fields:
            if field in data:
                if field in ['expected_return_date', 'actual_return_date', 'prepared_date', 'checkout_date'] and data[field]:
                    setattr(kit, field, datetime.fromisoformat(data[field]))
                else:
                    setattr(kit, field, data[field])

        db.session.commit()
        return jsonify(kit.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@kits_bp.route('/<string:kit_number>', methods=['DELETE'])
def delete_kit(kit_number):
    """Delete a kit"""
    try:
        kit = Kit.query.filter_by(kit_number=kit_number).first()
        if not kit:
            return jsonify({'error': 'Kit not found'}), 404

        db.session.delete(kit)
        db.session.commit()
        return jsonify({'message': 'Kit deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@kits_bp.route('/<string:kit_number>/tools', methods=['POST'])
def add_tool_to_kit(kit_number):
    """Add a tool to a kit"""
    try:
        kit = Kit.query.filter_by(kit_number=kit_number).first()
        if not kit:
            return jsonify({'error': 'Kit not found'}), 404
        
        data = request.get_json()
        
        if 'tool_id' not in data:
            return jsonify({'error': 'Missing required field: tool_id'}), 400
        
        # Find tool
        tool = Tool.query.filter_by(tool_id=data['tool_id']).first()
        if not tool:
            return jsonify({'error': 'Tool not found'}), 404
        
        # Check if tool already in kit
        existing_kit_tool = KitTool.query.filter_by(kit_id=kit.id, tool_id=tool.id).first()
        if existing_kit_tool:
            return jsonify({'error': 'Tool already in kit'}), 409
        
        kit_tool = KitTool(
            kit_id=kit.id,
            tool_id=tool.id,
            quantity_required=data.get('quantity_required', 1),
            is_critical=data.get('is_critical', False),
            notes=data.get('notes'),
            status='pending'
        )
        
        db.session.add(kit_tool)
        db.session.commit()
        
        return jsonify(kit_tool.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@kits_bp.route('/<string:kit_number>/tools/<string:tool_id>', methods=['DELETE'])
def remove_tool_from_kit(kit_number, tool_id):
    """Remove a tool from a kit"""
    try:
        kit = Kit.query.filter_by(kit_number=kit_number).first()
        if not kit:
            return jsonify({'error': 'Kit not found'}), 404
        
        tool = Tool.query.filter_by(tool_id=tool_id).first()
        if not tool:
            return jsonify({'error': 'Tool not found'}), 404
        
        kit_tool = KitTool.query.filter_by(kit_id=kit.id, tool_id=tool.id).first()
        if not kit_tool:
            return jsonify({'error': 'Tool not in kit'}), 404
        
        db.session.delete(kit_tool)
        db.session.commit()
        
        return jsonify({'message': 'Tool removed from kit successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@kits_bp.route('/<string:kit_number>/prepare', methods=['POST'])
def prepare_kit(kit_number):
    """Mark kit as prepared and ready for checkout"""
    try:
        kit = Kit.query.filter_by(kit_number=kit_number).first()
        if not kit:
            return jsonify({'error': 'Kit not found'}), 404
        
        # Check if all tools are available
        if not kit.is_complete:
            missing_tools = [kt.tool.tool_id for kt in kit.missing_tools]
            expired_tools = [kt.tool.tool_id for kt in kit.expired_tools]
            
            return jsonify({
                'error': 'Kit cannot be prepared - missing or expired tools',
                'missing_tools': missing_tools,
                'expired_tools': expired_tools
            }), 409
        
        kit.status = 'ready'
        kit.prepared_date = datetime.utcnow()
        
        # Update work order if linked
        if kit.work_order_id:
            work_order = WorkOrder.query.get(kit.work_order_id)
            if work_order:
                work_order.kit_prepared = True
        
        db.session.commit()
        
        return jsonify({
            'message': 'Kit prepared successfully',
            'kit': kit.to_dict()
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@kits_bp.route('/<string:kit_number>/checkout', methods=['POST'])
def checkout_kit(kit_number):
    """Check out a kit to a user"""
    try:
        kit = Kit.query.filter_by(kit_number=kit_number).first()
        if not kit:
            return jsonify({'error': 'Kit not found'}), 404
        
        data = request.get_json()
        
        if 'user_edipi' not in data:
            return jsonify({'error': 'Missing required field: user_edipi'}), 400
        
        # Find user
        user = User.query.filter_by(edipi=data['user_edipi']).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        if kit.status != 'ready':
            return jsonify({'error': 'Kit is not ready for checkout'}), 409
        
        kit.status = 'checked_out'
        kit.assigned_to_edipi = data['user_edipi']
        kit.checkout_date = datetime.utcnow()
        
        if 'expected_return_date' in data:
            kit.expected_return_date = datetime.fromisoformat(data['expected_return_date'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Kit checked out successfully',
            'kit': kit.to_dict()
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@kits_bp.route('/ready', methods=['GET'])
def get_ready_kits():
    """Get all kits that are ready for checkout"""
    try:
        ready_kits = Kit.query.filter_by(status='ready').all()
        return jsonify([kit.to_dict() for kit in ready_kits])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
