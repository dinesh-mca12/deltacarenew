# DeltaCare Production Readiness Checklist

## Pre-Deployment (Before Going Live)

### Infrastructure Setup

- [ ] AWS account created + billing alerts configured
- [ ] VPC, subnets, security groups defined
- [ ] RDS PostgreSQL instance created (db.t3.medium, Multi-AZ)
  - [ ] PostGIS extension enabled
  - [ ] Automated backups configured (35-day retention)
  - [ ] Enhanced monitoring enabled
- [ ] ElastiCache Redis cluster created (3 shards, 2 replicas each)
- [ ] S3 buckets created for frontend + image storage
  - [ ] Versioning enabled for frontend
  - [ ] Server-side encryption enabled
  - [ ] Access logs enabled
- [ ] CloudFront distribution created (CDN for frontend)
  - [ ] SSL/TLS certificate issued
  - [ ] Origin access identity (OAI) configured
- [ ] Application Load Balancer (ALB) created
  - [ ] Target group configured for ECS backend
  - [ ] Health check endpoints verified
  - [ ] SSL/TLS listener configured

### Database Preparation

- [ ] PostgreSQL databases created
  - [ ] development
  - [ ] staging
  - [ ] production
- [ ] Schema migrations run (`npm run migrate:prod`)
- [ ] Database users created with limited permissions
  - [ ] Read-only user for analytics
  - [ ] Application user with table-level access
- [ ] Backup schedule verified (daily, 35-day retention)
- [ ] Point-in-time recovery tested (restore to test DB)
- [ ] Connection string encrypted in AWS Secrets Manager

### Secrets Management

- [ ] AWS Secrets Manager / Parameter Store configured
- [ ] Secrets stored:
  - [ ] DATABASE_URL
  - [ ] JWT_SECRET (strong, 32+ chars)
  - [ ] JWT_PUBLIC_KEY (if using RS256)
  - [ ] JWT_PRIVATE_KEY (if using RS256)
  - [ ] REDIS_URL
  - [ ] SMS_PROVIDER_API_KEY
  - [ ] OPENWEATHER_API_KEY
  - [ ] AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY
- [ ] Rotation policy configured (every 90 days)
- [ ] Access logs enabled for Secrets Manager

### CI/CD Pipeline

- [ ] GitHub repository created + access control configured
- [ ] GitHub Secrets configured:
  - [ ] AWS_ACCESS_KEY_ID
  - [ ] AWS_SECRET_ACCESS_KEY
  - [ ] DOCKER_REGISTRY_URL
- [ ] GitHub Actions workflows created:
  - [ ] `test.yml` (run tests on PR)
  - [ ] `build.yml` (build on push to main)
  - [ ] `deploy-staging.yml` (deploy to staging)
  - [ ] `deploy-prod.yml` (manual trigger to production)
- [ ] CodePipeline tested end-to-end
- [ ] Rollback procedure tested

### Container & Registry

- [ ] ECR repositories created:
  - [ ] deltacare-backend
  - [ ] deltacare-ai
- [ ] Dockerfile reviewed + optimized
  - [ ] Multi-stage builds for smaller images
  - [ ] Non-root user running application
  - [ ] Health check endpoint included
- [ ] Docker Compose tested locally
- [ ] Images pushed to ECR
- [ ] Image scanning enabled for vulnerabilities

### ECS Configuration

- [ ] ECS cluster created (deltacare-prod)
- [ ] Task definition created
  - [ ] CPU: 512 (adjustable)
  - [ ] Memory: 1024 MB (adjustable)
  - [ ] Environment variables mapped from Secrets Manager
  - [ ] CloudWatch Logs configuration
  - [ ] Health check endpoint (/health)
- [ ] ECS Service created
  - [ ] Desired count: 3 tasks (minimum)
  - [ ] Load balancer target group linked
  - [ ] Auto Scaling Group configured:
    - [ ] Min: 3 tasks
    - [ ] Max: 10 tasks
    - [ ] Target CPU: 70%

### Monitoring & Logging

- [ ] CloudWatch Log Groups created
  - [ ] /ecs/deltacare-backend
  - [ ] /ecs/deltacare-ai
  - [ ] /rds/deltacare
  - [ ] /lambda/jobs
- [ ] CloudWatch Dashboards created
  - [ ] Backend metrics (CPU, memory, request rate, error rate)
  - [ ] Database metrics (connections, query time, replication lag)
  - [ ] Redis metrics (memory, operations, evictions)
  - [ ] SOS metrics (cases/hour, response time, SLA breach rate)
- [ ] Alarms configured:
  - [ ] CPU > 80% → Auto-scale
  - [ ] Error rate > 1% → Page on-call
  - [ ] SLA breach rate > 5% → High-priority alert
  - [ ] Database replication lag > 1s → Critical alert
  - [ ] Redis memory > 90% → Scale cluster
