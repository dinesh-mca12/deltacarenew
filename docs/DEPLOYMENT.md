# DeltaCare Deployment & Scaling Guide

## Cloud Deployment Options

### AWS Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│ CloudFront (CDN)                                             │
└──────────────────────────┬──────────────────────────────────┘
                           │
       ┌───────────────────┼───────────────────┐
       │                   │                   │
    ┌──▼──┐            ┌───▼────┐          ┌──▼──┐
    │ S3  │            │  ALB   │          │ API │
    └─────┘            └────┬───┘          └─────┘
                            │
                ┌───────────┬┴─────────┐
                │           │         │
            ┌───▼───┐  ┌────▼──┐  ┌──▼───┐
            │ ECS   │  │Lambda │  │RDS   │
            │Tasks  │  │Jobs   │  │Proxy │
            └───────┘  └───────┘  └──┬───┘
                                    │
                            ┌───────▼────────┐
                            │ RDS PostgreSQL │
                            │ (Multi-AZ)     │
                            └────────────────┘

            ┌──────────────┐
            │ ElastiCache  │
            │ Redis        │
            │ (Multi-AZ)   │
            └──────────────┘
```

## Backend Deployment on AWS ECS

### 1. Create ECR Repository

```bash
# Create repository
aws ecr create-repository --repository-name deltacare-backend --region us-east-1

# Build and push image
cd .
docker build -t deltacare-backend:latest .
docker tag deltacare-backend:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/deltacare-backend:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/deltacare-backend:latest
```

### 2. Create ECS Cluster

```bash
# Create cluster
aws ecs create-cluster --cluster-name deltacare-prod

