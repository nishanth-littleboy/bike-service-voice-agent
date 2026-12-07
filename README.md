# ABC Bike Service Centre — Bilingual AI Voice Booking System

An end-to-end AI voice receptionist and real-time workshop scheduling dashboard built for **ABC Bike Service Centre (Coimbatore)**. Customers call in English or Tamil/Tanglish, check live hourly workshop availability, and book service appointments automatically into an SQLite database.


## 🏗️ System Architecture

              +----------------------+
              |      CUSTOMER        |
              | English / Tamil /   |
              |      Tanglish       |
              +----------------------+
                         |
                    Phone Call
                         |
                         v
              +----------------------+
              |     Bolna AI Agent   |
              |   Voice Receptionist |
              |     STT + LLM + TTS  |
              +----------------------+
                         |
                   HTTPS Webhook
                         |
                         v
              +----------------------+
              |  Cloudflare Tunnel   |
              |   Public Connection  |
              +----------------------+
                         |
                         v
              +----------------------+
              |   FastAPI Backend    |
              |----------------------|
              | Booking Management   |
              | Slot Availability    |
              | Capacity Validation  |
              | Holiday Validation   |
              +----------------------+
                         |
                         v
              +----------------------+
              |   SQLite Database    |
              |----------------------|
              | Customers            |
              | Bikes                |
              | Appointments         |
              +----------------------+
                         ^
                         |
                    REST API
                         |
                         v
              +----------------------+
              |   Admin Dashboard    |
              |    HTML + CSS + JS   |
              |----------------------|
              | View Appointments    |
              | Hourly Availability  |
              | Booking Status       |
              +----------------------+

              Auto-refresh: Every 4 Seconds
```

### 🔄 Working Flow

1. Customer calls the AI Voice Receptionist.
2. Bolna AI communicates in English, Tamil, or Tanglish.
3. AI collects customer and bike service details.
4. FastAPI checks available appointment slots.
5. Customer confirms the booking through the voice call.
6. Appointment details are saved in SQLite.
7. Admin Dashboard fetches booking details using REST API.
8. Dashboard automatically refreshes every 4 seconds to display updated appointments.

### 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Voice Assistant | Bolna AI |
| Speech Processing | STT, LLM, TTS |
| Backend | Python, FastAPI |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| API Communication | REST API, JSON Webhooks |
| Public Connection | Cloudflare Quick Tunnel |

### ⚙️ Business Rules

- Business Name: ABC Bike Service Centre
- Location: Coimbatore
- Operating Days: Monday – Saturday
- Operating Hours: 9 AM – 6 PM
- Appointment Duration: 1 Hour
- Booking Capacity: 2 Bikes Per Hour
- Payment: Online and Offline
- Advance Payment: Not Required
- Booking Monitoring: Admin Dashboard
- Dashboard Auto-Refresh: Every 4 Seconds
```

