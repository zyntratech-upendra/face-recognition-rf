"""
FastAPI Application for Digital Facial Recognition Attendance System
Production-ready implementation with proper error handling and async support
"""
import os
import io
import threading
import sqlite3
import datetime
import json
import shutil
import logging
from typing import Optional, List
from pathlib import Path

from fastapi import FastAPI, Request, Form, File, UploadFile, HTTPException, BackgroundTasks, Query
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import uvicorn

from model import train_model_background, extract_embedding_for_image, MODEL_PATH, load_model_if_exists, predict_with_model

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Application paths
APP_DIR = Path(__file__).parent.absolute()
DB_PATH = APP_DIR / "attendance.db"
DATASET_DIR = APP_DIR / "dataset"
DATASET_DIR.mkdir(exist_ok=True)

TRAIN_STATUS_FILE = APP_DIR / "train_status.json"

# Initialize FastAPI app
app = FastAPI(
    title="Digital Facial Recognition Attendance System",
    description="Automated attendance tracking using facial recognition",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))


# ---------- Database Helpers ----------
def get_db_connection():
    """Get database connection with proper error handling"""
    try:
        conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        raise


def init_db():
    """Initialize database tables"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS students (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        roll TEXT,
                        class TEXT,
                        section TEXT,
                        reg_no TEXT,
                        created_at TEXT
                    )""")
        c.execute("""CREATE TABLE IF NOT EXISTS attendance (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        student_id INTEGER,
                        name TEXT,
                        timestamp TEXT
                    )""")
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        raise


# Initialize database on startup
init_db()


# ---------- Train Status Helpers ----------
def write_train_status(status_dict: dict):
    """Write training status to file"""
    try:
        with open(TRAIN_STATUS_FILE, "w") as f:
            json.dump(status_dict, f)
    except Exception as e:
        logger.error(f"Error writing train status: {e}")


def read_train_status() -> dict:
    """Read training status from file"""
    try:
        if not TRAIN_STATUS_FILE.exists():
            return {"running": False, "progress": 0, "message": "Not trained"}
        with open(TRAIN_STATUS_FILE, "r") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error reading train status: {e}")
        return {"running": False, "progress": 0, "message": "Error reading status"}


# Ensure initial train status file exists
write_train_status({"running": False, "progress": 0, "message": "No training yet."})


# ---------- Routes ----------
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Dashboard homepage"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/attendance_stats")
async def attendance_stats():
    """Get attendance statistics for last 30 days"""
    try:
        conn = get_db_connection()
        df = pd.read_sql_query("SELECT timestamp FROM attendance", conn)
        conn.close()
        
        if df.empty:
            days = [(datetime.date.today() - datetime.timedelta(days=i)).strftime("%d-%b") 
                   for i in range(29, -1, -1)]
            return JSONResponse(content={"dates": days, "counts": [0] * 30})
        
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
        last_30 = [(datetime.date.today() - datetime.timedelta(days=i)) for i in range(29, -1, -1)]
        counts = [int(df[df['date'] == d].shape[0]) for d in last_30]
        dates = [d.strftime("%d-%b") for d in last_30]
        
        return JSONResponse(content={"dates": dates, "counts": counts})
    except Exception as e:
        logger.error(f"Error getting attendance stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/add_student", response_class=HTMLResponse)
async def add_student_page(request: Request):
    """Add student page"""
    return templates.TemplateResponse("add_student.html", {"request": request})


@app.post("/add_student")
async def add_student(
    name: str = Form(...),
    roll: Optional[str] = Form(None),
    class_name: Optional[str] = Form(None, alias="class"),  # "class" is reserved in Python
    sec: Optional[str] = Form(None),
    reg_no: Optional[str] = Form(None)
):
    """Add new student to database"""
    try:
        name = name.strip()
        if not name:
            raise HTTPException(status_code=400, detail="Name is required")
        
        conn = get_db_connection()
        c = conn.cursor()
        now = datetime.datetime.utcnow().isoformat()
        c.execute(
            "INSERT INTO students (name, roll, class, section, reg_no, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (name, roll.strip() if roll else None, class_name.strip() if class_name else None, 
             sec.strip() if sec else None, reg_no.strip() if reg_no else None, now)
        )
        sid = c.lastrowid
        conn.commit()
        conn.close()
        
        # Create dataset folder for this student
        student_folder = DATASET_DIR / str(sid)
        student_folder.mkdir(exist_ok=True)
        
        logger.info(f"Student added: {name} (ID: {sid})")
        return JSONResponse(content={"student_id": sid})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding student: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload_face")
