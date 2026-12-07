import random
from datetime import date, time
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.models import Customer, Bike, Service, TimeSlot, Appointment

OPERATING_HOURS = [
    (time(9, 0), time(10, 0)),
    (time(10, 0), time(11, 0)),
    (time(11, 0), time(12, 0)),
    (time(12, 0), time(13, 0)),
    (time(13, 0), time(14, 0)),
    (time(14, 0), time(15, 0)),
    (time(15, 0), time(16, 0)),
    (time(16, 0), time(17, 0)),
    (time(17, 0), time(18, 0)),
]

def ensure_slots_for_date(db: Session, target_date: date):
    # Sunday (weekday() == 6) is closed
    if target_date.weekday() == 6:
        return []

    existing = db.query(TimeSlot).filter(TimeSlot.slot_date == target_date).all()
    if not existing:
        for start_t, end_t in OPERATING_HOURS:
            db.add(TimeSlot(slot_date=target_date, start_time=start_t, end_time=end_t, capacity=2))
        db.commit()
        existing = db.query(TimeSlot).filter(TimeSlot.slot_date == target_date).order_by(TimeSlot.start_time).all()
    return sorted(existing, key=lambda s: s.start_time)

def get_available_slots(db: Session, target_date: date):
    if target_date.weekday() == 6:
        return {"date": str(target_date), "is_closed": True, "message": "ABC Bike Service Centre is closed on Sundays.", "available_slots": []}

    slots = ensure_slots_for_date(db, target_date)
    available = []

    for slot in slots:
        if slot.is_blocked:
            continue
        booked_count = db.query(func.count(Appointment.id)).filter(
            Appointment.slot_id == slot.id,
            Appointment.status == "confirmed"
        ).scalar()

        remaining = max(0, slot.capacity - booked_count)
        available.append({
            "slot_id": str(slot.id),
            "start_time": slot.start_time.strftime("%H:%M"),
            "end_time": slot.end_time.strftime("%H:%M"),
            "remaining_capacity": remaining
        })

    return {"date": str(target_date), "is_closed": False, "available_slots": available}

def create_atomic_booking(
    db: Session,
    customer_name: str,
    phone: str,
    bike_brand: str,
    bike_model: str,
    registration_number: str,
    service_name: str,
    slot_date: date,
    start_time_str: str
):
    if slot_date.weekday() == 6:
        raise ValueError("Cannot book on Sunday. Workshop is closed.")

    ensure_slots_for_date(db, slot_date)

    hour, minute = map(int, start_time_str.split(":"))
    requested_start = time(hour, minute)

    # Lock the slot row to prevent double bookings on simultaneous calls
    slot = db.query(TimeSlot).filter(
        TimeSlot.slot_date == slot_date,
        TimeSlot.start_time == requested_start
    ).with_for_update().first()

    if not slot:
        raise ValueError("Requested time is outside operating hours (09:00 to 18:00).")
    if slot.is_blocked:
        raise ValueError("This time slot is blocked by admin.")

    booked_count = db.query(func.count(Appointment.id)).filter(
        Appointment.slot_id == slot.id,
        Appointment.status == "confirmed"
    ).scalar()

    if booked_count >= slot.capacity:
        raise ValueError("Selected slot is full (maximum 2 bikes per hour).")

    # Find or create customer (and update name if caller used a new name)
    customer = db.query(Customer).filter(Customer.phone == phone).first()
    if customer:
        if customer_name and customer_name.strip():
            customer.name = customer_name.strip()
        db.flush()
    else:
        customer = Customer(name=customer_name.strip(), phone=phone)
        db.add(customer)
        db.flush()

    # Normalize registration number & find or create bike
    clean_reg = registration_number.replace(" ", "").upper()
    bike = db.query(Bike).filter(Bike.registration_number == clean_reg).first()
    if bike:
        bike.customer_id = customer.id
        bike.brand = bike_brand
        bike.model = bike_model
        db.flush()
    else:
        bike = Bike(customer_id=customer.id, brand=bike_brand, model=bike_model, registration_number=clean_reg)
        db.add(bike)
        db.flush()

    # Match service (fallback to General Service if partial match)
    service = db.query(Service).filter(Service.service_name.ilike(f"%{service_name}%"), Service.is_active == True).first()
    if not service:
        service = db.query(Service).filter(Service.service_name == "General Service").first()

    booking_code = f"ABC-{random.randint(1000, 9999)}"
    appointment = Appointment(
        booking_id=booking_code,
        customer_id=customer.id,
        bike_id=bike.id,
        service_id=service.id,
        slot_id=slot.id,
        status="confirmed",
        payment_method="at_centre",
        payment_status="unpaid"
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    return {
        "booking_id": appointment.booking_id,
        "status": appointment.status,
        "customer_name": customer.name,
        "phone": customer.phone,
        "bike": f"{bike.brand} {bike.model} ({bike.registration_number})",
        "service": service.service_name,
        "estimated_price": float(service.price),
        "date": str(slot.slot_date),
        "time": f"{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}",
        "payment_note": "No advance required. Pay online or at ABC Bike Service Centre."
    }