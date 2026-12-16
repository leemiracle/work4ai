<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 10 Administration · fetched 2026-11-17 -->

# Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bm.sh](bm.sh)
- [conf/postfix/main.cf](conf/postfix/main.cf)
- [core/data/example_recipients.txt](core/data/example_recipients.txt)
- [core/go-build.sh](core/go-build.sh)
- [core/internal/controller/batch_mail/batch_mail_v1_send_test_email.go](core/internal/controller/batch_mail/batch_mail_v1_send_test_email.go)
- [core/internal/service/batch_mail/api_mail_send.go](core/internal/service/batch_mail/api_mail_send.go)
- [core/internal/service/batch_mail/spintax.go](core/internal/service/batch_mail/spintax.go)
- [core/internal/service/batch_mail/task_executor.go](core/internal/service/batch_mail/task_executor.go)
- [core/internal/service/batch_mail/template_render.go](core/internal/service/batch_mail/template_render.go)
- [core/internal/service/settings/billionmail_hostname.go](core/internal/service/settings/billionmail_hostname.go)
- [core/internal/service/timers/timers.go](core/internal/service/timers/timers.go)
- [core/manifest/config/config.yaml](core/manifest/config/config.yaml)
- [docker-compose.yml](docker-compose.yml)
- [env_init](env_init)
- [install.sh](install.sh)
- [ssl-self-signed/cert.pem](ssl-self-signed/cert.pem)
- [ssl-self-signed/key.pem](ssl-self-signed/key.pem)
- [update.sh](update.sh)

</details>



This document provides comprehensive guidance for day-to-day administration of BillionMail, including system monitoring, routine maintenance tasks, troubleshooting procedures, and system updates. Administration primarily involves managing Docker containers, monitoring background services, checking logs, and performing system updates through git-based deployment.

