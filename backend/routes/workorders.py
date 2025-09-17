from flask import Blueprint, request, jsonify
from database import db
from models.workorders import WorkOrder
from models.users import User
from datetime import datetime

workorders_bp = Blueprint('workorders', __name__)

@workorders_bp.route('/', methods=['GET'])
def get_workorders():
    """Get all work orders with optional filtering"""
    try:
        status = request.args.get('status')
        priority = request.args.get('priority')
        assigned_to_edipi = request.args.get('assigned_to_edipi')
        location_code = request.args.get('location_code')
        
        query = WorkOrder.query
        
        if status:
            query = query.filter(WorkOrder.status == status)
        if priority:
            query = query.filter(WorkOrder.priority == priority)
        if assigned_to_edipi:
            query = query.filter(WorkOrder.assigned_to_edipi == assigned_to_edipi)
        if location_code:
            query = query.filter(WorkOrder.location_code == location_code)
        
        workorders = query.order_by(WorkOrder.scheduled_date.asc()).all()
        return jsonify([wo.to_dict() for wo in workorders])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@workorders_bp.route('/', methods=['POST'])
def create_workorder():
    """Create a new work order"""
    try:
        data = request.get_json()
        
        required_fields = ['work_order_number', 'title']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Check if work order already exists
        existing_wo = WorkOrder.query.filter_by(work_order_number=data['work_order_number']).first()
        if existing_wo:
            return jsonify({'error': 'Work order with this number already exists'}), 409
        
        # Parse dates if provided
        scheduled_date = None
        if 'scheduled_date' in data:
            scheduled_date = datetime.fromisoformat(data['scheduled_date'])
        
        workorder = WorkOrder(
            work_order_number=data['work_order_number'],
            title=data['title'],
            description=data.get('description'),
            scheduled_date=scheduled_date,
            estimated_duration_hours=data.get('estimated_duration_hours'),
            assigned_to_edipi=data.get('assigned_to_edipi'),
            supervisor_edipi=data.get('supervisor_edipi'),
            location_code=data.get('location_code'),
            status=data.get('status', 'planned'),
            priority=data.get('priority', 'medium'),
            requires_kit=data.get('requires_kit', False),
            created_by_edipi=data.get('created_by_edipi'),
            notes=data.get('notes')
        )
        
        db.session.add(workorder)
        db.session.commit()
        
        return jsonify(workorder.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@workorders_bp.route('/<string:work_order_number>', methods=['GET'])
def get_workorder(work_order_number):
    """Get a specific work order"""
    try:
        workorder = WorkOrder.query.filter_by(work_order_number=work_order_number).first()
        if not workorder:
            return jsonify({'error': 'Work order not found'}), 404
        
        return jsonify(workorder.to_dict())
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@workorders_bp.route('/<string:work_order_number>', methods=['PUT'])
def update_workorder(work_order_number):
    """Update an existing work order"""
    try:
        workorder = WorkOrder.query.filter_by(work_order_number=work_order_number).first()
        if not workorder:
            return jsonify({'error': 'Work order not found'}), 404
        
        data = request.get_json()
        
        updatable_fields = [
            'title', 'description', 'scheduled_date', 'start_date', 'completion_date',
            'estimated_duration_hours', 'assigned_to_edipi', 'supervisor_edipi',
            'location_code', 'status', 'priority', 'requires_kit', 'kit_prepared', 'notes'
        ]
        
        for field in updatable_fields:
            if field in data:
                if field in ['scheduled_date', 'start_date', 'completion_date'] and data[field]:
                    setattr(workorder, field, datetime.fromisoformat(data[field]))
                else:
                    setattr(workorder, field, data[field])
        
        db.session.commit()
        return jsonify(workorder.to_dict())
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@workorders_bp.route('/<string:work_order_number>', methods=['DELETE'])
def delete_workorder(work_order_number):
    """Delete a work order"""
    try:
        workorder = WorkOrder.query.filter_by(work_order_number=work_order_number).first()
        if not workorder:
            return jsonify({'error': 'Work order not found'}), 404

        db.session.delete(workorder)
        db.session.commit()
        return jsonify({'message': 'Work order deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@workorders_bp.route('/overdue', methods=['GET'])
def get_overdue_workorders():
    """Get overdue work orders"""
    try:
        overdue_workorders = WorkOrder.query.filter(
            WorkOrder.scheduled_date < datetime.utcnow(),
            WorkOrder.status.notin_(['completed', 'cancelled'])
        ).all()
        
        return jsonify([wo.to_dict() for wo in overdue_workorders])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@workorders_bp.route('/ready-to-start', methods=['GET'])
def get_ready_workorders():
    """Get work orders ready to start"""
    try:
        ready_workorders = [wo for wo in WorkOrder.query.all() if wo.is_ready_to_start]
        return jsonify([wo.to_dict() for wo in ready_workorders])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
