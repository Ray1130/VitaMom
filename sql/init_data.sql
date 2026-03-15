-- MOMCARE Database Initialization Script
-- Run this to populate initial data

-- Create enum types (if using PostgreSQL)
-- CREATE TYPE risk_level AS ENUM ('HIGH', 'MEDIUM', 'LOW');
-- CREATE TYPE alert_status AS ENUM ('OPEN', 'ASSIGNED', 'RESOLVED');

-- Insert sample data for testing
INSERT INTO mothers (phone, name, age, weeks_pregnant, previous_complications, distance_to_clinic, current_risk_score, risk_level, clinic_id)
VALUES 
    ('+256700123456', 'Amooti Nakaweesi', 28, 24, false, 5.5, 0.45, 'MEDIUM', 1),
    ('+256700234567', 'Jane Doe', 32, 28, true, 3.2, 0.65, 'MEDIUM', 1),
    ('+256700345678', 'Sarah Johnson', 25, 16, false, 8.0, 0.30, 'LOW', 2),
    ('+256700456789', 'Maria Garcia', 35, 32, true, 2.5, 0.75, 'HIGH', 1),
    ('+256700567890', 'Fatima Ahmed', 22, 12, false, 10.0, 0.25, 'LOW', 2)
ON CONFLICT (phone) DO NOTHING;

-- Insert sample symptoms
INSERT INTO symptoms (mother_id, bleeding, dizziness, fever, pain, raw_message, extraction_confidence, created_at)
SELECT m.id, false, true, false, false, 'Feeling dizzy today', 0.78, NOW()
FROM mothers m WHERE m.phone = '+256700123456'
ON CONFLICT DO NOTHING;

-- Insert sample alerts for high-risk mothers
INSERT INTO alerts (mother_id, risk_score, risk_level, priority, status, description, created_at)
SELECT m.id, 0.75, 'HIGH', 'HIGH', 'OPEN', 'High risk pregnancy - Previous complications detected. Recommend urgent clinic visit.', NOW()
FROM mothers m WHERE m.phone = '+256700456789'
ON CONFLICT DO NOTHING;

INSERT INTO alerts (mother_id, risk_score, risk_level, priority, status, description, created_at)
SELECT m.id, 0.65, 'MEDIUM', 'MEDIUM', 'OPEN', 'Medium risk - Monitor closely. Schedule follow-up clinic visit.', NOW()
FROM mothers m WHERE m.phone = '+256700234567'
ON CONFLICT DO NOTHING;
