# Local PostgreSQL (Docker)

## Start

- docker compose up -d

## Stop

- docker compose down

## Reset (drops data)

- docker compose down -v

## Verify

- docker compose ps
- docker compose logs -f postgres

## Prisma migrations

- npx prisma migrate dev --name init
- npx prisma migrate deploy

## Prisma client

- npx prisma generate
