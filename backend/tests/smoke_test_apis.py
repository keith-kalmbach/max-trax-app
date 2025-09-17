from datetime import datetime, timedelta
from flask import Flask
import os, sys

# Ensure backend package modules can be imported when run from repo root
CURRENT_DIR = os.path.dirname(__file__)
BACKEND_DIR = os.path.abspath(os.path.join(CURRENT_DIR, '..'))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from database import db, init_db
from routes import tools_bp, users_bp, calibration_bp, transactions_bp, workorders_bp, kits_bp, notifications_bp


def build_app():
    app = Flask(__name__)
    # Use a local SQLite DB for testing
    db_path = os.path.join(BACKEND_DIR, 'instance', 'test_api.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['TESTING'] = True

    init_db(app)

    # Register blueprints with the same prefixes as production
    app.register_blueprint(tools_bp, url_prefix='/api/tools')
    app.register_blueprint(users_bp, url_prefix='/api/users')
    app.register_blueprint(calibration_bp, url_prefix='/api/calibration')
    app.register_blueprint(transactions_bp, url_prefix='/api/transactions')
    app.register_blueprint(workorders_bp, url_prefix='/api/workorders')
    app.register_blueprint(kits_bp, url_prefix='/api/kits')
    app.register_blueprint(notifications_bp, url_prefix='/api/notifications')
    return app


def p(label, resp):
    try:
        data = resp.get_json()
    except Exception:
        data = None
    print(f"{label}: {resp.status_code} -> {data}")


def run():
    app = build_app()
    with app.app_context():
        # Reset DB
        db.drop_all()
        db.create_all()

    client = app.test_client()

    # 1) Create a user
    r = client.post('/api/users/', json={
        'edipi': '0000000001',
        'first_name': 'Test',
        'last_name': 'User',
        'email': 'test@example.com',
        'role': 'admin',
        'location_code': '1234'
    })
    p('POST /users', r)

    # 2) Get the user
    r = client.get('/api/users/0000000001')
    p('GET /users/{edipi}', r)

    # 3) Create a tool
    r = client.post('/api/tools/', json={
        'tool_id': '123400001',
        'name': 'Torque Wrench',
        'category': 'hand',
        'manufacturer': 'Acme',
        'requires_calibration': True,
        'calibration_interval_days': 180,
        'status': 'available',
        'quality_control_status': 'serviceable'
    })
    p('POST /tools', r)

    # 4) Get the tool
    r = client.get('/api/tools/123400001')
    p('GET /tools/{tool_id}', r)

    # 5) Create calibration for tool
    today = datetime.utcnow()
    r = client.post('/api/calibration/', json={
        'tool_id': '123400001',
        'calibration_date': today.isoformat(),
        'expiration_date': (today + timedelta(days=30)).isoformat(),
        'certificate_number': 'CERT-1',
        'status': 'valid'
    })
    p('POST /calibration', r)
    cal = r.get_json()
    cal_id = cal.get('id') if isinstance(cal, dict) else None

    # 6) Get calibration by id
    if cal_id:
        r = client.get(f'/api/calibration/{cal_id}')
        p('GET /calibration/{id}', r)

    # 7) Create a work order
    r = client.post('/api/workorders/', json={
        'work_order_number': 'WO-1',
        'title': 'Inspect Engine',
        'assigned_to_edipi': '0000000001',
        'location_code': '1234'
    })
    p('POST /workorders', r)

    # 8) Update the work order
    r = client.put('/api/workorders/WO-1', json={'status': 'planned', 'priority': 'high'})
    p('PUT /workorders/{num}', r)

    # 9) Create a kit
    r = client.post('/api/kits/', json={
        'kit_number': 'KIT-1',
        'name': 'Engine Kit',
        'created_by_edipi': '0000000001',
        'kit_type': 'work_order',
        'work_order_id': None,
        'notes': 'Initial kit'
    })
    p('POST /kits', r)

    # 10) Add tool to kit
    r = client.post('/api/kits/KIT-1/tools', json={'tool_id': '123400001'})
    p('POST /kits/{kit}/tools', r)

    # 11) Prepare kit
    r = client.post('/api/kits/KIT-1/prepare', json={})
    p('POST /kits/{kit}/prepare', r)

    # 12) Checkout tool
    r = client.post('/api/transactions/checkout', json={
        'tool_id': '123400001',
        'user_edipi': '0000000001',
        'expected_return_days': 1
    })
    p('POST /transactions/checkout', r)
    tx = r.get_json()
    tx_id = tx.get('id') if isinstance(tx, dict) else None

    # 13) Active checkouts
    r = client.get('/api/transactions/active-checkouts')
    p('GET /transactions/active-checkouts', r)

    # 14) Checkin tool
    r = client.post('/api/transactions/checkin', json={
        'tool_id': '123400001',
        'user_edipi': '0000000001',
        'condition_at_return': 'good'
    })
    p('POST /transactions/checkin', r)

    # 15) Create notification
    r = client.post('/api/notifications/', json={
        'user_edipi': '0000000001',
        'title': 'Test Notice',
        'message': 'This is a test',
        'notification_type': 'info',
        'priority': 'low'
    })
    p('POST /notifications', r)
    notif = r.get_json()
    notif_id = notif.get('id') if isinstance(notif, dict) else None

    # 16) Get unread notifications
    r = client.get('/api/notifications/unread/0000000001')
    p('GET /notifications/unread/{edipi}', r)

    # 17) Mark notification read and acknowledge
    if notif_id:
        r = client.post(f'/api/notifications/{notif_id}/read')
        p('POST /notifications/{id}/read', r)
        r = client.post(f'/api/notifications/{notif_id}/acknowledge')
        p('POST /notifications/{id}/acknowledge', r)


if __name__ == '__main__':
    run()
