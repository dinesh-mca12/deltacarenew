# SafeGrid Analytics & Intelligence

## Case status distribution

```sql
SELECT
  status,
  COUNT(*) AS total_cases
FROM emergency_case
WHERE deleted_at IS NULL
GROUP BY status
ORDER BY total_cases DESC;
```

## SLA breach rate (district)

```sql
SELECT
  district_id,
  COUNT(*) FILTER (WHERE sla_breached = TRUE) / COUNT(*)::FLOAT AS breach_rate
FROM emergency_case
WHERE EXTRACT(MONTH FROM created_at) = EXTRACT(MONTH FROM now())
GROUP BY district_id;
```

## Officer performance (response time)

```sql
SELECT
  po.id,
  u.name,
  AVG(EXTRACT(EPOCH FROM (a.accepted_at - a.assigned_at)) / 60)::INT AS avg_response_minutes,
  COUNT(a.id)::INT AS total_cases
FROM police_officer po
JOIN "user" u ON u.id = po.user_id
LEFT JOIN assignment a ON a.officer_id = po.id
WHERE po.deleted_at IS NULL
GROUP BY po.id, u.name
ORDER BY avg_response_minutes ASC;
```

## Heatmap data (emergency locations)

```sql
SELECT
  district_id,
  ST_AsGeoJSON(location) AS location_geojson,
  COUNT(*) AS incident_count,
  MAX(severity) AS max_severity
FROM emergency_case
WHERE created_at >= now() - interval '7 days'
GROUP BY district_id, location;
```

## Escalation chain

```sql
SELECT
  ec.id AS case_id,
  ec.escalation_level,
  COUNT(a.id) AS reassignments,
  EXTRACT(EPOCH FROM (MAX(a.closed_at) - ec.created_at)) / 60::INT AS resolution_minutes
FROM emergency_case ec
LEFT JOIN assignment a ON a.emergency_case_id = ec.id
WHERE ec.deleted_at IS NULL
GROUP BY ec.id, ec.escalation_level;
```
