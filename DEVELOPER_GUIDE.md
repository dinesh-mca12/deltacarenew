# DeltaCare Developer Quick Reference

## Project Structure

```
deltacare/
├── src/
│   ├── server.ts                 # HTTP + Socket.io server entry
│   ├── app.ts                    # Express app with routes
│   ├── auth/
│   │   ├── controllers/          # HTTP handlers
│   │   ├── services/             # Business logic
│   │   ├── routes/               # Express routing
│   │   └── types.ts              # Interfaces
│   ├── sos/
│   │   ├── controllers/
│   │   ├── services/
│   │   └── routes/
│   ├── agri/
│   │   ├── controllers/
│   │   ├── services/
│   │   └── routes/
│   ├── config/
│   │   ├── env.ts                # Environment variables
│   │   ├── logger.ts             # Winston logging
│   │   ├── prisma.ts             # Prisma client
│   │   └── redis.ts              # Redis client
│   └── middlewares/
│       ├── authenticateJWT.ts
│       ├── authorizeRoles.ts
│       ├── validateDistrict.ts
│       └── rateLimitXxx.ts
├── frontend/
│   ├── src/
│   │   ├── main.tsx              # React entry
│   │   ├── app/
│   │   │   ├── App.tsx           # Root component
│   │   │   └── store.ts          # Redux store
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   ├── sos/
│   │   │   ├── agri/
│   │   │   └── dashboard/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── components/
│   │   └── i18n/
│   └── vite.config.ts
├── ai/
│   └── agri/
│       ├── main.py               # FastAPI entry
│       ├── model.py              # TensorFlow inference
│       └── utils.py
├── prisma/
│   └── schema.prisma
├── sql/
│   └── schema.sql
├── docs/
│   ├── openapi.yaml
│   ├── SYSTEM_DESIGN.md
│   ├── DEPLOYMENT.md
│   └── sos-analytics.md
└── package.json
```

## Common Tasks

### 1. Add a New API Endpoint

**Backend (Express)**:

```typescript
// 1. src/yourmodule/routes/yourRoutes.ts
export const yourRouter = Router();
yourRouter.get("/resource/:id", authenticateJWT, validateDistrict, getResource);

// 2. src/yourmodule/controllers/yourController.ts
export async function getResource(req: Request, res: Response) {
  try {
    const { id } = req.params;
    const result = await yourService.getById(id);
    res.json(result);
  } catch (err) {
    res.status(400).json({ error: (err as Error).message });
  }
}

// 3. src/yourmodule/services/yourService.ts
export async function getById(id: string) {
  return prisma.yourTable.findUnique({ where: { id } });
}

// 4. src/app.ts
app.use("/api/your", yourRouter);
```

**Frontend (React + RTK Query)**:

```typescript
// src/features/yourmodule/yourApi.ts
export const yourApi = api.injectEndpoints({
  endpoints: (builder) => ({
    getResource: builder.query<Resource, string>({
      query: (id) => ({ url: `/your/resource/${id}`, method: "GET" }),
    }),
  }),
});

export const { useGetResourceQuery } = yourApi;

// Usage in component:
const { data, isLoading } = useGetResourceQuery(id);
```

### 2. Add Rate Limiting

```typescript
// src/middlewares/rateLimitXxx.ts
import { redis } from "../config/redis";

export async function rateLimitXxx(req: Request, res: Response, next: NextFunction) {
  const key = `ratelimit:xxx:${req.ip}`;
  const count = await redis.incr(key);

  if (count === 1) {
    await redis.expire(key, 60); // 1-minute window
  }

  if (count > 5) {
    return res.status(429).json({ error: "Too many requests" });
  }

  next();
}

// Add to route:
yourRouter.post("/action", rateLimit Xxx, handler);
```

### 3. Add Multi-language Support

```typescript
// src/i18n/locales/ta.json
{
  "common": {
    "loading": "ஏற்றுகிறது...",
    "error": "பிழை"
  },
  "sos": {
    "button_label": "உதவி எனக்கு",
    "case_created": "வழக்கு உருவாக்கப்பட்டது"
  }
}

// In React component:
import { useTranslation } from "react-i18next";

export function MyComponent() {
  const { t, i18n } = useTranslation();

  return (
    <div>
      <button onClick={() => i18n.changeLanguage("ta")}>Tamil</button>
      <h1>{t("sos.button_label")}</h1>
    </div>
  );
}
```

### 4. Deploy to AWS

```bash
# 1. Build backend
npm run build:backend

# 2. Build frontend
npm run build:frontend

# 3. Build Docker image
docker build -t deltacare-backend:latest .

# 4. Push to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin \
  123456789012.dkr.ecr.us-east-1.amazonaws.com
docker tag deltacare-backend:latest \
  123456789012.dkr.ecr.us-east-1.amazonaws.com/deltacare-backend:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/deltacare-backend:latest

# 5. Update ECS service
aws ecs update-service --cluster deltacare-prod \
  --service deltacare-backend-service --force-new-deployment

# 6. Deploy frontend
aws s3 sync frontend/dist s3://deltacare-frontend-prod/ --delete
aws cloudfront create-invalidation --distribution-id CFID --paths "/*"
```

### 5. Write a Test

```typescript
// src/yourmodule/__tests__/yourService.test.ts
import { describe, it, expect, beforeAll } from "@jest/globals";
import { yourService } from "../services/yourService";

describe("YourService", () => {
  describe("getById", () => {
    it("should return resource by ID", async () => {
      const result = await yourService.getById("id-123");

      expect(result).toBeDefined();
      expect(result.id).toBe("id-123");
    });

    it("should throw on missing ID", async () => {
      await expect(yourService.getById("invalid")).rejects.toThrow();
    });
  });
});

// Run tests:
npm test
```

