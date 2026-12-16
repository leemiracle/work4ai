<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 5 Domain Management · fetched 2026-11-17 -->

# Domain Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/api/domains/v1/domains.go](core/api/domains/v1/domains.go)
- [core/api/domains/v1/multi_ip_domain.go](core/api/domains/v1/multi_ip_domain.go)
- [core/api/overview/v1/overview.go](core/api/overview/v1/overview.go)
- [core/internal/controller/batch_mail/batch_mail_v1_task_stat_chart.go](core/internal/controller/batch_mail/batch_mail_v1_task_stat_chart.go)
- [core/internal/controller/domains/domains_v1_add_domain.go](core/internal/controller/domains/domains_v1_add_domain.go)
- [core/internal/controller/domains/domains_v1_apply_cert.go](core/internal/controller/domains/domains_v1_apply_cert.go)
- [core/internal/controller/domains/domains_v1_apply_multi_ip_domain_config.go](core/internal/controller/domains/domains_v1_apply_multi_ip_domain_config.go)
- [core/internal/controller/domains/domains_v1_test_multi_ip_domain_config.go](core/internal/controller/domains/domains_v1_test_multi_ip_domain_config.go)
- [core/internal/controller/domains/domains_v1_update_domain.go](core/internal/controller/domains/domains_v1_update_domain.go)
- [core/internal/model/entity/letsencrypt.go](core/internal/model/entity/letsencrypt.go)
- [core/internal/service/acme/acme.go](core/internal/service/acme/acme.go)
- [core/internal/service/acme/renew.go](core/internal/service/acme/renew.go)
- [core/internal/service/batch_mail/stat_service.go](core/internal/service/batch_mail/stat_service.go)
- [core/internal/service/collect/collect.go](core/internal/service/collect/collect.go)
- [core/internal/service/database_initialization/mail_serv.go](core/internal/service/database_initialization/mail_serv.go)
- [core/internal/service/database_initialization/multi_ip_domain.go](core/internal/service/database_initialization/multi_ip_domain.go)
- [core/internal/service/domains/dns.go](core/internal/service/domains/dns.go)
- [core/internal/service/domains/domains.go](core/internal/service/domains/domains.go)
- [core/internal/service/domains/ssl.go](core/internal/service/domains/ssl.go)
- [core/internal/service/mail_service/certificate.go](core/internal/service/mail_service/certificate.go)
- [core/internal/service/maillog_stat/overview.go](core/internal/service/maillog_stat/overview.go)
- [core/internal/service/multi_ip_domain/config_manager.go](core/internal/service/multi_ip_domain/config_manager.go)
- [core/internal/service/multi_ip_domain/multi_ip_domain.go](core/internal/service/multi_ip_domain/multi_ip_domain.go)
- [core/run_dev.sh](core/run_dev.sh)

</details>



## Purpose and Scope

This document covers the domain management subsystem of BillionMail, which handles the addition, configuration, and maintenance of email domains within the system. This includes DNS record generation and validation, SSL/TLS certificate management, mailbox creation, and multi-IP configuration for dedicated sending IPs.

