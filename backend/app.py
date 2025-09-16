from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_migrate import Migrate
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql+psycopg://postgres:postgres@localhost:5432/postgres')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')

# Initialize extensions
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Import models to register them with SQLAlchemy
from models import Tool, User, Calibration, Transaction, WorkOrder, Kit, KitTool, Notification

# Import routes
from routes import tools_bp, users_bp, calibration_bp, transactions_bp, workorders_bp, kits_bp, notifications_bp

# Register blueprints
app.register_blueprint(tools_bp, url_prefix='/api/tools')
app.register_blueprint(users_bp, url_prefix='/api/users')
app.register_blueprint(calibration_bp, url_prefix='/api/calibration')
app.register_blueprint(transactions_bp, url_prefix='/api/transactions')
app.register_blueprint(workorders_bp, url_prefix='/api/workorders')
app.register_blueprint(kits_bp, url_prefix='/api/kits')
app.register_blueprint(notifications_bp, url_prefix='/api/notifications')

@app.route('/')
def index():
    return jsonify({
        'message': 'TC-Max Tool Control API',
        'version': '1.0.0',
        'endpoints': {
            'tools': '/api/tools',
            'users': '/api/users',
            'calibration': '/api/calibration',
            'transactions': '/api/transactions',
            'workorders': '/api/workorders',
            'kits': '/api/kits',
            'notifications': '/api/notifications'
        }
    })

@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'database': 'connected' if db.engine.connect() else 'disconnected'
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        debug=os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    )
