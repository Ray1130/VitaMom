# Docker & Database Setup Guide

## 🐳 Docker Overview

This guide explains how to set up and run the complete VitaMom stack using Docker Compose.

### System Requirements

- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **RAM**: 4GB minimum
- **Disk Space**: 5GB minimum

---

## 🚀 Quick Start

### Option 1: Using Startup Script (Recommended)

#### On Windows:
```bash
cd D:\VitaMom
start.bat
```

#### On Linux/Mac:
```bash
cd /path/to/VitaMom
chmod +x start.sh
./start.sh
```

### Option 2: Manual Docker Compose

```bash
# Build all images
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## 📝 Environment Configuration

### Backend Configuration (backend/.env)

```env
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://momcare:momcare123@postgres:5432/momcare
PYTHONUNBUFFERED=1
```

### Frontend Configuration (frontend/.env)

```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_API_TIMEOUT=30000
```

---

## 🗄️ Database Setup

### PostgreSQL in Docker

The docker-compose automatically:
1. ✓ Pulls PostgreSQL 15 Alpine image
2. ✓ Creates `momcare` database (backend storage)
3. ✓ Creates user: `momcare` with password: `momcare123`
4. ✓ Mounts volume: `postgres_data` for persistence

### Database Schema

Tables created automatically on startup:

- **mothers**: Pregnant women records
  - id, phone, name, age, weeks_pregnant, risk_score, risk_level, etc.

- **symptoms**: Reported symptoms from SMS
  - id, mother_id, bleeding, dizziness, fever, pain, etc.

- **alerts**: Risk alerts
  - id, mother_id, risk_score, risk_level, priority, status, etc.

- **visits**: Clinic visit records
  - id, mother_id, visit_type, visit_date, outcome, etc.

### Initialize Database with Sample Data

```bash
# Connect to PostgreSQL
docker exec -it momcare-postgres psql -U momcare -d momcare

# Load sample data
\i /docker-entrypoint-initdb.d/init_data.sql

# Verify tables
\dt

# Check data
SELECT * FROM mothers;

# Exit
\q
```

---

## 🔌 API & Services

### Backend API

- **URL**: http://localhost:8000
- **Docs**: http://localhost:8000/docs (Swagger UI)
- **Health**: http://localhost:8000/health

### Frontend

- **URL**: http://localhost:3000
- **Dashboard**: View alerts and manage mothers

### Database

- **Host**: localhost
- **Port**: 5432
- **User**: momcare
- **Password**: momcare123
- **Database**: momcare

### Redis (Optional)

- **Host**: localhost
- **Port**: 6379
- Cache for sessions/data

---

## 📖 Docker Commands

### View Service Status

```bash
# Check all running containers
docker-compose ps

# View specific service logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres
```

### Database Operations

```bash
# Access PostgreSQL CLI
docker-compose exec postgres psql -U momcare -d momcare

# Backup database
docker-compose exec postgres pg_dump -U momcare momcare > backup.sql

# Restore database
docker-compose exec -T postgres psql -U momcare momcare < backup.sql

# View database size
docker-compose exec postgres psql -U momcare momcare -c "SELECT pg_size_pretty(pg_database_size('momcare'));"
```

### Backend Operations

```bash
# Run Python migrations (if needed)
docker-compose exec backend python -c "from database.db import init_db; init_db()"

# Run tests
docker-compose exec backend python -m pytest

# Access Python shell
docker-compose exec backend python
```

### Clean Up

```bash
# Stop all services
docker-compose down

# Remove volumes (deletes database!)
docker-compose down -v

# Remove images
docker-compose down -rmi all

# Clean up unused Docker resources
docker system prune -a
```

---

## 🔧 Development Mode

For development with hot-reload:

```bash
docker-compose up -d
```

Changes to Python files will automatically reload in the backend.
Changes to React files will automatically refresh in the frontend.

Volume mounts ensure:
- `./backend/:/app` - Backend code
- `./frontend/:/app` - Frontend code
- `postgres_data:/var/lib/postgresql/data` - Persistent database

---

## 📊 Monitoring & Debugging

### View Real-time Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Health Checks

Each service has health checks configured:

```bash
# Check health
docker-compose ps

# Manual health check
curl http://localhost:8000/health
```

---

## 🔒 Security Considerations

### For Production:

1. **Database**:
   - Change default password: `momcare123`
   - Use strong, random password
   - Restrict network access

2. **Secrets**:
   - Use Docker Secrets or external secret management
   - Never commit credentials to git
   - Use `.env` files with `.gitignore`

3. **API**:
   - Enable HTTPS/TLS
   - Use proper authentication tokens
   - Rate limiting
   - CORS validation

4. **Frontend**:
   - Build optimized production bundle
   - Use CDN for static assets
   - Enable gzip compression

---

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Find process using port
# On Windows
netstat -ano | findstr :8000

# On Linux/Mac
lsof -i :8000

# Kill process
kill -9 <PID>  # Linux/Mac
taskkill /PID <PID> /F  # Windows
```

### Database Connection Failed

```bash
# Check if PostgreSQL is running
docker-compose logs postgres

# Verify connection string
echo $DATABASE_URL

# Test connection
docker-compose exec backend python -c "
from sqlalchemy import create_engine
engine = create_engine('postgresql://momcare:momcare123@postgres:5432/momcare')
print('✓ Connected!' if engine.connect() else '✗ Failed')
"
```

### Frontend Can't Connect to Backend

```bash
# Check if backend is running
curl http://localhost:8000/health

# Check frontend environment
docker-compose exec frontend cat /app/.env | grep API_URL

# Verify network
docker network inspect momcare_momcare_network
```

---

## 📚 Learning & References

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [PostgreSQL Docker Image](https://hub.docker.com/_/postgres)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)

---

## ✅ Checklist

Before pushing to production:

- [ ] All services start without errors
- [ ] Database persists data correctly
- [ ] Frontend can access backend API
- [ ] Health checks pass
- [ ] Logs are properly configured
- [ ] Secrets are not in version control
- [ ] Database backups are working
- [ ] Performance is acceptable
- [ ] Security best practices applied

---

## 📞 Support

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Verify configuration: `.env` files
3. Test connectivity: `curl` and `psql`
4. Review error messages carefully
5. Check Docker/Compose versions

---

**Last Updated**: March 15, 2026
**Version**: 1.0.0
