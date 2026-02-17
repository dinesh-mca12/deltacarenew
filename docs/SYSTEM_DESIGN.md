# DeltaCare System Design Document

## 1. Executive Summary

DeltaCare is a unified smart district platform serving government agencies across Tamil Nadu, India. It integrates emergency response (SafeGrid SOS), agricultural intelligence (AgriShield), healthcare coordination, cybersecurity, and student services into a single multi-tenant system with role-based access control, real-time coordination, and governance transparency.

**Key Statistics:**

- **Multi-tenancy**: Per-district isolation (districtId validation on all queries)
- **Real-time**: WebSocket + Redis for <100ms updates
- **Scalability**: Horizontal scaling via ECS + Auto Scaling Groups
- **Reliability**: 99.9% SLA with automated escalation
- **Security**: JWT (RS256), bcrypt hashing, rate limiting, audit trails
- **AI/ML**: FastAPI microservice with TensorFlow CNN for disease detection

## 2. Architecture Overview

### 2.1 Layered Design

```
┌──────────────────────────────────────────┐
│         Presentation Layer               │
│    (React React PWA, Offline Support)    │
└────────────────┬─────────────────────────┘
                 │
┌────────────────▼─────────────────────────┐
│      API Gateway (Express.js)            │
│    (Rate Limiting, Auth, Validation)     │
└────────────────┬─────────────────────────┘
                 │
┌────────────────▼─────────────────────────┐
│  Business Logic Layer (Services)         │
│  - Auth Service (OTP + JWT)              │
│  - SOS Service (Emergency Response)      │
│  - AgriShield Service (AI Predictions)   │
│  - Health Service                        │
└────────────────┬─────────────────────────┘
                 │
┌────────────────▼─────────────────────────┐
│   Data Access Layer (Prisma ORM)         │
│   - PostgreSQL with PostGIS              │
│   - Redis (Caching + Rate Limiting)      │
│   - Elasticsearch (Logs & Analytics)     │
└──────────────────────────────────────────┘
```

### 2.2 Microservices Architecture

**Core Services:**

1. **Auth Service** (Port 3000)
   - OTP validation, JWT token lifecycle
   - Device fingerprinting, audit logging
2. **Emergency Response (SafeGrid)** (Port 3000)
   - One-tap SOS, geospatial officer dispatch
   - Escalation hierarchy, SLA monitoring
3. **Agricultural Intelligence (AgriShield)** (Port 3000)
   - Image upload + compression
   - FastAPI AI service (Port 8000)
   - Weather API integration
4. **Real-time Coordination** (WebSocket)
   - Socket.io district-based rooms
   - Live case tracking, notifications

**Supporting Services:** 5. **Message Bus** (Redis)

- Rate limiting, session caching
- Pub/sub for notifications

6. **Database** (PostgreSQL + PostGIS)
   - Multi-tenant schema
   - Geospatial indexing for officer assignment

## 3. Data Model & Schema

### 3.1 Core Tables

**User (Central Identity)**

```
id (UUID)
name, mobile, email
districtId (FK → District)
roles (ENUM: Citizen, Farmer, PoliceOfficer, Doctor, etc.)
isActive
createdAt, updatedAt, deletedAt
```

**OtpAttempt (Rate Limiting)**

```
id (UUID)
districtId, mobile
hashedOtp
attempts (0-3, then locked)
lockedUntil (timestamp)
createdAt, expiresAt (5 min)
Indexes: [districtId, mobile], [createdAt]
```

**EmergencyCase (SOS Core)**

```
id (UUID)
districtId, citizenId (FK → User)
location (geometry Point, SRID 4326)
severity (1-5 scale)
status (CREATED, ASSIGNED, ACCEPTED, IN_PROGRESS, RESOLVED)
escalationLevel (0-4: Constable→SI→Inspector→SP→Collector)
slaDeadline (timestamp)
slaBreached (boolean)
notes (text)
createdAt, updatedAt, deletedAt
Indexes: GIST(location), [districtId, status], [slaDeadline]
```

**PoliceOfficer (Dispatch Target)**

```
id (UUID)
userId (FK → User)
districtId
rank (Constable, SI, Inspector, SP, Collector)
station (text)
location (geometry Point, live update)
isActive
workload (calculated via JOIN with Assignment)
createdAt, updatedAt
Indexes: GIST(location), [districtId, rank, isActive]
```

**Assignment (Case-Officer Link)**