For initial system setup and deployment, see [Getting Started](#2). For detailed monitoring metrics and log analysis, see [System Monitoring](#10.1). For troubleshooting specific issues, see [Troubleshooting](#10.2). For backup procedures, see [Backup & Recovery](#10.3). For update procedures, see [System Updates](#10.4).

## Administrative Tools Overview

BillionMail provides two primary command-line tools for system administration, both designed to be run as root on the host system where BillionMail is installed.

### The `bm.sh` Management Script

The `bm.sh` script is the primary administrative interface for BillionMail, providing domain management, mailbox operations, and system control functions. It automatically locates the BillionMail installation directory using `/opt/PWD-Billion-Mail.txt` and loads environment variables from `.env`.

**Key Script Locations:**
- Main script: [bm.sh:1-1400]()
- Symbolic link: `/usr/bin/bm` (created during installation)
- Installation directory marker: `/opt/PWD-Billion-Mail.txt`

**Primary Functions:**

| Function | Command Syntax | Description |
|----------|---------------|-------------|
| Add Domain | `bash bm.sh add-domain example.com` | Creates new mail domain with DNS records |
| Delete Domain | `bash bm.sh del-domain example.com` | Removes domain and associated data |
| Add Mailbox | `bash bm.sh add-email user@example.com` | Creates new mailbox with generated password |
| Delete Mailbox | `bash bm.sh del-email user@example.com` | Removes mailbox |
| Show DNS Records | `bash bm.sh show-record example.com` | Displays DNS configuration for domain |
| List Domains | `bash bm.sh select-domain` | Shows all configured domains |
| List Mailboxes | `bash bm.sh select-email` | Shows all configured mailboxes |
| System Update | `bash bm.sh update` | Triggers git-based system update |
| Show Default Info | `bash bm.sh default` | Displays access URLs and credentials |
| Service Restart | `bash bm.sh restart <service>` | Restarts specific Docker service |
| Service Logs | `bash bm.sh logs <service>` | Views logs for specific service |

**Service Name Aliases:**

The script accepts multiple aliases for each service [bm.sh:82-118]():
- Core: `core`, `manage`
- Postfix: `postfix`, `postfix-billionmail`
- Dovecot: `dovecot`, `dovecot-billionmail`
- Rspamd: `rspamd`, `rspamd-billionmail`
- PostgreSQL: `pgsql`, `postgres`, `pgsql-billionmail`
- Redis: `redis`, `redis-billionmail`
- Webmail: `webmail`, `roundcube`, `webmail-billionmail`

### The `update.sh` Script

The `update.sh` script handles system updates by pulling latest code from GitHub and rebuilding containers. It supports merge strategies for handling conflicts with local modifications.

**Update Process:**
1. Checks for `update.sh` changes and re-executes if updated
2. Commits current state with timestamp
3. Fetches remote updates from origin/main
4. Merges using specified strategy (default: `theirs`, option: `ours`)
5. Stops all containers via `docker-compose down`
6. Pulls latest Docker images
7. Restarts containers via `docker-compose up -d`
8. Updates configuration variables in `.env`

**Usage:**
```bash
bash update.sh              # Use default merge strategy (remote overrides local)
bash update.sh --ours       # Preserve local changes over remote
```

Sources: [bm.sh:1-1400](), [update.sh:1-319]()

## Administrative Architecture

```mermaid
graph TB
    subgraph "Host System"
        Admin[Administrator<br/>Root User]
        BMScript[bm.sh<br/>Management CLI]
        UpdateScript[update.sh<br/>Update Manager]
        EnvFile[.env<br/>Configuration]
        GitRepo[.git<br/>Version Control]
    end
    
    subgraph "Docker Compose Environment"
        DCFile[docker-compose.yml<br/>Service Definitions]
        DCCommand[docker-compose CLI]
        
        subgraph "Service Containers"
            Core[core-billionmail<br/>GoFrame App<br/>Port 80/443]
            Postfix[postfix-billionmail<br/>MTA<br/>Port 25/465/587]
            Dovecot[dovecot-billionmail<br/>IMAP/POP3<br/>Port 143/993/110/995]
            Rspamd[rspamd-billionmail<br/>Spam Filter]
            PgSQL[pgsql-billionmail<br/>PostgreSQL 17.4<br/>Port 127.0.0.1:25432]
            Redis[redis-billionmail<br/>Cache<br/>Port 127.0.0.1:26379]
            Webmail[webmail-billionmail<br/>RoundCube]
        end
    end
    
    subgraph "Persistent Storage"
        PostgresData[postgresql-data/]
        RedisData[redis-data/]
        VmailData[vmail-data/]
        PostfixData[postfix-data/]
        RspamdData[rspamd-data/]
        LogsData[logs/]
        SSLData[ssl/]
        ConfData[conf/]
    end
    
    subgraph "Background Services"
        Timers[timers.Start<br/>core/internal/service/timers]
        MaillogAnalyzer[MaillogEventHandler]
        SSLRenewer[AutoRenewSSL]
        StatAggregator[AggregateMaillogsTask]
        TaskProcessor[ProcessEmailTasks]
        RelayMonitor[UpdateRelayStatus]
        QuotaChecker[CheckMailboxesQuotaAlerts]
        LogMaintenance[CompressAndCleanupLogs]
    end
    
    Admin --> BMScript
    Admin --> UpdateScript
    
    BMScript --> EnvFile
    BMScript --> DCCommand
    BMScript --> PgSQL
    BMScript --> Postfix
    BMScript --> Dovecot
    BMScript --> Rspamd
    
    UpdateScript --> GitRepo
    UpdateScript --> EnvFile
    UpdateScript --> DCCommand
    
    DCCommand --> DCFile
    DCCommand --> Core
    DCCommand --> Postfix
    DCCommand --> Dovecot
    DCCommand --> Rspamd
    DCCommand --> PgSQL
    DCCommand --> Redis
    DCCommand --> Webmail
    
    Core --> Timers
    Timers --> MaillogAnalyzer
    Timers --> SSLRenewer
    Timers --> StatAggregator
    Timers --> TaskProcessor
    Timers --> RelayMonitor
    Timers --> QuotaChecker
    Timers --> LogMaintenance
    
    PgSQL -.-> PostgresData
    Redis -.-> RedisData
    Dovecot -.-> VmailData
    Postfix -.-> PostfixData
    Rspamd -.-> RspamdData
    Core -.-> LogsData
    Core -.-> SSLData
    Core -.-> ConfData
```

Sources: [bm.sh:1-80](), [docker-compose.yml:1-223](), [core/internal/service/timers/timers.go:1-199]()

## Domain and Mailbox Management

### Adding a Domain

When adding a domain, the script creates the domain entry in PostgreSQL and generates required DNS records including DKIM keys.

```mermaid
sequenceDiagram
    participant Admin
    participant BMScript as bm.sh
    participant PgSQL as PostgreSQL Container
    participant Rspamd as Rspamd Container
    
    Admin->>BMScript: bash bm.sh add-domain example.com
    BMScript->>BMScript: Init_Domain()<br/>Validate FQDN format
    BMScript->>BMScript: Convert to lowercase
    BMScript->>PgSQL: Check if domain exists<br/>SELECT * FROM domain
    
    alt Domain Does Not Exist
        BMScript->>PgSQL: INSERT INTO domain<br/>mailboxes=500, quota=5GB
        BMScript->>BMScript: Domain_DKIM_record()
        BMScript->>Rspamd: Generate DKIM keys<br/>rspamadm dkim_keygen
        Rspamd->>Rspamd: Create /var/lib/rspamd/dkim/{domain}/<br/>default.private, default.pub
        Rspamd->>Rspamd: Update /etc/rspamd/local.d/<br/>dkim_signing.conf
        BMScript->>BMScript: Domain_record()<br/>Generate DNS records
        BMScript->>Admin: Display DNS records<br/>A, MX, SPF, DKIM, DMARC
    else Domain Exists
        BMScript->>Admin: Error: Domain already exists
    end
```

**Database Schema:**
- Domain insertion: [bm.sh:346-347]()
- Default values: 500 mailboxes, 5GB quota, rate_limit=12

**DKIM Key Generation:**
- Script location: [bm.sh:206-268]()
- Key path: `/var/lib/rspamd/dkim/{domain}/default.private`
- Config file: `/etc/rspamd/local.d/dkim_signing.conf`
- Key size: 1024 bits

### Adding a Mailbox

The `add-email` command creates a mailbox with an automatically generated password encrypted using Dovecot's MD5-CRYPT scheme.

```bash
# Example
bash bm.sh add-email user@example.com

# Output:
# Mailbox (e-mail): user@example.com
# Password: Abc123XyZ456
```

**Mailbox Creation Process:**
1. Validates email format using regex [bm.sh:161-169]()
2. Checks if domain exists in database
3. Generates random 16-character password
4. Encrypts password: `docker exec dovecot doveadm pw -s MD5-CRYPT -p <password>`
5. Converts password to base64, then hex encoding for `password_encode` field
6. Inserts into `mailbox` table with default quota 5GB

**Database Fields:**
- `username`: Full email address (lowercase)
- `password`: MD5-CRYPT hash
- `password_encode`: Hex-encoded base64 password (for webmail)
- `maildir`: `{local_part}@{domain}/`
- `quota`: 5368709120 bytes (5GB)
- `active`: 1 (enabled)

Sources: [bm.sh:157-454](), [bm.sh:338-357](), [bm.sh:378-453]()

## Service Management

### Service Control Commands

The `bm.sh` script provides unified service management through docker-compose:

```bash
# Restart a service
bash bm.sh restart core
bash bm.sh restart postfix
bash bm.sh restart dovecot

# View service logs
bash bm.sh logs core
bash bm.sh logs postfix -f    # Follow mode

# Execute commands in container
bash bm.sh exec core bash
bash bm.sh exec postfix postconf -n

# View service status
bash bm.sh ps
```

**Service Name Resolution:**

The script normalizes service names through `GET_SERVICE_NAME()` [bm.sh:82-119]() which maps aliases to canonical service names:
- `core` or `manage` → `core-billionmail`
- `postfix` or `postfix-billionmail` → `postfix-billionmail`
- And so on for all services

**Container ID Resolution:**

The `GET_CONTAINER_ID()` function [bm.sh:122-154]() retrieves container IDs by searching for image names in `docker-compose ps` output:
- Core: Images matching `/core:`
- Postfix: Images matching `/postfix:`
- Dovecot: Images matching `/dovecot:`

### Docker Compose Integration

All service management ultimately uses the `docker-compose` or `docker compose` command determined by `Docker_Compose_Check()` [bm.sh:64-80]().

**Service Definitions:**

Each service in [docker-compose.yml:1-223]() includes:
- Image specification with version tag
- Volume mounts for persistence
- Environment variables from `.env`
- Network configuration on `billionmail-network`
- Restart policy: `always`
- Resource limits where applicable

**Network Configuration:**
- Network name: `billionmail-network`
- Driver: `bridge`
- Subnet: `${IPV4_NETWORK:-172.66.1}.0/24` (default 172.66.1.0/24)
- Bridge name: `br-billionmail`

Sources: [bm.sh:64-154](), [docker-compose.yml:1-223]()

## Background Services and Timers

The BillionMail core application runs multiple background services orchestrated by the timer system. These services handle ongoing maintenance, monitoring, and task processing.

```mermaid
graph LR
    subgraph "Timer System - timers.Start()"
        TimerMain[timers.Start<br/>Orchestrator]
    end
    
    subgraph "Startup Tasks (gtimer.AddOnce)"
        MailboxNorm[NormalizeMailboxes<br/>500ms]
        DNSCheck[RepairDKIMSigningConfig<br/>FreshRecords<br/>500ms]
        MaillogStart[NewMallogEventHandler<br/>1s]
        MaillogAgg[AggregateMaillogsTask<br/>1s]
        BaseURL[UpdateBaseURL<br/>100ms]
        CollectStats[Collect mail stats<br/>5s]
        FixConfigs[FixPostfixMainConfig<br/>FixRspamdDKIMSigningConfig<br/>FixDovecotSSLConfig<br/>5s]
        InitQuota[InitQuotaPluginAndUpdateUsedSpace<br/>1s]
        EnsureConf[EnsurePostfixConfExists<br/>1min]
        ReapplyIptables[ReapplyAllIptablesRules<br/>3s]
        UpdateUsed[UpdateMailboxesUsedSpace<br/>20s]
        CheckQuota[CheckMailboxesQuotaAlerts<br/>1min]
        RelaySync[CheckRelayFirstSync<br/>3s]
        Fail2ban[NewAccessLogDetection.Start<br/>800ms]
    end
    
    subgraph "Periodic Tasks (gtimer.Add)"
        DNSRefresh[FreshRecords<br/>5min]
        BaseURLUpdate[UpdateBaseURL<br/>5min]
        CollectPeriodic[Collect<br/>2h]
        ProcessTasks[ProcessEmailTasks<br/>5s]
        CleanupExec[CleanupIdleExecutors<br/>10min]
        RelayStatus[UpdateRelayStatus<br/>5min]
        SSLRenew[AutoRenewSSL<br/>24h]
        APIQueue[ProcessApiMailQueueWithLock<br/>1min]
        Warmup[SenderIpWarmup<br/>SenderIpMailProvider<br/>1h]
        AskAI[AutoGetProjectInfo<br/>5s]
        AbnormalStats[AbnormalRecipientAutoStat<br/>30min]
        UpdateJoin[UpdateTaskJoinMailstat<br/>1min]
        QuotaUpdate[UpdateMailboxesUsedSpace<br/>60min]
        QuotaAlert[CheckMailboxesQuotaAlerts<br/>60min]
        BlacklistCheck[CheckDomainsBlacklist<br/>24h]
        LogCompress[CompressAndCleanupLogs<br/>24h]
    end
    
    TimerMain --> MailboxNorm
    TimerMain --> DNSCheck
    TimerMain --> MaillogStart
    TimerMain --> MaillogAgg
    TimerMain --> BaseURL
    TimerMain --> CollectStats
    TimerMain --> FixConfigs
    TimerMain --> InitQuota
    TimerMain --> EnsureConf
    TimerMain --> ReapplyIptables
    TimerMain --> UpdateUsed
    TimerMain --> CheckQuota
    TimerMain --> RelaySync
    TimerMain --> Fail2ban
    
    TimerMain --> DNSRefresh
    TimerMain --> BaseURLUpdate
    TimerMain --> CollectPeriodic
    TimerMain --> ProcessTasks
    TimerMain --> CleanupExec
    TimerMain --> RelayStatus
    TimerMain --> SSLRenew
    TimerMain --> APIQueue
    TimerMain --> Warmup
    TimerMain --> AskAI
    TimerMain --> AbnormalStats
    TimerMain --> UpdateJoin
    TimerMain --> QuotaUpdate
    TimerMain --> QuotaAlert
    TimerMain --> BlacklistCheck
    TimerMain --> LogCompress
```

### Timer System Architecture

The timer system is initialized in the core application's main function and coordinates all background operations. It uses the GoFrame `gtimer` package to schedule tasks.

**Key Timer Functions:**

| Function | Schedule | Purpose | Source |
|----------|----------|---------|--------|
| `NormalizeMailboxes` | Once at 500ms | Convert all mailboxes to lowercase | [timers.go:29-40]() |
| `RepairDKIMSigningConfig` | Once at 500ms | Fix Rspamd DKIM configuration | [timers.go:46-51]() |
| `FreshRecords` | Once + every 5min | Update DNS record status | [timers.go:53-58]() |
| `NewMallogEventHandler` | Once at 1s | Start mail log analysis | [timers.go:61-64]() |
| `AggregateMaillogsTask` | Once at 1s + every 1min | Aggregate mail statistics | [timers.go:67-69]() |
| `ProcessEmailTasks` | Every 5s | Process pending campaign tasks | [timers.go:97-99]() |
| `CleanupIdleExecutors` | Every 10min | Remove inactive task executors | [timers.go:102-105]() |
| `UpdateRelayStatus` | Once + every 5min | Test SMTP relay connectivity | [timers.go:108-114]() |
| `AutoRenewSSL` | Every 24h | Renew expiring SSL certificates | [timers.go:116-118]() |
| `ProcessApiMailQueueWithLock` | Every 1min | Send queued API emails | [timers.go:120-123]() |
| `UpdateMailboxesUsedSpace` | Once at 20s + every 60min | Calculate mailbox disk usage | [timers.go:157-163]() |
| `CheckMailboxesQuotaAlerts` | Once at 1min + every 60min | Alert on quota exceeded | [timers.go:166-172]() |
| `CompressAndCleanupLogs` | Every 24h | Compress and delete old logs | [timers.go:192-194]() |

**Timer Initialization:**

The timer system starts in the core application through `timers.Start(ctx)` called from the main startup sequence. All timers run in separate goroutines and continue until the application shuts down.

Sources: [core/internal/service/timers/timers.go:24-198]()

## Log Management

BillionMail generates extensive logs across multiple services. Understanding log locations and formats is essential for effective administration.

### Log Directory Structure

```
logs/
├── access-{Ymd}.log          # HTTP access logs from core app
├── error-{Ymd}.log           # Application errors from core app
├── out/                      # Core application structured logs
│   └── {Y-m-d}.log
├── core/                     # Core service logs
├── fail2ban/                 # Fail2ban detection logs
├── dovecot/                  # IMAP/POP3 logs
│   ├── mail.log
│   ├── mail.err
│   └── mail.warn
├── postfix/                  # SMTP logs
│   ├── mail.log
│   ├── mail.err
│   └── mail.warn
└── rspamd/                   # Spam filter logs
```

### Log Configuration

**Core Application Logs:**

Configured in [core/manifest/config/config.yaml:36-76]():
- Path: `logs/out`
- Format: `{Y-m-d}.log`
- Level: `prod` (production)
- Access log pattern: `access-{Ymd}.log`
- Error log pattern: `error-{Ymd}.log`
- Retention: Managed by `CompressAndCleanupLogs`

**Mail Service Logs:**

Postfix and Dovecot use rsyslog configured to write to mounted volumes:
- Postfix rsyslog config: Mounted from host at container runtime
- Dovecot rsyslog config: Mounted from host at container runtime
- Log rotation: Handled by `RETENTION_DAYS` environment variable

### Log Maintenance

The `log_maintenance.CompressAndCleanupLogs` function runs daily to manage log file size:

1. Identifies log files older than `RETENTION_DAYS` (default: 7)
2. Compresses logs using gzip
3. Deletes compressed logs older than retention period
4. Maintains recent logs uncompressed for easy access

**Retention Configuration:**

Set in `.env` file:
```bash
# Number of days to keep log backup
RETENTION_DAYS=7
```

**Log Viewing Commands:**

```bash
# View core application logs
bash bm.sh logs core
bash bm.sh logs core -f          # Follow mode

# View Postfix logs
bash bm.sh logs postfix
tail -f logs/postfix/mail.log

# View Dovecot logs
bash bm.sh logs dovecot
tail -f logs/dovecot/mail.log

# View specific error logs
tail -f logs/error-$(date +%Y%m%d).log
```

Sources: [core/manifest/config/config.yaml:36-76](), [docker-compose.yml:75-192](), [env_init:51-52]()

## System Updates

BillionMail uses a git-based update system that pulls latest code from GitHub and rebuilds containers while preserving data and configuration.

### Update Process Flow

```mermaid
sequenceDiagram
    participant Admin
    participant UpdateScript as update.sh
    participant Git
    participant Docker as Docker Compose
    participant Containers
    participant Env as .env File
    
    Admin->>UpdateScript: bash update.sh [--ours]
    UpdateScript->>UpdateScript: Docker_Status_Check()
    
    UpdateScript->>Git: Check update.sh MD5
    Git->>UpdateScript: Compare checksums
    
    alt update.sh Changed
        UpdateScript->>Git: Checkout new update.sh
        UpdateScript->>Admin: Please run update.sh again
    end
    
    UpdateScript->>Git: git config user.name/email<br/>(if not set)
    UpdateScript->>Git: git add -u<br/>git commit -am "Before update..."
    UpdateScript->>Git: git fetch origin
    UpdateScript->>Git: git merge -Xtheirs/ours<br/>-Xpatience
    
    alt Merge Conflicts
        UpdateScript->>UpdateScript: Auto-resolve conflicts<br/>Remove deleted files
        UpdateScript->>Git: git add -A<br/>git commit<br/>git checkout .
    end
    
    UpdateScript->>Docker: docker-compose down
    Containers->>Containers: Stop all services
    
    UpdateScript->>Docker: docker-compose pull
    Docker->>Docker: Download latest images
    
    UpdateScript->>Docker: docker-compose up -d
    Docker->>Containers: Start all services
    
    UpdateScript->>Env: Update_config()<br/>Add new variables
    UpdateScript->>UpdateScript: Create /opt/PWD-Billion-Mail.txt<br/>Create /usr/bin/bm symlink
    
    UpdateScript->>Admin: Update complete
```

### Merge Strategies

The update system supports two merge strategies to handle conflicts between local modifications and upstream changes:

**Default Strategy (`theirs`):**
```bash
bash update.sh
# Uses: git merge -Xtheirs -Xpatience
# Result: Remote changes override local modifications
```

**Preserve Local Changes (`ours`):**
```bash
bash update.sh --ours
# Uses: git merge -Xours -Xpatience
# Result: Local changes preserved over remote
```

**Conflict Resolution:**

The script automatically handles common merge conflicts [update.sh:239-245]():
1. Detects untracked/deleted file conflicts (UD/DU status)
2. Removes conflicting files
3. Commits resolution
4. Checks out clean working tree

### Configuration Migration

The `Update_config()` function ensures new configuration variables are added to `.env` without overwriting existing values [update.sh:284-292]():

```bash
# Example: Adding new variable
if ! grep -q "^RETENTION_DAYS=" .env; then
    echo "" >> .env
    echo "# Number of days to keep log backup" >> .env
    echo "RETENTION_DAYS=7" >> .env
fi
```

### Pre-Update Checklist

Before running system updates:

1. **Backup Critical Data:**
   - PostgreSQL database: `docker exec pgsql-billionmail pg_dump ...`
   - Configuration files: `.env`, custom configs in `conf/`
   - SSL certificates: `ssl/` directory
   - Mail storage: `vmail-data/` directory

2. **Check Disk Space:**
   - Ensure sufficient space for pulling new Docker images
   - Typical update requires 2-3GB free space

3. **Review Local Changes:**
   ```bash
   git status
   git diff
   ```

4. **Note Running Campaigns:**
   - Active email campaigns will be interrupted during restart
   - Tasks will resume automatically after update

5. **Verify Git Repository:**
   ```bash
   git remote -v
   # Should show: origin https://github.com/Billionmail/BillionMail
   ```

### Post-Update Verification

After successful update:

1. **Check Container Status:**
   ```bash
   bash bm.sh ps
   # All services should show "Up" status
   ```

2. **Verify Core Application:**
   ```bash
   bash bm.sh logs core
   # Look for "All timers started successfully"
   ```

3. **Check Service Connectivity:**
   ```bash
   # Test PostgreSQL
   docker exec pgsql-billionmail psql -U billionmail -d billionmail -c "SELECT version();"
   
   # Test Redis
   docker exec redis-billionmail redis-cli ping
   ```

4. **Verify Web Interface:**
   - Access management interface at configured HTTP/HTTPS port
   - Verify login functionality
   - Check dashboard displays correctly

5. **Review Background Services:**
   ```bash
   bash bm.sh logs core | grep -i timer
   bash bm.sh logs core | grep -i "email task"
   ```

### Rollback Procedure

If an update causes issues, rollback using git:

```bash
# View commit history
git log --oneline -10

# Rollback to previous commit
git reset --hard <commit-hash>

# Rebuild containers with previous code
docker-compose down
docker-compose up -d

# Verify services
bash bm.sh ps
```

Sources: [update.sh:1-319](), [update.sh:189-282](), [update.sh:284-292]()

## Environment Configuration

The `.env` file contains all critical configuration for BillionMail services. Understanding these variables is essential for system administration.

### Core Configuration Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `ADMIN_USERNAME` | `billion` | Default admin console username |
| `ADMIN_PASSWORD` | `billion` | Default admin console password |
| `SafePath` | Random 8-char | Hidden URL path for admin access |
| `BILLIONMAIL_HOSTNAME` | `mail.example.com` | Primary hostname for Postfix |
| `DBNAME` | `billionmail` | PostgreSQL database name |
| `DBUSER` | `billionmail` | PostgreSQL username |
| `DBPASS` | Random 32-char | PostgreSQL password |
| `REDISPASS` | Random 32-char | Redis password |
| `TZ` | `Etc/UTC` | Container timezone |
| `IPV4_NETWORK` | `172.66.1` | Docker network prefix |
| `RETENTION_DAYS` | `7` | Log retention period |
| `FAIL2BAN_INIT` | `y` | Enable fail2ban on startup |
| `IP_WHITELIST_ENABLE` | `false` | Require IP whitelist for console |

### Port Configuration

**Mail Service Ports:**
```bash
SMTP_PORT=25
SMTPS_PORT=465
SUBMISSION_PORT=587
IMAP_PORT=143
IMAPS_PORT=993
POP_PORT=110
POPS_PORT=995
```

**Admin Ports:**
```bash
HTTP_PORT=80
HTTPS_PORT=443
```

**Database Ports (localhost only):**
```bash
REDIS_PORT=127.0.0.1:26379
SQL_PORT=127.0.0.1:25432
```

### Modifying Configuration

**Changing Ports:**

The `bm.sh` script provides functions to modify certain settings:

```bash
# Modify HTTP/HTTPS ports
bash bm.sh modify-https-port 8443
bash bm.sh modify-http-port 8080

# Modify timezone
bash bm.sh modify-tz America/New_York
```

**Manual Edits:**

For other changes, edit `.env` directly and restart affected services:

```bash
# Edit configuration
vim .env

# Restart affected services
docker-compose down
docker-compose up -d

# Or restart specific service
bash bm.sh restart core
```

**Important Notes:**
- Never commit `.env` to git (included in [.gitignore:12]())
- Keep `DBPASS` and `REDISPASS` secure
- Changing `BILLIONMAIL_HOSTNAME` requires DNS updates
- Port changes require firewall rule updates

Sources: [env_init:1-52](), [bm.sh:500-700](), [.gitignore:1-38]()

## Container Health Monitoring

Administrators should regularly check container health and resource usage.

### Container Status Monitoring

**Basic Health Checks:**

```bash
# View all container status
bash bm.sh ps
docker-compose ps

# Check specific container
docker inspect core-billionmail | jq '.[0].State'

# View container resource usage
docker stats --no-stream
```

**Expected Container States:**

| Container | Status | Health | Ports |
|-----------|--------|--------|-------|
| `core-billionmail` | Up | Healthy | 80, 443 |
| `pgsql-billionmail` | Up | Healthy | 127.0.0.1:25432 |
| `redis-billionmail` | Up | Healthy | 127.0.0.1:26379 |
| `postfix-billionmail` | Up | Healthy | 25, 465, 587 |
| `dovecot-billionmail` | Up | Healthy | 143, 993, 110, 995 |
| `rspamd-billionmail` | Up | Healthy | Internal |
| `webmail-billionmail` | Up | Healthy | Internal |

### Resource Usage Monitoring

**Memory and CPU:**

```bash
# Continuous monitoring
docker stats

# One-time snapshot
docker stats --no-stream --format \
  "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}"
```

**Typical Resource Usage:**

- **PostgreSQL**: 100-500MB RAM, depends on database size
- **Core App**: 100-300MB RAM, 5-20% CPU during campaigns
- **Postfix**: 50-100MB RAM
- **Dovecot**: 50-150MB RAM
- **Redis**: 50-100MB RAM
- **Rspamd**: 100-200MB RAM

**Disk Usage:**

```bash
# Check volume sizes
du -sh postgresql-data redis-data vmail-data postfix-data logs

# Check individual mailbox sizes
bash bm.sh exec core /opt/billionmail/billionmail check-quota
```

### Network Connectivity

**Internal Network Verification:**

```bash
# Test inter-container connectivity
docker exec core-billionmail ping -c 1 pgsql
docker exec core-billionmail ping -c 1 redis
docker exec postfix-billionmail ping -c 1 rspamd

# Check network configuration
docker network inspect billionmail-network
```

**External Connectivity:**

```bash
# Test SMTP port availability
telnet YOUR_SERVER_IP 25

# Test IMAP port
openssl s_client -connect YOUR_SERVER_IP:993 -crlf

# Test web interface
curl -I http://YOUR_SERVER_IP/
```

Sources: [docker-compose.yml:1-223]()

## Common Administrative Tasks

### Restarting Services

**Restart Specific Service:**
```bash
bash bm.sh restart core
bash bm.sh restart postfix
bash bm.sh restart dovecot
```

**Restart All Services:**
```bash
docker-compose restart
# Or
bash bm.sh restart all
```

**Rebuild and Restart:**
```bash
docker-compose down
docker-compose up -d --build
```

### Viewing System Information

**Display Access Information:**
```bash
bash bm.sh default
```
Shows:
- Web interface URLs (HTTP/HTTPS)
- RoundCube webmail URL
- Default admin credentials
- Server IP addresses
- SafePath for console access

**Check DNS Records:**
```bash
bash bm.sh show-record example.com
```
Displays required DNS records including:
- A record for mail subdomain
- MX record
- SPF record
- DMARC record
- DKIM public key

### Database Access

**Direct PostgreSQL Access:**
```bash
# Interactive psql session
docker exec -it pgsql-billionmail psql -U billionmail -d billionmail

# Execute single query
docker exec -i pgsql-billionmail psql -U billionmail -d billionmail \
  -c "SELECT domain, active FROM domain;"

# Database backup
docker exec -i pgsql-billionmail pg_dump -U billionmail billionmail \
  > backup-$(date +%Y%m%d).sql

# Restore database
cat backup.sql | docker exec -i pgsql-billionmail \
  psql -U billionmail -d billionmail
```

**Redis Access:**
```bash
# Redis CLI
docker exec -it redis-billionmail redis-cli -a $REDISPASS

# Check Redis stats
docker exec redis-billionmail redis-cli -a $REDISPASS INFO stats

# Clear cache
docker exec redis-billionmail redis-cli -a $REDISPASS FLUSHDB
```

### SSL Certificate Management

**Check Certificate Status:**
```bash
# List SSL certificates
ls -lh ssl/

# Check certificate expiration
openssl x509 -in ssl/cert.pem -noout -dates

# View certificate details
openssl x509 -in ssl/cert.pem -noout -text
```

**Trigger SSL Renewal:**

The `AutoRenewSSL` function runs daily [core/internal/service/timers/timers.go:116-118]() but can be triggered manually by restarting the core service or waiting for the next scheduled run.

### Firewall Configuration

**Default Firewall Setup:**

During installation, ports are automatically opened [install.sh:887-963]():

**UFW (Ubuntu/Debian):**
```bash
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 25/tcp
ufw allow 465/tcp
ufw allow 587/tcp
ufw allow 143/tcp
ufw allow 993/tcp
ufw allow 110/tcp
ufw allow 995/tcp
```

**Firewalld (CentOS/RHEL):**
```bash
firewall-cmd --permanent --zone=public --add-port=25/tcp
firewall-cmd --permanent --zone=public --add-port=465/tcp
# ... (similar for other ports)
firewall-cmd --reload
```

**Verifying Firewall Rules:**
```bash
# UFW
ufw status numbered

# Firewalld
firewall-cmd --list-all

# iptables
iptables -L -n -v
```

Sources: [bm.sh:475-700](), [install.sh:887-963]()

## Performance Optimization

### Task Executor Management

The email task processing system creates dedicated executors for each campaign. Monitor and manage these:

**Check Active Executors:**
```bash
bash bm.sh logs core | grep -i "task executor"
bash bm.sh logs core | grep -i "performance stats"
```

**Executor Lifecycle:**
- Created on-demand when campaign starts
- Runs until campaign completes
- Cleaned up after 30 minutes idle [core/internal/service/batch_mail/task_executor.go:80-91]()

**Cleanup Process:**
The `CleanupIdleExecutors` function runs every 10 minutes [core/internal/service/timers/timers.go:102-105]() to remove inactive executors and free memory.

### Rate Limiting

**Campaign Rate Limits:**

Each task executor has configurable rate limiting [core/internal/service/batch_mail/task_executor.go:515-523]():
- Default: `threads * 20 * 60` emails per minute
- Minimum: 1000 emails per minute
- Configured per campaign in `email_tasks.threads`

**Warmup Rate Limiting:**

For sender IP warmup, additional rate limits apply through the warmup system [core/internal/service/timers/timers.go:126-129]():
- Per-IP limits
- Per-provider limits
- Gradual increase over warmup period

### Worker Pool Sizing

**Default Pool Sizes:**
- Campaign tasks: 6 workers per task (configurable via `threads`)
- API mail queue: 20 workers [core/internal/service/batch_mail/api_mail_send.go:25]()
- Task executor pool: Pre-allocated with blocking submission

**Adjusting Pool Size:**

Modify in campaign configuration:
```sql
UPDATE email_tasks SET threads = 10 WHERE id = <task_id>;
```

Higher values increase parallel processing but also increase resource usage.

Sources: [core/internal/service/batch_mail/task_executor.go:80-91](), [core/internal/service/batch_mail/task_executor.go:278-299](), [core/internal/service/batch_mail/api_mail_send.go:19-30]()

## Security Administration

### IP Whitelisting

**Enable Console IP Whitelist:**
```bash
# In .env file
IP_WHITELIST_ENABLE=true

# Restart core service
bash bm.sh restart core
```

**Manage Whitelist:**
IP addresses are stored in `bm_console_ip_whitelist` table. Add entries via web interface or direct database:

```sql
-- Add IP to whitelist
INSERT INTO bm_console_ip_whitelist (ip, remark, create_time, active)
VALUES ('192.168.1.100', 'Office network', 1640000000, 1);

-- Remove IP
DELETE FROM bm_console_ip_whitelist WHERE ip = '192.168.1.100';
```

### Fail2Ban Integration

Fail2ban monitors access logs and automatically blocks suspicious IPs [core/internal/service/timers/timers.go:132]().

**Configuration:**
- Filter config: `conf/core/fail2ban/filter.d/`
- Jail config: `conf/core/fail2ban/jail.d/`
- Logs: `logs/fail2ban/`

**Check Banned IPs:**
```bash
docker exec core-billionmail fail2ban-client status
docker exec core-billionmail fail2ban-client status billionmail
```

**Unban IP:**
```bash
docker exec core-billionmail fail2ban-client set billionmail unbanip 192.168.1.100
```

### SafePath Access

The SafePath is a randomly generated URL segment that must be visited before accessing the admin console. This prevents unauthorized access attempts.

**SafePath Configuration:**
- Generated during installation: [install.sh:24]()
- Stored in `.env`: `SafePath=<random-8-chars>`
- Must be visited first: `http://YOUR_IP/SafePath`
- Then access console: `http://YOUR_IP/`

**Regenerate SafePath:**
```bash
# Generate new random SafePath
NEW_PATH=$(LC_ALL=C </dev/urandom tr -dc A-Za-z0-9 2> /dev/null | head -c 8)

# Update .env
sed -i "s/^SafePath=.*/SafePath=$NEW_PATH/" .env

# Restart core service
bash bm.sh restart core

# Notify admins of new SafePath
echo "New SafePath: $NEW_PATH"
```

Sources: [install.sh:24](), [env_init:6](), [core/internal/service/timers/timers.go:132]()

## Troubleshooting Quick Reference

Common administrative issues and their resolutions:

| Issue | Check | Solution |
|-------|-------|----------|
| Container won't start | `bash bm.sh logs <service>` | Check port conflicts, permissions |
| Web interface unavailable | `bash bm.sh ps` | Verify core container running |
| Emails not sending | `bash bm.sh logs postfix` | Check DNS, relay config, queue |
| Database connection error | `docker exec pgsql-billionmail pg_isready` | Restart PostgreSQL container |
| High memory usage | `docker stats` | Review active campaigns, restart |
| SSL certificate expired | `ls -l ssl/` | Trigger renewal or manually update |
| Task not processing | `bash bm.sh logs core \| grep task` | Check task status, restart core |
| Disk space full | `df -h` | Clean old logs, compress mail storage |

For detailed troubleshooting procedures, see [Troubleshooting](#10.2).

---

This administration guide covers the essential day-to-day operations of BillionMail. For specialized topics, refer to the child pages:
- [System Monitoring](#10.1) - Detailed monitoring and metrics
- [Troubleshooting](#10.2) - Diagnostic procedures and solutions
- [Backup & Recovery](#10.3) - Data protection procedures
- [System Updates](#10.4) - Detailed update procedures and rollback

Sources: [bm.sh:1-1400](), [update.sh:1-319](), [docker-compose.yml:1-223](), [core/internal/service/timers/timers.go:1-199]()

---

