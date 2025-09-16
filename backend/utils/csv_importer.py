import csv
from io import StringIO
from datetime import datetime
from models.tools import Tool, db
from models.calibration import Calibration
from models.users import User

class CSVImporter:
    """Utility class for importing data from CSV files"""
    
    @staticmethod
    def import_tools_csv(csv_content, location_code_override=None):
        """Import tools from CSV content"""
        try:
            df = pd.read_csv(StringIO(csv_content))
            
            # Column mapping for flexibility
            column_mapping = {
                'tool_id': ['tool_id', 'Tool_ID', 'ToolID', 'ID', 'tool_number'],
                'name': ['name', 'Name', 'Tool_Name', 'description'],
                'category': ['category', 'Category', 'Type', 'tool_type'],
                'manufacturer': ['manufacturer', 'Manufacturer', 'Make', 'Brand'],
                'model': ['model', 'Model', 'Model_Number'],
                'serial_number': ['serial_number', 'Serial', 'Serial_Number', 'SN'],
                'condition': ['condition', 'Condition', 'Status'],
                'value': ['value', 'Value', 'Cost', 'Price'],
                'requires_calibration': ['requires_calibration', 'Cal_Required', 'Calibration']
            }
            
            mapped_columns = {}
            for key, possible_names in column_mapping.items():
                for name in possible_names:
                    if name in df.columns:
                        mapped_columns[key] = name
                        break
            
            imported_count = 0
            errors = []
            
            for index, row in df.iterrows():
                try:
                    # Get or generate tool_id
                    if 'tool_id' in mapped_columns:
                        tool_id = str(row[mapped_columns['tool_id']]).zfill(9)
                    else:
                        errors.append(f"Row {index + 1}: No tool_id column found")
                        continue
                    
                    # Validate tool_id format
                    if len(tool_id) != 9 or not tool_id.isdigit():
                        errors.append(f"Row {index + 1}: Invalid tool_id format: {tool_id}")
                        continue
                    
                    # Check if tool already exists
                    existing_tool = Tool.query.filter_by(tool_id=tool_id).first()
                    if existing_tool:
                        errors.append(f"Row {index + 1}: Tool {tool_id} already exists")
                        continue
                    
                    # Extract location code
                    location_code = location_code_override or tool_id[:4]
                    
                    # Create tool
                    tool = Tool(
                        tool_id=tool_id,
                        name=row.get(mapped_columns.get('name', ''), f'Tool {tool_id}'),
                        category=row.get(mapped_columns.get('category', ''), 'General'),
                        manufacturer=row.get(mapped_columns.get('manufacturer', ''), None),
                        model=row.get(mapped_columns.get('model', ''), None),
                        serial_number=row.get(mapped_columns.get('serial_number', ''), None),
                        location_code=location_code,
                        condition=row.get(mapped_columns.get('condition', ''), 'good'),
                        value=pd.to_numeric(row.get(mapped_columns.get('value', ''), 0), errors='coerce'),
                        requires_calibration=str(row.get(mapped_columns.get('requires_calibration', ''), 'false')).lower() in ['true', '1', 'yes', 'y']
                    )
                    
                    db.session.add(tool)
                    imported_count += 1
                    
                except Exception as e:
                    errors.append(f"Row {index + 1}: {str(e)}")
            
            db.session.commit()
            
            return {
                'imported_count': imported_count,
                'total_rows': len(df),
                'errors': errors
            }
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"CSV import failed: {str(e)}")
    
    @staticmethod
    def import_pmel_csv(csv_content):
        """Import PMEL calibration data from CSV"""
        try:
            df = pd.read_csv(StringIO(csv_content))
            
            column_mapping = {
                'tool_id': ['tool_id', 'Tool_ID', 'ToolID', 'ID'],
                'calibration_date': ['calibration_date', 'Cal_Date', 'Calibration_Date', 'cal_date'],
                'expiration_date': ['expiration_date', 'Exp_Date', 'Expiration_Date', 'exp_date'],
                'certificate_number': ['certificate_number', 'Cert_Number', 'Certificate', 'cert_no'],
                'calibration_facility': ['calibration_facility', 'Facility', 'PMEL', 'cal_facility'],
                'status': ['status', 'Status', 'Cal_Status', 'calibration_status'],
                'technician_edipi': ['technician_edipi', 'Technician', 'Tech_EDIPI', 'tech_id']
            }
            
            mapped_columns = {}
            for key, possible_names in column_mapping.items():
                for name in possible_names:
                    if name in df.columns:
                        mapped_columns[key] = name
                        break
            
            imported_count = 0
            errors = []
            
            for index, row in df.iterrows():
                try:
                    # Get tool_id
                    if 'tool_id' not in mapped_columns:
                        errors.append(f"Row {index + 1}: No tool_id column found")
                        continue
                    
                    tool_id = str(row[mapped_columns['tool_id']]).zfill(9)
                    
                    # Find tool
                    tool = Tool.query.filter_by(tool_id=tool_id).first()
                    if not tool:
                        errors.append(f"Row {index + 1}: Tool {tool_id} not found")
                        continue
                    
                    # Parse dates
                    cal_date = pd.to_datetime(row[mapped_columns['calibration_date']]).to_pydatetime()
                    exp_date = pd.to_datetime(row[mapped_columns['expiration_date']]).to_pydatetime()
                    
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
                    errors.append(f"Row {index + 1}: {str(e)}")
            
            db.session.commit()
            
            return {
                'imported_count': imported_count,
                'total_rows': len(df),
                'errors': errors
            }
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"PMEL CSV import failed: {str(e)}")
    
    @staticmethod
    def import_users_csv(csv_content):
        """Import users from CSV content"""
        try:
            df = pd.read_csv(StringIO(csv_content))
            
            column_mapping = {
                'edipi': ['edipi', 'EDIPI', 'user_id', 'id'],
                'first_name': ['first_name', 'First_Name', 'fname', 'first'],
                'last_name': ['last_name', 'Last_Name', 'lname', 'last'],
                'email': ['email', 'Email', 'email_address'],
                'role': ['role', 'Role', 'position', 'rank'],
                'location_code': ['location_code', 'Location', 'location', 'base']
            }
            
            mapped_columns = {}
            for key, possible_names in column_mapping.items():
                for name in possible_names:
                    if name in df.columns:
                        mapped_columns[key] = name
                        break
            
            imported_count = 0
            errors = []
            
            for index, row in df.iterrows():
                try:
                    # Get EDIPI
                    if 'edipi' not in mapped_columns:
                        errors.append(f"Row {index + 1}: No EDIPI column found")
                        continue
                    
                    edipi = str(row[mapped_columns['edipi']]).zfill(10)
                    
                    # Validate EDIPI format
                    if len(edipi) != 10 or not edipi.isdigit():
                        errors.append(f"Row {index + 1}: Invalid EDIPI format: {edipi}")
                        continue
                    
                    # Check if user already exists
                    existing_user = User.query.filter_by(edipi=edipi).first()
                    if existing_user:
                        errors.append(f"Row {index + 1}: User {edipi} already exists")
                        continue
                    
                    # Create user
                    user = User(
                        edipi=edipi,
                        first_name=row.get(mapped_columns.get('first_name', ''), 'Unknown'),
                        last_name=row.get(mapped_columns.get('last_name', ''), 'User'),
                        email=row.get(mapped_columns.get('email', ''), None),
                        role=row.get(mapped_columns.get('role', ''), 'user'),
                        location_code=row.get(mapped_columns.get('location_code', ''), None)
                    )
                    
                    db.session.add(user)
                    imported_count += 1
                    
                except Exception as e:
                    errors.append(f"Row {index + 1}: {str(e)}")
            
            db.session.commit()
            
            return {
                'imported_count': imported_count,
                'total_rows': len(df),
                'errors': errors
            }
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Users CSV import failed: {str(e)}")
