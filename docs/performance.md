# DeltaCare Performance Notes

## Composite indexes

- Every operational table is scoped by district_id and time.
- Composite indexes (district_id, status) support tenant filtering and status queues.
- Additional composites by domain (district_id, service_type), (district_id, risk_level) support analytics.

## Partitioning by district

- Use LIST partitioning by district_id for large tables.
- For high-write tables (emergency_case, service_request, audit_log), subpartition by created_at monthly.
- Partitioning remains transparent to the Prisma client.

## Read replica readiness

- Keep analytics and command center queries read-only.
- Use a separate read replica or OLAP store for heavy reporting.

## Backup strategy

- Daily full backups, hourly WAL archiving.
- Quarterly restore drills with audit verification.
- Immutable audit logs stored in append-only storage.
