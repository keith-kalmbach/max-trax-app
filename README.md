# TC-Max - Tool Control & Management System

A comprehensive Progressive Web App (PWA) for military tool inventory management, calibration tracking, and work order coordination. Built with Flask backend and React Native/Expo frontend for mobile-first deployment.

## 🎯 Mission

Deliver a mobile-friendly prototype for:
- Tool check-in/checkout with QR code scanning
- PMEL 00-20-14 calibration compliance tracking
- "Pre-kit & notify" workflow for scheduled maintenance jobs
- Future integration with HyperKit and TCMax systems

## 🚀 Features

### Core Functionality
- **Tool Inventory Management**: CRUD operations with 9-digit tool IDs (4-digit location + 5-digit tool number)
- **User Management**: 10-digit EDIPI-based authentication and role management
- **QR Code Integration**: Generate and scan QR codes for tools and kits
- **Mobile PWA**: Responsive design optimized for mobile devices and tablets

### Calibration & Compliance
- **PMEL 00-20-14 Compliance**: Track calibration dates, expiration, and certification
- **CSV Import**: Bulk import PMEL calibration data and tool inventories
- **Expired Tool Blocking**: Prevent checkout of tools with expired calibration
- **Quality Control Status**: Track tool serviceability and condition

### Work Order Management
- **Kit Builder**: Create tool kits for specific work orders
- **Notification System**: Alert users when kits are ready for pickup
- **Transaction Tracking**: Complete audit trail of tool movements
- **Overdue Monitoring**: Track and alert on overdue tool returns

## 🏗️ Architecture

```
tc-max/
├── backend/                 # Flask REST API
│   ├── models/             # SQLAlchemy database models
│   ├── routes/             # API endpoints
│   ├── utils/              # QR generation, CSV import utilities
│   ├── app.py              # Main Flask application
│   ├── run.py              # Development server
│   └── seed_data.py        # Sample data generator
├── MaxTrax/                # React Native/Expo PWA frontend
│   ├── app/                # App screens and navigation
│   ├── components/         # Reusable UI components
│   ├── assets/             # Images and static files
│   └── package.json        # Frontend dependencies
└── README.md               # This file
```

## 📊 Database Schema

**7-Table Structure:**
1. **Tools** - Core inventory with location codes and calibration requirements
2. **Users** - EDIPI-based user accounts with roles and permissions
3. **Calibrations** - PMEL certification records with expiration tracking
4. **Transactions** - Check-in/out history and current assignments
5. **WorkOrders** - Scheduled maintenance and inspection jobs
6. **Kits** - Tool groupings for specific work orders
7. **Notifications** - System alerts and user communications

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.11+ 
- Docker and Docker Compose
- Node.js 18+ (for frontend)

### Backend Setup (Flask API + PostgreSQL)

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Start PostgreSQL database:**
   ```bash
   docker-compose up -d
   ```

3. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Default PostgreSQL settings are pre-configured
   ```

6. **Initialize database with sample data:**
   ```bash
   python init_db.py --seed
   ```

7. **Start the Flask API server:**
   ```bash
   python app.py
   ```

The API will be available at http://localhost:5000

### Frontend (React Native/Expo)

1. **Navigate to frontend directory:**
   ```bash
   cd MaxTrax
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm start
   ```

4. **Access the app:**
   - Web: Open http://localhost:8081 in your browser
   - Mobile: Use Expo Go app to scan the QR code

## 🔧 API Endpoints

### Tools
- `GET /api/tools` - List all tools with filtering
- `POST /api/tools` - Create new tool
- `GET /api/tools/{tool_id}` - Get tool details
- `GET /api/tools/{tool_id}/qr` - Generate QR code
- `GET /api/tools/available` - Available tools for checkout
- `GET /api/tools/expired-calibration` - Tools with expired calibration

### Transactions
- `POST /api/transactions/checkout` - Check out tool to user
- `POST /api/transactions/checkin` - Check in tool from user
- `GET /api/transactions/overdue` - Overdue checkouts
- `GET /api/transactions/active-checkouts` - Current active checkouts

### Kits & Work Orders
- `GET /api/kits` - List all tool kits
- `POST /api/kits/{kit_number}/prepare` - Mark kit as ready
- `POST /api/kits/{kit_number}/checkout` - Check out complete kit
- `GET /api/workorders` - List work orders
- `GET /api/workorders/ready-to-start` - Work orders ready to begin

### Calibration
- `POST /api/calibration/import-pmel` - Import PMEL CSV data
- `GET /api/calibration/expired` - Expired calibrations
- `GET /api/calibration/due-soon` - Calibrations due within 30 days

## 📱 Mobile Features

- **QR Code Scanning**: Use device camera to scan tool and kit QR codes
- **Offline Capability**: PWA functionality for limited offline use
- **Touch-Optimized UI**: Large buttons and swipe gestures for mobile use
- **Push Notifications**: Alert users about kit readiness and overdue items

## 🔐 Security & Compliance

- **EDIPI Authentication**: Military standard 10-digit user identification
- **Role-Based Access**: Admin, supervisor, and user permission levels
- **PMEL 00-20-14 Compliance**: Full calibration tracking and validation
- **DAFI 21-101 Standards**: Tool control procedures and audit trails

## 📋 Data Formats

### Tool ID Format
- **9 digits total**: `LLLLNNNNN`
- **First 4 digits**: Location code (e.g., 1001, 1002)
- **Last 5 digits**: Unique tool number (e.g., 00001, 00002)
- **Example**: `100100001` = Location 1001, Tool 00001

### CSV Import Formats

**Tools CSV:**
```csv
tool_id,name,category,manufacturer,model,serial_number
100100001,Digital Multimeter,Electrical,Fluke,87V,FL12345678
```

**PMEL Calibration CSV:**
```csv
tool_id,calibration_date,expiration_date,certificate_number,facility
100100001,2024-01-15,2025-01-15,CERT-100100001-20240115,PMEL Lab 1
```

## 🚀 Quick Start

### Database Status Check
```bash
# Verify PostgreSQL is running
docker ps

# Check database contents
docker exec -it db psql -U postgres -d postgres -c "SELECT COUNT(*) FROM tools;"
```

### API Testing
```bash
# Health check
curl http://localhost:5000/api/health

# List tools
curl http://localhost:5000/api/tools

# List users
curl http://localhost:5000/api/users
```

## 🚀 Deployment

### Development
- Database: `docker-compose up -d` (PostgreSQL on port 5432)
- Backend: `python app.py` (http://localhost:5000)
- Frontend: `npm start` (http://localhost:8081)

### Production
- Backend: Use production WSGI server (Gunicorn, uWSGI)
- Frontend: Build PWA with `npm run build`
- Database: PostgreSQL with persistent volumes

## 🧪 Testing

### Backend API Testing
```bash
# Health check
curl http://localhost:5000/api/health

# List tools
curl http://localhost:5000/api/tools

# Create user
curl -X POST http://localhost:5000/api/users \
  -H "Content-Type: application/json" \
  -d '{"edipi":"1234567890","first_name":"John","last_name":"Doe"}'
```

## 📈 Success Criteria

- ✅ Working check-in/out with calibration gate
- ✅ Kit creation and notification system
- ✅ QR code generation and scanning capability
- ✅ PMEL CSV import functionality
- ✅ Mobile-responsive PWA interface
- ✅ Documentation for TCMax/HyperKit integration

## 🤝 Integration

### TCMax Compatibility
- CSV-based data exchange
- Compatible tool ID formats
- Audit trail preservation

### HyperKit Integration
- RESTful API endpoints
- JSON data formats
- Webhook support for notifications

## 📝 License

This project is developed for military use and follows applicable security and compliance standards.

## 🆘 Support

For technical support or questions:
- Check the API documentation at `/api/` endpoints
- Review the backend README in `/backend/README.md`
- Examine sample data in `seed_data.py`
