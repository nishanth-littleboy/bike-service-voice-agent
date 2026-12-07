CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE admins (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(50) DEFAULT 'admin',
    created_at TIMESTAMPTZ DEFAULT (NOW() AT TIME ZONE 'Asia/Kolkata')
);

CREATE TABLE customers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT (NOW() AT TIME ZONE 'Asia/Kolkata')
);

CREATE TABLE bikes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_id UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    brand VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    registration_number VARCHAR(20) UNIQUE NOT NULL
);

CREATE TABLE services (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    service_name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    price NUMERIC(10, 2) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE time_slots (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    slot_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    capacity INTEGER NOT NULL DEFAULT 2 CHECK (capacity >= 0 AND capacity <= 2),
    is_blocked BOOLEAN DEFAULT FALSE,
    UNIQUE (slot_date, start_time)
);

CREATE TABLE appointments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    booking_id VARCHAR(20) UNIQUE NOT NULL,
    customer_id UUID NOT NULL REFERENCES customers(id),
    bike_id UUID NOT NULL REFERENCES bikes(id),
    service_id UUID NOT NULL REFERENCES services(id),
    slot_id UUID NOT NULL REFERENCES time_slots(id),
    status VARCHAR(30) NOT NULL DEFAULT 'confirmed',
    payment_method VARCHAR(30) DEFAULT 'at_centre',
    payment_status VARCHAR(30) DEFAULT 'unpaid',
    created_at TIMESTAMPTZ DEFAULT (NOW() AT TIME ZONE 'Asia/Kolkata')
);

CREATE TABLE calls (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    provider_call_id VARCHAR(100) UNIQUE,
    customer_phone VARCHAR(20),
    started_at TIMESTAMPTZ,
    ended_at TIMESTAMPTZ,
    call_status VARCHAR(30),
    summary TEXT
);

CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    appointment_id UUID NOT NULL REFERENCES appointments(id) ON DELETE CASCADE,
    channel VARCHAR(20) NOT NULL,
    message_status VARCHAR(30) DEFAULT 'pending',
    provider_message_id VARCHAR(100),
    sent_at TIMESTAMPTZ
);

INSERT INTO services (service_name, description, price) VALUES
('General Service', 'Complete oil check, chain lubrication, air filter cleaning, and inspection', 1200.00),
('Oil Change', 'Engine oil replacement and oil filter check', 650.00),
('Water Wash', 'Foam wash, underbody cleaning, and polish', 250.00),
('Brake Inspection', 'Front and rear brake pad check, adjustment, and fluid top-up', 350.00),
('Engine Inspection', 'Compression, noise, and basic engine diagnostics', 500.00),
('Repair Service', 'Custom issue diagnosis and repair', 0.00);