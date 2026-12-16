<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 3 System Architecture · fetched 2026-11-17 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bm.sh](bm.sh)
- [conf/postfix/main.cf](conf/postfix/main.cf)
- [core/api/rbac/v1/auth.go](core/api/rbac/v1/auth.go)
- [core/data/example_recipients.txt](core/data/example_recipients.txt)
- [core/go-build.sh](core/go-build.sh)
- [core/go.mod](core/go.mod)
- [core/go.sum](core/go.sum)
- [core/internal/cmd/cmd.go](core/internal/cmd/cmd.go)
- [core/internal/consts/consts.go](core/internal/consts/consts.go)
- [core/internal/controller/rbac/rbac_v1_auth.go](core/internal/controller/rbac/rbac_v1_auth.go)
- [core/internal/controller/rbac/rbac_v1_get_validate_code.go](core/internal/controller/rbac/rbac_v1_get_validate_code.go)
- [core/internal/service/dockerapi/dockerapi.go](core/internal/service/dockerapi/dockerapi.go)
- [core/internal/service/phpfpm/phpfpm.go](core/internal/service/phpfpm/phpfpm.go)
- [core/internal/service/public/common.go](core/internal/service/public/common.go)
- [core/internal/service/rbac/jwt.go](core/internal/service/rbac/jwt.go)
- [core/main.go](core/main.go)
- [core/manifest/config/config.yaml](core/manifest/config/config.yaml)
- [docker-compose.yml](docker-compose.yml)
- [env_init](env_init)
- [install.sh](install.sh)
- [ssl-self-signed/cert.pem](ssl-self-signed/cert.pem)
- [ssl-self-signed/key.pem](ssl-self-signed/key.pem)
- [update.sh](update.sh)

</details>



## Purpose and Scope

This document provides a technical overview of BillionMail's system architecture, focusing on how the various components interact, the request processing flow, and the underlying infrastructure patterns. It covers the containerized service architecture, the GoFrame-based core application server, middleware stack, database design, and inter-service communication patterns.