For information about the mail server infrastructure (Postfix, Dovecot, Rspamd), see [Mail Server Infrastructure](#6). For SMTP relay configuration, see [SMTP Relay Configuration](#6.4). For email sending operations, see [Email Sending Pipeline](#4.5).

## Domain Lifecycle Overview

```mermaid
stateDiagram-v2
    [*] --> Adding: AddDomain API call
    Adding --> Active: Domain created
    Adding --> Failed: Validation error
    
    Active --> DNSConfiguring: DNS records generated
    DNSConfiguring --> SSLPending: DNS configured by user
    SSLPending --> SSLActive: Certificate applied
    SSLPending --> SSLFailed: Certificate error
    SSLFailed --> SSLPending: Retry certificate
    
    SSLActive --> MultiIPPending: Optional: Add dedicated IP
    MultiIPPending --> MultiIPApplying: Apply configuration
    MultiIPApplying --> MultiIPActive: Configuration applied
    MultiIPApplying --> MultiIPFailed: Configuration error
    MultiIPFailed --> MultiIPPending: Fix and retry
    
    Active --> Updating: Update domain settings
    Updating --> Active: Settings saved
    
    Active --> Deleting: Delete domain request
    Deleting --> [*]: Domain removed
    
    SSLActive --> Renewing: Certificate expiring
    Renewing --> SSLActive: Renewed successfully
    Renewing --> SSLFailed: Renewal failed
```

**Sources:** [core/internal/service/domains/domains.go:89-145](), [core/internal/service/domains/ssl.go:24-85](), [core/internal/service/multi_ip_domain/multi_ip_domain.go:40-57]()

## Core Domain Operations

### Domain Addition

The domain addition process creates a new domain entry, generates default mailboxes, configures DNS records, and optionally applies SSL certificates.

```mermaid
sequenceDiagram
    participant C as Controller
    participant DS as domains.Add
    participant MBS as mail_boxes.Add
    participant ENV as DockerEnv
    participant PF as Postfix
    participant SSL as ApplyLetsEncrypt
    participant MIIP as MultiIPDomain

    C->>DS: Add(ctx, domain)
    DS->>DS: Insert domain table
    DS->>MBS: Create default mailboxes
    Note over MBS: abuse, postmaster, admin<br/>noreply, support
    DS->>ENV: Check BILLIONMAIL_HOSTNAME
    alt Hostname not set
        DS->>ENV: SetDockerEnv("BILLIONMAIL_HOSTNAME")
        DS->>PF: Update postfix.sh
        DS->>PF: Restart Postfix
    end
    DS->>DS: Configure catchall if set
    DS-->>C: Domain created
    
    C->>SSL: ApplyLetsEncryptCertWithHttp
    SSL->>SSL: Apply certificate
    
    alt Dedicated IP provided
        C->>MIIP: AddConfig(domain, outboundIP)
        MIIP->>MIIP: Generate network config
    end
```

The `Add` function performs domain creation in [core/internal/service/domains/domains.go:89-145]():

- Creates domain record in `domain` table
- Generates 5 default mailboxes: `abuse`, `postmaster`, `admin`, `noreply`, `support` with 16-character random passwords
- Updates `BILLIONMAIL_HOSTNAME` environment variable if not set
- Configures catchall email forwarding if specified
- Triggers automatic SSL certificate application

**Sources:** [core/internal/service/domains/domains.go:89-145](), [core/internal/controller/domains/domains_v1_add_domain.go:18-77]()

### Domain Update

Domain updates allow modification of quotas, rate limits, mailbox settings, and dedicated IP configuration:

```mermaid
graph TB
    UpdateReq["UpdateDomain Request"]
    Validate["Validate Parameters"]
    UpdateDB["Update domain table"]
    Catchall["Update Catchall Alias"]
    CheckMultiIP{"Has OutboundIP<br/>Parameter?"}
    CheckExisting{"Existing<br/>Multi-IP Config?"}
    AddMultiIP["AddConfig"]
    CheckIPMatch{"IP Matches?"}
    DeleteOld["DeleteConfig<br/>(old IP)"]
    AddNew["AddConfig<br/>(new IP)"]
    DeleteMultiIP["DeleteConfig"]
    Complete["Update Complete"]
    
    UpdateReq --> Validate
    Validate --> UpdateDB
    UpdateDB --> Catchall
    Catchall --> CheckMultiIP
    CheckMultiIP -->|Yes| CheckExisting
    CheckMultiIP -->|No| CheckExisting
    CheckExisting -->|No Config| AddMultiIP
    CheckExisting -->|Has Config| CheckIPMatch
    AddMultiIP --> Complete
    CheckIPMatch -->|Different| DeleteOld
    CheckIPMatch -->|Same| Complete
    DeleteOld --> AddNew
    AddNew --> Complete
    CheckMultiIP -->|No IP & Has Config| DeleteMultiIP
    DeleteMultiIP --> Complete
```

**Sources:** [core/internal/controller/domains/domains_v1_update_domain.go:17-130](), [core/internal/service/domains/domains.go:147-169]()

### Domain Deletion

Domain deletion removes the domain and all associated resources:

- Deletes domain record from `domain` table
- Removes all mailboxes for the domain
- Removes all aliases (including catchall)
- Maintains mail statistics history

**Sources:** [core/internal/service/domains/domains.go:171-193]()

## Database Schema

### Domain Table Structure

| Column | Type | Description |
|--------|------|-------------|
| `domain` | VARCHAR(255) PK | Domain name |
| `a_record` | VARCHAR(255) | A record hostname |
| `mailboxes` | INT | Number of mailboxes created |
| `mailbox_quota` | BIGINT | Default mailbox space (bytes) |
| `quota` | BIGINT | Domain total quota (bytes) |
| `rate_limit` | INT | Emails per second limit |
| `create_time` | INT | Creation timestamp |
| `active` | SMALLINT | Status: 1=enabled, 0=disabled |
| `urls` | TEXT[] | Associated URLs |
| `hasbrandinfo` | SMALLINT | Brand info flag |
| `current_usage` | BIGINT | Current storage usage |

### Related Tables

```mermaid
erDiagram
    domain ||--o{ mailbox : "has"
    domain ||--o{ alias : "has"
    domain ||--o| bm_multi_ip_domain : "may have"
    domain ||--o{ letsencrypts : "has certificates"
    
    domain {
        varchar domain PK
        varchar a_record
        int mailboxes
        bigint mailbox_quota
        bigint quota
        int rate_limit
        int create_time
        smallint active
        text_array urls
        bigint current_usage
    }
    
    mailbox {
        varchar username PK
        varchar password
        varchar full_name
        varchar domain FK
        bigint quota
        bigint used_quota
        int create_time
        smallint active
    }
    
    alias {
        varchar address PK
        text goto
        varchar domain FK
        int create_time
        smallint active
    }
    
    bm_multi_ip_domain {
        int id PK
        varchar domain FK
        varchar outbound_ip
        varchar network_name
        varchar subnet
        varchar postfix_ip
        varchar smtp_server_name
        varchar status
        int create_time
    }
    
    letsencrypts {
        int cert_id PK
        int account_id
        text certificate
        text private_key
        jsonb dns
        int endtime
        int status
    }
```

**Sources:** [core/internal/service/database_initialization/mail_serv.go:11-133](), [core/internal/service/database_initialization/multi_ip_domain.go:10-47]()

## DNS Records Management

### DNS Record Generation

BillionMail automatically generates DNS records for each domain. The system creates six types of records:

```mermaid
graph LR
    Domain["Domain:<br/>example.com"]
    
    A["A Record<br/>mail.example.com → IP"]
    MX["MX Record<br/>@ → mail.example.com"]
    SPF["SPF Record<br/>v=spf1 +a +mx +ip4:IP -all"]
    DKIM["DKIM Record<br/>default._domainkey<br/>RSA 2048-bit key"]
    DMARC["DMARC Record<br/>_dmarc<br/>p=quarantine"]
    PTR["PTR Record<br/>IP → mail.example.com"]
    
    Domain --> A
    Domain --> MX
    Domain --> SPF
    Domain --> DKIM
    Domain --> DMARC
    Domain --> PTR
    
    style Domain fill:#f9f,stroke:#333
```

### DNS Record Functions

| Function | Purpose | File Location |
|----------|---------|---------------|
| `GetARecord` | Generate A/AAAA record | [core/internal/service/domains/domains.go:699-726]() |
| `GetMXRecord` | Generate MX record | [core/internal/service/domains/domains.go:683-697]() |
| `GetSPFRecord` | Generate SPF record | [core/internal/service/domains/domains.go:653-681]() |
| `GetDKIMRecord` | Generate DKIM record | [core/internal/service/domains/domains.go:474-635]() |
| `GetDMARCRecord` | Generate DMARC record | [core/internal/service/domains/domains.go:637-651]() |
| `GetPTRRecord` | Generate PTR record | [core/internal/service/domains/domains.go:728-749]() |

### DKIM Key Generation

DKIM keys are automatically generated using Rspamd when a domain is first accessed:

```mermaid
sequenceDiagram
    participant F as GetDKIMRecord
    participant FS as FileSystem
    participant DK as Docker.Rspamd
    participant RC as Rspamd Config
    
    F->>FS: Check DKIM keys exist
    FS-->>F: Keys not found
    F->>F: Acquire mutex lock
    F->>DK: rspamadm dkim_keygen
    Note over DK: Generate 2048-bit RSA key<br/>selector: default
    DK-->>F: Public key output
    F->>FS: Write public key
    F->>FS: chmod 0644 private key
    F->>RC: Update dkim_signing.conf
    Note over RC: Add domain signing config<br/>between markers
    F->>DK: Restart Rspamd
    F-->>F: Return formatted record
```

The DKIM configuration is inserted into `/var/lib/rspamd/local.d/dkim_signing.conf` between `#BT_DOMAIN_DKIM_BEGIN` and `#BT_DOMAIN_DKIM_END` markers.

**Sources:** [core/internal/service/domains/domains.go:474-635]()

### DNS Record Validation

The system validates DNS records to ensure proper domain configuration:

```mermaid
graph TB
    Start["DNS Validation"]
    ACheck["ValidateARecord"]
    AQuery["net.LookupIP"]
    ACompare{"IP matches<br/>server IP?"}
    
    MXCheck["ValidateMXRecord"]
    MXQuery["net.LookupMX"]
    MXCompare{"MX host<br/>matches?"}
    
    TXTCheck["ValidateTXTRecord"]
    TXTQuery["net.LookupTXT"]
    TXTType{"Record<br/>Type?"}
    SPFVal["Validate SPF"]
    DKIMVal["Validate DKIM"]
    DMARCVal["Validate DMARC"]
    
    PTRCheck["ValidatePTRRecord"]
    PTRQuery["net.LookupAddr"]
    PTRCompare{"PTR matches<br/>hostname?"}
    
    Start --> ACheck
    ACheck --> AQuery
    AQuery --> ACompare
    
    Start --> MXCheck
    MXCheck --> MXQuery
    MXQuery --> MXCompare
    
    Start --> TXTCheck
    TXTCheck --> TXTQuery
    TXQuery --> TXTType
    TXTType -->|SPF| SPFVal
    TXTType -->|DKIM| DKIMVal
    TXTType -->|DMARC| DMARCVal
    
    Start --> PTRCheck
    PTRCheck --> PTRQuery
    PTRQuery --> PTRCompare
```

DNS validation functions are located in [core/internal/service/domains/dns.go:1-187](). Results are cached for 60 seconds to reduce DNS queries.

**Sources:** [core/internal/service/domains/dns.go:13-186]()

### DNS Record Caching

DNS records are cached in Redis to improve performance:

```mermaid
graph LR
    FreshRecords["FreshRecords(domain)"]
    BuildKey["buildCacheKey(domain, type)"]
    Query["Query DNS"]
    Cache["SetCache(key, record, 600)"]
    Retrieve["GetRecordsInCache"]
    CheckCache{"Cache<br/>exists?"}
    Return["Return cached"]
    
    FreshRecords --> BuildKey
    BuildKey --> Query
    Query --> Cache
    
    Retrieve --> CheckCache
    CheckCache -->|Yes| Return
    CheckCache -->|No| Query
```

The cache key format is `DOMAIN_DNS_RECORDS_:{domain}:_{recordType}`. Records are cached for 600 seconds (10 minutes).

**Sources:** [core/internal/service/domains/domains.go:371-472](), [core/internal/service/domains/domains.go:751-820]()

## SSL/TLS Certificate Management

### Let's Encrypt Integration

BillionMail integrates with Let's Encrypt to provide automated SSL/TLS certificate management:

```mermaid
graph TB
    ApplyCert["ApplyLetsEncryptCertWithHttp"]
    CheckExisting{"Existing valid<br/>certificate?"}
    UseExisting["ApplyCertToService"]
    
    ApplyNew["acme.ApplySSLWithExistingServer"]
    HTTPChallenge["HTTP-01 Challenge"]
    ACMEServer["Let's Encrypt ACME"]
    ValidateDomain["Domain Validation"]
    IssueCert["Issue Certificate"]
    
    SaveDB["Save to letsencrypts table"]
    ApplyService["ApplyCertToService"]
    
    UpdatePostfix["Update Postfix SNI"]
    UpdateDovecot["Update Dovecot SNI"]
    RestartServices["Restart Services"]
    
    ApplyCert --> CheckExisting
    CheckExisting -->|Yes| UseExisting
    CheckExisting -->|No| ApplyNew
    
    ApplyNew --> HTTPChallenge
    HTTPChallenge --> ACMEServer
    ACMEServer --> ValidateDomain
    ValidateDomain --> IssueCert
    IssueCert --> SaveDB
    SaveDB --> ApplyService
    
    ApplyService --> UpdatePostfix
    ApplyService --> UpdateDovecot
    UpdatePostfix --> RestartServices
    UpdateDovecot --> RestartServices
```

**Sources:** [core/internal/service/domains/ssl.go:24-85]()

### Certificate Storage Structure

Certificates are stored both in the database and filesystem:

**Database Storage** (`letsencrypts` table):
- Certificate PEM content
- Private key PEM content
- Certificate metadata (subject, issuer, validity period)
- Status and progress information

**Filesystem Storage**:
```
/opt/billionmail/core/ssl/
├── cert.pem                    # Console certificate
├── key.pem                     # Console private key
├── {domain}/
│   ├── fullchain.pem          # Domain certificate chain
│   └── privkey.pem            # Domain private key
├── postfix.crt                # Postfix default certificate
├── postfix.key                # Postfix default key
├── dovecot.crt                # Dovecot default certificate
└── dovecot.key                # Dovecot default key
```

**Sources:** [core/internal/service/domains/ssl.go:1-373]()

### SNI Configuration

Server Name Indication (SNI) allows multiple domains to use different SSL certificates on the same IP address:

```mermaid
sequenceDiagram
    participant S as SetSNI
    participant PF as Postfix Config
    participant PFMap as vmail_ssl.map
    participant DC as Dovecot Config
    participant Restart as Service Restart
    
    S->>S: Verify certificate
    S->>PF: Write cert to /ssl/{domain}/
    S->>PFMap: Update SNI mapping
    Note over PFMap: domain key cert<br/>mail.example.com /ssl/.../privkey.pem /ssl/.../fullchain.pem
    S->>PF: postmap vmail_ssl.map
    
    S->>DC: Update 10-ssl.conf
    Note over DC: local_name mail.example.com {<br/>  ssl_cert = < /ssl/.../fullchain.pem<br/>  ssl_key = < /ssl/.../privkey.pem<br/>}
    
    S->>Restart: Restart Postfix
    S->>Restart: Restart Dovecot
```

The Postfix SNI map is located at `/etc/postfix/conf/vmail_ssl.map` and uses the format:
```
{domain} {keyPath} {certPath}
```

The Dovecot SNI configuration is inserted into `/etc/dovecot/conf.d/10-ssl.conf` between domain-specific markers.

**Sources:** [core/internal/service/mail_service/certificate.go:104-131](), [core/internal/service/mail_service/certificate.go:283-345](), [core/internal/service/mail_service/certificate.go:379-427]()

### Automatic Certificate Renewal

Certificates are automatically renewed when they expire within 3 days:

```mermaid
graph TB
    Timer["AutoRenewSSL<br/>(every 24h)"]
    
    CheckConsole["Check Console Cert"]
    ConsoleExpiring{"Expires in<br/>< 3 days?"}
    RenewConsole["ApplyConsoleCert"]
    
    GetDomains["Get all domains"]
    CheckDomain["Check Domain Cert"]
    DomainExpiring{"Expires in<br/>< 3 days?"}
    RenewDomain["ApplyLetsEncryptCertWithHttp"]
    
    Timer --> CheckConsole
    CheckConsole --> ConsoleExpiring
    ConsoleExpiring -->|Yes| RenewConsole
    
    Timer --> GetDomains
    GetDomains --> CheckDomain
    CheckDomain --> DomainExpiring
    DomainExpiring -->|Yes| RenewDomain
    DomainExpiring -->|No| CheckDomain
```

The renewal function is called by the timer service and iterates through all domains checking certificate expiration dates.

**Sources:** [core/internal/service/domains/ssl.go:316-372]()

## Multi-IP Domain Configuration

Multi-IP domain configuration allows domains to send emails from dedicated outbound IP addresses, improving deliverability and sender reputation management.

### Multi-IP Architecture

```mermaid
graph TB
    subgraph "Docker Networks"
        DefaultNet["billionmail-network<br/>172.66.1.0/24"]
        MultiIP1["billionmail-net-{timestamp1}<br/>172.66.2.0/24"]
        MultiIP2["billionmail-net-{timestamp2}<br/>172.66.3.0/24"]
    end
    
    subgraph "Postfix Container"
        PostfixDefault["Postfix Service<br/>172.66.1.100"]
        PostfixIP1["Postfix Interface<br/>172.66.2.100"]
        PostfixIP2["Postfix Interface<br/>172.66.3.100"]
    end
    
    subgraph "Host Networking"
        HostIP["Host IP"]
        OutboundIP1["Outbound IP 1"]
        OutboundIP2["Outbound IP 2"]
        SNAT["iptables SNAT Rules"]
    end
    
    DefaultNet --> PostfixDefault
    MultiIP1 --> PostfixIP1
    MultiIP2 --> PostfixIP2
    
    PostfixIP1 --> SNAT
    PostfixIP2 --> SNAT
    SNAT --> OutboundIP1
    SNAT --> OutboundIP2
    
    PostfixDefault --> HostIP
```

**Sources:** [core/internal/service/multi_ip_domain/multi_ip_domain.go:1-510]()

### Configuration Flow

```mermaid
sequenceDiagram
    participant API as API Request
    participant Service as MultiIPDomainService
    participant Validate as ValidateDNSRecords
    participant DB as Database
    participant CM as ConfigManager
    participant Docker as docker-compose.yml
    participant Postfix as Postfix Configs
    participant IPTables as iptables
    
    API->>Service: AddConfig(domain, outboundIP)
    Service->>Validate: Validate A record
    Validate->>Validate: net.LookupIP(domain)
    Validate->>Validate: Check SPF record
    Validate-->>Service: Validation result
    
    Service->>DB: Generate network config
    Note over DB: Assign subnet: 172.66.X.0/24<br/>Assign postfix_ip: 172.66.X.100<br/>Status: pending
    
    API->>Service: ApplyConfigs()
    Service->>CM: ApplyConfigsWithRollback
    CM->>CM: Create backups
    CM->>Docker: Update docker-compose_addnetwork.yml
    Note over Docker: Add network definition<br/>Add postfix network alias
    CM->>Postfix: Update master.cf
    Note over Postfix: Add SMTP service<br/>smtp_bind_ip_{IP}_{timestamp}
    CM->>Postfix: Update main.cf
    Note over Postfix: Add sender_dependent_relayhost_maps
    
    CM->>IPTables: Apply SNAT rules
    Note over IPTables: iptables -t nat -I POSTROUTING<br/>-s 172.66.X.0/24<br/>-j SNAT --to-source {outboundIP}
    
    CM->>DB: Update status: applied
    CM-->>API: Success with commands
```

**Sources:** [core/internal/service/multi_ip_domain/multi_ip_domain.go:40-339](), [core/internal/service/multi_ip_domain/config_manager.go:54-243]()

### Database Schema for Multi-IP

| Column | Type | Description |
|--------|------|-------------|
| `id` | SERIAL PK | Configuration ID |
| `domain` | VARCHAR(255) | Domain name |
| `outbound_ip` | VARCHAR(45) | Dedicated outbound IP |
| `network_name` | VARCHAR(100) | Docker network name (billionmail-net-{timestamp}) |
| `subnet` | VARCHAR(20) | Subnet (172.66.X.0/24) |
| `postfix_ip` | VARCHAR(45) | Postfix container IP (172.66.X.100) |
| `aliases` | VARCHAR(255) | Docker service alias |
| `smtp_server_name` | VARCHAR(100) | SMTP service name in master.cf |
| `active` | SMALLINT | Status: 1=enabled, 0=disabled |
| `status` | VARCHAR(20) | pending/applying/applied/failed |
| `create_time` | INT | Creation timestamp |
| `update_time` | INT | Update timestamp |

Unique constraint: `(domain, outbound_ip)`

**Sources:** [core/internal/service/database_initialization/multi_ip_domain.go:12-28]()

### DNS Validation for Multi-IP

Before applying a multi-IP configuration, the system validates:

1. **A Record**: Domain must resolve to the specified outbound IP
2. **SPF Record**: Must include one of:
   - `ip4:{outboundIP}`
   - `a` (allows A record IP)
   - `include:{domain}`

```mermaid
graph TB
    Validate["ValidateDNSRecords"]
    LookupA["net.LookupIP(domain)"]
    CheckIP{"IP in<br/>results?"}
    
    LookupTXT["net.LookupTXT(domain)"]
    FindSPF["Find v=spf1 record"]
    ValidateSPF{"Has ip4:IP<br/>or 'a'<br/>or 'include'?"}
    
    CheckEnding{"Ends with<br/>~all or -all?"}
    
    Validate --> LookupA
    LookupA --> CheckIP
    CheckIP -->|No| Error1["A Record validation failed"]
    CheckIP -->|Yes| LookupTXT
    
    LookupTXT --> FindSPF
    FindSPF --> ValidateSPF
    ValidateSPF -->|No| Warning["Warning: SPF may not authorize"]
    ValidateSPF -->|Yes| CheckEnding
    CheckEnding -->|No| Warning
    CheckEnding -->|Yes| Success["Validation passed"]
```

**Sources:** [core/internal/service/multi_ip_domain/multi_ip_domain.go:193-278]()

### Postfix Configuration Changes

When applying multi-IP configuration, the system modifies Postfix files:

**master.cf additions**:
```
# SMTP service for specific IP binding
smtp_bind_ip_{IP}_{timestamp} unix - - n - - smtp
    -o smtp_bind_address={postfix_ip}
    -o syslog_name=postfix-{domain}
```

**main.cf additions**:
```
sender_dependent_relayhost_maps = hash:/etc/postfix/conf/sender_relay_map
```

**sender_relay_map**:
```
@{domain} smtp_bind_ip_{IP}_{timestamp}:
```

**Sources:** [core/internal/service/multi_ip_domain/config_manager.go:276-491]()

### SNAT Rules Management

iptables SNAT rules redirect traffic from Postfix's dedicated IP to the actual outbound IP:

```bash
# Add SNAT rule
iptables -t nat -I POSTROUTING \
  -s 172.66.X.0/24 \
  -j SNAT --to-source {outboundIP} \
  -m comment --comment "billionmail-outbound"
```

The system automatically:
- Removes old SNAT rules with "billionmail-outbound" comment
- Adds new rules for all active configurations
- Applies rules on system startup via `ReapplyAllIptablesRules`

**Sources:** [core/internal/service/multi_ip_domain/multi_ip_domain.go:369-509]()

## Mailbox Management

### Default Mailboxes

When a domain is added, five default mailboxes are automatically created:

| Mailbox | Purpose | Initial Quota |
|---------|---------|---------------|
| `abuse@domain` | Abuse reports | 5 GB |
| `postmaster@domain` | Mail system admin | 5 GB |
| `admin@domain` | Domain admin | 5 GB |
| `noreply@domain` | No-reply sender | 5 GB |
| `support@domain` | Support inquiries | 5 GB |

Each mailbox receives a randomly generated 16-character password.

**Sources:** [core/internal/service/domains/domains.go:96-110]()

### Catchall Configuration

A catchall address forwards all emails sent to non-existent addresses on the domain:

```mermaid
graph LR
    Email["Email to<br/>unknown@domain.com"]
    Postfix["Postfix"]
    AliasCheck["Check alias table"]
    CatchallEntry["@domain.com → catchall@domain.com"]
    Forward["Forward to catchall"]
    
    Email --> Postfix
    Postfix --> AliasCheck
    AliasCheck --> CatchallEntry
    CatchallEntry --> Forward
```

The catchall is stored in the `alias` table with:
- `address`: `@{domain}`
- `goto`: catchall email address
- `active`: 1 (enabled) or 0 (disabled)

**Sources:** [core/internal/service/domains/domains.go:45-87](), [core/internal/service/domains/domains.go:273-303]()

## Integration with Mail Services

### Postfix Integration

Domain changes trigger Postfix configuration updates:

```mermaid
graph TB
    DomainAdd["Domain Added"]
    CheckHostname{"BILLIONMAIL_HOSTNAME<br/>empty?"}
    SetEnv["Set BILLIONMAIL_HOSTNAME<br/>to mail.{domain}"]
    UpdatePostfix["Update /postfix.sh"]
    RestartPostfix["Restart Postfix"]
    
    DKIM["Generate DKIM keys"]
    UpdateDKIMConf["Update dkim_signing.conf"]
    RestartRspamd["Restart Rspamd"]
    
    DomainAdd --> CheckHostname
    CheckHostname -->|Yes| SetEnv
    SetEnv --> UpdatePostfix
    UpdatePostfix --> RestartPostfix
    
    DomainAdd --> DKIM
    DKIM --> UpdateDKIMConf
    UpdateDKIMConf --> RestartRspamd
```

**Sources:** [core/internal/service/domains/domains.go:112-135]()

### Dovecot Integration

SSL certificates for domains are configured in Dovecot for IMAP/POP3 access:

1. Certificate and key files are written to `/opt/billionmail/core/ssl/{domain}/`
2. SNI configuration is added to `/etc/dovecot/conf.d/10-ssl.conf`
3. Dovecot is restarted to load the new configuration

**Sources:** [core/internal/service/mail_service/certificate.go:379-427]()

### Rspamd Integration

DKIM signing is configured in Rspamd for outbound emails:

1. DKIM keys are generated per domain
2. Configuration is added to `/var/lib/rspamd/local.d/dkim_signing.conf`
3. Rspamd is restarted to activate signing

The DKIM signing configuration includes:
- Key path: `/var/lib/rspamd/dkim/{domain}/default.private`
- Selector: `default`
- Domain-specific signing rules

**Sources:** [core/internal/service/domains/domains.go:529-575]()

## Domain Statistics and Monitoring

### Domain Information Retrieval

The `Get` function retrieves domain information with enriched data:

```mermaid
graph TB
    GetRequest["Get(ctx, keyword, page, pageSize)"]
    QueryDB["Query domain table"]
    GetDefault["Get default sender domain"]
    GetMultiIP["Get multi-IP configs"]
    
    Parallel["Parallel processing<br/>(sync.WaitGroup)"]
    GetDNS["GetRecordsInCache"]
    GetSSL["GetSSLInfo"]
    GetCatchall["Get catchall from alias"]
    GetBlacklist["GetBlacklistResult"]
    
    BuildResult["Build domain list with:<br/>- DNS records<br/>- SSL info<br/>- Multi-IP config<br/>- Blacklist check<br/>- Catchall"]
    
    GetRequest --> QueryDB
    QueryDB --> GetDefault
    GetDefault --> GetMultiIP
    GetMultiIP --> Parallel
    
    Parallel --> GetDNS
    Parallel --> GetSSL
    Parallel --> GetCatchall
    Parallel --> GetBlacklist
    
    GetDNS --> BuildResult
    GetSSL --> BuildResult
    GetCatchall --> BuildResult
    GetBlacklist --> BuildResult
```

For each domain, the system performs parallel goroutines to fetch:
1. **DNS Records**: From cache or fresh lookup
2. **SSL Certificate Info**: From `mail_service.Certificate.GetSSLInfo`
3. **Catchall Configuration**: From `alias` table
4. **Blacklist Check Results**: From blacklist service

**Sources:** [core/internal/service/domains/domains.go:195-343]()

### Blacklist Checking

Domains can be checked against email blacklists to monitor sender reputation. The blacklist check result includes:

```go
type BlacklistCheckResult struct {
    Time        int64             // Check timestamp
    Results     string            // Result summary
    IP          string            // Checked IP
    Tested      int               // Number of lists tested
    Passed      int               // Number passed
    Invalid     int               // Number invalid
    Blacklisted int               // Number blacklisted
    BlackList   []BlacklistDetail // Detailed results
}
```

**Sources:** [core/api/domains/v1/domains.go:60-76]()

## API Endpoints

### Domain Management Endpoints

| Endpoint | Method | Purpose | Controller |
|----------|--------|---------|------------|
| `/domains/create` | POST | Add new domain | [domains_v1_add_domain.go:18-77]() |
| `/domains/update` | POST | Update domain settings | [domains_v1_update_domain.go:17-130]() |
| `/domains/delete` | POST | Delete domain | Controller |
| `/domains/list` | GET | List domains with pagination | Controller |
| `/domains/all` | GET | Get all domains | Controller |
| `/domains/fresh_dns_records` | POST | Refresh DNS records | Controller |
| `/domains/set_ssl` | POST | Set custom SSL certificate | Controller |
| `/domains/get_ssl` | GET | Get SSL certificate info | Controller |
| `/domains/set_default_domain` | POST | Set default sender domain | Controller |

**Sources:** [core/api/domains/v1/domains.go:78-220]()

### Multi-IP Configuration Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/multi_ip_domain/apply` | POST | Apply multi-IP configurations |
| `/multi_ip_domain/test` | POST | Test domain DNS before applying |

**Sources:** [core/api/domains/v1/multi_ip_domain.go:8-38]()

### Certificate Management Endpoint

| Endpoint | Method | Purpose | Controller |
|----------|--------|---------|------------|
| `/domains/apply_cert` | POST | Apply Let's Encrypt certificate | [domains_v1_apply_cert.go:13-39]() |

**Sources:** [core/internal/controller/domains/domains_v1_apply_cert.go:13-39]()

## Background Maintenance

### DNS Record Refresh

DNS records are periodically refreshed to maintain up-to-date validation status:

- Runs via timer service
- Updates cache for all DNS record types (A, MX, SPF, DKIM, DMARC, PTR)
- Cache TTL: 600 seconds (10 minutes)
- Parallel goroutines for each record type per domain

**Sources:** [core/internal/service/domains/domains.go:375-472]()

### DKIM Configuration Repair

The system includes a repair function to fix DKIM signing configuration:

- Corrects invalid selector private key paths
- Updates file permissions (0644 for keys, 0755 for directories)
- Restarts Rspamd to apply changes

**Sources:** [core/internal/service/domains/domains.go:822-892]()

### SSL Certificate Auto-Renewal

Certificates are automatically renewed:

- Runs every 24 hours
- Renews certificates expiring within 3 days
- Processes console certificate first
- Then processes all domain certificates
- Uses admin account email for ACME registration

**Sources:** [core/internal/service/domains/ssl.go:316-372]()

---

