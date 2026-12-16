<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · page 5 Platform Services · fetched 2026-11-12 -->

# Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- api/billing.py
- api/config.py
- config.py
- controllers/billing.py
- controllers/config.py
- docs/superpowers/verification/2026-09-22-billing-conversation-view.md
- docs/team-auth-deployment.md
- services/billing/__init__.py
- services/billing/aggregation.py
- services/billing/pricing.py
- services/billing/record_view.py
- services/oss/__init__.py
- services/oss/aliyun.py
- services/oss/base.py
- services/reference/generator.py
- test/test_api/test_billing_api.py
- test/test_auth/test_rbac_matrix.py
- test/test_controllers/test_config_pricing_validation.py
- test/test_services/test_billing_conversation_records.py
- test/test_services/test_billing_pricing.py
- test/test_services/test_oss.py
- web/src/features/billing/BillingRecordDetails.spec.ts

</details>



This page provides a high-level overview of the cross-cutting backend services that support the NovelVids platform. These services handle fundamental aspects like media storage, AI model management, billing, authentication, and security. For detailed information on each topic, please refer to the linked child pages.

## Media Storage & File Uploads

The platform utilizes an abstraction layer for media storage, allowing for flexible integration with different storage providers. By default, the system uses local disk storage. However, it can be configured to use cloud-based object storage services like Aliyun OSS for improved scalability and performance. This setup enables direct uploads from the frontend, bypassing the backend server for large files, and uses internal endpoints for backend read/write operations to optimize traffic. Media URLs are resolved and normalized to ensure consistent access across the application.

