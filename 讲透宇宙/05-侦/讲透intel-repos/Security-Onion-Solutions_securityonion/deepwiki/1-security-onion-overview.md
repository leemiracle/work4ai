<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 1 Security Onion Overview · fetched 2026-11-19 -->

# Security Onion Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/DISCUSSION_TEMPLATE/2-4.yml](.github/DISCUSSION_TEMPLATE/2-4.yml)
- [DOWNLOAD_AND_VERIFY_ISO.md](DOWNLOAD_AND_VERIFY_ISO.md)
- [HOTFIX](HOTFIX)
- [README.md](README.md)
- [VERSION](VERSION)
- [pillar/top.sls](pillar/top.sls)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-checkin](salt/common/tools/sbin/so-checkin)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/common/tools/sbin_jinja/so-desktop-install](salt/common/tools/sbin_jinja/so-desktop-install)
- [salt/kibana/files/saved_objects.ndjson](salt/kibana/files/saved_objects.ndjson)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)
- [sigs/securityonion-2.4.111-20241217.iso.sig](sigs/securityonion-2.4.111-20241217.iso.sig)
- [sigs/securityonion-2.4.210-20260302.iso.sig](sigs/securityonion-2.4.210-20260302.iso.sig)
- [sigs/securityonion-2.4.90-20240729.iso.sig](sigs/securityonion-2.4.90-20240729.iso.sig)

</details>



Security Onion is an open-source Linux-based network security monitoring (NSM) platform that integrates multiple security tools for threat detection, hunting, and incident response. This page introduces the platform, its core purpose, versioning scheme, and release management approach.

## What is Security Onion?

Security Onion is a Linux distribution built on Oracle Linux 9 that provides a unified network security monitoring stack. The platform integrates:

- **Network Security Monitoring**: Zeek (protocol analysis), Suricata (IDS/IPS), full packet capture (Stenographer)
- **Data Pipeline**: Logstash (processing), Redis/Kafka (queuing), Elasticsearch (storage)
- **User Interfaces**: SOC Console (unified interface), Kibana (visualization)
- **Detection**: ElastAlert (Sigma rules), Strelka (file analysis with YARA)
- **Endpoint Monitoring**: Elastic Fleet and Agents
- **Configuration Management**: SaltStack for orchestration across distributed deployments
- **Authentication**: Kratos (identity management), Hydra (OAuth2)

The platform architecture is designed for scalability, supporting deployments from single-node evaluation systems to large distributed grids with specialized node roles.

Sources:
- [VERSION:1]()
- [README.md:1-51]()
- [setup/so-functions:854-892]() - OS detection
- [salt/common/tools/sbin/so-image-common:43-68]() - Core container list

## Versioning and Release Management

### Version Identification

Security Onion uses a semantic versioning scheme with the format `MAJOR.MINOR.PATCH`. The current version is tracked in multiple locations:

| Location | Purpose | Example Value |
|----------|---------|---------------|
| `/VERSION` | Repository version file | `2.4.210` |
| `/etc/soversion` | Installed version on nodes | `2.4.210` |
| `/HOTFIX` | Hotfix indicator | Empty file or hotfix identifier |
| `/DOWNLOAD_AND_VERIFY_ISO.md` | ISO release metadata | `2.4.210-20260302` |

**Version File Structure**
```mermaid
graph LR
    A["VERSION file"] --> B["2.4.210"]
    B --> C["Major: 2"]
    B --> D["Minor: 4"]
    B --> E["Patch: 210"]
    F["/etc/soversion"] --> G["Installed version"]
    H["HOTFIX file"] --> I["Empty or hotfix ID"]
```

The version is embedded into the system during installation via `so-setup` and can be queried from `/etc/soversion`. The `SOVERSION` variable is set in multiple scripts for version-aware operations.

Sources:
- [VERSION:1]()
- [HOTFIX:1]()
- [DOWNLOAD_AND_VERIFY_ISO.md:1-54]()
- [setup/so-variables:3]() - SOVERSION variable
- [salt/manager/tools/sbin/soup:14]() - INSTALLEDVERSION check

### Release Process

Security Onion releases follow this workflow:

**ISO Distribution Process**
```mermaid
flowchart TD
    A["VERSION update"] --> B["Build ISO image"]
    B --> C["Generate checksums<br/>MD5, SHA1, SHA256"]
    C --> D["GPG sign ISO"]
    D --> E["Publish to<br/>download.securityonion.net"]
    E --> F["Update<br/>DOWNLOAD_AND_VERIFY_ISO.md"]
    F --> G["Tag in GitHub<br/>2.4/main branch"]
```

Each ISO release includes:
- ISO image: `securityonion-{version}-{date}.iso`
- Signature file: `securityonion-{version}-{date}.iso.sig`
- Verification instructions with checksums
- GPG signing key at `/KEYS`

