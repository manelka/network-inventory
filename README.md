# Network Device Inventory Management System

A comprehensive web application for managing network devices with real-time monitoring, audit logging, and modern user interface.

## 🚀 Features

### Core Functionality
- **Device Onboarding**: Add network devices with comprehensive metadata
- **Inventory Management**: View, search, and manage all network devices
- **Real-time Monitoring**: Ping/echo devices to check network reachability
- **Device Search**: Search by hostname, IP address, location, or description
- **Device Editing**: Update device information with full audit trail

### Monitoring & Analytics
- **Ping Monitoring**: Individual and bulk ping operations
- **Reachability Status**: Real-time device status tracking
- **Response Time Tracking**: Monitor network performance
- **Dashboard Statistics**: Overview of network health

### Audit & Security
- **Comprehensive Audit Logging**: Track all user actions and system events
- **Admin Dashboard**: View and filter audit logs
- **User Activity Tracking**: Monitor who did what and when
- **Data Export**: Export device lists and audit logs

### User Experience
- **Modern Responsive UI**: Works on desktop, tablet, and mobile
- **Real-time Updates**: Live status updates and notifications
- **Search & Filtering**: Advanced search capabilities
- **Bulk Operations**: Perform actions on multiple devices

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework for Python
- **SQLAlchemy**: SQL toolkit and ORM
- **SQLite**: Lightweight database (production-ready)
- **Pydantic**: Data validation using Python type annotations
- **icmplib**: ICMP ping implementation
- **Uvicorn**: ASGI server

### Frontend
- **HTML5/CSS3**: Modern web standards
- **Vanilla JavaScript**: No framework dependencies
- **Responsive Design**: Mobile-first approach
- **Modern UI Components**: Custom CSS framework

### Features
- **RESTful API**: Well-documented API endpoints
- **Automatic Database Schema**: Auto-creation of tables
- **Input Validation**: Server-side and client-side validation
- **Error Handling**: Comprehensive error management
- **Logging**: Structured logging throughout the application

## 📋 Requirements

- Python 3.8+
- Administrative/root privileges (for ICMP ping operations)

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd network-inventory

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Edit `.env` file for custom configuration:

```env
DATABASE_URL=sqlite:///./network_inventory.db
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
PING_INTERVAL_MINUTES=5
```

### 3. Run the Application

```bash
# Start the application
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Or use the startup script
python run.py
```

### 4. Access the Application

- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs
- **Alternative API Docs**: http://localhost:8000/api/redoc

## 📱 Usage Guide

### Adding Devices

1. Click "Add Device" button on dashboard or devices page
2. Fill in required fields:
   - **Hostname**: Device hostname (required)
   - **IP Address**: IPv4 or IPv6 address (required)
   - **Device Type**: Router, Switch, Firewall, etc. (required)
3. Optional fields:
   - Vendor, Model, OS Version
   - Location, Description
   - Management Port, SNMP Community

### Managing Devices

- **View All Devices**: Navigate to Devices page
- **Search Devices**: Use search box to find devices by hostname, IP, location
- **Edit Device**: Click Edit button on any device
- **Delete Device**: Click Delete button (requires confirmation)
- **Ping Device**: Click Ping button to test reachability

### Monitoring

- **Individual Ping**: Use ping button on specific devices
- **Bulk Ping**: Click "Ping All Devices" to test all devices
- **Status Tracking**: Green = Online, Red = Offline
- **Response Times**: View ping response times
- **Dashboard Stats**: Overview of network health

### Audit Logs

- **View Logs**: Navigate to Audit Logs page
- **Filter Logs**: Filter by action, user, time range
- **Search Logs**: Search through log descriptions
- **Export Logs**: Download audit logs as CSV
- **Log Details**: Click on any log entry for detailed view

## 🔧 API Endpoints

### Device Management
- `GET /api/devices/` - List all devices
- `POST /api/devices/` - Create new device
- `GET /api/devices/{id}` - Get device details
- `PUT /api/devices/{id}` - Update device
- `DELETE /api/devices/{id}` - Delete device
- `GET /api/devices/search?q={query}` - Search devices
- `POST /api/devices/{id}/ping` - Ping specific device
- `POST /api/devices/ping-all` - Ping all devices

### Statistics
- `GET /api/devices/stats` - Get device statistics
- `GET /api/devices/reachable/list` - List reachable devices
- `GET /api/devices/unreachable/list` - List unreachable devices

### Audit Logs
- `GET /api/audit/logs` - Get audit logs
- `GET /api/audit/logs/device/{id}` - Get device-specific logs
- `GET /api/audit/stats` - Get audit statistics
- `DELETE /api/audit/logs/cleanup` - Clean up old logs

## 🏗️ Project Structure

```
network-inventory/
├── app/
│   ├── api/                    # API endpoints
│   │   ├── devices.py         # Device management endpoints
│   │   └── audit.py           # Audit log endpoints
│   ├── core/                  # Core functionality
│   │   └── database.py        # Database configuration
│   ├── crud/                  # Database operations
│   │   ├── device.py          # Device CRUD operations
│   │   ├── audit_log.py       # Audit log CRUD operations
│   │   └── user.py            # User CRUD operations
│   ├── models/                # Database models
│   │   ├── device.py          # Device model
│   │   ├── audit_log.py       # Audit log model
│   │   └── user.py            # User model
│   ├── schemas/               # Pydantic schemas
│   │   ├── device.py          # Device schemas
│   │   ├── audit_log.py       # Audit log schemas
│   │   └── user.py            # User schemas
│   ├── services/              # Business logic
│   │   ├── ping_service.py    # Ping/monitoring service
│   │   └── audit_service.py   # Audit logging service
│   ├── static/                # Static files
│   │   ├── style.css          # CSS styles
│   │   └── app.js             # JavaScript application
│   ├── templates/             # HTML templates
│   │   ├── base.html          # Base template
│   │   ├── index.html         # Dashboard
│   │   ├── devices.html       # Devices page
│   │   └── audit.html         # Audit logs page
│   └── main.py                # FastAPI application
├── requirements.txt           # Python dependencies
├── .env                       # Environment configuration
├── run.py                     # Startup script
└── README.md                  # This file
```

## 🔐 Security Considerations

### For Production Deployment

1. **Change Default Secret Key**: Update `SECRET_KEY` in `.env`
2. **Database Security**: Use PostgreSQL or MySQL for production
3. **HTTPS**: Deploy behind reverse proxy with SSL/TLS
4. **Network Security**: Restrict access to management network
5. **User Authentication**: Implement proper user authentication
6. **Input Validation**: All inputs are validated on server side
7. **SQL Injection Protection**: Using SQLAlchemy ORM
8. **CORS Configuration**: Configure appropriate CORS settings

### Permissions

The application requires administrative privileges on Linux/Unix systems to perform ICMP ping operations. This is handled by the `icmplib` library.

## 🚀 Deployment Options

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Systemd Service

```ini
[Unit]
Description=Network Device Inventory
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/network-inventory
ExecStart=/usr/bin/python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

### Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support, please:
1. Check the API documentation at `/api/docs`
2. Review the audit logs for system events
3. Check application logs for errors
4. Ensure proper network permissions for ping operations

## 🔄 Version History

- **v1.0.0** (Current)
  - Initial release with full feature set
  - Device management and monitoring
  - Comprehensive audit logging
  - Modern responsive web interface
  - RESTful API with documentation

## 🎯 Future Enhancements

- User authentication and role-based access control
- SNMP monitoring integration
- Network topology visualization
- Email/SMS alerting for device failures
- Advanced reporting and analytics
- Mobile application
- Integration with network management platforms