For installation procedures and deployment options, see [Getting Started](#2). For detailed documentation of individual mail server components (Postfix, Dovecot, Rspamd), see [Mail Server Infrastructure](#6). For frontend application architecture, see [Frontend Application](#7).

## Container Orchestration & Network Topology

BillionMail runs as a set of Docker containers orchestrated through Docker Compose. The system defines a custom bridge network for isolated inter-service communication.

```mermaid
graph TB
    subgraph "Host System"
        DockerDaemon["Docker Daemon<br/>/var/run/docker.sock"]
        HostPorts["Host Network Ports<br/>80, 443, 25, 465, 587<br/>143, 993, 110, 995"]
    end
    
    subgraph "billionmail-network: 172.66.1.0/24"
        Core["core-billionmail<br/>172.66.1.2<br/>Image: billionmail/core:4.8.6"]
        Pgsql["pgsql-billionmail<br/>172.66.1.3<br/>Image: postgres:17.4-alpine"]
        Redis["redis-billionmail<br/>172.66.1.4<br/>Image: redis:7.4.2-alpine"]
        Postfix["postfix-billionmail<br/>172.66.1.100<br/>Image: billionmail/postfix:1.6"]
        Dovecot["dovecot-billionmail<br/>Image: billionmail/dovecot:1.6"]
        Rspamd["rspamd-billionmail<br/>Image: billionmail/rspamd:1.2"]
        Webmail["webmail-billionmail<br/>Image: roundcube/roundcubemail:1.6.11-fpm-alpine"]
    end
    
    subgraph "Shared Volumes"
        VmailData["/vmail-data/<br/>Mail Storage"]
        PostgresData["/postgresql-data/<br/>DB Storage"]
        RedisData["/redis-data/<br/>Cache Storage"]
        SSLCerts["/ssl/<br/>TLS Certificates"]
        Logs["/logs/<br/>System Logs"]
        Conf["/conf/<br/>Service Configs"]
        PhpSock["/php-sock/<br/>PHP-FPM Socket"]
    end
    
    HostPorts -->|"80/443"| Core
    HostPorts -->|"25/465/587"| Postfix
    HostPorts -->|"143/993/110/995"| Dovecot
    
    Core --> Pgsql
    Core --> Redis
    Core --> DockerDaemon
    Core --> Webmail
    Core --> Rspamd
    
    Postfix --> Pgsql
    Postfix --> Rspamd
    Postfix --> Dovecot
    
    Dovecot --> Pgsql
    Dovecot --> Redis
    
    Rspamd --> Redis
    
    Webmail --> Dovecot
    Webmail --> Postfix
    Webmail --> Pgsql
    
    Core -.-> SSLCerts
    Core -.-> Logs
    Core -.-> Conf
    Core -.-> PhpSock
    
    Pgsql -.-> PostgresData
    Redis -.-> RedisData
    
    Postfix -.-> VmailData
    Postfix -.-> Logs
    
    Dovecot -.-> VmailData
    Dovecot -.-> Logs
```

**Container Network Configuration**

| Service | Container Name | IP Assignment | Exposed Ports |
|---------|---------------|---------------|---------------|
| Core Application | `core-billionmail` | 172.66.1.2 (implied) | 80, 443 |
| PostgreSQL | `pgsql-billionmail` | 172.66.1.3 (implied) | 5432 (internal) |
| Redis | `redis-billionmail` | 172.66.1.4 (implied) | 6379 (internal) |
| Postfix | `postfix-billionmail` | 172.66.1.100 | 25, 465, 587 |
| Dovecot | `dovecot-billionmail` | Dynamic | 143, 993, 110, 995 |
| Rspamd | `rspamd-billionmail` | Dynamic | 11334 (internal) |
| Webmail | `webmail-billionmail` | Dynamic | PHP-FPM socket |

The network subnet is configurable via the `IPV4_NETWORK` environment variable (default: `172.66.1`).

**Sources:** [docker-compose.yml:1-223](), [env_init:43]()

## Core Application Server Architecture

The core application is a GoFrame-based HTTP server written in Go that serves as the central orchestration point for the entire system.

```mermaid
graph TB
    subgraph "Application Entry Point"
        Main["main.go<br/>cmd.Main.Run()"]
    end
    
    subgraph "Initialization Sequence"
        DBInit["database_initialization<br/>.InitDatabase()"]
        RedisInit["redis_initialization<br/>.InitRedis()"]
        TimerStart["timers.Start(ctx)"]
        DockerConnect["docker.NewDockerAPI()"]
        RspamdInit["rspamd.InitWorkerController()"]
    end
    
    subgraph "HTTP Server - ghttp.Server"
        ServerInstance["g.Server(DEFAULT_SERVER_NAME)<br/>Port: 80/443"]
        
        subgraph "Middleware Stack"
            IPWhitelist["middleware.IPWhitelist"]
            CORS["MiddlewareCORS"]
            DockerClient["Docker Client Injection"]
            JWTAuth["JWT().JWTAuthMiddleware"]
            APIResponse["HandleApiResponse"]
        end
        
        subgraph "Route Groups"
            RootRoutes["/"]
            APIRoutes["/api/*"]
            RoundcubeProxy["/roundcube/*"]
            ACMEProxy["/.well-known/acme-challenge/*"]
            RspamdProxy["/rspamd/*"]
            TrackerRoute["/pmta/*"]
        end
        
        subgraph "Controller Layer"
            RBACCtrl["rbac.NewV1()"]
            DomainsCtrl["domains.NewV1()"]
            MailboxesCtrl["mail_boxes.NewV1()"]
            ContactCtrl["contact.NewV1()"]
            BatchMailCtrl["batch_mail.NewV1()"]
            TemplateCtrl["email_template.NewV1()"]
            RelayCtrl["relay.NewV1()"]
            SettingsCtrl["settings.NewV1()"]
        end
    end
    
    subgraph "TLS Configuration"
        CertLoader["tls.LoadX509KeyPair()"]
        SNIHandler["GetCertificate callback<br/>Per-domain cert loading"]
        CertCache["In-memory cert cache<br/>map[string]*tls.Certificate"]
    end
    
    Main --> DBInit
    Main --> RedisInit
    Main --> TimerStart
    Main --> DockerConnect
    Main --> RspamdInit
    Main --> ServerInstance
    
    ServerInstance --> IPWhitelist
    IPWhitelist --> RootRoutes
    IPWhitelist --> APIRoutes
    
    APIRoutes --> CORS
    CORS --> DockerClient
    DockerClient --> JWTAuth
    JWTAuth --> APIResponse
    APIResponse --> RBACCtrl
    APIResponse --> DomainsCtrl
    APIResponse --> MailboxesCtrl
    APIResponse --> ContactCtrl
    APIResponse --> BatchMailCtrl
    APIResponse --> TemplateCtrl
    APIResponse --> RelayCtrl
    APIResponse --> SettingsCtrl
    
    ServerInstance --> RoundcubeProxy
    ServerInstance --> ACMEProxy
    ServerInstance --> RspamdProxy
    ServerInstance --> TrackerRoute
    
    ServerInstance --> CertLoader
    CertLoader --> SNIHandler
    SNIHandler --> CertCache
```

**Server Initialization Flow**

The server initialization follows a specific sequence defined in `cmd.Main.Func`:

1. **Database Connection** - PostgreSQL connection established via `database_initialization.InitDatabase()`
2. **Redis Connection** - Redis client initialized via `redis_initialization.InitRedis()`
3. **SafePath Extraction** - Security entry point loaded from environment (`SafePath`)
4. **Timer Services** - Background timers started via `timers.Start(ctx)`
5. **Docker Client** - Docker API client connected for container management
6. **Rspamd Integration** - Worker controller initialized for spam filtering
7. **HTTP Server** - GoFrame server instance created with middleware and routes

**Sources:** [core/internal/cmd/cmd.go:52-469](), [core/main.go:1-15]()

## Request Processing Flow & Middleware

All HTTP requests pass through a layered middleware stack before reaching controller handlers.

```mermaid
sequenceDiagram
    participant Client
    participant IPWhitelist as "IPWhitelist<br/>middleware"
    participant SafePath as "SafePath<br/>HookBeforeServe"
    participant JWT as "JWTAuthMiddleware<br/>rbac2.JWT()"
    participant APIResponse as "HandleApiResponse"
    participant Controller as "Controller<br/>Handler"
    participant Service as "Service Layer"
    participant DB as "PostgreSQL"
    participant Redis as "Redis Cache"
    
    Client->>IPWhitelist: HTTP Request
    
    alt IP Whitelist Enabled
        IPWhitelist->>IPWhitelist: Check bm_console_ip_whitelist
        alt IP Not Whitelisted
            IPWhitelist-->>Client: 403 Forbidden
        end
    end
    
    IPWhitelist->>SafePath: Pass through
    
    alt SafePath Required
        SafePath->>SafePath: Check session.safe_path_pass
        alt Not Visited SafePath
            alt Is API Request
                SafePath->>SafePath: Check API Token in JWT
                alt Not API Token
                    SafePath-->>Client: 404 Not Found
                end
            else Static Request
                SafePath-->>Client: 404 Not Found
            end
        end
    end
    
    SafePath->>JWT: Authorized request
    
    JWT->>JWT: Extract Authorization header
    JWT->>JWT: ParseToken(tokenString)
    
    alt Token Invalid
        JWT-->>Client: 401 Unauthorized
    end
    
    JWT->>Redis: Check JWT blacklist
    
    alt Token Blacklisted
        JWT-->>Client: 401 Unauthorized
    end
    
    JWT->>Redis: Get cached roles<br/>ACCOUNT_ROLES_{accountId}
    
    alt Roles Not Cached
        JWT->>DB: Query account_roles
        DB-->>JWT: Role list
        JWT->>Redis: Cache roles (20s TTL)
    end
    
    JWT->>JWT: Set context vars:<br/>accountId, username, roles
    JWT->>Controller: Pass to handler
    
    Controller->>Service: Business logic
    Service->>DB: Database operations
    DB-->>Service: Query results
    Service-->>Controller: Response data
    
    Controller->>APIResponse: Return response
    APIResponse->>APIResponse: Format StandardRes
    APIResponse-->>Client: JSON Response
```

**Middleware Configuration**

The middleware stack is applied differently for route groups:

| Route Pattern | Middleware Applied |
|--------------|-------------------|
| `/*` (all routes) | `IPWhitelist` → `SafePath` (via HookBeforeServe) |
| `/api/*` | `CORS` → `DockerClient` → `JWTAuthMiddleware` → `HandleApiResponse` |
| `/roundcube/*` | `PHPFpmHandler` (direct proxy to PHP-FPM) |
| `/.well-known/acme-challenge/*` | `ACMEChallengeProxy` (HTTP reverse proxy) |
| `/rspamd/*` | `RspamdProxy` (authenticated reverse proxy) |

**Excluded URIs from SafePath Check:**

The following endpoints bypass SafePath security for public access:

```
/api/unsubscribe, /api/unsubscribe_new, /api/batch_mail/api/send,
/api/batch_mail/api/batch_send, /api/subscribe/confirm, /api/subscribe/submit,
/api/languages/get, /api/login, /api/refresh-token
```

**Sources:** [core/internal/cmd/cmd.go:134-266](), [core/internal/service/rbac/jwt.go:188-261]()

## Authentication & Session Management

BillionMail implements JWT-based authentication with refresh token support and session-based SafePath security.

```mermaid
graph TB
    subgraph "Authentication Flow"
        LoginReq["POST /api/login<br/>username, password, validateCode"]
        
        RetryCheck{{"Login Retries<br/>< 5?"}}
        CaptchaCheck{{"CAPTCHA<br/>Required?"}}
        CredCheck["service.Account()<br/>.Login(ctx, username, password)"]
        RolesFetch["GetAccountRoles(ctx, accountId)"]
        TokenGen["JWT().GenerateToken()<br/>AccessToken (24h)<br/>RefreshToken (7d)"]
        
        LoginReq --> RetryCheck
        RetryCheck -->|Yes| CaptchaCheck
        RetryCheck -->|No| BlockedResp["429 Too Many Requests<br/>300s block"]
        
        CaptchaCheck -->|Required| ValidateCaptcha["VerifyCaptcha(id, code)"]
        CaptchaCheck -->|Not Required| CredCheck
        ValidateCaptcha -->|Valid| CredCheck
        ValidateCaptcha -->|Invalid| ErrorResp["400 Invalid Code"]
        
        CredCheck -->|Success| RolesFetch
        CredCheck -->|Failed| IncrRetry["Increment USER_LOGIN_RETRIES"]
        
        RolesFetch --> TokenGen
        TokenGen --> SuccessResp["200 OK<br/>token, refreshToken, TTL"]
    end
    
    subgraph "JWT Token Structure"
        Claims["JWTCustomClaims"]
        
        AccountData["accountId: int64<br/>username: string<br/>roles: []string<br/>apiToken: bool"]
        
        RegisteredClaims["expiresAt: time<br/>issuedAt: time<br/>issuer: 'billion-mail'<br/>subject: 'access_token'<br/>id: guid"]
        
        Claims --> AccountData
        Claims --> RegisteredClaims
    end
    
    subgraph "Token Validation"
        ParseToken["ParseToken(tokenString)"]
        CheckBlacklist["IsTokenBlacklisted(claims)"]
        CheckExpiry["Check claims.ExpiresAt"]
        
        ParseToken --> CheckBlacklist
        CheckBlacklist --> CheckExpiry
        CheckExpiry -->|Valid| CacheRoles["Cache ACCOUNT_ROLES_{id}<br/>Redis 20s TTL"]
    end
    
    subgraph "Token Revocation"
        Logout["POST /api/logout"]
        InvalidateToken["InvalidateToken(claims)"]
        RedisBlacklist["Redis SET<br/>JWT_BLACK_LIST:{id}<br/>TTL = token expiry"]
        SessionDestroy["Session.RemoveAll()"]
        
        Logout --> InvalidateToken
        InvalidateToken --> RedisBlacklist
        InvalidateToken --> SessionDestroy
    end
```

**JWT Configuration**

| Parameter | Value | Source |
|-----------|-------|--------|
| Secret Key | `DBPASS + REDISPASS` | Environment variables |
| Signing Method | HS256 | `jwt.SigningMethodHS256` |
| Access Token TTL | 24 hours (86400s) | `jwt.accessExpiry` config |
| Refresh Token TTL | 7 days (604800s) | `jwt.refreshExpiry` config |
| Issuer | `billion-mail` | `consts.DEFAULT_SERVER_NAME` |

**Token Types:**

1. **Access Token** - Short-lived, used for API requests, subject: `access_token`
2. **Refresh Token** - Long-lived, used to obtain new access tokens, subject: `refresh_token`
3. **API Token** - No expiration, used for external API integrations, `apiToken: true`, subject: `api_token`

**Session Security:**

The SafePath mechanism provides an additional security layer:
- Requires visiting a secret URL path (e.g., `/billion`) before accessing admin features
- Session variable `safe_path_pass` set to `true` after visiting SafePath
- Can be bypassed by API tokens (where `claims.ApiToken == true`)

**Sources:** [core/internal/service/rbac/jwt.go:1-262](), [core/internal/controller/rbac/rbac_v1_auth.go:1-266](), [core/api/rbac/v1/auth.go:1-99]()

## Database Schema & Data Models

BillionMail uses PostgreSQL 17.4 as its primary database. The schema is organized into several logical domains.

```mermaid
erDiagram
    domain ||--o{ mailbox : "contains"
    domain ||--o{ alias : "has"
    domain ||--o| bm_multi_ip_domain : "may have"
    
    domain {
        varchar domain PK
        varchar a_record
        int mailboxes
        bigint mailbox_quota
        bigint quota
        int rate_limit
        bigint create_time
        int active
    }
    
    mailbox {
        varchar username PK
        varchar password
        varchar password_encode
        varchar full_name
        int is_admin
        varchar maildir
        bigint quota
        varchar local_part
        varchar domain FK
        bigint create_time
        bigint update_time
        int active
    }
    
    alias {
        varchar address PK
        text goto
        varchar domain FK
        bigint create_time
        int active
    }
    
    bm_multi_ip_domain {
        serial id PK
        varchar domain FK
        varchar outbound_ip
        varchar network_name
        varchar subnet
        varchar gateway
        varchar postfix_ip
        text docker_commands
        boolean is_applied
    }
    
    bm_contact_groups ||--o{ bm_contacts : "contains"
    bm_contact_groups ||--o{ bm_tags : "has"
    bm_contacts }o--o{ bm_contact_tags : "tagged"
    bm_tags }o--o{ bm_contact_tags : "applied to"
    
    bm_contact_groups {
        serial id PK
        varchar name
        int double_opt_in
        text description
        bigint create_time
        bigint update_time
    }
    
    bm_contacts {
        serial id PK
        int group_id FK
        varchar email
        varchar first_name
        varchar last_name
        int status
        bigint subscribed_at
        bigint unsubscribed_at
    }
    
    bm_tags {
        serial id PK
        int group_id FK
        varchar name
        varchar color
    }
    
    bm_contact_tags {
        serial id PK
        int contact_id FK
        int tag_id FK
    }
    
    email_templates ||--o{ email_tasks : "used in"
    bm_contact_groups ||--o{ email_tasks : "targeted by"
    email_tasks ||--o{ recipient_info : "generates"
    
    email_templates {
        serial id PK
        varchar name
        text subject
        text html_body
        text text_body
        varchar from_name
        varchar from_email
        varchar reply_to
        bigint create_time
        bigint update_time
    }
    
    email_tasks {
        serial id PK
        varchar name
        int template_id FK
        text group_ids
        text tag_filter
        varchar status
        bigint scheduled_at
        bigint started_at
        bigint completed_at
        int total_recipients
        int sent_count
        int failed_count
        int opened_count
        int clicked_count
    }
    
    recipient_info {
        serial id PK
        int task_id FK
        int contact_id
        varchar email
        varchar status
        bigint sent_at
        text error_message
    }
    
    mailstat_send_mails ||--o{ mailstat_opened : "tracked"
    mailstat_send_mails ||--o{ mailstat_clicked : "tracked"
    mailstat_send_mails ||--o{ mailstat_message_ids : "identifies"
    
    mailstat_send_mails {
        serial id PK
        varchar message_id
        varchar from_email
        varchar to_email
        varchar subject
        varchar status
        bigint send_time
        bigint date
        int task_id
    }
    
    mailstat_opened {
        serial id PK
        varchar message_id FK
        varchar ip_address
        varchar user_agent
        bigint opened_at
    }
    
    mailstat_clicked {
        serial id PK
        varchar message_id FK
        varchar url
        varchar ip_address
        varchar user_agent
        bigint clicked_at
    }
    
    bm_relay_config ||--o{ bm_relay_domain_mapping : "used by"
    bm_relay_domain_mapping ||--o| bm_domain_smtp_transport : "generates"
    
    bm_relay_config {
        serial id PK
        varchar name
        varchar host
        int port
        varchar username
        varchar password
        int use_tls
        bigint create_time
    }
    
    bm_relay_domain_mapping {
        serial id PK
        varchar sender_domain
        int relay_id FK
    }
    
    bm_domain_smtp_transport {
        varchar sender_domain PK
        varchar relay_host
        text config
    }
    
    Account ||--o{ account_roles : "has"
    Roles ||--o{ account_roles : "assigned to"
    
    Account {
        serial account_id PK
        varchar username
        varchar password
        varchar email
        int status
        varchar language
        bigint create_time
        bigint update_time
    }
    
    Roles {
        serial role_id PK
        varchar role_name
        varchar description
    }
    
    account_roles {
        int account_id FK
        int role_id FK
    }
```

**Key Tables by Subsystem:**

| Subsystem | Primary Tables | Purpose |
|-----------|---------------|---------|
| Domain Management | `domain`, `mailbox`, `alias` | Mail domain and mailbox configuration |
| Contact Management | `bm_contact_groups`, `bm_contacts`, `bm_tags`, `bm_contact_tags` | Subscriber lists and segmentation |
| Campaign Management | `email_templates`, `email_tasks`, `recipient_info` | Email campaign execution |
| Mail Statistics | `mailstat_send_mails`, `mailstat_opened`, `mailstat_clicked`, `mailstat_message_ids` | Delivery and engagement tracking |
| Relay Configuration | `bm_relay_config`, `bm_relay_domain_mapping`, `bm_domain_smtp_transport` | External SMTP relay routing |
| Multi-IP | `bm_multi_ip_domain` | Dedicated IP address per domain |
| RBAC | `Account`, `Roles`, `account_roles` | User authentication and authorization |
| Configuration | `bm_options`, `letsencrypts` | System settings and SSL certificates |

**Sources:** [docker-compose.yml:4-22]() (PostgreSQL container), database schema inferred from service layer references

## Service Communication Patterns

The core application orchestrates communication between all containerized services through well-defined interfaces.

```mermaid
graph TB
    subgraph "Core Application Services"
        DomainsService["DomainsService<br/>internal/service/domains"]
        BatchMailService["BatchMailService<br/>internal/service/batch_mail"]
        RelayService["RelayService<br/>internal/service/relay"]
        MaillogService["MaillogStatService<br/>internal/service/maillog_stat"]
        SSLService["SSLService<br/>internal/service/ssl"]
        DockerService["DockerAPI<br/>internal/service/dockerapi"]
    end
    
    subgraph "PostgreSQL Interactions"
        DomainsService -->|"INSERT domain, mailbox"| PgDomain["domain table"]
        DomainsService -->|"SELECT virtual_domains"| PgQuery["SQL query maps"]
        BatchMailService -->|"INSERT email_tasks"| PgTasks["email_tasks table"]
        BatchMailService -->|"SELECT contacts + tags"| PgContacts["bm_contacts, bm_tags"]
        MaillogService -->|"INSERT mailstat_*"| PgStats["mailstat tables"]
        RelayService -->|"UPDATE bm_relay_config"| PgRelay["relay config tables"]
    end
    
    subgraph "Redis Interactions"
        JWTService["JWTService"] -->|"SET JWT_BLACK_LIST:{id}"| RedisBlacklist["JWT Blacklist"]
        JWTService -->|"GET ACCOUNT_ROLES_{id}"| RedisCache["Roles Cache"]
        RateLimiter["Rate Limiter"] -->|"INCR rate:{ip}"| RedisRate["Rate Limiting"]
        SessionMgr["Session Manager"] -->|"Session Data"| RedisSession["Session Storage"]
    end
    
    subgraph "Docker API Operations"
        DockerService -->|"GET /containers"| DockerDaemon["Docker Socket<br/>/var/run/docker.sock"]
        DockerService -->|"POST /containers/{id}/restart"| DockerDaemon
        DockerService -->|"POST /containers/{id}/exec"| DockerDaemon
        
        SSLService -->|"Restart postfix-billionmail"| DockerService
        SSLService -->|"Restart dovecot-billionmail"| DockerService
        DomainsService -->|"Update docker-compose.yml"| DockerService
    end
    
    subgraph "Postfix Integration"
        DomainsService -->|"Write main.cf"| PostfixMainCf["conf/postfix/main.cf"]
        DomainsService -->|"Write master.cf"| PostfixMasterCf["conf/postfix/master.cf"]
        RelayService -->|"Generate transport map"| TransportMap["bm_domain_smtp_transport"]
        BatchMailService -->|"Submit via SMTP"| PostfixSMTP["Postfix SMTP<br/>port 25/587"]
        MaillogService -->|"Tail mail.log"| PostfixLog["logs/postfix/mail.log"]
    end
    
    subgraph "Dovecot Integration"
        DomainsService -->|"Write SQL config"| DovecotSQL["conf/dovecot/conf.d/<br/>dovecot-sql.conf.ext"]
        SSLService -->|"Copy certificates"| DovecotSSL["ssl/{domain}/<br/>fullchain.pem, privkey.pem"]
    end
    
    subgraph "Rspamd Integration"
        DomainsService -->|"Generate DKIM keys"| RspamdDKIM["rspamd-data/dkim/{domain}/"]
        DomainsService -->|"Update dkim_signing.conf"| RspamdConfig["conf/rspamd/local.d/<br/>dkim_signing.conf"]
        RspamdService["RspamdService"] -->|"HTTP API: /symbols"| RspamdWorker["Rspamd Worker<br/>rspamd:11334"]
        BatchMailService -->|"Milter protocol"| RspamdMilter["Rspamd Milter<br/>rspamd:11332"]
    end
    
    subgraph "PHP-FPM / RoundCube"
        PHPFPMHandler["PHPFpmHandler"] -->|"FastCGI Protocol"| PHPFPMSocket["php-sock/<br/>php-fpm.sock"]
        PHPFPMSocket -->|"Execute PHP"| RoundCubeApp["RoundCube Webmail"]
        RoundCubeApp -->|"IMAP: 143"| DovecotIMAP["Dovecot IMAP"]
        RoundCubeApp -->|"SMTP: 25"| PostfixSMTP
    end
```

**Service Interface Patterns:**

1. **Database Access** - Direct SQL via GoFrame ORM (`g.DB()`, `g.Model()`)
2. **Redis Operations** - Direct Redis client via GoFrame (`g.Redis()`)
3. **Docker Control** - REST API via Docker SDK for Go (`client.Client`)
4. **Postfix Configuration** - File writes + container restart
5. **Rspamd Control** - HTTP REST API + file-based DKIM configuration
6. **PHP-FPM** - FastCGI protocol over Unix socket

**Configuration File Management:**

The core application maintains responsibility for writing configuration files to shared volumes:

| Service | Configuration Files | Update Method |
|---------|-------------------|---------------|
| Postfix | `conf/postfix/main.cf`, `master.cf`, `sql/*.cf` | File write → container restart |
| Dovecot | `conf/dovecot/conf.d/*.conf` | File write → container restart |
| Rspamd | `conf/rspamd/local.d/dkim_signing.conf` | File write → container restart |
| Docker | `docker-compose.yml` (multi-IP networks) | File write → manual `docker compose up` |

**Sources:** [core/internal/service/dockerapi/dockerapi.go:1-366](), [core/internal/cmd/cmd.go:94-101](), [core/internal/service/phpfpm/phpfpm.go:1-115]()

## Background Services & Timer Orchestration

BillionMail runs multiple background services coordinated by a timer orchestration system.

```mermaid
graph TB
    subgraph "Timer Orchestration"
        TimerStart["timers.Start(ctx)<br/>Called during server init"]
        
        ProcessTasks["ProcessEmailTasks<br/>Every 5 seconds"]
        MaillogAnalyze["AnalyzeMailLog<br/>Continuous tail -f"]
        StatsAggregate["AggregateStatistics<br/>Every 1 minute"]
        SSLRenewal["RenewSSLCertificates<br/>Every 24 hours"]
        LogCompress["CompressLogs<br/>Every 24 hours"]
        QuotaCheck["CheckMailboxQuota<br/>Every 60 minutes"]
        ConfigFix["FixBrokenConfigs<br/>Every 60 minutes"]
    end
    
    subgraph "Email Task Execution"
        ProcessTasks -->|"SELECT email_tasks<br/>WHERE status='pending'"| TasksDB["email_tasks table"]
        TasksDB -->|"For each task"| TaskExecutor["TaskExecutor<br/>Per-task goroutine"]
        
        TaskExecutor -->|"Resolve recipients"| ContactResolver["ContactResolver<br/>Tag AND/OR/NOT logic"]
        ContactResolver -->|"Query contacts + tags"| ContactsDB["bm_contacts<br/>bm_contact_tags"]
        
        ContactsDB -->|"Recipient list"| BatchProcessor["Batch Processor<br/>50 recipients/batch"]
        BatchProcessor -->|"ants.Pool"| WorkerPool["Worker Pool<br/>Parallel sending"]
        
        WorkerPool -->|"Apply spintax"| ContentPersonalize["Content Personalization"]
        ContentPersonalize -->|"Rate limiting"| RateLimiter["Rate Limiter"]
        RateLimiter -->|"SMTP send"| PostfixSubmit["Postfix Submission"]
        
        PostfixSubmit -->|"Update status"| RecipientInfo["recipient_info table"]
    end
    
    subgraph "Mail Log Analysis"
        MaillogAnalyze -->|"tail -F mail.log"| MailLog["logs/postfix/mail.log"]
        MailLog -->|"Parse log lines"| LogParser["Log Parser<br/>Regex patterns"]
        
        LogParser -->|"Extract events"| EventClassifier{{"Event Type"}}
        
        EventClassifier -->|"status=sent"| SentEvent["mailstat_send_mails<br/>INSERT sent record"]
        EventClassifier -->|"status=deferred"| DeferredEvent["mailstat_deferred_mails<br/>INSERT retry record"]
        EventClassifier -->|"status=bounced"| BouncedEvent["mailstat_send_mails<br/>UPDATE status=bounced"]
        EventClassifier -->|"removed"| RemovedEvent["mailstat_send_mails<br/>UPDATE delivered=true"]
        
        SentEvent -->|"Update task stats"| TaskStats["email_tasks<br/>sent_count++"]
        BouncedEvent -->|"Update task stats"| TaskFailed["email_tasks<br/>failed_count++"]
    end
    
    subgraph "Statistics Aggregation"
        StatsAggregate -->|"GROUP BY domain, date"| RawStats["mailstat_send_mails"]
        RawStats -->|"Calculate metrics"| Metrics["sent, delivered, bounced,<br/>opened, clicked rates"]
        Metrics -->|"Update summary"| StatsSummary["Aggregated stats<br/>per domain/task"]
    end
    
    subgraph "SSL Certificate Management"
        SSLRenewal -->|"SELECT * FROM letsencrypts<br/>WHERE expiry < 30 days"| CertDB["letsencrypts table"]
        CertDB -->|"For each domain"| ACMEClient["ACME Client<br/>lego/v4"]
        
        ACMEClient -->|"HTTP-01 challenge"| ACMEServer["Let's Encrypt"]
        ACMEServer -->|"Issue cert"| WriteCert["Write to ssl/{domain}/"]
        WriteCert -->|"Update SNI maps"| SNIConfig["Postfix/Dovecot SNI config"]
        SNIConfig -->|"Restart services"| RestartMail["Restart postfix, dovecot"]
    end
    
    subgraph "Maintenance Tasks"
        LogCompress -->|"Find *.log > 7 days"| FindLogs["logs/*/*.log"]
        FindLogs -->|"gzip compress"| CompressLogs["*.log.gz"]
        
        QuotaCheck -->|"Calculate maildir size"| MaildirSize["vmail-data/{domain}/{user}/"]
        MaildirSize -->|"Compare to quota"| QuotaCompare{{"Over quota?"}}
        QuotaCompare -->|"Yes"| QuotaAlert["Log warning"]
        
        ConfigFix -->|"Validate configs"| CheckConfigs["main.cf, dovecot.conf"]
        CheckConfigs -->|"Fix if broken"| RepairConfigs["Restore from template"]
    end
```

**Timer Schedule:**

| Task | Interval | Implementation |
|------|----------|---------------|
| `ProcessEmailTasks` | 5 seconds | `time.NewTicker(5 * time.Second)` |
| `AnalyzeMailLog` | Continuous | `exec.Command("tail", "-F", "mail.log")` with scanner |
| `AggregateStatistics` | 1 minute | `time.NewTicker(1 * time.Minute)` |
| `RenewSSLCertificates` | 24 hours | `time.NewTicker(24 * time.Hour)` |
| `CompressLogs` | 24 hours | `time.NewTicker(24 * time.Hour)` |
| `CheckMailboxQuota` | 60 minutes | `time.NewTicker(60 * time.Minute)` |
| `FixBrokenConfigs` | 60 minutes | `time.NewTicker(60 * time.Minute)` |

**Worker Pool Configuration:**

The email sending pipeline uses `panjf2000/ants` for goroutine pool management:
- Pool size: Configurable (default based on CPU cores)
- Task distribution: Round-robin across available workers
- Panic recovery: Built-in panic handler prevents worker crashes
- Graceful shutdown: Wait for all tasks to complete before exit

**Sources:** [core/internal/cmd/cmd.go:86-91]() (timer initialization), background service pattern inferred from architecture overview

## Configuration Management

System configuration is managed through environment variables, database-backed key-value store, and file-based configurations.

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env File<br/>Root directory"]
        EnvVars["Environment Variables<br/>Docker container ENV"]
        OptionsTable["bm_options Table<br/>PostgreSQL"]
        ConfigFiles["conf/* Files<br/>Shared volumes"]
    end
    
    subgraph "Environment Variables"
        EnvFile -->|"Loaded by Docker Compose"| CoreVars["Core Configuration"]
        
        CoreVars --> DBCreds["DBNAME, DBUSER, DBPASS"]
        CoreVars --> RedisCreds["REDISPASS"]
        CoreVars --> ServerConfig["BILLIONMAIL_HOSTNAME<br/>HTTP_PORT, HTTPS_PORT<br/>TZ"]
        CoreVars --> MailPorts["SMTP_PORT, SMTPS_PORT<br/>IMAP_PORT, IMAPS_PORT"]
        CoreVars --> Security["SafePath<br/>ADMIN_USERNAME<br/>ADMIN_PASSWORD"]
        CoreVars --> Network["IPV4_NETWORK<br/>RETENTION_DAYS"]
    end
    
    subgraph "Runtime Configuration Access"
        PublicDockerEnv["public.DockerEnv(key)<br/>Reads from ../.env"]
        OptionsMgr["OptionsMgrInstance<br/>.GetOption(ctx, key, &value)"]
        ConfigYaml["g.Cfg().MustGet(ctx, path)"]
        
        PublicDockerEnv -->|"Returns string"| EnvValue["Environment value"]
        OptionsMgr -->|"Unmarshals to type"| DBValue["Database value"]
        ConfigYaml -->|"Returns gvar.Var"| YamlValue["Config value"]
    end
    
    subgraph "Database Configuration - bm_options"
        OptionsTable -->|"Key-value pairs"| OptionKeys["Configuration Keys"]
        
        OptionKeys --> CurrentLang["CurrentLanguage"]
        OptionKeys --> APIDoc["API_DOC_ENABLED"]
        OptionKeys --> RspamdPass["rspamd_worker_controller_password"]
        OptionKeys --> CustomSettings["Custom application settings"]
    end
    
    subgraph "File-Based Configuration"
        ConfigFiles --> PostfixConf["postfix/main.cf<br/>postfix/master.cf"]
        ConfigFiles --> DovecotConf["dovecot/dovecot.conf<br/>dovecot/conf.d/*"]
        ConfigFiles --> RspamdConf["rspamd/rspamd.conf<br/>rspamd/local.d/*"]
        ConfigFiles --> CoreConfig["core/config/config.yaml"]
        
        CoreConfig -->|"Parsed by GoFrame"| ServerSettings["server:<br/>  address, httpsPort<br/>  readTimeout, etc."]
        CoreConfig -->|"Session config"| SessionSettings["session:<br/>  maxAge, idName<br/>  cookieOutput"]
        CoreConfig -->|"Logger config"| LoggerSettings["logger:<br/>  path, level<br/>  rotateSize"]
    end
    
    subgraph "Configuration Hierarchy"
        Priority1["1. Environment Variables<br/>(Highest priority)"]
        Priority2["2. bm_options Database<br/>(Runtime overrides)"]
        Priority3["3. config.yaml<br/>(Application defaults)"]
        Priority4["4. Code constants<br/>(Hardcoded fallbacks)"]
        
        Priority1 --> Priority2
        Priority2 --> Priority3
        Priority3 --> Priority4
    end
```

**Configuration Constants:**

| Constant | Value | Source File |
|----------|-------|-------------|
| `DEFAULT_SERVER_NAME` | `"billion-mail"` | [core/internal/consts/consts.go:4]() |
| `PHP_FPM_SOCK_PATH` | `"../php-sock/php-fpm.sock"` | [core/internal/consts/consts.go:6]() |
| `ROUNDCUBE_ROOT_PATH` | `"../webmail-data"` | [core/internal/consts/consts.go:7]() |
| `SSL_PATH` | `"/etc/ssl/mail"` | [core/internal/consts/consts.go:19]() |
| `POSTFIX_MAIN_CONF` | `"../conf/postfix/main.cf"` | [core/internal/consts/consts.go:14]() |
| `JWT_BLACK_LIST_KEY_PREFIX` | `"JWT_BLACK_LIST:"` | [core/internal/consts/consts.go:11]() |

**Environment Variable Defaults:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `IPV4_NETWORK` | `172.66.1` | Docker network subnet |
| `RETENTION_DAYS` | `7` | Log retention period |
| `HTTP_PORT` | `80` | HTTP listen port |
| `HTTPS_PORT` | `443` | HTTPS listen port |
| `SMTP_PORT` | `25` | SMTP port |
| `REDIS_PORT` | `127.0.0.1:26379` | Redis bind address |
| `SQL_PORT` | `127.0.0.1:25432` | PostgreSQL bind address |

**GoFrame Server Configuration (config.yaml):**

The core application server reads configuration from [core/manifest/config/config.yaml:1-79]():

- **Server:** Port bindings, timeout values, TLS settings
- **Session:** Cookie configuration, max age, storage backend
- **Logger:** Log file paths, rotation, compression
- **Cookie:** Security settings (httpOnly, secure, sameSite)

**Sources:** [env_init:1-52](), [core/internal/consts/consts.go:1-41](), [core/manifest/config/config.yaml:1-79](), [core/internal/service/public/common.go:1-1477]() (DockerEnv function)

## Deployment & Update Mechanism

BillionMail supports automated git-based updates while preserving local configurations and data.

```mermaid
graph TB
    subgraph "Initial Installation"
        InstallScript["install.sh<br/>Root script"]
        
        CheckSystem["System Checks:<br/>- Architecture (x86_64/aarch64)<br/>- Ports availability<br/>- Docker installation"]
        
        InstallDocker["Install Docker<br/>(if needed)"]
        
        GenerateEnv["Generate .env:<br/>- Random DBPASS<br/>- Random REDISPASS<br/>- Random SafePath<br/>- Random admin creds"]
        
        PullImages["docker-compose pull<br/>Download all images"]
        
        StartServices["docker-compose up -d<br/>Start all containers"]
        
        InitDatabase["Initialize Database:<br/>- Create schema<br/>- Insert default data<br/>- Create admin account"]
        
        GenDKIM["Generate DKIM keys<br/>for default domain"]
        
        ConfigureFirewall["Configure Firewall:<br/>- ufw (Debian/Ubuntu)<br/>- firewalld (CentOS/RHEL)"]
        
        DisplayInfo["Display Access Info:<br/>- Web URL<br/>- Admin credentials<br/>- DNS records needed"]
        
        InstallScript --> CheckSystem
        CheckSystem --> InstallDocker
        InstallDocker --> GenerateEnv
        GenerateEnv --> PullImages
        PullImages --> StartServices
        StartServices --> InitDatabase
        InitDatabase --> GenDKIM
        GenDKIM --> ConfigureFirewall
        ConfigureFirewall --> DisplayInfo
    end
    
    subgraph "Update Process"
        UpdateScript["update.sh<br/>Git-based updates"]
        
        CheckUpdateScript["Check update.sh MD5<br/>Self-update if changed"]
        
        CommitLocal["git add -u<br/>git commit -am 'Before update'"]
        
        FetchRemote["git fetch origin"]
        
        MergeStrategy{{"Merge Strategy"}}
        
        MergeTheirs["git merge -Xtheirs<br/>(Default: Remote wins)"]
        MergeOurs["git merge -Xours<br/>(--ours flag: Local wins)"]
        
        HandleConflicts["Handle Conflicts:<br/>- Auto-remove UD/DU files<br/>- Force checkout"]
        
        StopContainers["docker-compose down"]
        
        PullNewImages["docker-compose pull<br/>Get updated images"]
        
        StartUpdated["docker-compose up -d<br/>Restart with new versions"]
        
        UpdateEnv["Update .env:<br/>- Add new variables<br/>- Preserve existing values"]
        
        UpdateScript --> CheckUpdateScript
        CheckUpdateScript --> CommitLocal
        CommitLocal --> FetchRemote
        FetchRemote --> MergeStrategy
        MergeStrategy -->|"Default"| MergeTheirs
        MergeStrategy -->|"--ours"| MergeOurs
        MergeTheirs --> HandleConflicts
        MergeOurs --> HandleConflicts
        HandleConflicts --> StopContainers
        StopContainers --> PullNewImages
        PullNewImages --> StartUpdated
        StartUpdated --> UpdateEnv
    end
    
    subgraph "Management Script - bm.sh"
        BMScript["bm.sh<br/>System management"]
        
        DomainOps["Domain Operations:<br/>- add-domain<br/>- del-domain<br/>- show-record"]
        
        EmailOps["Email Operations:<br/>- add-email<br/>- del-email"]
        
        ServiceOps["Service Operations:<br/>- restart [service]<br/>- logs [service]<br/>- status"]
        
        ConfigOps["Configuration:<br/>- modify-https-port<br/>- modify-tz<br/>- modify-safepath"]
        
        UpdateOp["Update:<br/>- update<br/>- default (restore defaults)"]
        
        BMScript --> DomainOps
        BMScript --> EmailOps
        BMScript --> ServiceOps
        BMScript --> ConfigOps
        BMScript --> UpdateOp
    end
    
    subgraph "Data Persistence"
        Volumes["Docker Volumes:<br/>- postgresql-data/<br/>- vmail-data/<br/>- redis-data/<br/>- ssl/"]
        
        BackupStrategy["Backup Strategy:<br/>NOT AUTOMATIC<br/>Manual backup required"]
        
        Volumes -.->|"Survives updates"| UpdatedContainers["Updated Containers"]
    end
```

**Installation Command Examples:**

```bash
# Full installation with custom domain
bash install.sh --domain mail.example.com --TZ America/New_York

# Installation with defaults (example.com, auto-detect timezone)
bash install.sh
```

**Update Command Examples:**

```bash
# Standard update (remote changes win)
bash update.sh

# Update preserving local changes
bash update.sh --ours
```

**Management Command Examples:**

```bash
# Add domain
bm add-domain example.com

# Show DNS records for domain
bm show-record example.com

# Add email account
bm add-email user@example.com

# Restart specific service
bm restart postfix

# View logs
bm logs postfix

# Update system
bm update
```

**Update Safety Mechanisms:**

1. **Self-Update Check:** `update.sh` compares its own MD5 before proceeding
2. **Local Commit:** All local changes are committed before merge
3. **Conflict Resolution:** Automatic handling of file conflicts (UD/DU patterns)
4. **Downtime Window:** Containers stopped only during image pull and restart
5. **Environment Migration:** New variables added to `.env` without overwriting existing

**File Preservation During Updates:**

The `.gitignore` file protects critical data from being tracked:

```
ssl/*, logs/*, vmail-data/*, postfix-data/*, rspamd-data/,
postgresql-data/*, redis-data/*, .env, billionmail.conf
```

**Sources:** [install.sh:1-1359](), [update.sh:1-319](), [bm.sh:1-1449](), [.gitignore:1-38]()

---