Sources:
- [DOWNLOAD_AND_VERIFY_ISO.md:1-54]() - Release metadata
- [sigs/securityonion-2.4.210-20260302.iso.sig:1-4]() - Signature file example
- [README.md:28-54]() - Documentation references

### Update Mechanism: soup

The `soup` utility (`/usr/sbin/soup`) manages updates for installed Security Onion systems. It handles version migrations, pillar updates, and Docker container updates.

**Update Process Flow**
```mermaid
sequenceDiagram
    participant U as soup
    participant V as VERSION check
    participant G as Git/ISO source
    participant S as Salt States
    participant D as Docker Registry
    participant N as Nodes
    
    U->>V: Read /etc/soversion
    V-->>U: INSTALLEDVERSION
    U->>G: Clone/mount update source
    G-->>U: UPDATE_DIR content
    U->>U: Execute preupgrade_changes()
    U->>S: Copy new salt/pillar files
    U->>D: Pull Docker images
    D->>D: Verify signatures (GPG)
    U->>S: Apply salt states
    S->>N: Distribute configuration
    U->>U: Execute postupgrade_changes()
    U->>V: Update /etc/soversion
```

**Key soup Components**

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Main script | `/salt/manager/tools/sbin/soup` | Update orchestration |
| Version tracking | `/etc/soversion` | Current version |
| Update directory | `/tmp/sogh/securityonion` (network)<br/>`/tmp/soagupdate/SecurityOnion` (airgap) | Downloaded update files |
| Default salt | `/opt/so/saltstack/default` | Base salt states/pillars |
| Local salt | `/opt/so/saltstack/local` | Customizations |
| Soup log | `/root/soup.log` | Update execution log |

The `preupgrade_changes()` and `postupgrade_changes()` functions in `soup` handle version-specific migrations (e.g., `up_to_2.4.210()`, `post_to_2.4.210()`).

Sources:
- [salt/manager/tools/sbin/soup:1-20]() - soup header and variables
- [salt/manager/tools/sbin/soup:440-471]() - preupgrade_changes
- [salt/manager/tools/sbin/soup:473-505]() - postupgrade_changes
- [salt/common/soup_scripts.sls:1-106]() - soup helper states

## Core Architecture

Security Onion implements a layered architecture with SaltStack orchestration managing distributed Docker containers:

**Deployment Architecture with Code Entities**
```mermaid
graph TB
    subgraph "Installation Layer"
        ISO["ISO Image<br/>securityonion-*.iso"]
        Setup["so-setup script<br/>/setup/so-setup"]
    end
    
    subgraph "Configuration Layer"
        SaltMaster["salt-master<br/>Manager node"]
        SaltMinion["salt-minion<br/>All nodes"]
        TopSLS["/salt/top.sls<br/>State definitions"]
        PillarTop["/pillar/top.sls<br/>Pillar assignments"]
    end
    
    subgraph "Container Layer"
        Registry["so-dockerregistry<br/>/nsm/docker-registry"]
        Containers["Docker containers<br/>ghcr.io/security-onion-solutions"]
    end
    
    subgraph "Data Collection"
        Zeek["so-zeek<br/>Protocol logs"]
        Suricata["so-suricata<br/>Alerts & metadata"]
        Steno["so-steno<br/>PCAP: /nsm/pcap"]
    end
    
    subgraph "Data Pipeline"
        Redis["so-redis<br/>Message buffer"]
        Kafka["so-kafka<br/>Distributed queue"]
        Logstash["so-logstash<br/>Data processing"]
    end
    
    subgraph "Storage & Search"
        ES["so-elasticsearch<br/>/nsm/elasticsearch"]
        ILM["Index Lifecycle<br/>policies in pillar"]
    end
    
    subgraph "User Interface"
        SOC["so-soc<br/>Port 443"]
        Kibana["so-kibana<br/>Embedded in SOC"]
        Nginx["so-nginx<br/>Reverse proxy"]
    end
    
    ISO --> Setup
    Setup --> SaltMaster
    SaltMaster --> SaltMinion
    SaltMaster --> TopSLS
    TopSLS --> PillarTop
    
    SaltMinion --> Registry
    Registry --> Containers
    
    Containers --> Zeek
    Containers --> Suricata
    Containers --> Steno
    Containers --> Redis
    Containers --> Kafka
    Containers --> Logstash
    Containers --> ES
    Containers --> SOC
    
    Zeek --> Redis
    Suricata --> Kafka
    Redis --> Logstash
    Kafka --> Logstash
    Logstash --> ES
    ES --> ILM
    ES --> Kibana
    Kibana --> SOC
    Nginx --> SOC
```

**Salt State Application by Node Role**