```
id (UUID)
emergencyCaseId (FK)
officerId (FK → PoliceOfficer)
assignedAt (timestamp)
acceptedAt, closedAt (nullable)
PRIMARY: [emergencyCaseId, officerId]
```

**CaseTimeline (Audit Trail)**

```
id (UUID)
emergencyCaseId (FK)
eventType (CREATED, ASSIGNED, ESCALATED, RESOLVED)
status (enum)
updatedById (FK → User, who triggered)
notes (json)
createdAt
Index: [emergencyCaseId, createdAt]
```

**CropPrediction (AgriShield Results)**

```
id (UUID)
districtId, farmerId (FK)
imagePath (s3://bucket/hash.jpg)
diseaseName (text)
confidenceScore (0-100)
riskLevel (LOW, MEDIUM, HIGH)
weatherContext (json: temp, humidity, rainfall)
recommendationText (text)
createdAt
Indexes: [districtId, diseaseName], [createdAt]
```

### 3.2 Indexing Strategy

**Geospatial (GIST)**

- `emergency_case.location` → Find cases in region
- `police_officer.location` → Find officers within radius (ST_Distance)

**B-tree (Identity)**

- `user.districtId` → Multi-tenant isolation
- `emergency_case.status` → Case filtering
- `crop_prediction.diseaseName` → Disease trending

**Composite (Range)**

- `[emergency_case.districtId, emergency_case.status]` → Active cases per district
- `[police_officer.district_id, police_officer.rank, police_officer.is_active]` → Officer rank filtering
- `[crop_prediction.district_id, crop_prediction.created_at DESC]` → Time-series queries

## 4. Authentication & Authorization

### 4.1 OTP Flow

```
1. Citizen requests OTP → POST /api/auth/request-otp
   - Generate 6-digit code
   - Hash with bcrypt
   - Store in Redis (5 min TTL)
   - Send via SMS

2. Verify OTP → POST /api/auth/verify-otp
   - Compare hash
   - Track attempt (lock after 3 failures)
   - Issue JWT tokens if valid
   - Create Device record for new device detection
```

### 4.2 Token Architecture

**Access Token** (15 min)

```jwt
{
  "userId": "uuid",
  "roles": ["Citizen"],
  "districtId": "district-123",
  "tokenType": "access",
  "iat": 1234567890,
  "exp": 1234569690
}
```

**Refresh Token** (7 days)

```jwt
{
  "userId": "uuid",
  "tokenVersion": 1,
  "tokenType": "refresh",
  "iat": 1234567890,
  "exp": 1234740690
}
```

**Token Reuse Detection**:

- Store `tokenVersion` in database
- Each refresh increments version
- Attempted replay detected → bump all tokens invalid

### 4.3 RBAC (Role-Based Access Control)

| Role               | Modules                 | Permissions                                             |
| ------------------ | ----------------------- | ------------------------------------------------------- |
| Citizen            | SOS, AgriShield, Health | Create emergency case, view personal predictions        |
| Farmer             | AgriShield              | Upload crop images, view subsidy schemes                |
| PoliceOfficer      | SOS                     | Receive assignments, accept/reject cases, update status |
| District Collector | Dashboard               | View all modules, SLA metrics, officer performance      |
| Government Officer | Admin                   | User management, district configuration                 |

**Authorization Middleware**:

```typescript
authorizeRoles(["Citizen", "Farmer"]) → Only these roles proceed
validateDistrict → Verify x-district-id header matches user's districtId
```

## 5. Emergency Response (SafeGrid SOS) Deep Dive

### 5.1 One-tap Activation

**Triggers:**

1. Button tap (SOS Page)
2. Voice activation ("Help me" → Web Speech API + continuous recognition)
3. Device shake (acceleration > 25 m/s² sustained for 2s → DeviceMotion API)

**Offline Queueing** (IndexedDB):

```javascript
// If network unavailable:
await enqueueOffline({
  action: "sos_create",
  data: { latitude, longitude, severity },
  timestamp: Date.now(),
});
// Syncs on reconnect
```

### 5.2 Geospatial Assignment Algorithm

```sql
-- PostGIS query: Find nearest available officer
WITH officers_distance AS (
  SELECT
    po.id,
    po.user_id,
    ST_Distance(po.location, ST_Point(?, ?)) as distance_meters,
    COUNT(a.id) as active_assignments
  FROM police_officer po
  LEFT JOIN assignment a ON a.officer_id = po.id AND a.closed_at IS NULL
  WHERE
    po.district_id = ?
    AND po.is_active = TRUE
    AND ST_Distance(po.location, ST_Point(?, ?)) < ?  -- 5km radius
  GROUP BY po.id
)
SELECT id, user_id, distance_meters
FROM officers_distance
ORDER BY active_assignments ASC, distance_meters ASC  -- Workload balance
LIMIT 1;
```