# Create task definition
aws ecs register-task-definition --cli-input-json file://backend-task-definition.json
```

**backend-task-definition.json:**

```json
{
  "family": "deltacare-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "123456789012.dkr.ecr.us-east-1.amazonaws.com/deltacare-backend:latest",
      "portMappings": [
        {
          "containerPort": 3000,
          "hostPort": 3000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "NODE_ENV",
          "value": "production"
        },
        {
          "name": "DATABASE_URL",
          "value": "postgresql://..."
        },
        {
          "name": "REDIS_URL",
          "value": "redis://..."
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/deltacare-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### 3. Create Load Balancer

```bash
# Create Application Load Balancer
aws elbv2 create-load-balancer \
  --name deltacare-alb \
  --subnets subnet-12345678 subnet-87654321 \
  --security-groups sg-12345678

# Create target group
aws elbv2 create-target-group \
  --name deltacare-backend-tg \
  --protocol HTTP \
  --port 3000 \
  --vpc-id vpc-12345678
```

### 4. Create ECS Service

```bash
aws ecs create-service \
  --cluster deltacare-prod \
  --service-name deltacare-backend-service \
  --task-definition deltacare-backend \
  --desired-count 3 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-12345678],securityGroups=[sg-12345678],assignPublicIp=ENABLED}" \
  --load-balancers targetGroupArn=arn:aws:elasticloadbalancing:...,containerName=backend,containerPort=3000
```

### 5. Auto-scaling

```bash
# Create auto scaling target
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --resource-id service/deltacare-prod/deltacare-backend-service \
  --scalable-dimension ecs:service:DesiredCount \
  --min-capacity 3 \
  --max-capacity 10

# Create scaling policy (CPU-based)
aws application-autoscaling put-scaling-policy \
  --policy-name deltacare-cpu-scaling \
  --service-namespace ecs \
  --resource-id service/deltacare-prod/deltacare-backend-service \
  --scalable-dimension ecs:service:DesiredCount \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration \
    "TargetValue=70.0,PredefinedMetricSpecification={PredefinedMetricType=ECSServiceAverageCPUUtilization},ScaleOutCooldown=60,ScaleInCooldown=300"
```

## Frontend Deployment on AWS S3 + CloudFront

### 1. Build Frontend

```bash
npm run build:frontend
```

### 2. Create S3 Bucket

```bash
aws s3 mb s3://deltacare-frontend-prod --region us-east-1

# Enable static website hosting
aws s3api put-bucket-website \
  --bucket deltacare-frontend-prod \
  --website-configuration file://website-config.json
```

**website-config.json:**

```json
{
  "IndexDocument": {
    "Suffix": "index.html"
  },
  "ErrorDocument": {
    "Key": "index.html"
  }
}
```

### 3. Upload Build Files

```bash
aws s3 sync frontend/dist/ s3://deltacare-frontend-prod/ --delete
```

### 4. Create CloudFront Distribution

```bash
aws cloudfront create-distribution --distribution-config file://cloudfront-config.json
```

## CI/CD Pipeline (GitHub Actions)

**.github/workflows/deploy.yml:**

```yaml
name: Deploy DeltaCare

on:
  push:
    branches: [main, staging]

env:
  AWS_REGION: us-east-1
  ECR_REGISTRY: ${{ secrets.AWS_ACCOUNT_ID }}.dkr.ecr.us-east-1.amazonaws.com

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Configure AWS Credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1

      - name: Login to ECR
        run: aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin $ECR_REGISTRY

      - name: Build Backend Image
        run: |
          docker build -t $ECR_REGISTRY/deltacare-backend:$GITHUB_SHA .
          docker push $ECR_REGISTRY/deltacare-backend:$GITHUB_SHA

      - name: Update ECS Service
        run: |
          aws ecs update-service \
            --cluster deltacare-prod \
            --service deltacare-backend-service \
            --force-new-deployment

      - name: Build Frontend
        run: npm run build:frontend

      - name: Deploy Frontend to S3
        run: aws s3 sync frontend/dist s3://deltacare-frontend-prod --delete

      - name: Invalidate CloudFront
        run: |
          aws cloudfront create-invalidation \
            --distribution-id ${{ secrets.CLOUDFRONT_DISTRIBUTION_ID }} \
            --paths "/*"
```

## Database Scaling

### RDS Read Replicas

```bash
# Create read replica
aws rds create-db-instance-read-replica \
  --db-instance-identifier deltacare-db-replica \
  --source-db-instance-identifier deltacare-db \
  --db-instance-class db.t3.medium
```

### Connection Pooling with PgBouncer

```ini
# pgbouncer.ini
[databases]
deltacare = host=deltacare-db.c9akciq32.us-east-1.rds.amazonaws.com port=5432 user=postgres password=secret

[pgbouncer]
pool_mode = transaction
max_client_conn = 1000
default_pool_size = 25
min_pool_size = 10
reserve_pool_size = 5
reserve_pool_timeout = 3
max_idle_time = 600
```

## Redis Clustering

### ElastiCache Cluster Setup

```bash
# Create Redis cluster (3 shards, 2 replicas each)
aws elasticache create-replication-group \
  --replication-group-description "DeltaCare Redis Cluster" \
  --replication-group-id deltacare-redis \
  --engine redis \
  --engine-version 7.0 \
  --cache-node-type cache.t3.medium \
  --num-cache-clusters 6 \
  --automatic-failover-enabled \
  --multi-az-enabled
```

## Monitoring & Alerts

### CloudWatch Dashboards

```bash
aws cloudwatch put-dashboard --dashboard-name deltacare-metrics --dashboard-body file://dashboard-body.json
```

### Key Metrics to Monitor

| Metric               | Threshold | Action                |
| -------------------- | --------- | --------------------- |
| CPU Utilization      | > 75%     | Scale up              |
| Memory Usage         | > 80%     | Alert + investigate   |
| SOS Response Time    | > 2s      | Alarm                 |
| Database Connections | > 80      | Add replicas          |
| Redis Memory         | > 85%     | Increase cluster size |
| SLA Breach Rate      | > 5%      | Post-mortem           |

### SNS Alerts

```bash
aws sns create-topic --name deltacare-alerts

# Subscribe to alerts
aws sns subscribe \
  --topic-arn arn:aws:sns:us-east-1:123456789012:deltacare-alerts \
  --protocol email \
  --notification-endpoint ops@deltacare.gov
```

## Disaster Recovery

### Database Backups

```bash
# Enable automated backups (35 days retention)
aws rds modify-db-instance \
  --db-instance-identifier deltacare-db \
  --backup-retention-period 35 \
  --backup-window 03:00-04:00

# Create manual snapshot
aws rds create-db-snapshot \
  --db-instance-identifier deltacare-db \
  --db-snapshot-identifier deltacare-db-2024-01-15
```

### Point-in-Time Recovery

```bash
# Restore to specific time
aws rds restore-db-instance-to-point-in-time \
  --source-db-instance-identifier deltacare-db \
  --target-db-instance-identifier deltacare-db-restored \
  --restore-time 2024-01-15T10:00:00Z
```

## Performance Tuning

### Query Optimization

```sql
-- Analysis queries
EXPLAIN ANALYZE SELECT * FROM emergency_case WHERE district_id = 'X' AND created_at > NOW() - INTERVAL '1 day';

-- Check index usage
SELECT schemaname, tablename, indexname, idx_scan
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;

-- Monitor query performance
SELECT query, calls, mean_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;
```

### Caching Strategy (Redis)

```bash
# Cache keys pattern
district:{districtId}:officers
prediction:{predictionId}
weather:{coordinates}:forecast
```

---

**See also:**

- [AWS Architecture Best Practices](https://docs.aws.amazon.com/architecture/wellarchitected-framework/)
- [ECS Task Placement Strategy](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-placement.html)
- [RDS Best Practices](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_BestPractices.html)
