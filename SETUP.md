# DeltaCare Setup & Deployment Guide

## Prerequisites

- Node.js 18+ and npm 9+
- PostgreSQL 14+ with PostGIS extension
- Redis 6+
- Python 3.8+ (for FastAPI AI service)

## Local Development Setup

### 1. Install Dependencies

```bash
# Install root dependencies
npm install

# Install frontend dependencies
cd frontend && npm install && cd ..

# Install AI service dependencies
cd ai && pip install -r requirements.txt && cd ..
```

### 2. Database Setup

```bash
# Create PostgreSQL database with PostGIS
createdb deltacare
psql deltacare -c "CREATE EXTENSION postgis;"

# Apply schema
psql deltacare < sql/schema.sql

# Initialize Prisma (generates client)
npm run generate

# Run migrations
npm run migrate:prod
```

### 3. Environment Configuration

```bash
# Copy example env files
cp .env.example .env
cp frontend/.env.example frontend/.env

# Edit .env with your settings:
# DATABASE_URL=postgresql://user:password@localhost:5432/deltacare
# JWT_SECRET=your-secret-key-here
# REDIS_URL=redis://localhost:6379
# SMS_PROVIDER=console (or nic/gateway)
# OPENWEATHER_API_KEY=your-api-key
```

### 4. Run Development Servers

**Option A: Concurrent (All services)**

```bash
npm run dev
```

**Option B: Individual services**

Frontend:

```bash
cd frontend && npm run dev
```

Backend:

```bash
npm run dev:backend
```

AI Service:

```bash
npm run dev:ai
```

## Architecture & Port Layout

| Service           | Port | URL                   |
| ----------------- | ---- | --------------------- |
| Backend (Express) | 3000 | http://localhost:3000 |
| Frontend (Vite)   | 5173 | http://localhost:5173 |
| AI (FastAPI)      | 8000 | http://localhost:8000 |
| Redis             | 6379 | localhost:6379        |
| PostgreSQL        | 5432 | localhost:5432        |

## API Integration

### Authentication

- Endpoint: `POST /api/auth/request-otp`
- Request OTP for login via SMS
- JWT tokens valid for 15 minutes (access) / 7 days (refresh)

### Emergency Response (SafeGrid SOS)

- Create case: `POST /api/sos/create`
- Get assigned cases: `GET /api/sos/assigned` (Officer view)
- Accept case: `PATCH /api/sos/{caseId}/accept`

### Agricultural Intelligence (AgriShield)

- Upload crop image: `POST /api/agri/predict`
- Get predictions: `GET /api/agri/predictions`
- Subsidy lookup: `GET /api/agri/subsidies`

## Database Schema Overview

### Core Tables

- **User**: All government & citizen accounts with districtId
- **OtpAttempt**: Rate-limited OTP attempts (locked after 3 failures)
- **EmergencyCase**: SOS cases with geolocation & SLA tracking
- **PoliceOfficer**: Officer profiles with PostGIS location index
- **Assignment**: Case-to-officer assignments with timing
- **CaseTimeline**: Audit trail for each case action

### Indexing Strategy

- **GIST (Geospatial)**: `emergency_case.location`, `police_officer.location`
- **B-tree**: `districtId` columns for tenant isolation
- **Composite**: `[districtId, status]` for case queries
- **Range**: Timestamps for time-range analytics

## Security Checklist

- [ ] JWT secret is strong (32+ chars, random)
- [ ] Database user has limited permissions (no superuser)
- [ ] Redis protected by firewall/password
- [ ] SMS provider credentials in .env (never in code)
- [ ] Rate limiting enabled (5 OTP/10m, 5 SOS/60s per IP)
- [ ] HTTPS enforced in production
- [ ] CORS whitelist configured
- [ ] Device fingerprinting active

## Scaling Considerations

### Horizontal Scaling

1. **Multi-instance backend**: Use load balancer (AWS ALB, NGINX)
2. **Redis sentinel/cluster**: HA for caching & rate limiting
3. **PostgreSQL replicas**: Read-only replicas for analytics
4. **Container orchestration**: Docker Swarm or Kubernetes

### Performance Tuning

```bash
# Check slow queries
psql deltacare -c "SELECT * FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;"

# Monitor Redis memory
redis-cli INFO memory

# Profile backend
npm run dev -- --inspect
```

## Docker Deployment

```bash
# Build containers
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### docker-compose.yml setup:

- PostgreSQL + PostGIS
- Redis
- Node.js backend (multi-worker)
- Python FastAPI
- Frontend (Nginx reverse proxy)

## Production Deployment

### AWS Deployment

1. RDS PostgreSQL (db.t3.medium, Multi-AZ)
2. ElastiCache Redis (cache.t3.small, Multi-AZ)
3. ECS + ALB for backend
4. CloudFront + S3 for frontend assets
5. Lambda for scheduled jobs (escalation, SLA checks)

### Health Checks

```bash
# Backend
curl http://localhost:3000/health

# AI Service
curl http://localhost:8000/health
```

## Monitoring & Logging

### Structured Logging

- Backend: Winston JSON logs → CloudWatch Logs
- Frontend: Error boundaries, exception tracking
- AI: FastAPI request logs

### Metrics to Track

- OTP success rate (target: >95%)
- SOS response time (target: <90s)
- AI inference latency (target: <2s)
- Database query time (p95: <100ms)
- Redis memory usage

## Testing

```bash
# Run backend tests
npm test

# Run frontend tests
npm run test:frontend

# Integration tests
npm run test:integration

# Load testing (with k6 or Artillery)
# See docs/load-testing.md
```

## Rollback Procedure

```bash
# Database rollback
npm run migrate:down -- --target-migration <migration-name>

# Frontend rollback
# Revert to previous S3/CloudFront distribution

# Backend rollback
# ECS task definition → previous version
```

## Troubleshooting

### Common Issues

**"Cannot find module '@prisma/client'"**

```bash
npm run generate
```

**PostGIS not installed**

```bash
psql deltacare -c "CREATE EXTENSION IF NOT EXISTS postgis;"
```

**Redis connection refused**

```bash
redis-server
# Or in Docker: docker run -d -p 6379:6379 redis:latest
```

**Port 3000 already in use**

```bash
# Find process
lsof -i :3000
# Kill and restart
```

## Next Steps

1. **Front-end build optimization**: Enable Brotli compression, lazy-load routes
2. **Backend caching layer**: Redis caching for district/officer queries
3. **Analytics dashboard**: Real-time SLA metrics, crime heatmap
4. **Mobile app**: React Native for offline-first citizen app
5. **Voice/video integration**: Twilio for real-time communication

## Support & Escalation

- **Deployment issues**: Check CloudWatch Logs, RDS events
- **Performance issues**: Review database slow query log, Redis memory
- **SOS escalation not working**: Check escalationService.ts logic, verify ranks assigned
- **SMS not sending**: Verify SMS provider credentials in .env

---

For detailed API documentation, see `docs/openapi.yaml`
For database schema details, see `sql/schema.sql`
For SOS architecture, see `docs/safegrid-architecture.md`
