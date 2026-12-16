<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 6 Mail Server Infrastructure · fetched 2026-11-17 -->

# Mail Server Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bm.sh](bm.sh)
- [conf/postfix/main.cf](conf/postfix/main.cf)
- [core/api/relay/relay.go](core/api/relay/relay.go)
- [core/api/relay/v1/relay.go](core/api/relay/v1/relay.go)
- [core/data/example_recipients.txt](core/data/example_recipients.txt)
- [core/go-build.sh](core/go-build.sh)
- [core/internal/controller/mail_services/mail_services.go](core/internal/controller/mail_services/mail_services.go)
- [core/internal/controller/relay/relay.go](core/internal/controller/relay/relay.go)
- [core/internal/controller/relay/relay_v1_create_relay_config.go](core/internal/controller/relay/relay_v1_create_relay_config.go)
- [core/internal/controller/relay/relay_v1_delete_relay_config.go](core/internal/controller/relay/relay_v1_delete_relay_config.go)
- [core/internal/controller/relay/relay_v1_list_relay_configs.go](core/internal/controller/relay/relay_v1_list_relay_configs.go)
- [core/internal/controller/relay/relay_v1_test_smtp_connection.go](core/internal/controller/relay/relay_v1_test_smtp_connection.go)
- [core/internal/controller/relay/relay_v1_update_relay_config.go](core/internal/controller/relay/relay_v1_update_relay_config.go)
- [core/internal/model/entity/bm_relay.go](core/internal/model/entity/bm_relay.go)
- [core/internal/service/database_initialization/smtp_relay.go](core/internal/service/database_initialization/smtp_relay.go)
- [core/internal/service/mail_boxes/update_used_space.go](core/internal/service/mail_boxes/update_used_space.go)
- [core/internal/service/relay/config_sync.go](core/internal/service/relay/config_sync.go)
- [core/internal/service/relay/smtp_connection_helper.go](core/internal/service/relay/smtp_connection_helper.go)
- [core/internal/service/warmup/sender_ip_mail_provider.go](core/internal/service/warmup/sender_ip_mail_provider.go)
- [core/internal/service/warmup/sender_ip_warmup.go](core/internal/service/warmup/sender_ip_warmup.go)
- [core/manifest/config/config.yaml](core/manifest/config/config.yaml)
- [docker-compose.yml](docker-compose.yml)
- [env_init](env_init)
- [install.sh](install.sh)
- [ssl-self-signed/cert.pem](ssl-self-signed/cert.pem)
- [ssl-self-signed/key.pem](ssl-self-signed/key.pem)
- [update.sh](update.sh)

</details>



## Purpose and Scope

This document provides detailed technical documentation of BillionMail's mail server infrastructure, covering the three core mail services (Postfix, Dovecot, and Rspamd) and their integration. It explains the Docker containerization, configuration files, virtual domain management, SMTP relay functionality, and mail storage architecture.

