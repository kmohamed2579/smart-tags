# Smart Tags - QR Code Lost & Found System

A professional Flask-based web application for creating smart QR codes that help people recover lost items while protecting privacy.

## Features

- **Privacy-First Design**: Option to hide phone numbers; finders send messages through the system
- **Location Alerts**: Optional GPS location sharing when QR code is scanned
- **WhatsApp Integration**: Direct communication via WhatsApp for confirmations and alerts
- **Admin Dashboard**: Complete order management with stats, QR code access, and status tracking
- **Responsive Design**: Works beautifully on mobile and desktop
- **RTL Support**: Full Arabic language support with proper RTL layout

## Tech Stack

- **Backend**: Flask (Python 3.11+)
- **Database**: SQLite (easily upgradeable to PostgreSQL)
- **QR Generation**: `qrcode` + `pillow`
- **Frontend**: Vanilla HTML/CSS with CSS Variables for theming
- **Configuration**: Environment-based config management

## Quick Start

### Prerequisites

- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
cd QR

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file and configure
cp .env.example .env
# Edit .env with your settings

# Run the application
python app.py
```

The app will be available at `http://localhost:5000`

## Configuration

Create a `.env` file based on `.env.example`:

```env
FLASK_ENV=development
SECRET_KEY=your-secure-random-key-here
DATABASE_URL=sqlite:///database.db
PORT=5000

# Optional: WhatsApp Business API (for future integration)
WHATSAPP_API_TOKEN=
WHATSAPP_PHONE_ID=
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment mode (development/production/testing) | development |
| `SECRET_KEY` | Flask secret key for sessions | **Required in production** |
| `DATABASE_URL` | Database connection string | sqlite:///database.db |
| `PORT` | Server port | 5000 |

## Project Structure

```
QR/
├── app.py              # Application factory and routes
├── config.py           # Configuration management
├── models.py           # Database models (User, LocationPing)
├── services.py         # Business logic services
├── requirements.txt    # Python dependencies
├── .env.example        # Environment template
├── .gitignore          # Git ignore rules
├── static/
│   ├── style.css       # Main stylesheet with CSS variables
│   └── location_ping.js # Geolocation handling
├── templates/
│   ├── Landing_Page.html    # Marketing landing page
│   ├── onboarding.html      # User registration form
│   ├── success.html         # Success confirmation
│   ├── Finder_Page.html     # Finder view (QR scan result)
│   ├── message_sent.html    # Message confirmation
│   ├── error.html           # Error page
│   └── admin.html           # Admin dashboard
└── database.db         # SQLite database (auto-created)
```

## Key Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Landing page |
| `/onboarding.html` | GET | Registration form |
| `/generate_qr` | POST | Create QR code |
| `/finder/<user_id>` | GET | Finder page (QR scan target) |
| `/send_whatsapp_alert` | POST | Send secure message |
| `/ping_location` | POST | Receive GPS location |
| `/admin` | GET | Admin dashboard |
| `/toggle_complete/<id>` | GET | Toggle order status |
| `/delete_order/<id>` | GET | Delete order |
| `/health` | GET | Health check endpoint |

## Admin Dashboard Features

- **Statistics**: Real-time counts of pending/completed/total orders
- **Order Cards**: Complete user info with status badges
- **Actions**: WhatsApp confirmation, QR code view, status toggle, delete
- **Auto-sorting**: Pending orders first (newest first), then completed

## QR Code Flow

1. User fills onboarding form → `/generate_qr`
2. System creates user record + generates QR code image
3. QR code links to `/finder/<user_id>`
4. Finder scans QR → sees finder page
5. If number hidden: finder submits message → `/send_whatsapp_alert`
6. If number visible: direct call/WhatsApp buttons
7. If location enabled: browser prompts for GPS → `/ping_location`
8. Admin manages orders via `/admin`

## Deployment

### Production Checklist

- [ ] Set `FLASK_ENV=production`
- [ ] Generate strong `SECRET_KEY`
- [ ] Use PostgreSQL (`DATABASE_URL=postgresql://...`)
- [ ] Set up reverse proxy (nginx + gunicorn)
- [ ] Enable HTTPS
- [ ] Configure `SESSION_COOKIE_SECURE=True`
- [ ] Set up monitoring on `/health` endpoint

### Docker Example

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:create_app()"]
```

## Development

### Running Tests

```bash
# No tests yet - add pytest when needed
```

### Code Style

- Follow PEP 8
- Use type hints where helpful
- Keep functions small and focused

## Future Enhancements

- [ ] WhatsApp Business API integration for automated messages
- [ ] Email notifications for admins
- [ ] User authentication for admin panel
- [ ] Order history and analytics
- [ ] Multi-language support (i18n)
- [ ] PWA support for offline finder page
- [ ] Webhook system for integrations

## License

MIT License - feel free to use for your own projects!

---

Built with ❤️ for Smart Tags