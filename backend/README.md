# TC-Max Backend API

A Flask-based REST API for tool inventory management, calibration tracking, and work order management.

## Features

- **Tool Management**: CRUD operations for tools with 9-digit identifiers (4-digit location + 5-digit tool ID)
- **User Management**: User accounts with 10-digit EDIPI identifiers
- **Calibration Tracking**: PMEL 00-20-14 compliant calibration management
- **Check-in/Check-out**: Tool transaction tracking with overdue monitoring
- **Kit Builder**: Create and manage tool kits for work orders
- **QR Code Generation**: Generate QR codes and printable labels for tools
- **CSV Import**: Import tool inventory and PMEL calibration data
- **Notifications**: System notifications for kit readiness, overdue tools, etc.

## Database Schema

The system uses a 7-table PostgreSQL database:

1. **Tools** - Core tool inventory with location codes and calibration requirements
2. **Users** - System users with EDIPI identifiers and roles
3. **Calibrations** - PMEL calibration records with expiration tracking
4. **Transactions** - Check-in/out history and current tool assignments
5. **WorkOrders** - Scheduled maintenance and inspection jobs
6. **Kits** - Tool groupings for specific work orders
7. **Notifications** - System alerts and user notifications

## API Endpoints

### Tools
- `GET /api/tools` - List all tools with filtering options
- `POST /api/tools` - Create a new tool
- `GET /api/tools/{tool_id}` - Get specific tool details
- `PUT /api/tools/{tool_id}` - Update tool information
- `DELETE /api/tools/{tool_id}` - Delete a tool
- `GET /api/tools/{tool_id}/qr` - Generate QR code for tool
- `GET /api/tools/available` - Get tools available for checkout
- `GET /api/tools/expired-calibration` - Get tools with expired calibration

### Users
- `GET /api/users` - List all users
- `POST /api/users` - Create a new user
- `GET /api/users/{edipi}` - Get user by EDIPI
- `PUT /api/users/{edipi}` - Update user information

### Transactions
- `GET /api/transactions` - List all transactions
- `POST /api/transactions/checkout` - Check out a tool
- `POST /api/transactions/checkin` - Check in a tool
- `GET /api/transactions/overdue` - Get overdue checkouts
- `GET /api/transactions/active-checkouts` - Get active checkouts

### Calibration
- `GET /api/calibration` - List calibration records
- `POST /api/calibration` - Create calibration record
- `POST /api/calibration/import-pmel` - Import PMEL CSV data
- `GET /api/calibration/expired` - Get expired calibrations
- `GET /api/calibration/due-soon` - Get calibrations due soon

### Work Orders
- `GET /api/workorders` - List work orders
- `POST /api/workorders` - Create work order
- `GET /api/workorders/{work_order_number}` - Get specific work order
- `PUT /api/workorders/{work_order_number}` - Update work order

### Kits
- `GET /api/kits` - List all kits
- `POST /api/kits` - Create a new kit
- `GET /api/kits/{kit_number}` - Get kit with tools
- `POST /api/kits/{kit_number}/tools` - Add tool to kit
- `DELETE /api/kits/{kit_number}/tools/{tool_id}` - Remove tool from kit
- `POST /api/kits/{kit_number}/prepare` - Mark kit as ready
- `POST /api/kits/{kit_number}/checkout` - Check out kit to user

### Notifications
- `GET /api/notifications` - List notifications
- `POST /api/notifications` - Create notification
- `POST /api/notifications/{id}/read` - Mark as read
- `POST /api/notifications/{id}/acknowledge` - Mark as acknowledged
- `POST /api/notifications/kit-ready` - Create kit ready notification

## Installation

1. **Install Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Set up Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

3. **Initialize Database**
   ```bash
   python run.py  # Creates tables automatically
   ```

4. **Seed Sample Data** (Optional)
   ```bash
   python seed_data.py
   ```

## Configuration

Environment variables in `.env`:

- `DATABASE_URL` - PostgreSQL connection string
- `FLASK_ENV` - Environment (development/production)
- `FLASK_DEBUG` - Enable debug mode
- `SECRET_KEY` - Flask secret key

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
