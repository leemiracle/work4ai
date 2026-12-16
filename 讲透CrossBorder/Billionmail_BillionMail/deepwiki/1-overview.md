<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README-ja.md](README-ja.md)
- [README-tr.md](README-tr.md)
- [README-zh_CN.md](README-zh_CN.md)
- [README.md](README.md)
- [bm.sh](bm.sh)
- [conf/postfix/main.cf](conf/postfix/main.cf)
- [core/data/example_recipients.txt](core/data/example_recipients.txt)
- [core/go-build.sh](core/go-build.sh)
- [core/languages/all/tr.json](core/languages/all/tr.json)
- [core/languages/settings.json](core/languages/settings.json)
- [core/languages/tr/server.json](core/languages/tr/server.json)
- [core/manifest/config/config.yaml](core/manifest/config/config.yaml)
- [docker-compose.yml](docker-compose.yml)
- [env_init](env_init)
- [install.sh](install.sh)
- [ssl-self-signed/cert.pem](ssl-self-signed/cert.pem)
- [ssl-self-signed/key.pem](ssl-self-signed/key.pem)
- [update.sh](update.sh)

</details>



## Purpose and Scope

BillionMail is a **self-hosted email marketing and mail server platform** that enables organizations to send bulk email campaigns, manage contacts, and operate their own mail infrastructure. This documentation covers the complete system architecture, from the Docker-based deployment infrastructure to the application layer and mail services.