async def upload_face(
    request: Request,
    student_id: str = Form(...),
    images: List[UploadFile] = File(...)
):
    """Upload face images for a student"""
    try:
        if not student_id:
            raise HTTPException(status_code=400, detail="student_id is required")
        
        if not images or len(images) == 0:
            raise HTTPException(status_code=400, detail="No images provided")
        
        folder = DATASET_DIR / student_id
        folder.mkdir(exist_ok=True)
        
        saved = 0
        for img_file in images:
            try:
                # Read file content
                contents = await img_file.read()
                
                if len(contents) == 0:
                    logger.warning(f"Skipping empty file: {img_file.filename}")
                    continue
                
                # Generate filename
                fname = f"{datetime.datetime.utcnow().timestamp():.6f}_{saved}.jpg"
                path = folder / fname
                
                # Save file
                with open(path, "wb") as f:
                    f.write(contents)
                saved += 1
            except Exception as e:
                logger.error(f"Error saving image {img_file.filename}: {e}")
        
        logger.info(f"Uploaded {saved} images for student {student_id}")
        return JSONResponse(content={"saved": saved})
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading face images: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/train_model")
async def train_model_route(background_tasks: BackgroundTasks):
    """Start model training in background"""
    try:
        status = read_train_status()
        if status.get("running"):
            return JSONResponse(
                content={"status": "already_running"},
                status_code=202
            )
        
        # Reset status
        write_train_status({"running": True, "progress": 0, "message": "Starting training"})
        
        # Start training in background thread
        def train_task():
            train_model_background(
                str(DATASET_DIR),
                lambda p, m: write_train_status({"running": True, "progress": p, "message": m})
            )
            write_train_status({"running": False, "progress": 100, "message": "Training complete"})
        
        thread = threading.Thread(target=train_task, daemon=True)
        thread.start()
        
        logger.info("Model training started")
        return JSONResponse(content={"status": "started"}, status_code=202)
    except Exception as e:
        logger.error(f"Error starting training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/train_status")
async def train_status():
    """Get current training status"""
    return JSONResponse(content=read_train_status())


@app.get("/mark_attendance", response_class=HTMLResponse)
async def mark_attendance_page(request: Request):
    """Mark attendance page"""
    return templates.TemplateResponse("mark_attendance.html", {"request": request})


@app.post("/recognize_face")
async def recognize_face(image: UploadFile = File(...)):
    """Recognize face from uploaded image and mark attendance if not already marked today"""
    try:
        # Read image content
        contents = await image.read()
        
        # Extract embedding
        emb = extract_embedding_for_image(io.BytesIO(contents))
        if emb is None:
            return JSONResponse(
                content={"recognized": False, "error": "no face detected"},
                status_code=200
            )
        
        # Load model and predict
        clf = load_model_if_exists()
        if clf is None:
            return JSONResponse(
                content={"recognized": False, "error": "model not trained"},
                status_code=200
            )
        
        pred_label, conf = predict_with_model(clf, emb)
        
        # Threshold confidence
        if conf < 0.5:
            return JSONResponse(
                content={"recognized": False, "confidence": float(conf)},
                status_code=200
            )
        
        # Find student name
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT name FROM students WHERE id=?", (int(pred_label),))
        row = c.fetchone()
        name = row[0] if row else "Unknown"
        
        # Check if attendance already marked today
        today = datetime.date.today().isoformat()
        c.execute(
            "SELECT id, timestamp FROM attendance WHERE student_id = ? AND date(timestamp) = ? ORDER BY timestamp DESC LIMIT 1",
            (int(pred_label), today)
        )
        existing = c.fetchone()
        
        if existing:
            # Attendance already marked today
            conn.close()
            logger.info(f"Attendance already marked today for: {name} (ID: {pred_label})")
            return JSONResponse(content={
                "recognized": True,
                "student_id": int(pred_label),
                "name": name,
                "confidence": float(conf),
                "already_marked": True,
                "marked_at": existing[1] if existing else None
            })
        
        # Mark new attendance
        ts = datetime.datetime.utcnow().isoformat()
        c.execute(
            "INSERT INTO attendance (student_id, name, timestamp) VALUES (?, ?, ?)",
            (int(pred_label), name, ts)
        )
        conn.commit()
        conn.close()
        
        logger.info(f"Attendance marked for: {name} (ID: {pred_label}, Confidence: {conf:.2f})")
        return JSONResponse(content={
            "recognized": True,
            "student_id": int(pred_label),
            "name": name,
            "confidence": float(conf),
            "already_marked": False,
            "marked_at": ts
        })
    except Exception as e:
        logger.exception("Error recognizing face")
        return JSONResponse(
            content={"recognized": False, "error": str(e)},
            status_code=500
        )