### 6. Add a Database Migration

```bash
# 1. Update prisma/schema.prisma
model YourTable {
  id String @id @default(cuid())
  name String
  districtId String
  createdAt DateTime @default(now())
}

# 2. Create migration
npm run migrate

# 3. Name migration (e.g., "add_your_table")
# 4. Migration generates Prisma client automatically
npm run generate
```

### 7. Query with PostGIS (Geospatial)

```typescript
// Find officers within 5km of citizen
const officers = await prisma.$queryRaw`
  SELECT id, user_id, 
    ST_Distance(location, ST_Point(${longitude}, ${latitude}))::int as distance_m
  FROM police_officer
  WHERE district_id = ${districtId}
    AND ST_Distance(location, ST_Point(${longitude}, ${latitude})) < 5000
  ORDER BY distance_m ASC
  LIMIT 1
`;

// Or use unsafe raw query (not recommended):
const nearestOfficer = await prisma.$queryRawUnsafe(
  `SELECT * FROM police_officer 
   WHERE ST_Distance(location, $1) < $2
   ORDER BY ST_Distance(location, $1) ASC
   LIMIT 1`,
  `POINT(${longitude} ${latitude})`,
  5000,
);
```

### 8. Real-time Socket.io Events

```typescript
// Backend (emit):
io.to(`district:${districtId}`).emit("case_created", {
  caseId,
  citizenName,
  severity,
  location,
});

// Frontend (listen):
const socket = useSocket();

useEffect(() => {
  socket?.on("case_created", (data) => {
    console.log("New case:", data);
    // Update Redux, show notification, etc.
  });
}, [socket]);
```

### 9. Offline Queue (IndexedDB)

```typescript
// src/services/offlineQueue.ts
await enqueueOffline({
  action: "sos_create",
  data: { latitude, longitude, severity },
});

// Auto-syncs on reconnect
useEffect(() => {
  const handleOnline = async () => {
    const queue = await processOfflineQueue();
    // Retry all failed requests
  };

  window.addEventListener("online", handleOnline);
  return () => window.removeEventListener("online", handleOnline);
}, []);
```

### 10. Audit Logging

```typescript
// In service after action:
await auditLog({
  userId: user.id,
  action: "CASE_ESCALATED",
  entityType: "EmergencyCase",
  entityId: caseId,
  oldState: { escalationLevel: 0 },
  newState: { escalationLevel: 1 },
  districtId,
});

// Query audit trail:
const trail = await prisma.auditLog.findMany({
  where: { entityId: caseId },
  orderBy: { createdAt: "desc" },
});
```

## Debugging Tips

### Check JWT Token

```bash
# Decode (run in browser console):
const parts = token.split('.');
console.log(JSON.parse(atob(parts[1])));
```

### View Redis Keys

```bash
redis-cli
> KEYS "*"
> GET ratelimit:otp:192.168.1.1
> DEL ratelimit:otp:192.168.1.1
```

### Monitor Logs

```bash
# Backend logs
tail -f logs/backend.log | grep ERROR

# Frontend (browser console)
localStorage.setItem('debug', '*');

# Database logs
psql deltacare
> SELECT * FROM pg_log_statement;
```

### Performance Profiling

```bash
# Node.js profiling
node --prof src/server.ts
node --prof-process isolate-*.log > profile.txt

# Database query analysis
EXPLAIN ANALYZE SELECT * FROM emergency_case ...;
```

## Security Checklist

- [ ] Never commit `.env` (use `.env.example`)
- [ ] Hash sensitive data (bcryptjs for passwords/OTPs)
- [ ] Validate districtId on all queries
- [ ] Use parameterized Prisma queries
- [ ] Rate limit API endpoints
- [ ] Sanitize user input (Zod validation)
- [ ] Log all security events
- [ ] Use HTTPS in production
- [ ] Rotate JWT secrets quarterly
- [ ] Monitor failed login attempts

## Common Errors

| Error                               | Cause                   | Fix                                                 |
| ----------------------------------- | ----------------------- | --------------------------------------------------- |
| Cannot find module '@prisma/client' | Missing npm install     | `npm install && npm run generate`                   |
| PostGIS not found                   | Extension not installed | `psql <db> -c "CREATE EXTENSION postgis;"`          |
| Rate limit not working              | Redis not running       | `redis-server` or Docker container                  |
| Socket.io not connecting            | CORS issue              | Add frontend URL to `io({ cors: { origin: ... } })` |
| OTP expires immediately             | TTL set to 0            | Check `REDIS_OTP_TTL` env var                       |
| Token JWT iat in future             | Clock skew              | Sync server time, use `await` in tests              |

## Useful Commands

```bash
# Development
npm run dev                    # All services
npm run dev:backend            # Backend only
npm run dev:frontend           # Frontend only
npm run dev:ai                 # AI service

# Database
npm run migrate                # Create migration
npm run migrate:prod           # Apply in production
npm run studio                 # Prisma Studio (visual editor)

# Testing
npm test                       # All tests
npm test -- --watch            # Watch mode
npm run test:frontend          # Frontend only

# Building
npm run build                  # Build all
npm run build:backend          # Backend TypeScript
npm run build:frontend         # Frontend with Vite

# Linting
npm run lint                   # Check code

# Deployment
docker build -t deltacare .
docker run -p 3000:3000 deltacare
```

---

**Need Help?**

- Backend issues: Check `src/config/env.ts` for missing env vars
- Frontend issues: Check React DevTools in browser
- Database issues: Check `sql/schema.sql` application
- AI issues: Check `ai/agri/main.py` logs
