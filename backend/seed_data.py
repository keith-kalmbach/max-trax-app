#!/usr/bin/env python3
"""
Seed data script for TC-Max database
Creates sample tools, users, calibrations, and work orders for testing
"""

from app import app
from database import db
from models import Tool, User, Calibration, Transaction, WorkOrder, Kit, KitTool, Notification
from datetime import datetime, timedelta, timezone
import random

def create_sample_users():
    """Create sample users with different roles"""
    users_data = [
        {
            'edipi': '1234567890',
            'first_name': 'John',
            'last_name': 'Smith',
            'email': 'john.smith@mil.gov',
            'role': 'admin',
            'location_code': '1001'
        },
        {
            'edipi': '2345678901',
            'first_name': 'Sarah',
            'last_name': 'Johnson',
            'email': 'sarah.johnson@mil.gov',
            'role': 'supervisor',
            'location_code': '1001'
        },
        {
            'edipi': '3456789012',
            'first_name': 'Mike',
            'last_name': 'Davis',
            'email': 'mike.davis@mil.gov',
            'role': 'user',
            'location_code': '1002'
        },
        {
            'edipi': '4567890123',
            'first_name': 'Lisa',
            'last_name': 'Wilson',
            'email': 'lisa.wilson@mil.gov',
            'role': 'user',
            'location_code': '1001'
        },
        {
            'edipi': '5678901234',
            'first_name': 'Robert',
            'last_name': 'Brown',
            'email': 'robert.brown@mil.gov',
            'role': 'user',
            'location_code': '1003'
        }
    ]
    
    for user_data in users_data:
        user = User(**user_data)
        db.session.add(user)
    
    print(f"Created {len(users_data)} sample users")

def create_sample_tools():
    """Create sample tools with various categories and statuses"""
    tools_data = [
        {
            'tool_id': '100100001',
            'name': 'Digital Multimeter',
            'description': 'Fluke 87V True RMS Digital Multimeter',
            'category': 'Electrical',
            'manufacturer': 'Fluke',
            'model': '87V',
            'serial_number': 'FL12345678',
            'location_code': '1001',
            'requires_calibration': True,
            'calibration_interval_days': 365,
            'condition': 'excellent',
            'value': 450.00
        },
        {
            'tool_id': '100100002',
            'name': 'Torque Wrench',
            'description': '1/2" Drive Torque Wrench 30-250 ft-lbs',
            'category': 'Mechanical',
            'manufacturer': 'Snap-on',
            'model': 'TECH3FR250',
            'serial_number': 'SO98765432',
            'location_code': '1001',
            'requires_calibration': True,
            'calibration_interval_days': 180,
            'condition': 'good',
            'value': 320.00
        },
        {
            'tool_id': '100200003',
            'name': 'Oscilloscope',
            'description': '4-Channel Digital Storage Oscilloscope',
            'category': 'Electrical',
            'manufacturer': 'Tektronix',
            'model': 'TBS2104',
            'serial_number': 'TEK11223344',
            'location_code': '1002',
            'requires_calibration': True,
            'calibration_interval_days': 365,
            'condition': 'excellent',
            'value': 1250.00
        },
        {
            'tool_id': '100100004',
            'name': 'Socket Set',
            'description': '1/4" Drive Metric Socket Set',
            'category': 'Mechanical',
            'manufacturer': 'Craftsman',
            'model': 'CMMT12034',
            'serial_number': 'CR55667788',
            'location_code': '1001',
            'requires_calibration': False,
            'condition': 'good',
            'value': 85.00
        },
        {
            'tool_id': '100300005',
            'name': 'Pressure Gauge',
            'description': 'Digital Pressure Gauge 0-3000 PSI',
            'category': 'Hydraulic',
            'manufacturer': 'Omega',
            'model': 'DPG409-3000',
            'serial_number': 'OM99887766',
            'location_code': '1003',
            'requires_calibration': True,
            'calibration_interval_days': 180,
            'condition': 'fair',
            'value': 275.00,
            'status': 'maintenance'
        },
        {
            'tool_id': '100100006',
            'name': 'Wire Strippers',
            'description': 'Automatic Wire Strippers 10-24 AWG',
            'category': 'Electrical',
            'manufacturer': 'Klein Tools',
            'model': '11061',
            'serial_number': 'KT44556677',
            'location_code': '1001',
            'requires_calibration': False,
            'condition': 'excellent',
            'value': 45.00
        },
        {
            'tool_id': '100200007',
            'name': 'Function Generator',
            'description': '25MHz Function/Arbitrary Waveform Generator',
            'category': 'Electrical',
            'manufacturer': 'Keysight',
            'model': '33220A',
            'serial_number': 'KS33445566',
            'location_code': '1002',
            'requires_calibration': True,
            'calibration_interval_days': 365,
            'condition': 'good',
            'value': 890.00
        },
        {
            'tool_id': '100100008',
            'name': 'Micrometer Set',
            'description': 'Outside Micrometer Set 0-6 inches',
            'category': 'Precision',
            'manufacturer': 'Mitutoyo',
            'model': '103-922',
            'serial_number': 'MT77889900',
            'location_code': '1001',
            'requires_calibration': True,
            'calibration_interval_days': 365,
            'condition': 'excellent',
            'value': 650.00
        }
    ]
    
    for tool_data in tools_data:
        tool = Tool(**tool_data)
        db.session.add(tool)
    
    print(f"Created {len(tools_data)} sample tools")

