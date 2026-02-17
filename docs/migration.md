# DeltaCare Prisma Migration Workflow

1. Install Prisma client and CLI

- npm install prisma @prisma/client

2. Initialize Prisma

- npx prisma init

3. Configure DATABASE_URL in .env

- Example: postgres://user:pass@localhost:5432/deltacare

4. Enable extensions

- Run sql/schema.sql once in the database to enable extensions and create schema.

5. Generate Prisma client

- npx prisma generate

6. Apply migrations for schema changes

- npx prisma migrate dev --name init

7. Verify

- npx prisma studio

Notes:

- For production, use prisma migrate deploy.
- Keep audit log table append-only; do not allow updates or deletes.
