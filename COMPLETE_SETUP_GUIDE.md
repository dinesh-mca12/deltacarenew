# DeltaCare - Complete Setup & Verification Guide

## 🎯 System Requirements Checklist

### **YOU NEED TO PROVIDE:**

#### 1. **Docker Desktop** (Required)

- Download: https://www.docker.com/products/docker-desktop
- Windows: Download Docker Desktop for Windows
- Ensure Docker is running (you'll see Docker icon in taskbar)
- Verify: Open PowerShell and run:
  ```powershell
  docker --version
  docker run hello-world
  ```

#### 2. **Node.js 18+** (Required)

- Download: https://nodejs.org/ (LTS version 18+)
- Verify: Open PowerShell and run:
  ```powershell
  node --version
  npm --version
  ```
  Should show: v18.x.x or higher

#### 3. **Python 3.8+** (Required for AI service)

- Download: https://www.python.org/downloads/
- Windows: Check "Add Python to PATH" during installation
- Verify: Open PowerShell and run:
  ```powershell
  python --version
  ```
  Should show: 3.8 or higher

#### 4. **Git** (Recommended)

- Download: https://git-scm.com/download/win
- Optional but useful for version control

---

## 📋 Step-by-Step Setup

### **Phase 1: Environment Setup** (5 minutes)

1. **Copy environment file:**

   ```powershell
   cd d:\deltacarenew
   cp .env.example .env
   ```

2. **Verify .env file** - Open `d:\deltacarenew\.env` in VS Code
   ```dotenv
   DATABASE_URL="postgresql://postgres:admin123@localhost:5432/deltacare?schema=public"
   PORT=3000
   NODE_ENV=development
   REDIS_URL="redis://localhost:6379"
   JWT_SECRET="your-secret-key-here"
   # ... other configs
   ```
   ✅ Leave as-is for local development (Docker will handle these)

### **Phase 2: Start Docker Services** (3 minutes)

1. **Start Docker containers:**

   ```powershell
   cd d:\deltacarenew
   docker-compose up -d
   ```

   Expected output:

   ```
   ✓ Container deltacare-postgres  Started
   ✓ Container deltacare-redis  Started
   ```

2. **Verify services are running:**

   ```powershell
   docker-compose ps
   ```

   Should show both containers with status "Up"

3. **Wait for database to be ready** (watch health checks):
   ```powershell
   docker logs deltacare-postgres -f
   ```
   Wait for: "database system is ready to accept connections"
   Then press Ctrl+C

### **Phase 3: Install & Configure Backend** (10 minutes)

1. **Install root dependencies:**

   ```powershell
   cd d:\deltacarenew
   npm install
   ```

   ⏱️ This takes 3-5 minutes

2. **Generate Prisma client:**

   ```powershell
   npm run generate
   ```

   Expected: "✔ Generated Prisma Client"

3. **Run database migrations:**

   ```powershell
   npm run migrate
   ```

   Expected: "✓ Created migration"

4. **Seed database with sample data:**
   ```powershell
   npx prisma db seed
   ```
   Expected: District, users, and roles created

### **Phase 4: Setup Python AI Service** (5 minutes)

1. **Create virtual environment:**

   ```powershell
   cd d:\deltacarenew\ai
   python -m venv venv
   ```

2. **Activate virtual environment:**

   ```powershell
   # Windows PowerShell
   .\venv\Scripts\Activate.ps1

   # If you get execution policy error, run:
   # Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

3. **Install Python dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
   ⏱️ This takes 5-10 minutes (TensorFlow is large)

### **Phase 5: Setup Frontend** (5 minutes)

1. **Install frontend dependencies:**
   ```powershell
   cd d:\deltacarenew\frontend
   npm install
   ```
   ⏱️ This takes 2-3 minutes

---

## 🚀 Starting the Development Environment

### **Terminal 1 - Backend Server:**

```powershell
cd d:\deltacarenew
npm run dev:backend
```

Expected output:

```
server.started { port: 3000 }
```

### **Terminal 2 - Frontend Server:**

```powershell
cd d:\deltacarenew\frontend
npm run dev
```

Expected output:

```
VITE v5.x.x  ready in X ms
Local:        http://localhost:5173/
```

### **Terminal 3 - AI Service:**

```powershell
cd d:\deltacarenew\ai
# Activate venv first (if not already activated)
.\venv\Scripts\Activate.ps1
python -m uvicorn agri.main:app --reload --port 8000
```

Expected output:

```
Uvicorn running on http://127.0.0.1:8000
```

---

## ✅ Verification Checklist

After all terminals are running, verify everything works:

### 1. **Database Connection** ✓

```powershell
# In a new terminal
cd d:\deltacarenew
npx prisma studio
```

Should open Prisma Studio at http://localhost:5555 with data visible

### 2. **Backend API** ✓

Open browser and go to: http://localhost:3000/health
Expected: Status 200 (or similar response)

### 3. **Frontend UI** ✓

Open browser and go to: http://localhost:5173
Expected: DeltaCare login page visible

### 4. **Redis Cache** ✓

```powershell
docker exec deltacare-redis redis-cli ping
```

Expected: PONG

### 5. **AI Service** ✓

Open browser and go to: http://localhost:8000/docs
Expected: FastAPI Swagger UI with /predict endpoint

---

## 🐛 Common Issues & Solutions

### **Problem: Docker containers won't start**

```powershell
# Solution: Check Docker is running
docker ps

# If error, restart Docker Desktop and run:
docker-compose up -d
```

### **Problem: Port already in use (3000, 5173, etc.)**

```powershell
# Find and kill the process
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

### **Problem: "MODULE_NOT_FOUND" for Python packages**

```powershell
# Make sure you're in the virtual environment
cd d:\deltacarenew\ai
.\venv\Scripts\Activate.ps1
pip list  # Should show installed packages
```

### **Problem: Database migration fails**

```powershell
# Reset database (CAUTION: Deletes all data)
npm run migrate:reset

# Then seed again
npx prisma db seed
```

### **Problem: "Cannot find module @prisma/client"**

```powershell
npm install
npm run generate
```

### **Problem: Redis connection refused**

```powershell
# Check redis container is running
docker ps
docker logs deltacare-redis

# If stopped, restart:
docker-compose restart redis
```

---

## 📊 System Architecture

```
Your Computer (Windows)
├── Docker
│   ├── PostgreSQL (Port 5432) ✓
│   └── Redis (Port 6379) ✓
├── Node.js Backend (Port 3000) ✓
│   └── Connects to PostgreSQL + Redis
├── Frontend (Port 5173) ✓
│   └── Connects to Backend
└── Python AI (Port 8000) ✓
    └── FastAPI Microservice
```

---

## 🛑 **CRITICAL NEXT STEPS FOR YOU:**

1. ✅ Download Docker Desktop
2. ✅ Download Node.js 18+
3. ✅ Download Python 3.8+
4. ✅ Follow Phase 1-5 setup steps
5. ✅ Start all 3 terminals
6. ✅ Run verification checks

---

## 📞 Quick Reference - All Commands

```powershell
# Start everything
docker-compose up -d
npm install
npm run generate
npm run migrate
cd frontend && npm install && cd ..
cd ai && python -m venv venv && .\venv\Scripts\Activate.ps1 && pip install -r requirements.txt

# Run development
npm run dev:backend       # Terminal 1
cd frontend && npm run dev  # Terminal 2
cd ai && python -m uvicorn agri.main:app --reload --port 8000  # Terminal 3

# Database management
npm run studio            # Open Prisma Studio
npm run migrate:reset     # Reset database
npx prisma db seed        # Seed data

# Cleanup
docker-compose down
docker volume prune
```

---

## ✨ Success Indicators

When everything is working:

- ✅ Backend running at http://localhost:3000
- ✅ Frontend running at http://localhost:5173
- ✅ AI Service running at http://localhost:8000/docs
- ✅ PostgreSQL responding to queries
- ✅ Redis cache operational
- ✅ Prisma Studio showing data at http://localhost:5555
- ✅ No console errors in any terminal

**You're ready to develop!** 🎉