def create_sample_calibrations():
    """Create calibration records for tools that require calibration"""
    tools_requiring_cal = Tool.query.filter_by(requires_calibration=True).all()
    
    for tool in tools_requiring_cal:
        # Create current calibration
        cal_date = datetime.now(timezone.utc) - timedelta(days=random.randint(30, 300))
        exp_date = cal_date + timedelta(days=tool.calibration_interval_days)
        
        # Some tools might have expired calibration
        if random.random() < 0.3:  # 30% chance of expired calibration
            exp_date = datetime.now(timezone.utc) - timedelta(days=random.randint(1, 60))
        
        calibration = Calibration(
            tool_id=tool.id,
            calibration_date=cal_date,
            expiration_date=exp_date,
            next_due_date=exp_date,
            calibration_facility='PMEL Lab 1',
            certificate_number=f'CERT-{tool.tool_id}-{cal_date.strftime("%Y%m%d")}',
            calibration_standard='PMEL 00-20-14',
            status='expired' if exp_date < datetime.now(timezone.utc) else 'valid',
            compliance_status='compliant',
            is_current=True,
            accuracy='±0.1%',
            technician_edipi='1234567890'
        )
        
        db.session.add(calibration)
    
    print(f"Created calibration records for {len(tools_requiring_cal)} tools")

def create_sample_workorders():
    """Create sample work orders"""
    workorders_data = [
        {
            'work_order_number': 'WO-2024-001',
            'title': 'Generator Maintenance',
            'description': 'Quarterly maintenance on backup generator',
            'scheduled_date': datetime.now(timezone.utc) + timedelta(days=7),
            'estimated_duration_hours': 4,
            'assigned_to_edipi': '3456789012',
            'supervisor_edipi': '2345678901',
            'location_code': '1001',
            'priority': 'high',
            'requires_kit': True,
            'created_by_edipi': '2345678901'
        },
        {
            'work_order_number': 'WO-2024-002',
            'title': 'Electrical Panel Inspection',
            'description': 'Annual inspection of main electrical panel',
            'scheduled_date': datetime.now(timezone.utc) + timedelta(days=14),
            'estimated_duration_hours': 2,
            'assigned_to_edipi': '4567890123',
            'supervisor_edipi': '2345678901',
            'location_code': '1002',
            'priority': 'medium',
            'requires_kit': True,
            'created_by_edipi': '1234567890'
        },
        {
            'work_order_number': 'WO-2024-003',
            'title': 'Hydraulic System Check',
            'description': 'Pressure test and fluid analysis',
            'scheduled_date': datetime.now(timezone.utc) + timedelta(days=3),
            'estimated_duration_hours': 6,
            'assigned_to_edipi': '5678901234',
            'supervisor_edipi': '2345678901',
            'location_code': '1003',
            'priority': 'urgent',
            'requires_kit': True,
            'created_by_edipi': '2345678901'
        }
    ]
    
    for wo_data in workorders_data:
        workorder = WorkOrder(**wo_data)
        db.session.add(workorder)
    
    print(f"Created {len(workorders_data)} sample work orders")

