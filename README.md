# Digital Facial Recognition Attendance System

An advanced, automated attendance tracking system using facial recognition technology. Built with FastAPI for production-ready performance and scalability.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Requirements](#requirements)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Usage Guide](#usage-guide)
- [API Endpoints](#api-endpoints)
- [Configuration](#configuration)
- [Production Deployment](#production-deployment)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

The Digital Facial Recognition Attendance System is designed to track and manage attendance efficiently using facial recognition technology. Unlike traditional methods (manual registers or RFID cards), this system uses computer vision and AI to identify individuals in real-time, ensuring accuracy, security, and time-saving management.

### Applications

- 🏫 Schools, colleges, and universities
- 🏢 Corporate offices for employee tracking
- 🎓 Workshops, seminars, and training programs

## ✨ Features

### Core Features

- **Facial Recognition** 🔍: Utilizes AI and machine learning to detect and recognize faces in real-time. Each person is uniquely identified to prevent proxy attendance.
- **Automated Attendance Logging** ✅: Marks attendance automatically, eliminating manual entry errors.
- **Duplicate Prevention** 🚫: Prevents duplicate attendance entries for the same person on the same day.
- **Smart Recognition** 🤖: Automatically pauses after marking attendance and shows clear feedback messages.
- **Database Integration** 💾: Stores records securely in SQLite for easy retrieval, analysis, and reporting.
- **User Management** 👤: Admins can add, update, or remove users along with facial data.
- **Reporting & Analytics** 📊: Generates daily, weekly, or monthly attendance reports with visual graphs.
- **Modern Web Interface** 🖥️: Clean, responsive dashboard for managing attendance and viewing statistics.

### Technical Features

- **FastAPI Framework**: Modern, fast, async web framework with automatic API documentation
- **Production Ready**: Includes proper error handling, logging, and monitoring
- **Health Checks**: Built-in health check endpoint for monitoring
- **CORS Support**: Configurable CORS for frontend integration
- **Async Operations**: Non-blocking I/O for better performance
- **Type Safety**: Built-in validation and type hints

## 🛠️ Technology Stack

- **Backend Framework**: FastAPI 0.104.1
- **Server**: Uvicorn with Gunicorn support
- **Computer Vision**: OpenCV, MediaPipe
- **Machine Learning**: scikit-learn (RandomForestClassifier)
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla JS)
- **UI Framework**: Bootstrap 5
- **Charts**: Chart.js
- **Language**: Python 3.9+

## 📋 Requirements

- Python 3.9 or higher
- pip (Python package manager)
- Webcam (for face capture and recognition)
- Modern web browser with camera access

## 🚀 Installation

### Step 1: Clone or Download the Project

```bash
# If using git
git clone <repository-url>
cd Digital-Facial-Recognisation-Attendance-System

# Or download and extract the ZIP file
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Verify Installation

Ensure all packages are installed correctly:

```bash
python -c "import fastapi, cv2, mediapipe, sklearn; print('All dependencies installed!')"
```

## 🏃 Quick Start

### Development Mode

1. **Start the server**:
   ```bash
   python run.py
   ```

   Or directly with uvicorn:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Access the application**:
   - **Web Interface**: http://localhost:8000
   - **API Documentation**: http://localhost:8000/api/docs
   - **ReDoc**: http://localhost:8000/api/redoc
   - **Health Check**: http://localhost:8000/health

3. **Start using the system**:
   - Add students via the "Add Student" page
   - Capture 50 face images per student
   - Train the model from the dashboard
   - Mark attendance using the "Mark Attendance" page

## 📁 Project Structure

```
Digital-Facial-Recognisation-Attendance-System/
├── main.py                 # FastAPI application (main entry point)
├── model.py                # ML model functions (face detection, training)
├── run.py                  # Startup script
├── requirements.txt        # Python dependencies
├── gunicorn_config.py      # Gunicorn configuration for production
├── .gitignore             # Git ignore rules
├── README.md              # This file
│
├── attendance.db           # SQLite database (created automatically)
├── model.pkl              # Trained model (generated after training)
├── train_status.json      # Training status file
│
├── dataset/                # Student face images
│   └── {student_id}/      # Images organized by student ID
│       └── *.jpg
│
├── static/                 # Static files
│   ├── css/
│   │   └── style.css      # Main stylesheet
│   ├── js/
│   │   ├── dashboard.js   # Dashboard functionality
│   │   ├── camera_add_student.js  # Student capture logic
│   │   └── camera_mark.js # Attendance marking logic
│   └── images/
│       └── bg.png         # Background image (optional)
│
└── templates/             # HTML templates
    ├── index.html         # Dashboard
    ├── add_student.html   # Add student page
    ├── mark_attendance.html  # Mark attendance page
    └── attendance_record.html  # Attendance records page
```

## 📖 Usage Guide

### 1. Adding a Student

1. Navigate to **"Add Student"** from the dashboard
2. Fill in student information:
   - Full Name (required)
   - Roll Number (optional)
   - Registration Number (optional)
   - Class (optional)
   - Section (optional)
3. Click **"Save Info"**
4. Click **"Start Capture"** to begin capturing 50 face images
5. Position the student in front of the camera
6. Wait for automatic capture (50 images will be captured)
7. Click **"Complete"** when done

### 2. Training the Model

1. Go to the **Dashboard**
2. Ensure at least one student has been added with face images
3. Click **"Start Training"** button
4. Monitor the progress bar
5. Wait for training to complete (100%)
6. The model is now ready for recognition

### 3. Marking Attendance

1. Navigate to **"Mark Attendance"**
2. Click **"Start"** to begin recognition
3. Position the person in front of the camera
4. The system will:
   - Detect and recognize the face
   - Check if attendance is already marked today
   - Mark attendance if not already marked
   - Show success/error messages
   - Pause for 3 seconds after marking
5. Click **"Stop"** to end recognition

### 4. Viewing Records

1. Go to **"Records"** from the dashboard
2. Filter by period:
   - **All Time**: All attendance records
   - **Today**: Today's attendance
   - **This Week**: Last 7 days
   - **This Month**: Last 30 days
3. Download CSV for external analysis

## 📊 API Endpoints

### Web Pages

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard homepage |
| `/add_student` | GET | Add student page |
| `/mark_attendance` | GET | Mark attendance page |
| `/attendance_record` | GET | Attendance records page |

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/attendance_stats` | GET | Get attendance statistics (last 30 days) |
| `/add_student` | POST | Add new student |
| `/upload_face` | POST | Upload face images for a student |
| `/train_model` | GET | Start model training |
| `/train_status` | GET | Get training status |
| `/recognize_face` | POST | Recognize face and mark attendance |
| `/attendance_record?period={all\|daily\|weekly\|monthly}` | GET | Get attendance records with filtering |
| `/download_csv` | GET | Download attendance records as CSV |
| `/students` | GET | Get all students |
| `/students/{id}` | DELETE | Delete a student |
| `/health` | GET | Health check endpoint |

### Interactive API Documentation

FastAPI automatically generates interactive API documentation:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

## ⚙️ Configuration

### Environment Variables

Create a `.env` file (optional) in the project root:

```bash
HOST=0.0.0.0
PORT=8000
DEBUG=False
LOG_LEVEL=info
ALLOWED_ORIGINS=*
```

### CORS Configuration

For production, update CORS settings in `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Database

The system uses SQLite by default. The database is automatically created on first run.

**Note**: For production with high concurrency, consider migrating to PostgreSQL.

## 🚀 Production Deployment

### Using Gunicorn

```bash
gunicorn main:app -c gunicorn_config.py
```

### Using Systemd (Linux)

Create `/etc/systemd/system/attendance-system.service`:

```ini
[Unit]
Description=Digital Facial Recognition Attendance System
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/path/to/app
ExecStart=/usr/local/bin/gunicorn main:app -c gunicorn_config.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
sudo systemctl enable attendance-system
sudo systemctl start attendance-system
```

### Using Nginx as Reverse Proxy

Example Nginx configuration:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /path/to/app/static;
    }
}
```

### Monitoring

#### Health Check

```bash
curl http://localhost:8000/health
```

#### Logs

Logs are output to stdout/stderr. For production, configure log rotation:

```bash
# Using logrotate
/path/to/app/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
}
```

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
# Windows
netstat -ano | findstr :8000

# Linux/Mac
lsof -i :8000

# Kill process (replace <PID> with actual process ID)
# Windows
taskkill /PID <PID> /F

# Linux/Mac
kill -9 <PID>
```

### Database Locked

- Ensure only one instance of the application is running
- For production with multiple workers, consider using PostgreSQL
- Check file permissions on `attendance.db`

### Model Not Training

- Verify that students have been added
- Check that images exist in the `dataset/{student_id}/` folders
- Review server logs for error messages
- Ensure sufficient disk space is available
- Check that at least one student has face images captured

### Camera Not Working

- Grant camera permissions in your browser
- Check if another application is using the camera
- Try a different browser
- Verify camera drivers are installed

### Face Not Recognized

- Ensure the model has been trained
- Check that the person was added to the system
- Verify sufficient face images (50 recommended) were captured
- Ensure good lighting conditions
- Try repositioning the person in front of the camera

### Static Files Not Loading

- Verify static files are in the `static/` directory
- Check that the static mount is correct in `main.py`
- Clear browser cache
- Check browser console for errors

## 📝 Important Notes

- **Model Training**: Runs in a background thread. Monitor progress via the dashboard or `/train_status` endpoint.
- **Face Images**: Stored in `dataset/{student_id}/` directory, organized by student ID.
- **Trained Model**: Saved as `model.pkl` in the root directory.
- **Database**: SQLite database (`attendance.db`) is created automatically.
- **Attendance Duplicates**: The system prevents duplicate attendance entries for the same person on the same day.
- **Recognition Pause**: After marking attendance, the system pauses for 3 seconds before resuming.

## 🔒 Security Considerations

- Change default CORS settings for production
- Use HTTPS in production environments
- Implement authentication/authorization if needed
- Regularly backup the database
- Secure the dataset folder containing face images
- Consider encrypting sensitive student data

## 💡 Benefits

- ✅ Reduces manual effort & paperwork
- ✅ Ensures accuracy & prevents fraudulent attendance
- ✅ Provides real-time data & analytics
- ✅ Scalable for institutions of any size
- ✅ Prevents duplicate attendance entries
- ✅ Modern, clean user interface
- ✅ Production-ready with proper error handling

## 📄 License

Same as the original project.

## 🤝 Contributing

Contributions are welcome! Please ensure code follows FastAPI best practices and includes proper error handling.

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review server logs for error messages
3. Verify all dependencies are installed correctly
4. Ensure Python 3.9+ is installed
5. Check that all required files are in place

---

**Built with ❤️ using FastAPI, OpenCV, and MediaPipe**