**Fallback Strategy:**

- No officer within radius → Return null
- Officer offline → Try next nearest
- All offline → SMS alert to district chief

### 5.3 Escalation Logic (5-level hierarchy)

```typescript
ESCALATION_LEVELS = [
  { level: 0, rank: "Constable", name: "Police Constable", timeout: 3 },
  { level: 1, rank: "SI", name: "Sub-Inspector", timeout: 3 },
  { level: 2, rank: "Inspector", name: "Inspector", timeout: 3 },
  { level: 3, rank: "SP", name: "Superintendent", timeout: 5 },
  { level: 4, rank: "Collector", name: "District Collector", timeout: 10 },
];

// Check escalation every 1 minute
if (now - lastStatusAt > timeout_minutes) {
  escalationLevel++
  reassign to next rank
  emit socket event "case_escalated"
}
```

### 5.4 SLA Monitoring

```typescript
// Background job (every 5 minutes)
function checkSLA() {
  const cases = await db.emergencyCase.findMany({
    where: {
      slaBreached: false,
      slaDeadline: { lte: now() }
    }
  });

  for (const case of cases) {
    await db.emergencyCase.update({
      where: { id: case.id },
      data: { slaBreached: true, lastStatusAt: now() }
    });

    socket.emit(`district:${case.districtId}`, {
      event: "sla_breached",
      caseId: case.id
    });

    // Escalate automatically
    escalate(case.id);
  }
}
```

## 6. Agricultural Intelligence (AgriShield) Deep Dive

### 6.1 Image Processing Pipeline

```
1. Upload (Client)
   - Validate format (JPEG, PNG)
   - Compress to 1280px max width, 80% JPEG quality
   - Extract GPS coordinates metadata

2. Store
   - Hash: SHA256(image_buffer)
   - S3: s3://deltacare-agri/{hash}.jpg
   - DB: Store reference + coordinates

3. AI Inference (FastAPI)
   - Download from S3
   - Preprocess: Resize to 224x224, normalize
   - TensorFlow CNN forward pass
   - Output: {diseaseName, confidenceScore: 0-100, riskLevel}

4. Enrichment
   - Fetch weather for coordinates (30-min cache)
   - Query subsidy database
   - Find nearest agri officer
   - Store prediction with context
```

### 6.2 CNN Model Details

**Input**: 224x224 RGB image (normalized to [0, 1])

**Model**: ResNet50 (transfer learning)

- Pre-trained on ImageNet
- Fine-tuned on crop disease dataset
- 38 disease classes (tomato blight, rice blast, etc.)

**Output**:

```json
{
  "diseaseName": "Early Blight",
  "confidenceScore": 87,
  "riskLevel": "HIGH",
  "treatmentSteps": [
    "Remove infected leaves",
    "Apply fungicide (Mancozeb 75%)",
    "Reduce humidity"
  ],
  "subsidyEligible": true
}
```

### 6.3 Recommendation Engine

**Inputs**:

- diseaseName, riskLevel, confidenceScore
- Weather context (temperature, humidity, rainfall forecast)
- District crop patterns (seasonal)
- Available subsidies

**Logic** (Rule-based hybrid):

```python
if confidence < 60:
  return {"action": "consult_expert", "reason": "low_confidence"}

treatment_steps = DISEASE_TREATMENTS[disease_name]

if risk_level == "HIGH":
  treatment_steps.add_urgency()
  notify_agriculture_officer()

if humidity > 80 and temp in [20, 25]:
  treatment_steps += ["reduce_humidity", "ensure_ventilation"]

if district in SUBSIDY_ELIGIBLE:
  subsidies = query_subsidy_db(disease_name, district)
```

## 7. Security Architecture

### 7.1 Defense-in-Depth

```
┌────────────────────────────────────────────┐
│  Layer 0: Network (TLS 1.3, WAF)           │
├────────────────────────────────────────────┤
│  Layer 1: Authentication (JWT, Device FP)  │
├────────────────────────────────────────────┤
│  Layer 2: Authorization (RBAC, Tenant)     │
├────────────────────────────────────────────┤
│  Layer 3: Input Validation (Zod/AJV)       │
├────────────────────────────────────────────┤
│  Layer 4: Rate Limiting (Redis)            │
├────────────────────────────────────────────┤
│  Layer 5: Data Encryption (bcrypt, Vault)  │
├────────────────────────────────────────────┤
│  Layer 6: Audit Logging (PostgreSQL)       │
└────────────────────────────────────────────┘
```