def create_sample_kits():
    """Create sample tool kits"""
    workorders = WorkOrder.query.all()
    users = User.query.all()
    
    for i, workorder in enumerate(workorders):
        kit = Kit(
            kit_number=f'KIT-{workorder.work_order_number}',
            name=f'Kit for {workorder.title}',
            description=f'Tool kit prepared for work order {workorder.work_order_number}',
            status='draft',
            kit_type='work_order',
            work_order_id=workorder.id,
            created_by_id=users[1].id,  # Sarah Johnson (supervisor)
            location_code=workorder.location_code,
            storage_location=[
                'Cage A - Shelf 1',
                'Locker B - Bin 3',
                'Warehouse C - Rack 2'
            ][i % 3]
        )
        
        db.session.add(kit)
        db.session.flush()  # Get the kit ID
        
        # Add some tools to each kit
        available_tools = Tool.query.filter_by(status='available').limit(3).all()
        for j, tool in enumerate(available_tools[:2]):  # Add 2 tools per kit
            kit_tool = KitTool(
                kit_id=kit.id,
                tool_id=tool.id,
                quantity_required=1,
                is_critical=(j == 0),  # First tool is critical
                status='pending'
            )
            db.session.add(kit_tool)
    
    print(f"Created {len(workorders)} sample kits with tools")

def create_sample_transactions():
    """Create some sample transactions"""
    tools = Tool.query.filter_by(status='available').limit(2).all()
    users = User.query.filter(User.role == 'user').all()
    
    # Create a checkout transaction
    if tools and users:
        transaction = Transaction(
            tool_id=tools[0].id,
            user_id=users[0].id,
            transaction_entity_type='tool',
            transaction_type='check_out',
            checkout_date=datetime.now(timezone.utc) - timedelta(days=2),
            expected_return_date=datetime.now(timezone.utc) + timedelta(days=5),
            checkout_location='Building A',
            purpose='Routine maintenance',
            condition_at_checkout='good',
            status='active',
            authorized_by_edipi='2345678901'
        )
        
        # Update tool status
        tools[0].status = 'checked_out'
        
        db.session.add(transaction)
        
        print("Created sample checkout transaction")

def create_sample_kit_transactions():
    """Create sample kit transactions"""
    kits = Kit.query.filter_by(status='draft').limit(1).all()
    users = User.query.filter(User.role == 'user').all()
    
    if kits and users:
        # First, prepare the kit
        kit = kits[0]
        kit.status = 'ready'
        kit.prepared_date = datetime.now(timezone.utc) - timedelta(days=1)
        
        # Create a kit checkout transaction
        kit_transaction = Transaction(
            kit_id=kit.id,
            user_id=users[1].id,  # Different user than tool transaction
            transaction_entity_type='kit',
            transaction_type='check_out',
            checkout_date=datetime.now(timezone.utc) - timedelta(days=1),
            expected_return_date=datetime.now(timezone.utc) + timedelta(days=7),
            checkout_location='Workshop B',
            purpose=f'Work Order: {kit.name}',
            status='active',
            authorized_by_edipi='2345678901'
        )
        
        # Update kit status
        kit.status = 'checked_out'
        
        # Update all tools in kit to checked_out status
        for kit_tool in kit.kit_tools:
            kit_tool.tool.status = 'checked_out'
        
        db.session.add(kit_transaction)
        
        print("Created sample kit checkout transaction")

def main():
    """Main function to seed the database"""
    with app.app_context():
        print("Starting database seeding...")
        
        # Clear existing data and recreate tables
        print("Clearing existing data...")
        db.drop_all()
        db.create_all()
        print("Database tables recreated")
        
        # Create sample data
        create_sample_users()
        db.session.commit()
        
        create_sample_tools()
        db.session.commit()
        
        create_sample_calibrations()
        db.session.commit()
        
        create_sample_workorders()
        db.session.commit()
        
        create_sample_kits()
        db.session.commit()
        
        create_sample_transactions()
        db.session.commit()
        
        create_sample_kit_transactions()
        db.session.commit()
        
        print("Database seeding completed successfully!")
        
        # Print summary
        print("\nDatabase Summary:")
        print(f"Users: {User.query.count()}")
        print(f"Tools: {Tool.query.count()}")
        print(f"Calibrations: {Calibration.query.count()}")
        print(f"Work Orders: {WorkOrder.query.count()}")
        print(f"Kits: {Kit.query.count()}")
        print(f"Transactions: {Transaction.query.count()}")

if __name__ == '__main__':
    main()
