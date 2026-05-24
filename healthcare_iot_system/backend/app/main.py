from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from app.routes import auth, patient, hospital, pharmacy, iot, chatbot
from app.config import settings

BASE_DIR = Path(__file__).resolve().parents[2]
PATIENT_FRONTEND_DIR = BASE_DIR / "frontend" / "patient"
HOSPITAL_FRONTEND_DIR = BASE_DIR / "frontend" / "hospital"
PHARMACY_FRONTEND_DIR = BASE_DIR / "frontend" / "pharmacy"
AUTH_FRONTEND_DIR = BASE_DIR / "frontend" / "auth"

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Healthcare IoT System - Save Lives with Smart Health Monitoring",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(patient.router)
app.include_router(hospital.router)
app.include_router(pharmacy.router)
app.include_router(iot.router)
app.include_router(chatbot.router)

app.mount(
    "/patient-static",
    StaticFiles(directory=PATIENT_FRONTEND_DIR / "static"),
    name="patient-static",
)
app.mount(
    "/hospital-static",
    StaticFiles(directory=HOSPITAL_FRONTEND_DIR / "static"),
    name="hospital-static",
)
app.mount(
    "/pharmacy-static",
    StaticFiles(directory=PHARMACY_FRONTEND_DIR / "static"),
    name="pharmacy-static",
)
app.mount(
    "/auth-static",
    StaticFiles(directory=AUTH_FRONTEND_DIR / "static"),
    name="auth-static",
)

# Root endpoint
@app.get("/")
async def root():
    return RedirectResponse(url="/login")

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": str(__import__('datetime').datetime.now())
    }

@app.get("/patient-dashboard", response_class=HTMLResponse)
async def patient_dashboard():
    html = (PATIENT_FRONTEND_DIR / "templates" / "index.html").read_text(encoding="utf-8")
    html = html.replace(
        "{{ url_for('static', filename='patient-style.css') }}",
        "/patient-static/patient-style.css",
    )
    html = html.replace(
        "{{ url_for('static', filename='patient-script.js') }}",
        "/patient-static/patient-script.js",
    )
    return HTMLResponse(html)

@app.get("/login", response_class=HTMLResponse)
async def login_page():
    return HTMLResponse((AUTH_FRONTEND_DIR / "login.html").read_text(encoding="utf-8"))

@app.get("/interface", response_class=HTMLResponse)
async def interface_page():
    return HTMLResponse((AUTH_FRONTEND_DIR / "interface.html").read_text(encoding="utf-8"))

@app.get("/hospital-dashboard", response_class=HTMLResponse)
async def hospital_dashboard():
    html = (HOSPITAL_FRONTEND_DIR / "templates" / "index.html").read_text(encoding="utf-8")
    html = html.replace(
        "{{ url_for('static', filename='hospital-style.css') }}",
        "/hospital-static/hospital-style.css",
    )
    html = html.replace(
        "{{ url_for('static', filename='hospital-script.js') }}",
        "/hospital-static/hospital-script.js",
    )
    return HTMLResponse(html)

@app.get("/pharmacy-dashboard", response_class=HTMLResponse)
async def pharmacy_dashboard():
    html = (PHARMACY_FRONTEND_DIR / "templates" / "index.html").read_text(encoding="utf-8")
    html = html.replace(
        "{{ url_for('static', filename='pharmacy-style.css') }}",
        "/pharmacy-static/pharmacy-style.css",
    )
    html = html.replace(
        "{{ url_for('static', filename='pharmacy-script.js') }}",
        "/pharmacy-static/pharmacy-script.js",
    )
    return HTMLResponse(html)

# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
