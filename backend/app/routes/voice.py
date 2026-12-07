from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Service, Appointment
from app.services.booking_engine import get_available_slots, create_atomic_booking

router = APIRouter(prefix="/api/voice", tags=["AI Voice Agent Tools"])

class CheckSlotsRequest(BaseModel):
    slot_date: date

class CreateBookingRequest(BaseModel):
    customer_name: str
    phone: str
    bike_brand: str
    bike_model: str
    registration_number: str
    service_name: str
    slot_date: date
    start_time: str  # Format "HH:MM" e.g., "10:00"

@router.get("/services")
def list_services(db: Session = Depends(get_db)):
    services = db.query(Service).filter(Service.is_active == True).all()
    return [{"name": s.service_name, "description": s.description, "price": float(s.price)} for s in services]

@router.post("/check-slots")
def tool_check_slots(payload: CheckSlotsRequest, db: Session = Depends(get_db)):
    return get_available_slots(db, payload.slot_date)

@router.post("/create-booking")
def tool_create_booking(payload: CreateBookingRequest, db: Session = Depends(get_db)):
    try:
        return create_atomic_booking(
            db=db,
            customer_name=payload.customer_name,
            phone=payload.phone,
            bike_brand=payload.bike_brand,
            bike_model=payload.bike_model,
            registration_number=payload.registration_number,
            service_name=payload.service_name,
            slot_date=payload.slot_date,
            start_time_str=payload.start_time
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/appointments")
def get_all_appointments(db: Session = Depends(get_db)):
    bookings = db.query(Appointment).order_by(Appointment.created_at.desc()).all()
    return [
        {
            "booking_id": b.booking_id,
            "customer": b.customer.name,
            "phone": b.customer.phone,
            "bike": f"{b.bike.brand} {b.bike.model} ({b.bike.registration_number})",
            "service": b.service.service_name,
            "date": str(b.slot.slot_date),
            "time": b.slot.start_time.strftime("%H:%M"),
            "status": b.status,
            "payment_status": b.payment_status
        }
        for b in bookings
    ]
    
    from uuid import UUID
from app.models.models import TimeSlot

@router.get("/slots/{slot_date}")
def get_day_slots_overview(slot_date: date, db: Session = Depends(get_db)):
    return get_available_slots(db, slot_date)

@router.patch("/appointments/{booking_id}/status")
def update_appointment_status(booking_id: str, status: str, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.booking_id == booking_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Booking not found")
    appt.status = status
    db.commit()
    return {"booking_id": appt.booking_id, "status": appt.status}

@router.delete("/appointments/{booking_id}")
def delete_appointment(booking_id: str, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.booking_id == booking_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Booking not found")
    db.delete(appt)
    db.commit()
    return {"booking_id": booking_id, "deleted": True}