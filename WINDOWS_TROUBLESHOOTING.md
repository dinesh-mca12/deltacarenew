# 🔧 Windows-Specific Troubleshooting Guide

> Solutions for common issues on Windows 10/11 systems

---

## PowerShell Execution Policy Error

### ❌ Error

```
.\venv\Scripts\Activate.ps1 : File Cannot be Loaded
ExecutionPolicy: RemoteSigned
```

### ✅ Solution

```powershell
# Allow script execution for current user
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Confirm by typing: Y
# Now try again:
.\venv\Scripts\Activate.ps1
```

---

## Docker Socket Error

### ❌ Error

```
error during connect: This error may indicate that the docker daemon
is not running: invalid argument
```

### ✅ Solutions

1. **Start Docker Desktop:**
   - Open Windows Start menu
   - Search for "Docker Desktop"
   - Click to launch
   - Wait for system tray icon to appear

2. **Check Docker is running:**

   ```powershell
   docker ps
   ```

3. **If still not working:**
   - Right-click Docker icon in taskbar
   - Select "Restart"
   - Wait 30 seconds
   - Try again

---

## Port Already in Use

### ❌ Error

```
Error: listen EADDRINUSE: address already in use :::3000
```

### ✅ Solution

**Option 1: Kill the process using the port**

```powershell
# Find process using port 3000
netstat -ano | findstr :3000

# Example output:
# TCP    0.0.0.0:3000    0.0.0.0:0    LISTENING    1234

# Kill the process (replace 1234 with actual PID)
taskkill /PID 1234 /F

# Verify it's gone
netstat -ano | findstr :3000  # Should be empty
```

**Option 2: Use different port**

```powershell
# Set environment variable for different port
$env:PORT=3001
npm run dev:backend
```

**Ports to check:**

```powershell
netstat -ano | findstr :3000       # Backend
netstat -ano | findstr :5173       # Frontend
netstat -ano | findstr :8000       # AI Service
netstat -ano | findstr :5432       # PostgreSQL
netstat -ano | findstr :6379       # Redis
```

---

## WSL2 / Docker Memory Issues

### ❌ Error

```
ERROR: No space left on device
or
Out of memory error
```

### ✅ Solution

**Check Docker resources:**

```powershell
# In PowerShell
docker info | findstr -A 5 "Memory"
```

**Increase Docker memory:**

1. Open Docker Desktop
2. Click ⚙️ (Settings)
3. Go to **Resources** → **Memory**
4. Increase to at least **4GB**
5. Apply & Restart

**Clean up Docker:**

```powershell
# Remove unused containers
docker container prune -f

# Remove unused images
docker image prune -f

# Remove unused volumes
docker volume prune -f

# Full cleanup (WARNING: removes all stopped containers)
docker system prune -a
```

---

## Node Modules Corruption

### ❌ Error

```
npm ERR! code MODULE_NOT_FOUND
npm ERR! Cannot find module '@prisma/client'
```

### ✅ Solution

```powershell
# Clean reinstall
cd d:\deltacarenew

# Remove old modules
rm -r node_modules
rm package-lock.json

# Clear npm cache
npm cache clean --force

# Reinstall
npm install

# Generate Prisma
npm run generate
```

---

## Python Virtual Environment Issues

### ❌ Error 1: venv not activating

```
.\venv\Scripts\Activate.ps1 : File Cannot be Loaded
```

### ✅ Solution

```powershell
# Recreate virtual environment
cd d:\deltacarenew\ai
rm -r venv

# Create new one
python -m venv venv

# Activate
.\venv\Scripts\Activate.ps1

# Install packages
pip install -r requirements.txt
```

### ❌ Error 2: Python not found

```
python : The term 'python' is not recognized
```

### ✅ Solution

```powershell
# Try python3
python3 --version

# If that works, use it:
python3 -m venv venv
python3 -m pip install -r requirements.txt

# Or reinstall Python and make sure to check "Add to PATH"
```

---

## Database Connection Issues

### ❌ Error

```
ERROR: connect ECONNREFUSED 127.0.0.1:5432
Client error: ECONNREFUSED
```

### ✅ Solution

```powershell
# Check if PostgreSQL container is running
docker-compose ps

# If not, start it
docker-compose up -d

# Check logs
docker logs deltacare-postgres

# If still not working, restart
docker-compose restart postgres

# Wait for database to start (check for "ready to accept connections")
docker logs deltacare-postgres | findstr "ready"
```

---

## Redis Connection Issues

### ❌ Error

```
ERROR: Redis Server error connect ECONNREFUSED 127.0.0.1:6379
ECONNREFUSED ERR_REDIS_CONNECTION_REFUSED
```

### ✅ Solution

```powershell
# Restart Redis
docker-compose restart redis

# Test connection
docker exec deltacare-redis redis-cli ping
# Should return: PONG

# If still not working, check logs
docker logs deltacare-redis
```

---

## npm install Takes Forever

### ❌ Symptom

```
npm install is hanging or very slow
```

### ✅ Solution

```powershell
# Use different registry
npm config set registry https://registry.npmjs.org/

# Or use faster registry
npm config set registry https://mirrors.aliyun.com/npm/aliyun

# Increase timeout
npm config set fetch-timeout 120000

# Try install again
npm install
```

---

## Long Path Names Error (Windows)

### ❌ Error

```
ERROR: The filename or extension is too long
```

### ✅ Solution

**Enable long paths in Windows (Admin needed):**

1. Open Command Prompt **as Administrator**:
   - Right-click Command Prompt
   - Select "Run as administrator"

