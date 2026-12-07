from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import get_db, Base, engine, SessionLocal
from app.models.models import Service
from app.routes.voice import router as voice_router


def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        cols = {c.name for c in Service.__table__.columns}
        default_services = [
            ("General Service", 999.0),
            ("Oil Change", 499.0),
            ("Wash & Polish", 299.0),
            ("Brake Service", 599.0),
            ("Chain & Sprocket", 799.0),
            ("Full Inspection", 1299.0),
        ]
        for name, cost in default_services:
            if not db.query(Service).filter_by(service_name=name).first():
                payload = {
                    k: v
                    for k, v in [
                        ("service_name", name),
                        ("price", cost),
                        ("estimated_price", cost),
                        ("is_active", True),
                    ]
                    if k in cols
                }
                db.add(Service(**payload))
        db.commit()
    finally:
        db.close()


init_db()

app = FastAPI(title="ABC Bike Service Centre - AI Voice Booking API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(voice_router)


@app.get("/")
def root():
    return {"business": "ABC Bike Service Centre", "status": "online"}


@app.get("/health/db")
def check_db(db: Session = Depends(get_db)):
    services_count = db.execute(text("SELECT COUNT(*) FROM services")).scalar()
    return {"database": "connected", "seeded_services": services_count}