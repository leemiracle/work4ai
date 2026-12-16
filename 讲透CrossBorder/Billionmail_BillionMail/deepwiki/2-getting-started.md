<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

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



This document guides you through the initial installation, deployment, and basic configuration of BillionMail. It covers system requirements, three installation methods, post-installation verification, and essential management operations.

For information about specific system configuration after installation, see [Initial Configuration](#2.2). For details on the management script commands, see [Management Scripts](#2.3).

---

## Purpose and Scope

BillionMail is a self-hosted email marketing and mail server platform that can be deployed in approximately 8 minutes. This guide covers:

- Pre-installation system requirements and port checks
- Three installation methods: automated script, Docker Compose, and aaPanel
- Environment variable configuration and credential generation
- Initial access to the web management interface
- Basic system management operations

This document does **not** cover domain configuration, DNS setup, or campaign creation—those topics are covered in subsequent sections of the wiki.

---

## System Requirements

### Supported Architectures

BillionMail supports the following CPU architectures:

| Architecture | Support Status |
|--------------|----------------|
| x86_64 (amd64) | ✅ Fully Supported |
| aarch64 (ARM64) | ✅ Fully Supported |
| 32-bit systems | ❌ Not Supported |

The installation script automatically detects the system architecture and validates compatibility at [install.sh:35-50]().

### Operating System Compatibility

BillionMail is tested and supported on:

- **Debian-based**: Ubuntu, Debian 8-12 (Jessie through Bookworm)
- **RedHat-based**: CentOS, RHEL, Fedora, Rocky Linux, AlmaLinux
- **Others**: Amazon Linux, OpenEuler, Anolis, TencentOS, UOS

The system uses the package manager detection logic at [install.sh:265-303]() to install required dependencies.

### Required Ports

The following ports must be available before installation:

| Port(s) | Service | Purpose |
|---------|---------|---------|
| 80 | HTTP | Web interface, Let's Encrypt challenges |
| 443 | HTTPS | Secure web interface |
| 25 | SMTP | Mail transfer |
| 465 | SMTPS | Secure SMTP (SSL) |
| 587 | Submission | Mail submission |
| 143 | IMAP | Mail retrieval |
| 993 | IMAPS | Secure IMAP (SSL) |
| 110 | POP3 | Mail retrieval |
| 995 | POP3S | Secure POP3 (SSL) |

Port availability is checked at [install.sh:202-226]() during installation. The script uses `ss` or `netstat` commands to detect port conflicts.

**Sources**: [install.sh:35-50](), [install.sh:202-226](), [install.sh:265-303]()

---

## Installation Methods

BillionMail offers three installation approaches, all producing identical deployments.

### Installation Method Decision Flow

```mermaid
flowchart TD
    Start["Start Installation"] --> HasDocker{"Docker\nInstalled?"}
    
    HasDocker -->|Yes| UseMethod2["Method 2:\nManual Docker Compose"]
    HasDocker -->|No| HasAAPanel{"Using\naaPanel?"}
    
    HasAAPanel -->|Yes| UseMethod3["Method 3:\naaPanel One-Click"]
    HasAAPanel -->|No| UseMethod1["Method 1:\nAutomated Script"]
    
    UseMethod1 --> InstallDocker["install.sh\nInstalls Docker"]
    InstallDocker --> GenerateEnv["Generate .env\nfrom env_init"]
    
    UseMethod2 --> CopyEnv["Copy env_init to .env\nManually edit"]
    
    UseMethod3 --> AAPanel["aaPanel GUI\nDocker Module"]
    
    GenerateEnv --> DockerCompose["docker-compose up -d"]
    CopyEnv --> DockerCompose
    AAPanel --> DockerCompose
    
    DockerCompose --> InitDB["Initialize PostgreSQL\nSchemas"]
    InitDB --> GenDKIM["Generate DKIM Keys\nfor mail.example.com"]
    GenDKIM --> DisplayInfo["Display Access URLs\nand Credentials"]
    DisplayInfo --> Complete["Installation Complete\n~8 minutes"]
```

**Sources**: [install.sh:1-30](), [README.md:27-68]()

---

### Method 1: Automated Script Installation (Recommended)

The automated script handles all dependencies, including Docker installation if needed.

**Command**:
```bash
cd /opt && git clone https://github.com/aaPanel/BillionMail && cd BillionMail && bash install.sh
```

**What the script does**:

1. **System validation** ([install.sh:35-56]()):
   - Checks for 64-bit architecture
   - Validates supported CPU architecture (x86_64/aarch64)
   - Verifies root privileges

2. **Dependency installation** ([install.sh:274-303]()):
   - Installs package managers (yum/apt-get)
   - Installs: wget, curl, tar, gzip, git, firewall tools, ca-certificates

3. **Docker setup** ([install.sh:535-800]()):
   - Detects if Docker is installed
   - Selects fastest Docker repository mirror
   - Installs Docker CE and docker-compose-plugin
   - Configures and starts Docker daemon

4. **Environment generation** ([install.sh:164-171]()):
   - Generates random credentials for PostgreSQL, Redis, admin account
   - Creates random SafePath for web access
   - Writes to `.env` file with 600 permissions

5. **Service deployment** ([docker-compose.yml:1-223]()):
   - Pulls container images: PostgreSQL 17.4, Redis 7.4.2, Postfix, Dovecot, Rspamd, RoundCube, Core (billionmail/core:4.8.6)
   - Creates billionmail-network (172.66.1.0/24)
   - Starts 7 services with health dependencies

6. **Firewall configuration** ([install.sh:887-950]()):
   - Opens required ports using ufw/firewalld/iptables
   - Configures default deny policy

**Installation time**: Approximately 8 minutes from clone to ready.

**Sources**: [install.sh:1-56](), [install.sh:274-303](), [install.sh:535-800](), [install.sh:887-950](), [docker-compose.yml:1-223]()

---

### Method 2: Manual Docker Compose

For environments where Docker is already installed and configured.

**Prerequisites**:
- Docker Engine 20.10+
- docker-compose-plugin or docker-compose standalone

**Commands**:
```bash
cd /opt && \
git clone https://github.com/aaPanel/BillionMail && \
cd BillionMail && \
cp env_init .env && \
docker compose up -d
```

**Required manual steps**:
1. Edit `.env` file to set:
   - `BILLIONMAIL_HOSTNAME` (default: mail.example.com)
   - `TZ` timezone (default: Etc/UTC)
   - Random passwords for `DBPASS`, `REDISPASS`, `ADMIN_PASSWORD`
   - `SafePath` for web access security

2. Ensure firewall rules allow required ports

The `.env` template is provided at [env_init:1-52]() with default values and documentation comments.

**Sources**: [README.md:65-68](), [env_init:1-52]()

---

### Method 3: aaPanel One-Click Installation

aaPanel provides a graphical interface for BillionMail installation.

**Steps**:
1. Install aaPanel: https://www.aapanel.com/new/download.html
2. Log in to aaPanel web interface
3. Navigate to Docker module
4. Select BillionMail from one-click installations
5. Configure basic settings in GUI
6. Click install

This method uses the same underlying installation process as Method 1 but provides a GUI for configuration.

**Sources**: [README.md:59-61]()

---

## Installation Process Deep Dive

### Container Service Architecture

```mermaid
graph TB
    subgraph "Installation Phase"
        Git["git clone"] --> EnvGen["Environment Generation"]
        EnvGen --> EnvFile[".env file<br/>Random credentials"]
    end
    
    subgraph "Docker Compose Services"
        direction TB
        
        EnvFile --> DC["docker-compose.yml"]
        
        DC --> PgSQL["pgsql-billionmail<br/>postgres:17.4-alpine<br/>172.66.1.x"]
        DC --> Redis["redis-billionmail<br/>redis:7.4.2-alpine<br/>172.66.1.x"]
        DC --> Rspamd["rspamd-billionmail<br/>billionmail/rspamd:1.2<br/>172.66.1.x"]
        DC --> Dovecot["dovecot-billionmail<br/>billionmail/dovecot:1.6<br/>ports: 143,993,110,995"]
        DC --> Postfix["postfix-billionmail<br/>billionmail/postfix:1.6<br/>ports: 25,465,587"]
        DC --> Webmail["webmail-billionmail<br/>roundcube:1.6.11-fpm-alpine<br/>172.66.1.x"]
        DC --> Core["core-billionmail<br/>billionmail/core:4.8.6<br/>ports: 80,443"]
        
        PgSQL --> InitSQL["Database Initialization<br/>Schema creation"]
        Rspamd --> DKIMGen["DKIM Key Generation<br/>/var/lib/rspamd/dkim/"]
        
        Core --> CoreApp["GoFrame HTTP Server<br/>Port 80/443"]
        CoreApp --> SafePath["SafePath route<br/>/{SafePath}/"]
    end
    
    subgraph "Volume Mounts"
        InitSQL --> PostgresVol["./postgresql-data/"]
        Redis --> RedisVol["./redis-data/"]
        Dovecot --> VmailVol["./vmail-data/"]
        Postfix --> PostfixVol["./postfix-data/"]
        Core --> CoreData["./core-data/"]
        Core --> SSLVol["./ssl/"]
    end
    
    subgraph "Network Configuration"
        DC --> Network["billionmail-network<br/>172.66.1.0/24<br/>bridge: br-billionmail"]
    end
```

**Sources**: [docker-compose.yml:1-223](), [install.sh:164-171]()

---

### Key Generated Credentials

During installation, the following credentials are randomly generated at [install.sh:24-27]():

| Variable | Length | Purpose |
|----------|--------|---------|
| `DBPASS` | 32 chars | PostgreSQL database password |
| `REDISPASS` | 32 chars | Redis authentication password |
| `ADMIN_USERNAME` | 8 chars | Web interface admin username |
| `ADMIN_PASSWORD` | 8 chars | Web interface admin password |
| `SafePath` | 8 chars | Hidden entry point for web access |

These are written to `DBPASS_file.pl` (with 600 permissions) and `.env` for Docker Compose to consume.

The SafePath mechanism provides security by obscurity—the management interface is only accessible at `https://your-ip/{SafePath}`, not at the root URL. This is configured in the core application at [core/manifest/config/config.yaml:1-79]().

**Sources**: [install.sh:24-27](), [install.sh:164-171](), [core/manifest/config/config.yaml:1-79]()

---

## Post-Installation Access

### Retrieving Access Information

After installation completes, access credentials are displayed automatically. To retrieve them again:

```bash
bm default
```

This command executes the `Default_info()` function at [bm.sh:498-581](), which displays:

- **Internet IPv4 Address**: `https://<public-ip>/{SafePath}`
- **Internet IPv6 Address**: `https://[ipv6-addr]/{SafePath}` (if available)
- **Internal Address**: `https://<local-ip>/{SafePath}`
- **Domain Address**: `https://<domain>/{SafePath}` (if domain configured)
- **Username**: Value of `$ADMIN_USERNAME` from `.env`
- **Password**: Value of `$ADMIN_PASSWORD` from `.env`

### Initial Login Flow

```mermaid
sequenceDiagram
    participant Browser
    participant Firewall
    participant CoreApp as "core-billionmail<br/>GoFrame Server"
    participant SafePathMW as "SafePath Middleware"
    participant AuthMW as "JWT Auth Middleware"
    participant LoginCtrl as "Login Controller"
    participant PgSQL as "PostgreSQL"
    participant Redis
    
    Browser->>Firewall: HTTPS GET /{SafePath}
    Note over Firewall: Ports 80,443 open
    
    Firewall->>CoreApp: Forward to :443
    CoreApp->>SafePathMW: Check SafePath visited
    
    alt SafePath not visited
        SafePathMW-->>Browser: 404 Not Found
    else SafePath visited
        SafePathMW->>CoreApp: Set safepath_visited cookie
        CoreApp-->>Browser: Serve Vue.js SPA
    end
    
    Browser->>CoreApp: POST /api/login<br/>{username, password}
    CoreApp->>AuthMW: Skip (public route)
    CoreApp->>LoginCtrl: Validate credentials
    LoginCtrl->>PgSQL: Query Account table
    PgSQL-->>LoginCtrl: User record
    
    LoginCtrl->>LoginCtrl: Verify password hash
    LoginCtrl->>PgSQL: Query account_roles
    PgSQL-->>LoginCtrl: Role assignments
    
    LoginCtrl->>Redis: Cache roles (20s TTL)
    LoginCtrl->>LoginCtrl: Generate JWT tokens<br/>HS256 signing
    
    LoginCtrl-->>Browser: Access Token (24h)<br/>Refresh Token (7d)
    
    Browser->>CoreApp: API requests with<br/>Authorization: Bearer {token}
    CoreApp->>AuthMW: Validate JWT
    AuthMW->>Redis: Load cached roles
    AuthMW->>CoreApp: Authorized request
```

**Sources**: [bm.sh:498-581](), [core/manifest/config/config.yaml:28-33]()

---

### Web Interface Structure

The web management interface is served from [core/manifest/config/config.yaml:15]():

| Path | Purpose |
|------|---------|
| `/{SafePath}` | Main entry point (Vue.js SPA) |
| `/{SafePath}/#/` | Dashboard |
| `/{SafePath}/#/campaigns` | Campaign management |
| `/{SafePath}/#/contacts` | Contact/group management |
| `/{SafePath}/#/templates` | Email templates |
| `/{SafePath}/#/domains` | Domain configuration |
| `/roundcube/` | RoundCube webmail (PHP-FPM) |

Static files are served from `public/dist` at [core/manifest/config/config.yaml:15]().

**Sources**: [core/manifest/config/config.yaml:14-16](), [docker-compose.yml:144-173]()

---

## Environment Variables Reference

The `.env` file controls all service configurations. Key variables:

### Service Credentials
```bash
DBNAME=billionmail
DBUSER=billionmail
DBPASS=<generated-32-chars>  # PostgreSQL password
REDISPASS=<generated-32-chars>  # Redis password
```

### Admin Account
```bash
ADMIN_USERNAME=<generated-8-chars>
ADMIN_PASSWORD=<generated-8-chars>
SafePath=<generated-8-chars>  # Web access path
```

### Service Ports
```bash
HTTP_PORT=80
HTTPS_PORT=443
SMTP_PORT=25
SMTPS_PORT=465
SUBMISSION_PORT=587
IMAP_PORT=143
IMAPS_PORT=993
POP_PORT=110
POPS_PORT=995
```

### System Configuration
```bash
BILLIONMAIL_HOSTNAME=mail.example.com  # Postfix myhostname
TZ=Etc/UTC  # Timezone (see Wikipedia tz database)
IPV4_NETWORK=172.66.1  # Docker subnet (172.66.1.0/24)
RETENTION_DAYS=7  # Log rotation retention
FAIL2BAN_INIT=y  # Enable fail2ban on first start
IP_WHITELIST_ENABLE=false  # Restrict console access by IP
```

These are consumed by docker-compose.yml at [docker-compose.yml:10-14](), [docker-compose.yml:33-35](), [docker-compose.yml:198-199]().

**Sources**: [env_init:1-52](), [docker-compose.yml:10-14](), [docker-compose.yml:33-35]()

---

## Service Health Verification

### Container Status Check

```bash
docker-compose ps
```

Expected output shows 7 services running:

| Service | Status | Ports |
|---------|--------|-------|
| billionmail-pgsql-billionmail-1 | Up | 127.0.0.1:25432->5432 |
| billionmail-redis-billionmail-1 | Up | 127.0.0.1:26379->6379 |
| billionmail-rspamd-billionmail-1 | Up | (internal) |
| billionmail-dovecot-billionmail-1 | Up | 143,993,110,995 |
| billionmail-postfix-billionmail-1 | Up | 25,465,587 |
| billionmail-webmail-billionmail-1 | Up | (internal) |
| billionmail-core-billionmail-1 | Up | 80,443 |

### Service Dependency Chain

```mermaid
graph TD
    Start["Installation Complete"] --> CheckDocker["Check Docker Status"]
    CheckDocker --> PgSQL["pgsql-billionmail<br/>Starts first"]
    
    PgSQL --> Redis["redis-billionmail<br/>Independent start"]
    Redis --> Rspamd["rspamd-billionmail<br/>Depends: redis"]
    
    PgSQL --> Dovecot["dovecot-billionmail<br/>Depends: pgsql, redis"]
    PgSQL --> Postfix["postfix-billionmail<br/>Depends: pgsql"]
    
    Dovecot --> Webmail["webmail-billionmail<br/>Depends: dovecot, postfix"]
    Postfix --> Webmail
    PgSQL --> Webmail
    
    PgSQL --> Core["core-billionmail<br/>Depends: pgsql"]
    
    Core --> WebAccess["Web Interface Accessible"]
    Postfix --> MailService["Mail Service Ready"]
    Dovecot --> MailService
    Rspamd --> MailService
```

**Sources**: [docker-compose.yml:46-47](), [docker-compose.yml:66-69](), [docker-compose.yml:109-111](), [docker-compose.yml:147-150](), [docker-compose.yml:178-179]()

---

### Log Inspection

View service logs:

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f core-billionmail
docker-compose logs -f postfix-billionmail
```

Log files are also available on the host:
- Core application: `./logs/core/`
- Postfix: `./logs/postfix/mail.log`
- Dovecot: `./logs/dovecot/mail.log`
- Rspamd: `./logs/rspamd/rspamd.log`
- Access logs: `./logs/access-{date}.log`
- Error logs: `./logs/error-{date}.log`

Log rotation is configured at [core/manifest/config/config.yaml:36-42]() with daily rotation.

**Sources**: [docker-compose.yml:118](), [docker-compose.yml:76](), [docker-compose.yml:57](), [docker-compose.yml:192-193](), [core/manifest/config/config.yaml:36-42]()

---

## Basic Management Operations

### The bm.sh Management Script

After installation, the `bm` command is symlinked to `/usr/bin/bm` for system-wide access (configured at [update.sh:279]()).

### Common Management Commands

| Command | Purpose | Function Reference |
|---------|---------|-------------------|
| `bm help` | Display all available commands | [bm.sh:1-end]() |
| `bm default` | Show access URLs and credentials | [bm.sh:498-581]() |
| `bm show-record` | Display DNS records for domain | [bm.sh:271-321]() |
| `bm update` | Pull latest code and rebuild | [bm.sh:475-495]() |
| `bm restart [service]` | Restart specific service | [bm.sh:82-119]() |
| `bm logs [service]` | View service logs | [bm.sh:122-154]() |
| `bm add-domain <domain>` | Add mail domain | [bm.sh:338-357]() |
| `bm del-domain <domain>` | Remove mail domain | [bm.sh:359-375]() |
| `bm add-email <email>` | Create mailbox | [bm.sh:378-454]() |
| `bm del-email <email>` | Remove mailbox | [bm.sh:457-473]() |
| `bm modify-https-port <port>` | Change HTTPS port | [bm.sh:642-639]() |

### Service Names for bm Commands

The script recognizes these service aliases at [bm.sh:82-119]():

| Alias | Resolves To |
|-------|-------------|
| `core`, `manage` | core-billionmail |
| `postfix`, `postfix-billionmail` | postfix-billionmail |
| `dovecot`, `dovecot-billionmail` | dovecot-billionmail |
| `rspamd`, `rspamd-billionmail` | rspamd-billionmail |
| `pgsql`, `postgres` | pgsql-billionmail |
| `redis` | redis-billionmail |
| `webmail`, `roundcube` | webmail-billionmail |

**Sources**: [bm.sh:1-581](), [bm.sh:82-119](), [bm.sh:338-454](), [update.sh:279]()

---

## Configuration File Locations

### Docker Compose Generated Directories

After first run, these directories are created in the installation directory:

| Directory | Purpose | Volume Mount |
|-----------|---------|--------------|
| `postgresql-data/` | PostgreSQL database files | [docker-compose.yml:8]() |
| `redis-data/` | Redis persistence | [docker-compose.yml:28]() |
| `vmail-data/` | Mail storage (Maildir format) | [docker-compose.yml:79]() |
| `postfix-data/` | Postfix queue and spool | [docker-compose.yml:120]() |
| `rspamd-data/` | DKIM keys, statistics | [docker-compose.yml:56]() |
| `webmail-data/` | RoundCube data | [docker-compose.yml:152]() |
| `core-data/` | Application runtime data | [docker-compose.yml:194]() |
| `ssl/` | Let's Encrypt certificates | [docker-compose.yml:77]() |
| `ssl-self-signed/` | Self-signed cert fallback | [docker-compose.yml:78]() |
| `logs/` | All service logs | [docker-compose.yml:192]() |
| `conf/` | Service configurations | [docker-compose.yml:191]() |

### Configuration Files

| File | Purpose | Service |
|------|---------|---------|
| `conf/postfix/main.cf` | Postfix main configuration | postfix-billionmail |
| `conf/postfix/master.cf` | Postfix service definitions | postfix-billionmail |
| `conf/dovecot/dovecot.conf` | Dovecot main configuration | dovecot-billionmail |
| `conf/rspamd/local.d/dkim_signing.conf` | DKIM configuration (auto-generated) | rspamd-billionmail |
| `conf/core/fail2ban/jail.d/` | Fail2ban rules | core-billionmail |

Postfix configuration is visible at [conf/postfix/main.cf:1-73]() and includes SQL query maps for virtual domains, mailboxes, and aliases.

**Sources**: [docker-compose.yml:8](), [docker-compose.yml:28](), [docker-compose.yml:79](), [docker-compose.yml:113-114](), [docker-compose.yml:73-74](), [conf/postfix/main.cf:1-73]()

---

## Firewall Configuration

### Automatic Firewall Setup

The installation script detects and configures the appropriate firewall at [install.sh:887-950]():

**For Debian/Ubuntu (ufw)**:
```bash
ufw allow 22/tcp   # SSH
ufw allow 80/tcp   # HTTP
ufw allow 443/tcp  # HTTPS
ufw allow 25/tcp   # SMTP
ufw allow 465/tcp  # SMTPS
ufw allow 587/tcp  # Submission
# ... and other mail ports
```

**For RHEL/CentOS (firewalld)**:
```bash
firewall-cmd --permanent --zone=public --add-port=80/tcp
firewall-cmd --permanent --zone=public --add-port=443/tcp
# ... and other ports
firewall-cmd --reload
```

### Cloud Provider Security Groups

If installing on cloud infrastructure (AWS, Azure, GCP, etc.), you must **manually configure security groups** to allow the required ports. The installation script cannot modify cloud security groups.

**Sources**: [install.sh:887-950]()

---

## Troubleshooting Installation Issues

### Docker Installation Failures

If Docker installation fails at [install.sh:535-800](), the script attempts:

1. **Repository mirror selection**: Tests multiple mirrors (download.docker.com, mirrors.aliyun.com, mirrors.ustc.edu.cn) and selects the fastest at [install.sh:309-370]()

2. **Binary fallback**: If package installation fails, installs Docker from static binaries at [install.sh:803-842]()

3. **Service start retry**: Waits 100 seconds and retries Docker daemon start at [install.sh:423-434]()

### Port Conflicts

If port checks fail at [install.sh:218-224](), the installation stops. Resolution:

```bash
# Identify process using port
ss -tlnp | grep :80
ss -tlnp | grep :25

# Stop conflicting service
systemctl stop <service-name>

# Re-run installation
bash install.sh
```

### LXC Container Warnings

When installing in LXC containers, a warning appears at [install.sh:241-262]() because:
- Docker may not correctly detect CPU cores
- This can cause high load when nginx runs
- LXC containers must enable "Unprivileged container" and "nesting"

**Sources**: [install.sh:309-370](), [install.sh:803-842](), [install.sh:218-224](), [install.sh:241-262]()

---

## System Update Process

### Update Workflow

```mermaid
flowchart TD
    Start["bm update"] --> CheckScript["Check update.sh MD5"]
    
    CheckScript -->|Changed| RerunScript["Re-execute update.sh"]
    CheckScript -->|Unchanged| CommitLocal["git commit local changes"]
    
    CommitLocal --> GitFetch["git fetch origin"]
    GitFetch --> GitMerge["git merge -Xtheirs"]
    
    GitMerge -->|Success| UpdateEnv["Update .env<br/>Add new variables"]
    GitMerge -->|Conflicts| ResolveAuto["Auto-resolve conflicts"]
    
    ResolveAuto --> UpdateEnv
    
    UpdateEnv --> DockerDown["docker-compose down"]
    DockerDown --> DockerPull["docker-compose pull"]
    DockerPull --> DockerUp["docker-compose up -d"]
    
    DockerUp --> Complete["Update Complete"]
```

The update process is implemented in [update.sh:189-319]() and uses git merge strategy `--theirs` (or `--ours` with flag) to handle conflicts.

**Update command**:
```bash
bm update
# or directly
./update.sh
```

**Merge strategy options** at [update.sh:38-53]():
- Default (`--theirs`): Remote changes override local modifications
- With `--ours` flag: Local changes override remote updates

### What Gets Updated

1. **Code**: Latest from GitHub main branch
2. **Container images**: Pulls new versions if available
3. **Environment variables**: Adds new variables to `.env` at [update.sh:284-292]()
4. **Configurations**: Merges with conflict resolution

**Local modifications preserved**:
- `.env` file (merged with new defaults)
- `core-data/` directory
- `ssl/` certificates
- `logs/` (not tracked in git per [.gitignore:15]())

**Sources**: [update.sh:189-319](), [update.sh:284-292](), [bm.sh:475-495](), [.gitignore:1-38]()

---

## Next Steps

After completing installation and verification:

1. **Configure your first domain**: See [Adding & Configuring Domains](#5.1) for domain setup, DNS records, and DKIM configuration

2. **Set up SSL certificates**: See [SSL/TLS Certificates](#5.3) for Let's Encrypt integration

3. **Create contact groups**: See [Contact & Group Management](#4.2) for importing and organizing recipients

4. **Design email templates**: See [Template System](#4.3) for creating reusable campaign templates

5. **Launch your first campaign**: See [Campaign Creation & Management](#4.1) for creating and sending email tasks

6. **Monitor deliverability**: See [Statistics & Analytics](#4.6) for tracking open rates, clicks, and bounces

---

## Summary

You now have a fully functional BillionMail installation with:

- ✅ 7 containerized services running on Docker
- ✅ PostgreSQL database with initialized schema
- ✅ Redis for caching and session management
- ✅ Postfix/Dovecot for SMTP/IMAP mail service
- ✅ Rspamd for spam filtering and DKIM signing
- ✅ RoundCube webmail interface
- ✅ GoFrame-based web management interface
- ✅ Self-signed SSL certificate (ready for Let's Encrypt upgrade)
- ✅ Firewall rules configured for all required ports
- ✅ Management tools (`bm` command) for system operations

The system is ready to receive domains, create mailboxes, and send email campaigns. Proceed to [Initial Configuration](#2.2) for post-installation domain and DNS setup.

---

