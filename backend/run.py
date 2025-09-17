#!/usr/bin/env python3
"""
Development server runner for TC-Max backend
"""

from app import app, db
import os

if __name__ == '__main__':
    # Create database tables if they don't exist
    with app.app_context():
        db.create_all()
        print("Database tables created/verified")
    
    # Run the development server
    port = int(os.getenv('PORT', 5001))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    print(f"Starting TC-Max API server on port {port}")
    print(f"Debug mode: {debug}")
    print("API endpoints available at:")
    print("  - http://localhost:5001/api/tools")
    print("  - http://localhost:5001/api/users") 
    print("  - http://localhost:5001/api/calibration")
    print("  - http://localhost:5001/api/transactions")
    print("  - http://localhost:5001/api/workorders")
    print("  - http://localhost:5001/api/kits")
    print("  - http://localhost:5001/api/notifications")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )
