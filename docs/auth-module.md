# DeltaCare OTP Authentication Module

## Folder structure

- src/
  - auth/
    - controllers/
    - routes/
    - services/
    - types.ts
  - config/
  - middlewares/
  - utils/

## Environment variables

- DATABASE_URL
- REDIS_URL
- JWT_SECRET
- JWT_PRIVATE_KEY
- JWT_PUBLIC_KEY
- ACCESS_TOKEN_TTL_MIN
- REFRESH_TOKEN_TTL_DAYS
- OTP_TTL_SECONDS
- OTP_MAX_ATTEMPTS
- OTP_LOCK_SECONDS
- IP_RATE_LIMIT_MAX
- IP_RATE_LIMIT_WINDOW_SECONDS
- SMS_PROVIDER
- NIC_SMS_URL
- NIC_SMS_USERNAME
- NIC_SMS_PASSWORD
- NIC_SMS_SENDER_ID
- NIC_SMS_TEMPLATE_ID
- SMS_GATEWAY_URL
- SMS_GATEWAY_API_KEY
- SMS_GATEWAY_SENDER_ID

## OpenAPI

- docs/openapi-auth.yaml
