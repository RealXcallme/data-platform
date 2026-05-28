# Authentication & Authorization

## JWT Token Lifecycle

```mermaid
sequenceDiagram
    User->>Login: POST /auth/login/ {username, password}
    Login->>Django: authenticate()
    Django-->>Login: User object
    Login->>JWT: RefreshToken.for_user()
    JWT-->>User: access_token (2h) + refresh_token (7d)

    Note over User: access_token expired
    User->>Refresh: POST /auth/refresh/ {refresh}
    Refresh->>JWT: blacklist old + issue new
    JWT-->>User: new access_token + new refresh_token
```

## Token Configuration

| Setting | Value |
|---------|-------|
| Access Token Lifetime | 2 hours |
| Refresh Token Lifetime | 7 days |
| Rotate Refresh Tokens | True |
| Blacklist After Rotation | True |
| Auth Header | `Authorization: Bearer <token>` |

## Auto-Refresh (Frontend)

```mermaid
flowchart TD
    Request[API Request] --> Check{401 Response?}
    Check -->|No| Done[Done]
    Check -->|Yes| HasRefresh{Has refresh_token?}
    HasRefresh -->|No| Logout[Redirect /login]
    HasRefresh -->|Yes| Refresh[POST /auth/refresh/]
    Refresh --> RefreshOK{Success?}
    RefreshOK -->|Yes| Retry[Retry original request]
    RefreshOK -->|No| Logout
    Retry --> Done
```

## Permission Flow

```mermaid
flowchart LR
    Request --> JWT[JWT Auth] --> User{request.user}
    User -->|is_superuser| Admin[Full Access]
    User -->|!is_superuser| Role[get_role]
    Role --> Check{has_permission?}
    Check -->|Yes| Allow[200]
    Check -->|No| Deny[403]
```

## RBAC Matrix

| Permission | Admin | Developer | Viewer |
|-----------|-------|-----------|--------|
| datasource:view | ✅ | ✅ | ✅ |
| datasource:create | ✅ | ✅ | ❌ |
| datasource:delete | ✅ | ❌ | ❌ |
| sync:execute | ✅ | ✅ | ❌ |
| etl:run | ✅ | ✅ | ❌ |
| etl:edit | ✅ | ✅ | ❌ |
| audit:view | ✅ | ❌ | ❌ |
| workspace:manage_members | ✅ | ✅ | ❌ |
