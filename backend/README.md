# TC-Max Backend API

A Flask-based REST API for tool inventory management, calibration tracking, and work order management.

## Features

- **Tool Management**: CRUD operations for tools with 9-digit identifiers (4-digit location + 5-digit tool ID)
- **User Management**: User accounts with 10-digit EDIPI identifiers
- **Calibration Tracking**: PMEL 00-20-14 compliant calibration management

### Quick Start

1. Open a new terminal
2. Change into the backend directory:
   ```bash
   cd backend
   ```
3. Start PostgreSQL with Docker (detached):
   ```bash
   docker compose up -d
   ```
4. Create and activate a virtual environment, then install deps:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
5. (Optional) Copy environment defaults:
   ```bash
   cp .env.example .env
   ```
6. Initialize the database with sample data:
   ```bash
   python init_db.py --seed
   ```
7. Run the Flask API (choose one):
   ```bash
   # Option A: Python entrypoint
   python app.py

   # Option B: flask run
   export FLASK_APP=app.py
   export FLASK_DEBUG=1
   flask run --host 0.0.0.0 --port 5001
   ```

The API runs at http://localhost:5001

### Setup Instructions

1. **Start PostgreSQL database:**
   ```bash
   docker compose up -d
   ```

2. **Create virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Default PostgreSQL settings are pre-configured
   ```

5. **Initialize database with sample data:**
   ```bash
   python init_db.py --seed
   ```

6. **Start the Flask API server:**
   ```bash
   python app.py
   ```

The API will be available at http://localhost:5001

### Verify Setup
```bash
# Check database is running
docker ps

# Test API health
curl http://localhost:5001/api/health

# List sample tools
curl http://localhost:5001/api/tools
```

## 🗄️ Database

### PostgreSQL Container
- **Image**: postgres:17.4
- **Port**: 5432
- **Database**: postgres
- **User/Password**: postgres/postgres
- **Container name**: db

### Sample Data
The database includes:
- 3 sample users (John Smith, Sarah Johnson, Mike Davis)
- 3 sample tools (Digital Multimeter, Torque Wrench, Oscilloscope)
- Proper 9-digit tool IDs and 10-digit EDIPIs

### Database Commands
```bash
# Connect to database
docker exec -it db psql -U postgres -d postgres

# Check table contents
docker exec -it db psql -U postgres -d postgres -c "SELECT * FROM tools;"

# Stop database
docker compose down
```

## 📡 API Endpoints

### Core Resources
- `GET /api/tools` - List all tools with filtering
- `GET /api/users` - List all users
- `GET /api/calibration` - Calibration records
- `GET /api/transactions` - Transaction history
- `GET /api/workorders` - Work orders
- `GET /api/kits` - Tool kits
- `GET /api/notifications` - System notifications

### Tool Management
- `POST /api/tools` - Create new tool
- `GET /api/tools/{tool_id}` - Get tool details
- `PUT /api/tools/{tool_id}` - Update tool
- `GET /api/tools/{tool_id}/qr` - Generate QR code
- `GET /api/tools/available` - Available tools for checkout

### Transactions
- `POST /api/transactions/checkout` - Check out tool to user
- `POST /api/transactions/checkin` - Check in tool from user
- `GET /api/transactions/overdue` - Overdue checkouts
- `GET /api/transactions/active-checkouts` - Current active checkouts

### Calibration & PMEL
- `POST /api/calibration/import-pmel` - Import PMEL CSV data
- `GET /api/calibration/expired` - Expired calibrations
- `GET /api/calibration/due-soon` - Calibrations due within 30 days

## 🏗️ Architecture

### File Structure
```
backend/
├── models/              # SQLAlchemy database models (7 tables)
├── routes/              # Flask route blueprints
├── utils/               # QR generation, CSV import utilities
├── app.py               # Main Flask application
├── init_db.py           # Database initialization script
├── seed_data.py         # Sample data generator
├── docker-compose.yml   # PostgreSQL container config
└── requirements.txt     # Python dependencies
```

### Database Schema (7 Tables)
1. **tools** - Core inventory with 9-digit IDs
2. **users** - EDIPI-based user accounts (10-digit)
3. **calibrations** - PMEL certification records
4. **transactions** - Check-in/out history
5. **workorders** - Scheduled maintenance jobs
6. **kits** - Tool groupings for work orders
7. **notifications** - System alerts

## 🔧 Development

### Environment Variables
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/postgres
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
```

### Testing API
```bash
# Health check
curl http://localhost:5001/api/health

# Create user
curl -X POST http://localhost:5001/api/users \
  -H "Content-Type: application/json" \
  -d '{"edipi":"1234567890","first_name":"John","last_name":"Doe"}'

# Check out tool
curl -X POST http://localhost:5001/api/transactions/checkout \
  -H "Content-Type: application/json" \
  -d '{"tool_id":"123456789","user_edipi":"1234567890","purpose":"Maintenance"}'
```

## 🚀 Production Deployment

### Using Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 app:app
```

### Production Environment
```env
FLASK_ENV=production
FLASK_DEBUG=False
DATABASE_URL=postgresql://user:pass@prod-db:5432/tcmax
SECRET_KEY=secure-production-key
```

## 🔐 Security Features

- EDIPI-based military authentication
- Role-based access control (admin/supervisor/user)
- Input validation and sanitization
- SQL injection protection via SQLAlchemy ORM
- PMEL 00-20-14 compliance tracking

## Tool ID Format

Tools use a 9-digit identifier format:
- **First 4 digits**: Location code (e.g., 1001, 1002)
- **Last 5 digits**: Unique tool number (e.g., 00001, 00002)
- **Example**: `100100001` = Location 1001, Tool 00001

## User EDIPI Format

Users are identified by 10-digit EDIPI numbers as used in military systems.

## PMEL Compliance

The system supports PMEL 00-20-14 calibration standards:
- Tracks calibration dates and expiration
- Blocks checkout of expired tools
- Supports CSV import of PMEL data
- Generates compliance reports

## Development

**Run Development Server:**
```bash
python run.py
```

**API Documentation:**
- Health check: `GET /api/health`
- API info: `GET /`

## CSV Import Formats

### Tools CSV
Expected columns (flexible naming):
- `tool_id` / `Tool_ID` / `ToolID`
- `name` / `Name` / `Tool_Name`
- `category` / `Category` / `Type`
- `manufacturer` / `Manufacturer`
- `model` / `Model`
- `serial_number` / `Serial_Number`

### PMEL Calibration CSV
Expected columns:
- `tool_id` / `Tool_ID`
- `calibration_date` / `Cal_Date`
- `expiration_date` / `Exp_Date`
- `certificate_number` / `Cert_Number`
- `calibration_facility` / `Facility`

## QR Code Integration

Tools and kits can generate QR codes containing:
```json
{
  "type": "tool",
  "tool_id": "100100001",
  "name": "Digital Multimeter",
  "location": "1001"
}
```

QR codes can be generated as:
- Base64 encoded images for web display
- PDF labels for printing
- Batch generation for multiple tools
