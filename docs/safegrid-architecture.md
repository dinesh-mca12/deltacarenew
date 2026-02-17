# SafeGrid Emergency Response System

## Overview

SafeGrid is a one-tap emergency response system designed for low-latency officer dispatch, SLA tracking, and escalation governance.

## Core flows

**Citizen SOS → Nearest Officer → Live Tracking → SLA Monitoring → Escalation**

### One-tap activation

- Prominent red SOS button.
- Gesture triggers: shake detection (accelerometer) or voice ("help me").
- Offline queueing if no network available.

### Geospatial assignment

- PostGIS distance query finding nearest constable within radius.
- Fallback to SI → Inspector if constable unavailable.
- Real-time workload consideration.

### Real-time tracking

- WebSocket events for case creation, assignment, escalation, SLA warnings.
- Citizen receives officer ETA and live location.
- Officer receives case details and can accept/reject (3-min timeout).

### SLA enforcement

- 30-minute default SLA from case creation.
- Automatic escalation if not acknowledged in 3 minutes.
- Breach flag triggers Intelligence Engine notification.

### Escalation chain

Constable → SI → Inspector → SP → Collector

3-minute timeout per level before re-assignment.

## Security & edge cases

- Rate limit: 5 SOS per minute per IP.
- Prevent GPS spoofing by validating coordinates within district.
- False alarm detection via repetition tracking.
- WebSocket disconnect → fallback to SMS alert.

## Tables

- `emergency_case`: Main case record with geolocation and SLA tracking.
- `police_officer`: Officer profiles with PostGIS location.
- `assignment`: Officer-to-case assignments with timing.
- `case_timeline`: Audit trail of actions (created, assigned, escalated, resolved).
- `risk_score`: Intelligence aggregation of case severity.
- `officer_performance`: Monthly officer metrics.

## Integration

- **Intelligence Engine**: Case data feeds into RiskScore for heatmap and trend analysis.
- **SLA Engine**: Deadline enforcement with breach notifications.
- **Audit System**: Complete timeline of all actions.
- **Notification System**: WebSocket and SMS fallback.
