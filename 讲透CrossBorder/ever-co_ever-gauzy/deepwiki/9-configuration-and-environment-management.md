<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 9 Configuration and Environment Management · fetched 2026-11-17 -->

# Configuration and Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell.json](.cspell.json)
- [.deploy/webapp/entrypoint.compose.sh](.deploy/webapp/entrypoint.compose.sh)
- [.deploy/webapp/entrypoint.prod.sh](.deploy/webapp/entrypoint.prod.sh)
- [.env.compose](.env.compose)
- [.env.demo.compose](.env.demo.compose)
- [.env.docker](.env.docker)
- [.env.local](.env.local)
- [.env.sample](.env.sample)
- [.scripts/configure.ts](.scripts/configure.ts)
- [.scripts/env.ts](.scripts/env.ts)
- [packages/common/src/lib/interfaces/index.ts](packages/common/src/lib/interfaces/index.ts)
- [packages/config/src/lib/environments/environment.prod.ts](packages/config/src/lib/environments/environment.prod.ts)
- [packages/config/src/lib/environments/environment.ts](packages/config/src/lib/environments/environment.ts)
- [packages/config/src/lib/environments/ienvironment.ts](packages/config/src/lib/environments/ienvironment.ts)
- [packages/contracts/src/lib/integration.model.ts](packages/contracts/src/lib/integration.model.ts)
- [packages/core/src/lib/integration/default-integration.ts](packages/core/src/lib/integration/default-integration.ts)
- [packages/ui-config/src/lib/environments/model.ts](packages/ui-config/src/lib/environments/model.ts)

</details>



## Purpose and Scope

This document describes the comprehensive configuration system used throughout the Ever Gauzy platform. It covers environment variable management, build-time configuration generation, runtime variable injection for Docker deployments, feature flag systems, and security validation mechanisms. The configuration system supports multiple deployment targets including local development, Docker Compose, standalone Docker containers, and Kubernetes clusters.

