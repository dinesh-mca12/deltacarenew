# AgriShield Analytics Queries

## Disease frequency (district)

```sql
SELECT
  district_id,
  disease_name,
  COUNT(*) AS total_cases
FROM crop_prediction
WHERE deleted_at IS NULL
GROUP BY district_id, disease_name
ORDER BY total_cases DESC;
```

## Weekly trend (time-series)

```sql
SELECT
  date_trunc('week', created_at) AS week_start,
  disease_name,
  COUNT(*) AS total_cases
FROM crop_prediction
WHERE created_at >= now() - interval '90 days'
GROUP BY week_start, disease_name
ORDER BY week_start DESC;
```

## Heatmap prep (lat/long join placeholder)

```sql
SELECT
  district_id,
  disease_name,
  COUNT(*) AS total_cases
FROM crop_prediction
WHERE created_at >= now() - interval '30 days'
GROUP BY district_id, disease_name;
```