2. Run this command:

   ```cmd
   reg add HKLM\SYSTEM\CurrentControlSet\Control\FileSystem /v LongPathsEnabled /t REG_DWORD /d 1
   ```

3. Restart your computer

4. Then try npm install again from PowerShell

---

## Permission Denied Errors

### ❌ Error

```
EACCES: permission denied, access 'C:\Users\...'
```

### ✅ Solution

**Option 1: Run terminal as Administrator**

1. Right-click PowerShell
2. Select "Run as Administrator"
3. Run your commands

**Option 2: Fix npm permissions (permanent)**

```powershell
# In Admin PowerShell
npm install -g npm
npm cache clean --force
```

---

## .env File Not Found

### ❌ Error

```
error: no such file or directory, open '.env'
```

### ✅ Solution

```powershell
cd d:\deltacarenew

# Check if .env exists
ls -la | findstr ".env"

# If missing, copy from example
Copy-Item .env.example .env

# Verify
cat .env
```

---

## Vite Port Already in Use

### ❌ Error

```
Port 5173 is in use, trying another one...
```

### ✅ Solution

```powershell
# Find process on port 5173
netstat -ano | findstr :5173

# Kill it
taskkill /PID <PID> /F

# Or let Vite use a different port
cd d:\deltacarenew\frontend
npm run dev -- --port 5174
```

---

## ESLint/TypeScript Errors After npm install

### ❌ Error

```
TypeError: Cannot read property 'length' of undefined
ESLint errors throughout the project
```

### ✅ Solution

```powershell
# Generate Prisma client
npm run generate

# Build TypeScript
npm run build:backend

# If still issues, clear and reinstall
npm cache clean --force
rm -r node_modules
npm install
npm run generate
```

---

## Docker Compose Version Mismatch

### ❌ Error

```
ERROR: version in "./docker-compose.yml" is invalid
```

### ✅ Solution

```powershell
# Update to latest Docker Desktop (includes docker-compose v2)
docker compose --version

# Use new syntax (without hyphen)
docker compose up -d      # New
docker compose ps

# Or downgrade to old version if needed
docker-compose --version
```

---

## Prisma Studio Won't Open

### ❌ Error

```
Prisma Studio failed to open
```

### ✅ Solution

```powershell
# Try explicit browser open
npx prisma studio --browser "chrome"

# Or just open manually
# http://localhost:5555

# If database not connected:
npm run migrate
npm run generate
npx prisma db seed
npx prisma studio
```

---

## TensorFlow Installation Issues

### ❌ Error

```
ERROR: No matching distribution found for tensorflow
```

### ✅ Solution

```powershell
cd d:\deltacarenew\ai

# Use CPU version (no GPU needed for dev)
pip install tensorflow-cpu

# Or switch to a specific version
pip install tensorflow==2.13.0

# See what's installed
pip list | findstr tensor
```

---

## Git Line Ending Issues

### ❌ Issues

```
LF vs CRLF warnings
File content changed (but not really)
```

### ✅ Solution

```powershell
# Configure Git for Windows
git config --global core.autocrlf true

# Or per-project
cd d:\deltacarenew
git config core.autocrlf true
```

---

## System Environment Problems

### ✅ Verify All Path Variables

```powershell
# Check Node.js
where node
# Should show: C:\Program Files\nodejs\node.exe

# Check Python
where python
# Should show: C:\Users\YourUser\AppData\Local\Programs\Python\Python3.x\python.exe

# Check Docker
where docker
# Should show: C:\Program Files\Docker\Docker\resources\bin\docker.exe
```

If any are missing, that tool isn't in PATH - reinstall and check "Add to PATH"

---

## Generate vs Build Confusion

### Quick Reference

```powershell
# Generate Prisma Client (required after schema changes)
npm run generate         # Read schema.prisma, create .prisma/client

# Build Backend (compile TypeScript to JavaScript)
npm run build:backend    # Compile src/ → dist/

# Build Frontend (prepare for deployment)
npm run build:frontend   # Build frontend/ for production

# Migrate Database (apply schema changes)
npm run migrate          # Create/update database tables

# Seed Database (populate sample data)
npx prisma db seed      # Run prisma/seed.ts
```

**Typical order:**

1. After `schema.prisma` changes: `npm run generate`
2. To start dev environment: `npm run migrate`
3. For sample data: `npx prisma db seed`
4. To run locally: `npm run dev:backend`
5. For production: `npm run build:backend` then `npm start`

---

## Still Stuck?

```powershell
# Run the verification script
python verify_setup.py

# Check all logs
docker-compose logs -f

# Show current environment
echo $env:PATH
echo $env:NODE_ENV
npm config list
```

---

## Final Nuclear Option

### ⚠️ Only if nothing else works

```powershell
# THIS DELETES EVERYTHING - BACKUP FIRST!

# Stop Docker
docker-compose down -v

# Remove all Docker containers/images/volumes
docker system prune -a --volumes

# Remove node_modules and lock files
rm -r node_modules
rm -r frontend/node_modules
rm -r ai/venv
rm package-lock.json
rm frontend/package-lock.json

# Clear npm cache
npm cache clean --force

# Now start fresh from Phase 1 of COMPLETE_SETUP_GUIDE.md
```

---

**For additional help, check:**

- [COMPLETE_SETUP_GUIDE.md](COMPLETE_SETUP_GUIDE.md)
- [REQUIREMENTS_AND_CHECKLIST.md](REQUIREMENTS_AND_CHECKLIST.md)
- [LAUNCH_SUMMARY.md](LAUNCH_SUMMARY.md)