For information about deployment processes that consume these configurations, see [Deployment and Infrastructure](#10). For plugin-specific configuration loading, see [Plugin System and Extensions](#4.2).

---

## Overview: Configuration Flow

The Ever Gauzy configuration system operates in two phases: **build-time** and **runtime**.

```mermaid
flowchart TB
    subgraph "Configuration Sources"
        EnvLocal[".env.local<br/>Local Development"]
        EnvSample[".env.sample<br/>Template"]
        EnvCompose[".env.compose<br/>Docker Compose"]
        EnvDocker[".env.docker<br/>Docker Standalone"]
    end
    
    subgraph "Build-time Phase"
        EnvSchema[".scripts/env.ts<br/>Validation Schema"]
        ConfigureScript[".scripts/configure.ts<br/>Generator"]
        
        BackendEnv["packages/config/src/lib/<br/>environment.ts"]
        BackendEnvProd["packages/config/src/lib/<br/>environment.prod.ts"]
        FrontendEnv["packages/ui-config/src/lib/<br/>environment.ts"]
        
        SecValidation["validateProductionSecrets()<br/>Security Check"]
    end
    
    subgraph "Runtime Phase (Docker)"
        EntrypointProd[".deploy/webapp/<br/>entrypoint.prod.sh"]
        EntrypointCompose[".deploy/webapp/<br/>entrypoint.compose.sh"]
        EnvSubst["envsubst<br/>Variable Replacement"]
        CompiledJS["Compiled *.js Files"]
        NginxConf["nginx.conf"]
    end
    
    subgraph "Application Runtime"
        BackendAPI["NestJS API Server"]
        FrontendApp["Angular Web App"]
        DesktopApp["Electron Desktop Apps"]
    end
    
    EnvLocal --> EnvSchema
    EnvSample --> EnvSchema
    EnvCompose --> EnvSchema
    EnvDocker --> EnvSchema
    
    EnvSchema --> ConfigureScript
    ConfigureScript --> BackendEnv
    ConfigureScript --> BackendEnvProd
    ConfigureScript --> FrontendEnv
    
    BackendEnvProd --> SecValidation
    
    EnvCompose --> EntrypointCompose
    EnvDocker --> EntrypointProd
    EntrypointCompose --> EnvSubst
    EntrypointProd --> EnvSubst
    
    EnvSubst --> CompiledJS
    EnvSubst --> NginxConf
    
    BackendEnv --> BackendAPI
    BackendEnvProd --> BackendAPI
    FrontendEnv --> FrontendApp
    CompiledJS --> FrontendApp
    
    BackendEnv --> DesktopApp
    FrontendEnv --> DesktopApp
```

**Sources**: [.env.local](), [.env.compose](), [.scripts/configure.ts](), [.scripts/env.ts](), [.deploy/webapp/entrypoint.prod.sh]()

---

## Environment Variable Files

The platform uses multiple `.env` files for different deployment scenarios:

| File | Purpose | Used When |
|------|---------|-----------|
| `.env.local` | Local development configuration | Running with `yarn start` or `npm start` |
| `.env.sample` | Template with all available variables | Reference documentation, new setup |
| `.env.compose` | Docker Compose production | `docker-compose up` with production images |
| `.env.demo.compose` | Docker Compose demo mode | Demo deployments with `DEMO=true` |
| `.env.docker` | Docker standalone | Single container deployment outside Compose |

### Common Variable Categories

All `.env` files share a common structure with these categories:

**Core Application Settings**:
- `APP_NAME`, `APP_LOGO`, `APP_SIGNATURE` - Application branding
- `API_BASE_URL`, `CLIENT_BASE_URL` - URL endpoints
- `IS_DOCKER` - Flag indicating Docker container runtime
- `DEMO` - Demo mode flag

**Database Configuration**:
- `DB_ORM` - ORM selection (`typeorm` or `mikro-orm`)
- `DB_TYPE` - Database type (`sqlite`, `postgres`, `better-sqlite3`, `mysql`)
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASS` - Connection parameters
- `DB_POOL_SIZE`, `DB_CONNECTION_TIMEOUT`, `DB_IDLE_TIMEOUT` - Connection pool settings
- `DB_SSL_MODE`, `DB_CA_CERT` - SSL/TLS configuration

**Redis Configuration**:
- `REDIS_ENABLED`, `REDIS_URL` - Redis connection
- `WORKER_QUEUE_ENABLED`, `WORKER_SCHEDULER_ENABLED` - Queue/scheduler features

**Authentication & Security**:
- `JWT_SECRET`, `JWT_TOKEN_EXPIRATION_TIME` - JWT token settings
- `JWT_REFRESH_TOKEN_SECRET`, `JWT_REFRESH_TOKEN_EXPIRATION_TIME` - Refresh token settings
- `JWT_VERIFICATION_TOKEN_SECRET` - Email verification tokens
- `EXPRESS_SESSION_SECRET` - Session cookie secret
- `MAGIC_CODE_EXPIRATION_TIME` - Passwordless authentication
- `THROTTLE_ENABLED`, `THROTTLE_TTL`, `THROTTLE_LIMIT` - Rate limiting

**OAuth Provider Configuration**:
```
GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_CALLBACK_URL
FACEBOOK_CLIENT_ID, FACEBOOK_CLIENT_SECRET, FACEBOOK_CALLBACK_URL
GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET, GITHUB_CALLBACK_URL
LINKEDIN_CLIENT_ID, LINKEDIN_CLIENT_SECRET, LINKEDIN_CALLBACK_URL
MICROSOFT_CLIENT_ID, MICROSOFT_CLIENT_SECRET, MICROSOFT_CALLBACK_URL
TWITTER_CLIENT_ID, TWITTER_CLIENT_SECRET, TWITTER_CALLBACK_URL
KEYCLOAK_CLIENT_ID, KEYCLOAK_CLIENT_SECRET, KEYCLOAK_AUTH_SERVER_URL
```

**File Storage Configuration**:
- `FILE_PROVIDER` - Storage provider (`LOCAL`, `S3`, `WASABI`, `CLOUDINARY`)
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_S3_BUCKET` - AWS S3
- `WASABI_*` - Wasabi configuration
- `DIGITALOCEAN_*` - DigitalOcean Spaces
- `CLOUDINARY_*` - Cloudinary CDN

**Third-Party Integrations**:
- `UPWORK_API_KEY`, `UPWORK_API_SECRET` - Upwork integration
- `HUBSTAFF_CLIENT_ID`, `HUBSTAFF_CLIENT_SECRET` - Hubstaff integration
- `GAUZY_GITHUB_*` - GitHub App integration
- `GAUZY_ZAPIER_*` - Zapier integration
- `GAUZY_MAKE_*` - Make.com integration
- `GAUZY_ACTIVEPIECES_*` - ActivePieces integration
- `GAUZY_SIM_*` - SIM platform integration

**Feature Toggles**:
```
FEATURE_DASHBOARD, FEATURE_TIME_TRACKING
FEATURE_INVOICE, FEATURE_ESTIMATE, FEATURE_EXPENSE, FEATURE_PAYMENT
FEATURE_EMPLOYEES, FEATURE_ORGANIZATION
FEATURE_EMAIL_PASSWORD_LOGIN, FEATURE_MAGIC_LOGIN
FEATURE_GITHUB_LOGIN, FEATURE_GOOGLE_LOGIN, FEATURE_FACEBOOK_LOGIN
... (30+ feature flags)
```

**Monitoring & Analytics**:
- `SENTRY_DSN` - Sentry error tracking
- `POSTHOG_KEY`, `POSTHOG_HOST` - PostHog analytics
- `JITSU_*` - Jitsu event tracking
- `OTEL_*` - OpenTelemetry tracing

**MCP Server Configuration** (Model Context Protocol):
- `MCP_TRANSPORT` - Transport mode (`stdio`, `http`, `websocket`)
- `MCP_SERVER_MODE` - Internal server runtime mode
- `MCP_HTTP_HOST`, `MCP_HTTP_PORT` - HTTP transport settings
- `MCP_WS_HOST`, `MCP_WS_PORT`, `MCP_WS_PATH` - WebSocket settings
- `MCP_AUTH_ENABLED`, `MCP_AUTH_JWT_*` - OAuth 2.0 authorization
- `MCP_SESSION_*` - Session management

**Sources**: [.env.local:1-594](), [.env.sample:1-623](), [.env.compose:1-617](), [.env.docker:1-605]()

---

## Environment Variable Schema and Validation

The `.scripts/env.ts` file defines a strongly-typed schema using the `envalid` library. This ensures all required environment variables are present and valid before the application starts.

```mermaid
flowchart LR
    ProcessEnv["process.env<br/>(Raw Variables)"]
    EnvSchema[".scripts/env.ts<br/>cleanEnv() Validation"]
    ValidatedEnv["env: Env<br/>(Typed & Validated)"]
    ConfigureScript[".scripts/configure.ts<br/>Uses Validated Env"]
    
    ProcessEnv --> EnvSchema
    EnvSchema -->|"Validates types,<br/>applies defaults"| ValidatedEnv
    ValidatedEnv --> ConfigureScript
```

### Type-Safe Environment Interface

The `Env` type exported from `env.ts` provides TypeScript type safety:

```typescript
// From .scripts/env.ts
export type Env = Readonly<{
    production: boolean;
    IS_DOCKER: boolean;
    CLIENT_BASE_URL: string;
    API_BASE_URL: string;
    DEFAULT_LATITUDE: number;
    DEFAULT_LONGITUDE: number;
    DEMO: boolean;
    // ... 100+ typed fields
}>;
```

### Validation with Envalid

The `cleanEnv()` function validates environment variables:

```typescript
export const env: Env = cleanEnv(
    process.env,
    {
        production: bool({ default: false }),
        IS_DOCKER: bool({ default: false }),
        CLIENT_BASE_URL: str({ default: 'http://localhost:4200' }),
        API_BASE_URL: str({ default: 'http://localhost:3000' }),
        DEFAULT_LATITUDE: num({ default: 42.6459136 }),
        DEFAULT_LONGITUDE: num({ default: 23.3332736 }),
        GOOGLE_MAPS_API_KEY: str({ default: '' }),
        DEMO: bool({ default: false }),
        // ... more validations
    },
    { strict: true, dotEnvPath: __dirname + '/../.env' }
);
```

**Key validation features**:
- **Type coercion**: Strings are converted to `bool`, `num`, etc.
- **Default values**: Missing variables get sensible defaults
- **Strict mode**: Unknown variables cause errors in strict mode
- **Required vs. optional**: Fields without defaults must be set

**Sources**: [.scripts/env.ts:1-407]()

---

## Build-time Configuration Generation

The `.scripts/configure.ts` script generates TypeScript environment files consumed by Angular and NestJS applications.

### Configure Script Flow

```mermaid
flowchart TB
    EnvVars["Validated env Object<br/>from .scripts/env.ts"]
    ConfigureScript[".scripts/configure.ts"]
    
    IsDocker{IS_DOCKER<br/>flag?}
    IsProd{environment<br/>argument?}
    
    LocalTemplate["Local Template<br/>(Direct substitution)"]
    DockerTemplate["Docker Template<br/>(Placeholder values)"]
    
    DevFile["environment.ts"]
    ProdFile["environment.prod.ts"]
    
    TargetFolder["packages/ui-config/<br/>src/lib/environments/"]
    
    EnvVars --> ConfigureScript
    ConfigureScript --> IsDocker
    
    IsDocker -->|false| LocalTemplate
    IsDocker -->|true| DockerTemplate
    
    ConfigureScript --> IsProd
    
    IsProd -->|dev| DevFile
    IsProd -->|prod| ProdFile
    
    LocalTemplate --> DevFile
    LocalTemplate --> ProdFile
    DockerTemplate --> DevFile
    DockerTemplate --> ProdFile
    
    DevFile --> TargetFolder
    ProdFile --> TargetFolder
```

### Local Development Mode

When `IS_DOCKER=false`, the script directly substitutes environment variable values:

```typescript
// Generated environment.ts snippet
export const environment: Environment = {
    production: false,
    API_BASE_URL: 'http://localhost:3000',  // Direct value
    CLIENT_BASE_URL: 'http://localhost:4200',
    GOOGLE_MAPS_API_KEY: 'YOUR_KEY_HERE',
    DEMO: true,
    // ...
};
```

### Docker Mode

When `IS_DOCKER=true`, the script generates placeholder values prefixed with `DOCKER_`:

```typescript
// Generated environment.ts for Docker
export const environment: Environment = {
    production: false,
    API_BASE_URL: 'DOCKER_API_BASE_URL',  // Placeholder
    CLIENT_BASE_URL: 'DOCKER_CLIENT_BASE_URL',
    GOOGLE_MAPS_API_KEY: 'DOCKER_GOOGLE_MAPS_API_KEY',
    DEMO: String('DOCKER_DEMO').toLowerCase() === 'true',
    // ...
};
```

These placeholders are replaced at runtime by Docker entrypoint scripts using `envsubst`.

### Runtime Environment Detection

Both generated files include logic to detect Electron and Docker runtime environments:

```typescript
let API_BASE_URL = 'DOCKER_API_BASE_URL';
let IS_ELECTRON = false;

// Detect Electron
const userAgent = navigator.userAgent.toLowerCase();
if (userAgent.indexOf(' electron/') > -1) {
    try {
        const remote = window.require('@electron/remote');
        const variableGlobal = remote.getGlobal('variableGlobal');
        API_BASE_URL = variableGlobal.API_BASE_URL;
        IS_ELECTRON = true;
    } catch(e) {
        console.log(e);
    }
}

// Detect Docker runtime injection
try {
    if (window._env && window._env.api) {
        API_BASE_URL = window._env.api;
    }
} catch(e) {}
```

**Sources**: [.scripts/configure.ts:1-428]()

---

## Runtime Configuration Injection (Docker)

Docker deployments use shell entrypoint scripts to inject environment variables into compiled JavaScript files at container startup.

### Entrypoint Script Flow

```mermaid
flowchart TB
    DockerStart["Docker Container<br/>Starts"]
    Entrypoint["entrypoint.*.sh"]
    
    ReplacementSed["replacements.sed<br/>Template"]
    EnvSubst1["envsubst<br/>Generate replacements_values.sed"]
    ReplacementValues["replacements_values.sed<br/>With actual values"]
    
    CompiledJS["Compiled *.js Files<br/>(Contains DOCKER_* placeholders)"]
    SedReplace["sed -i -f replacements_values.sed *.js"]
    UpdatedJS["*.js Files<br/>(Placeholders replaced)"]
    
    NginxTemplate["nginx.conf.template"]
    EnvSubst2["envsubst<br/>Generate nginx.conf"]
    NginxConf["nginx.conf<br/>(Final config)"]
    
    StartNginx["Start Nginx"]
    
    DockerStart --> Entrypoint
    Entrypoint --> ReplacementSed
    ReplacementSed --> EnvSubst1
    EnvSubst1 --> ReplacementValues
    
    Entrypoint --> CompiledJS
    ReplacementValues --> SedReplace
    CompiledJS --> SedReplace
    SedReplace --> UpdatedJS
    
    Entrypoint --> NginxTemplate
    NginxTemplate --> EnvSubst2
    EnvSubst2 --> NginxConf
    
    UpdatedJS --> StartNginx
    NginxConf --> StartNginx
```

### Production Entrypoint

The `entrypoint.prod.sh` script handles standalone Docker containers:

```bash
#!/bin/sh
set -ex

# Use envsubst to create the actual replacements_values.sed file
envsubst < replacements.sed > replacements_values.sed

# Replace placeholder values in generated JS code
sed -i -f replacements_values.sed *.js

# Generate nginx.conf from template
envsubst '' < /etc/nginx/conf.d/prod.conf.template > /etc/nginx/nginx.conf

exec "$@"
```

**Key operations**:
1. `envsubst` reads `replacements.sed` and substitutes `$VARIABLE` references
2. `sed -i -f` performs in-place replacement of `DOCKER_*` placeholders in JS files
3. `envsubst` generates the Nginx configuration
4. `exec "$@"` starts the main process (Nginx)

### Docker Compose Entrypoint

The `entrypoint.compose.sh` script adds service dependency waiting:

```bash
#!/bin/sh
set -ex

export WAIT_HOSTS=$API_HOST:$API_PORT

envsubst < replacements.sed > replacements_values.sed
sed -i -f replacements_values.sed *.js

# Generate nginx.conf with API proxy settings
envsubst '${API_HOST} ${API_PORT}' < /etc/nginx/conf.d/compose.conf.template > /etc/nginx/nginx.conf

# Wait for dependent services (API server)
./wait

exec "$@"
```

**Differences from production entrypoint**:
- Sets `WAIT_HOSTS` to wait for API server availability
- Uses `envsubst` with specific variable list for Nginx config
- Calls `./wait` script before starting Nginx

### Replacement Sed Template

The `replacements.sed` file (not shown in provided files but referenced) defines substitution patterns:

```sed
s|DOCKER_API_BASE_URL|${API_BASE_URL}|g
s|DOCKER_CLIENT_BASE_URL|${CLIENT_BASE_URL}|g
s|DOCKER_GOOGLE_MAPS_API_KEY|${GOOGLE_MAPS_API_KEY}|g
s|DOCKER_DEMO|${DEMO}|g
# ... more replacements
```

**Sources**: [.deploy/webapp/entrypoint.prod.sh:1-17](), [.deploy/webapp/entrypoint.compose.sh:1-21]()

---

## Backend Environment Configuration

The backend uses TypeScript environment files in `packages/config/src/lib/environments/` that are consumed by NestJS applications.

### Backend Environment Interface

```mermaid
classDiagram
    class IEnvironment {
        +port: number | string
        +host: string
        +baseUrl: string
        +clientBaseUrl: string
        +production: boolean
        +envName: string
        +JWT_SECRET: string
        +fileSystem: FileSystem
        +awsConfig: IAwsConfig
        +github: IGithubIntegrationConfig
        +upwork: IUpworkConfig
        +hubstaff: IHubstaffConfig
        +zapier: IZapierConfig
        +features: IGauzyFeatures
        +demoCredentialConfig: IDemoCredential
    }
    
    class FileSystem {
        +name: FileStorageProviderEnum
    }
    
    class IGauzyFeatures {
        +FEATURE_DASHBOARD: boolean
        +FEATURE_TIME_TRACKING: boolean
        +FEATURE_INVOICE: boolean
    }
    
    class IDemoCredential {
        +superAdminEmail: string
        +superAdminPassword: string
    }
    
    IEnvironment --> FileSystem
    IEnvironment --> IGauzyFeatures
    IEnvironment --> IDemoCredential
```

The `IEnvironment` interface defined in [packages/config/src/lib/environments/ienvironment.ts:59-174]() structures all backend configuration.

### Production Environment Configuration

The production environment file includes critical security validation:

```typescript
// From environment.prod.ts
const INSECURE_DEFAULT_SECRETS = new Set([
    'secretkey',
    'refreshsecretkey',
    'verificationsecretkey',
    'changeme',
    'secret',
    'password',
    'default',
    'gauzy'
]);

function validateProductionSecrets(): void {
    const errors: string[] = [];
    
    const secretChecks = [
        { name: 'JWT_SECRET', value: process.env.JWT_SECRET },
        { name: 'JWT_REFRESH_TOKEN_SECRET', value: process.env.JWT_REFRESH_TOKEN_SECRET },
        { name: 'JWT_VERIFICATION_TOKEN_SECRET', value: process.env.JWT_VERIFICATION_TOKEN_SECRET },
        { name: 'EXPRESS_SESSION_SECRET', value: process.env.EXPRESS_SESSION_SECRET }
    ];
    
    for (const { name, value } of secretChecks) {
        if (!value || value.trim() === '') {
            errors.push(`${name} is not set. This is required in production.`);
        } else if (INSECURE_DEFAULT_SECRETS.has(value.trim().toLowerCase())) {
            errors.push(`${name} is set to a known insecure default value.`);
        }
    }
    
    if (errors.length > 0) {
        console.error('PRODUCTION SECURITY ERROR: Refusing to start...');
        throw new Error('Production startup aborted: insecure JWT secrets detected.');
    }
}

// Called immediately at module load
validateProductionSecrets();
```

This function prevents production deployment with insecure default secrets. The server **refuses to start** if any JWT secret matches a known default value.

### Development Environment Configuration

The development environment (`environment.ts`) provides more lenient defaults:

```typescript
export const environment: IEnvironment = {
    port: process.env.API_PORT || 3000,
    host: process.env.API_HOST || 'http://localhost',
    baseUrl: process.env.API_BASE_URL || 'http://localhost:3000',
    production: false,
    envName: 'dev',
    
    JWT_SECRET: process.env.JWT_SECRET || 'secretKey',  // Default allowed in dev
    JWT_TOKEN_EXPIRATION_TIME: parseInt(process.env.JWT_TOKEN_EXPIRATION_TIME) || 86400,
    
    THROTTLE_ENABLED: process.env.THROTTLE_ENABLED == 'true',  // Opt-in for dev
    
    // ... rest of configuration
};
```

**Key differences from production**:
- Default secrets are allowed (no validation)
- `THROTTLE_ENABLED` defaults to `false` (opt-in)
- More permissive CORS settings
- Relaxed security posture for development convenience

**Sources**: [packages/config/src/lib/environments/environment.prod.ts:1-548](), [packages/config/src/lib/environments/environment.ts:1-532](), [packages/config/src/lib/environments/ienvironment.ts:1-175]()

---

## Frontend Environment Configuration

The Angular web application uses environment files in `packages/ui-config/src/lib/environments/` generated by `configure.ts`.

### Frontend Environment Model

The `Environment` interface defines the structure:

```typescript
// From packages/ui-config/src/lib/environments/model.ts
export interface Environment {
    production: boolean;
    
    API_BASE_URL: string;
    CLIENT_BASE_URL: string;
    COOKIE_DOMAIN?: string;
    
    // OAuth links (constructed from API_BASE_URL)
    GOOGLE_AUTH_LINK: string;
    FACEBOOK_AUTH_LINK: string;
    GITHUB_AUTH_LINK: string;
    
    // Feature flags
    DEMO: boolean;
    IS_ELECTRON: boolean;
    IS_INTEGRATED_DESKTOP: boolean;
    
    // Third-party keys
    GOOGLE_MAPS_API_KEY: string;
    SENTRY_DSN?: string;
    POSTHOG_KEY?: string;
    
    // Application branding
    PLATFORM_LOGO?: string;
    COMPANY_NAME: string;
    
    // Desktop app configuration
    DESKTOP_TIMER_APP_NAME: string;
    DESKTOP_APP_NAME: string;
    // ... more fields
}
```

### Dynamic Runtime Detection

Generated environment files include runtime detection logic:

```typescript
let API_BASE_URL = 'http://localhost:3000';
let CLIENT_BASE_URL = 'http://localhost:4200';
let IS_ELECTRON = false;
let IS_INTEGRATED_DESKTOP = false;

// Detect Electron environment
const userAgent = navigator.userAgent.toLowerCase();
if (userAgent.indexOf(' electron/') > -1) {
    try {
        let variableGlobal: any;
        
        if (window.electronAPI && window.electronAPI.getGlobal) {
            variableGlobal = window.electronAPI.getGlobal();
        } else {
            const remote = window.require('@electron/remote');
            variableGlobal = remote.getGlobal('variableGlobal');
        }
        
        API_BASE_URL = variableGlobal.API_BASE_URL;
        IS_ELECTRON = true;
        IS_INTEGRATED_DESKTOP = variableGlobal.IS_INTEGRATED_DESKTOP;
    } catch(e) {
        console.log(e);
    }
}

// Detect Docker runtime injection via window._env
try {
    if (window._env && window._env.api) {
        API_BASE_URL = window._env.api;
        CLIENT_BASE_URL = window.location.origin;
    }
} catch(e) {}
```

This allows the same compiled code to work in:
- **Web browser** - Uses configured `API_BASE_URL`
- **Electron app** - Reads from `window.electronAPI.getGlobal()`
- **Docker container** - Reads from `window._env` (injected by entrypoint)

**Sources**: [packages/ui-config/src/lib/environments/model.ts:1-129](), [.scripts/configure.ts:43-83]()

---

## Feature Toggles and Flags

The platform uses environment variables prefixed with `FEATURE_` to enable/disable functionality at runtime.

### Feature Flag Categories

```mermaid
flowchart TB
    subgraph "Authentication Features"
        FEMAIL["FEATURE_EMAIL_PASSWORD_LOGIN"]
        FMAGIC["FEATURE_MAGIC_LOGIN"]
        FGITHUB["FEATURE_GITHUB_LOGIN"]
        FGOOGLE["FEATURE_GOOGLE_LOGIN"]
        FFACEBOOK["FEATURE_FACEBOOK_LOGIN"]
    end
    
    subgraph "Business Module Features"
        FDASH["FEATURE_DASHBOARD"]
        FTIME["FEATURE_TIME_TRACKING"]
        FINV["FEATURE_INVOICE"]
        FEXP["FEATURE_EXPENSE"]
        FEMP["FEATURE_EMPLOYEES"]
        FORG["FEATURE_ORGANIZATION"]
    end
    
    subgraph "Settings Features"
        FSET["FEATURE_SETTING"]
        FEMAIL2["FEATURE_EMAIL_HISTORY"]
        FIMPORT["FEATURE_IMPORT_EXPORT"]
        FROLES["FEATURE_ROLES_PERMISSION"]
    end
    
    subgraph "Advanced Features"
        FVERIFY["FEATURE_EMAIL_VERIFICATION"]
        FSTATS["FEATURE_OPEN_STATS"]
    end
    
    EnvFile[".env File"] --> FEMAIL
    EnvFile --> FMAGIC
    EnvFile --> FDASH
    EnvFile --> FTIME
    EnvFile --> FINV
    EnvFile --> FSET
    EnvFile --> FVERIFY
```

### Complete Feature Flag List

The platform includes 50+ feature flags organized by domain:

**Authentication Features**:
- `FEATURE_EMAIL_PASSWORD_LOGIN` - Traditional email/password login
- `FEATURE_MAGIC_LOGIN` - Passwordless magic link authentication
- `FEATURE_GITHUB_LOGIN` - GitHub OAuth
- `FEATURE_GOOGLE_LOGIN` - Google OAuth
- `FEATURE_FACEBOOK_LOGIN` - Facebook OAuth
- `FEATURE_TWITTER_LOGIN` - Twitter OAuth
- `FEATURE_MICROSOFT_LOGIN` - Microsoft OAuth
- `FEATURE_LINKEDIN_LOGIN` - LinkedIn OAuth

**Core Business Modules**:
- `FEATURE_DASHBOARD` - Main dashboard
- `FEATURE_TIME_TRACKING` - Time tracking system
- `FEATURE_INVOICE` - Invoice management
- `FEATURE_INVOICE_RECURRING` - Recurring invoices
- `FEATURE_INVOICE_RECEIVED` - Received invoices
- `FEATURE_ESTIMATE` - Estimate/quote management
- `FEATURE_ESTIMATE_RECEIVED` - Received estimates
- `FEATURE_INCOME` - Income tracking
- `FEATURE_EXPENSE` - Expense management
- `FEATURE_PAYMENT` - Payment processing

**Project & Task Management**:
- `FEATURE_DASHBOARD_TASK` - Dashboard task widgets
- `FEATURE_TEAM_TASK` - Team task management
- `FEATURE_MY_TASK` - Personal task lists
- `FEATURE_PROPOSAL` - Proposal management
- `FEATURE_PROPOSAL_TEMPLATE` - Proposal templates
- `FEATURE_PIPELINE` - Sales pipeline
- `FEATURE_PIPELINE_DEAL` - Deal management

**HR & Employee Management**:
- `FEATURE_EMPLOYEES` - Employee management
- `FEATURE_EMPLOYEE_TIME_ACTIVITY` - Activity tracking
- `FEATURE_EMPLOYEE_TIMESHEETS` - Timesheet management
- `FEATURE_EMPLOYEE_APPOINTMENT` - Appointment scheduling
- `FEATURE_EMPLOYEE_APPROVAL` - Approval workflows
- `FEATURE_EMPLOYEE_APPROVAL_POLICY` - Approval policies
- `FEATURE_EMPLOYEE_LEVEL` - Employee levels
- `FEATURE_EMPLOYEE_POSITION` - Job positions
- `FEATURE_EMPLOYEE_TIMEOFF` - Time off requests
- `FEATURE_EMPLOYEE_RECURRING_EXPENSE` - Recurring expenses
- `FEATURE_EMPLOYEE_CANDIDATE` - Candidate management
- `FEATURE_MANAGE_INTERVIEW` - Interview scheduling
- `FEATURE_MANAGE_INVITE` - Invitation management

**Organization Features**:
- `FEATURE_ORGANIZATION` - Organization management
- `FEATURE_ORGANIZATION_EQUIPMENT` - Equipment tracking
- `FEATURE_ORGANIZATION_INVENTORY` - Inventory management
- `FEATURE_ORGANIZATION_TAG` - Tag system
- `FEATURE_ORGANIZATION_VENDOR` - Vendor management
- `FEATURE_ORGANIZATION_PROJECT` - Project management
- `FEATURE_ORGANIZATION_DEPARTMENT` - Department structure
- `FEATURE_ORGANIZATION_TEAM` - Team management
- `FEATURE_ORGANIZATION_DOCUMENT` - Document management
- `FEATURE_ORGANIZATION_EMPLOYMENT_TYPE` - Employment types
- `FEATURE_ORGANIZATION_RECURRING_EXPENSE` - Recurring expenses
- `FEATURE_ORGANIZATION_HELP_CENTER` - Help center

**Other Features**:
- `FEATURE_CONTACT` - Contact management
- `FEATURE_JOB` - Job listings
- `FEATURE_GOAL` - Goal tracking
- `FEATURE_GOAL_REPORT` - Goal reporting
- `FEATURE_GOAL_SETTING` - Goal configuration
- `FEATURE_REPORT` - Reporting system
- `FEATURE_USER` - User management
- `FEATURE_ORGANIZATIONS` - Multi-organization support
- `FEATURE_APP_INTEGRATION` - Third-party integrations

**Settings Features**:
- `FEATURE_SETTING` - Settings page
- `FEATURE_EMAIL_HISTORY` - Email log
- `FEATURE_EMAIL_TEMPLATE` - Email templates
- `FEATURE_IMPORT_EXPORT` - Import/export functionality
- `FEATURE_FILE_STORAGE` - File storage configuration
- `FEATURE_PAYMENT_GATEWAY` - Payment gateway settings
- `FEATURE_SMS_GATEWAY` - SMS gateway settings
- `FEATURE_SMTP` - SMTP configuration
- `FEATURE_ROLES_PERMISSION` - Role-based permissions

**Advanced Features**:
- `FEATURE_EMAIL_VERIFICATION` - Email verification requirement
- `FEATURE_OPEN_STATS` - Public statistics endpoint

### Feature Flag Usage

Backend services check feature flags using the `isFeatureEnabled()` helper:

```typescript
// From environment.helper.ts (referenced but not provided)
export function isFeatureEnabled(featureName: string): boolean {
    return process.env[featureName] === 'true';
}

// Usage example
if (isFeatureEnabled('FEATURE_TIME_TRACKING')) {
    // Enable time tracking routes and services
}
```

Frontend components can access feature flags through the environment object:

```typescript
import { environment } from '@gauzy/ui-config';

if (environment.FEATURE_DASHBOARD) {
    // Show dashboard menu item
}
```

**Sources**: [.env.local:317-407](), [.env.sample:329-419](), [packages/config/src/lib/environments/environment.helper.ts]()

---

## Integration Configuration

The platform supports extensive third-party service integration through environment variables.

### Integration Configuration Map

```mermaid
graph TB
    subgraph "OAuth & Authentication"
        Google["Google OAuth<br/>GOOGLE_CLIENT_ID<br/>GOOGLE_CLIENT_SECRET"]
        GitHub["GitHub OAuth<br/>GAUZY_GITHUB_OAUTH_CLIENT_ID<br/>GAUZY_GITHUB_OAUTH_CLIENT_SECRET"]
        Facebook["Facebook OAuth<br/>FACEBOOK_CLIENT_ID<br/>FACEBOOK_CLIENT_SECRET"]
        Microsoft["Microsoft OAuth<br/>MICROSOFT_CLIENT_ID<br/>MICROSOFT_CLIENT_SECRET"]
        Keycloak["Keycloak<br/>KEYCLOAK_CLIENT_ID<br/>KEYCLOAK_AUTH_SERVER_URL"]
    end
    
    subgraph "Project Management"
        GitHubApp["GitHub App<br/>GAUZY_GITHUB_APP_ID<br/>GAUZY_GITHUB_APP_PRIVATE_KEY"]
        Jira["Jira Integration<br/>GAUZY_JIRA_APP_NAME<br/>GAUZY_JIRA_APP_KEY"]
    end
    
    subgraph "Time Tracking"
        Upwork["Upwork<br/>UPWORK_API_KEY<br/>UPWORK_API_SECRET"]
        Hubstaff["Hubstaff<br/>HUBSTAFF_CLIENT_ID<br/>HUBSTAFF_CLIENT_SECRET"]
    end
    
    subgraph "Automation"
        Zapier["Zapier<br/>GAUZY_ZAPIER_CLIENT_ID<br/>GAUZY_ZAPIER_CLIENT_SECRET"]
        MakeCom["Make.com<br/>GAUZY_MAKE_CLIENT_ID<br/>GAUZY_MAKE_API_URL"]
        ActivePieces["ActivePieces<br/>GAUZY_ACTIVEPIECES_API_KEY"]
    end
    
    subgraph "AI Services"
        GauzyAI["Gauzy AI<br/>GAUZY_AI_API_KEY<br/>GAUZY_AI_GRAPHQL_ENDPOINT"]
        SIM["SIM Platform<br/>GAUZY_SIM_API_KEY"]
    end
    
    subgraph "Storage"
        S3["AWS S3<br/>AWS_ACCESS_KEY_ID<br/>AWS_S3_BUCKET"]
        Wasabi["Wasabi<br/>WASABI_ACCESS_KEY_ID<br/>WASABI_S3_BUCKET"]
        Cloudinary["Cloudinary<br/>CLOUDINARY_CLOUD_NAME<br/>CLOUDINARY_API_KEY"]
    end
    
    subgraph "Monitoring"
        Sentry["Sentry<br/>SENTRY_DSN"]
        PostHog["PostHog<br/>POSTHOG_KEY<br/>POSTHOG_HOST"]
        OpenTelemetry["OpenTelemetry<br/>OTEL_EXPORTER_OTLP_ENDPOINT"]
    end
```

### GitHub App Integration Configuration

GitHub integration requires multiple configuration values:

**OAuth App** (for user authentication):
```
GAUZY_GITHUB_OAUTH_CLIENT_ID=xxx
GAUZY_GITHUB_OAUTH_CLIENT_SECRET=xxx
GAUZY_GITHUB_OAUTH_CALLBACK_URL=http://localhost:3000/api/auth/github/callback
```

**GitHub App** (for repository integration):
```
GAUZY_GITHUB_APP_NAME=my-gauzy-app
GAUZY_GITHUB_APP_ID=123456
GAUZY_GITHUB_APP_PRIVATE_KEY=<base64-encoded-private-key>
GAUZY_GITHUB_WEBHOOK_URL=http://localhost:3000/api/integration/github/webhook
GAUZY_GITHUB_WEBHOOK_SECRET=webhook-secret
GAUZY_GITHUB_REDIRECT_URL=http://localhost:3000/api/integration/github/callback
GAUZY_GITHUB_POST_INSTALL_URL=http://localhost:4200/#/pages/integrations/github/setup/installation
GAUZY_GITHUB_API_VERSION=2022-11-28
```

The backend decodes the base64 private key at runtime:

```typescript
// From environment.prod.ts
github: {
    appPrivateKey: process.env.GAUZY_GITHUB_APP_PRIVATE_KEY
        ? Buffer.from(process.env.GAUZY_GITHUB_APP_PRIVATE_KEY, 'base64').toString('ascii')
        : '',
    // ... other config
}
```

### Zapier Integration Configuration

Zapier requires OAuth 2.0 configuration with security features:

```
GAUZY_ZAPIER_CLIENT_ID=zapier-client-id
GAUZY_ZAPIER_CLIENT_SECRET=zapier-secret
GAUZY_ZAPIER_REDIRECT_URL=http://localhost:3000/api/integration/zapier/oauth/callback
GAUZY_ZAPIER_POST_INSTALL_URL=http://localhost:4200/#/pages/integrations/zapier

# Security: Allowed domains for redirect validation
GAUZY_ZAPIER_ALLOWED_DOMAINS=gauzy.co,*.gauzy.co,ever.co,*.ever.co,zapier.com,*.zapier.com,localhost

# Memory limits for OAuth code storage
GAUZY_ZAPIER_MAX_AUTH_CODES=1000

# Multi-instance deployment setting
GAUZY_ZAPIER_INSTANCE_COUNT=1
```

The `GAUZY_ZAPIER_ALLOWED_DOMAINS` setting prevents OAuth redirect attacks by validating redirect URLs against a whitelist.

### File Storage Provider Configuration

The `FILE_PROVIDER` variable selects the storage backend:

```
FILE_PROVIDER=LOCAL|S3|WASABI|CLOUDINARY
```

Each provider requires specific credentials:

**AWS S3**:
```
AWS_ACCESS_KEY_ID=xxx
AWS_SECRET_ACCESS_KEY=xxx
AWS_REGION=us-east-1
AWS_S3_BUCKET=gauzy
AWS_S3_FORCE_PATH_STYLE=false
```

**Wasabi**:
```
WASABI_ACCESS_KEY_ID=xxx
WASABI_SECRET_ACCESS_KEY=xxx
WASABI_REGION=us-east-1
WASABI_SERVICE_URL=https://s3.wasabisys.com
WASABI_S3_BUCKET=gauzy
WASABI_S3_FORCE_PATH_STYLE=true
```

**DigitalOcean Spaces**:
```
DIGITALOCEAN_ACCESS_KEY_ID=xxx
DIGITALOCEAN_SECRET_ACCESS_KEY=xxx
DIGITALOCEAN_REGION=us-east-1
DIGITALOCEAN_SERVICE_URL=https://nyc3.digitaloceanspaces.com
DIGITALOCEAN_CDN_URL=https://xxx.cdn.digitaloceanspaces.com
DIGITALOCEAN_S3_BUCKET=gauzy
DIGITALOCEAN_S3_FORCE_PATH_STYLE=false
```

**Cloudinary**:
```
CLOUDINARY_CLOUD_NAME=xxx
CLOUDINARY_API_KEY=xxx
CLOUDINARY_API_SECRET=xxx
CLOUDINARY_API_SECURE=true
CLOUDINARY_CDN_URL=https://res.cloudinary.com
```

### Integration Enum Mapping

The `IntegrationEnum` defines supported integrations:

```typescript
// From packages/contracts/src/lib/integration.model.ts
export enum IntegrationEnum {
    IMPORT_EXPORT = 'Import_Export',
    UPWORK = 'Upwork',
    HUBSTAFF = 'Hubstaff',
    GAUZY_AI = 'Gauzy_AI',
    GITHUB = 'Github',
    JIRA = 'Jira',
    MakeCom = 'MakeCom',
    ZAPIER = 'Zapier',
    ACTIVE_PIECES = 'ActivePieces',
    SIM = 'Sim'
}
```

**Sources**: [.env.local:125-242](), [packages/config/src/lib/environments/environment.prod.ts:183-240](), [packages/contracts/src/lib/integration.model.ts:134-145](), [packages/core/src/lib/integration/default-integration.ts:1-117]()

---

## Security and Secrets Management

The platform implements multiple security layers for secrets management.

### Production Secret Validation

The `validateProductionSecrets()` function enforces secure secrets in production:

```mermaid
flowchart TB
    Start["Server Startup"]
    LoadEnv["Load environment.prod.ts"]
    ValidateFn["validateProductionSecrets()"]
    
    CheckExists{Secrets<br/>set?}
    CheckInsecure{Matches<br/>insecure default?}
    
    ThrowError["Throw Error<br/>Server refuses to start"]
    Continue["Continue startup"]
    
    Start --> LoadEnv
    LoadEnv --> ValidateFn
    
    ValidateFn --> CheckExists
    CheckExists -->|"Missing"| ThrowError
    CheckExists -->|"Present"| CheckInsecure
    
    CheckInsecure -->|"Yes"| ThrowError
    CheckInsecure -->|"No"| Continue
```

### Insecure Default Detection

The validation checks against a blacklist of common insecure values:

```typescript
const INSECURE_DEFAULT_SECRETS = new Set([
    'secretkey',
    'refreshsecretkey',
    'verificationsecretkey',
    'changeme',
    'secret',
    'password',
    'default',
    'gauzy'
]);

function validateProductionSecrets(): void {
    const errors: string[] = [];
    
    const secretChecks: Array<{ name: string; value: string | undefined }> = [
        { name: 'JWT_SECRET', value: process.env.JWT_SECRET },
        { name: 'JWT_REFRESH_TOKEN_SECRET', value: process.env.JWT_REFRESH_TOKEN_SECRET },
        { name: 'JWT_VERIFICATION_TOKEN_SECRET', value: process.env.JWT_VERIFICATION_TOKEN_SECRET },
        { name: 'EXPRESS_SESSION_SECRET', value: process.env.EXPRESS_SESSION_SECRET }
    ];
    
    for (const { name, value } of secretChecks) {
        if (!value || value.trim() === '') {
            errors.push(`${name} is not set. This is required in production.`);
        } else if (INSECURE_DEFAULT_SECRETS.has(value.trim().toLowerCase())) {
            errors.push(
                `${name} is set to a known insecure default value [REDACTED]. ` +
                `Generate a strong, unique secret for production use (e.g., openssl rand -base64 64).`
            );
        }
    }
    
    if (errors.length > 0) {
        const message =
            '\n🚨 PRODUCTION SECURITY ERROR: Refusing to start with insecure JWT configuration!\n\n' +
            errors.map((e) => `  ❌ ${e}`).join('\n') +
            '\n\nSet these environment variables to strong, unique secrets before deploying to production.\n';
        
        console.error(message);
        throw new Error('Production startup aborted: insecure JWT secrets detected. See above for details.');
    }
}

// Called immediately at module load time (before server starts)
validateProductionSecrets();
```

**Key security features**:
1. **Fail-fast**: Validation runs at module load, not first request
2. **Clear error messages**: Tells operators exactly what's wrong
3. **Case-insensitive**: Catches variations like "SecretKey" or "SECRETKEY"
4. **Prevents startup**: `throw new Error()` stops the server completely

### SSL/TLS Certificate Handling

For database SSL connections, certificates can be provided as base64-encoded environment variables:

```
DB_SSL_MODE=true
DB_CA_CERT=<base64-encoded-certificate>
```

The backend decodes the certificate at runtime:

```typescript
// Example decoding (logic exists in DB connection modules)
if (process.env.DB_SSL_MODE === 'true' && process.env.DB_CA_CERT) {
    const ca = Buffer.from(process.env.DB_CA_CERT, 'base64').toString('utf-8');
    // Use ca in SSL configuration
}
```

This avoids storing certificate files in the container filesystem.

### Rate Limiting Configuration

Production environments should enable rate limiting to prevent abuse:

```
THROTTLE_ENABLED=true
THROTTLE_TTL=60000        # 1 minute window
THROTTLE_LIMIT=60000      # Max 60000 requests per window
```

In production, `THROTTLE_ENABLED` defaults to `true` if unset or set to any value other than `false`, `0`, `no`, or `off`:

```typescript
// From environment.prod.ts
THROTTLE_ENABLED: !['false', '0', 'no', 'off'].includes(
    (process.env.THROTTLE_ENABLED ?? '').trim().toLowerCase()
), // Enabled by default in production
```

### CORS Origin Restrictions

Production deployments should specify allowed origins:

```
ALLOWED_ORIGINS=https://app.gauzy.co,https://gauzy.co
```

If unset, the backend allows all origins (`*`), which is insecure for production.

**Sources**: [packages/config/src/lib/environments/environment.prod.ts:18-66](), [.env.compose:119-123]()

---

## MCP Server Configuration

The Model Context Protocol (MCP) server has dedicated configuration for AI agent integration.

### MCP Transport Modes

```mermaid
flowchart LR
    MCPServer["MCP Server<br/>Application"]
    
    StdioMode["stdio Mode<br/>Standard I/O"]
    HTTPMode["HTTP Mode<br/>REST API"]
    WSMode["WebSocket Mode<br/>Realtime"]
    
    Claude["Claude Desktop"]
    Browser["Web Browser"]
    WSClient["WebSocket Client"]
    
    MCPServer --> StdioMode
    MCPServer --> HTTPMode
    MCPServer --> WSMode
    
    StdioMode --> Claude
    HTTPMode --> Browser
    WSMode --> WSClient
```

### Core MCP Configuration

```
# Transport selection
MCP_SERVER_MODE=stdio       # Internal runtime mode
MCP_TRANSPORT=stdio         # Exposed transport (stdio|http|websocket)

# Application identity
MCP_APP_ID=co.gauzy.mcp-server
MCP_APP_NAME=Gauzy MCP Server
MCP_APP_TIMEOUT=30000

# Gauzy authentication
GAUZY_AUTH_EMAIL=your-email@example.com
GAUZY_AUTH_PASSWORD=your-secure-password
GAUZY_AUTO_LOGIN=false
GAUZY_MCP_DEBUG=false
```

### HTTP Transport Configuration

When `MCP_TRANSPORT=http`:

```
MCP_HTTP_HOST=localhost
MCP_HTTP_PORT=3001

# CORS settings
MCP_CORS_ORIGIN=http://localhost:3000,http://localhost:4200
MCP_CORS_CREDENTIALS=true

# Session management
MCP_SESSION_ENABLED=true
MCP_SESSION_COOKIE_NAME=mcp-session-id
MCP_SESSION_TTL=1800000            # 30 minutes

# Proxy trust
MCP_TRUSTED_PROXIES=loopback,linklocal,uniquelocal
```

### WebSocket Transport Configuration

When `MCP_TRANSPORT=websocket`:

```
MCP_WS_HOST=localhost
MCP_WS_PORT=3002
MCP_WS_PATH=/sse                   # Realtime endpoint path

# Compression
MCP_WS_COMPRESSION=true
MCP_WS_PER_MESSAGE_DEFLATE=true

# Message size limits
MCP_WS_MAX_PAYLOAD=1048576         # 1MB default (increase if needed)

# Security
MCP_WS_TLS=false
MCP_WS_KEY_PATH=path/to/certs/key.pem
MCP_WS_CERT_PATH=path/to/certs/cert.pem
MCP_WS_ALLOWED_ORIGINS=*           # DEV ONLY! Set specific origins in prod

# Session management
MCP_WS_SESSION_ENABLED=true
MCP_WS_SESSION_COOKIE_NAME=mcp-ws-session-id
MCP_WS_TRUSTED_PROXIES=loopback,linklocal,uniquelocal
```

### OAuth 2.0 Authorization Configuration

MCP supports OAuth 2.0 authorization for secure API access:

```
# Enable authorization
MCP_AUTH_ENABLED=false              # Set true for production
MCP_AUTH_REQUIRED_SCOPES=mcp.read,mcp.write
MCP_AUTH_RESOURCE_URI=http://localhost:3001/sse

# Authorization server details
MCP_AUTH_BASE_URL=http://localhost:3003
MCP_AUTH_PORT=3003

# JWT validation (RS256 with JWKS)
MCP_AUTH_JWT_ALGORITHMS=RS256
MCP_AUTH_JWT_AUDIENCE=http://localhost:3001/sse
MCP_AUTH_JWT_ISSUER=http://localhost:3003
MCP_AUTH_JWT_JWKS_URI=http://localhost:3003/.well-known/jwks.json

# Cache settings for performance
MCP_AUTH_TOKEN_CACHE_TTL=300       # 5 minutes
MCP_AUTH_METADATA_CACHE_TTL=3600   # 1 hour

# Session secrets
MCP_AUTH_SESSION_SECRET=your-secure-session-secret
```

### Authorization Server Configuration

The `MCP_AUTH_SERVERS` variable configures OAuth server metadata (JSON array):

```json
[{
    "issuer": "http://localhost:3003",
    "authorizationEndpoint": "http://localhost:3003/oauth2/authorize",
    "tokenEndpoint": "http://localhost:3003/oauth2/token",
    "grantTypesSupported": ["authorization_code", "client_credentials", "refresh_token"],
    "responseTypesSupported": ["code"],
    "scopesSupported": ["mcp.read", "mcp.write", "mcp.admin"],
    "codeChallengeMethodsSupported": ["S256"]
}]
```

### MCP Production Configuration Example

```
# Production MCP settings (.env.compose example)
MCP_TRANSPORT=http
MCP_SERVER_MODE=http

# Production endpoints
MCP_AUTH_BASE_URL=https://mcpauth.gauzy.co
MCP_HTTP_HOST=0.0.0.0
MCP_HTTP_PORT=3001

# Strict CORS
MCP_CORS_ORIGIN=https://app.gauzy.co,https://gauzy.co

# Enable OAuth authorization
MCP_AUTH_ENABLED=true
MCP_AUTH_REQUIRED_SCOPES=mcp.read,mcp.write,mcp.admin
MCP_AUTH_RESOURCE_URI=https://mcp.gauzy.co

# JWT validation with production issuer
MCP_AUTH_JWT_ISSUER=https://auth.gauzy.co
MCP_AUTH_JWT_JWKS_URI=https://auth.gauzy.co/.well-known/jwks.json

# Production authorization server
MCP_AUTH_SERVERS=[{
    "issuer": "https://auth.gauzy.co",
    "authorizationEndpoint": "https://auth.gauzy.co/oauth2/authorize",
    "tokenEndpoint": "https://auth.gauzy.co/oauth2/token",
    "scopesSupported": ["mcp.read", "mcp.write", "mcp.admin", "openid"]
}]

# Proxy configuration
MCP_TRUSTED_PROXIES=loopback,linklocal,uniquelocal
```

**Sources**: [.env.local:530-594](), [.env.compose:546-617](), [.env.docker:533-605]()

---

## Configuration Loading Flow

### Complete Configuration Lifecycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant EnvFile as .env File
    participant EnvTs as .scripts/env.ts
    participant ConfigTs as .scripts/configure.ts
    participant BuildSys as Build System
    participant BackendEnv as environment.prod.ts
    participant FrontendEnv as environment.ts
    participant Docker as Docker Build
    participant Entrypoint as Entrypoint Script
    participant Runtime as Running App
    
    Dev->>EnvFile: Edit configuration
    EnvFile->>EnvTs: dotenv.config()
    EnvTs->>EnvTs: cleanEnv() validation
    EnvTs->>ConfigTs: Import validated env
    
    ConfigTs->>ConfigTs: Check IS_DOCKER flag
    
    alt IS_DOCKER=false
        ConfigTs->>FrontendEnv: Generate with direct values
    else IS_DOCKER=true
        ConfigTs->>FrontendEnv: Generate with DOCKER_* placeholders
    end
    
    ConfigTs->>BackendEnv: Generate backend config
    BackendEnv->>BackendEnv: validateProductionSecrets()
    
    BuildSys->>Docker: Build Docker image
    Docker->>Docker: Compile TypeScript to JS
    Docker->>Docker: Bundle frontend assets
    
    Docker->>Runtime: docker run / docker-compose up
    Runtime->>Entrypoint: Execute entrypoint.sh
    Entrypoint->>Entrypoint: envsubst < replacements.sed
    Entrypoint->>Entrypoint: sed -i *.js (replace placeholders)
    Entrypoint->>Entrypoint: envsubst < nginx.conf.template
    Entrypoint->>Runtime: exec nginx / node
    
    Runtime->>BackendEnv: Load environment config
    Runtime->>FrontendEnv: Load environment config
```

### Development vs. Production Configuration

| Aspect | Development | Production |
|--------|-------------|------------|
| **Configuration Time** | Build-time only | Build-time + Runtime |
| **Environment File** | `.env.local` | `.env.compose` or `.env.docker` |
| **Frontend Variables** | Direct substitution | `DOCKER_*` placeholders → Runtime replacement |
| **Backend Variables** | `process.env.*` with defaults | `process.env.*` with validation |
| **Secret Validation** | None | `validateProductionSecrets()` |
| **Rate Limiting** | Opt-in (`THROTTLE_ENABLED=true`) | Enabled by default |
| **CORS** | Allow all origins | Restricted to `ALLOWED_ORIGINS` |
| **Docker Entrypoint** | N/A | `envsubst` + `sed` replacement |

**Sources**: [.scripts/configure.ts:1-428](), [.scripts/env.ts:1-407](), [packages/config/src/lib/environments/environment.prod.ts:1-548]()

---

## Configuration by Deployment Target

### Local Development Configuration

**Environment File**: `.env.local`

**Key Settings**:
```
IS_DOCKER=false
DEMO=true
DB_TYPE=better-sqlite3          # Lightweight local DB
DB_SYNCHRONIZE=false

WORKER_QUEUE_ENABLED=false      # Simplified local setup
REDIS_ENABLED=false

THROTTLE_ENABLED=false          # No rate limiting locally
```

**Build Command**:
```bash
yarn configure:local
yarn start
```

The `configure:local` script runs:
```bash
ts-node .scripts/configure.ts --environment=dev
```

### Docker Compose Configuration

**Environment File**: `.env.compose`

**Key Settings**:
```
NODE_ENV=production
IS_DOCKER=true
DEMO=false

# Service hostnames
API_HOST=api
WEB_HOST=webapp
DB_HOST=db

# Production database
DB_TYPE=postgres
DB_HOST=db
DB_USER=postgres
DB_PASS=gauzy_password

# Enable workers
WORKER_QUEUE_ENABLED=true
WORKER_SCHEDULER_ENABLED=true
REDIS_ENABLED=true
REDIS_URL=redis://redis:6379

# Security
THROTTLE_ENABLED=true
ALLOWED_ORIGINS=http://localhost:4200,http://localhost:3000
```

**Startup**:
```bash
docker-compose up
```

The `entrypoint.compose.sh` script:
1. Sets `WAIT_HOSTS=$API_HOST:$API_PORT`
2. Runs `envsubst` to replace placeholders
3. Runs `./wait` to wait for API server
4. Starts Nginx

### Standalone Docker Configuration

**Environment File**: `.env.docker`

**Key Settings**:
```
IS_DOCKER=true
API_HOST=localhost
WEB_HOST=localhost

# Can use SQLite for single-container deployment
DB_TYPE=better-sqlite3

# Workers enabled but Redis optional
WORKER_QUEUE_ENABLED=true
REDIS_ENABLED=true
REDIS_URL=redis://localhost:6379
```

**Startup**:
```bash
docker run -d --env-file .env.docker gauzy/webapp
docker run -d --env-file .env.docker gauzy/api
```

The `entrypoint.prod.sh` script:
1. Runs `envsubst` to replace placeholders
2. Directly starts Nginx (no service waiting)

### Kubernetes Configuration

For Kubernetes deployments:

1. **ConfigMap** - Non-sensitive configuration
2. **Secret** - Sensitive values (JWT secrets, API keys)
3. **Environment Variables** - Injected into pods from ConfigMap/Secret

Example Kubernetes resources (not provided in files but referenced):

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: gauzy-config
data:
  API_BASE_URL: "https://api.gauzy.example.com"
  CLIENT_BASE_URL: "https://app.gauzy.example.com"
  DB_HOST: "postgres-service"
  REDIS_URL: "redis://redis-service:6379"
```

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: gauzy-secrets
type: Opaque
stringData:
  JWT_SECRET: "<secure-random-secret>"
  JWT_REFRESH_TOKEN_SECRET: "<secure-random-secret>"
  DB_PASS: "<database-password>"
```

**Sources**: [.env.local:19-20,38,56-60](), [.env.compose:24-25,39,57-68](), [.env.docker:20-21,38,56-60]()

---

## Configuration Best Practices

### Security Recommendations

1. **Never commit `.env` files** to version control
   - Use `.env.sample` as a template
   - Add `.env*` to `.gitignore` (except `.env.sample`)

2. **Generate strong secrets** for production:
   ```bash
   openssl rand -base64 64
   ```

3. **Use different secrets per environment**:
   - Development: Can use simple defaults
   - Staging: Use production-grade secrets
   - Production: Unique, strong secrets

4. **Enable rate limiting** in production:
   ```
   THROTTLE_ENABLED=true
   ```

5. **Restrict CORS origins**:
   ```
   ALLOWED_ORIGINS=https://app.gauzy.co,https://gauzy.co
   ```

6. **Use SSL/TLS for database connections** in production:
   ```
   DB_SSL_MODE=true
   DB_CA_CERT=<base64-encoded-certificate>
   ```

### Configuration Management

1. **Use environment-specific files**:
   - `.env.local` - Local development
   - `.env.staging` - Staging environment
   - `.env.production` - Production environment

2. **Validate configuration** before deployment:
   ```bash
   ts-node .scripts/env.ts  # Runs validation
   ```

3. **Document required variables** in `.env.sample`

4. **Use feature flags** to control functionality:
   ```
   FEATURE_EMAIL_VERIFICATION=true  # Production
   FEATURE_EMAIL_VERIFICATION=false # Development
   ```

### Docker Deployment Practices

1. **Keep secrets out of images**:
   - Use environment variables or Docker secrets
   - Never `COPY .env` in Dockerfile

2. **Verify runtime replacement**:
   ```bash
   docker exec container-name grep API_BASE_URL /usr/share/nginx/html/*.js
   ```
   Should show actual URL, not `DOCKER_API_BASE_URL`

3. **Use health checks** to verify configuration:
   ```yaml
   healthcheck:
     test: ["CMD", "curl", "-f", "http://localhost:3000/api/health"]
     interval: 30s
     timeout: 10s
     retries: 3
   ```

4. **Monitor configuration drift**:
   - Compare environment variables across containers
   - Use configuration management tools (e.g., Consul, etcd)

**Sources**: [packages/config/src/lib/environments/environment.prod.ts:18-66](), [.deploy/webapp/entrypoint.prod.sh:1-17](), [.deploy/webapp/entrypoint.compose.sh:1-21]()

---

