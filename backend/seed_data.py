#!/usr/bin/env python3
"""
Seed data script for TC-Max database
Creates sample tools, users, calibrations, and work orders for testing
"""

from app import app
from database import db
from models import Tool, User, Calibration, Transaction, WorkOrder, Kit, Notification
from datetime import datetime, timedelta, UTC, date
import random

def create_sample_users():
    """Create sample users with different roles (TC-Next schema)"""
    users_data = [
        { 'user_id': 'custodian1', 'name': 'John Smith', 'role': 'Custodian', 'email': 'john.smith@mil.gov', 'phone': '555-1001' },
        { 'user_id': 'maint1', 'name': 'Sarah Johnson', 'role': 'Maintainer', 'email': 'sarah.johnson@mil.gov', 'phone': '555-1002' },
        { 'user_id': 'maint2', 'name': 'Mike Davis', 'role': 'Maintainer', 'email': 'mike.davis@mil.gov', 'phone': '555-1003' },
        { 'user_id': 'super1', 'name': 'Lisa Wilson', 'role': 'Supervisor', 'email': 'lisa.wilson@mil.gov', 'phone': '555-1004' },
    ]
    for user_data in users_data:
        db.session.add(User(**user_data))
    print(f"Created {len(users_data)} sample users")

def create_sample_tools():
    """Create sample tools (TC-Next schema)"""
    tools_data = [
        { 'tool_id': '100100001', 'description': 'Fluke 87V DMM', 'storage_location': 'Cabinet A1', 'status': 'Available', 'serviceability': True },
        { 'tool_id': '100100002', 'description': 'Torque Wrench 30-250 ft-lbs', 'storage_location': 'CTK-01', 'status': 'Available', 'serviceability': True },
        { 'tool_id': '100200003', 'description': 'Tektronix TBS2104 Oscilloscope', 'storage_location': 'Bench B2', 'status': 'Checked Out', 'serviceability': True },
        { 'tool_id': '100100004', 'description': 'Metric Socket Set', 'storage_location': 'CTK-01', 'status': 'Unserviceable', 'serviceability': False },
    ]
    for tool_data in tools_data:
        db.session.add(Tool(**tool_data))
    print(f"Created {len(tools_data)} sample tools")

def create_sample_calibrations():
    """Create simple calibration records (TC-Next)"""
    tools = Tool.query.limit(3).all()
    for tool in tools:
        cal_date = date.today() - timedelta(days=random.randint(10, 100))
        due = cal_date + timedelta(days=365)
        db.session.add(Calibration(
            tool_id=tool.tool_id,
            calibration_date=cal_date,
            due_date=due,
            calibration_type=random.choice(['Full', 'Limit']),
            accuracy_percent=2.00,
            valid_range='0-100V',
            technician='PMEL Tech',
            notes='Auto-seeded'
        ))
    print(f"Created calibration records for {len(tools)} tools")

def create_sample_workorders():
    """Create sample work orders (TC-Next)"""
    workorders_data = [
        { 'job_id': 'WO-2024-001', 'description': 'Generator Maintenance', 'scheduled_date': date.today() + timedelta(days=7), 'status': 'Planned' },
        { 'job_id': 'WO-2024-002', 'description': 'Electrical Panel Inspection', 'scheduled_date': date.today() + timedelta(days=14), 'status': 'Planned' },
        { 'job_id': 'WO-2024-003', 'description': 'Hydraulic System Check', 'scheduled_date': date.today() + timedelta(days=3), 'status': 'In Progress' },
    ]
    for wo_data in workorders_data:
        db.session.add(WorkOrder(**wo_data))
    print(f"Created {len(workorders_data)} sample work orders")

def create_sample_kits():
    """Link some tools to work orders (TC-Next kits)"""
    workorders = WorkOrder.query.all()
    tools = Tool.query.all()
    if not workorders or not tools:
        print("No workorders/tools to link for kits")
        return
    for wo in workorders:
        for tool in tools[:2]:
            db.session.add(Kit(job_id=wo.job_id, tool_id=tool.tool_id, ready=random.choice([True, False])))
    print(f"Created kit links for {len(workorders)} work orders")

def create_sample_transactions():
    """Create some sample transactions (TC-Next)"""
    tool = Tool.query.first()
    user = User.query.first()
    wo = WorkOrder.query.first()
    if tool and user:
        db.session.add(Transaction(
            tool_id=tool.tool_id,
            user_id=user.user_id,
            action='Check-Out',
            job_id=wo.job_id if wo else None,
            timestamp=datetime.now(UTC) - timedelta(days=1)
        ))
        print("Created sample transaction")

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