For details, see [Media Storage & File Uploads](#5.1).

```mermaid
graph TD
    subgraph Frontend
        FE["Frontend Application"]
    end

    subgraph Backend
        API["API Endpoints (e.g., /api/file)"]
        OSS_SVC["services.oss.oss (OSSProvider)"]
        ALIYUN_PROV["AliyunProvider"]
        LOCAL_PROV["LocalProvider"]
    end

    subgraph Storage
        OSS_BUCKET["Aliyun OSS Bucket"]
        LOCAL_DISK["Local Disk (./media)"]
    end

    FE -- "Request Signed Policy" --> API
    API -- "make_upload_key()" --> OSS_SVC
    OSS_SVC -- "sign_form_upload()" --> ALIYUN_PROV
    ALIYUN_PROV -- "Returns Policy & Signature" --> API
    API -- "Returns Policy to Frontend" --> FE
    FE -- "Direct Upload (POST)" --> OSS_BUCKET
    
    FE -- "Request Media URL" --> API
    API -- "resolve_media_url()" --> OSS_SVC
    OSS_SVC -- "public_url()" --> ALIYUN_PROV
    ALIYUN_PROV -- "Returns Public URL" --> API
    API -- "Returns Public URL" --> FE
    FE -- "Access Media" --> OSS_BUCKET

    OSS_SVC -- "put_bytes(), get_bytes()" --> ALIYUN_PROV
    ALIYUN_PROV -- "Internal Endpoint" --> OSS_BUCKET

    OSS_SVC -- "Fallback" --> LOCAL_PROV
    LOCAL_PROV -- "Local File Operations" --> LOCAL_DISK

    style ALIYUN_PROV fill:#fff,stroke:#333,stroke-width:2px
    style LOCAL_PROV fill:#fff,stroke:#333,stroke-width:2px
    style OSS_SVC fill:#fff,stroke:#333,stroke-width:2px
    style OSS_BUCKET fill:#fff,stroke:#333,stroke-width:2px
    style LOCAL_DISK fill:#fff,stroke:#333,stroke-width:2px
    style API fill:#fff,stroke:#333,stroke-width:2px
    style FE fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [services/oss/base.py:24-109](), [services/oss/aliyun.py:22-56](), [test/test_services/test_oss.py:132-135](), [test/test_services/test_oss.py:143-155]()

The `OSSProvider` [services/oss/base.py:24-109]() interface defines the contract for object storage operations, including `sign_form_upload` [services/oss/base.py:33-37]() for frontend direct uploads, `public_url` [services/oss/base.py:39-40]() for public access, and `get_bytes`/`put_bytes` [services/oss/base.py:42-54]() for backend read/write. The `AliyunProvider` [services/oss/aliyun.py:22-56]() implements this for Aliyun OSS, handling policy generation and HMAC-SHA1 signing [services/oss/aliyun.py:119-119](). The `LocalProvider` [services/oss/base.py:111-115]() serves as the default when OSS is not enabled, storing files locally [config.py:95-95](). The `make_upload_key` [services/oss/base.py:17-21]() function generates unique keys for uploaded objects.

Sources: [services/oss/base.py:17-109](), [services/oss/aliyun.py:22-56](), [test/test_services/test_oss.py:132-135](), [test/test_services/test_oss.py:143-155]()

## AI Model Configuration & Capabilities

The platform manages AI model configurations through the `AiModelConfig` [controllers/config.py:5-6]() model, allowing for CRUD operations and scoping (official vs. team-specific). This system defines the capabilities of various AI models, such as image clarity and video resolutions, and validates pricing configurations against these capabilities. Model configurations can be seeded during application startup [config.py:91-91]().

For details, see [AI Model Configuration & Capabilities](#5.2).

```mermaid
graph TD
    subgraph Backend
        API_CONFIG["api.config (API Endpoints)"]
        AI_MODEL_CONFIG_CTRL["controllers.config.AiModelConfigController"]
        AI_MODEL_CONFIG["models.config.AiModelConfig"]
        IMAGE_CAPS["services.image_generation.capabilities"]
        VIDEO_CAPS["services.video.capabilities"]
        MODEL_RESOLUTION["services.model_resolution"]
        BILLING_CATALOG["services.billing.catalog"]
    end

    subgraph Database
        DB_AIMODELCONFIG["AiModelConfig Table"]
    end

    API_CONFIG -- "Create/Update AiModelConfig" --> AI_MODEL_CONFIG_CTRL
    AI_MODEL_CONFIG_CTRL -- "Validate Pricing & Capabilities" --> IMAGE_CAPS
    AI_MODEL_CONFIG_CTRL -- "Validate Pricing & Capabilities" --> VIDEO_CAPS
    AI_MODEL_CONFIG_CTRL -- "Validate Pricing & Capabilities" --> BILLING_CATALOG
    AI_MODEL_CONFIG_CTRL -- "CRUD Operations" --> AI_MODEL_CONFIG
    AI_MODEL_CONFIG -- "Persists" --> DB_AIMODELCONFIG

    API_CONFIG -- "Get Model Capabilities" --> AI_MODEL_CONFIG_CTRL
    AI_MODEL_CONFIG_CTRL -- "List Active Models" --> MODEL_RESOLUTION
    MODEL_RESOLUTION -- "Resolves Scoped Configs" --> AI_MODEL_CONFIG
    AI_MODEL_CONFIG -- "Reads" --> DB_AIMODELCONFIG
    AI_MODEL_CONFIG_CTRL -- "Returns Capabilities" --> API_CONFIG

    style API_CONFIG fill:#fff,stroke:#333,stroke-width:2px
    style AI_MODEL_CONFIG_CTRL fill:#fff,stroke:#333,stroke-width:2px
    style AI_MODEL_CONFIG fill:#fff,stroke:#333,stroke-width:2px
    style IMAGE_CAPS fill:#fff,stroke:#333,stroke-width:2px
    style VIDEO_CAPS fill:#fff,stroke:#333,stroke-width:2px
    style MODEL_RESOLUTION fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_CATALOG fill:#fff,stroke:#333,stroke-width:2px
    style DB_AIMODELCONFIG fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [controllers/config.py:5-6](), [controllers/config.py:8-16](), [controllers/config.py:22-87](), [api/config.py:127-135](), [config.py:91-91]()

## Billing & Usage Metering

The billing system tracks and aggregates usage of AI models and other platform resources. It includes a `ModelUsageRecord` [models/usage_record.py:7-7]() model to store detailed usage data, a pricing catalog (`VIDEO_PRICING` [services/billing/catalog.py:10-10]()) to determine costs, and aggregation logic for generating summaries and project-specific cost breakdowns. The system supports different billing units (e.g., tokens, seconds) and applies discounts. Balance consumption is managed, and an API (`/api/billing`) [test/test_api/test_billing_api.py:28-33]() is exposed for querying billing information, which is then displayed in the `BillingPage` UI.

For details, see [Billing & Usage Metering](#5.3).

```mermaid
graph TD
    subgraph Frontend
        BILLING_PAGE["BillingPage (UI)"]
    end

    subgraph Backend
        API_BILLING["api.billing (API Endpoints)"]
        BILLING_CTRL["controllers.billing"]
        BILLING_AGG["services.billing.aggregation"]
        BILLING_PRICING["services.billing.pricing"]
        BILLING_RECORD_VIEW["services.billing.record_view"]
        MODEL_USAGE_RECORD["models.usage_record.ModelUsageRecord"]
        AI_MODEL_CONFIG["models.config.AiModelConfig"]
    end

    subgraph Database
        DB_USAGE_RECORD["ModelUsageRecord Table"]
        DB_AIMODELCONFIG["AiModelConfig Table"]
    end

    BILLING_PAGE -- "Request Billing Summary/Records" --> API_BILLING
    API_BILLING -- "Calls" --> BILLING_CTRL
    BILLING_CTRL -- "Calls" --> BILLING_AGG
    BILLING_AGG -- "Queries" --> MODEL_USAGE_RECORD
    MODEL_USAGE_RECORD -- "Reads" --> DB_USAGE_RECORD
    BILLING_AGG -- "Aggregates Data" --> API_BILLING
    API_BILLING -- "Returns Data" --> BILLING_PAGE

    AI_TASK_EXEC["AI Task Executor"] -- "Records Usage" --> BILLING_PRICING
    BILLING_PRICING -- "Calculates Cost" --> MODEL_USAGE_RECORD
    MODEL_USAGE_RECORD -- "Writes" --> DB_USAGE_RECORD
    AI_MODEL_CONFIG -- "Provides Pricing" --> BILLING_PRICING
    AI_MODEL_CONFIG -- "Reads" --> DB_AIMODELCONFIG

    BILLING_AGG -- "Uses" --> BILLING_RECORD_VIEW

    style API_BILLING fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_CTRL fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_AGG fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_PRICING fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_RECORD_VIEW fill:#fff,stroke:#333,stroke-width:2px
    style MODEL_USAGE_RECORD fill:#fff,stroke:#333,stroke-width:2px
    style AI_MODEL_CONFIG fill:#fff,stroke:#333,stroke-width:2px
    style DB_USAGE_RECORD fill:#fff,stroke:#333,stroke-width:2px
    style DB_AIMODELCONFIG fill:#fff,stroke:#333,stroke-width:2px
    style AI_TASK_EXEC fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_PAGE fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [services/billing/aggregation.py:27-68](), [services/billing/pricing.py:51-73](), [services/billing/pricing.py:76-82](), [services/billing/pricing.py:109-139](), [test/test_api/test_billing_api.py:28-33](), [models/usage_record.py:7-7]()

## Authentication, Teams & RBAC

The platform incorporates a robust authentication and authorization system, managed primarily within the `auth/` package. This includes an `AuthProvider` [docs/team-auth-deployment.md:198-201]() interface, security utilities, dependency injection for authentication context, and services for user and team management. When `AUTH_ENABLED` [config.py:103-103]() is true, the system enforces mandatory login and enables team functionalities, including user invitations, team-scoping of data, and Role-Based Access Control (RBAC). Security headers are also configurable to enhance protection.

For details, see [Authentication, Teams & RBAC](#5.4).

```mermaid
graph TD
    subgraph Frontend
        LOGIN_UI["Login/Registration UI"]
        TEAM_SWITCHER["Team Switcher"]
        ADMIN_UI["Admin/Settings UI"]
    end

    subgraph Backend
        API_AUTH["api.auth (Auth Endpoints)"]
        AUTH_DEPS["auth.deps (AuthContext, require_roles)"]
        AUTH_SERVICE["auth.service (User/Team Management)"]
        AUTH_PROVIDER["auth.provider (AuthProvider Interface)"]
        SECURITY_HEADERS["Security Headers Middleware"]
        USER_MODEL["models.user.User"]
        TEAM_MODEL["models.team.Team"]
        TEAM_MEMBER_MODEL["models.team.TeamMember"]
        USER_SESSION_MODEL["models.user_session.UserSession"]
    end

    subgraph Database
        DB_USERS["users Table"]
        DB_TEAMS["teams Table"]
        DB_TEAM_MEMBERS["team_members Table"]
        DB_USER_SESSIONS["user_sessions Table"]
    end

    LOGIN_UI -- "Login Request" --> API_AUTH
    API_AUTH -- "Authenticates" --> AUTH_SERVICE
    AUTH_SERVICE -- "Uses" --> AUTH_PROVIDER
    AUTH_SERVICE -- "Manages" --> USER_MODEL
    AUTH_SERVICE -- "Manages" --> TEAM_MODEL
    AUTH_SERVICE -- "Manages" --> TEAM_MEMBER_MODEL
    AUTH_SERVICE -- "Manages" --> USER_SESSION_MODEL
    USER_MODEL -- "Persists" --> DB_USERS
    TEAM_MODEL -- "Persists" --> DB_TEAMS
    TEAM_MEMBER_MODEL -- "Persists" --> DB_TEAM_MEMBERS
    USER_SESSION_MODEL -- "Persists" --> DB_USER_SESSIONS

    API_AUTH -- "Injects AuthContext" --> AUTH_DEPS
    AUTH_DEPS -- "Enforces RBAC" --> API_AUTH
    API_AUTH -- "Applies" --> SECURITY_HEADERS

    TEAM_SWITCHER -- "Sets X-Team-Id" --> API_AUTH
    API_AUTH -- "Scopes Data" --> AUTH_SERVICE

    ADMIN_UI -- "Manages Teams/Users" --> API_AUTH

    style API_AUTH fill:#fff,stroke:#333,stroke-width:2px
    style AUTH_DEPS fill:#fff,stroke:#333,stroke-width:2px
    style AUTH_SERVICE fill:#fff,stroke:#333,stroke-width:2px
    style AUTH_PROVIDER fill:#fff,stroke:#333,stroke-width:2px
    style SECURITY_HEADERS fill:#fff,stroke:#333,stroke-width:2px
    style USER_MODEL fill:#fff,stroke:#333,stroke-width:2px
    style TEAM_MODEL fill:#fff,stroke:#333,stroke-width:2px
    style TEAM_MEMBER_MODEL fill:#fff,stroke:#333,stroke-width:2px
    style USER_SESSION_MODEL fill:#fff,stroke:#333,stroke-width:2px
    style DB_USERS fill:#fff,stroke:#333,stroke-width:2px
    style DB_TEAMS fill:#fff,stroke:#333,stroke-width:2px
    style DB_TEAM_MEMBERS fill:#fff,stroke:#333,stroke-width:2px
    style DB_USER_SESSIONS fill:#fff,stroke:#333,stroke-width:2px
    style LOGIN_UI fill:#fff,stroke:#333,stroke-width:2px
    style TEAM_SWITCHER fill:#fff,stroke:#333,stroke-width:2px
    style ADMIN_UI fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [docs/team-auth-deployment.md:1-26](), [docs/team-auth-deployment.md:132-146](), [config.py:103-103]()

---

