# Wrong-Way Traffic Offense Detection System

An AI-powered system that automatically detects wrong-way driving violations from traffic CCTV footage, extracts evidence, and provides an admin dashboard for review and management.

## Features

### Core Features
- **Video Upload**: Support for MP4, AVI, MOV, MKV, WebM formats (up to 500MB)
- **Vehicle Detection**: YOLOv8-based real-time vehicle detection
- **Vehicle Tracking**: Track vehicles across frames using SORT algorithm
- **Wrong-Way Detection**: Automatically detect vehicles moving against traffic direction
- **Evidence Capture**: Extract and store violation frames automatically
- **Number Plate Recognition**: OCR-based plate detection (optional)

### Advanced Features
- **Real-Time Camera Integration**: RTSP live camera feed support
- **Cloud Storage**: AWS S3 integration for scalable storage
- **Authentication**: JWT-based admin login with role-based access
- **Notifications**: SMS (Twilio) and Email (SMTP) alerts
- **PDF Reports**: Generate violation reports
- **Analytics Dashboard**: Heatmaps, peak hours analysis, performance metrics
- **Logging & Monitoring**: Track processing time, FPS, and errors

## Tech Stack

### Backend
- **FastAPI**: Python web framework
- **PostgreSQL**: Database
- **YOLOv8**: Vehicle detection (Ultralytics)
- **OpenCV**: Video processing
- **SQLAlchemy**: ORM
- **JWT**: Authentication
- **Boto3**: AWS S3
- **Twilio**: SMS notifications

### Frontend
- **React**: UI framework
- **Vite**: Build tool
- **TailwindCSS**: Styling
- **Axios**: HTTP client
- **Lucide React**: Icons
- **Date-fns**: Date formatting

## Project Structure

```
wrong-way-detector/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration settings
│   │   ├── database.py         # Database connection
│   │   ├── models/             # SQLAlchemy models
│   │   │   ├── video.py
│   │   │   └── violation.py
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── routers/            # API endpoints
│   │   │   ├── videos.py
│   │   │   ├── violations.py
│   │   │   ├── analytics.py
│   │   │   └── cameras.py
│   │   └── services/           # Business logic
│   │       ├── detector.py     # YOLO detection
│   │       ├── tracker.py      # Vehicle tracking
│   │       ├── ocr.py         # Number plate OCR
│   │       ├── camera.py      # RTSP streams
│   │       ├── auth.py        # JWT authentication
│   │       ├── storage.py     # AWS S3 storage
│   │       ├── notification.py # SMS/Email
│   │       └── monitoring.py  # Logging
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── api/client.js
│   │   ├── components/
│   │   │   ├── Layout.jsx
│   │   │   └── Sidebar.jsx
│   │   └── pages/
│   │       ├── Dashboard.jsx
│   │       ├── Upload.jsx
│   │       ├── Violations.jsx
│   │       ├── ViolationDetail.jsx
│   │       └── Videos.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
└── README.md
```

## Prerequisites

1. **Python 3.9+**
2. **Node.js 18+**
3. **PostgreSQL 14+**
4. **Tesseract OCR** (optional, for number plate recognition)

## Setup Instructions

### 1. Database Setup

Create a PostgreSQL database:
```sql
CREATE DATABASE wrongway_detector;
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
 Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file and configure
cp .env.example .env
# Edit .env with your database credentials

# Run the server
python -m uvicorn app.main:app --reload
```

The backend will start at `http://localhost:8000`

### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will start at `http://localhost:3000`

## Environment Variables

### Backend (.env)
```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/wrongway_detector
DEBUG=True
SECRET_KEY=your-secret-key

# File Storage
UPLOAD_DIR=./uploads
VIDEOS_DIR=./uploads/videos
VIOLATIONS_DIR=./uploads/violations

# YOLO Settings
YOLO_MODEL=yolov8n.pt
CONFIDENCE_THRESHOLD=0.5

# OCR Settings
TESSERACT_CMD=tesseract

# AWS S3 (optional)
AWS_ACCESS_KEY=your-access-key
AWS_SECRET_KEY=your-secret-key
S3_BUCKET=wrong-way-violations
CLOUDFRONT_URL=https://your-cloudfront.cloudfront.net

# Twilio SMS (optional)
TWILIO_SID=your-twilio-sid
TWILIO_TOKEN=your-twilio-token
TWILIO_PHONE=+1234567890

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=noreply@yourdomain.com
```

## API Endpoints

### Videos
- `POST /api/videos/upload` - Upload video
- `GET /api/videos` - List videos
- `GET /api/videos/{id}` - Get video details
- `GET /api/videos/{id}/violations` - Get video violations
- `DELETE /api/videos/{id}` - Delete video

### Violations
- `GET /api/violations` - List violations
- `GET /api/violations/stats` - Get statistics
- `GET /api/violations/{id}` - Get violation details
- `PATCH /api/violations/{id}` - Update violation
- `POST /api/violations/{id}/confirm` - Confirm violation
- `POST /api/violations/{id}/false-positive` - Mark as false positive
- `DELETE /api/violations/{id}` - Delete violation

### Analytics
- `GET /api/analytics/dashboard` - Dashboard data
- `GET /api/analytics/heatmap` - Violation heatmap
- `GET /api/analytics/peak-hours` - Peak violation hours
- `GET /api/analytics/performance` - System performance metrics

### Cameras
- `GET /api/cameras` - List cameras
- `POST /api/cameras` - Add camera
- `GET /api/cameras/{id}` - Get camera details
- `POST /api/cameras/{id}/start` - Start camera
- `POST /api/cameras/{id}/stop` - Stop camera
- `DELETE /api/cameras/{id}` - Delete camera
- `GET /api/cameras/{id}/frame` - Get live frame

## Usage

### 1. Upload a Video
Navigate to Upload page and drag-drop a traffic video

### 2. Processing
The system will automatically process the video and detect violations

### 3. View Violations
Check the Violations page to see detected wrong-way events

### 4. Review
Click on each violation to view evidence and confirm/reject

### 5. Export
Violations can be filtered and exported as needed

### 6. Real-Time Monitoring
Add RTSP cameras for continuous monitoring

## Detection Logic

1. **Vehicle Detection**: YOLOv8 identifies vehicles (cars, trucks, buses, motorcycles)
2. **Tracking**: Vehicles are tracked across frames to establish trajectory
3. **Direction Analysis**: Movement vector is calculated and compared against expected direction
4. **Violation Trigger**: If a vehicle moves against traffic for 10+ consecutive frames, it's flagged
5. **Evidence Capture**: Frames showing the violation are captured and stored

## Configuration

### Road Direction

The system can be configured with road direction by specifying entry and exit points:
```json
{
  "entry_points": [[100, 400], [200, 400]],
  "exit_points": [[300, 100], [400, 100]]
}
```

This helps the system understand the expected traffic flow and detect wrong-way driving more accurately.

### RTSP Camera

Add a camera for real-time monitoring:
```json
{
  "rtsp_url": "rtsp://camera-ip:554/stream",
  "name": "Highway North",
  "location": "Highway 101 Mile 45",
  "expected_direction_x": 0.0,
  "expected_direction_y": 1.0
}
```

## License

MIT
#   T R A F F I C - V I O L E N C E  
 