- [ ] Log retention policies set (30 days minimum)
- [ ] Log aggregation to centralized platform (optional: Splunk, DataDog)

### Security & Compliance

- [ ] Security group rules audited (least-privilege)
  - [ ] Backend: Accept only ALB traffic
  - [ ] Database: Accept only backend traffic
  - [ ] Redis: Accept only backend traffic
- [ ] IAM roles created + policies least-privilege
  - [ ] ECS task role (read secrets, write logs, S3 access)
  - [ ] Lambda role (update ECS, access secrets)
- [ ] SSL/TLS certificates created + stored in ACM
  - [ ] Backend API certificate
  - [ ] Frontend CDN certificate
  - [ ] Certificate auto-renewal configured
- [ ] WAF (Web Application Firewall) configured
  - [ ] DDoS protection enabled
  - [ ] SQL injection rules enabled
  - [ ] Rate limiting rules (5 req/s per IP)
- [ ] VPC Flow Logs enabled (network traffic audit)
- [ ] Data encryption enabled
  - [ ] At rest (RDS encryption, S3 encryption, Redis encryption)
  - [ ] In transit (TLS 1.3 minimum)

### Backup & Disaster Recovery

- [ ] Database backup tested
  - [ ] Manual snapshot created
  - [ ] Snapshot tested (restore to non-prod DB)
  - [ ] Automated backup schedule verified
- [ ] IaC stored in version control
  - [ ] CloudFormation templates / Terraform modules
  - [ ] Configuration files committed
- [ ] Runbook created for common failures
  - [ ] Database failover
  - [ ] Backend restart
  - [ ] Frontend deployment rollback
- [ ] Disaster recovery plan documented
  - [ ] RTO: 1 hour target
  - [ ] RPO: 15 minutes target

---

## Pre-Launch (24 hours before)

### Final Testing

- [ ] E2E tests run against staging environment
  - [ ] OTP flow (request → verify → tokens)
  - [ ] SOS case creation → officer assignment → escalation
  - [ ] AgriShield prediction → weather fetch → recommendation
- [ ] Load testing completed
  - [ ] 1000 concurrent users on SOS endpoint
  - [ ] Database connection pool validated
  - [ ] Redis no evictions under load
- [ ] Chaos engineering test (optional)
  - [ ] Database connection loss → graceful degradation
  - [ ] Redis failure → fallback to DB cache
  - [ ] One backend instance failure → traffic redistributed

### Deployment Dry-run

- [ ] Full production deployment executed on staging
- [ ] Smoke tests passed
- [ ] Monitoring verified (metrics flowing)
- [ ] Rollback procedure tested
- [ ] Team trained on incident response

### Documentation

- [ ] Run book reviewed and distributed to team
- [ ] On-call rotation configured (Slack, PagerDuty, etc.)
- [ ] Escalation path defined (L1 → L2 → Director)
- [ ] Customer support checklist created

---

## Launch Day

### Pre-Launch (2 hours before)

- [ ] Team synced (all stakeholders on call)
- [ ] Monitoring dashboards open in war room
- [ ] Rollback plan confirmed with team
- [ ] Change log documented in wiki

### Deployment

- [ ] Frontend deployed to S3 + CloudFront invalidation
- [ ] Backend deployed to staging ECS (test in prod-like environment)
- [ ] Wait 15 minutes for stability metrics
- [ ] Backend rolled out to production (canary: 1 task → 3 tasks → full)
- [ ] Health checks passing for all tasks
- [ ] Database migrations successful (if any)
- [ ] Redis cache populated (warm-up if needed)

### Post-Launch Validation (1 hour)

- [ ] Production health endpoint responding
- [ ] CloudWatch metrics flowing
- [ ] No error rate increase
- [ ] WebSocket connections established
- [ ] OTP SMS delivery confirmed
- [ ] Sample SOS case created (end-to-end test)
- [ ] Sample AgriShield prediction completed
- [ ] Database query latency P99 < 1s
- [ ] Redis cache hit ratio > 80%

### Monitoring (First 4 hours)

- [ ] Error rate tracked (<0.1% target)
- [ ] Response time tracked (P99 < 1s target)
- [ ] SOS response time < 2s target
- [ ] No database connection pool exhaustion
- [ ] No Redis evictions
- [ ] User count increasing (adoption tracking)
- [ ] Team on-call ready for incidents
- [ ] Stakeholder communication every 30 minutes

---

## Post-Launch (First Week)

### Operations

- [ ] Daily status meetings (9 AM)
- [ ] Incident log maintained (Jira or GitHub Issues)
- [ ] Performance metrics reviewed daily
  - [ ] SLA breach rate (target: <2%)
  - [ ] API error rate (target: <0.1%)
  - [ ] Mean response time
  - [ ] Database replication lag
- [ ] Anomaly detection enabled (auto-alerting)

### Feedback Loop

