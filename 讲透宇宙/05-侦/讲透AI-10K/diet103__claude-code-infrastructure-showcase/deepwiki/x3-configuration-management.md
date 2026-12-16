<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page Configuration Management · fetched 2026-11-19 -->

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/backend-dev-guidelines/resources/configuration.md](.claude/skills/backend-dev-guidelines/resources/configuration.md)

</details>



## Purpose and Scope

This document describes the **UnifiedConfig pattern** for managing application configuration in backend microservices. This pattern provides type-safe, centralized configuration management with a three-tier precedence system (config.ini → process.env → defaults) to replace direct `process.env` usage.

This is a reference pattern from the backend-dev-guidelines skill. For the overall backend architecture context, see [Layered Architecture](#4.1.1). For how configuration integrates with database connections, see [Database Patterns](#4.1.3).

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:1-20]()

---

## The Core Problem

Direct `process.env` access creates multiple issues in production codebases:

| Problem | Example | Impact |
|---------|---------|--------|
| **No type safety** | `process.env.PORT` returns `string \| undefined` | Requires manual type coercion |
| **No validation** | Typo: `process.env.DB_HSOT` | Returns `undefined`, no error at compile time |
| **Scattered usage** | Configuration spread across 50+ files | Impossible to audit or test |
| **No defaults** | `process.env.TIMEOUT_MS \|\| '5000'` | Default values duplicated everywhere |
| **Runtime errors** | `parseInt(process.env.TIMEOUT)` when unset | Returns `NaN`, causing crashes |
| **Hard to test** | Mocking `process.env` requires global mutation | Brittle tests |

**Anti-pattern example:**

```typescript
// ❌ NEVER DO THIS - found throughout legacy code
const timeout = parseInt(process.env.TIMEOUT_MS || '5000');
const dbHost = process.env.DB_HOST || 'localhost';
const port = parseInt(process.env.PORT || '3000');
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:20-70]()

---

## Configuration Precedence Flow

### Diagram: Configuration Loading Mechanism

```mermaid
graph TB
    subgraph "Configuration Sources"
        ConfigIni["config.ini<br/>(highest priority)"]
        EnvVars["process.env<br/>(fallback)"]
        Defaults["Hard-coded defaults<br/>(lowest priority)"]
    end
    
    subgraph "unifiedConfig.ts"
        IniParser["ini.parse()<br/>Read config.ini"]
        ConfigBuilder["Build UnifiedConfig object"]
        Validator["Validate critical values"]
    end
    
    subgraph "Application Code"
        Import["import { config }<br/>from unifiedConfig"]
        Usage["config.database.host<br/>config.server.port<br/>config.tokens.jwt"]
    end
    
    ConfigIni -->|"Read at startup"| IniParser
    IniParser --> ConfigBuilder
    EnvVars -->|"Fallback if ini missing"| ConfigBuilder
    Defaults -->|"Fallback if both missing"| ConfigBuilder
    
    ConfigBuilder --> Validator
    Validator -->|"Throws if invalid"| Startup["Application fails fast"]
    Validator -->|"Valid"| Export["export const config"]
    
    Export --> Import
    Import --> Usage
```

**Precedence rules:**

1. **config.ini** values take highest priority (local development, explicit configuration)
2. **process.env** variables override defaults but not config.ini (production deployments)
3. **Hard-coded defaults** only used when neither config.ini nor process.env provide value

**Example implementation:**

```typescript
// From /blog-api/src/config/unifiedConfig.ts
database: {
    host: iniConfig.database?.host || process.env.DB_HOST || 'localhost',
    port: parseInt(iniConfig.database?.port || process.env.DB_PORT || '3306'),
}
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:117-155](), [.claude/skills/backend-dev-guidelines/resources/configuration.md:200-204]()

---

## UnifiedConfig Interface Structure

### Diagram: Type-Safe Configuration Hierarchy

```mermaid
graph TB
    subgraph "UnifiedConfig Interface"
        Root["UnifiedConfig"]
        
        Database["database:<br/>host, port,<br/>username, password,<br/>database"]
        Server["server:<br/>port,<br/>sessionSecret"]
        Tokens["tokens:<br/>jwt, inactivity,<br/>internal"]
        Keycloak["keycloak:<br/>realm, client,<br/>baseUrl, secret"]
        AWS["aws:<br/>region, emailQueueUrl,<br/>accessKeyId,<br/>secretAccessKey"]
        Sentry["sentry:<br/>dsn, environment,<br/>tracesSampleRate"]
        
        Root --> Database
        Root --> Server
        Root --> Tokens
        Root --> Keycloak
        Root --> AWS
        Root --> Sentry
    end
    
    subgraph "Usage in Application"
        PrismaService["PrismaService<br/>Uses config.database"]
        ExpressApp["Express app<br/>Uses config.server.port"]
        JWTMiddleware["JWT middleware<br/>Uses config.tokens.jwt"]
        KeycloakAuth["Keycloak auth<br/>Uses config.keycloak"]
        EmailService["Email service<br/>Uses config.aws"]
        SentryInit["Sentry init<br/>Uses config.sentry"]
    end
    
    Database --> PrismaService
    Server --> ExpressApp
    Tokens --> JWTMiddleware
    Keycloak --> KeycloakAuth
    AWS --> EmailService
    Sentry --> SentryInit
```