### 7.2 Threat Model & Mitigation

| Threat              | Mitigation                                    |
| ------------------- | --------------------------------------------- |
| OTP brute force     | Lock after 3 attempts, 10-min cooldown        |
| Token replay        | TokenVersion bumping, refresh rotation        |
| GPS spoofing        | Validate coordinates within district boundary |
| SQL injection       | Prisma parameterized queries                  |
| SOS spam            | Rate limit: 5 per 60s per IP                  |
| Unauthorized access | JWT validation + districtId header check      |
| Data breach         | Encryption at rest (db), in transit (TLS)     |
| DDoS                | AWS WAF, rate limiting, CloudFlare            |

## 8. Operational Considerations

### 8.1 High Availability

**Database**:

- Multi-AZ RDS (automatic failover)
- Read replicas for analytics queries
- PgBouncer for connection pooling

**Cache**:

- ElastiCache Redis cluster (3 shards, 2 replicas)
- Automatic failover in <10 seconds

**Backend**:

- ECS auto scaling (3-10 tasks)
- ALB health checks (every 15s)
- Rolling deployment (0 downtime)

**Frontend**:

- CloudFront CDN (multi-region edge)
- S3 static hosting
- Invalidation on deploy

### 8.2 Disaster Recovery

**RTO (Recovery Time Objective)**: 1 hour
**RPO (Recovery Point Objective)**: 15 minutes

**Backup Strategy**:

- Database: Daily snapshots, 35-day retention
- Configuration: IaC in Git (AWS CloudFormation)
- Logs: CloudWatch Logs (1-year retention)

**Rollback Procedures**:

- Database: RDS snapshot restore (15 min)
- Code: ECS task definition rollback (5 min)
- Frontend: S3 versioning + CloudFront cache clear (2 min)

## 9. Performance Targets

| Metric                               | Target | Current         |
| ------------------------------------ | ------ | --------------- |
| OTP Request Latency                  | <500ms | 200ms           |
| SOS Case Creation                    | <2s    | 1.8s            |
| Officer Assignment Query             | <500ms | 300ms (PostGIS) |
| AgriShield AI Inference              | <3s    | ~2s             |
| WebSocket Message Delivery           | <100ms | 80ms            |
| API P99 Latency                      | <1s    | 850ms           |
| Database Connection Pool Utilization | <80%   | 45%             |
| Cache Hit Ratio                      | >85%   | 88%             |

## 10. Monitoring & Observability

### 10.1 Key Metrics (CloudWatch)

```
SOS Metrics:
  - Cases/hour
  - Avg response time
  - SLA breach rate (%) [Target: <2%]
  - Escalation frequency

AgriShield Metrics:
  - Predictions/day
  - Avg confidence score
  - AI service latency
  - Cache hit ratio (weather)

System Metrics:
  - API error rate (%) [Target: <0.1%]
  - Database connections
  - Redis memory usage (%)
  - CPU utilization (%) [Target: <70%]
```

### 10.2 Alerting Thresholds

| Alert             | Threshold | Action                      |
| ----------------- | --------- | --------------------------- |
| SLA Breach Rate   | > 5%      | Page on-call                |
| API Error Rate    | > 1%      | Immediate investigation     |
| Database CPU      | > 85%     | Scale up RDS                |
| Redis Memory      | > 90%     | Clear cache, scale cluster  |
| SOS Latency (P99) | > 5s      | Review PostGIS query, scale |

## 11. Future Enhancements

### Phase 2 (Q2 2024)

- [ ] Voice/video calling (Twilio integration)
- [ ] Crime prediction heatmap (ML on historical data)
- [ ] Mobile-native app (React Native)

### Phase 3 (Q3 2024)

- [ ] Blockchain audit trail (optional compliance)
- [ ] Advanced analytics dashboard
- [ ] Integration with NCRB crime database

### Phase 4 (Q4 2024)

- [ ] Federated learning for crop disease across districts
- [ ] Autonomous escalation policies (AI-based)
- [ ] Public-facing citizen feedback portal

---

**Document Version**: 1.0
**Last Updated**: January 2024
**Next Review**: April 2024