- [ ] User feedback collected (surveys, support tickets)
- [ ] Bug reports triaged (P0 in 30 min, P1 in 4h, P2 in 24h)
- [ ] Hot-fixes deployed as needed
- [ ] Changelog updated for downstream teams

### Scaling

- [ ] Monitor ECS auto-scaling events
  - [ ] If constantly scaling up → increase task resources
  - [ ] If not scaling → adjust target CPU threshold
- [ ] Database connections monitored
  - [ ] If >80% → add read replicas or PgBouncer
- [ ] Redis memory monitored
  - [ ] If >85% → check eviction policy, adjust TTLs

### Security

- [ ] WAF logs reviewed for malicious patterns
- [ ] Access logs reviewed for unauthorized access attempts
- [ ] Secrets rotation scheduled (every 90 days)
- [ ] Vulnerability scanning enabled (ECR, npm, pip)

---

## Ongoing (Weekly / Monthly)

### Maintenance

- [ ] Dependency updates checked (npm, pip, packages)
  - [ ] Security updates applied immediately
  - [ ] Minor/patch updates batched weekly
- [ ] Database maintenance
  - [ ] VACUUM run weekly
  - [ ] Index fragmentation checked
  - [ ] Query performance analyzed
- [ ] Certificate expiration monitored (auto-renewal confirmed)

### Performance Optimization

- [ ] Slow queries identified + optimized (if P95 > 500ms)
- [ ] Cache hit ratios analyzed (target: >85%)
- [ ] CDN cache effectiveness reviewed (CloudFront metrics)
- [ ] Image optimization assessed (compression ratios)

### Capacity Planning

- [ ] Traffic trends analyzed
- [ ] Forecast growth for next quarter
- [ ] Resource scaling planned proactively
- [ ] Budget reviewed (AWS costs tracked)

### Disaster Recovery Drill

- [ ] Monthly: Scheduled backup restoration test
- [ ] Quarterly: Full failover simulation
- [ ] Document lessons learned

---

## Success Criteria (First 30 Days)

| Metric                | Target              | Actual |
| --------------------- | ------------------- | ------ |
| Uptime                | 99.9%               | —      |
| API Error Rate        | <0.1%               | —      |
| P99 Latency           | <1s                 | —      |
| SOS Response Time     | <2s                 | —      |
| SLA Breach Rate       | <2%                 | —      |
| User Adoption         | 100k+ active        | —      |
| Daily SOS Cases       | 50-100 per district | —      |
| Support Response Time | <4h                 | —      |

---

## Incident Response

### Severity Levels

**P0 (Critical)**

- 0 recovery time objective
- 30 minute on-call response
- Example: Database offline, SOS service unavailable
- Action: Trigger incident command center, notify director

**P1 (High)**

- 1 hour recovery time objective
- 2 hour response time SLA
- Example: 5% error rate, SLA breach rate spike
- Action: Dedicated debugger + SME

**P2 (Medium)**

- 4 hour recovery time objective
- 8 hour response time SLA
- Example: Memory leak, slow queries
- Action: Schedule for next sprint

**P3 (Low)**

- 24 hour recovery time objective
- Non-blocking, cosmetic issues
- Example: UI styling bug, typo
- Action: Add to backlog

### Escalation Path

```
Incident reported
    ↓
On-call L1 (engineer on rotation)
    ↓ (if unresolved in 30 min)
On-call L2 (senior engineer)
    ↓ (if unresolved in 60 min)
Engineering Manager
    ↓ (if unresolved in 120 min)
Director / VP
```

### Post-Incident Review

- [ ] Incident documented within 24h
- [ ] Root cause analysis completed within 48h
- [ ] Preventive measures identified
- [ ] Action items assigned with owners
- [ ] Team trained on lessons learned

---

## Rollback Triggers

Auto-rollback if ANY of these occur:

1. Error rate > 5% for 5 consecutive minutes
2. Response time P99 > 10s for 10 consecutive minutes
3. Database replication lag > 30s
4. Redis memory > 99% (cluster full)
5. Backend task failure rate > 50%

Manual rollback available via:

```bash
# Database
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier deltacare-db \
  --db-snapshot-identifier deltacare-db-pre-deploy

# Backend (ECS)
aws ecs update-service \
  --cluster deltacare-prod \
  --service deltacare-backend-service \
  --task-definition deltacare-backend:PREVIOUS-VERSION

# Frontend (CloudFront)
aws cloudfront create-invalidation \
  --distribution-id CFID \
  --paths "/*"
# (S3 versioning allows revert)
```

---

## Sign-off

- [ ] **CTO / Tech Lead**: `_________________` Date: `_______`
- [ ] **Infrastructure**: `_________________` Date: `_______`
- [ ] **Security**: `_________________` Date: `_______`
- [ ] **Product Manager**: `_________________` Date: `_______`
- [ ] **Operations / DevOps**: `_________________` Date: `_______`

---

**Document Version**: 1.0  
**Last Updated**: January 2024  
**Next Review**: March 2024