The `/salt/top.sls` file defines which states apply to each node type based on Salt grains. States are applied when `grains.saltversion` matches the required version and other conditions are met.

Sources:
- [salt/top.sls:10-34]() - Version gating and minion states
- [salt/top.sls:62-89]() - Eval node states
- [salt/top.sls:122-147]() - Manager node states
- [salt/allowed_states.map.jinja:1-162]() - Allowed states per role
- [salt/common/tools/sbin/so-image-common:43-80]() - Trusted container list

## Node Types and Roles

Security Onion supports various node types, each with specific roles. The role is defined in `/etc/salt/grains` and determines which components are installed on the node:

```mermaid
graph TD
    A["Security Onion Deployment"] --> B["Manager Node (so-manager)"]
    A --> C["Standalone Node (so-standalone)"]
    A --> D["Distributed Deployment"]
    
    D --> E["Manager Node (so-manager)"]
    D --> F["Sensor Nodes (so-sensor)"]
    D --> G["Search Nodes (so-searchnode)"]
    D --> H["Heavy Nodes (so-heavynode)"]
    D --> I["Fleet Nodes (so-fleet)"]
    D --> J["IDH Nodes (so-idh)"]
    D --> K["Import Nodes (so-import)"]
    D --> L["Receiver Nodes (so-receiver)"]
    D --> M["Desktop Nodes (so-desktop)"]
```

| Node Type | Primary Role | Key Components |
|-----------|--------------|----------------|
| Manager | Centralized management and configuration | Salt Master, SOC, Kibana, Elasticsearch |
| Standalone | All-in-one solution for smaller deployments | All services on a single node |
| Sensor | Network traffic capture and analysis | Zeek, Suricata, PCAP |
| Search | Data storage and search | Elasticsearch |
| Heavy | Combined sensor and search capabilities | Zeek, Suricata, PCAP, Elasticsearch |
| Fleet | Endpoint monitoring with Elastic Agents | Elastic Fleet Server |
| IDH | Intrusion Detection Honeypot | Deception services |
| Import | Importing and analyzing PCAP files | PCAP tools, analysis components |
| Receiver | Receiving data from remote sources | Logstash, Kafka |
| Desktop | Analysis workstation | SOC client and analysis tools |

Sources:
- [salt/top.sls:36-52]() - Sensor node states
- [salt/top.sls:84-112]() - Manager node states
- [setup/so-whiptail:584-716]() - Installation type selection
- [salt/allowed_states.map.jinja:10-225]() - Allowed states for different node types

## Installation Types

The `so-setup` script provides several installation types to accommodate different deployment scenarios:

```mermaid
flowchart TD
    A["so-setup"] --> B{"Installation Type"}
    B --> C["EVAL"]
    B --> D["STANDALONE"]
    B --> E["DISTRIBUTED"]
    B --> F["IMPORT"]
    B --> G["DESKTOP"]
    
    E --> H["MANAGER"]
    E --> I["SENSOR"]
    E --> J["SEARCHNODE"]
    E --> K["HEAVYNODE"]
    E --> L["FLEET"]
    E --> M["IDH"]
    E --> N["RECEIVER"]
```

| Installation Type | Description | Use Case |
|-------------------|-------------|----------|
| EVAL | Evaluation mode, not for production | Testing, learning |
| STANDALONE | All-in-one production install | Small environments |
| DISTRIBUTED | Multi-node deployment | Enterprise environments |
| IMPORT | Import PCAP or log files | Forensic analysis |
| DESKTOP | Desktop environment | Analyst workstation |

The DISTRIBUTED option has several sub-types (MANAGER, SENSOR, etc.) that allow you to build a customized deployment with specialized nodes for different functions.

Sources:
- [setup/so-whiptail:584-620]() - Installation type menu
- [setup/so-setup:412-627]() - Installation type handling
- [setup/so-functions:353-362]() - Installation type processing

## Data Flow

Data flows through Security Onion following this general pattern:

```mermaid
graph LR
    A["Network Traffic"] --> B["Zeek (so-zeek)"]
    A --> C["Suricata (so-suricata)"]
    A --> D["PCAP Capture (so-steno)"]
    
    B --> E["Logstash (so-logstash)"]
    C --> E
    F["System Logs"] --> E
    G["Elastic Agents (so-elastic-agent)"] --> E
    
    E --> H["Elasticsearch (so-elasticsearch)"]
    
    H --> I["Kibana (so-kibana)"]
    H --> J["Alerts (so-elastalert)"]
    H --> K["SOC Web Interface (so-soc)"]
```

1. **Data Collection**:
   - Network traffic is captured and analyzed by Zeek, Suricata, and stored as PCAP
   - Endpoint data is collected by Elastic Agents
   - System logs are collected from hosts