**Interface definition:**

The `UnifiedConfig` interface is defined at [/blog-api/src/config/unifiedConfig.ts]() and contains nested objects for each service domain. Each property has explicit TypeScript types:

- `database.port: number` (not `string | undefined`)
- `server.sessionSecret: string` (guaranteed to exist)
- `sentry.tracesSampleRate: number` (parsed from string)

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:73-114]()

---

## Implementation Pattern

### File Structure

```
blog-api/
├── config.ini                     # Gitignored, local overrides
├── src/
│   └── config/
│       └── unifiedConfig.ts       # Single source of truth
```

### Loading Implementation

[/blog-api/src/config/unifiedConfig.ts]() contains the loading logic:

```typescript
import * as fs from 'fs';
import * as path from 'path';
import * as ini from 'ini';

const configPath = path.join(__dirname, '../../config.ini');
const iniConfig = ini.parse(fs.readFileSync(configPath, 'utf-8'));

export const config: UnifiedConfig = {
    database: {
        host: iniConfig.database?.host || process.env.DB_HOST || 'localhost',
        port: parseInt(iniConfig.database?.port || process.env.DB_PORT || '3306'),
        username: iniConfig.database?.username || process.env.DB_USER || 'root',
        password: iniConfig.database?.password || process.env.DB_PASSWORD || '',
        database: iniConfig.database?.database || process.env.DB_NAME || 'blog_dev',
    },
    // ... more sections
};
```

**Key implementation details:**

1. **File read at module load time** - `fs.readFileSync` executes when module is imported
2. **INI parsing** - Uses `ini` package to parse section-based configuration
3. **Type coercion** - `parseInt()` converts string values to numbers
4. **Optional chaining** - `iniConfig.database?.host` prevents errors if section missing

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:117-155]()

---

## Validation and Fail-Fast

### Startup Validation

Critical configuration values are validated immediately after loading:

```typescript
// Validate critical config
if (!config.tokens.jwt) {
    throw new Error('JWT secret not configured!');
}

if (!config.database.host) {
    throw new Error('Database host not configured!');
}
```

This **fails fast** - application won't start with invalid configuration, preventing runtime errors in production.

**Validation locations:**

- Immediately after `config` object creation in `unifiedConfig.ts`
- Before database connection in `PrismaService`
- Before starting Express server in `app.ts`

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:144-146]()

---

## config.ini Structure

### Example Configuration File

```ini
[database]
host = localhost
port = 3306
username = root
password = password1
database = blog_dev

[server]
port = 3002
sessionSecret = your-secret-here

[tokens]
jwt = your-jwt-secret
inactivity = 30m
internal = internal-api-token

[keycloak]
realm = myapp
client = myapp-client
baseUrl = http://localhost:8080
secret = keycloak-client-secret

[sentry]
dsn = https://your-sentry-dsn
environment = development
tracesSampleRate = 0.1
```

**File characteristics:**

- **INI format** - Section-based, human-readable
- **Gitignored** - Never committed to repository
- **Development-focused** - Used for local development overrides
- **Optional** - Application falls back to environment variables

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:160-189]()

---

## Secrets Management

### Security Rules

| Rule | Applies To | Enforcement |
|------|-----------|-------------|
| **Never commit secrets** | config.ini, .env, *.pem, *.key | .gitignore |
| **Production uses env vars** | All secrets | Container/server environment |
| **Development uses config.ini** | Non-sensitive defaults | Local file |
| **Sentry DSN can be public** | sentry.dsn | Can be in code |

### .gitignore Configuration

```gitignore
# Configuration files with secrets
config.ini
.env
sentry.ini

# SSL certificates
*.pem
*.key
```

### Production Environment Variables

In production deployments (Docker, Kubernetes, AWS):

```bash
# Set via container environment
DB_PASSWORD=secure-production-password
JWT_SECRET=secure-production-jwt-secret
KEYCLOAK_SECRET=secure-keycloak-secret
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
```

The precedence order ensures production environment variables override development defaults, but `config.ini` (if present) takes highest priority for local testing.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:207-235]()

---

## Migration from process.env

### Detection Strategy

Find all direct `process.env` usage:

```bash
grep -r "process.env" blog-api/src/ --include="*.ts" | wc -l
```