This overview provides a high-level understanding of the system's components, their relationships, and deployment model. For specific subsystems:
- Installation and deployment procedures → see [Getting Started](#2)
- Application internals and HTTP server → see [Core Application Server](#3.2)
- Email campaign processing → see [Email Campaigns](#4)
- Mail infrastructure configuration → see [Mail Server Infrastructure](#6)

**Sources:** [README.md:1-174](), [docker-compose.yml:1-223]()

---

## System Architecture

BillionMail consists of six containerized services orchestrated by Docker Compose, communicating over a private bridge network (`billionmail-network` at 172.66.1.0/24):

```mermaid
graph TB
    subgraph "Docker Compose Project: billionmail"
        Core["core-billionmail<br/>GoFrame HTTP Server<br/>Port 80/443<br/>IP: 172.66.1.2"]
        PostgreSQL["pgsql-billionmail<br/>PostgreSQL 17.4<br/>Port 5432<br/>IP: 172.66.1.3"]
        Redis["redis-billionmail<br/>Redis 7.4.2<br/>Port 6379<br/>IP: 172.66.1.4"]
        Postfix["postfix-billionmail<br/>MTA<br/>Ports 25/465/587<br/>IP: 172.66.1.100"]
        Dovecot["dovecot-billionmail<br/>IMAP/POP3<br/>Ports 143/993/110/995"]
        Rspamd["rspamd-billionmail<br/>Spam Filter<br/>Port 11332/11334"]
        Webmail["webmail-billionmail<br/>RoundCube<br/>PHP-FPM"]
    end
    
    Users[Users] -->|HTTPS| Core
    EmailClients[Email Clients] -->|SMTP/IMAP| Postfix
    EmailClients -->|IMAP/POP3| Dovecot
    
    Core --> PostgreSQL
    Core --> Redis
    Core --> Webmail
    Core -->|Docker API| Postfix
    Core -->|Docker API| Dovecot
    Core -->|Proxy| Rspamd
    
    Postfix --> Rspamd
    Postfix --> Dovecot
    Postfix --> PostgreSQL
    Dovecot --> PostgreSQL
    Dovecot --> Redis
    Rspamd --> Redis
    Webmail --> Dovecot
    Webmail --> Postfix
    Webmail --> PostgreSQL
```

**Container Service Definitions**

| Service | Image | Purpose | Key Ports |
|---------|-------|---------|-----------|
| `core-billionmail` | `billionmail/core:4.8.6` | HTTP API server, web UI, background workers | 80, 443 |
| `pgsql-billionmail` | `postgres:17.4-alpine` | Primary data store | 5432 |
| `redis-billionmail` | `redis:7.4.2-alpine` | Cache, sessions, rate limiting | 6379 |
| `postfix-billionmail` | `billionmail/postfix:1.6` | SMTP mail transfer agent | 25, 465, 587 |
| `dovecot-billionmail` | `billionmail/dovecot:1.6` | IMAP/POP3 mailbox access | 143, 993, 110, 995 |
| `rspamd-billionmail` | `billionmail/rspamd:1.2` | Spam filtering, DKIM signing | 11332, 11334 |
| `webmail-billionmail` | `roundcube/roundcubemail:1.6.11-fpm-alpine` | Webmail interface | (internal) |

**Sources:** [docker-compose.yml:3-223](), [env_init:1-52]()

---

## Core Application Layer

The `core-billionmail` container runs a GoFrame-based HTTP server that serves multiple functions:

```mermaid
graph LR
    subgraph "core-billionmail Container"
        HTTPServer["HTTP Server<br/>cmd.Main()"]
        
        subgraph "Middleware Stack"
            SafePath["SafePath<br/>(Hidden Entry)"]
            IPWhitelist["IP Whitelist<br/>bm_console_ip_whitelist"]
            JWTAuth["JWT Auth<br/>HS256"]
        end
        
        subgraph "Controllers"
            BatchMailCtrl["BatchMail<br/>controller.BatchMail"]
            DomainsCtrl["Domains<br/>controller.Domains"]
            RelayCtrl["Relay<br/>controller.Relay"]
            SystemCtrl["System<br/>controller.System"]
        end
        
        subgraph "Services"
            BatchMailSvc["service.BatchMail"]
            DomainsSvc["service.Domains"]
            RelaySvc["service.Relay"]
            MailSvc["service.MailService"]
        end
        
        subgraph "Background Workers"
            Timers["timers.Start()<br/>Orchestrator"]
            TaskExecutor["Task Execution"]
            MaillogAnalyzer["Maillog Analysis"]
            SSLRenewer["SSL Auto-Renewal"]
        end
        
        HTTPServer --> SafePath
        SafePath --> IPWhitelist
        IPWhitelist --> JWTAuth
        JWTAuth --> BatchMailCtrl
        JWTAuth --> DomainsCtrl
        JWTAuth --> RelayCtrl
        
        BatchMailCtrl --> BatchMailSvc
        DomainsCtrl --> DomainsSvc
        RelayCtrl --> RelaySvc
        BatchMailSvc --> MailSvc
        
        Timers --> TaskExecutor
        Timers --> MaillogAnalyzer
        Timers --> SSLRenewer
    end
    
    PostgreSQL[(PostgreSQL)]
    Redis[(Redis)]
    Docker[Docker Socket<br/>/var/run/docker.sock]
    
    Services --> PostgreSQL
    Services --> Redis
    Services --> Docker
```

The GoFrame application structure follows a standard MVC pattern with:
- **Entry Point**: Binary compiled from `main.go` in the core directory
- **Configuration**: YAML-based server config at `core/manifest/config/config.yaml`
- **HTTP Server**: Listens on ports 80 (HTTP) and 443 (HTTPS) as defined in server config
- **SafePath**: Hidden entry point path stored in `.env` file (default: random 8-char string)

**Key Configuration Values:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `server.address` | `:80` | HTTP listen port |
| `server.httpsPort` | `443` | HTTPS listen port |
| `server.serverAgent` | `nginx` | Server header (obfuscation) |
| `server.sessionIdName` | `billion_mail` | Session cookie name |
| `server.version` | `4.8.0` | Application version |

**Sources:** [core/manifest/config/config.yaml:1-79](), [docker-compose.yml:175-211]()

---

## Mail Infrastructure Components

### Postfix MTA Configuration

Postfix serves as the Mail Transfer Agent, configured for virtual domain hosting:

```mermaid
graph TB
    subgraph "Postfix Configuration"
        MainCF["main.cf<br/>Primary Config"]
        MasterCF["master.cf<br/>Service Definitions"]
        
        subgraph "SQL Lookups"
            VirtualDomains["pgsql_virtual_domains_maps.cf<br/>→ domain table"]
            VirtualAliases["pgsql_virtual_alias_maps.cf<br/>→ alias table"]
            VirtualMailboxes["pgsql_virtual_mailbox_maps.cf<br/>→ mailbox table"]
        end
        
        subgraph "TLS/SSL"
            CertFile["/etc/ssl/mail/cert.pem"]
            KeyFile["/etc/ssl/mail/key.pem"]
            SNIMap["vmail_ssl.map<br/>SNI Mappings"]
        end
        
        MainCF --> VirtualDomains
        MainCF --> VirtualAliases
        MainCF --> VirtualMailboxes
        MainCF --> CertFile
        MainCF --> KeyFile
        MainCF --> SNIMap
    end
    
    PostgreSQL[(PostgreSQL<br/>domain/alias/mailbox)]
    Dovecot[Dovecot<br/>LMTP: Port 26<br/>SASL: Port 10002]
    Rspamd[Rspamd<br/>Milter: Port 11332]
    
    VirtualDomains --> PostgreSQL
    VirtualAliases --> PostgreSQL
    VirtualMailboxes --> PostgreSQL
    MainCF -->|Delivery| Dovecot
    MainCF -->|Auth| Dovecot
    MainCF -->|Filtering| Rspamd
```

**Key Postfix Settings:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `virtual_transport` | `lmtp:inet:dovecot:26` | Deliver to Dovecot via LMTP |
| `smtpd_sasl_path` | `inet:dovecot:10002` | Auth via Dovecot SASL |
| `smtpd_milters` | `inet:rspamd:11332` | Spam filter integration |
| `message_size_limit` | `102400000` | Max message size (100MB) |
| `tls_server_sni_maps` | `hash:/etc/postfix/conf/vmail_ssl.map` | Multi-domain SSL |

**Sources:** [conf/postfix/main.cf:1-73](), [docker-compose.yml:106-141]()

### Dovecot IMAP/POP3

Dovecot provides mailbox access and authentication services:
- **Protocols**: IMAP (143/993), POP3 (110/995)
- **Storage**: Maildir format at `/var/vmail`
- **Auth Backend**: PostgreSQL (`mailbox` table)
- **Password Format**: MD5-CRYPT

### Rspamd Filtering

Rspamd handles:
- **DKIM Signing**: Per-domain keys stored at `/var/lib/rspamd/dkim/{domain}/`
- **Spam Detection**: Redis-backed learning
- **Milter Protocol**: Integration with Postfix on port 11332

**Sources:** [docker-compose.yml:43-104]()

---

## Data Model

BillionMail uses PostgreSQL for persistent storage with the following primary tables:

```mermaid
erDiagram
    domain ||--o{ mailbox : contains
    domain ||--o{ alias : contains
    domain ||--o{ bm_multi_ip_domain : "may have"
    
    bm_contact_groups ||--o{ bm_contacts : contains
    bm_contact_groups ||--o{ bm_tags : has
    bm_contacts ||--o{ bm_contact_tags : tagged
    bm_tags ||--o{ bm_contact_tags : applied
    
    email_templates ||--o{ email_tasks : used_by
    bm_contact_groups ||--o{ email_tasks : targets
    email_tasks ||--o{ recipient_info : generates
    
    bm_relay_config ||--o{ bm_relay_domain_mapping : maps
    bm_relay_domain_mapping ||--o{ bm_domain_smtp_transport : creates
    domain ||--o{ bm_domain_smtp_transport : routes
    
    mailstat_senders ||--|| mailstat_send_mails : aggregates
    mailstat_receive_mails ||--|| mailstat_send_mails : aggregates
    
    domain {
        string domain PK
        string a_record
        int mailboxes
        bigint quota
        int rate_limit
        bool active
    }
    
    mailbox {
        string username PK
        string password
        string password_encode
        string domain FK
        bigint quota
        bool active
    }
    
    email_tasks {
        int id PK
        string task_name
        int template_id FK
        string group_ids
        string status
        timestamp schedule_time
    }
    
    bm_contacts {
        int id PK
        int group_id FK
        string email
        string status
        timestamp create_time
    }
```

**Core Tables by Function:**

| Function | Tables |
|----------|--------|
| Mail Domains | `domain`, `mailbox`, `alias` |
| Contact Management | `bm_contact_groups`, `bm_contacts`, `bm_tags`, `bm_contact_tags` |
| Email Campaigns | `email_templates`, `email_tasks`, `recipient_info` |
| SMTP Relay | `bm_relay_config`, `bm_relay_domain_mapping`, `bm_domain_smtp_transport` |
| Statistics | `mailstat_senders`, `mailstat_receive_mails`, `mailstat_send_mails`, `mailstat_opened`, `mailstat_clicked` |
| Multi-IP | `bm_multi_ip_domain` |

**Sources:** [README.md:18-156](), diagram summary from system context

---

## Deployment Architecture

### Installation Process

BillionMail provides three installation methods, all resulting in the same Docker Compose deployment:

1. **Automated Script** (`install.sh`): Installs Docker if needed, generates `.env` file with random credentials, pulls images, starts services
2. **Manual Docker Compose**: User provides `.env` file, runs `docker compose up -d`
3. **aaPanel One-Click**: GUI-based installation through aaPanel control panel

```mermaid
graph TD
    Start[Installation Start] --> CheckArch{Architecture<br/>Check}
    CheckArch -->|x86_64/aarch64| CheckRoot{Root<br/>User?}
    CheckArch -->|Other| Error1[Exit: Unsupported]
    
    CheckRoot -->|Yes| CheckDocker{Docker<br/>Installed?}
    CheckRoot -->|No| Error2[Exit: Requires Root]
    
    CheckDocker -->|No| InstallDocker[Install Docker<br/>Docker_Install]
    CheckDocker -->|Yes| CheckPorts[Check Ports<br/>25,465,587,etc]
    InstallDocker --> CheckPorts
    
    CheckPorts --> GenEnv[Generate .env<br/>Random Passwords]
    GenEnv --> GenHostname[Set BILLIONMAIL_HOSTNAME]
    GenHostname --> PullImages[docker compose pull]
    PullImages --> StartServices[docker compose up -d]
    StartServices --> WaitDB[Wait for PostgreSQL]
    WaitDB --> InitSchema[Initialize Schema]
    InitSchema --> GenDKIM[Generate DKIM Keys]
    GenDKIM --> DisplayInfo[Display Access Info]
    DisplayInfo --> Complete[Installation Complete]
```

**Key Environment Variables (`.env`):**

| Variable | Default/Example | Purpose |
|----------|-----------------|---------|
| `BILLIONMAIL_HOSTNAME` | `mail.example.com` | Primary mail server hostname |
| `DBNAME`, `DBUSER`, `DBPASS` | `billionmail`, random | PostgreSQL credentials |
| `REDISPASS` | random 32 chars | Redis authentication |
| `ADMIN_USERNAME`, `ADMIN_PASSWORD` | random 8 chars | Default admin login |
| `SafePath` | random 8 chars | Hidden entry point path |
| `HTTP_PORT`, `HTTPS_PORT` | `80`, `443` | Web server ports |
| `TZ` | `Etc/UTC` | Timezone |
| `IPV4_NETWORK` | `172.66.1` | Docker network prefix |

**Sources:** [install.sh:1-1600](), [env_init:1-52]()

### Management Scripts

BillionMail provides command-line management tools:

**`bm.sh` Script Functions:**

| Command | Function | Description |
|---------|----------|-------------|
| `bm default` | `Default_info()` | Display login credentials and URLs |
| `bm add-domain <domain>` | `Add_Domain()` | Add mail domain, show DNS records |
| `bm del-domain <domain>` | `Del_Domain()` | Remove mail domain |
| `bm add-email <email>` | `Add_Email()` | Create mailbox with random password |
| `bm del-email <email>` | `Del_Email()` | Delete mailbox |
| `bm show-record <domain>` | `Domain_record()` | Display DNS records for domain |
| `bm update` | `Update_BillionMail()` | Git-based system update |

All management operations interact with PostgreSQL directly via `docker exec` into the `pgsql-billionmail` container using `psql` commands.

**Sources:** [bm.sh:1-1100](), [update.sh:1-319]()

---

## Background Processing

The core application runs several background worker processes managed by a timer orchestrator:

```mermaid
graph TB
    subgraph "timers.Start()"
        Orchestrator[Timer Orchestrator]
    end
    
    Orchestrator -->|Every 5s| TaskProcessor["ProcessEmailTasks<br/>service.BatchMail"]
    Orchestrator -->|Every 1min| StatsAgg["Statistics Aggregator"]
    Orchestrator -->|Every 5min| MaillogReader["Maillog Analyzer<br/>Read /logs/postfix/mail.log"]
    Orchestrator -->|Every 24h| SSLRenew["SSL Auto-Renewal<br/>Let's Encrypt"]
    Orchestrator -->|Every 24h| LogCompress["Log Compression<br/>Rotate/Archive"]
    Orchestrator -->|Every 60min| QuotaCheck["Mailbox Quota Check"]
    
    TaskProcessor --> TaskDB[(email_tasks<br/>status='pending')]
    TaskProcessor --> WorkerPool["ants.Pool<br/>Parallel Execution"]
    WorkerPool --> SMTP[Postfix SMTP]
    
    MaillogReader --> ParseLog[Parse Syslog Format]
    ParseLog --> StoreStats[(mailstat_send_mails)]
    
    SSLRenew --> ACME[ACME Client<br/>HTTP-01 Challenge]
    ACME --> UpdateCert[Update SNI Maps]
    UpdateCert --> RestartPostfix[Restart Postfix/Dovecot]
```

**Worker Schedules:**

| Worker | Interval | Function |
|--------|----------|----------|
| Email Task Processor | 5 seconds | Processes `email_tasks` with status='running' |
| Statistics Aggregator | 1 minute | Summarizes mail statistics |
| Maillog Analyzer | 5 minutes | Parses Postfix logs, updates database |
| SSL Auto-Renewer | 24 hours | Renews expiring certificates |
| Log Maintenance | 24 hours | Compresses old log files |
| Quota Checker | 60 minutes | Verifies mailbox disk usage |

**Sources:** System diagram context, [docker-compose.yml:175-211]()

---

## Frontend Architecture

The web interface is a Vue.js single-page application (SPA) served as static files from `public/dist/`:

**Key Features:**
- **Multi-language Support**: English, Chinese, Japanese, German, Turkish
- **Path**: Served from `/{SafePath}/` where `SafePath` is the hidden entry point
- **Authentication**: JWT token-based (stored in session/cookies)
- **API Communication**: REST API calls to core backend

**Configuration:**
- **Server Root**: `public/dist` directory in core container
- **Index Files**: `index.html`, `index.htm`
- **Session ID Name**: `billion_mail`
- **Session Max Age**: 30 days

The frontend provides interfaces for:
- Campaign creation and management
- Contact/group organization
- Template editing
- Domain configuration
- Statistics dashboards
- API key management

**Sources:** [core/manifest/config/config.yaml:14-17](), [core/languages/settings.json:1-35]()

---

## Security Architecture

BillionMail implements multiple security layers:

```mermaid
graph TB
    Request[Incoming Request] --> Firewall{Firewall<br/>Ports 80/443}
    Firewall -->|Blocked| Deny1[403]
    Firewall -->|Allowed| SafePath{SafePath<br/>Visited?}
    
    SafePath -->|No| CheckAPI{Has API<br/>Token?}
    SafePath -->|Yes| IPCheck{IP in<br/>Whitelist?}
    
    CheckAPI -->|No| Deny2[404]
    CheckAPI -->|Yes| ParseJWT1[Parse JWT]
    
    IPCheck -->|No & Enabled| Deny3[403]
    IPCheck -->|Yes or Disabled| ParseJWT2[Parse JWT]
    
    ParseJWT1 --> ValidateJWT
    ParseJWT2 --> ValidateJWT
    
    ValidateJWT[Validate Token] --> CheckBlacklist{JWT in<br/>Blacklist?}
    CheckBlacklist -->|Yes| Deny4[401]
    CheckBlacklist -->|No| LoadRoles[Load Roles<br/>Redis Cache]
    
    LoadRoles --> Authorized[Authorized Request]
```

**Security Mechanisms:**

| Layer | Implementation | Storage |
|-------|----------------|---------|
| **SafePath** | Hidden entry point URL path | `.env` file: `SafePath` variable |
| **IP Whitelist** | Restrict console access by IP | Table: `bm_console_ip_whitelist` |
| **JWT Auth** | HS256 signed tokens | Redis: session data |
| **Role-Based Access** | Cached user roles (20s TTL) | Redis + `account_roles` table |
| **API Keys** | Per-template API authentication | Table: `api_templates` |
| **JWT Blacklist** | Revoked tokens | Redis with expiry |
| **Fail2ban** | Brute-force protection | Container: fail2ban |

**Password Encryption:**
- **Mailbox Passwords**: MD5-CRYPT via Dovecot (`doveadm pw -s MD5-CRYPT`)
- **Relay Passwords**: AES encryption with database key
- **Admin Passwords**: Application-level hashing

**Mail Security:**
- **DKIM**: Per-domain 1024-bit keys, RSA signing
- **SPF**: Configured via DNS TXT records
- **DMARC**: Policy enforcement (quarantine/reject)
- **TLS**: STARTTLS on SMTP, SSL/TLS on IMAPS/POP3S

**Sources:** [env_init:45-49](), [bm.sh:388-406](), system diagram context

---

## Volume Persistence

All container data persists to host filesystem directories:

| Volume Path | Container | Purpose | Format |
|-------------|-----------|---------|--------|
| `./postgresql-data/` | pgsql-billionmail | Database files | PostgreSQL data dir |
| `./redis-data/` | redis-billionmail | Redis persistence | RDB snapshots |
| `./vmail-data/` | dovecot-billionmail | Mailbox storage | Maildir format |
| `./postfix-data/` | postfix-billionmail | Mail queue | Postfix spool |
| `./rspamd-data/` | rspamd-billionmail | Spam filter data | Rspamd DB |
| `./webmail-data/` | webmail-billionmail | RoundCube data | PHP files |
| `./ssl/` | core/postfix/dovecot | SSL certificates | PEM format |
| `./logs/` | All containers | Application logs | Text files |
| `./conf/` | All containers | Service configs | Various |
| `./core-data/` | core-billionmail | App data | Binary/text |

**Backup Considerations:**
- **Critical**: `postgresql-data/`, `vmail-data/`, `ssl/`
- **Configuration**: `conf/`, `.env`
- **Regenerable**: `redis-data/`, `rspamd-data/`, `logs/`

**Sources:** [docker-compose.yml:7-196](), [.gitignore:10-37]()

---

## Network Architecture

### Primary Network

All services communicate via the `billionmail-network` bridge:
- **Subnet**: `172.66.1.0/24` (configurable via `IPV4_NETWORK` in `.env`)
- **Driver**: `bridge` with custom name `br-billionmail`
- **DNS**: Docker internal DNS for service name resolution

**Static IP Assignments:**
- Core: `172.66.1.2` (implied by docker-compose service order)
- PostgreSQL: `172.66.1.3`
- Redis: `172.66.1.4`
- Postfix: `172.66.1.100`

### Multi-IP Support

BillionMail supports dedicated outbound IPs per domain for reputation management:
- **Dynamic Networks**: Creates additional subnets `172.66.X.0/24` per domain
- **Configuration**: Stored in `bm_multi_ip_domain` table
- **Postfix Integration**: Uses sender-dependent transport maps
- **SNAT Rules**: iptables rules for source address translation

**Sources:** [docker-compose.yml:213-222](), [env_init:42-43]()

---

## System Requirements

**Minimum Hardware:**
- **Architecture**: x86_64 (amd64) or aarch64 (arm64)
- **OS**: Ubuntu, Debian, CentOS, RHEL, or derivatives
- **RAM**: 2GB recommended (1GB minimum)
- **Disk**: 10GB minimum for base system + storage for mail data
- **Ports**: 22, 25, 80, 110, 143, 443, 465, 587, 993, 995 must be available

**Software Prerequisites:**
- Docker Engine 20.10+ (automatically installed by `install.sh`)
- docker-compose-plugin or docker-compose standalone
- Git (for installation and updates)

**Network Requirements:**
- Public IP address with reverse DNS (PTR record) for mail sending
- Domain name with DNS control for MX, SPF, DKIM, DMARC records
- Outbound port 25 not blocked by ISP/hosting provider

**Sources:** [install.sh:35-50](), [README.md:27-28]()

---

## License and Distribution

BillionMail is licensed under **AGPLv3** (GNU Affero General Public License v3.0):
- **Freedom to Use**: No cost for any purpose
- **Freedom to Modify**: Access to complete source code
- **Freedom to Distribute**: Share original or modified versions
- **Network Use Requirement**: If running modified version on network server, must provide source to users

**Source Repository**: https://github.com/Billionmail/BillionMail (or aaPanel/BillionMail)

**Sources:** [LICENSE:1-661](), [README.md:147-156]()

---