2. **Data Processing**:
   - Logstash receives data from all sources
   - Data is normalized, parsed, and enriched
   - Processed data is sent to Elasticsearch

3. **Data Storage and Analysis**:
   - Elasticsearch indexes and stores all data
   - Data is made available for search and analysis

4. **User Interface and Alerting**:
   - SOC web interface provides access to alerts, hunts, and dashboards
   - Kibana offers visualization and data exploration
   - ElastAlert generates alerts based on rules

Sources:
- [salt/common/tools/sbin/so-image-common:26-87]() - Container list defining components
- [salt/logstash/map.jinja:1-29]() - Logstash configuration
- [salt/elasticsearch/config.map.jinja:1-53]() - Elasticsearch configuration
- [salt/soc/merged.map.jinja:1-29]() - SOC interface configuration

## Core Components

### Network Security Monitoring

- **Zeek**: Formerly known as Bro, Zeek is a powerful network analysis framework that generates rich, protocol-specific logs about network activity.
- **Suricata**: An open-source threat detection engine capable of real-time intrusion detection (IDS), inline intrusion prevention (IPS), network security monitoring (NSM), and offline pcap processing.
- **PCAP**: Full packet capture for network traffic, providing complete network traffic recording for forensic analysis.

### Data Processing and Storage

- **Elasticsearch**: Distributed search and analytics engine for storing and querying security data.
- **Logstash**: Data processing pipeline that ingests, transforms, and enriches data from multiple sources.
- **Redis**: In-memory data structure store used as a cache and message broker.
- **Kafka**: Distributed streaming platform used in some deployments for high-throughput message handling.

### User Interface

- **SOC (Security Onion Console)**: Custom web interface providing access to alerts, hunts, cases, and other security functions.
- **Kibana**: Visualization platform for exploring and visualizing data in Elasticsearch.
- **Kratos**: Authentication service for managing user identities.
- **Hydra**: OAuth2 service for authorization.

### Management

- **SaltStack**: Configuration management and orchestration system for managing Security Onion nodes.
- **InfluxDB**: Time-series database for storing system metrics.
- **Telegraf**: Agent for collecting and reporting metrics.
- **Docker**: Containerization platform for running Security Onion components.

Sources:
- [salt/common/tools/sbin/so-image-common:26-87]() - Container list
- [salt/soc/defaults.yaml:1-115]() - SOC configuration defaults
- [salt/soc/soc_soc.yaml:1-48]() - SOC configuration options

## Configuration Management

Security Onion uses SaltStack for configuration management, with Salt states defined in the `/salt` directory and pillar data in the `/pillar` directory:

```mermaid
graph TD
    A["so-setup (Installation)"] --> B["Salt Configuration"]
    B --> C["Salt States (/salt/)"]
    B --> D["Salt Pillars (/pillar/)"]
    
    C --> E["Node Configuration"]
    D --> E
    
    E --> F["Docker Containers"]
    F --> G["Application Services"]
    
    H["soup (Updates)"] --> I["Salt State Updates"]
    I --> E
```

The `top.sls` files in both `/salt` and `/pillar` directories define which states and pillar data are applied to each node type. This ensures that nodes receive the appropriate configuration based on their role in the deployment.

Salt states manage all aspects of the system, including:
- Package installation
- Service configuration
- Docker container management
- Firewall rules
- System settings

Sources:
- [salt/top.sls:1-289]() - Salt state definitions
- [pillar/top.sls:1-296]() - Pillar data definitions
- [setup/so-functions:499-551]() - Salt minion configuration

## Updates and Maintenance

Security Onion includes the `soup` (Security Onion UPdater) utility for updating the platform:

```mermaid
flowchart TD
    A["soup"] --> B{"Update Available?"}
    B -->|Yes| C["Backup Configuration"]
    C --> D["Download Updates"]
    D --> E["Update Salt States/Pillars"]
    E --> F["Update Docker Images"]
    F --> G["Apply Salt States"]
    B -->|No| H["No Action Needed"]
```

The update process includes:
- Checking for available updates
- Backing up current configuration
- Updating Salt states and pillar data
- Updating Docker images
- Applying the updated configuration through Salt states

The soup utility ensures that updates can be applied consistently across all nodes in a Security Onion deployment.

Sources:
- [salt/manager/tools/sbin/soup:1-439]() - Update script
- [salt/common/soup_scripts.sls:1-62]() - Helper scripts for updates
- [salt/common/tools/sbin/so-common:1-48]() - Common functions

## Summary

Security Onion provides a comprehensive, integrated platform for network security monitoring, combining the best open-source security tools into a unified solution. Its modular architecture supports deployments ranging from small standalone instances to large distributed environments with specialized nodes.

For more detailed information on specific aspects of Security Onion, refer to the other sections of this documentation.

---