@app.get("/attendance_record", response_class=HTMLResponse)
async def attendance_record(request: Request, period: str = Query("all", regex="^(all|daily|weekly|monthly)$")):
    """Get attendance records with optional filtering"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        q = "SELECT id, student_id, name, timestamp FROM attendance"
        params = ()
        
        if period == "daily":
            today = datetime.date.today().isoformat()
            q += " WHERE date(timestamp) = ?"
            params = (today,)
        elif period == "weekly":
            start = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
            q += " WHERE date(timestamp) >= ?"
            params = (start,)
        elif period == "monthly":
            start = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
            q += " WHERE date(timestamp) >= ?"
            params = (start,)
        
        q += " ORDER BY timestamp DESC LIMIT 5000"
        c.execute(q, params)
        rows = c.fetchall()
        conn.close()
        
        # Convert rows to list of tuples
        records = [(r[0], r[1], r[2], r[3]) for r in rows]
        
        return templates.TemplateResponse(
            "attendance_record.html",
            {"request": request, "records": records, "period": period}
        )
    except Exception as e:
        logger.error(f"Error getting attendance records: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download_csv")
async def download_csv():
    """Download attendance records as CSV"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT id, student_id, name, timestamp FROM attendance ORDER BY timestamp DESC")
        rows = c.fetchall()
        conn.close()
        
        # Create CSV in memory
        output = io.StringIO()
        output.write("id,student_id,name,timestamp\n")
        for r in rows:
            output.write(f'{r[0]},{r[1]},"{r[2]}",{r[3]}\n')
        
        # Convert to bytes
        mem = io.BytesIO()
        mem.write(output.getvalue().encode("utf-8"))
        mem.seek(0)
        
        return StreamingResponse(
            mem,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=attendance.csv"}
        )
    except Exception as e:
        logger.error(f"Error generating CSV: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/students")
async def students_list():
    """Get list of all students"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT id, name, roll, class, section, reg_no, created_at FROM students ORDER BY id DESC")
        rows = c.fetchall()
        conn.close()
        
        data = [
            {
                "id": r[0],
                "name": r[1],
                "roll": r[2],
                "class": r[3],
                "section": r[4],
                "reg_no": r[5],
                "created_at": r[6]
            }
            for r in rows
        ]
        
        return JSONResponse(content={"students": data})
    except Exception as e:
        logger.error(f"Error getting students list: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/students/{sid}")
async def delete_student(sid: int):
    """Delete a student and associated data"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("DELETE FROM students WHERE id=?", (sid,))
        c.execute("DELETE FROM attendance WHERE student_id=?", (sid,))
        conn.commit()
        conn.close()
        
        # Delete dataset folder
        folder = DATASET_DIR / str(sid)
        if folder.exists() and folder.is_dir():
            shutil.rmtree(folder, ignore_errors=True)
        
        logger.info(f"Student {sid} deleted")
        return JSONResponse(content={"deleted": True})
    except Exception as e:
        logger.error(f"Error deleting student: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return JSONResponse(content={"status": "healthy", "service": "attendance-system"})


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting Digital Facial Recognition Attendance System")
    logger.info(f"Database: {DB_PATH}")
    logger.info(f"Dataset directory: {DATASET_DIR}")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down application")


if __name__ == "__main__":
    # Production configuration
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Set to False in production
        log_level="info",
        access_log=True
    )