In legacy codebases, this often returns 50-200+ instances spread across files.

### Refactoring Pattern

**Before migration:**

```typescript
// Scattered throughout UserService.ts, EmailService.ts, etc.
const timeout = parseInt(process.env.OPENID_HTTP_TIMEOUT_MS || '15000');
const keycloakUrl = process.env.KEYCLOAK_BASE_URL;
const jwtSecret = process.env.JWT_SECRET;
```

**After migration:**

```typescript
import { config } from './config/unifiedConfig';

const timeout = config.keycloak.timeout;
const keycloakUrl = config.keycloak.baseUrl;
const jwtSecret = config.tokens.jwt;
```

### Migration Benefits

| Aspect | Before | After |
|--------|--------|-------|
| **Type safety** | `string \| undefined` | `number`, `string` (guaranteed) |
| **Centralization** | 200+ scattered usages | 1 file defines all config |
| **Testing** | Mock `process.env` globally | Mock `config` object |
| **Validation** | Runtime crashes | Startup failure with clear error |
| **Defaults** | Duplicated 200+ times | Defined once |
| **Typo detection** | No compile error | TypeScript catches typos |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:237-270]()

---

## Usage in Application Code

### Diagram: Configuration Consumption Pattern

```mermaid
graph LR
    subgraph "unifiedConfig.ts"
        ConfigExport["export const config:<br/>UnifiedConfig"]
    end
    
    subgraph "Services Layer"
        PrismaService["PrismaService.ts<br/>import { config }"]
        EmailService["EmailService.ts<br/>import { config }"]
        KeycloakService["KeycloakService.ts<br/>import { config }"]
    end
    
    subgraph "Middleware Layer"
        JWTMiddleware["jwtMiddleware.ts<br/>import { config }"]
        SSOMiddleware["ssoMiddleware.ts<br/>import { config }"]
    end
    
    subgraph "Application Init"
        AppEntry["app.ts<br/>import { config }"]
        SentryInstrument["instrument.ts<br/>import { config }"]
    end
    
    ConfigExport --> PrismaService
    ConfigExport --> EmailService
    ConfigExport --> KeycloakService
    ConfigExport --> JWTMiddleware
    ConfigExport --> SSOMiddleware
    ConfigExport --> AppEntry
    ConfigExport --> SentryInstrument
    
    PrismaService -->|"config.database.*"| DBUsage["new PrismaClient()"]
    EmailService -->|"config.aws.*"| AWSUsage["SQS.sendMessage()"]
    JWTMiddleware -->|"config.tokens.jwt"| JWTUsage["jwt.verify()"]
    AppEntry -->|"config.server.port"| ServerUsage["app.listen()"]
    SentryInstrument -->|"config.sentry.*"| SentryUsage["Sentry.init()"]
```

**Import pattern:**

Every file that needs configuration imports from the single source:

```typescript
import { config } from './config/unifiedConfig';
// Or with relative path: '../../../config/unifiedConfig'
```

**No circular dependencies** - `unifiedConfig.ts` imports no application code, only Node.js built-ins and `ini` package.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:73-155](), [.claude/skills/backend-dev-guidelines/resources/configuration.md:248-263]()

---

## Testing with Mock Configuration

### Mock Implementation

```typescript
// test/mocks/mockConfig.ts
export const mockConfig = {
    database: {
        host: 'localhost',
        port: 5432,
        username: 'test',
        password: 'test',
        database: 'test_db',
    },
    server: {
        port: 0, // Random port for tests
        sessionSecret: 'test-secret',
    },
    tokens: {
        jwt: 'test-jwt-secret',
        inactivity: '30m',
        internal: 'test-internal-token',
    },
    // ... minimal test values
};
```

### Usage in Tests

```typescript
import { mockConfig } from './mocks/mockConfig';

jest.mock('../config/unifiedConfig', () => ({
    config: mockConfig,
}));

// Now all imports of config use mockConfig
```

**Benefits over mocking `process.env`:**

- No global state mutation
- Type-safe mock values
- Single mock file for all tests
- Easy to customize per test suite

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:28-35]()

---

## Summary Table

| Configuration Aspect | Implementation |
|---------------------|----------------|
| **Pattern name** | UnifiedConfig |
| **File location** | `/blog-api/src/config/unifiedConfig.ts` |
| **Precedence** | config.ini → process.env → defaults |
| **Type safety** | TypeScript interface with explicit types |
| **Validation** | Fail-fast at startup |
| **Secrets** | .gitignore config.ini, use env vars in prod |
| **Testing** | Mock `config` object, not `process.env` |
| **Migration** | Replace all `process.env` with `config.*` |
| **Related patterns** | See [Database Patterns](#4.1.3) for PrismaService, [Sentry and Monitoring](#4.1.7) for Sentry init |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:1-276]()

---

