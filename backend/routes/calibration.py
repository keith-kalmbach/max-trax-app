from flask import Blueprint, request, jsonify
from database import db
from models.calibration import Calibration
from models.tools import Tool
from datetime import datetime, timedelta
import csv
from io import StringIO

calibration_bp = Blueprint('calibration', __name__)

@calibration_bp.route('/', methods=['GET'])
def get_calibrations():
    """Get all calibration records with optional filtering"""
    try:
        tool_id = request.args.get('tool_id')
        status = request.args.get('status')
        is_current = request.args.get('is_current')
        
        query = Calibration.query
        
        if tool_id:
            tool = Tool.query.filter_by(tool_id=tool_id).first()
            if tool:
                query = query.filter(Calibration.tool_id == tool.id)
        
        if status:
            query = query.filter(Calibration.status == status)
        
        if is_current is not None:
            query = query.filter(Calibration.is_current == (is_current.lower() == 'true'))
        
        calibrations = query.order_by(Calibration.calibration_date.desc()).all()
        return jsonify([cal.to_dict() for cal in calibrations])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@calibration_bp.route('/', methods=['POST'])
def create_calibration():
    """Create a new calibration record"""
    try:
        data = request.get_json()
        
        required_fields = ['tool_id', 'calibration_date', 'expiration_date']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Find tool
        tool = Tool.query.filter_by(tool_id=data['tool_id']).first()
        if not tool:
            return jsonify({'error': 'Tool not found'}), 404
        
        # Parse dates
        calibration_date = datetime.fromisoformat(data['calibration_date'])
        expiration_date = datetime.fromisoformat(data['expiration_date'])
        
        # Calculate next due date (usually same as expiration)
        next_due_date = expiration_date
        if 'next_due_date' in data:
            next_due_date = datetime.fromisoformat(data['next_due_date'])
        
        # Mark previous calibrations as not current
        if data.get('is_current', True):
            Calibration.query.filter_by(tool_id=tool.id, is_current=True).update({'is_current': False})
        
        calibration = Calibration(
            tool_id=tool.id,
            calibration_date=calibration_date,
            expiration_date=expiration_date,
            next_due_date=next_due_date,
            calibration_facility=data.get('calibration_facility'),
            certificate_number=data.get('certificate_number'),
            calibration_standard=data.get('calibration_standard', 'PMEL 00-20-14'),
            status=data.get('status', 'valid'),
            compliance_status=data.get('compliance_status', 'compliant'),
            is_current=data.get('is_current', True),
            accuracy=data.get('accuracy'),
            measurement_range=data.get('measurement_range'),
            environmental_conditions=data.get('environmental_conditions'),
            technician_edipi=data.get('technician_edipi'),
            notes=data.get('notes')
        )
        
        db.session.add(calibration)
        db.session.commit()
        
        return jsonify(calibration.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@calibration_bp.route('/<int:calibration_id>', methods=['GET'])
def get_calibration(calibration_id):
    """Get a single calibration record by ID"""
    try:
        calibration = Calibration.query.get(calibration_id)
        if not calibration:
            return jsonify({'error': 'Calibration not found'}), 404
        return jsonify(calibration.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@calibration_bp.route('/<int:calibration_id>', methods=['PUT'])
def update_calibration(calibration_id):
    """Update a calibration record"""
    try:
        calibration = Calibration.query.get(calibration_id)
        if not calibration:
            return jsonify({'error': 'Calibration not found'}), 404

        data = request.get_json()

        # Fields allowed to update
        updatable_fields = [
            'calibration_facility', 'certificate_number', 'calibration_standard',
            'status', 'compliance_status', 'is_current', 'accuracy',
            'measurement_range', 'environmental_conditions', 'technician_edipi',
            'notes'
        ]

        # Date fields that may be updated
        date_fields = ['calibration_date', 'expiration_date', 'next_due_date']

        for field in updatable_fields:
            if field in data:
                setattr(calibration, field, data[field])

        for field in date_fields:
            if field in data and data[field]:
                setattr(calibration, field, datetime.fromisoformat(data[field]))

        # If is_current set to True, mark others for the same tool as not current
        if 'is_current' in data and data['is_current'] is True:
            Calibration.query.filter(
                Calibration.tool_id == calibration.tool_id,
                Calibration.id != calibration.id,
                Calibration.is_current == True
            ).update({'is_current': False})

        db.session.commit()
        return jsonify(calibration.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@calibration_bp.route('/<int:calibration_id>', methods=['DELETE'])
def delete_calibration(calibration_id):
    """Delete a calibration record"""
    try:
        calibration = Calibration.query.get(calibration_id)
        if not calibration:
            return jsonify({'error': 'Calibration not found'}), 404

        db.session.delete(calibration)
        db.session.commit()
        return jsonify({'message': 'Calibration deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@calibration_bp.route('/import-pmel', methods=['POST'])
def import_pmel_csv():
    """Import PMEL calibration data from CSV"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read CSV data
        csv_data = file.read().decode('utf-8')
        csv_reader = csv.DictReader(StringIO(csv_data))
        
        # Expected CSV columns (flexible mapping)
        column_mapping = {
            'tool_id': ['tool_id', 'Tool_ID', 'ToolID', 'ID'],
            'calibration_date': ['calibration_date', 'Cal_Date', 'Calibration_Date'],
            'expiration_date': ['expiration_date', 'Exp_Date', 'Expiration_Date'],
            'certificate_number': ['certificate_number', 'Cert_Number', 'Certificate'],
            'calibration_facility': ['calibration_facility', 'Facility', 'PMEL'],
            'status': ['status', 'Status', 'Cal_Status'],
            'technician_edipi': ['technician_edipi', 'Technician', 'Tech_EDIPI']
        }
        
        # Map columns
        fieldnames = csv_reader.fieldnames or []
        mapped_columns = {}
        for key, possible_names in column_mapping.items():
            for name in possible_names:
                if name in fieldnames:
                    mapped_columns[key] = name
                    break
        
        imported_count = 0
        errors = []
        total_rows = 0
        
        for row_num, row in enumerate(csv_reader, start=1):
            total_rows += 1
            try:
                # Get tool_id
                if 'tool_id' not in mapped_columns:
                    errors.append(f"Row {row_num}: No tool_id column found")
                    continue
                
                tool_id = str(row[mapped_columns['tool_id']]).zfill(9)  # Ensure 9 digits
                
                # Find tool
                tool = Tool.query.filter_by(tool_id=tool_id).first()
                if not tool:
                    errors.append(f"Row {row_num}: Tool {tool_id} not found")
                    continue
                
                # Parse dates
                cal_date = datetime.strptime(row[mapped_columns['calibration_date']], '%Y-%m-%d')
                exp_date = datetime.strptime(row[mapped_columns['expiration_date']], '%Y-%m-%d')
                
                # Mark previous calibrations as not current
                Calibration.query.filter_by(tool_id=tool.id, is_current=True).update({'is_current': False})
                
                # Create calibration record
                calibration = Calibration(
                    tool_id=tool.id,
                    calibration_date=cal_date,
                    expiration_date=exp_date,
                    next_due_date=exp_date,
                    certificate_number=row.get(mapped_columns.get('certificate_number', ''), None),
                    calibration_facility=row.get(mapped_columns.get('calibration_facility', ''), None),
                    calibration_standard='PMEL 00-20-14',
                    status=row.get(mapped_columns.get('status', ''), 'valid'),
                    compliance_status='compliant',
                    is_current=True,
                    technician_edipi=row.get(mapped_columns.get('technician_edipi', ''), None)
                )
                
                db.session.add(calibration)
                imported_count += 1
                
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")
        
        db.session.commit()
        
        return jsonify({
            'imported_count': imported_count,
            'total_rows': total_rows,
            'errors': errors
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@calibration_bp.route('/expired', methods=['GET'])
def get_expired_calibrations():
    """Get all expired calibrations"""
    try:
        expired_calibrations = Calibration.query.filter(
            Calibration.is_current == True,
            Calibration.expiration_date < datetime.utcnow()
        ).all()
        
        return jsonify([cal.to_dict() for cal in expired_calibrations])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@calibration_bp.route('/due-soon', methods=['GET'])
def get_calibrations_due_soon():
    """Get calibrations due within specified days (default 30)"""
    try:
        days_ahead = int(request.args.get('days', 30))
        due_date = datetime.utcnow() + timedelta(days=days_ahead)
        
        due_soon = Calibration.query.filter(
            Calibration.is_current == True,
            Calibration.expiration_date <= due_date,
            Calibration.expiration_date >= datetime.utcnow()
        ).all()
        
        return jsonify([cal.to_dict() for cal in due_soon])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
