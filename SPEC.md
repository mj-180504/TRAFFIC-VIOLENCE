# AI-Based Wrong-Way Traffic Offense Detection System

## Project Overview

**Project Name:** Wrong-Way Detector
**Project Type:** Full-stack Computer Vision Application
**Core Functionality:** Automated detection of wrong-way driving violations from traffic CCTV footage with evidence capture and admin dashboard
**Target Users:** Traffic law enforcement agencies, traffic management centers, security operators

---

## Tech Stack

- **Computer Vision:** OpenCV, YOLOv8 (Ultralytics), Python
- **OCR:** Tesseract OCR for number plate recognition
- **Backend:** FastAPI (Python)
- **Database:** PostgreSQL with SQLAlchemy ORM
- **Frontend:** React + Vite + TailwindCSS
- **File Storage:** Local filesystem with organized directory structure

---

## UI/UX Specification

### Color Palette
- **Primary:** #1E3A5F (Deep Navy Blue)
- **Secondary:** #2D5A87 (Steel Blue)
- **Accent:** #FF6B35 (Warning Orange - for violations)
- **Success:** #28A745 (Green)
- **Danger:** #DC3545 (Red)
- **Background:** #F8FAFC (Light Gray)
- **Card Background:** #FFFFFF
- **Text Primary:** #1F2937
- **Text Secondary:** #6B7280

### Typography
- **Font Family:** "Inter", system-ui, sans-serif
- **Headings:** Bold, 24px-32px
- **Body:** Regular, 14px-16px
- **Labels:** Medium, 12px-14px

### Layout Structure
- **Header:** Fixed top navigation with logo, title, user info
- **Sidebar:** Left navigation for dashboard sections (280px width)
- **Main Content:** Fluid width with max-width 1400px
- **Responsive:** Desktop-first, collapse sidebar on tablet (<1024px)

### Pages

#### 1. Dashboard (Home)
- Statistics cards: Total violations, Today violations, Processing videos
- Recent violations table with quick actions
- Quick upload button

#### 2. Video Upload
- Drag-and-drop zone for video files
- Progress indicator during upload
- Video metadata display (duration, resolution)
- Road direction configuration (entry/exit points)

#### 3. Violations List
- Filterable/searchable table
- Columns: ID, Timestamp, Video, Direction, Plate Number, Status
- Pagination (20 per page)
- Export to CSV

#### 4. Violation Detail
- Full violation evidence: captured frames
- Video playback at violation moment
- Vehicle metadata
- Number plate recognition result (if available)
- Manual review actions

### Components

#### Cards
- Border radius: 12px
- Shadow: 0 4px 6px rgba(0,0,0,0.05)
- Padding: 24px

#### Buttons
- Primary: Navy background, white text
- Secondary: White background, navy border
- Danger: Red background for critical actions
- Border radius: 8px
- Hover: Slight darken effect

#### Tables
- Striped rows (alternating #F9FAFB)
- Hover effect on rows
- Sticky header

#### Status Badges
- Pending: Yellow background
- Confirmed: Green background
- False Positive: Gray background

---

## Functionality Specification

### Core Features

#### 1. Video Upload & Processing
- Accept video formats: MP4, AVI, MOV, MKV
- Maximum file size: 500MB
- Store original videos in `/uploads/videos/`
- Process video frame-by-frame using OpenCV

#### 2. Vehicle Detection
- Use YOLOv8n (nano) for real-time detection
- Detect vehicle classes: car, truck, bus, motorcycle
- Minimum confidence threshold: 0.5
- Draw bounding boxes on detected vehicles

#### 3. Vehicle Tracking
- Use SORT (Simple Online and Realtime Tracking) algorithm
- Track vehicle trajectory across frames
- Store position history for direction calculation

#### 4. Wrong-Way Detection
- Define road direction using user-configured entry/exit points
- Calculate vehicle movement vector
- Flag vehicles moving against defined direction
- Require minimum 10 consecutive frames in wrong direction

#### 5. Evidence Capture
- Capture violation frames (3 frames: before, during, after)
- Save frames as JPEG to `/uploads/violations/`
- Store violation metadata in database
- Generate thumbnail for quick preview

#### 6. Number Plate Recognition (Optional)
- Use OCR with Tesseract
- Process violation frame crop
- Extract alphanumeric characters
- Store recognized plate (may require manual verification)

### User Interactions

#### Admin Actions
- Upload new traffic video
- Configure road direction (draw entry/exit points on video)
- View violation list with filters
- Search by date, plate number, video
- Mark violation as confirmed/false positive
- Delete false violations

### Data Models

#### Video
```
- id: UUID
- filename: string
- original_name: string
- file_path: string
- duration: float
- resolution: string
- upload_date: datetime
- status: enum (processing, completed, failed)
- road_direction: json (entry/exit points)
```

#### Violation
```
- id: UUID
- video_id: FK to Video
- timestamp: datetime (in video)
- frame_number: integer
- direction: string (wrong_way)
- vehicle_class: string
- confidence: float
- evidence_frames: json (paths to 3 frames)
- thumbnail_path: string
- plate_number: string (nullable)
- plate_confidence: float (nullable)
- status: enum (pending, confirmed, false_positive)
- created_at: datetime
- updated_at: datetime
```

---

## Acceptance Criteria

### Visual Checkpoints
- [ ] Dashboard loads with statistics cards
- [ ] Video upload shows drag-drop zone
- [ ] Violations table displays with pagination
- [ ] Violation detail shows evidence frames
- [ ] Responsive layout works on different screen sizes

### Functional Checkpoints
- [ ] Video uploads successfully to server
- [ ] Vehicle detection runs on uploaded video
- [ ] Wrong-way violations are detected and logged
- [ ] Evidence frames are captured and stored
- [ ] Violations appear in admin dashboard
- [ ] Filter/search works correctly
- [ ] Database persists all violation data

### Performance Criteria
- [ ] Video processing: >10 FPS on standard hardware
- [ ] Detection latency: <100ms per frame
- [ ] UI response: <200ms for interactions

---

## Project Structure

```
wrong-way-detector/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── video.py
│   │   │   └── violation.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── video.py
│   │   │   └── violation.py
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── videos.py
│   │   │   └── violations.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── detector.py
│   │   │   ├── tracker.py
│   │   │   └── ocr.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── helpers.py
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── index.css
│   │   ├── api/
│   │   │   └── client.js
│   │   ├── components/
│   │   │   ├── Layout.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   └── ...
│   │   └── pages/
│   │       ├── Dashboard.jsx
│   │       ├── Upload.jsx
│   │       ├── Violations.jsx
│   │       └── ViolationDetail.jsx
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
└── README.md
```
