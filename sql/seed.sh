#!/usr/bin/env bash
# PostgreSQL Database Seed Script
# Populates initial test data into the database

set -e

echo "🌱 Seeding MOMCARE Database..."

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL..."
sleep 5

# Create database if it doesn't exist
PGPASSWORD=momcare123 psql -h localhost -U momcare -d postgres -c "CREATE DATABASE momcare;" 2>/dev/null || echo "✓ Database already exists"

# Run initialization script
echo "📝 Loading initial data..."
PGPASSWORD=momcare123 psql -h localhost -U momcare -d momcare < /docker-entrypoint-initdb.d/init_data.sql

echo "✅ Database seeded successfully!"
