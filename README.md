
# ABC Bike Service Centre – AI Voice Receptionist & Booking System

An AI-powered voice receptionist that allows customers to check bike service availability and book appointments through natural conversations in **Tanglish (Tamil + English) and English**.

## 1. System Architecture

```text
       Customer
          |
          | Voice / Chat
          v
      Bolna AI Agent
          |
          | Webhook API
          v
    Cloudflare Tunnel
          |
          v
     FastAPI Backend
       /         \
      v           v
  Database    Admin Dashboard
  (SQLite)    (HTML, CSS, JS)
```

## 2. Working Flow

1. Customer calls or interacts with the AI voice agent.
2. AI understands the customer's service request.
3. AI checks available appointment slots.
4. Customer provides name, phone number, bike details, and service type.
5. AI confirms the booking details with the customer.
6. FastAPI saves the appointment in the database.
7. Customer receives booking confirmation through WhatsApp and SMS.
8. Admin views and manages bookings through the dashboard.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Voice AI | Bolna AI |
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Frontend | HTML, CSS, JavaScript |
| API Tunneling | Cloudflare Tunnel |
| Server | Uvicorn |

## 4. Business Rules

- **Operating Days:** Monday to Saturday.
- **Operating Hours:** 9 AM – 6 PM.
- **Appointment Duration:** 1 Hour.
- **Booking Capacity:** 2 Bikes per Hour.
- **Sunday:** Holiday.
- **Payment:** Pay at the service centre.
- **Advance Payment:** Not required.
- **Confirmation:** WhatsApp and SMS.
- **Double Booking:** Not allowed.
- **Admin:** Can view, cancel, and manage appointments.

## 5. Quick Start (Local Setup)

### Step 1: Start FastAPI Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
(Copy-Item .env.example .env)
Set-Content .env "DATABASE_URL=sqlite:///D:/A project/bike-service-voice-agent-main/backend/bike_service.db`nBUSINESS_NAME=ABC Bike Service Centre`nTIMEZONE=Asia/Kolkata"
uvicorn app.main:app --reload --port 8000
```

### Step 2: Start Cloudflare Tunnel

Open another terminal:

```bash
cloudflared tunnel --url http://127.0.0.1:8000
```

Copy the generated HTTPS URL and configure it in your Bolna AI webhook tools.

### Step 3: Open Frontend

Open `frontend/index.html` in your browser to access the admin dashboard.

## Project Goal

To automate bike service appointment booking using AI voice assistance, reduce manual work, prevent booking conflicts, and provide a simple customer experience.
