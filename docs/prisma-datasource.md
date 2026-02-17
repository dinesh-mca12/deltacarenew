# Prisma datasource

The Prisma datasource uses the DATABASE_URL from .env:

```
datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}
```