For information about adding and managing email domains, see [Domain Management](#5). For SSL/TLS certificate configuration details, see [SSL/TLS Certificates](#5.3). For domain-specific IP routing, see [Multi-IP Domain Configuration](#5.4).

---

## Architecture Overview

BillionMail's mail server infrastructure consists of three primary services running as Docker containers, orchestrated through `docker-compose.yml`:

1. **Postfix MTA** - Handles SMTP mail sending and receiving
2. **Dovecot** - Provides IMAP/POP3 access to mailboxes  
3. **Rspamd** - Performs spam filtering and DKIM signing

These services integrate with PostgreSQL for virtual domain/mailbox data, Redis for caching, and the host filesystem for persistent mail storage.

```mermaid
graph TB
    subgraph "Mail Server Infrastructure"
        Postfix["postfix-billionmail<br/>Image: billionmail/postfix:1.6<br/>Ports: 25, 465, 587"]
        Dovecot["dovecot-billionmail<br/>Image: billionmail/dovecot:1.6<br/>Ports: 143, 993, 110, 995"]
        Rspamd["rspamd-billionmail<br/>Image: billionmail/rspamd:1.2<br/>Port: 11332 (milter)"]
    end
    
    subgraph "Data Layer"
        PgSQL[("PostgreSQL<br/>Virtual Domains<br/>Mailboxes<br/>Aliases")]
        Redis[("Redis<br/>Cache<br/>Sessions")]
    end
    
    subgraph "Storage Layer"
        VmailData["/vmail-data/<br/>Maildir Storage"]
        PostfixData["/postfix-data/<br/>Queue"]
        RspamdData["/rspamd-data/<br/>DKIM Keys<br/>Statistics"]
        Logs["/logs/<br/>Mail Logs"]
        SSL["/ssl/<br/>Certificates"]
    end
    
    subgraph "External"
        EmailClients["Email Clients<br/>SMTP/IMAP/POP3"]
        Internet["Internet<br/>Mail Servers"]
        Core["core-billionmail<br/>Configuration Management"]
    end
    
    EmailClients -->|"SMTP (25,465,587)"| Postfix
    EmailClients -->|"IMAP (143,993)"| Dovecot
    EmailClients -->|"POP3 (110,995)"| Dovecot
    
    Postfix -->|"Milter Protocol"| Rspamd
    Postfix -->|"LMTP:26"| Dovecot
    Postfix -->|"SASL Auth"| Dovecot
    Postfix --> Internet
    Internet --> Postfix
    
    Postfix --> PgSQL
    Dovecot --> PgSQL
    Rspamd --> Redis
    
    Postfix -.-> PostfixData
    Postfix -.-> Logs
    Dovecot -.-> VmailData
    Dovecot -.-> Logs
    Rspamd -.-> RspamdData
    Rspamd -.-> Logs
    
    Core -->|"Configure"| Postfix
    Core -->|"Configure"| Dovecot
    Core -->|"Configure"| Rspamd
    
    Postfix -.-> SSL
    Dovecot -.-> SSL
```

**Sources:**
- [docker-compose.yml:106-142]()
- [docker-compose.yml:64-104]()
- [docker-compose.yml:43-62]()

---

## Docker Container Configuration

### Container Definitions

The mail services are defined in `docker-compose.yml` with specific networking, volume mounts, and environment variables:

| Service | Image | Hostname | Network IP | Key Capabilities |
|---------|-------|----------|------------|------------------|
| `postfix-billionmail` | `billionmail/postfix:1.6` | `postfix` | `172.66.1.100` (default) | `NET_BIND_SERVICE` |
| `dovecot-billionmail` | `billionmail/dovecot:1.6` | `dovecot` | Dynamic | `NET_BIND_SERVICE` |
| `rspamd-billionmail` | `billionmail/rspamd:1.2` | `rspamd` | Dynamic | None |

### Network Configuration

All mail services run on the `billionmail-network` Docker bridge network with subnet `172.66.1.0/24` (configurable via `IPV4_NETWORK` environment variable).

```mermaid
graph LR
    subgraph "billionmail-network (172.66.1.0/24)"
        Core["core-billionmail<br/>172.66.1.2"]
        PgSQL["pgsql-billionmail<br/>172.66.1.3:5432"]
        Redis["redis-billionmail<br/>172.66.1.4:6379"]
        Postfix["postfix-billionmail<br/>172.66.1.100"]
        Dovecot["dovecot-billionmail<br/>Dynamic IP"]
        Rspamd["rspamd-billionmail<br/>Dynamic IP"]
    end
    
    HostNetwork["Host Network<br/>Public IP"] -->|"Port Mapping"| Core
    HostNetwork -->|"Port Mapping"| Postfix
    HostNetwork -->|"Port Mapping"| Dovecot
    
    Postfix -->|"5432"| PgSQL
    Postfix -->|"6379"| Redis
    Postfix -->|"11332"| Rspamd
    Postfix -->|"26 (LMTP)"| Dovecot
    Postfix -->|"10002 (SASL)"| Dovecot
    
    Dovecot --> PgSQL
    Dovecot --> Redis
    
    Rspamd --> Redis
```

### Volume Mounts

Each mail service has specific volume mounts for configuration, data persistence, and shared resources:

**Postfix:**
- `./conf/postfix/main.cf:/etc/postfix/main.cf` - Main configuration
- `./conf/postfix/master.cf:/etc/postfix/master.cf` - Service definitions
- `./conf/postfix/sql/:/etc/postfix/sql/` - PostgreSQL lookup tables
- `./logs/postfix/:/var/log/mail/` - Mail logs
- `./ssl/:/etc/ssl/mail/` - TLS certificates
- `./postfix-data/:/var/spool/postfix/` - Mail queue
- `./postgresql-socket:/var/run/postgresql` - Unix socket for PostgreSQL

**Dovecot:**
- `./conf/dovecot/dovecot.conf:/etc/dovecot/dovecot.conf` - Main configuration
- `./conf/dovecot/conf.d/:/etc/dovecot/conf.d/` - Configuration fragments
- `./vmail-data/:/var/vmail/` - Maildir storage
- `./logs/dovecot/:/var/log/mail/` - Mail logs
- `./ssl/:/etc/ssl/mail/` - TLS certificates
- `./rspamd-data/:/var/lib/rspamd/` - Shared DKIM keys

**Rspamd:**
- `./conf/rspamd/local.d/:/etc/rspamd/local.d/` - Local configuration overrides
- `./rspamd-data/:/var/lib/rspamd/` - DKIM keys and statistics
- `./logs/rspamd/:/var/log/rspamd/` - Service logs

**Sources:**
- [docker-compose.yml:106-142]()
- [docker-compose.yml:64-104]()
- [docker-compose.yml:43-62]()
- [docker-compose.yml:213-222]()

---

## Postfix MTA Configuration

### Main Configuration Structure

Postfix is configured through `conf/postfix/main.cf` as the primary Mail Transfer Agent (MTA). The configuration integrates virtual domain support via PostgreSQL, SASL authentication through Dovecot, and content filtering through Rspamd.

```mermaid
graph TB
    subgraph "Postfix Configuration Files"
        MainCf["main.cf<br/>Core Configuration"]
        MasterCf["master.cf<br/>Service Definitions"]
        SqlDir["sql/<br/>PostgreSQL Lookups"]
        ConfDir["conf/<br/>Dynamic Config"]
    end
    
    subgraph "Virtual Domain Lookup"
        VirtualDomains["pgsql_virtual_domains_maps.cf"]
        VirtualMailbox["pgsql_virtual_mailbox_maps.cf"]
        VirtualAlias["pgsql_virtual_alias_maps.cf"]
        AliasDomain["pgsql_virtual_alias_domain_maps.cf"]
        AliasCatchall["pgsql_virtual_alias_domain_catchall_maps.cf"]
    end
    
    subgraph "SMTP Relay Configuration"
        SenderRelayMaps["sender_relay_maps_primary<br/>Hash Map"]
        SaslPasswd["sasl_passwd_primary<br/>Relay Credentials"]
        TransportMaps["pgsql_sender_transport_maps.cf"]
    end
    
    MainCf --> VirtualDomains
    MainCf --> VirtualMailbox
    MainCf --> VirtualAlias
    MainCf --> AliasDomain
    MainCf --> AliasCatchall
    
    MainCf --> SenderRelayMaps
    MainCf --> SaslPasswd
    MainCf --> TransportMaps
    
    SqlDir --> VirtualDomains
    SqlDir --> VirtualMailbox
    SqlDir --> VirtualAlias
    SqlDir --> AliasDomain
    SqlDir --> AliasCatchall
    SqlDir --> TransportMaps
    
    ConfDir --> SenderRelayMaps
    ConfDir --> SaslPasswd
```

### Key Configuration Parameters

The following parameters are defined in `conf/postfix/main.cf`:

**Virtual Domain Configuration:**
- `virtual_mailbox_domains = pgsql:/etc/postfix/sql/pgsql_virtual_domains_maps.cf` - Queries the `domain` table
- `virtual_mailbox_maps` - Maps email addresses to mailbox locations via PostgreSQL
- `virtual_alias_maps` - Handles email aliases and catchall addresses
- `virtual_transport = lmtp:inet:dovecot:26` - Delivers mail to Dovecot via LMTP

**SASL Authentication:**
- `smtpd_sasl_type = dovecot` - Uses Dovecot for SMTP authentication
- `smtpd_sasl_path = inet:dovecot:10002` - Connects to Dovecot's authentication service
- `smtpd_sasl_auth_enable = yes` - Enables SASL authentication

**Milter Integration:**
- `smtpd_milters = inet:rspamd:11332` - Routes outbound mail through Rspamd
- `non_smtpd_milters = inet:rspamd:11332` - Routes locally-submitted mail through Rspamd
- `milter_protocol = 6` - Uses Milter protocol version 6
- `milter_default_action = accept` - Accepts mail if milter fails

**TLS/SSL Configuration:**
- `smtpd_tls_cert_file = /etc/ssl/mail/cert.pem` - Default certificate
- `smtpd_tls_key_file = /etc/ssl/mail/key.pem` - Default private key
- `tls_server_sni_maps = hash:/etc/postfix/conf/vmail_ssl.map` - SNI certificate mapping
- `smtpd_tls_security_level = may` - Opportunistic TLS for receiving
- `smtp_tls_security_level = may` - Opportunistic TLS for sending

**Sources:**
- [conf/postfix/main.cf:1-73]()

### Service Definitions (master.cf)

The `master.cf` file defines SMTP services and their parameters. Dynamic relay configurations are managed through marker blocks:

```
# BEGIN BILLIONMAIL RELAY CONFIG - DO NOT EDIT THIS MARKER
smtp_relay_example_com unix - - n - - smtp
  -o smtp_helo_name=mail.example.com
  -o smtp_tls_wrappermode=yes
  -o smtp_tls_security_level=encrypt
  -o smtp_sasl_auth_enable=yes
# END BILLIONMAIL RELAY CONFIG - DO NOT EDIT THIS MARKER
```

Each relay configuration creates a dedicated SMTP transport service with custom TLS and authentication settings based on the relay configuration stored in `bm_relay_config` table.

**Sources:**
- [core/internal/service/relay/config_sync.go:465-582]()

### PostgreSQL Lookup Tables

Postfix queries PostgreSQL for virtual domain and mailbox information through configuration files in `conf/postfix/sql/`:

- **pgsql_virtual_domains_maps.cf** - Returns domains from `domain` table where `active=1`
- **pgsql_virtual_mailbox_maps.cf** - Maps `username` to maildir path from `mailbox` table
- **pgsql_virtual_alias_maps.cf** - Queries `alias` table for email forwarding rules
- **pgsql_virtual_alias_domain_maps.cf** - Handles alias domain mappings
- **pgsql_virtual_alias_domain_catchall_maps.cf** - Implements catchall addresses
- **pgsql_sender_transport_maps.cf** - Routes mail based on sender domain to specific SMTP relays or multi-IP transports

**Sources:**
- [conf/postfix/main.cf:49-51]()
- [core/internal/service/relay/config_sync.go:409-462]()

### Dynamic Configuration Management

The core application manages Postfix configuration through the `relay` service module. Configuration synchronization occurs when:

1. Relay configurations are created, updated, or deleted
2. Domain mappings are modified
3. The system performs initial setup checks

Key functions:
- `SyncRelayConfigsToPostfix(ctx)` - Updates relay configuration files and reloads Postfix
- `updatePostfixMasterCf(ctx, configs)` - Generates SMTP service definitions in `master.cf`
- `generateRelayPwdFiles(ctx, configs)` - Creates SASL password maps
- `reloadPostfixConfigs(ctx)` - Executes `postmap` and `postfix reload` commands via Docker API

**Sources:**
- [core/internal/service/relay/config_sync.go:409-462]()
- [core/internal/service/relay/config_sync.go:464-582]()
- [core/internal/service/relay/config_sync.go:584-628]()
- [core/internal/service/relay/config_sync.go:630-696]()

---

## Dovecot IMAP/POP3 Configuration

### Service Overview

Dovecot provides mailbox access via IMAP and POP3 protocols, authenticates SMTP connections for Postfix, and manages mail storage in Maildir format. It runs as the `dovecot-billionmail` container with the following exposed ports:

| Port | Protocol | Encryption | Configuration |
|------|----------|------------|---------------|
| 143 | IMAP | STARTTLS | `IMAP_PORT` environment variable |
| 993 | IMAPS | SSL/TLS | `IMAPS_PORT` environment variable |
| 110 | POP3 | STARTTLS | `POP_PORT` environment variable |
| 995 | POP3S | SSL/TLS | `POPS_PORT` environment variable |

Additionally, Dovecot exposes internal services:
- Port 26: LMTP (Local Mail Transfer Protocol) for receiving mail from Postfix
- Port 10002: SASL authentication service for Postfix SMTP authentication

### Configuration Structure

Dovecot configuration is split across multiple files:

```mermaid
graph TB
    MainConf["dovecot.conf<br/>Main Configuration"]
    ConfD["conf.d/<br/>Configuration Fragments"]
    
    MainConf --> ConfD
    
    ConfD --> Auth["10-auth.conf<br/>Authentication"]
    ConfD --> Mail["10-mail.conf<br/>Mail Location"]
    ConfD --> Master["10-master.conf<br/>Services"]
    ConfD --> SSL["10-ssl.conf<br/>TLS Certificates"]
    ConfD --> Logging["10-logging.conf<br/>Log Settings"]
    
    SqlConf["dovecot-sql.conf.ext<br/>PostgreSQL Queries"]
    
    Auth --> SqlConf
```

**Key Configuration Elements:**

**Mail Storage:**
- Mail location: `maildir:/var/vmail/%d/%n/` (domain/username structure)
- Virtual user: `vmail` (UID/GID for mail storage)
- Quota support enabled with PostgreSQL backend

**Authentication:**
- Connects to PostgreSQL for user credential verification
- Supports MD5-CRYPT password hashing
- Password query: `SELECT username, password FROM mailbox WHERE username='%u' AND active=1`

**Services:**
- LMTP service on port 26 for mail delivery from Postfix
- SASL authentication service on port 10002 for Postfix
- IMAP/POP3 services with SSL/TLS support

**Sources:**
- [docker-compose.yml:64-104]()
- [core/internal/service/mail_boxes/update_used_space.go:30-129]()

### Integration with Postfix

Dovecot serves two critical functions for Postfix:

1. **Mail Delivery (LMTP)**: Postfix forwards incoming mail to Dovecot via `virtual_transport = lmtp:inet:dovecot:26`
2. **SMTP Authentication (SASL)**: Postfix delegates SMTP authentication to Dovecot via `smtpd_sasl_path = inet:dovecot:10002`

```mermaid
sequenceDiagram
    participant Client as Email Client
    participant Postfix as Postfix SMTP
    participant Dovecot as Dovecot
    participant PgSQL as PostgreSQL
    
    Client->>Postfix: SMTP AUTH LOGIN
    Postfix->>Dovecot: Forward auth request (port 10002)
    Dovecot->>PgSQL: Query mailbox credentials
    PgSQL-->>Dovecot: Return user/password
    Dovecot-->>Postfix: Auth success/failure
    Postfix-->>Client: 235 Authentication successful
    
    Client->>Postfix: MAIL FROM / RCPT TO / DATA
    Postfix->>Dovecot: LMTP delivery (port 26)
    Dovecot->>PgSQL: Verify recipient exists
    Dovecot->>Dovecot: Write to Maildir
    Dovecot-->>Postfix: 250 OK
    Postfix-->>Client: 250 Message accepted
```

**Sources:**
- [conf/postfix/main.cf:54-58]()

### Mailbox Quota Management

Dovecot tracks mailbox usage through `maildirsize` files in each user's maildir. The core application periodically scans and updates quota usage:

The `UpdateMailboxesUsedSpace()` function in the mail_boxes service:
1. Queries active mailboxes from PostgreSQL
2. Reads `maildirsize` files from `/vmail-data/{domain}/{localpart}/`
3. Updates `mailbox.used_quota` field
4. Aggregates total usage per domain in `domain.current_usage`

If `maildirsize` is missing or corrupted, the system executes `doveadm quota recalc -u {username}` via Docker API to regenerate it.

**Sources:**
- [core/internal/service/mail_boxes/update_used_space.go:30-262]()
- [core/internal/consts/consts.go:18]() (SERVICES.Dovecot)

---

## Rspamd Spam Filtering and DKIM

### Service Architecture

Rspamd operates as a high-performance spam filtering and email processing engine integrated with Postfix via the Milter protocol. It performs:

- Spam and virus detection
- DKIM signing of outbound messages
- DKIM/SPF/DMARC verification of inbound messages
- Greylist management
- Statistical learning from ham/spam

```mermaid
graph LR
    subgraph "Rspamd Container"
        Milter["Milter Service<br/>Port 11332"]
        Worker["Rspamd Worker<br/>Processing Engine"]
        Controller["Controller<br/>Management API"]
        
        Milter --> Worker
        Worker --> Controller
    end
    
    subgraph "Configuration"
        LocalD["local.d/<br/>Overrides"]
        DkimConf["dkim_signing.conf<br/>Per-Domain Keys"]
        RedisConf["redis.conf<br/>Cache Settings"]
        
        LocalD --> DkimConf
        LocalD --> RedisConf
    end
    
    subgraph "Storage"
        DkimKeys["rspamd-data/dkim/<br/>{domain}/<br/>default.private<br/>default.pub"]
        Stats["rspamd-data/<br/>Statistics DB"]
    end
    
    Postfix["Postfix<br/>SMTP Server"] -->|"Milter Protocol"| Milter
    Worker --> Redis[("Redis<br/>Cache")]
    Worker --> DkimKeys
    Worker --> Stats
    
    DkimConf --> DkimKeys
    RedisConf --> Redis
```

### DKIM Key Management

DKIM (DomainKeys Identified Mail) keys are generated per domain and stored in `/var/lib/rspamd/dkim/{domain}/`:

**Key Generation Process:**

When a domain is added, the `bm.sh` script invokes DKIM key generation:
1. Creates directory: `/var/lib/rspamd/dkim/{domain}/`
2. Generates 1024-bit RSA key pair using `rspamadm dkim_keygen`
3. Writes private key: `default.private`
4. Writes public key (DNS record format): `default.pub`
5. Updates `/etc/rspamd/local.d/dkim_signing.conf` with domain configuration

**Configuration Format in dkim_signing.conf:**

```
domain {
#BT_DOMAIN_DKIM_BEGIN
  #example_com_DKIM_BEGIN
  example.com {
    selectors [
      {
        path: "/var/lib/rspamd/dkim/example.com/default.private";
        selector: "default"
      }
    ]
  }
  #example_com_DKIM_END
#BT_DOMAIN_DKIM_END
}
```

The marker comments (`#BT_DOMAIN_DKIM_BEGIN` / `#BT_DOMAIN_DKIM_END`) allow the system to dynamically insert/update domain-specific DKIM configurations.

**Sources:**
- [bm.sh:193-268]()
- [docker-compose.yml:43-62]()

### Milter Integration

Rspamd integrates with Postfix through the Milter protocol on port 11332. Postfix sends all messages (both incoming and outgoing) to Rspamd for processing:

**Configuration in main.cf:**
```
smtpd_milters = inet:rspamd:11332
non_smtpd_milters = inet:rspamd:11332
milter_mail_macros = i {mail_addr} {client_addr} {client_name} {auth_authen}
milter_protocol = 6
milter_default_action = accept
```

**Processing Flow:**
1. Postfix receives/sends email
2. Passes message to Rspamd via Milter
3. Rspamd performs spam checks, DKIM signing (outbound), DKIM/SPF/DMARC verification (inbound)
4. Returns verdict to Postfix (accept, reject, add headers)
5. Postfix continues delivery based on Rspamd's decision

**Sources:**
- [conf/postfix/main.cf:59-60]()
- [conf/postfix/main.cf:64-66]()

### Redis Integration

Rspamd uses Redis for:
- Caching DNS lookups
- Storing greylist data
- Maintaining statistical models
- Rate limiting counters

The Redis connection is configured via `REDISPASS` environment variable and `conf/rspamd/local.d/redis.conf`.

**Sources:**
- [docker-compose.yml:43-62]()
- [docker-compose.yml:50]()

---

## SMTP Relay Configuration

### Relay System Architecture

The SMTP relay system allows BillionMail to route outbound mail through external SMTP services (e.g., AWS SES, SendGrid, Mailgun) based on sender domain. This enables leveraging third-party delivery infrastructure while maintaining domain-based routing control.

```mermaid
graph TB
    subgraph "Database Schema"
        RelayConfig["bm_relay_config<br/>Relay server definitions"]
        RelayMapping["bm_relay_domain_mapping<br/>Domain to relay mapping"]
        TransportMap["bm_domain_smtp_transport<br/>Generated transport rules"]
        
        RelayConfig -->|"1:N"| RelayMapping
        RelayMapping -->|"generates"| TransportMap
    end
    
    subgraph "Configuration Files"
        SenderRelayMaps["sender_relay_maps_primary<br/>Domain → Relay Host"]
        SaslPasswd["sasl_passwd_primary<br/>Relay Credentials"]
        PgsqlTransport["pgsql_sender_transport_maps.cf<br/>Domain → SMTP Service"]
    end
    
    subgraph "Postfix main.cf"
        SenderRelayhostMaps["sender_dependent_relayhost_maps"]
        SaslPasswordMaps["smtp_sasl_password_maps"]
        TransportMaps["sender_dependent_default_transport_maps"]
    end
    
    RelayConfig --> SenderRelayMaps
    RelayConfig --> SaslPasswd
    TransportMap --> PgsqlTransport
    
    SenderRelayMaps --> SenderRelayhostMaps
    SaslPasswd --> SaslPasswordMaps
    PgsqlTransport --> TransportMaps
```

### Data Model

**bm_relay_config table:**
Stores SMTP relay server configurations with the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| `id` | BIGSERIAL | Primary key |
| `remark` | varchar(255) | Human-readable description |
| `rtype` | varchar(30) | Relay type: gmail, sendgrid, aws, mailgun, custom, local |
| `relay_host` | varchar(255) | SMTP server hostname or IP |
| `relay_port` | varchar(10) | SMTP port (25, 465, 587) |
| `auth_user` | varchar(255) | SMTP authentication username |
| `auth_password` | varchar(255) | Encrypted password (AES-128) |
| `auth_method` | varchar(20) | LOGIN, PLAIN, CRAM-MD5, NONE |
| `helo_name` | varchar(255) | Custom HELO/EHLO hostname |
| `skip_tls_verify` | smallint | Skip certificate verification (0/1) |
| `smtp_name` | varchar(50) | Unique service name for Postfix master.cf |
| `active` | smallint | Enable/disable (0/1) |

**bm_relay_domain_mapping table:**
Maps sender domains to relay configurations:

| Field | Type | Description |
|-------|------|-------------|
| `id` | BIGSERIAL | Primary key |
| `relay_id` | BIGINT | Foreign key to bm_relay_config.id |
| `sender_domain` | varchar(255) | Sender domain (e.g., "@example.com" or "user@example.com") |

**bm_domain_smtp_transport table:**
Generated transport map linking domains to SMTP service names:

| Field | Type | Description |
|-------|------|-------------|
| `domain` | varchar(255) | Sender domain (unique) |
| `smtp_name` | varchar(255) | SMTP service name from master.cf |
| `atype` | varchar(50) | "relay" or "dedicated_ip" |

**Sources:**
- [core/internal/service/database_initialization/smtp_relay.go:17-96]()

### Password Encryption

Relay passwords are encrypted using AES-128-CBC with a randomly generated key stored in `bm_options` table:

**Encryption Process:**
1. `GetRelayEncryptionKey()` retrieves or generates a 16-byte hex key
2. `EncryptPassword(ctx, plainText)` encrypts using `gaes.Encrypt()` from GoFrame
3. Encrypted password stored as hex string in `auth_password` field
4. `DecryptPassword(ctx, encryptedHex)` reverses the process when needed

This ensures relay credentials are not stored in plaintext even if database is compromised.

**Sources:**
- [core/internal/service/relay/config_sync.go:33-133]()

### Configuration Synchronization

The relay system synchronizes configuration to Postfix through `SyncRelayConfigsToPostfix(ctx)`:

**Synchronization Process:**

1. **Query Active Relays:**
   - Fetch all `bm_relay_config` records where `active=1`
   - Fetch all `bm_relay_domain_mapping` records
   - Determine if relay system is enabled (both tables have data)

2. **Update master.cf:**
   - Generate SMTP service definitions between marker comments:
     ```
     # BEGIN BILLIONMAIL RELAY CONFIG - DO NOT EDIT THIS MARKER
     smtp_relay_aws_ses_us_east_1 unix - - n - - smtp
       -o smtp_helo_name=mail.example.com
       -o smtp_tls_wrappermode=yes
       -o smtp_tls_security_level=encrypt
       -o smtp_sasl_auth_enable=yes
     # END BILLIONMAIL RELAY CONFIG - DO NOT EDIT THIS MARKER
     ```
   - Each relay gets a unique service name based on `smtp_name` field
   - TLS settings applied based on `relay_port` (25/465/587)
   - Authentication settings based on `auth_method`

3. **Generate Password Maps:**
   - Create `/etc/postfix/conf/sasl_passwd_primary`:
     ```
     [smtp.relay.com]:587 username:decrypted_password
     ```
   - Only include relays that require authentication

4. **Update main.cf:**
   - Ensure relay configuration block exists:
     ```
     sender_dependent_relayhost_maps = hash:/etc/postfix/conf/sender_relay_maps_primary, pgsql:/etc/postfix/sql/pgsql_sender_relay_maps.cf
     smtp_sasl_password_maps = hash:/etc/postfix/conf/sasl_passwd_primary, hash:/etc/postfix/conf/sasl_passwd
     sender_dependent_default_transport_maps = pgsql:/etc/postfix/sql/pgsql_sender_transport_maps.cf
     ```

5. **Reload Postfix:**
   - Execute `postmap /etc/postfix/conf/sender_relay_maps_primary`
   - Execute `postmap /etc/postfix/conf/sasl_passwd_primary`
   - Execute `postfix reload`

**Sources:**
- [core/internal/service/relay/config_sync.go:409-462]()
- [core/internal/service/relay/config_sync.go:464-582]()
- [core/internal/service/relay/config_sync.go:584-628]()
- [core/internal/service/relay/config_sync.go:630-696]()

### Relay API Operations

The relay controller exposes REST API endpoints for managing relay configurations:

**CreateRelayConfig** (`POST /relay/add`):
- Validates relay connection parameters
- Encrypts password
- Inserts into `bm_relay_config` table
- Creates domain mappings in `bm_relay_domain_mapping`
- Calls `SyncRelayConfigsToPostfix(ctx)`
- Returns generated SPF record suggestion

**UpdateRelayConfig** (`POST /relay/edit`):
- Updates relay configuration
- Handles password updates (optional)
- Updates domain mappings
- Syncs to Postfix
- Returns updated SPF record

**DeleteRelayConfig** (`POST /relay/delete`):
- Removes relay configuration and mappings
- Syncs to Postfix to remove service definitions

**ListRelayConfigs** (`GET /relay/list`):
- Returns all relay configurations with domain mappings
- Includes SPF record status (whether current DNS matches expected)
- Includes SMTP connection status from cache

**TestSmtpConnection** (`POST /relay/test`):
- Tests SMTP connection to relay server
- Validates authentication
- Returns TLS capabilities and connection time
- Supports both authenticated and unauthenticated relays

**Sources:**
- [core/internal/controller/relay/relay_v1_create_relay_config.go:16-157]()
- [core/internal/controller/relay/relay_v1_update_relay_config.go:17-271]()
- [core/internal/controller/relay/relay_v1_delete_relay_config.go:14-84]()
- [core/internal/controller/relay/relay_v1_list_relay_configs.go:20-225]()
- [core/internal/controller/relay/relay_v1_test_smtp_connection.go:13-44]()

### SMTP Connection Testing

The relay system includes comprehensive SMTP connection testing via `TestSmtpConnection()`:

**Test Process:**
1. Validates host, port parameters
2. Handles both authenticated and unauthenticated relay testing
3. Attempts connection via `mail_service.NewEmailSender()`
4. Measures connection time
5. Detects TLS capabilities and auth requirements
6. Returns detailed result with server info, TLS status, auth status

**Special Handling for No-Auth Relays:**
If `auth_user` and `auth_password` are empty, the system treats authentication errors (e.g., "AUTH not enabled") as success since the relay doesn't require authentication.

**Sources:**
- [core/internal/service/relay/smtp_connection_helper.go:44-155]()

### SPF Record Generation

The relay system automatically generates SPF record suggestions based on relay configuration:

**GenerateSPFRecord Function:**
- Takes `ip`, `host`, `domain` parameters
- Fetches existing SPF record from DNS or cache
- Intelligently merges new IP/host into existing SPF
- Avoids duplicates
- Preserves existing mechanisms (a, mx, include, ip4, ip6)
- Maintains ~all or -all qualifier

**Example Output:**
```
v=spf1 +a +mx +ip4:52.95.68.20 include:amazonses.com ~all
```

**Sources:**
- [core/internal/service/relay/config_sync.go:139-213]()
- [core/internal/controller/relay/relay_v1_create_relay_config.go:132-148]()

---

## Virtual Domain and Mailbox Management

### PostgreSQL Schema

Mail domains and mailboxes are managed through PostgreSQL tables queried by Postfix and Dovecot:

```mermaid
graph TB
    Domain["domain<br/>Mail domains"]
    Mailbox["mailbox<br/>Email accounts"]
    Alias["alias<br/>Email forwards"]
    
    Domain -->|"1:N"| Mailbox
    Domain -->|"1:N"| Alias
    
    subgraph "domain table"
        d_domain["domain (PK)"]
        d_active["active"]
        d_mailboxes["mailboxes (limit)"]
        d_quota["quota"]
        d_current_usage["current_usage"]
    end
    
    subgraph "mailbox table"
        m_username["username (PK)"]
        m_password["password (MD5-CRYPT)"]
        m_maildir["maildir"]
        m_quota["quota"]
        m_used_quota["used_quota"]
        m_domain["domain (FK)"]
        m_active["active"]
    end
    
    subgraph "alias table"
        a_address["address (PK)"]
        a_goto["goto"]
        a_domain["domain (FK)"]
        a_active["active"]
    end
```

### Domain Configuration

**Key Fields in `domain` table:**

| Field | Description |
|-------|-------------|
| `domain` | FQDN (e.g., "example.com") - Primary key |
| `a_record` | A record hostname (e.g., "mail.example.com") |
| `active` | Enable/disable domain (1/0) |
| `mailboxes` | Maximum number of mailboxes allowed |
| `quota` | Total domain quota in bytes |
| `current_usage` | Aggregated usage from all mailboxes |
| `mailbox_quota` | Default quota for new mailboxes |
| `rate_limit` | SMTP rate limit (messages/hour) |

**Domain Operations:**

**Add Domain** (via `bm.sh add-domain domain.com`):
1. Validates FQDN format
2. Inserts into `domain` table with defaults
3. Displays DNS records to configure (A, MX, SPF, DMARC)
4. Generates DKIM keys via Rspamd
5. Displays DKIM TXT record

**Delete Domain** (via `bm.sh del-domain domain.com`):
1. Deletes from `domain` table
2. Cascading deletes mailboxes and aliases
3. Postfix/Dovecot automatically remove from virtual domain maps

**Show DNS Records** (via `bm.sh show-record domain.com`):
1. Queries domain configuration
2. Retrieves DKIM public key from Rspamd
3. Displays formatted DNS records for manual configuration

**Sources:**
- [bm.sh:338-357]()
- [bm.sh:359-375]()
- [bm.sh:271-321]()

### Mailbox Management

**Key Fields in `mailbox` table:**

| Field | Description |
|-------|-------------|
| `username` | Full email address (e.g., "user@domain.com") - Primary key |
| `password` | MD5-CRYPT hashed password for Dovecot authentication |
| `password_encode` | Hex-encoded base64 password for webmail |
| `maildir` | Maildir path relative to /var/vmail (e.g., "user@domain.com/") |
| `quota` | Mailbox quota in bytes |
| `used_quota` | Current usage in bytes |
| `domain` | Foreign key to domain table |
| `local_part` | Username portion (before @) |
| `active` | Enable/disable mailbox (1/0) |
| `is_admin` | Super admin flag for domain management |

**Mailbox Operations:**

**Add Email** (via `bm.sh add-email user@domain.com`):
1. Parses email address to extract local_part and domain
2. Verifies domain exists in `domain` table
3. Generates random password or uses provided password
4. Hashes password using Dovecot: `doveadm pw -s MD5-CRYPT -p {password}`
5. Encodes password for webmail (base64 → hex)
6. Inserts into `mailbox` table
7. Displays credentials

**Delete Email** (via `bm.sh del-email user@domain.com`):
1. Verifies mailbox exists
2. Deletes from `mailbox` table
3. Mail files remain in `/vmail-data/` until manually removed

**Sources:**
- [bm.sh:378-454]()
- [bm.sh:457-473]()

### Alias and Forwarding

The `alias` table implements email forwarding and catchall addresses:

**Forwarding Example:**
```sql
INSERT INTO alias (address, goto, domain, active)
VALUES ('sales@example.com', 'john@example.com,mary@example.com', 'example.com', 1);
```

**Catchall Example:**
```sql
INSERT INTO alias (address, goto, domain, active)
VALUES ('@example.com', 'catchall@example.com', 'example.com', 1);
```

Postfix queries these mappings via `pgsql_virtual_alias_maps.cf` and delivers to specified destinations.

**Sources:**
- [conf/postfix/main.cf:50]()

---

## Mail Storage Architecture

### Maildir Format

BillionMail uses the Maildir format for mail storage, which stores each email as a separate file. This provides reliability, concurrent access, and easy backup.

**Storage Hierarchy:**
```
/vmail-data/
├── example.com/
│   ├── user1/
│   │   ├── cur/           # Current messages
│   │   ├── new/           # New messages
│   │   ├── tmp/           # Temporary messages during delivery
│   │   ├── .Sent/         # IMAP folder: Sent
│   │   ├── .Trash/        # IMAP folder: Trash
│   │   ├── .Drafts/       # IMAP folder: Drafts
│   │   ├── maildirsize    # Quota tracking file
│   │   └── subscriptions  # IMAP folder subscriptions
│   └── user2/
└── another.com/
    └── admin/
```

**Maildir Path Construction:**
- Dovecot: `mail_location = maildir:/var/vmail/%d/%n/`
  - `%d` = domain
  - `%n` = local_part (before @)
- Postfix: Queries `mailbox.maildir` field which contains full path

**Sources:**
- [core/internal/service/mail_boxes/update_used_space.go:73-75]()
- [docker-compose.yml:79]()

### Quota Management

#### Quota Tracking with maildirsize

Each mailbox has a `maildirsize` file that tracks usage:

**File Format:**
```
5368709120S    # First line: quota limit in bytes + 'S'
1234 1         # Subsequent lines: bytes count
5678 1         # Each line represents size and message count
-2000 1        # Negative values indicate deletions
```

The total usage is the sum of all values in the file.

#### Periodic Quota Updates

The `UpdateMailboxesUsedSpace()` function runs periodically to sync quota data:

**Process Flow:**

1. **Query Active Mailboxes:**
   ```sql
   SELECT username, local_part, domain, used_quota
   FROM mailbox
   WHERE active=1 AND COALESCE(quota_active,1)=1
   ```

2. **Read maildirsize Files:**
   - Uses 8 concurrent workers (configurable via `quota.worker` config)
   - Reads `/vmail-data/{domain}/{localpart}/maildirsize`
   - Parses and sums byte values

3. **Handle Missing maildirsize:**
   - If file doesn't exist or is corrupted
   - Executes via Docker API: `docker exec dovecot-billionmail doveadm quota recalc -u {username}`
   - Re-reads regenerated file

4. **Batch Update Database:**
   - Updates in batches of 300 records
   - Uses transactions for consistency
   - Updates `mailbox.used_quota` field

5. **Aggregate Domain Usage:**
   ```sql
   SELECT domain, SUM(used_quota) as usage
   FROM mailbox
   WHERE active=1
   GROUP BY domain
   ```
   - Updates `domain.current_usage` field

**Sources:**
- [core/internal/service/mail_boxes/update_used_space.go:30-262]()

### Mail Queue Management

Postfix maintains mail queues in `/postfix-data/`:

**Queue Structure:**
```
/postfix-data/
├── active/      # Messages being delivered
├── deferred/    # Messages awaiting retry
├── hold/        # Messages on administrative hold
├── incoming/    # Messages being received
├── maildrop/    # Messages submitted locally
└── corrupt/     # Corrupted messages
```

Queue management commands are executed via Docker API:
- `docker exec postfix-billionmail postqueue -p` - View queue
- `docker exec postfix-billionmail postqueue -f` - Flush queue
- `docker exec postfix-billionmail postsuper -d ALL deferred` - Delete deferred messages

**Sources:**
- [docker-compose.yml:120]()

---

## SSL/TLS Certificate Management

### Certificate Storage and SNI

BillionMail supports multiple SSL certificates through Server Name Indication (SNI), allowing different certificates for different domains:

**Certificate Locations:**

- **Default Certificate:** `/ssl/cert.pem` and `/ssl/key.pem`
- **Self-Signed Fallback:** `/ssl-self-signed/cert.pem` and `/ssl-self-signed/key.pem`
- **Domain-Specific Certificates:** `/ssl/{domain}/`

**SNI Configuration:**

Postfix uses TLS Server Name Indication maps:
```
tls_server_sni_maps = hash:/etc/postfix/conf/vmail_ssl.map
```

The `vmail_ssl.map` file maps domains to certificate paths:
```
example.com /etc/ssl/mail/example.com/cert.pem /etc/ssl/mail/example.com/key.pem
mail.example.com /etc/ssl/mail/example.com/cert.pem /etc/ssl/mail/example.com/key.pem
```

Similarly, Dovecot loads certificates per domain through its configuration.

**Sources:**
- [conf/postfix/main.cf:26-29]()
- [docker-compose.yml:77-78]()
- [docker-compose.yml:119]()
- [docker-compose.yml:181-182]()

### Let's Encrypt Integration

The core application manages Let's Encrypt certificate acquisition through ACME HTTP-01 challenges:

**Certificate Lifecycle:**

1. **Request Certificate:**
   - User initiates via API or web interface
   - Core application creates `.well-known/acme-challenge/` directory
   - Serves challenge file via HTTP (port 80)
   - Let's Encrypt validates domain ownership
   - Certificate issued and stored in `/ssl/{domain}/`

2. **Install Certificate:**
   - Update Postfix SNI map (`vmail_ssl.map`)
   - Update Dovecot SSL configuration
   - Reload services: `docker exec postfix-billionmail postfix reload`

3. **Auto-Renewal:**
   - Timer service checks certificate expiration daily
   - Renews certificates 30 days before expiration
   - Automatically reloads mail services

**Port Requirements:**

Let's Encrypt HTTP-01 challenge requires port 80 to be accessible. The `HTTP_PORT` environment variable controls this (default: 80). If changed, certificates cannot be automatically obtained.

**Sources:**
- [bm.sh:584-639]()
- [install.sh:22]()
- [env_init:33-34]()

### Certificate Renewal Process

The SSL auto-renewal is managed by a background timer service:

**Renewal Logic:**
1. Checks all domains with Let's Encrypt certificates
2. Verifies expiration date
3. Renews if within 30-day window
4. Updates SNI maps
5. Reloads Postfix and Dovecot
6. Logs renewal status

**Sources:**
- Documented in [Background Services](#9.4) section

---

## Multi-IP Domain Configuration

### Architecture Overview

Multi-IP domain configuration allows dedicating specific outbound IP addresses to domains, improving deliverability and reputation management by isolating sending IPs.

```mermaid
graph TB
    subgraph "Host Network"
        HostIP1["Primary IP<br/>172.66.1.100"]
        HostIP2["Secondary IP<br/>xxx.xxx.xxx.xxx"]
        HostIP3["Tertiary IP<br/>yyy.yyy.yyy.yyy"]
    end
    
    subgraph "Docker Networks"
        BillionMailNet["billionmail-network<br/>172.66.1.0/24"]
        CustomNet1["custom-network-1<br/>172.66.2.0/24"]
        CustomNet2["custom-network-2<br/>172.66.3.0/24"]
    end
    
    subgraph "Postfix Configuration"
        MainCf["main.cf<br/>Transport Maps"]
        MasterCf["master.cf<br/>SMTP Services"]
        TransportDB["bm_domain_smtp_transport<br/>Domain → Service Mapping"]
    end
    
    subgraph "Domain Routing"
        Domain1["example.com<br/>Default IP"]
        Domain2["premium.com<br/>Dedicated IP 1"]
        Domain3["marketing.com<br/>Dedicated IP 2"]
    end
    
    HostIP1 --> BillionMailNet
    HostIP2 --> CustomNet1
    HostIP3 --> CustomNet2
    
    BillionMailNet -->|"Default"| Postfix["Postfix Container<br/>Multiple Interfaces"]
    CustomNet1 -->|"172.66.2.100"| Postfix
    CustomNet2 -->|"172.66.3.100"| Postfix
    
    Domain1 --> TransportDB
    Domain2 --> TransportDB
    Domain3 --> TransportDB
    
    TransportDB --> MainCf
    MasterCf -->|"smtp_default"| BillionMailNet
    MasterCf -->|"smtp_172_66_2_100"| CustomNet1
    MasterCf -->|"smtp_172_66_3_100"| CustomNet2
```

### Configuration Database

**bm_multi_ip_domain table:**
Stores multi-IP configuration for domains:

| Field | Description |
|-------|-------------|
| `id` | Primary key |
| `domain` | Domain name (e.g., "example.com") |
| `outbound_ip` | Dedicated outbound IP address |
| `subnet` | Docker network subnet (e.g., "172.66.2") |
| `postfix_ip` | Postfix container IP on custom network |
| `network_name` | Docker network name |
| `smtp_name` | SMTP service name in master.cf |

### Configuration Process

When multi-IP is configured for a domain:

1. **Calculate Network:**
   - Determine next available subnet: `172.66.X.0/24`
   - Assign Postfix IP: `172.66.X.100`
   - Generate network name: `billionmail_domain_{hash}`

2. **Create Docker Network:**
   ```bash
   docker network create \
     --driver bridge \
     --subnet=172.66.2.0/24 \
     --gateway=172.66.2.1 \
     billionmail_domain_abc123
   ```

3. **Update docker-compose.yml:**
   - Add network definition
   - Attach Postfix container to new network

4. **Configure IPTABLES SNAT:**
   ```bash
   iptables -t nat -A POSTROUTING \
     -s 172.66.2.100/32 \
     -j SNAT --to-source xxx.xxx.xxx.xxx
   ```
   This maps outbound traffic from Postfix's custom interface to the dedicated public IP.

5. **Update Postfix master.cf:**
   ```
   smtp_172_66_2_100 unix - - n - - smtp
     -o smtp_bind_address=172.66.2.100
   ```

6. **Update Transport Maps:**
   ```sql
   INSERT INTO bm_domain_smtp_transport (domain, smtp_name, atype)
   VALUES ('@example.com', 'smtp_172_66_2_100', 'dedicated_ip');
   ```

7. **Apply Configuration:**
   - Execute `docker-compose down && docker-compose up -d`
   - Postfix reloads and routes mail for the domain through dedicated IP

**Sources:**
- Documented in [Multi-IP Domain Configuration](#5.4) section
- [core/internal/service/relay/config_sync.go:409-462]() (transport map generation)

### Verification

To verify multi-IP routing:

1. **Check Network Attachment:**
   ```bash
   docker network inspect billionmail_domain_abc123
   ```
   Should show Postfix container with IP `172.66.2.100`

2. **Check IPTABLES:**
   ```bash
   iptables -t nat -L POSTROUTING -n -v
   ```
   Should show SNAT rule for `172.66.2.100 → dedicated_public_ip`

3. **Test Mail Sending:**
   Send mail from `user@example.com` and verify received headers show dedicated IP.

**Sources:**
- Related to domains service (covered in Domain Management section #5)

---

## Mail Log Analysis

### Log Structure

All mail services log to `/logs/` directory:

- **Postfix:** `/logs/postfix/mail.log` - SMTP transactions, delivery attempts, errors
- **Dovecot:** `/logs/dovecot/mail.log` - IMAP/POP3 connections, authentication
- **Rspamd:** `/logs/rspamd/rspamd.log` - Spam/ham classifications, DKIM operations

### Real-Time Log Parsing

The core application includes a real-time mail log analyzer that parses Postfix logs and stores delivery events in PostgreSQL for statistics and tracking.

**Analyzed Events:**
- Mail sent successfully
- Mail deferred (temporary failure)
- Mail bounced (permanent failure)
- Mail queued
- SMTP connections

**Database Tables:**

| Table | Purpose |
|-------|---------|
| `mailstat_senders` | Raw log events with full message details |
| `mailstat_send_mails` | Aggregated statistics per campaign/task |
| `mailstat_message_ids` | Maps Message-ID to campaign task |
| `mailstat_deferred_mails` | Deferred mail tracking for retry |
| `mailstat_opened` | Email open tracking (pixel) |
| `mailstat_clicked` | Link click tracking |

The mail log analyzer continuously tails `/logs/postfix/mail.log` and processes new lines in real-time, extracting relevant data and updating statistics.

**Sources:**
- Documented in [Statistics & Analytics](#4.6) section
- [Background Services - Mail Log Analysis](#9.2) section

---

## Service Management

### Container Lifecycle

**Start All Services:**
```bash
docker-compose up -d
```

**Stop All Services:**
```bash
docker-compose down
```

**Restart Individual Service:**
```bash
docker-compose restart postfix-billionmail
docker-compose restart dovecot-billionmail
docker-compose restart rspamd-billionmail
```

**View Service Logs:**
```bash
docker-compose logs -f postfix-billionmail
docker-compose logs -f dovecot-billionmail
docker-compose logs -f rspamd-billionmail
```

### Configuration Reload

Most configuration changes require service reload:

**Reload Postfix:**
```bash
docker exec billionmail-postfix-billionmail-1 postfix reload
```

**Reload Dovecot:**
```bash
docker exec billionmail-dovecot-billionmail-1 doveadm reload
```

**Reload Rspamd:**
```bash
docker exec billionmail-rspamd-billionmail-1 rspamadm configtest
docker exec billionmail-rspamd-billionmail-1 kill -HUP 1
```

The core application automates these reloads when configurations change via API or management scripts.

**Sources:**
- [bm.sh:59-79]() (Docker Compose detection)
- [core/internal/service/relay/config_sync.go:630-696]() (automated reload)

---

## Maintenance and Monitoring

### Log Rotation

Logs are automatically compressed and rotated by the core application's timer service:

**Rotation Schedule:**
- Compression: Daily
- Retention: 7 days (configurable via `RETENTION_DAYS` environment variable)
- Format: `mail.log.YYYY-MM-DD.gz`

**Sources:**
- [docker-compose.yml:51]() (RETENTION_DAYS)
- [env_init:51-52]() (default retention)

### Queue Monitoring

**View Postfix Queue:**
```bash
docker exec billionmail-postfix-billionmail-1 postqueue -p
```

**Flush Queue:**
```bash
docker exec billionmail-postfix-billionmail-1 postqueue -f
```

**Delete Messages:**
```bash
# Delete specific message
docker exec billionmail-postfix-billionmail-1 postsuper -d MESSAGE_ID

# Delete all deferred
docker exec billionmail-postfix-billionmail-1 postsuper -d ALL deferred
```

### Health Checks

**Check Service Status:**
```bash
docker-compose ps
```

**Test Postfix:**
```bash
docker exec billionmail-postfix-billionmail-1 postfix status
docker exec billionmail-postfix-billionmail-1 postconf mail_version
```

**Test Dovecot:**
```bash
docker exec billionmail-dovecot-billionmail-1 doveadm stats dump
docker exec billionmail-dovecot-billionmail-1 doveconf -n
```

**Test Rspamd:**
```bash
docker exec billionmail-rspamd-billionmail-1 rspamadm configtest
```

**Sources:**
- [docker-compose.yml:1-223]()
- [bm.sh:82-154]() (container ID retrieval)

---

