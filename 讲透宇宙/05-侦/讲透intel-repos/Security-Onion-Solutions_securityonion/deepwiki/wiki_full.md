# Page: Security Onion Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/top.sls](pillar/top.sls)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/elastalert/init.sls](salt/elastalert/init.sls)
- [salt/elasticsearch/files/ingest/logscan.alert](salt/elasticsearch/files/ingest/logscan.alert)
- [salt/elasticsearch/init.sls](salt/elasticsearch/init.sls)
- [salt/kibana/init.sls](salt/kibana/init.sls)
- [salt/logstash/init.sls](salt/logstash/init.sls)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/redis/init.sls](salt/redis/init.sls)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Security Onion's system architecture, including its layered design, configuration management system, component organization, and data flow patterns. It explains how the various subsystems integrate to form a complete network security monitoring platform.

For detailed information about specific node types (Manager, Sensor, Heavy Node, Search Node, etc.) and their individual purposes, see [Node Types and Roles](#1.2). For installation procedures, see [Installation and Setup](#2). For configuration management details, see [Configuration Management (Salt)](#3).

## Layered Architecture

Security Onion is organized into six primary functional layers that build upon each other:

```mermaid
graph TB
    subgraph "Layer 1: Installation & Update"
        ISO["ISO/Network Install<br/>(so-setup)"]
        SOUP["System Updates<br/>(soup)"]
    end
    
    subgraph "Layer 2: Configuration Management"
        SaltMaster["salt-master<br/>(Manager nodes)"]
        SaltMinion["salt-minion<br/>(All nodes)"]
        Pillars["Pillar Data<br/>(/opt/so/saltstack/local/pillar)"]
        States["Salt States<br/>(/opt/so/saltstack/default/salt)"]
    end
    
    subgraph "Layer 3: Infrastructure Services"
        Docker["Docker<br/>(Container Runtime)"]
        Registry["Docker Registry<br/>(so-dockerregistry)"]
        CA["Certificate Authority<br/>(/etc/pki/ca.crt)"]
        Firewall["Firewall<br/>(iptables)"]
    end
    
    subgraph "Layer 4: Data Collection & Processing"
        Sensors["Network Sensors<br/>(Suricata, Zeek)"]
        Pipeline["Data Pipeline<br/>(Redis/Kafka/Logstash)"]
        Storage["Data Storage<br/>(Elasticsearch)"]
    end
    
    subgraph "Layer 5: Analysis & Detection"
        ElastAlert["ElastAlert<br/>(Sigma Rules)"]
        Strelka["Strelka<br/>(File Analysis)"]
        Fleet["Elastic Fleet<br/>(Endpoint Agents)"]
    end
    
    subgraph "Layer 6: Presentation & Management"
        SOC["SOC Console<br/>(so-soc)"]
        Kibana["Kibana<br/>(so-kibana)"]
        API["Management APIs"]
    end
    
    ISO --> SaltMaster
    SOUP --> SaltMaster
    SaltMaster --> SaltMinion
    SaltMaster --> Pillars
    SaltMaster --> States
    
    States --> Docker
    States --> Registry
    States --> CA
    States --> Firewall
    
    Docker --> Sensors
    Docker --> Pipeline
    Docker --> Storage
    
    Storage --> ElastAlert
    Storage --> Strelka
    Storage --> Fleet
    
    Storage --> SOC
    Storage --> Kibana
    Storage --> API
```

**Sources:** [salt/top.sls:1-304](), [setup/so-setup:1-863](), [salt/manager/tools/sbin/soup:1-203]()

## Configuration Management via SaltStack

Security Onion uses SaltStack as its orchestration and configuration management system. All services are deployed and configured through Salt states.

### State Application Flow

```mermaid
graph LR
    top["top.sls<br/>(State Assignments)"]
    pillar_top["pillar/top.sls<br/>(Pillar Assignments)"]
    
    subgraph "State Evaluation"
        allowed["allowed_states.map.jinja"]
        role["grains.role"]
        saltver["grains.saltversion"]
    end
    
    subgraph "Configuration Sources"
        defaults["salt/*/defaults.yaml"]
        soc_pillar["pillar/*/soc_*.sls"]
        adv_pillar["pillar/*/adv_*.sls"]
        minion_pillar["pillar/minions/*.sls"]
    end
    
    subgraph "State Modules"
        common["common.sls"]
        elasticsearch["elasticsearch/init.sls"]
        logstash["logstash/init.sls"]
        kibana["kibana/init.sls"]
        sensor["sensor states"]
    end
    
    subgraph "Rendered Config"
        configs["/opt/so/conf/*"]
        containers["Docker Containers"]
    end
    
    top --> allowed
    pillar_top --> allowed
    role --> allowed
    saltver --> allowed
    
    allowed --> common
    allowed --> elasticsearch
    allowed --> logstash
    allowed --> kibana
    allowed --> sensor
    
    defaults --> elasticsearch
    defaults --> logstash
    defaults --> kibana
    
    soc_pillar --> configs
    adv_pillar --> configs
    minion_pillar --> configs
    
    common --> configs
    elasticsearch --> configs
    logstash --> configs
    kibana --> configs
    sensor --> configs
    
    configs --> containers
```

**Sources:** [salt/top.sls:10-304](), [pillar/top.sls:1-332](), [salt/allowed_states.map.jinja:1-159]()

### State Targeting System

Security Onion uses a compound targeting system to determine which states apply to which nodes:

| Targeting Condition | Example | Purpose |
|-------------------|---------|---------|
| Role-based | `'*_manager or *_eval'` | Apply states to specific node types |
| Salt version | `'G@saltversion:{{saltversion}}'` | Ensure minion is on correct version |
| Pillar presence | `'I@node_data:False'` | Conditional state application |
| Compound matching | `'( *_manager* ) and G@saltversion:3010.1'` | Complex targeting logic |

The `allowed_states` map ([salt/allowed_states.map.jinja:1-159]()) defines which states are permitted for each role, preventing invalid state application.

**Sources:** [salt/top.sls:26-50](), [salt/allowed_states.map.jinja:68-151]()

### Configuration Hierarchy

```mermaid
graph TD
    subgraph "Priority Order (Lowest to Highest)"
        D["defaults.yaml<br/>(Component Defaults)"]
        G["global/soc_global.sls<br/>(Grid-wide Settings)"]
        S["*/soc_*.sls<br/>(Service Settings)"]
        M["minions/hostname.sls<br/>(Node-specific)"]
        A["*/adv_*.sls<br/>(Advanced Overrides)"]
    end
    
    D --> Merge["Jinja Merge Logic<br/>(*.map.jinja)"]
    G --> Merge
    S --> Merge
    M --> Merge
    A --> Merge
    
    Merge --> Final["Final Configuration<br/>(COMPONENTMERGED)"]
    
    Final --> Template["Config Templates<br/>(/opt/so/conf/*)"]
```

Each component (Elasticsearch, Logstash, Kibana, etc.) follows this pattern:

1. **defaults.yaml**: Base configuration with sensible defaults
2. **soc_global.sls**: Grid-wide settings (airgap, proxy, pipeline type)
3. **soc_component.sls**: Service-specific configuration
4. **minions/hostname.sls**: Node-specific overrides
5. **adv_component.sls**: Advanced user customizations

The merge happens in `*.map.jinja` files using Salt's `merge()` function.

**Sources:** [salt/elasticsearch/config.map.jinja]() (referenced), [pillar/top.sls:3-22]()

## Component Organization

### Core Services and States

Security Onion components are organized as Salt state modules, each with a consistent structure:

```mermaid
graph TD
    subgraph "State Module Pattern"
        init["component/init.sls<br/>(Conditional Include)"]
        enabled["component/enabled.sls<br/>(Container & Config)"]
        disabled["component/disabled.sls<br/>(Cleanup)"]
        config["component/config.sls<br/>(Config Files)"]
        sostatus["component/sostatus.sls<br/>(Status Registration)"]
    end
    
    init -->|"if enabled"| enabled
    init -->|"if not enabled"| disabled
    
    enabled --> config
    enabled --> sostatus
    
    subgraph "Example: Elasticsearch"
        es_init["elasticsearch/init.sls"]
        es_enabled["elasticsearch/enabled.sls"]
        es_map["elasticsearch/config.map.jinja"]
    end
    
    subgraph "Example: Logstash"
        ls_init["logstash/init.sls"]
        ls_enabled["logstash/enabled.sls"]
        ls_map["logstash/map.jinja"]
    end
    
    subgraph "Example: Strelka Backend"
        st_init["strelka/backend/init.sls"]
        st_enabled["strelka/backend/enabled.sls"]
        st_config["strelka/backend/config.sls"]
    end
```

**Pattern Implementation Examples:**

- **Elasticsearch**: [salt/elasticsearch/init.sls:1-14]() checks `ELASTICSEARCHMERGED.enabled` to include either `elasticsearch.enabled` or `elasticsearch.disabled`
- **Logstash**: [salt/logstash/init.sls:1-14]() follows same pattern with `LOGSTASH_MERGED.enabled`
- **Kibana**: [salt/kibana/init.sls:1-17]() includes additional states for config and dashboard loading
- **Strelka Backend**: [salt/strelka/backend/init.sls:1-14]() and [salt/strelka/backend/config.sls:1-59]()

**Sources:** [salt/elasticsearch/init.sls:1-14](), [salt/logstash/init.sls:1-14](), [salt/kibana/init.sls:1-17](), [salt/strelka/backend/init.sls:1-14]()

### Common States

All nodes receive a base set of common states defined in [salt/common/init.sls:1-275]():

| State Purpose | Implementation | Key Components |
|--------------|----------------|----------------|
| User/Group Management | `socoregroup`, `socore` | UID 939, GID 939 |
| Directory Structure | `soconfperms`, `statedir`, `salttmp` | `/opt/so/conf`, `/opt/so/state`, `/opt/so/tmp` |
| System Configuration | `net.core.wmem_default`, `kernel.printk` | Sysctl tuning |
| Monitoring | `so-status_check_cron` | Every minute status collection |
| Elasticsearch Auth | `elastic_curl_config` | `/opt/so/conf/elasticsearch/curl.config` |
| Management Tools | `common_sbin`, `common_sbin_jinja` | Scripts in `/usr/sbin` |

**Sources:** [salt/common/init.sls:28-61](), [salt/common/init.sls:125-151](), [salt/common/init.sls:209-218]()

## Data Flow Architecture

Security Onion supports two primary data pipeline architectures, configured via the `global.pipeline` pillar value.

### Pipeline Architecture Comparison

```mermaid
graph LR
    subgraph "REDIS Pipeline (Eval/Small Deployments)"
        S1["Sensors<br/>(Suricata/Zeek)"]
        R1["Redis<br/>(so-redis)"]
        L1["Logstash<br/>(Manager)"]
        E1["Elasticsearch"]
        
        S1 -->|"JSON over TCP"| R1
        R1 -->|"redis input"| L1
        L1 -->|"elasticsearch output"| E1
    end
    
    subgraph "KAFKA Pipeline (Production/Distributed)"
        S2["Sensors<br/>(Suricata/Zeek)"]
        K2["Kafka<br/>(so-kafka)"]
        L2["Logstash<br/>(Multiple nodes)"]
        E2["Elasticsearch"]
        
        S2 -->|"JSON over TCP"| K2
        K2 -->|"kafka input"| L2
        L2 -->|"elasticsearch output"| E2
    end
```

The pipeline type is determined by:
1. Node role (eval/standalone default to REDIS)
2. Explicit configuration in `global.pipeline` pillar
3. Presence of Kafka-related pillars

**Sources:** [salt/redis/init.sls:10-14](), [pillar/top.sls:58-60](), [pillar/top.sls:195-197]()

### Data Flow Control Flow

```mermaid
graph TD
    Start["Data Collection"]
    
    Start --> Sensor["Sensor Captures<br/>(Zeek: /nsm/zeek/logs)<br/>(Suricata: EVE JSON)"]
    
    Sensor --> Pipeline_Check{{"global.pipeline"}}
    
    Pipeline_Check -->|"REDIS"| Redis["Redis Queue<br/>(port 6379)<br/>redis.enabled=True"]
    Pipeline_Check -->|"KAFKA"| Kafka["Kafka Topic<br/>(port 9092)<br/>kafka.enabled=True"]
    
    Redis --> LS_Redis["Logstash<br/>(redis input plugin)"]
    Kafka --> LS_Kafka["Logstash<br/>(kafka input plugin)"]
    
    LS_Redis --> Transform["Transform<br/>(filters/*.conf)"]
    LS_Kafka --> Transform
    
    Transform --> ES["Elasticsearch<br/>(elasticsearch output)"]
    
    ES --> ILM["Index Lifecycle<br/>(hot/warm/cold)"]
    
    ES --> UI["User Interfaces<br/>(SOC, Kibana)"]
```

**Logstash Configuration Structure:**

Logstash pipelines are role-based and configured in [salt/logstash/map.jinja]() (referenced):

| Role | Input Sources | Output Destinations |
|------|--------------|---------------------|
| Manager | Redis/Kafka, Beats (9001), Fleet (8002) | Elasticsearch |
| Search Node | Kafka | Elasticsearch (local) |
| Heavy Node | Local sensors | Elasticsearch (local) |
| Receiver | Beats (9001) | Kafka |

**Sources:** [salt/redis/init.sls:10-14](), [pillar/top.sls:138-140](), [salt/logstash/init.sls:1-14]()

## Deployment Architecture

### Installation Process

Security Onion can be installed via two methods, both orchestrated by `so-setup`:

```mermaid
graph TD
    Start["Installation Start"]
    
    Start --> Method{{"Installation Method"}}
    
    Method -->|"ISO"| ISO_Setup["so-setup iso<br/>(setup/so-setup:113-120)"]
    Method -->|"Network"| Net_Setup["so-setup network<br/>(setup/so-setup:257-265)"]
    
    ISO_Setup --> OS_Detect["detect_os()<br/>(setup/so-functions:853-927)"]
    Net_Setup --> OS_Detect
    
    OS_Detect --> Role_Select["whiptail_install_type()<br/>(setup/so-whiptail:584-619)"]
    
    Role_Select --> Salt_Install["saltify()<br/>Install salt-minion"]
    
    Salt_Install --> Minion_Config["configure_minion()<br/>(setup/so-functions:499-545)"]
    
    Minion_Config --> Master_Check{{"Is Manager Role?"}}
    
    Master_Check -->|"Yes"| CA_Gen["generate_ca()<br/>(setup/so-functions:1117-1122)"]
    Master_Check -->|"No"| Connect["Connect to Manager<br/>Salt Master"]
    
    CA_Gen --> Registry["Docker Registry Seed<br/>docker_seed_registry()<br/>(setup/so-functions:988-1007)"]
    
    Registry --> Highstate["salt-call state.highstate<br/>(Apply all states)"]
    Connect --> Highstate
    
    Highstate --> Verify["verify_setup()<br/>Post-install checks"]
```

**Key Installation Functions:**

- `so-setup`: Main entry point ([setup/so-setup:1-863]())
- `detect_os()`: Identifies OS for package management ([setup/so-functions:853-927]())
- `configure_minion()`: Creates `/etc/salt/minion` config ([setup/so-functions:499-545]())
- `generate_ca()`: Establishes PKI infrastructure ([setup/so-functions:1117-1122]())
- `docker_seed_registry()`: Populates local registry ([setup/so-functions:988-1007]())

**Sources:** [setup/so-setup:1-863](), [setup/so-functions:499-545](), [setup/so-functions:853-927](), [setup/so-functions:1117-1122]()

### Update Process

System updates are managed by the `soup` utility on manager nodes:

```mermaid
graph TD
    Start["soup Execution"]
    
    Start --> Airgap{{"Airgap Mode?"}}
    
    Airgap -->|"Yes"| Mount["airgap_mounted()<br/>Mount ISO"]
    Airgap -->|"No"| Clone["clone_to_tmp()<br/>Git clone from GitHub"]
    
    Mount --> Update_Dir["UPDATE_DIR=/tmp/soagupdate"]
    Clone --> Update_Dir2["UPDATE_DIR=/tmp/sogh/securityonion"]
    
    Update_Dir --> Pre["preupgrade_changes()<br/>(soup:439-471)"]
    Update_Dir2 --> Pre
    
    Pre --> Scripts["Update soup Scripts<br/>common.soup_scripts state"]
    
    Scripts --> Copy["copy_new_files()<br/>(so-common:222-240)"]
    
    Copy --> Containers["update_docker_containers()<br/>(so-image-common:83-202)"]
    
    Containers --> Highstate["salt-call state.highstate"]
    
    Highstate --> Post["postupgrade_changes()<br/>(soup:473-505)"]
    
    Post --> Verify["Verify Version<br/>(cat /etc/soversion)"]
```

**Soup Update States and Functions:**

- Version-specific migrations: `up_to_2.4.X()` functions ([salt/manager/tools/sbin/soup:442-470]())
- Script updates: [salt/common/soup_scripts.sls:1-113]()
- File synchronization: `copy_new_files()` ([salt/common/tools/sbin/so-common:222-240]())
- Container updates: `update_docker_containers()` ([salt/common/tools/sbin/so-image-common:83-202]())

**Sources:** [salt/manager/tools/sbin/soup:1-203](), [salt/common/soup_scripts.sls:26-72](), [salt/common/tools/sbin/so-common:222-240](), [salt/common/tools/sbin/so-image-common:83-202]()

## Service State Management

Security Onion services are managed as Docker containers orchestrated by Salt. The state system provides automatic service lifecycle management.

### Service State Pattern

Each service follows a consistent pattern:

1. **Conditional Inclusion**: `init.sls` checks if service is enabled
2. **Configuration Generation**: Pillar data merged and templated to config files
3. **Container Deployment**: Docker container created with proper mounts and networking
4. **Status Registration**: Service added to `/opt/so/conf/so-status/so-status.conf`

Example for Strelka backend ([salt/strelka/backend/config.sls:1-59]()):

```
backend_backend_config:
  file.managed:
    - name: /opt/so/conf/strelka/backend/backend.yaml
    - source: salt://strelka/backend/files/backend.yaml.jinja
    - template: jinja

append_so-strelka-backend_so-status.conf:
  file.append:
    - name: /opt/so/conf/so-status/so-status.conf
    - text: so-strelka-backend
```

**Sources:** [salt/strelka/backend/config.sls:14-33](), [salt/strelka/backend/sostatus.sls:9-13]()

### Status Monitoring

The `so-status` script ([salt/common/init.sls:174-178]()) monitors all registered services:

- Collects status every minute via cron ([salt/common/init.sls:210-218]())
- Outputs JSON to `/opt/so/log/sostatus/status.log`
- Used by SOC UI to display grid status
- Services self-register in `sostatus.sls` states

**Sources:** [salt/common/init.sls:174-178](), [salt/common/init.sls:210-218](), [salt/strelka/backend/sostatus.sls:9-13]()

## Integration Points

Security Onion components integrate through several well-defined interfaces:

| Interface Type | Implementation | Purpose |
|---------------|----------------|---------|
| Elasticsearch API | `/opt/so/conf/elasticsearch/curl.config` | Authentication for ES queries |
| Kibana Saved Objects | `kibana.so_config_load` state | Dashboard and visualization deployment |
| Fleet Server API | ElasticFleet outputs | Endpoint agent management |
| InfluxDB Metrics | Telegraf UDP 8094 | System monitoring ([salt/_modules/telegraf.py:1-17]()) |
| Salt Mine | `salt.master.mine_update_highstate` | Inter-node service discovery |

**Sources:** [salt/common/init.sls:110-122](), [salt/kibana/init.sls:11-13](), [salt/_modules/telegraf.py:9-16](), [salt/top.sls:29-29]()

---

# Page: Node Types and Roles

# Node Types and Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/top.sls](pillar/top.sls)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



This page describes the various node types available in Security Onion 2.x and their specific roles within a deployment. Understanding these node types is essential for planning and implementing an effective Security Onion deployment that meets your organization's monitoring requirements. For information about overall architecture, see [Architecture Overview](#1.1).

## Node Type Overview

Security Onion supports different types of nodes, each serving a specific function in the monitoring ecosystem. Nodes can be deployed individually or as part of a distributed grid, allowing for flexible scaling based on organizational needs.

```mermaid
graph TD
    subgraph "Node Types"
        A["Manager Node"] --- B["Standalone Node"]
        A --- C["Sensor Node"]
        A --- D["Search Node"]
        A --- E["Heavy Node"]
        A --- F["Fleet Node"]
        A --- G["IDH Node"]
        A --- H["Import Node"]
        A --- I["Receiver Node"]
        A --- J["Desktop Node"]
        A --- K["Evaluation Node"]
    end
```

Sources: [salt/top.sls:10-289](), [setup/so-setup:584-616](), [setup/so-whiptail:584-689]()

## Node Type Comparison

The following table outlines the primary roles and characteristics of each node type:

| Node Type | Description | Primary Functions | Use Case |
|-----------|-------------|-------------------|----------|
| Manager | Central management node | Salt master, configuration management, web interface | Central point for grid management |
| Standalone | All-in-one solution | Monitoring, analysis, and management | Small deployments with a single server |
| Sensor | Network traffic analysis | Traffic capture, Zeek, Suricata | Monitoring network traffic at specific points |
| Search Node | Data storage and search | Elasticsearch | Scaling data storage and search capacity |
| Heavy Node | Combination of sensor and search | Traffic analysis, data storage | Distributed sites requiring local analysis and storage |
| Fleet | Elastic agent management | Elastic Fleet Server | Managing endpoint agents at scale |
| IDH | Honeypot services | Various emulated network services | Detecting targeted attacks |
| Import | PCAP and log importing | Importing and analyzing offline data | Forensic analysis of collected data |
| Receiver | Data collection | Collecting data from remote sensors | Aggregation point for distributed sensors |
| Desktop | Client workstation | Analysis tools | SOC analyst workstation |
| Evaluation | Testing deployment | All functions in a single box | Testing and evaluation purposes |

Sources: [setup/so-functions:583-607](), [setup/so-whiptail:584-689](), [salt/top.sls:35-289]()

## Services by Node Type

Each node type runs specific services based on its intended role. The following diagram shows which core services run on each node type:

```mermaid
flowchart TD
    subgraph "Service Distribution"
        direction TB
        
        subgraph "Core Management Services"
            Salt["Salt Master"]
            SOC["SOC Web Interface"]
            Kibana["Kibana"]
            Registry["Docker Registry"]
        end
        
        subgraph "Data Processing Services"
            ES["Elasticsearch"]
            Logstash["Logstash"]
            Redis["Redis"]
            Kafka["Kafka"]
        end
        
        subgraph "Collection Services"
            Zeek["Zeek"]
            Suricata["Suricata"]
            PCAP["PCAP Capture"]
            Strelka["Strelka File Analysis"]
        end
        
        subgraph "Other Services"
            ElasticFleet["Elastic Fleet"]
            IDH["IDH Services"]
            Telegraf["Telegraf"]
        end
    end
    
    Manager --> Salt & SOC & Kibana & Registry
    Manager --> Logstash & Redis & Kafka
    Manager -.-> ES
    
    Standalone --> Salt & SOC & Kibana & Registry
    Standalone --> ES & Logstash & Redis & Kafka
    Standalone --> Zeek & Suricata & PCAP & Strelka
    
    Sensor --> Zeek & Suricata & PCAP
    Sensor --> Telegraf
    
    SearchNode --> ES
    SearchNode --> Logstash
    SearchNode --> Kafka
    
    HeavyNode --> Zeek & Suricata & PCAP
    HeavyNode --> ES & Logstash & Redis
    
    Fleet --> ElasticFleet
    Fleet --> Logstash
    
    IDHNode --> IDH
    
    Import --> Salt & SOC & Kibana & Registry
    Import --> ES
    Import --> Zeek & Suricata & PCAP
    
    Receiver --> Logstash & Redis & Kafka
    
    Eval --> All["All Services"]
```

Sources: [salt/top.sls:35-289](), [salt/allowed_states.map.jinja:15-212](), [pillar/top.sls:1-322]()

## Node Type Detailed Descriptions

### Manager Node

The Manager node is the central control point for a Security Onion grid. It runs the Salt Master service and is responsible for managing the configuration of all other nodes in the grid.

**Core Services:**
- Salt Master
- SOC Web Interface
- Docker Registry
- Elasticsearch management
- Kibana
- Strelka Manager
- Elastic Fleet Package Registry

**Resource Requirements:**
- Minimum 16GB RAM
- 4+ CPU cores
- 100GB+ storage

Sources: [setup/so-functions:581-593](), [salt/top.sls:84-113](), [pillar/top.sls:29-72]()

### Standalone Node

The Standalone node combines all features into a single server. It's suitable for small deployments or testing environments.

**Core Services:**
- All services (Management, Collection, Processing)
- Full network monitoring capability
- Local data analysis and storage

**Resource Requirements:**
- Minimum 16GB RAM (32GB+ recommended)
- 4+ CPU cores (8+ recommended)
- 200GB+ storage

Sources: [setup/so-functions:594-606](), [salt/top.sls:115-149](), [pillar/top.sls:140-195]()

### Sensor Node

The Sensor node focuses on collecting and analyzing network traffic. It runs packet capture tools and sends the processed data to the Manager or Search nodes.

**Core Services:**
- Zeek
- Suricata
- PCAP capture
- Strelka File Analysis

**Resource Requirements:**
- Minimum 12GB RAM
- 4+ CPU cores
- 100GB+ storage
- 2+ Network interfaces

Sources: [setup/so-functions:607-616](), [salt/top.sls:36-51](), [pillar/top.sls:75-90]()

### Search Node

The Search node is dedicated to data storage and search capabilities. It runs Elasticsearch to provide scalable data storage and querying for the grid.

**Core Services:**
- Elasticsearch
- Logstash
- Kafka

**Resource Requirements:**
- Minimum 16GB RAM
- 4+ CPU cores
- 100GB+ storage

Sources: [setup/so-functions:617-624](), [salt/top.sls:151-162](), [pillar/top.sls:225-242]()

### Heavy Node

The Heavy Node combines the features of both Sensor and Search nodes, providing local collection, processing, and storage capabilities.

**Core Services:**
- Zeek
- Suricata
- PCAP capture
- Elasticsearch
- Logstash
- Redis

**Resource Requirements:**
- Minimum 16GB RAM
- 4+ CPU cores
- 200GB+ storage
- 2+ Network interfaces

Sources: [setup/so-functions:625-638](), [salt/top.sls:195-213](), [pillar/top.sls:197-218]()

### Fleet Node

The Fleet Node is dedicated to managing Elastic Agents deployed across your environment. It provides agent management, policy enforcement, and data collection.

**Core Services:**
- Elastic Fleet Server
- Logstash

**Resource Requirements:**
- Minimum 4GB RAM
- 4+ CPU cores
- 50GB+ storage

Sources: [setup/so-functions:639-646](), [salt/top.sls:263-274](), [pillar/top.sls:307-316]()

### IDH Node (Intrusion Detection Honeypot)

The IDH Node acts as a honeypot, emulating various network services to detect and analyze targeted attacks.

**Core Services:**
- IDH service containers (configurable)
- Emulated network services

**Resource Requirements:**
- Minimum 1GB RAM
- 2+ CPU cores
- 12GB+ storage

Sources: [setup/so-functions:647-654](), [setup/so-whiptail:532-579](), [salt/top.sls:254-262](), [pillar/top.sls:219-224]()

### Import Node

The Import Node is designed for importing and analyzing packet captures (PCAP) or log files from external sources.

**Core Services:**
- PCAP processing
- Zeek
- Suricata
- Elasticsearch
- Kibana

**Resource Requirements:**
- Minimum 4GB RAM
- 2+ CPU cores
- 50GB+ storage

Sources: [setup/so-functions:655-666](), [salt/top.sls:214-241](), [pillar/top.sls:262-306]()

### Receiver Node

The Receiver Node collects data from remote sensors or other sources and forwards it to the core infrastructure for processing and storage.

**Core Services:**
- Logstash
- Redis
- Kafka

**Resource Requirements:**
- Minimum 8GB RAM
- 2+ CPU cores
- 100GB+ storage

Sources: [setup/so-functions:667-673](), [salt/top.sls:242-253](), [pillar/top.sls:246-261]()

### Desktop Node

The Desktop Node provides a Security Onion workstation environment for analysts, with access to the tools needed for security monitoring and analysis.

**Core Services:**
- Sensoroni
- Telegraf
- Elastic Agent

**Resource Requirements:**
- Minimum requirements depend on usage

Sources: [setup/so-whiptail:47-102](), [salt/top.sls:275-280](), [pillar/top.sls:318-322]()

### Evaluation Node

The Evaluation Node is similar to a Standalone node but optimized for testing and evaluation purposes. It's not intended for production use.

**Core Services:**
- All services (similar to Standalone)
- Optimized for smaller hardware

**Resource Requirements:**
- Minimum 8GB RAM
- 4+ CPU cores
- 100GB+ storage

Sources: [setup/so-functions:552-580](), [salt/top.sls:52-83](), [pillar/top.sls:92-139]()

## Deployment Architecture Patterns

Security Onion supports several deployment patterns based on organizational requirements:

```mermaid
graph TD
    subgraph "Single-Node Deployment"
        A1["Standalone/Eval Node"] --- B1["All Services"]
    end
    
    subgraph "Basic Distributed Deployment"
        A2["Manager Node"] --- B2["Management Services"]
        A2 --- C2["Sensor Node 1"]
        A2 --- D2["Sensor Node 2"]
        A2 --- E2["Search Node"]
    end
    
    subgraph "Advanced Distributed Deployment"
        A3["Manager Node"] --- B3["Management Services"]
        A3 --- C3["Sensor Node 1"]
        A3 --- D3["Sensor Node 2"]
        A3 --- E3["Search Node Cluster"]
        A3 --- F3["Fleet Node"]
        A3 --- G3["IDH Node"]
        A3 --- H3["Receiver Node"]
        C3 --- I3["Heavy Node"]
    end
```

Sources: [setup/so-setup:583-616](), [setup/so-whiptail:584-689](), [salt/orch/deploy_newnode.sls:1-29]()

## Salt Configuration Architecture

Security Onion uses SaltStack for configuration management. Each node is configured as a Salt minion, with Manager nodes (including Standalone and Eval) running the Salt master service.

```mermaid
graph TD
    subgraph "Salt Configuration"
        A["Salt Master<br>(Manager Node)"] --> B["Salt Minion<br>(Manager Node)"]
        A --> C["Salt Minion<br>(Sensor Node)"]
        A --> D["Salt Minion<br>(Search Node)"]
        A --> E["Salt Minion<br>(Heavy Node)"]
        A --> F["Salt Minion<br>(Fleet Node)"]
        A --> G["Salt Minion<br>(IDH Node)"]
        A --> H["Salt Minion<br>(Receiver Node)"]
        
        B --> I["Local Configuration"]
        C --> J["Local Configuration"]
        D --> K["Local Configuration"]
        E --> L["Local Configuration"]
        F --> M["Local Configuration"]
        G --> N["Local Configuration"]
        H --> O["Local Configuration"]
    end
```

Each node has a specific Salt minion configuration that defines its role and the services it runs. This is determined during setup and stored in Salt grains and pillars.

Sources: [setup/so-functions:499-551](), [salt/manager/tools/sbin/so-minion:1-628](), [salt/top.sls:10-289]()

## Node Pillar Structure

Each node type has specific pillar files that define its configuration. The following table shows the key pillar files for each node type:

| Node Type | Primary Pillar Files |
|-----------|---------------------|
| Manager | elasticsearch, kibana, logstash, manager, soc, kratos, hydra, redis, influxdb |
| Standalone | All pillars (similar to Manager + Sensor) |
| Sensor | zeek, suricata, pcap, bpf, strelka |
| Search Node | elasticsearch, logstash, redis, kafka |
| Heavy Node | elasticsearch, logstash, redis, zeek, suricata, pcap, strelka |
| Fleet | elasticfleet, logstash |
| IDH | idh |
| Import | elasticsearch, kibana, soc, pcap, zeek, suricata, strelka |
| Receiver | logstash, redis, kafka |
| Desktop | Desktop specific configuration |
| Evaluation | All pillars (similar to Standalone) |

Sources: [pillar/top.sls:1-322](), [salt/manager/tools/sbin/so-minion:166-432]()

## Update Process by Node Type

Security Onion uses the `soup` (Security Onion UPdater) utility for system updates. The update process varies by node type:

- **Manager Nodes**: Updates are applied first, and then propagated to the grid
- **Non-Manager Nodes**: Receive updates from the Manager through Salt

The `soup` utility handles backing up configurations, updating packages, updating Docker images, and applying new Salt states.

Sources: [salt/manager/tools/sbin/soup:1-570](), [salt/common/soup_scripts.sls:1-135]()

## Node Networking Configuration

Security Onion nodes can be configured with different network interfaces for management and monitoring:

- **Management Interface**: Used for node-to-node communication and web UI access
- **Monitoring Interface**: Used for network traffic capture (typically configured as `bond0` on Sensor and Heavy nodes)

Monitoring interfaces are configured with specific settings for optimal packet capture:

```
MTU: 9000
Offloading features: Disabled
Promiscuous mode: Enabled
```

Sources: [setup/so-functions:142-153](), [salt/common/tools/sbin/so-common:36-97](), [setup/so-functions:1117-1131]()

## Key Configuration Files

When troubleshooting node issues, the following files provide important configuration information:

| File | Description |
|------|-------------|
| `/etc/salt/grains` | Contains node role and basic configuration |
| `/etc/salt/minion` | Salt minion configuration |
| `/opt/so/saltstack/local/pillar/minions/[minion_id].sls` | Node-specific configuration |
| `/opt/so/conf/so-status/so-status.conf` | Service status configuration |
| `/etc/nsm/` | Network Security Monitoring configuration |

Sources: [setup/so-functions:499-551](), [salt/manager/tools/sbin/so-minion:157-163]()

---

# Page: Installation and Setup

# Installation and Setup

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



This page provides an overview of the Security Onion installation and setup process. It covers the different installation methods, system requirements, configuration options, and the overall setup workflow. For information about specific components post-installation, see related pages such as [Salt Configuration](#3), [Docker Environment](#4), or [Network Security Monitoring](#6).

## Installation Methods and Requirements

Security Onion can be installed using two primary methods:

1. **ISO Installation**: Using the Security Onion ISO image
2. **Network Installation**: Installing on an existing supported OS

### Hardware Requirements

Hardware requirements vary based on the installation type. Below are the minimum recommended specifications:

| Node Type | CPU Cores | Memory | Storage | Network Interfaces |
|-----------|-----------|--------|---------|-------------------|
| Evaluation | 4+ | 8+ GB | 200+ GB | 2+ |
| Standalone | 4+ | 16+ GB | 200+ GB | 2+ |
| Manager | 4+ | 16+ GB | 100+ GB | 1+ |
| Manager+Search | 8+ | 16+ GB | 100+ GB | 1+ |
| Sensor | 4+ | 12+ GB | 100+ GB | 2+ |
| Heavy Node | 4+ | 16+ GB | 100+ GB | 2+ |
| Search Node | 4+ | 16+ GB | 100+ GB | 1+ |
| Fleet | 4+ | 4+ GB | 100+ GB | 1+ |
| Import | 2+ | 4+ GB | 50+ GB | 1+ |
| IDH | 2+ | 1+ GB | 12+ GB | 1+ |
| Receiver | 2+ | 8+ GB | 100+ GB | 1+ |
| Desktop | N/A | N/A | N/A | 1+ |

These requirements are checked during setup in the `check_requirements` function.

Sources: [setup/so-functions:560-673]()

### Supported Operating Systems

Security Onion primarily supports Oracle Linux 9 for full functionality. The installer will check for a supported operating system before proceeding.

Sources: [setup/so-functions:824-895]()

## Installation Process Overview

The installation process follows a structured workflow orchestrated by the `so-setup` script:

```mermaid
flowchart TD
    A["so-setup"] --> B["detect_os()"]
    B --> C["analyze_system()"]
    C --> D["check_requirements()"]
    D --> E["whiptail_install_type()"]
    E --> F["networking_needful()"]
    F --> G["generate_passwords()"]
    G --> H["configure_minion()"]
    H --> I["saltify()"]
    I --> J["generate_ca()"]
    J --> K["docker_seed_registry()"]
    K --> L["state.highstate"]
    L --> M["add_web_user()"]
    M --> N["verify_setup()"]

    O["so-functions"] -.provides.-> B
    O -.provides.-> C
    O -.provides.-> D
    O -.provides.-> G
    O -.provides.-> H
    
    P["so-whiptail"] -.provides.-> E
    
    Q["so-variables"] -.provides.-> A
```

The setup process is initiated with the `so-setup` script located at [setup/so-setup](), which sources helper libraries from [setup/so-functions](), [setup/so-whiptail](), and [setup/so-variables](). The script handles both ISO-based and network-based installations.

Key installation phases:
1. **System Detection**: `detect_os()` identifies the operating system and validates compatibility
2. **System Analysis**: `analyze_system()` collects hardware specifications
3. **Requirements Check**: `check_requirements()` validates minimum system resources
4. **Installation Type**: Interactive prompts collect deployment preferences
5. **Network Setup**: `networking_needful()` configures management and monitoring interfaces
6. **Credential Generation**: `generate_passwords()` creates random passwords for services
7. **Salt Configuration**: `configure_minion()` and `saltify()` establish configuration management
8. **Certificate Authority**: `generate_ca()` creates the internal PKI infrastructure
9. **Container Seeding**: `docker_seed_registry()` populates the local Docker registry
10. **State Application**: Salt highstate applies all configurations
11. **User Creation**: `add_web_user()` creates the initial web interface administrator
12. **Verification**: `verify_setup()` confirms successful installation

Sources: [setup/so-setup:1-300](), [setup/so-functions:86-94](), [setup/so-functions:554-673](), [setup/so-functions:1095-1122]()

## Installation Types

Security Onion supports various installation types to accommodate different deployment scenarios:

```mermaid
graph TD
    A["Installation Types"] --> B["EVAL"]
    A --> C["STANDALONE"]
    A --> D["DISTRIBUTED"]
    A --> E["IMPORT"]
    A --> F["DESKTOP"]
    
    D --> G["MANAGER"]
    D --> H["MANAGERSEARCH"]
    D --> I["SENSOR"]
    D --> J["SEARCHNODE"]
    D --> K["HEAVYNODE"]
    D --> L["FLEET"]
    D --> M["IDH"]
    D --> N["RECEIVER"]
    
    subgraph "Single Node Deployments"
        B
        C
        E
        F
    end
    
    subgraph "Distributed Deployment Roles"
        G
        H
        I
        J
        K
        L
        M
        N
    end
```

Each installation type has specific configurations and components:

1. **EVAL**: Evaluation mode for testing (not for production)
2. **STANDALONE**: Single server production deployment
3. **DISTRIBUTED**: Multi-server deployment with specialized roles
   - **MANAGER**: Central management node
   - **MANAGERSEARCH**: Management node with search capabilities
   - **SENSOR**: Network monitoring node
   - **SEARCHNODE**: Data search and storage node
   - **HEAVYNODE**: Combined sensor and search capabilities
   - **FLEET**: Dedicated Elastic Agent management
   - **IDH**: Intrusion Detection Honeypot node
   - **RECEIVER**: Data receiver node
4. **IMPORT**: Specialized installation for importing PCAP/log files
5. **DESKTOP**: Security Onion desktop environment

The installation type is selected during setup and determines which components and configurations are applied.

Sources: [setup/so-whiptail:584-716]()

## Setup Workflow Details

### OS Detection and System Analysis

The setup process begins by detecting the operating system and analyzing system characteristics:

1. OS detection to ensure compatibility
2. Hardware analysis to verify system meets requirements
3. Disk space verification for required storage

Sources: [setup/so-functions:824-895](), [setup/so-functions:86-94]()

### Network Configuration

Network configuration is handled through NetworkManager for both management and monitoring interfaces:

```mermaid
flowchart TD
    A["networking_needful()"] --> B["whiptail_management_nic()"]
    B --> C["whiptail_dhcp_or_static()"]
    
    C --> D{"address_type"}
    D -->|"STATIC"| E["collect_int_ip_mask()"]
    E --> F["collect_gateway()"]
    F --> G["collect_dns()"]
    G --> H["collect_dns_domain()"]
    
    D -->|"DHCP"| I["whiptail_dhcp_warn()"]
    
    H --> J["nmcli con mod $MNIC"]
    I --> J
    
    J --> K["set_main_ip()"]
    K --> L["compare_main_nic_ip()"]
    
    A --> M{"Sensor Node?"}
    M -->|"Yes"| N["whiptail_sensor_nics()"]
    N --> O["configure_network_sensor()"]
    
    O --> P{"is_cloud"}
    P -->|"No"| Q["nmcli con add type bond"]
    P -->|"Yes"| R["nmcli con add type ethernet"]
    
    Q --> S["bond0"]
    R --> T["$INTERFACE"]
    
    S --> U["Loop: add_interface_bond0()"]
    U --> V["ethtool -K offload settings"]
    V --> W["nmcli con add bond0-slave-$BNIC"]
```

**Management Interface Configuration**:
- **Interface Selection**: `whiptail_management_nic()` prompts user to select management NIC from available interfaces
- **Addressing**: User chooses between DHCP or static IP via `whiptail_dhcp_or_static()`
- **Static Configuration**: If static, collects IP/mask (`collect_int_ip_mask()`), gateway (`collect_gateway()`), DNS servers (`collect_dns()`), and DNS domain (`collect_dns_domain()`)
- **Application**: Settings applied via `nmcli` commands to the selected interface
- **Validation**: `compare_main_nic_ip()` ensures main gateway IP matches management NIC IP

**Monitoring Interface Configuration** (sensor nodes):
- **Interface Selection**: `whiptail_sensor_nics()` presents checklist of available NICs for monitoring
- **Bond Configuration**: On bare metal, creates `bond0` interface in mode 0 (round-robin)
- **Cloud Configuration**: On cloud instances, uses single ethernet interface without bonding
- **Slave Addition**: Each selected NIC is added to bond via `add_interface_bond0()`:
  - Disables hardware offloading features (GSO, GRO, TSO, etc.) using `ethtool -K`
  - Creates slave connection via `nmcli con add type ethernet`
  - Sets MTU to 9000 (default)
  - Enables promiscuous mode and disables ARP
- **MTU**: Default 9000, stored in `$MTU` variable

The `$MNIC` variable holds the management interface name, while `$BNICS` array contains monitoring interfaces. The bond interface is always named `bond0` unless cloud deployment is detected.

Sources: [setup/so-functions:707-746](), [salt/common/tools/sbin/so-common:36-100](), [setup/so-whiptail:306-323]()

### User Creation

The setup process creates two types of users for system and web access:

```mermaid
flowchart TD
    A["collect_adminuser_inputs()"] --> B["whiptail_create_admin_user()"]
    B --> C["valid_username()"]
    C --> D["whiptail_create_admin_user_password1()"]
    D --> E["whiptail_create_admin_user_password2()"]
    E --> F["check_admin_pass()"]
    
    F --> G["add_admin_user()"]
    G --> H["useradd $ADMINUSER"]
    H --> I["chpasswd --crypt-method=SHA512"]
    I --> J["usermod -aG wheel $ADMINUSER"]
    
    K["collect_webuser_inputs()"] --> L["whiptail_create_web_user()"]
    L --> M["so-user valemail"]
    M --> N["whiptail_create_web_user_password1()"]
    N --> O["check_password()"]
    O --> P["so-user valpass"]
    P --> Q["whiptail_create_web_user_password2()"]
    Q --> R["check_web_pass()"]
    
    R --> S["add_web_user()"]
    S --> T["wait_for_file /nsm/kratos/db/db.sqlite"]
    T --> U["so-user add --email $WEBUSER --role superuser"]
```

**System Admin User** (for OS-level access):
- **Username Collection**: `whiptail_create_admin_user()` prompts for username
- **Validation**: `valid_username()` ensures username meets requirements (no special chars, not root, etc.)
- **Password**: Two-step password entry with `check_admin_pass()` verification
- **Creation**: 
  - `useradd` creates the user account
  - Password set with SHA512 hashing via `chpasswd`
  - User added to `wheel` group for sudo access

**Web Admin User** (for SOC Console access):
- **Email Collection**: `whiptail_create_web_user()` prompts for email address
- **Email Validation**: `so-user valemail` validates email format (letters, numbers, + - _ % . @)
- **Password Requirements**: 
  - `check_password()` ensures no quotes, dollar signs, or backslashes
  - `so-user valpass` validates against Kratos password policy
  - Password must be re-entered for confirmation
- **Creation**: 
  - Waits for Kratos database at `/nsm/kratos/db/db.sqlite`
  - Creates user with `so-user add` command
  - Role set to `superuser` for full administrative access

The web user is stored in Kratos identity management system and has access to SOC, Kibana, and Elasticsearch. The system admin user can perform OS-level tasks and has sudo privileges.

Sources: [setup/so-functions:60-84](), [setup/so-functions:474-497](), [setup/so-whiptail:179-247]()

### Salt Configuration

Salt is used for configuration management in Security Onion. The configuration process establishes the relationship between Salt Master (on manager nodes) and Salt Minions (on all nodes).

```mermaid
flowchart TD
    A["configure_minion()"] --> B{"Node Type"}
    
    B -->|"manager/eval/standalone/import"| C["Salt Master + Minion"]
    B -->|"sensor/searchnode/fleet/etc"| D["Salt Minion Only"]
    
    C --> E["/etc/salt/minion"]
    D --> E
    
    E --> F["id: $MINION_ID"]
    E --> G["master: $MSRV or $HOSTNAME"]
    E --> H["role: so-$minion_type"]
    
    C --> I["Copy signing_policies.conf"]
    I --> J["/etc/salt/minion.d/signing_policies.conf"]
    
    E --> K["features: x509_v2: true"]
    E --> L["log_file: /opt/so/log/salt/minion"]
    
    F --> M["saltify()"]
    M --> N["Install Salt packages"]
    N --> O["salt_install_module_deps()"]
    O --> P["salt_patch_x509_v2()"]
    
    P --> Q["systemctl start salt-minion"]
    
    C --> R["systemctl start salt-master"]
    R --> S["salt-key -ya $MINION_ID"]
    S --> T["salt-call state.apply ca"]
    T --> U["generate_ca()"]
```

Configuration details:
- **Minion Configuration File**: `/etc/salt/minion` contains the minion ID, master hostname, and role
- **Minion ID**: Set to `$MINION_ID` (typically hostname with role suffix)
- **Master Setting**: 
  - Manager nodes: `master: $HOSTNAME` (self-reference)
  - Other nodes: `master: $MSRV` (points to manager hostname)
- **Role Grain**: Written to `/etc/salt/grains` as `role: so-$minion_type`
- **Signing Policies**: Manager nodes receive CA signing policies at [salt/ca/files/signing_policies.conf]()
- **x509_v2 Feature**: Enabled for certificate management

The `saltify()` function installs Salt packages and dependencies. For manager nodes, both `salt-master` and `salt-minion` services are started. The Salt Master is configured from [files/salt/master/master]().

After Salt is running, `generate_ca()` creates the internal Certificate Authority by applying the `ca` state, which generates `/etc/pki/ca.key` and `/etc/pki/ca.crt`.

Sources: [setup/so-functions:499-545](), [setup/so-functions:787-800](), [setup/so-functions:1117-1122]()

### Docker Container Deployment

Docker containers are deployed based on the node type through the following process:

```mermaid
flowchart TD
    A["docker_seed_registry()"] --> B["container_list()"]
    B --> C["update_docker_containers()"]
    C --> D["ghcr.io/security-onion-solutions"]
    
    D --> E["TRUSTED_CONTAINERS array"]
    
    E --> F["Common Containers"]
    F --> F1["so-telegraf"]
    F --> F2["so-elastic-agent"]
    F --> F3["so-nginx"]
    
    E --> G["Manager/Eval/Standalone"]
    G --> G1["so-elasticsearch"]
    G --> G2["so-kibana"]
    G --> G3["so-soc"]
    G --> G4["so-logstash"]
    G --> G5["so-kratos"]
    G --> G6["so-hydra"]
    G --> G7["so-influxdb"]
    G --> G8["so-elastalert"]
    G --> G9["so-kafka"]
    G --> G10["so-redis"]
    
    E --> H["Sensor/Heavy"]
    H --> H1["so-zeek"]
    H --> H2["so-suricata"]
    H --> H3["so-steno"]
    H --> H4["so-strelka-backend"]
    H --> H5["so-pcaptools"]
    
    E --> I["Search Node"]
    I --> I1["so-elasticsearch"]
    I --> I2["so-logstash"]
    
    E --> J["Fleet Node"]
    J --> J1["so-elastic-fleet-package-registry"]
    
    E --> K["IDH Node"]
    K --> K1["so-idh"]
    
    C --> L["GPG Signature Verification"]
    L --> M["Docker Tag & Push to Local Registry"]
    M --> N["$HOSTNAME:5000"]
```

Container deployment process:
1. **Container List Generation**: `container_list()` determines required containers based on installation type
2. **Image Download**: `update_docker_containers()` pulls images from GitHub Container Registry
3. **Signature Verification**: GPG signatures are verified using keys from [KEYS]()
4. **Local Registry**: Verified images are tagged and pushed to local registry at `$HOSTNAME:5000`
5. **State Application**: Salt states deploy containers with appropriate configurations

The `TRUSTED_CONTAINERS` array in [salt/common/tools/sbin/so-image-common:14-81]() defines all supported containers. Each container image is signed and verified before deployment. The verification process is implemented in [salt/common/tools/sbin/so-image-common:166-201]().

Sources: [setup/so-functions:980-1007](), [salt/common/tools/sbin/so-image-common:14-207]()

### Pillar Configuration

Salt pillars store configuration data in a hierarchical structure. Pillars are created during setup by functions in [setup/so-functions]() and stored in `/opt/so/saltstack/local/pillar/`.

```mermaid
flowchart TD
    A["create_manager_pillars()"] --> B["Global Pillar"]
    A --> C["Component Pillars"]
    A --> D["Minion Pillar"]
    
    B --> B1["/opt/so/saltstack/local/pillar/global/soc_global.sls"]
    B1 --> B2["global.url"]
    B1 --> B3["global.hostname"]
    B1 --> B4["global.proxy"]
    B1 --> B5["global.airgap"]
    B1 --> B6["global.pipeline"]
    
    C --> C1["elasticsearch_pillar()"]
    C1 --> C1a["/opt/so/saltstack/local/pillar/elasticsearch/soc_elasticsearch.sls"]
    
    C --> C2["logstash_pillar()"]
    C2 --> C2a["/opt/so/saltstack/local/pillar/logstash/soc_logstash.sls"]
    
    C --> C3["kibana_pillar()"]
    C3 --> C3a["/opt/so/saltstack/local/pillar/kibana/soc_kibana.sls"]
    
    C --> C4["kafka_pillar()"]
    C4 --> C4a["/opt/so/saltstack/local/pillar/kafka/soc_kafka.sls"]
    C4a --> C4b["kafka.cluster_id"]
    C4a --> C4c["kafka.config.password"]
    
    C --> C5["soc_pillar()"]
    C5 --> C5a["/opt/so/saltstack/local/pillar/soc/soc_soc.sls"]
    C5a --> C5b["soc.config.server.srvKey"]
    
    C --> C6["kratos_pillar()"]
    C6 --> C6a["/opt/so/saltstack/local/pillar/kratos/soc_kratos.sls"]
    C6a --> C6b["kratos.config.secrets.default"]
    
    C --> C7["redis_pillar()"]
    C7 --> C7a["/opt/so/saltstack/local/pillar/redis/soc_redis.sls"]
    
    D --> D1["so-minion -o=setup"]
    D1 --> D2["/opt/so/saltstack/local/pillar/minions/$MINION_ID.sls"]
    D2 --> D3["host.mainint"]
    D2 --> D4["node_description"]
    D2 --> D5["zeek.lb_procs"]
    D2 --> D6["elasticsearch.heap"]
    D2 --> D7["logstash.heap"]
```

**Global Pillar** (`soc_global.sls`):
- System-wide settings like hostname, URL, proxy configuration
- `global.airgap`: Boolean indicating airgap installation
- `global.pipeline`: Data pipeline type (REDIS or KAFKA)
- `global.url`: External access URL for SOC
- `global.ntp_servers`: NTP server list

**Component Pillars**:
- **Elasticsearch** (`soc_elasticsearch.sls`): Cluster name, heap size, watermark thresholds
- **Logstash** (`soc_logstash.sls`): Pipeline configurations, heap size
- **Kibana** (`soc_kibana.sls`): Kibana-specific settings
- **Kafka** (`soc_kafka.sls`): Cluster ID, passwords, truststore passwords
- **SOC** (`soc_soc.sls`): Web interface server key, telemetry settings
- **Kratos** (`soc_kratos.sls`): Identity management secrets
- **Redis** (`soc_redis.sls`): Redis password and configuration

**Minion Pillar** (`$MINION_ID.sls`):
- Node-specific settings created by `so-minion` tool
- Heap sizes for Elasticsearch and Logstash (calculated by `es_heapsize()` and `ls_heapsize()`)
- Zeek worker core count (`zeek.lb_procs`)
- Management interface and IP
- Node description

**Secrets Pillar** (`secrets.sls`):
- Contains sensitive credentials generated by `generate_passwords()`
- Database passwords, API keys, service tokens
- Created only on manager nodes

The pillar structure is defined in [pillar/top.sls](), which maps pillars to node types. Each component has both a `soc_*.sls` (standard settings) and `adv_*.sls` (advanced overrides) pillar file.

Sources: [setup/so-functions:809-829](), [setup/so-functions:1009-1261](), [setup/so-variables:78-222](), [pillar/top.sls:1-332]()

## Post-Installation Configuration

### Update Process (soup)

The Security Onion UPdater (soup) is used to update the system after installation:

```mermaid
flowchart TD
    A["soup"] --> B["Check for Updates"]
    B --> C{"Updates Available?"}
    C -->|"Yes"| D["Backup Current Configuration"]
    D --> E["Download Updates"]
    E --> F["Apply Salt States"]
    F --> G["Update Containers"]
    C -->|"No"| H["Exit"]
```

The soup utility handles both system and component updates, ensuring all parts of Security Onion are kept current.

Sources: [salt/manager/tools/sbin/soup:1-150](), [salt/manager/tools/sbin/soup:151-300]()

### Firewall Configuration

Security Onion configures iptables rules based on the installation type and node role:

```mermaid
flowchart TD
    A["Firewall Configuration"] --> B["Install iptables"]
    B --> C["Generate Firewall Rules"]
    C --> D["Apply Rules"]
    D --> E["Set Persistent Rules"]
```

Firewall rules are generated based on the node type and allowed services.

Sources: [salt/firewall/init.sls:1-64](), [setup/so-functions:1078-1086]()

## Troubleshooting Installation

Common installation issues and their solutions:

| Issue | Possible Cause | Solution | Log Location |
|-------|---------------|----------|--------------|
| OS detection failure | Unsupported OS | Install on Oracle Linux 9 (recommended) | `/root/sosetup.log` |
| Hardware requirements not met | Insufficient resources | Upgrade hardware or adjust installation type | Check `check_requirements()` output |
| Network configuration issues | Interface configuration | Verify `nmcli con show`, check `/etc/hosts` | `/root/sosetup.log` |
| Salt minion connection failure | Firewall or network issue | Run `salt-call test.ping`, check port 4505-4506 | `/opt/so/log/salt/minion` |
| Container download failure | Network/Proxy issues | Configure proxy in `so-proxy.sh`, check connectivity to ghcr.io | `/root/sosetup.log` |
| GPG signature verification failure | Corrupted download or MITM | Re-download, verify ISO checksums | `/root/sosetup.log` |
| Insufficient disk space | Not enough storage | Ensure 200GB+ for root (or 100GB root + 100GB /nsm) | Check `df -h` output |
| Bond0 slave addition failure | Hardware/driver limitation | Use single interface or verify ethtool support | Check ethtool output |

**Key Log Files**:
- **`/root/sosetup.log`**: Main setup log with detailed installation progress
- **`/root/errors.log`**: Created by setup if errors occur, contains ERROR-level messages
- **`/opt/so/log/salt/minion`**: Salt minion log for configuration management issues
- **`/var/log/messages`**: System log for kernel and hardware issues

**Debugging Commands**:
```bash
# Check Salt connectivity
salt-call test.ping

# View Salt states
salt-call state.show_top

# Check Docker containers
docker ps -a

# View Docker logs
docker logs <container-name>

# Check firewall rules
iptables -L -n -v

# Test network connectivity
curl -I https://ghcr.io

# Check minion key status (from manager)
salt-key -L
```

**Common Error Codes** (from soup):
- **Exit 160**: Incompatible Elasticsearch upgrade
- **Exit 161**: Required intermediate Elasticsearch upgrade not complete
- **Exit 170**: Intermediate upgrade succeeded but next step failed to start

The `fail_setup()` function creates an error marker at `/root/failure` if an unrecoverable error occurs. The `whiptail_setup_failed` dialog provides guidance on next steps.

Sources: [setup/so-functions:11-42](), [setup/so-functions:31-35](), [setup/so-setup:151-158](), [salt/manager/tools/sbin/soup:31-112]()

This comprehensive overview covers the key aspects of the Security Onion installation and setup process. For detailed information on specific components, refer to their dedicated wiki pages.

---

# Page: Installation Process (so-setup)

# Installation Process (so-setup)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/top.sls](pillar/top.sls)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



## Purpose and Scope

This document provides a technical walkthrough of the Security Onion installation process executed by the `so-setup` script. It covers installation types, configuration collection, Salt infrastructure initialization, and the sequence of state applications that prepare a node for operation.

For information about post-installation updates, see [Update Process (soup)](#2.3). For network-specific configuration details, see [Network Configuration](#2.2).

---

## Overview

The `so-setup` script serves as the primary installation orchestrator for Security Onion. It performs OS detection, collects configuration through interactive prompts, establishes SaltStack infrastructure, and applies Salt states to deploy containerized services.

**Entry Point**: [setup/so-setup:1-863]()

The installation process supports three setup modes:
- **ISO**: Installation from Security Onion ISO image
- **Network**: Installation on an existing OS with network access
- **Desktop**: Security Onion Desktop installation

**Sources**: [setup/so-setup:38-265](), [setup/so-functions:1-42]()

---

## Installation Execution Flow

```mermaid
flowchart TD
    Start["so-setup execution"] --> DetectOS["detect_os()"]
    DetectOS --> CheckSupport{"OS supported?"}
    CheckSupport -->|No| UnsupportedWarning["whiptail_unsupported_os_warning()"]
    UnsupportedWarning --> UserDecision{"Continue?"}
    UserDecision -->|No| Exit["Exit setup"]
    UserDecision -->|Yes| DesktopCheck
    CheckSupport -->|Yes| DesktopCheck{"Desktop install?"}
    
    DesktopCheck -->|Yes| DesktopFlow["Desktop installation flow"]
    DesktopCheck -->|No| InstallType["whiptail_install_type()"]
    
    InstallType --> ProcessType["process_installtype()"]
    ProcessType --> RoleCheck{"Node role?"}
    
    RoleCheck -->|Manager/Eval/Standalone| ManagerPath["Manager installation path"]
    RoleCheck -->|Sensor/Search/Heavy| MinionPath["Minion installation path"]
    
    ManagerPath --> CollectMgrConfig["Collect manager configuration:<br/>- Network settings<br/>- Web credentials<br/>- Docker network<br/>- Sensor NICs (if applicable)"]
    MinionPath --> CollectMinionConfig["Collect minion configuration:<br/>- Manager hostname/IP<br/>- Network settings<br/>- Sensor NICs (if applicable)"]
    
    CollectMgrConfig --> MgrSetup["Manager setup sequence:<br/>1. Generate passwords<br/>2. Create pillars<br/>3. Install Salt Master<br/>4. Generate CA<br/>5. Seed Docker registry<br/>6. Apply highstate"]
    CollectMinionConfig --> MinionSetup["Minion setup sequence:<br/>1. Configure minion<br/>2. Install Salt Minion<br/>3. Connect to manager<br/>4. Wait for orchestration"]
    
    MgrSetup --> Verify["verify_setup()"]
    MinionSetup --> Verify
    Verify --> Complete["Installation complete"]
```

**Sources**: [setup/so-setup:100-863](), [setup/so-functions:86-94](), [setup/so-functions:554-673]()

---

## Installation Types and Node Roles

The installation type determines which services are deployed and how the node integrates into the Security Onion grid.

### Installation Type Selection Matrix

| Installation Type | Salt Role | Description | Use Case |
|------------------|-----------|-------------|----------|
| **EVAL** | `so-eval` | All-in-one evaluation | Testing, demos, small environments |
| **STANDALONE** | `so-standalone` | All-in-one production | Single-node production deployments |
| **MANAGER** | `so-manager` | Grid manager only | Distributed grid coordinator |
| **MANAGERSEARCH** | `so-managersearch` | Manager + search node | Manager with Elasticsearch capacity |
| **SENSOR** | `so-sensor` | Network monitoring only | Traffic capture and analysis |
| **HEAVYNODE** | `so-heavynode` | Sensor + search node | Self-contained sensor with storage |
| **SEARCHNODE** | `so-searchnode` | Elasticsearch data node | Additional search capacity |
| **FLEET** | `so-fleet` | Fleet Server node | Endpoint agent management |
| **RECEIVER** | `so-receiver` | Data ingestion node | Log reception endpoint |
| **IDH** | `so-idh` | Industrial Data Historian | Honeypot services |
| **IMPORT** | `so-import` | PCAP/log import | Offline analysis |
| **DESKTOP** | `so-desktop` | Analyst workstation | Security Onion Desktop |

**Sources**: [setup/so-whiptail:584-620](), [setup/so-setup:358-665](), [salt/top.sls:1-304]()

### Role-Specific Requirements

```mermaid
flowchart LR
    subgraph "Manager Roles"
        EVAL["EVAL<br/>RAM: 8GB<br/>CPU: 4<br/>NIC: 2"]
        STANDALONE["STANDALONE<br/>RAM: 16GB<br/>CPU: 4<br/>NIC: 2"]
        MANAGER["MANAGER<br/>RAM: 16GB<br/>CPU: 4<br/>NIC: 1"]
        MANAGERSEARCH["MANAGERSEARCH<br/>RAM: 16GB<br/>CPU: 8<br/>NIC: 1"]
    end
    
    subgraph "Minion Roles"
        SENSOR["SENSOR<br/>RAM: 12GB<br/>CPU: 4<br/>NIC: 2"]
        HEAVYNODE["HEAVYNODE<br/>RAM: 16GB<br/>CPU: 4<br/>NIC: 2"]
        SEARCHNODE["SEARCHNODE<br/>RAM: 16GB<br/>CPU: 4<br/>NIC: 1"]
        FLEET["FLEET<br/>RAM: 4GB<br/>CPU: 4<br/>NIC: 1"]
    end
    
    EVAL -.Includes.-> MANAGER
    EVAL -.Includes.-> SENSOR
    STANDALONE -.Includes.-> MANAGER
    STANDALONE -.Includes.-> SENSOR
```

The `check_requirements()` function validates hardware specifications before proceeding.

**Sources**: [setup/so-functions:554-673]()

---

## Configuration Collection

### Interactive Prompt Flow

```mermaid
sequenceDiagram
    participant User
    participant Whiptail as "Whiptail UI"
    participant Functions as "so-functions"
    participant Variables as "Global Variables"
    
    User->>Whiptail: Start setup
    Whiptail->>User: Installation type?
    User->>Whiptail: Select type
    
    alt Manager Role
        Whiptail->>User: Hostname?
        User->>Functions: Enter hostname
        Functions->>Functions: collect_hostname_validate()
        Functions->>Variables: HOSTNAME
        
        Whiptail->>User: Network config (DHCP/Static)?
        User->>Functions: Select type
        
        opt Static IP
            Functions->>Functions: collect_int_ip_mask()
            Functions->>Functions: collect_gateway()
            Functions->>Functions: collect_dns()
        end
        
        Whiptail->>User: Web credentials?
        User->>Functions: Enter email/password
        Functions->>Functions: collect_webuser_inputs()
        Functions->>Variables: WEBUSER, WEBPASSWD1
        
        opt Sensor Interfaces
            Whiptail->>User: Select monitoring NICs
            User->>Functions: Select interfaces
            Functions->>Variables: BNICS[]
        end
    else Minion Role
        Whiptail->>User: Manager hostname?
        User->>Functions: Enter hostname
        Functions->>Functions: collect_mngr_hostname()
        Functions->>Functions: check_manager_connection()
    end
```

**Sources**: [setup/so-functions:232-497](), [setup/so-whiptail:1-1020]()

### Key Configuration Functions

| Function | Purpose | Validation |
|----------|---------|------------|
| `collect_hostname()` | Collect system hostname | `valid_hostname()`, uppercase check |
| `collect_int_ip_mask()` | Management IP/CIDR | `valid_ip4_cidr_mask()` |
| `collect_gateway()` | Default gateway | `valid_ip4()` |
| `collect_dns()` | DNS servers | `valid_dns_list()` |
| `collect_webuser_inputs()` | SOC web credentials | `so-user valemail`, `valpass` |
| `collect_mngr_hostname()` | Manager connection | DNS resolution, connectivity test |
| `collect_dockernet()` | Docker network override | `valid_ip4()`, not `172.17.0.0/24` |

**Sources**: [setup/so-functions:287-497]()

---

## Salt Infrastructure Setup

### Manager Node Initialization

For manager-type nodes (eval, standalone, manager, managersearch, import), the setup script establishes Salt Master infrastructure:

```mermaid
flowchart TD
    Start["Manager setup begins"] --> GenPasswords["generate_passwords()<br/>Generate random credentials:<br/>- INFLUXPASS<br/>- INFLUXTOKEN<br/>- SENSORONIKEY<br/>- KRATOSKEY<br/>- HYDRAKEY<br/>- REDISPASS<br/>- SOCSRVKEY"]
    
    GenPasswords --> CreateDirs["create_local_directories()<br/>mkdir -p /opt/so/saltstack/local/pillar<br/>mkdir -p /opt/so/saltstack/local/salt"]
    
    CreateDirs --> CreatePillars["create_manager_pillars()<br/>Create pillar files:<br/>- elasticfleet_pillar()<br/>- elasticsearch_pillar()<br/>- logstash_pillar()<br/>- manager_pillar()<br/>- secrets_pillar()"]
    
    CreatePillars --> CopySaltConfig["copy_salt_master_config()<br/>cp ../files/salt/master/master<br/>   /etc/salt/master"]
    
    CopySaltConfig --> ConfigMinion["configure_minion('manager')<br/>Create /etc/salt/minion:<br/>- master: HOSTNAME<br/>- mysql.host: MAINIP<br/>- signing_policies.conf"]
    
    ConfigMinion --> Saltify["saltify()<br/>Install Salt packages:<br/>- salt-master<br/>- salt-minion<br/>- salt-ssh"]
    
    Saltify --> AcceptKey["salt-key -ya MINION_ID"]
    
    AcceptKey --> SyncAll["salt-call saltutil.sync_all"]
    
    SyncAll --> CommonPkgs["salt-call state.apply common.packages"]
    
    CommonPkgs --> CommonState["salt-call state.apply common"]
    
    CommonState --> SaltMaster["salt-call state.apply salt.master"]
```

**Sources**: [setup/so-setup:667-780](), [setup/so-functions:699-829](), [setup/so-functions:499-545]()

### Minion Node Initialization

For minion-type nodes (sensor, searchnode, heavynode, fleet, receiver, idh, desktop), the setup configures connection to an existing manager:

```mermaid
flowchart TD
    Start["Minion setup begins"] --> CollectMgr["collect_mngr_hostname()<br/>Prompt for manager hostname<br/>Resolve or prompt for IP"]
    
    CollectMgr --> AddHosts["add_mngr_ip_to_hosts()<br/>echo 'MSRVIP MSRV' >> /etc/hosts"]
    
    AddHosts --> CheckConn["check_manager_connection()<br/>curl -s MSRVIP:4505<br/>Verify port 4505 accessible"]
    
    CheckConn --> ConfigMinion["configure_minion('sensor')<br/>Create /etc/salt/minion:<br/>- master: MSRV<br/>- id: MINION_ID"]
    
    ConfigMinion --> ClearOld["clear_manager()<br/>rm -f /etc/salt/pki/minion/<br/>    minion_master.pub"]
    
    ClearOld --> Saltify["saltify()<br/>Install Salt packages:<br/>- salt-minion"]
    
    Saltify --> DropOptions["drop_install_options()<br/>Save install parameters:<br/>/root/install_opt"]
    
    DropOptions --> WaitOrch["Wait for manager orchestration<br/>Manager will accept key and<br/>apply appropriate states"]
```

**Sources**: [setup/so-setup:831-863](), [setup/so-functions:337-374](), [setup/so-functions:156-167]()

---

## Pillar Creation and Configuration

### Pillar Hierarchy

The setup process creates a hierarchical pillar structure in `/opt/so/saltstack/local/pillar/`:

```
/opt/so/saltstack/local/pillar/
├── global/
│   ├── soc_global.sls       # System-wide configuration
│   └── adv_global.sls       # Advanced overrides
├── minions/
│   ├── {MINION_ID}.sls      # Node-specific configuration
│   └── adv_{MINION_ID}.sls  # Node-specific overrides
├── secrets.sls              # Generated passwords
├── elasticsearch/
│   ├── soc_elasticsearch.sls
│   └── adv_elasticsearch.sls
├── logstash/
├── kibana/
├── soc/
└── [other services...]
```

**Sources**: [setup/so-variables:79-215](), [setup/so-functions:809-829]()

### Manager Pillar Generation

```mermaid
flowchart LR
    createPillars["create_manager_pillars()"] --> elasticsearch["elasticsearch_pillar()<br/>Cluster name<br/>Heap size<br/>Index settings"]
    
    createPillars --> logstash["logstash_pillar()<br/>Heap size<br/>Pipeline config"]
    
    createPillars --> manager["manager_pillar()<br/>Proxy settings<br/>ElastAlert enabled"]
    
    createPillars --> global["create_global()<br/>Version<br/>Airgap mode<br/>Main IP<br/>Docker network"]
    
    createPillars --> secrets["secrets_pillar()<br/>MySQL password<br/>Service tokens"]
    
    createPillars --> soc["soc_pillar()<br/>Server key<br/>Telemetry setting"]
    
    createPillars --> kratos["kratos_pillar()<br/>Secret keys"]
    
    createPillars --> hydra["hydra_pillar()<br/>OIDC secrets"]
    
    createPillars --> kibana["kibana_pillar()"]
    
    createPillars --> influxdb["influxdb_pillar()"]
    
    createPillars --> kafka["kafka_pillar()<br/>Cluster ID<br/>Passwords"]
```

**Sources**: [setup/so-functions:809-829](), [setup/so-functions:1009-1346]()

### Example Pillar Content

The `elasticsearch_pillar()` function generates:

```yaml
elasticsearch:
  config:
    cluster:
      name: securityonion
      routing:
        allocation:
          disk:
            threshold_enabled: true
            watermark:
              low: 80%
              high: 85%
              flood_stage: 90%
    script:
      max_compilations_rate: 20000/1m
    indices:
      query:
        bool:
          max_clause_count: 3500
  index_settings: {}
```

**Sources**: [setup/so-functions:1015-1039]()

---

## State Application Sequence

### Manager Node State Sequence

Once Salt infrastructure is established, manager nodes apply states in a specific order to build the operational environment:

```mermaid
sequenceDiagram
    participant Setup as "so-setup"
    participant Salt as "Salt Master"
    participant Docker as "Docker Engine"
    participant Registry as "Docker Registry"
    participant Services as "Containerized Services"
    
    Setup->>Salt: salt-call state.apply common.packages
    Note over Salt: Install base OS packages
    
    Setup->>Salt: salt-call state.apply common
    Note over Salt: socore user, directories, cron
    
    Setup->>Salt: salt-call state.apply salt.master
    Note over Salt: Configure Salt Master service
    
    Setup->>Salt: check_salt_master_status()
    Salt-->>Setup: Master ready
    
    Setup->>Salt: salt-call state.apply ca
    Note over Salt: Generate CA and certificates
    
    Setup->>Salt: salt-call state.apply docker
    Note over Salt: Install Docker Engine
    
    Setup->>Salt: salt-call state.apply firewall
    Note over Salt: Configure iptables rules
    
    Setup->>Docker: import_registry_docker()
    Docker->>Docker: docker load -i registry_image.tar
    
    Setup->>Salt: salt-call state.apply registry
    Salt->>Docker: Start so-dockerregistry container
    
    Setup->>Registry: docker_seed_registry()
    Note over Registry: Pull and push all SO images
    
    Setup->>Salt: salt-call state.apply manager
    Note over Salt: Manager-specific configuration
    
    Setup->>Salt: salt-call state.apply influxdb
    Salt->>Services: Start so-influxdb
    
    Setup->>Salt: salt-call state.highstate
    Note over Salt: Apply all remaining states
    
    Salt->>Services: Start all enabled services:<br/>Elasticsearch, Logstash, Kibana,<br/>SOC, Kratos, Zeek, Suricata, etc.
    
    Setup->>Salt: so-kibana-space-defaults
    Note over Salt: Configure Kibana default space
    
    Setup->>Setup: add_web_user()
    Note over Setup: Create SOC admin user
    
    Setup->>Salt: so-elastic-fleet-setup
    Note over Salt: Configure Fleet Server
    
    Setup->>Salt: checkin_at_boot()
    Note over Salt: Enable startup_states: highstate
    
    Setup->>Setup: verify_setup()
```

**Sources**: [setup/so-setup:768-829](), [setup/so-functions:1117-1122]()

### State Application Details

| State | Purpose | Key Operations |
|-------|---------|----------------|
| `common.packages` | Base system packages | Install utilities, libraries |
| `common` | System initialization | Create `socore` user/group, directories at `/opt/so/` |
| `ca` | Certificate Authority | Generate CA cert at `/etc/pki/ca.crt`, signing policies |
| `docker` | Container engine | Install Docker, configure daemon.json |
| `firewall` | Network security | Generate and apply iptables rules |
| `registry` | Local image registry | Start `so-dockerregistry` on port 5000 |
| `manager` | Manager services | Configure orchestration components |
| `elasticsearch` | Search cluster | Start Elasticsearch cluster nodes |
| `logstash` | Data pipeline | Start Logstash with configured pipelines |
| `kibana` | Visualization | Start Kibana connected to Elasticsearch |
| `soc` | Web interface | Start SOC UI container |
| `elasticfleet` | Agent management | Start Fleet Server for endpoint agents |

**Sources**: [salt/top.sls:62-121](), [setup/so-setup:768-829]()

---

## Docker Registry Seeding

The `docker_seed_registry()` function populates the local Docker registry with verified Security Onion images:

```mermaid
flowchart TD
    Start["docker_seed_registry()"] --> CheckExisting{"Registry tar exists?"}
    
    CheckExisting -->|Yes| ExtractTar["tar xvf /nsm/docker-registry/<br/>docker/registry.tar"]
    CheckExisting -->|No| DetermineList["container_list()<br/>Build TRUSTED_CONTAINERS array"]
    
    ExtractTar --> Complete["Registry seeded from tar"]
    
    DetermineList --> LoopImages["For each image in<br/>TRUSTED_CONTAINERS"]
    
    LoopImages --> PullImage["docker pull ghcr.io/<br/>security-onion-solutions/<br/>IMAGE:VERSION"]
    
    PullImage --> GetSig["curl https://sigs.securityonion.net/<br/>VERSION/IMAGE.sig"]
    
    GetSig --> InspectImage["docker inspect IMAGE<br/>Extract RepoDigests, Created, Layers"]
    
    InspectImage --> VerifySig["gpg --verify IMAGE.sig IMAGE.txt"]
    
    VerifySig --> SigValid{"Signature valid?"}
    
    SigValid -->|Yes| TagImage["docker tag IMAGE<br/>HOSTNAME:5000/IMAGE"]
    SigValid -->|No| FailSetup["fail_setup()"]
    
    TagImage --> PushLocal["docker push HOSTNAME:5000/IMAGE"]
    
    PushLocal --> NextImage{"More images?"}
    NextImage -->|Yes| LoopImages
    NextImage -->|No| Complete
```

**Sources**: [setup/so-functions:980-1007](), [salt/common/tools/sbin/so-image-common:83-202]()

### Image Verification

All Docker images are cryptographically verified before use:

1. **Pull**: Download image from `ghcr.io/security-onion-solutions/`
2. **Download signature**: Fetch `.sig` file from `https://sigs.securityonion.net/`
3. **Inspect**: Extract image metadata (RepoDigests, Created date, filesystem layers)
4. **Verify**: Use GPG to verify signature against image metadata
5. **Tag and push**: If valid, tag with local registry and push to `HOSTNAME:5000/`

**Sources**: [salt/common/tools/sbin/so-image-common:163-201]()

---

## Network Interface Configuration

### Management Interface Setup

The `network_init()` function configures the management interface using NetworkManager:

```mermaid
flowchart TD
    Start["network_init()"] --> CheckType{"address_type?"}
    
    CheckType -->|DHCP| SetDHCP["nmcli con mod MNIC<br/>ipv4.method auto"]
    CheckType -->|STATIC| SetStatic["nmcli con mod MNIC<br/>ipv4.method manual<br/>ipv4.addresses MIP/MMASK<br/>ipv4.gateway MGATEWAY<br/>ipv4.dns MDNS<br/>ipv4.dns-search MSEARCH"]
    
    SetDHCP --> DisableIPv6["disable_ipv6()<br/>sysctl -w net.ipv6.conf.all.disable_ipv6=1"]
    SetStatic --> DisableIPv6
    
    DisableIPv6 --> BringUp["nmcli con up MNIC"]
    
    BringUp --> SetMainIP["set_main_ip()<br/>MAINIP=$(route check default)"]
    
    SetMainIP --> Compare["compare_main_nic_ip()<br/>Verify MAINIP == MNIC_IP"]
    
    Compare --> ValidConfig{"Match?"}
    ValidConfig -->|Yes| Complete["Network configured"]
    ValidConfig -->|No| Fail["Fail: Gateway mismatch"]
```

**Sources**: [setup/so-functions:684-705]()

### Sensor Interface Configuration

For nodes with monitoring interfaces (eval, standalone, sensor, heavynode), `configure_network_sensor()` creates a bond interface:

```mermaid
flowchart TD
    Start["configure_network_sensor()"] --> CloudCheck{"is_cloud?"}
    
    CloudCheck -->|Yes| DirectConfig["Configure NICs directly<br/>type: ethernet"]
    CloudCheck -->|No| BondConfig["Configure bond0<br/>type: bond<br/>mode: 0 (round-robin)"]
    
    BondConfig --> CheckExists{"bond0 exists?"}
    
    CheckExists -->|No| CreateBond["nmcli con add ifname bond0<br/>con-name bond0 type bond<br/>ipv4.method disabled<br/>ipv6.method ignore<br/>ethernet.mtu MTU"]
    
    CheckExists -->|Yes| ModifyBond["nmcli con mod bond0<br/>Update settings"]
    
    CreateBond --> LoopNICs["For each NIC in BNICS"]
    ModifyBond --> LoopNICs
    DirectConfig --> LoopNICs
    
    LoopNICs --> AddInterface["add_interface_bond0(BNIC)<br/>- Disable offloads<br/>- Create bond slave<br/>- Set promisc mode"]
    
    AddInterface --> NextNIC{"More NICs?"}
    NextNIC -->|Yes| LoopNICs
    NextNIC -->|No| Complete["Sensor interfaces configured"]
```

**Sources**: [setup/so-functions:707-746](), [salt/common/tools/sbin/so-common:36-100]()

---

## Setup Verification

### Verification Process

The `verify_setup()` function performs post-installation checks:

```mermaid
flowchart TD
    Start["verify_setup()"] --> SaltCheck["Check Salt Master status<br/>salt-call test.ping"]
    
    SaltCheck --> StatusFile{"/opt/so/state/lasthighstate<br/>exists?"}
    
    StatusFile -->|Yes| ParseStatus["Read last highstate result"]
    StatusFile -->|No| CreateStatus["Wait for first highstate"]
    
    ParseStatus --> FailedStates{"Any failed states?"}
    
    FailedStates -->|Yes| LogErrors["Write errors to /root/errors.log"]
    FailedStates -->|No| CheckServices["Verify container status<br/>docker ps"]
    
    LogErrors --> DisplayErrors["whiptail_setup_failed()"]
    DisplayErrors --> ManualReview["Manual intervention required"]
    
    CheckServices --> AllRunning{"All services running?"}
    
    AllRunning -->|No| ServiceErrors["Log missing services"]
    AllRunning -->|Yes| WebCheck["Test web interface<br/>curl https://MAINIP"]
    
    ServiceErrors --> DisplayErrors
    
    WebCheck --> Success["whiptail_setup_complete()<br/>Display access URL:<br/>https://REDIRECTHOST"]
    
    Success --> Reboot{"Minion node?"}
    Reboot -->|Yes| RebootNow["Reboot to apply all settings"]
    Reboot -->|No| Complete["Setup complete"]
```

**Sources**: [setup/so-functions:31-35](), [setup/so-setup:829-862]()

### Post-Setup State File Locations

| File | Purpose |
|------|---------|
| `/root/accept_changes` | Marker indicating setup has started |
| `/etc/soversion` | Installed Security Onion version |
| `/opt/so/state/yeselastic.txt` | Elastic license acceptance |
| `/opt/so/state/lasthighstate` | Last successful Salt highstate timestamp |
| `/root/sosetup.log` | Complete setup log |
| `/root/errors.log` | Setup errors if any occurred |
| `/root/install_summary` | Summary of installation options |

**Sources**: [setup/so-setup:667-696](), [setup/so-variables:23-69]()

---

## Setup Types and Execution Paths

### ISO Installation Path

```mermaid
flowchart TD
    Boot["Boot from Security Onion ISO"] --> AutoLogin["Auto-login as 'onion' user"]
    
    AutoLogin --> BashProfile["~/.bash_profile auto-runs so-setup"]
    
    BashProfile --> FirstMenu["whiptail_first_menu_iso()<br/>Options:<br/>1. Configure Network<br/>2. Install"]
    
    FirstMenu --> Choice{"User selection"}
    
    Choice -->|Configure Network| NetConfig["collect_hostname()<br/>network_init_whiptail()<br/>Save to /root/net_init"]
    
    NetConfig --> ShowComplete["whiptail_net_setup_complete()"]
    ShowComplete --> FirstMenu
    
    Choice -->|Install| CheckAirgap["whiptail_airgap()<br/>Standard or Airgap?"]
    
    CheckAirgap --> TypeMenu["whiptail_install_type()"]
    
    TypeMenu --> ProceedSetup["Continue with installation"]
```

**Sources**: [setup/so-setup:334-349]()

### Network Installation Path

```mermaid
flowchart TD
    Start["User runs: sudo so-setup network"] --> DetectOS["detect_os()"]
    
    DetectOS --> CheckPrevious{"Previous install detected?"}
    
    CheckPrevious -->|Yes| Reinstall["whiptail_reinstall()<br/>Warning about reinstall"]
    CheckPrevious -->|No| Fresh["Fresh installation"]
    
    Reinstall --> CleanPrevious["reinstall_init()<br/>- Stop services<br/>- Preserve data"]
    
    CleanPrevious --> Fresh
    Fresh --> TypeSelect["whiptail_install_type()"]
    
    TypeSelect --> ProceedSetup["Continue with installation"]
```

**Sources**: [setup/so-setup:256-265]()

### Desktop Installation Path

Desktop installations have a streamlined process for analyst workstations:

```mermaid
flowchart TD
    Start["sudo so-setup desktop"] --> IsISO{"ISO install?"}
    
    IsISO -->|Yes| ISODesktop["Desktop ISO flow:<br/>1. Network config<br/>2. Choose grid or standalone"]
    IsISO -->|No| NetworkDesktop["Network desktop flow:<br/>1. Prompt for grid join"]
    
    ISODesktop --> GridChoice{"Join grid?"}
    NetworkDesktop --> GridChoice
    
    GridChoice -->|No| Standalone["Non-grid desktop:<br/>Install graphical packages<br/>systemctl set-default graphical.target"]
    
    GridChoice -->|Yes| GridSetup["Grid desktop:<br/>1. Collect manager info<br/>2. Configure as minion<br/>3. Install Elastic Agent"]
    
    Standalone --> Complete["Desktop ready"]
    GridSetup --> Complete
```

**Sources**: [setup/so-setup:100-411](), [setup/so-functions:96-123]()

---

## Key Functions Reference

### Core Setup Functions

| Function | File | Purpose |
|----------|------|---------|
| `detect_os()` | [setup/so-functions:853-927]() | Identify operating system and version |
| `check_requirements()` | [setup/so-functions:554-673]() | Validate hardware meets minimums |
| `analyze_system()` | [setup/so-functions:86-94]() | Log system characteristics |
| `generate_passwords()` | [setup/so-functions:1124-1135]() | Generate random service credentials |
| `configure_minion()` | [setup/so-functions:499-545]() | Create Salt minion configuration |
| `saltify()` | Referenced | Install Salt packages via package manager |
| `docker_seed_registry()` | [setup/so-functions:980-1007]() | Populate local Docker registry |
| `generate_ca()` | [setup/so-functions:1117-1122]() | Generate internal Certificate Authority |
| `add_web_user()` | [setup/so-functions:77-84]() | Create SOC web interface admin |
| `verify_setup()` | Referenced | Verify installation completed successfully |

**Sources**: [setup/so-functions:1-4500]()

### Configuration Collection Functions

| Function | File | Purpose |
|----------|------|---------|
| `collect_hostname()` | [setup/so-functions:287-298]() | Get and validate hostname |
| `collect_int_ip_mask()` | [setup/so-functions:325-335]() | Collect management IP/CIDR |
| `collect_gateway()` | [setup/so-functions:278-285]() | Collect default gateway |
| `collect_dns()` | [setup/so-functions:247-256]() | Collect DNS servers |
| `collect_webuser_inputs()` | [setup/so-functions:475-497]() | Collect SOC web credentials |
| `collect_mngr_hostname()` | [setup/so-functions:337-374]() | Collect manager connection info |
| `collect_so_allow()` | [setup/so-functions:463-472]() | Collect firewall allow rules |

**Sources**: [setup/so-functions:232-497]()

---

## Troubleshooting Installation

### Common Issues and Log Locations

| Issue | Log File | Solution |
|-------|----------|----------|
| Setup failure | `/root/sosetup.log` | Review for ERROR entries |
| State failures | `/root/errors.log` | Check specific Salt state errors |
| Docker issues | `/opt/so/log/salt/minion` | Verify registry accessibility |
| Network problems | `/var/log/messages` | Check interface configuration |
| Certificate errors | `/opt/so/log/salt/minion` | Verify CA generation completed |

### Re-running Setup

If setup fails, the process can be restarted:

1. Review logs to identify the failure point
2. Correct the issue (network, hardware, etc.)
3. Re-run `sudo so-setup <type>`
4. Setup will detect previous attempt via `/root/accept_changes`
5. User will be warned and can choose to proceed with reinstall

**Sources**: [setup/so-setup:126-137]()

### Setup Script Exit Codes

The setup script uses these signals and exit codes:

- **SIGUSR1**: Fatal error in child script, triggers setup failure handler
- **Exit 1**: User cancelled setup or validation failure
- **Exit 0**: Normal completion

**Sources**: [setup/so-setup:150-158]()

---

## Variables and Environment

### Key Environment Variables

| Variable | Source | Purpose |
|----------|--------|---------|
| `SOVERSION` | [setup/so-variables:3]() | Security Onion version being installed |
| `HOSTNAME` | User input | System hostname |
| `MAINIP` | Network detection | Primary IP address |
| `MNIC` | User selection | Management network interface |
| `BNICS[]` | User selection | Monitoring network interfaces |
| `MSRV` | User input (minions) | Manager hostname |
| `MSRVIP` | DNS/user input | Manager IP address |
| `WEBUSER` | User input | SOC admin email |
| `ES_HEAP_SIZE` | Calculated | Elasticsearch heap size |
| `LS_HEAP_SIZE` | Calculated | Logstash heap size |

**Sources**: [setup/so-variables:1-216]()

### Heap Size Calculation

Elasticsearch and Logstash heap sizes are calculated based on available memory:

**Elasticsearch** (`es_heapsize()`):
- < 8GB total RAM: 600MB heap
- ≥ 100GB total RAM: 25GB heap (maximum)
- Otherwise: 33% of total RAM (capped at 25GB)

**Logstash** (`ls_heapsize()`):
- ≥ 32GB total RAM: 1000MB heap
- Manager/Search/Heavy/Standalone: 1000MB heap
- Eval: 700MB heap
- Other roles: 500MB heap

**Sources**: [setup/so-functions:1041-1065](), [setup/so-functions:1252-1271]()

---

## Summary

The `so-setup` script provides a comprehensive installation framework that:

1. **Detects** the operating system and validates hardware requirements
2. **Collects** configuration through interactive prompts or automated testing profiles
3. **Establishes** Salt Master (for managers) or Salt Minion (for other nodes) infrastructure
4. **Generates** cryptographic material including CA, certificates, and service passwords
5. **Seeds** a local Docker registry with verified Security Onion container images
6. **Applies** Salt states in dependency order to deploy and configure all services
7. **Verifies** the installation succeeded and provides access information

The installation process is idempotent and can be restarted if interrupted. All configuration is stored in Salt pillars under `/opt/so/saltstack/local/pillar/`, enabling centralized management through SaltStack.

For ongoing system updates, the `soup` utility provides a similar state-based upgrade process. See [Update Process (soup)](#2.3) for details.

**Sources**: [setup/so-setup:1-863](), [setup/so-functions:1-4500]()

---

# Page: Network Configuration

# Network Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/data/addtotab.sh](pillar/data/addtotab.sh)
- [pillar/top.sls](pillar/top.sls)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/firewall/init.sls](salt/firewall/init.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



Network configuration in Security Onion is essential for proper deployment and operation of the network security monitoring platform. This document explains how network interfaces are configured during setup and provides information on managing network settings throughout the lifecycle of a Security Onion deployment.

For information about firewall management specifically, see [Firewall Management](#9.1).

## Network Interface Types

Security Onion uses different types of network interfaces for distinct purposes:

```mermaid
graph TD
    A["Security Onion Node"] --> B["manint (Management Interface)"]
    A --> C["monint (Monitoring Interface)"]
    B --> D["Salt Communication (salt_manager ports)"]
    B --> E["Web Interface Access (nginx ports)"]
    C --> F["Network Capture for Zeek/Suricata"]
    C --> G["Data to Logstash (beats_5044/beats_5644 ports)"]
    C --> H["bond0 (Interface Bonding)"]
```

1. **Management Interface (manint)**: Used for communication between Security Onion nodes and for management access. This interface must be configured with an IP address that allows communication between all nodes in the deployment.

2. **Monitoring Interface (monint)**: Used for capturing network traffic for analysis. This interface is typically connected to a SPAN port, network tap, or other traffic mirroring technology. No IP address is assigned to this interface in most configurations.

The network interface configuration is stored in Salt pillar files during setup, and these settings are referenced in multiple components throughout the system.

Sources: 
- pillar/data/addtotab.sh
- salt/firewall/defaults.yaml

## Network Configuration During Setup

During the initial setup of Security Onion, the system guides you through configuring network interfaces for management and monitoring purposes. The setup process:

1. Detects available network interfaces on the system
2. Prompts you to designate interfaces for specific roles (management, monitoring)
3. Collects appropriate network settings (IP address, netmask, gateway, etc.) for the management interface
4. Creates bonded interfaces if multiple monitoring interfaces are selected
5. Configures appropriate firewall rules based on the node type

The configuration is captured in the following fields, as seen in the `addtotab.sh` script:

```
manint: Management interface name
monint: Monitoring interface name (often bond0 for bonded interfaces)
ip: IP address assigned to the management interface
```

Sources:
- pillar/data/addtotab.sh

## HOME_NET Configuration

The HOME_NET configuration defines which IP addresses or CIDR blocks are considered part of your internal network for security monitoring purposes. This setting is critical as it helps Zeek and Suricata properly classify traffic as internal or external.

```mermaid
graph LR
    A["HOME_NET Configuration"] --> B["Zeek Network Analysis"]
    A --> C["Suricata Rule Processing"]
    B --> D["Traffic Classification (Internal/External)"]
    C --> E["Alert Priority/Severity Determination"]
    A --> F["Security Monitoring Context"]
```

The HOME_NET is defined in the `salt/zeek/soc_zeek.yaml` configuration file and can be modified through the Security Onion Console web interface. The configuration accepts IPv4 addresses, IPv6 addresses, and CIDR notation.

Sources:
- salt/zeek/soc_zeek.yaml

## Node-Specific Network Configuration

Different node types in Security Onion have specific network configuration requirements:

```mermaid
graph TD
    A["Security Onion Deployment"] --> B["Manager Node"]
    A --> C["Sensor Node"]
    A --> D["Search Node"]
    A --> E["Heavy Node"]
    A --> F["Fleet Node"]
    A --> G["Receiver Node"]
    
    B --> B1["Hosts SOC Web Interface"]
    B --> B2["Manages Salt Configuration"]
    
    C --> C1["Captures Network Traffic"]
    C --> C2["Runs Zeek & Suricata"]
    C --> C3["Forwards Data to Manager/Search"]
    
    D --> D1["Runs Elasticsearch"]
    D --> D2["Stores & Indexes Security Data"]
    
    E --> E1["Combines Sensor & Search Functions"]
    E --> E2["Both Captures & Stores Data"]
    
    F --> F1["Manages Elastic Agents"]
    F --> F2["Handles Agent Communication"]
    
    G --> G1["Receives Elastic Agent Data"]
    G --> G2["Forwards to Manager"]
```

The `so-firewall-minion` script configures node-specific firewall rules based on the node's role:

1. **Manager Node**: Central control point that communicates with all other nodes
2. **Sensor Node**: Captures and analyzes network traffic
3. **Search Node**: Stores and indexes security data
4. **Heavy Node**: Combines sensor and search functionality
5. **Fleet Node**: Manages Elastic Agents
6. **Receiver Node**: Receives data from Elastic Agents, particularly in DMZ settings

The script adds appropriate host groups to the firewall configuration for each node type, ensuring proper communication flows while maintaining security.

Sources:
- salt/manager/tools/sbin/so-firewall-minion
- salt/firewall/defaults.yaml

## Distributed Deployment Network Architecture

In a distributed Security Onion deployment, network configuration must ensure proper communication between components:

```mermaid
graph TD
    A["Manager Node"] --> B["Sensor Nodes"]
    A --> C["Search Nodes"]
    A --> D["Heavy Nodes"]
    A --> E["Fleet Nodes"]
    
    B --> F["Zeek Traffic Analysis"]
    B --> G["Suricata IDS"]
    B --> H["PCAP Capture"]
    
    F --> I["Logstash Pipeline"]
    G --> I
    H --> I
    
    I --> J["Elasticsearch on Search Nodes"]
    
    K["Monitored Endpoints"] --> L["Elastic Agents"]
    L --> E
    E --> I
```

The Logstash pipelines direct traffic between components based on node roles. The configuration in `salt/logstash/defaults.yaml` shows how pipelines are assigned to different node types:

- **Manager**: Processes data from Elastic agents, Endgame, and other inputs
- **Search Node**: Processes data from Redis, outputs to Elasticsearch
- **Fleet**: Manages communications with Elastic agents
- **Receiver**: Collects data from Elastic agents in DMZ environments

Sources:
- salt/logstash/defaults.yaml
- salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja
- salt/logstash/pipelines/config/so/0012_input_elastic_agent.conf.jinja
- salt/logstash/pipelines/config/so/9806_output_lumberjack_fleet.conf.jinja

## Advanced Network Configuration

Security Onion supports several advanced network configuration options:

### DMZ Configuration

The `logstash:dmz_nodes` setting enables configuration of receiver nodes in DMZ environments, preventing sensors from sending data to these receivers:

```
logstash:
  dmz_nodes: ["receiver1", "receiver2"]
```

This is particularly useful for deployments that span security zones.

### Custom Network Filtering

Security Onion allows customization of network filtering to optimize performance and focus on relevant traffic. For example, the Zeek connection filter in `salt/zeek/policy/custom/filters/conn` filters out certain types of connections:

```zeek
module Filterconn;

export {
    global ignore_services: set[string] = {"dns", "krb", "krb_tcp"};
}

hook Conn::log_policy(rec: Conn::Info, id: Log::ID, filter: Log::Filter)
{
    # Record only connections not in the ignored services
    if ( ! rec?$service || rec$service in ignore_services )
        break;
}
```

### Interface Bonding

For high-throughput environments, Security Onion supports network interface bonding for monitoring interfaces. This is configured during setup and referenced as `bond0` in the system configuration.

Sources:
- salt/logstash/soc_logstash.yaml
- salt/zeek/policy/custom/filters/conn
- pillar/data/addtotab.sh

## Firewall Configuration Structure

Security Onion's firewall configuration is organized into a hierarchical structure that connects network entities to permitted services:

```mermaid
graph TD
    A["salt/firewall/defaults.yaml"] --> B["hostgroups (manager, sensor, etc.)"]
    A --> C["portgroups (ssh, kibana, etc.)"]
    A --> D["role (manager, sensor, etc.)"]
    B --> E["IP/CIDR entries"]
    C --> F["tcp/udp port definitions"]
    D --> G["chain:DOCKER-USER hostgroups:portgroups"]
    D --> H["chain:INPUT hostgroups:portgroups"]
    G --> I["Container communication rules"]
    H --> J["Host communication rules"]
```

The firewall configuration consists of three main components:

1. **Host Groups**: Collections of IP addresses or CIDR blocks defined in the `firewall:hostgroups` section.
   - Standard groups: manager, sensor, searchnode, analyst, etc.
   - Custom groups: customhostgroup0-9 for specialized needs

2. **Port Groups**: Collections of TCP/UDP ports defined in the `firewall:portgroups` section.
   - Examples: ssh (22), elasticsearch_rest (9200), kibana (5601)
   - Custom groups: customportgroup0-9

3. **Rules**: Organized by node role and chain (INPUT for host traffic, DOCKER-USER for container traffic), linking host groups to permitted port groups.

This structure allows Security Onion to enforce precise network access controls while maintaining flexibility for different deployment scenarios.

Sources:
- salt/firewall/defaults.yaml
- salt/firewall/soc_firewall.yaml
- salt/firewall/init.sls

---

# Page: Update Process (soup)

# Update Process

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



The Security Onion update process maintains and upgrades an existing Security Onion deployment. This page covers how the Security Onion Update Process (SOUP) works, its components, and the workflow of a typical update operation. For information about initial installation, see [Installation Process](#2.1).

## Overview

Security Onion's update mechanism, called SOUP (Security Onion UPdater), handles updating all components of the Security Onion platform including OS packages, Salt configurations, Docker containers, and Security Onion-specific components. SOUP is designed to:

- Check for available updates
- Back up critical configurations before updating
- Apply updates in a coordinated fashion across components
- Handle version-specific upgrade paths
- Support both internet-connected and airgap environments

The update process is primarily controlled by the `soup` script, which orchestrates the entire update workflow.

```mermaid
graph TD
    A["Start Update Process"] --> B["Check Current State"]
    B --> C["Backup Configuration"]
    C --> D["Prepare System"]
    D --> E["Download Updates"]
    E --> F["Apply Updates"]
    F --> G["Post-Update Tasks"]
    G --> H["End Update Process"]

    subgraph "Preparation Phase"
        B
        C
        D
    end

    subgraph "Update Phase"
        E
        F
    end

    subgraph "Finalization Phase"
        G
    end
```

Sources: [salt/manager/tools/sbin/soup:8-26](), [salt/manager/tools/sbin/soup:97-128]()

## SOUP Components and Architecture

The following diagram illustrates the key components involved in the Security Onion update process:

```mermaid
graph TD
    subgraph "Update Entry Points"
        soup["soup script\n/usr/sbin/soup"]
    end

    subgraph "Core Update Components"
        soup_func["SOUP Functions"]
        backup["Backup Manager"]
        version_manager["Version Manager"]
        airgap_handler["Airgap Handler"]
        error_handler["Error Handler"]
        network_checker["Network Checker"]
    end

    subgraph "Update Targets"
        salt_configs["Salt Configurations"]
        docker_images["Docker Images/Containers"]
        os_packages["OS Packages"]
        salt_scripts["Salt Scripts"]
        so_binaries["Security Onion Binaries"]
    end

    subgraph "External Resources"
        github["GitHub Repository"]
        package_repos["Package Repositories"]
        docker_registry["Docker Registry"]
    end

    soup --> soup_func
    soup_func --> backup
    soup_func --> version_manager
    soup_func --> airgap_handler
    soup_func --> error_handler
    soup_func --> network_checker

    version_manager --> salt_configs
    version_manager --> docker_images
    version_manager --> os_packages
    version_manager --> salt_scripts
    version_manager --> so_binaries

    github <--> network_checker
    package_repos <--> network_checker
    docker_registry <--> network_checker

    error_handler -.-> soup
```

Sources: [salt/manager/tools/sbin/soup:28-98](), [salt/manager/tools/sbin/soup:292-308](), [salt/common/tools/sbin/so-common:1-40](), [salt/common/tools/sbin/so-image-common:14-85]()

## Update Process Workflow

The update process follows a specific sequence of operations:

```mermaid
flowchart TD
    Start([Start SOUP]) --> CheckCurrentVersion["Check Current Version\nINSTALLEDVERSION"]
    CheckCurrentVersion --> CheckSaltVersion["Check Salt Version\nINSTALLEDSALTVERSION"]
    CheckSaltVersion --> CheckAirgap{"Is Airgap?\ncheck_airgap"}
    
    CheckAirgap -->|Yes| MountISO["Mount ISO/Media\nairgap_mounted"]
    CheckAirgap -->|No| CloneRepo["Clone GitHub Repo\nclone_to_tmp"]
    
    MountISO --> BackupData["Backup Data\nbackup_old_states_pillars"]
    CloneRepo --> BackupData
    
    BackupData --> CheckHashes["Check Script Hashes\nget_soup_script_hashes"]
    CheckHashes --> PreUpgradeChanges["Apply Version-Specific\nPre-Upgrade Changes\npreupgrade_changes"]
    
    PreUpgradeChanges --> UpdateFiles["Copy New Files\ncopy_new_files"]
    UpdateFiles --> RestartSalt["Restart Salt\nstop_salt_master\nstart_salt_master"]
    
    RestartSalt --> UpdateContainers{"Update Containers?"}
    UpdateContainers -->|Yes| AirgapContainer{"Is Airgap?"}
    AirgapContainer -->|Yes| AirgapDocker["Update from ISO\nairgap_update_dockers"]
    AirgapContainer -->|No| DownloadDocker["Download Containers\nupdate_docker_containers"]
    
    AirgapDocker --> ApplySalt["Apply Salt States\nhighstate"]
    DownloadDocker --> ApplySalt
    UpdateContainers -->|No| ApplySalt
    
    ApplySalt --> PostUpgradeChanges["Apply Version-Specific\nPost-Upgrade Changes\npostupgrade_changes"]
    PostUpgradeChanges --> CleanupOld["Clean Up Old Files\nclean_dockers"]
    
    CleanupOld --> End([End SOUP])
```

Sources: [salt/manager/tools/sbin/soup:175-291](), [salt/manager/tools/sbin/soup:389-439](), [salt/manager/tools/sbin/soup:574-587](), [salt/manager/tools/sbin/soup:175-201]()

## Backup Process

Before making any changes, SOUP creates backups of critical configuration to allow for recovery if needed:

```mermaid
graph TD
    A["backup_old_states_pillars()"] --> B["Create Backup Directory\n/nsm/backup/"]
    B --> C["Backup Salt Default States/Pillars\ntar -czf /nsm/backup/VERSION_DATE_soup_default_states_pillars.tar.gz"]
    C --> D["Backup Salt Local States/Pillars\ntar -czf /nsm/backup/VERSION_DATE_soup_local_states_pillars.tar.gz"]
```

Sources: [salt/manager/tools/sbin/soup:176-181]()

## Version-Specific Upgrade Paths

SOUP implements version-specific upgrade paths to handle necessary changes between specific versions:

```mermaid
flowchart TD
    preupgrade["preupgrade_changes()"] --> checkVersion{"Check Current Version"}
    checkVersion --> up_2_4_3["up_to_2.4.3()"]
    checkVersion --> up_2_4_4["up_to_2.4.4()"]
    checkVersion --> up_2_4_5["up_to_2.4.5()"]
    checkVersion --> up_2_4_10["up_to_2.4.10()"]
    checkVersion --> up_others["... other version upgrades"]
    
    up_2_4_3 & up_2_4_4 & up_2_4_5 & up_2_4_10 & up_others --> ApplyChanges["Apply Version-Specific Changes"]
    
    postupgrade["postupgrade_changes()"] --> checkPostVersion{"Check Post Version"}
    checkPostVersion --> post_2_4_3["post_to_2.4.3()"]
    checkPostVersion --> post_2_4_4["post_to_2.4.4()"]
    checkPostVersion --> post_2_4_5["post_to_2.4.5()"]
    checkPostVersion --> post_2_4_10["post_to_2.4.10()"]
    checkPostVersion --> post_others["... other post-version changes"]
    
    post_2_4_3 & post_2_4_4 & post_2_4_5 & post_2_4_10 & post_others --> ApplyPostChanges["Apply Post-Version Changes"]
```

Sources: [salt/manager/tools/sbin/soup:389-439](), [salt/manager/tools/sbin/soup:441-568]()

## Docker Container Update Process

Docker containers are a key component of Security Onion that are updated during the SOUP process:

```mermaid
flowchart TD
    start["update_docker_containers()"] --> setupVars["Set up variables and paths"]
    setupVars --> containerList["Get container list from container_list()"]
    containerList --> loopContainer["For each container in TRUSTED_CONTAINERS"]
    
    loopContainer --> checkES{"Is Elasticsearch container?"}
    checkES -->|Yes| getESVersion["Get Elasticsearch version from defaults.yaml"]
    checkES -->|No| getSOVersion["Use Security Onion version"]
    
    getESVersion --> pullContainer["Pull container from registry"]
    getSOVersion --> pullContainer
    
    pullContainer --> verifySig["Verify container signature"]
    verifySig --> pushRegistry["Push to local registry"]
    pushRegistry --> nextContainer{"More containers?"}
    
    nextContainer -->|Yes| loopContainer
    nextContainer -->|No| complete["Complete"]
```

Sources: [salt/common/tools/sbin/so-image-common:15-207]()

## Update Scripts

The core update scripts and their roles:

| Script | Location | Primary Function |
|--------|----------|-----------------|
| soup | /usr/sbin/soup | Main update script that orchestrates the update process |
| so-common | /usr/sbin/so-common | Common functions used by multiple scripts |
| so-image-common | /usr/sbin/so-image-common | Functions for managing Docker images |
| salt-call | (system) | Salt command to apply states |

Sources: [salt/manager/tools/sbin/soup:1-26](), [salt/common/tools/sbin/so-common:1-40](), [salt/common/tools/sbin/so-image-common:1-30]()

## Airgap Update Process

Security Onion supports updates in environments without internet connectivity through an airgap update process:

```mermaid
graph TD
    A["check_airgap()"] --> B{"Is Airgap?"}
    B -->|Yes| C["Set is_airgap=0"]
    B -->|No| D["Set is_airgap=1"]
    
    C --> E["Set UPDATE_DIR to ISO location"]
    C --> F["Set Docker and Repo paths to ISO locations"]
    
    A2["airgap_mounted()"] --> B2{"ISO already mounted?"}
    B2 -->|Yes| C2["Use existing mount"]
    B2 -->|No| D2["Ask for ISO location"]
    
    D2 --> E2["Mount ISO or reference directory"]
    E2 --> F2["Verify Security Onion content"]
    
    A3["airgap_update_dockers()"] --> B3{"Is airgap or ISO provided?"}
    B3 -->|Yes| C3["Check for registry.tar"]
    C3 --> D3["Stop Docker registry"]
    D3 --> E3["Extract registry.tar to Docker registry location"]
    E3 --> F3["Add registry back"]
```

Sources: [salt/manager/tools/sbin/soup:109-199]()

## Error Handling and Recovery

SOUP includes robust error handling to manage issues during the update process:

```mermaid
flowchart TD
    A["check_err()"] --> B{"Exit code non-zero?"}
    B -->|No| C["Continue execution"]
    B -->|Yes| D{"Error already handled?"}
    
    D -->|Yes| E["Exit with code"]
    D -->|No| F["Attempt recovery"]
    
    F --> G["Run failed_soup_restore_items()"]
    G --> H["Output error message based on error code"]
    H --> I["Exit with error code"]
```

Sources: [salt/manager/tools/sbin/soup:28-98]()

## Salt State Management During Updates

The update process carefully manages Salt states to ensure proper application of configuration changes:

```mermaid
graph TD
    A["masterlock()"] --> B["Lock Salt Master\nMove top.sls to backup"]
    B --> C["Create minimal top.sls with limited states"]
    
    D["masterunlock()"] --> E{"Backup exists?"}
    E -->|Yes| F["Restore original top.sls"]
    E -->|No| G["No action needed"]
    
    H["highstate()"] --> I["Apply all states with salt-call state.highstate"]
```

Sources: [salt/manager/tools/sbin/soup:342-364](), [salt/top.sls:1-289]()

## Running SOUP

To update a Security Onion deployment, an administrator runs the `soup` command on the manager node. The command can be run with various options:

| Option | Description |
|--------|-------------|
| --unattended | Run SOUP without prompting for confirmation |
| --skip-docker-check | Skip checking for Docker container updates |
| --force | Force update even if prerequisites aren't met |
| --branch=BRANCH | Specify a Git branch to update from |
| --iso=ISOLOC | Specify path to ISO for airgap updates |

Sources: [salt/manager/tools/sbin/soup:901-917]()

## Conclusion

The Security Onion update process provides a controlled, secure mechanism for updating all components of a Security Onion deployment. The SOUP system ensures that:

1. Configurations are backed up before changes are made
2. Updates are applied consistently across components
3. Version-specific changes are handled properly
4. Both internet-connected and airgap environments are supported
5. The system remains in a functional state throughout the update process

Understanding this process helps administrators maintain their Security Onion deployments and troubleshoot any issues that might arise during updates.

---

# Page: Configuration Management (Salt)

# Configuration Management (Salt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [files/salt/master/master](files/salt/master/master)
- [files/salt/master/salt-master.service](files/salt/master/salt-master.service)
- [pillar/top.sls](pillar/top.sls)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/libvirt/bridge.sls](salt/libvirt/bridge.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/salt/map.jinja](salt/salt/map.jinja)
- [salt/salt/mine_functions.sls](salt/salt/mine_functions.sls)
- [salt/salt/minion/init.sls](salt/salt/minion/init.sls)
- [salt/salt/minion/service_file.sls](salt/salt/minion/service_file.sls)
- [salt/salt/service/salt-minion.service.jinja](salt/salt/service/salt-minion.service.jinja)
- [salt/systemd/reload.sls](salt/systemd/reload.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



Security Onion uses SaltStack as its configuration management system to orchestrate all services and configurations across distributed deployments. Salt provides a declarative infrastructure-as-code approach, where desired system states are defined in Salt states (`.sls` files) and pillar data, then applied consistently across all nodes. For information about how Salt is initially configured during installation, see [Installation Process (so-setup)](#2.1).

## Purpose and Role

Salt serves as the central orchestration engine for Security Onion, responsible for:

- **State Application**: Applying declarative configurations to all nodes via Salt states
- **Pillar Management**: Distributing node-specific and global configuration data
- **Service Orchestration**: Managing Docker containers and system services
- **Update Coordination**: Coordinating system updates through the `soup` utility (see [Update Process](#2.3))
- **Certificate Distribution**: Managing the internal PKI infrastructure (see [Certificate Authority](#4.1))
- **Configuration Synchronization**: Ensuring consistent configuration across the entire grid

Sources: [setup/so-functions:752-828](), [salt/manager/tools/sbin/soup:1-20](), [files/salt/master/master:1-69]()

## Salt Architecture in Security Onion

Salt operates in a master-minion architecture where the Salt Master (running on manager nodes) distributes configuration to Salt Minions (running on all nodes, including the manager itself).

### Salt Master-Minion Architecture

```mermaid
graph TB
    subgraph "Manager Node"
        SM["Salt Master<br/>/etc/salt/master"]
        SMN["Salt Minion<br/>/etc/salt/minion"]
    end
    
    subgraph "File Server"
        FR_Local["/opt/so/saltstack/local"]
        FR_Default["/opt/so/saltstack/default"]
    end
    
    subgraph "Pillar Server"
        PR_Local["/opt/so/saltstack/local/pillar"]
        PR_Default["/opt/so/saltstack/default/pillar"]
    end
    
    subgraph "State Execution"
        TopSLS["top.sls<br/>State Mapping"]
        States["Salt States<br/>.sls Files"]
    end
    
    subgraph "Grid Nodes"
        Sensor["Sensor Minion"]
        Search["Search Node Minion"]
        Heavy["Heavy Node Minion"]
    end
    
    SM --> FR_Local
    SM --> FR_Default
    SM --> PR_Local
    SM --> PR_Default
    SM --> TopSLS
    TopSLS --> States
    
    SM --> SMN
    SM --> Sensor
    SM --> Search
    SM --> Heavy
    
    States -.Applies To.-> SMN
    States -.Applies To.-> Sensor
    States -.Applies To.-> Search
    States -.Applies To.-> Heavy
```

The Salt Master orchestrates configuration by:

1. Serving files from `/opt/so/saltstack/local` (user customizations) and `/opt/so/saltstack/default` (default configurations)
2. Merging pillar data from both local and default directories
3. Matching minions to states via `top.sls`
4. Applying states to minions based on their role grains

Sources: [files/salt/master/master:40-62](), [salt/top.sls:1-304](), [pillar/top.sls:1-332]()

### State and Pillar Directory Structure

```mermaid
graph TD
    subgraph "/opt/so/saltstack"
        Default["default/<br/>Base Configurations"]
        Local["local/<br/>User Overrides"]
    end
    
    subgraph "default/"
        D_Salt["salt/<br/>State Files"]
        D_Pillar["pillar/<br/>Pillar Data"]
    end
    
    subgraph "local/"
        L_Salt["salt/<br/>Custom States"]
        L_Pillar["pillar/<br/>Custom Pillars"]
    end
    
    Default --> D_Salt
    Default --> D_Pillar
    Local --> L_Salt
    Local --> L_Pillar
    
    D_Salt --> D_Common["common/"]
    D_Salt --> D_Manager["manager/"]
    D_Salt --> D_Sensor["sensor/"]
    D_Salt --> D_ES["elasticsearch/"]
    
    L_Pillar --> L_Global["global/soc_global.sls"]
    L_Pillar --> L_Minions["minions/<minion_id>.sls"]
    L_Pillar --> L_Service["<service>/soc_<service>.sls"]
```

Salt uses a two-tier directory structure where `/opt/so/saltstack/default` contains base configurations shipped with Security Onion, and `/opt/so/saltstack/local` contains user customizations that override defaults. This pattern allows updates to refresh default configurations without overwriting user customizations.

Sources: [setup/so-functions:242-255](), [files/salt/master/master:40-62](), [setup/so-variables:60-83]()

## State Orchestration

Salt states define the desired configuration of the system in a declarative manner. States are organized by service and role, and are applied to minions based on pattern matching in `top.sls`.

### The top.sls Pattern

The `top.sls` file maps minions to the states that should be applied to them based on grains (node properties) and compound matching logic.

```mermaid
graph TD
    subgraph "top.sls State Mapping"
        TopSLS["salt/top.sls"]
        
        TopSLS --> Base["base:<br/>Environment"]
        
        Base --> AllNodes["'*':<br/>All Nodes"]
        Base --> Managers["'*_manager or *_eval':<br/>Manager Nodes"]
        Base --> Sensors["'*_sensor':<br/>Sensor Nodes"]
        Base --> Search["'*_searchnode':<br/>Search Nodes"]
    end
    
    subgraph "State Application"
        AllNodes --> CommonStates["- common<br/>- docker<br/>- firewall<br/>- telegraf"]
        Managers --> ManagerStates["- salt.master<br/>- elasticsearch<br/>- kibana<br/>- soc"]
        Sensors --> SensorStates["- zeek<br/>- suricata<br/>- pcap<br/>- strelka"]
        Search --> SearchStates["- elasticsearch<br/>- logstash"]
    end
    
    subgraph "Version Gating"
        VersionCheck["G@saltversion:3007.1"]
        VersionCheck --> ApplyStates["Apply Full States"]
        VersionMismatch["Version Mismatch"] --> UpgradeOnly["salt.minion<br/>Upgrade Only"]
    end
```

The `top.sls` uses compound matching with several criteria:

| Match Type | Example | Purpose |
|------------|---------|---------|
| Glob | `*_manager` | Match node IDs ending in `_manager` |
| Grain | `G@saltversion:3007.1` | Match specific Salt version |
| Pillar | `I@node_data:False` | Match pillar values |
| Compound | `*_manager and G@saltversion:3007.1` | Combine multiple criteria |

States are only applied to minions running the correct Salt version. Mismatched versions trigger a Salt upgrade state first.

Sources: [salt/top.sls:1-304](), [salt/salt/map.jinja:1-39]()

### State Application Order

During initial setup and highstate runs, states are applied in dependency order:

```mermaid
graph TD
    CommonPkg["common.packages<br/>Base System Packages"]
    Common["common<br/>System Configuration"]
    SaltMaster["salt.master<br/>Master Service"]
    CA["ca<br/>Certificate Authority"]
    Docker["docker<br/>Container Engine"]
    Registry["registry<br/>Docker Registry"]
    Services["Service States<br/>elasticsearch, kibana, etc."]
    
    CommonPkg --> Common
    Common --> SaltMaster
    SaltMaster --> CA
    CA --> Docker
    Docker --> Registry
    Registry --> Services
```

Key states are applied in this order during setup:

1. `common.packages`: Install base system packages
2. `common`: Configure system directories, users, and base settings
3. `salt.master`: Configure Salt Master (manager nodes only)
4. `ca`: Generate and distribute certificates
5. `docker`: Configure Docker daemon
6. `registry`: Start local Docker registry
7. Service-specific states: Deploy and configure services

Sources: [setup/so-setup:768-829](), [setup/so-functions:752-828]()

### Conditional State Application

States can be applied conditionally based on node role and configuration:

```mermaid
graph TD
    subgraph "Conditional State Logic"
        Role["Node Role Grain"]
        Pillar["Pillar Configuration"]
        
        Role --> IsManager{"Manager Node?"}
        Role --> IsSensor{"Sensor Node?"}
        
        IsManager -->|Yes| ManagerStates["Apply Manager States"]
        IsSensor -->|Yes| SensorStates["Apply Sensor States"]
        
        Pillar --> KafkaEnabled{"Kafka Enabled?"}
        KafkaEnabled -->|Yes| KafkaState["Apply kafka State"]
        KafkaEnabled -->|No| SkipKafka["Skip kafka"]
    end
```

Example from `top.sls`:

- `'*_eval and G@saltversion:{{saltversion}} and not I@node_data:False'` applies states only to eval nodes with correct Salt version and initialized node data
- States like `kafka` are included based on node role requirements

Sources: [salt/top.sls:62-121](), [salt/allowed_states.map.jinja:1-162]()

## Pillar Data Management

Pillar data provides node-specific and global configuration values to Salt states. Pillars are organized in a hierarchy that allows for defaults, global overrides, and node-specific customizations.

### Pillar Hierarchy

```mermaid
graph TB
    subgraph "Pillar Merge Order"
        Defaults["defaults.yaml<br/>Service Defaults"]
        SocYaml["soc_*.yaml<br/>UI Metadata"]
        Global["global/soc_global.sls<br/>Grid-Wide Settings"]
        Minion["minions/<id>.sls<br/>Node-Specific Config"]
    end
    
    subgraph "Pillar Compilation"
        Defaults --> Merge["Pillar Merge<br/>Process"]
        SocYaml --> Merge
        Global --> Merge
        Minion --> Merge
        
        Merge --> FinalPillar["Final Pillar Data<br/>for Minion"]
    end
    
    subgraph "Usage in States"
        FinalPillar --> StateTemplate["State Template<br/>Jinja Rendering"]
        StateTemplate --> ConfigFile["Generated<br/>Configuration File"]
    end
```

Pillars are merged in this priority order (highest priority last):

1. **Service defaults** (`salt/<service>/defaults.yaml`): Base configuration shipped with Security Onion
2. **SOC metadata** (`salt/<service>/soc_*.yaml`): UI configuration metadata
3. **Global pillars** (`pillar/global/soc_global.sls`): Grid-wide settings like airgap mode, proxy settings
4. **Node-specific pillars** (`pillar/minions/<minion_id>.sls`): Per-node configuration

Sources: [pillar/top.sls:1-332](), [setup/so-functions:809-828](), [setup/so-variables:79-193]()

### Pillar Top File

The `pillar/top.sls` defines which pillar data is available to which minions:

```mermaid
graph TD
    subgraph "pillar/top.sls Mapping"
        PillarTop["pillar/top.sls"]
        
        PillarTop --> AllPillars["'*':<br/>All Minions"]
        PillarTop --> ManagerPillars["'*_manager':<br/>Manager Nodes"]
        PillarTop --> SensorPillars["'*_sensor':<br/>Sensor Nodes"]
    end
    
    subgraph "Pillar Assignment"
        AllPillars --> GlobalPillars["- global.soc_global<br/>- docker.soc_docker<br/>- telegraf.soc_telegraf"]
        ManagerPillars --> MgrPillars["- secrets<br/>- elasticsearch.auth<br/>- manager.soc_manager"]
        SensorPillars --> SenPillars["- zeek.soc_zeek<br/>- suricata.soc_suricata<br/>- pcap.soc_pcap"]
    end
```

Key pillar assignments:

| Node Type | Key Pillars | Purpose |
|-----------|-------------|---------|
| All nodes | `global.soc_global`, `docker.soc_docker` | Grid-wide settings, Docker configuration |
| Manager nodes | `secrets`, `elasticsearch.auth`, `kibana.secrets` | Sensitive data, authentication credentials |
| Sensor nodes | `zeek.soc_zeek`, `suricata.soc_suricata` | NSM tool configuration |

Pillar data includes sensitive information (passwords, keys) and is only distributed to authorized minions.

Sources: [pillar/top.sls:1-332](), [setup/so-functions:702-828]()

### Pillar Creation During Setup

During initial setup, the `so-setup` script creates initial pillar files for the manager node:

```mermaid
sequenceDiagram
    participant Setup as so-setup
    participant Functions as so-functions
    participant Pillars as Pillar Files
    
    Setup->>Functions: generate_passwords()
    Functions->>Functions: Generate random secrets
    
    Setup->>Functions: create_manager_pillars()
    Functions->>Pillars: elasticsearch_pillar()
    Functions->>Pillars: manager_pillar()
    Functions->>Pillars: create_global()
    Functions->>Pillars: secrets_pillar()
    Functions->>Pillars: soc_pillar()
    Functions->>Pillars: kratos_pillar()
    Functions->>Pillars: hydra_pillar()
    
    Note over Pillars: Pillars created in<br/>/opt/so/saltstack/local/pillar
```

The setup process creates pillars for:

- **Global settings**: Airgap mode, proxy settings, NTP servers
- **Secrets**: Random passwords and keys for services
- **Service configuration**: Elasticsearch, Kibana, Logstash, etc.
- **Node data**: IP addresses, interface names, core counts

Sources: [setup/so-functions:809-828](), [setup/so-functions:1009-1390](), [setup/so-setup:702-734]()

### Configuration Merging with Jinja

Salt states use Jinja templates to merge pillar data with defaults and generate final configuration files:

```mermaid
graph LR
    subgraph "Configuration Merge Process"
        MapJinja["map.jinja<br/>Merge Logic"]
        Defaults["defaults.yaml"]
        Pillars["Pillar Data"]
        
        Defaults --> MapJinja
        Pillars --> MapJinja
        
        MapJinja --> MergedConfig["Merged<br/>Configuration"]
        
        MergedConfig --> StateTemplate["State Template<br/>.sls File"]
        StateTemplate --> ServiceConfig["Service Config<br/>File"]
    end
```

Example from `salt/elasticsearch/map.jinja`:

The map.jinja file loads defaults, merges with pillars, and provides the final configuration to states. This pattern is used across all services to enable customization without modifying base states.

Sources: [salt/salt/map.jinja:1-39](), [salt/allowed_states.map.jinja:1-162]()

## Salt Master

The Salt Master runs on manager nodes (manager, standalone, eval, managersearch, import) and orchestrates configuration across all minions in the grid.

### Master Configuration

```mermaid
graph TB
    subgraph "Salt Master Configuration Files"
        MasterConfig["/etc/salt/master"]
        MasterD["/etc/salt/master.d/*.conf"]
        EnginesConf["/etc/salt/master.d/engines.conf"]
    end
    
    subgraph "File Server Configuration"
        FileRoots["file_roots:<br/>- /opt/so/saltstack/local/salt<br/>- /opt/so/saltstack/default/salt"]
    end
    
    subgraph "Pillar Server Configuration"
        PillarRoots["pillar_roots:<br/>- /opt/so/saltstack/local/pillar<br/>- /opt/so/saltstack/default/pillar"]
    end
    
    subgraph "Peer Configuration"
        Peer["peer:<br/>- x509.sign_remote_certificate"]
    end
    
    MasterConfig --> FileRoots
    MasterConfig --> PillarRoots
    MasterConfig --> Peer
    MasterD --> EnginesConf
```

The Salt Master configuration defines:

| Setting | Value | Purpose |
|---------|-------|---------|
| `file_roots` | `/opt/so/saltstack/local/salt`, `/opt/so/saltstack/default/salt` | State file locations (local overrides default) |
| `pillar_roots` | `/opt/so/saltstack/local/pillar`, `/opt/so/saltstack/default/pillar` | Pillar data locations |
| `peer` | `x509.sign_remote_certificate` | Allow minions to request certificate signing |
| `log_file` | `/opt/so/log/salt/master` | Master log location |

Sources: [files/salt/master/master:1-69]()

## Salt Minion

The Salt Minion runs on all Security Onion nodes (including the manager itself) and executes configuration instructions received from the Salt Master.

### Minion Configuration

```mermaid
graph TB
    subgraph "Minion Configuration Files"
        MinionConfig["/etc/salt/minion"]
        MinionD["/etc/salt/minion.d/*.conf"]
        Grains["/etc/salt/grains"]
    end
    
    subgraph "Key Configuration"
        Master["master: <manager_hostname>"]
        ID["id: <minion_id>"]
        LogLevel["log_level: info"]
        Startup["startup_states: highstate"]
    end
    
    subgraph "Service Unit"
        SystemdUnit["/lib/systemd/system/<br/>salt-minion.service"]
        StartDelay["ExecStartPre:<br/>Wait for network interface"]
    end
    
    MinionConfig --> Master
    MinionConfig --> ID
    MinionConfig --> LogLevel
    MinionConfig --> Startup
    
    SystemdUnit --> StartDelay
```

The Salt Minion is configured via:

| File | Purpose |
|------|---------|
| `/etc/salt/minion` | Main minion configuration (master, ID, logging) |
| `/etc/salt/minion.d/*.conf` | Additional configuration (mine functions, signing policies) |
| `/etc/salt/grains` | Node-specific grain data (role, sosmodel) |
| systemd unit file | Service startup configuration with network dependency |

During setup, the minion configuration is created by the `configure_minion()` function:

```mermaid
sequenceDiagram
    participant Setup as so-setup
    participant ConfigMinion as configure_minion()
    participant Files as Config Files
    
    Setup->>ConfigMinion: configure_minion(minion_type)
    ConfigMinion->>Files: Create /etc/salt/grains
    Note over Files: role: so-<minion_type>
    
    ConfigMinion->>Files: Create /etc/salt/minion
    Note over Files: id: <MINION_ID><br/>master: <hostname or manager>
    
    alt Manager Node
        ConfigMinion->>Files: Add signing_policies.conf
        ConfigMinion->>Files: Add MySQL connection config
    end
    
    ConfigMinion->>Files: Add log settings
    ConfigMinion->>Files: Add x509_v2 feature flag
```

Key minion settings:

| Setting | Purpose | Value |
|---------|---------|-------|
| `id` | Unique minion identifier | `<hostname>_<role>` (e.g., `manager_manager`) |
| `master` | Salt Master hostname | Manager hostname (or self for manager nodes) |
| `log_file` | Minion log location | `/opt/so/log/salt/minion` |
| `startup_states` | Run highstate on boot | `highstate` (enabled post-setup) |
| `features.x509_v2` | Enable new x509 module | `true` |

Sources: [setup/so-functions:499-545](), [salt/salt/minion/init.sls:1-108](), [salt/salt/service/salt-minion.service.jinja:1-19]()

### Mine Functions

The Salt Mine allows minions to publish data that other minions or the master can query. Security Onion uses the mine to share IP addresses and certificate information:

```mermaid
graph LR
    subgraph "Mine Configuration"
        MineConf["/etc/salt/minion.d/<br/>mine_functions.conf"]
        
        MineConf --> Interval["mine_interval: 25"]
        MineConf --> Functions["mine_functions:"]
        
        Functions --> NetworkIP["network.ip_addrs:<br/>interface: <mainint>"]
    end
    
    subgraph "Mine Data Usage"
        MineData["Published Mine Data"]
        
        MineData --> IPDiscovery["Node IP Discovery"]
        MineData --> FirewallRules["Firewall Rule Generation"]
        MineData --> ESCluster["Elasticsearch Cluster Formation"]
    end
```

The mine configuration publishes:

| Function | Purpose | Configuration |
|----------|---------|---------------|
| `network.ip_addrs` | Publish node's management IP | Filtered to main interface (e.g., `ens192`, `br0`) |
| `mine_interval` | How often to update mine data | 25 seconds |

Mine data is used by:
- Firewall states to allow communication between nodes
- Elasticsearch states to configure cluster discovery
- Other services needing to discover node IPs

Sources: [salt/salt/mine_functions.sls:1-32](), [setup/so-functions:499-545]()

## Salt Engines

Salt engines are long-running processes that execute on the Salt Master to monitor system state and automate responses to changes.

### checkmine Engine

The `checkmine` engine validates Salt mine data integrity and ensures consistent node discovery:

```mermaid
flowchart TD
    Engine["checkmine Engine<br/>/etc/salt/engines/checkmine.py"]
    
    Engine --> Check1["Check Alive Minions<br/>salt-run manage.alived"]
    Check1 --> Check2["Validate Mine File<br/>/var/cache/salt/master/minions/.../mine.p"]
    Check2 --> Check3["Check CA Certificate<br/>Manager Nodes Only"]
    Check3 --> Check4["Validate IP Addresses<br/>Match Interface"]
    Check4 --> Sleep["Sleep 60 seconds"]
    Sleep --> Check1
    
    Check2 -.File Corrupt.-> Action1["Mine Flush<br/>salt '<minion>' mine.flush"]
    Check3 -.Invalid Cert.-> Action2["Delete Mine Function<br/>salt '<minion>' mine.delete"]
    Check4 -.IP Mismatch.-> Action3["Update Mine<br/>salt '<minion>' mine.update"]
```

The engine performs these validations on a 60-second interval:

| Check | Purpose | Action on Failure |
|-------|---------|-------------------|
| Alive minions | Identify responsive nodes | Skip validation for offline nodes |
| Mine file size | Detect corrupted mine data | Flush mine data |
| CA certificate | Validate manager's CA cert in mine | Delete invalid mine function |
| IP addresses | Ensure mine IP matches interface | Update mine data |

The checkmine engine prevents issues with:
- Stale mine data causing service discovery failures
- Invalid certificates blocking PKI operations
- IP address mismatches breaking firewall rules

Sources: [salt/salt/engines/master/checkmine.py:1-90](), [salt/salt/files/engines.conf:4-7]()

### pillarWatch Engine

The `pillarWatch` engine detects pillar changes and triggers automated responses:

```mermaid
flowchart TD
    Engine["pillarWatch Engine<br/>/etc/salt/engines/pillarWatch.py"]
    
    Engine --> Load["Load Previous Values<br/>/opt/so/conf/pillarWatch/saved_vals.db"]
    Load --> GetPillars["Get Current Pillar Values<br/>salt-call pillar.items"]
    GetPillars --> Compare["Compare Previous vs Current"]
    Compare --> Detect["Detect Changed Pillars"]
    Detect --> Execute["Execute Configured Actions"]
    Execute --> Save["Save Current Values"]
    Save --> Sleep["Sleep 30 seconds"]
    Sleep --> Load
    
    subgraph "Example Actions"
        Detect -.global.pipeline changed.-> KafkaSetup["Run Kafka Setup<br/>salt-call state.apply kafka"]
        Detect -.idstools.config.ruleset changed.-> RuleUpdate["Run so-rule-update"]
    end
```

Monitored pillars and their actions:

| Pillar | Action on Change | Purpose |
|--------|------------------|---------|
| `global.pipeline` | Run kafka setup if switching to Kafka | Reconfigure data pipeline |
| `kafka.controllers` | Reconfigure Kafka cluster | Update Kafka cluster topology |
| `kafka.reset` | Reset Kafka topic | Clear Kafka data |
| `idstools.config.ruleset` | Update IDS rules | Change active rule set |
| `idstools.config.oinkcode` | Update IDS rules | Apply Oinkcode for rules |

The engine enables reactive configuration where pillar changes automatically trigger necessary state applications without requiring manual intervention.

Sources: [salt/salt/engines/master/pillarWatch.py:1-153](), [salt/salt/files/engines.conf:8-94]()

## Salt Version Management

Security Onion pins Salt to a specific version across all nodes to ensure compatibility and prevent breaking changes from automatic upgrades.

### Version Pinning and Upgrades

```mermaid
flowchart TD
    subgraph "Version Check Process"
        Highstate["Highstate Run"]
        Highstate --> CheckVersion["Compare Installed vs Target<br/>INSTALLEDSALTVERSION vs SALTVERSION"]
        
        CheckVersion -->|Match| HoldPackages["Hold Salt Packages<br/>pkg.held"]
        CheckVersion -->|Mismatch| UnholdPackages["Unhold Packages<br/>pkg.unheld"]
        
        UnholdPackages --> RunBootstrap["Run bootstrap-salt.sh<br/>Install Target Version"]
        RunBootstrap --> StartMinion["Restart Minion<br/>30 Second Delay"]
        StartMinion --> NextHighstate["Next Highstate<br/>Re-check Version"]
        NextHighstate --> HoldPackages
    end
```

Version management process:

1. **Target version** defined in `salt/minion.defaults.yaml`:
   ```yaml
   salt:
     minion:
       version: 3007.1
   ```

2. **Version check** in `top.sls` gates state application:
   - Minions with wrong version only apply `salt.minion-state-apply-test` and `salt.minion` states
   - After upgrade completes, full states are applied on next highstate

3. **Package holding** prevents accidental upgrades:
   ```yaml
   hold_salt-minion_package:
     pkg.held:
       - name: salt-minion
       - version: 3007.1-0.*
   ```

Salt packages managed by version:

| OS Family | Packages | Upgrade Command |
|-----------|----------|-----------------|
| RedHat/Oracle | `salt`, `salt-master`, `salt-minion`, `salt-cloud` | `bootstrap-salt.sh -X -r -F stable <version>` |
| Debian/Ubuntu | `salt-common`, `salt-master`, `salt-minion`, `salt-cloud` | `bootstrap-salt.sh -X -F stable <version>` |

Sources: [salt/salt/map.jinja:16-38](), [salt/salt/minion/init.sls:24-62](), [salt/top.sls:31-34]()

## Update Process Integration

Salt orchestrates system updates through the `soup` utility, which coordinates updates across the entire grid. See [Update Process (soup)](#2.3) for detailed information.

### Update Workflow with Salt

```mermaid
sequenceDiagram
    participant User
    participant Soup as soup<br/>/usr/sbin/soup
    participant Salt as Salt Master
    participant Minions as Grid Minions
    participant States as Salt States
    
    User->>Soup: soup
    Soup->>Soup: Clone latest code to /tmp/sogh
    Soup->>Soup: Backup pillars/states
    Soup->>Salt: Apply common.soup_scripts
    Note over Salt: Update soup, so-common,<br/>so-image-common in place
    
    Soup->>Soup: Run preupgrade_changes()
    Note over Soup: Migrate pillars/configs<br/>for version-specific changes
    
    Soup->>Soup: copy_new_files()
    Note over Soup: Rsync new states/pillars<br/>to /opt/so/saltstack/default
    
    Soup->>Salt: salt '*' state.apply patch.os
    Note over Minions: Update OS packages
    
    Soup->>Soup: Update Docker containers
    Soup->>Salt: salt-call state.highstate
    Note over Minions: Apply all states with new code
    
    Soup->>Soup: Run postupgrade_changes()
    Note over Soup: Post-upgrade migrations<br/>(e.g., index rollovers)
```

Key integration points between Salt and soup:

| Phase | Salt Usage | Purpose |
|-------|------------|---------|
| Pre-upgrade | `state.apply common.soup_scripts` | Update soup script itself |
| OS updates | `salt '*' -b 5 state.apply patch.os` | Update packages on all nodes |
| State sync | Copy to `/opt/so/saltstack/default` | Deploy new Salt states |
| Configuration | `salt-call state.highstate` | Apply new configurations |

Sources: [salt/manager/tools/sbin/soup:1-20](), [salt/common/soup_scripts.sls:1-141]()

## Service Orchestration

Salt manages the entire service lifecycle across Security Onion:

```mermaid
graph TB
    subgraph "Service Management via Salt"
        States["Salt States"]
        
        States --> CommonState["common state<br/>System preparation"]
        States --> DockerState["docker state<br/>Container engine"]
        States --> ServiceStates["Service states<br/>elasticsearch, kibana, etc."]
        
        CommonState --> Directories["Create /opt/so directories"]
        CommonState --> SocoreUser["Create socore user"]
        CommonState --> BasePackages["Install base packages"]
        
        DockerState --> DockerConfig["Configure Docker daemon"]
        DockerState --> DockerService["Start Docker service"]
        
        ServiceStates --> ServiceConfig["Generate service configs<br/>from pillars/templates"]
        ServiceStates --> Containers["Start Docker containers"]
        ServiceStates --> ServiceWatch["Monitor service health"]
    end
```

Each service state follows this pattern:

1. **Initialize**: Create directories, set permissions
2. **Configure**: Generate config files from Jinja templates using pillar data
3. **Deploy**: Start Docker containers or systemd services
4. **Watch**: Monitor for configuration changes and restart as needed

Example service state execution for Elasticsearch:

```mermaid
sequenceDiagram
    participant Salt
    participant ESState as elasticsearch state
    participant Docker
    participant ES as Elasticsearch Container
    
    Salt->>ESState: Apply elasticsearch state
    ESState->>ESState: Create /opt/so/conf/elasticsearch
    ESState->>ESState: Render elasticsearch.yml from template
    ESState->>ESState: Create /opt/so/state/es*.txt markers
    ESState->>Docker: docker run so-elasticsearch
    Docker->>ES: Start container
    ES->>ES: Load config from /opt/so/conf/elasticsearch
    ESState->>Salt: Report state success
```

Sources: [salt/top.sls:45-88](), [setup/so-setup:768-829]()

## Salt Service Management

The Salt minion and master services are managed via systemd:

```mermaid
flowchart TD
    subgraph "Salt Service Management"
        config["Configuration Changes"] --> reload["Systemd Reload"]
        reload --> restart["Service Restart"]
        restart --> verify["Verify Running"]
    end
    
    subgraph "Service Dependencies"
        network["Network Target"] --> saltMinion["Salt Minion"]
        saltMaster["Salt Master"] --> saltMinion
    end
```

Key service management aspects:

- The Salt master service is configured to run on manager nodes
- The Salt minion service runs on all nodes
- Services are managed via systemd
- Configuration changes trigger service restarts
- The minion service is configured with a delay to ensure proper startup

Sources: [salt/salt/service/salt-minion.service.jinja:1-16](), [salt/systemd/reload.sls:1-3](), [salt/salt/master.sls:37-45](), [salt/salt/minion.sls:100-113]()

## Troubleshooting

Common issues with Salt configuration include:

| Issue | Possible Cause | Resolution |
|-------|---------------|------------|
| Minion not connecting to master | Network issues or incorrect configuration | Check firewall rules, verify master configuration |
| Salt state failures | Dependency issues or configuration errors | Check Salt logs, verify state definitions |
| Mine data inconsistency | Corrupted mine data | The checkmine engine will automatically fix most issues |
| Pillar changes not applied | PillarWatch engine not detecting changes | Verify pillar files and engine configuration |

For persistent issues, consult the Salt logs in `/var/log/salt/` on the affected node.

Sources: [salt/salt/engines/master/checkmine.py:12-90](), [salt/salt/engines/master/pillarWatch.py:70-147]()

---

# Page: Salt Master and Minion Setup

# Salt Master and Minion Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [files/salt/master/master](files/salt/master/master)
- [files/salt/master/salt-master.service](files/salt/master/salt-master.service)
- [pillar/top.sls](pillar/top.sls)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/libvirt/bridge.sls](salt/libvirt/bridge.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/salt/map.jinja](salt/salt/map.jinja)
- [salt/salt/mine_functions.sls](salt/salt/mine_functions.sls)
- [salt/salt/minion/init.sls](salt/salt/minion/init.sls)
- [salt/salt/minion/service_file.sls](salt/salt/minion/service_file.sls)
- [salt/salt/service/salt-minion.service.jinja](salt/salt/service/salt-minion.service.jinja)
- [salt/systemd/reload.sls](salt/systemd/reload.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



## Purpose and Scope

This document details the Salt Master and Minion installation, configuration, and service management in Security Onion. It covers how the Salt master is deployed on manager nodes, how minions are configured across all node types, service startup dependencies, mine functions for node discovery, and key acceptance workflows.

For information about Salt states and pillar data organization, see [Salt States and Pillars](#3.2). For common states applied across all nodes, see [Common States and System Setup](#3.3).

## Salt Architecture Overview

Security Onion uses SaltStack as its configuration management and orchestration system. Manager nodes (`so-manager`, `so-managersearch`, `so-managerhype`, `so-eval`, `so-standalone`, `so-import`) run both salt-master and salt-minion services, while other node types run only salt-minion.

```mermaid
graph TB
    subgraph "Manager Node"
        Master["salt-master<br/>Port 4505-4506"]
        MinionM["salt-minion"]
        Master -->|"Controls"| MinionM
    end
    
    subgraph "Sensor Node"
        MinionS["salt-minion"]
    end
    
    subgraph "Search Node"
        MinionSN["salt-minion"]
    end
    
    subgraph "Heavy Node"
        MinionH["salt-minion"]
    end
    
    subgraph "Fleet Node"
        MinionF["salt-minion"]
    end
    
    subgraph "IDH Node"
        MinionI["salt-minion"]
    end
    
    Master -->|"Orchestrates"| MinionS
    Master -->|"Orchestrates"| MinionSN
    Master -->|"Orchestrates"| MinionH
    Master -->|"Orchestrates"| MinionF
    Master -->|"Orchestrates"| MinionI
    
    Master -.->|"File Roots"| FileRoots["/opt/so/saltstack/local/salt<br/>/opt/so/saltstack/default/salt"]
    Master -.->|"Pillar Roots"| PillarRoots["/opt/so/saltstack/local/pillar<br/>/opt/so/saltstack/default/pillar"]
```

**Sources:** [files/salt/master/master:40-62](), [salt/top.sls:10-304]()

## Salt Master Installation

The Salt master is installed during initial setup on manager-type nodes. The installation process follows this sequence:

```mermaid
sequenceDiagram
    participant Setup as so-setup
    participant Repo as securityonion_repo
    participant Install as saltify
    participant Config as configure_minion
    participant Service as salt-master service
    
    Setup->>Repo: Configure package repository
    Setup->>Install: Install salt-master, salt-minion packages
    Setup->>Config: Write /etc/salt/master config
    Config->>Config: Copy master config template
    Config->>Config: Set file_roots and pillar_roots
    Setup->>Service: Start salt-master service
    Service->>Service: Listen on ports 4505-4506
```

The master configuration is templated from [files/salt/master/master:1-69]() and includes:

| Configuration Item | Value | Purpose |
|-------------------|-------|---------|
| `file_roots.base` | `/opt/so/saltstack/local/salt`<br>`/opt/so/saltstack/default/salt` | State file locations (local overrides default) |
| `pillar_roots.base` | `/opt/so/saltstack/local/pillar`<br>`/opt/so/saltstack/default/pillar` | Pillar data locations |
| `log_file` | `/opt/so/log/salt/master` | Master log location |
| `log_level` | `info` | Logging verbosity |
| `peer` | `x509.sign_remote_certificate` | Allow minions to request certificate signing |

The setup function `copy_salt_master_config()` handles this configuration:

**Sources:** [setup/so-functions:787-800](), [files/salt/master/master:1-69]()

## Salt Minion Configuration

All nodes in the Security Onion grid run salt-minion. The minion configuration varies by node type and is established during initial setup via the `configure_minion()` function.

### Minion Configuration by Node Type

```mermaid
graph LR
    subgraph "Manager Types"
        M1["so-manager<br/>so-managersearch<br/>so-managerhype<br/>so-eval<br/>so-standalone<br/>so-import"]
    end
    
    subgraph "Grid Member Types"
        M2["so-sensor<br/>so-heavynode<br/>so-searchnode<br/>so-fleet<br/>so-receiver<br/>so-idh<br/>so-hypervisor<br/>so-desktop"]
    end
    
    M1 -->|"master: hostname"| LocalMaster["Points to self"]
    M1 -->|"Includes"| SignPolicy["signing_policies.conf"]
    M1 -->|"Includes"| MySQL["MySQL credentials"]
    
    M2 -->|"master: MSRV"| RemoteMaster["Points to manager"]
```

The minion configuration file `/etc/salt/minion` contains:

```
id: 'MINION_ID'
master: 'HOSTNAME_OR_MSRV'
use_superseded:
  - module.run
features:
  x509_v2: true
log_level: info
log_level_logfile: info
log_file: /opt/so/log/salt/minion
```

Additional configuration is stored in `/etc/salt/minion.d/`:
- `mine_functions.conf` - Configures Salt mine for IP discovery
- `signing_policies.conf` - Certificate signing policies (manager nodes only)

The grains file `/etc/salt/grains` contains:
```
role: so-{nodetype}
```

**Sources:** [setup/so-functions:499-545](), [salt/salt/mine_functions.sls:13-21]()

## Service Startup Dependencies

The salt-minion service must wait for the network interface to be available before starting. This is critical because the mine function needs to collect the node's IP address.

### Service Unit File with Network Wait

The salt-minion systemd unit file includes a pre-start script that waits for an IP address:

```mermaid
sequenceDiagram
    participant Systemd
    participant PreStart as ExecStartPre Script
    participant Interface as Network Interface
    participant Minion as salt-minion
    
    Systemd->>PreStart: Execute pre-start script
    PreStart->>Interface: Check for IPv4 address
    alt No IP assigned yet
        Interface-->>PreStart: No address
        PreStart->>PreStart: Sleep 1 second
        PreStart->>Interface: Check again
    else IP assigned
        Interface-->>PreStart: Address found
        PreStart-->>Systemd: Pre-start complete
        Systemd->>Minion: Start salt-minion process
    end
```

The actual pre-start command from the service file:

```
ExecStartPre=/bin/bash -c 'until /sbin/ip -4 addr show dev {{ interface }} | grep -q "inet "; do sleep 1; done'
```

The `{{ interface }}` variable is determined by the node's role:
- For `so-hypervisor` and `so-managerhype` nodes: `br0` (bridge interface)
- For all other nodes: Value from `pillar.host.mainint`

This ensures the mine function can successfully collect the node's IP address immediately when the minion starts.

**Sources:** [salt/salt/service/salt-minion.service.jinja:1-19](), [salt/salt/map.jinja:6-14](), [salt/salt/minion/service_file.sls:1-27]()

### Hypervisor Bridge Setup

For hypervisor nodes, an additional dependency exists. The management interface must be moved to the `br0` bridge before the minion can start with the correct interface configuration:

```mermaid
sequenceDiagram
    participant Setup as libvirt.bridge state
    participant NMCli as NetworkManager
    participant Bridge as br0 interface
    participant Minion as salt-minion
    
    Setup->>NMCli: nmcli con down original_interface
    Setup->>Setup: Wait for br0 to get IP (up to 90s)
    Setup->>Bridge: Verify IP assigned
    Bridge-->>Setup: IP confirmed
    Setup->>Minion: Update service file with br0
    Setup->>Minion: Restart salt-minion
    Note over Minion: Now mines IP from br0
```

**Sources:** [salt/libvirt/bridge.sls:1-45]()

## Mine Functions

Salt mine allows minions to publish data that other minions and the master can query. Security Onion uses this for IP address discovery.

### Mine Configuration

The mine configuration is managed in `/etc/salt/minion.d/mine_functions.conf`:

```yaml
mine_interval: 25
mine_functions:
  network.ip_addrs:
    - interface: {{ interface }}
```

This configuration:
- Refreshes mine data every 25 seconds
- Publishes the IPv4 address of the specified interface
- Uses the same interface variable as the service startup dependency

### IP Discovery Workflow

```mermaid
graph TB
    Minion1["Minion: sensor1<br/>IP: 10.0.0.5"]
    Minion2["Minion: search1<br/>IP: 10.0.0.6"]
    Master["Salt Master"]
    PillarData["Pillar: node_data.ips"]
    
    Minion1 -->|"Publish IP every 25s"| Master
    Minion2 -->|"Publish IP every 25s"| Master
    Master -->|"Query mine data"| PillarData
    PillarData -.->|"Used by"| States["States needing<br/>minion IPs"]
    
    style PillarData fill:#f9f9f9
```

States and pillars can query mine data using:
```jinja
{% set minion_ips = salt['mine.get']('*', 'network.ip_addrs') %}
```

This is heavily used in:
- Firewall rules (allowing connections between specific nodes)
- Elasticsearch cluster configuration (discovering data nodes)
- Kafka broker discovery
- Fleet server URL configuration

**Sources:** [salt/salt/mine_functions.sls:1-32]()

## Key Management and Acceptance

When a minion first starts, it generates a key pair and sends the public key to the master for acceptance.

### Key Acceptance Workflow During Setup

```mermaid
sequenceDiagram
    participant Setup as so-setup
    participant Minion as salt-minion
    participant Master as salt-master
    
    Setup->>Master: salt-key -yd MINION_ID (delete old key)
    Setup->>Setup: sleep 2 (avoid RSA format errors)
    Setup->>Master: salt-call state.show_top (verify connectivity)
    Setup->>Setup: sleep 2
    Setup->>Master: salt-key -ya MINION_ID (accept key)
    Setup->>Master: salt-call saltutil.sync_all
    Note over Master: Minion can now receive commands
    Setup->>Master: Apply initial states
```

For manager nodes during initial setup:

```bash
salt-key -yd $MINION_ID      # Delete any existing key
salt-call state.show_top      # Verify master is accessible
salt-key -ya $MINION_ID       # Accept the key (-a = accept, -y = yes to prompt)
salt-call saltutil.sync_all   # Sync custom modules/states
```

The `check_salt_master_status()` function ensures the master is ready before proceeding:

**Sources:** [setup/so-setup:756-778](), [salt/common/tools/sbin/so-common:145-163]()

### Key Verification

The master checks for key access after critical operations like starting/restarting:

```bash
check_salt_master_status || fail "Can't access salt master or it is not ready"
```

This function attempts `salt-call state.show_top` up to 10 times with delays, waiting approximately 5.5 minutes before giving up.

**Sources:** [salt/common/tools/sbin/so-common:145-163](), [salt/manager/tools/sbin/soup:262-266]()

## State Targeting with top.sls

The `/opt/so/saltstack/default/salt/top.sls` file determines which Salt states are applied to which nodes based on grain matching.

### Top File Structure

```mermaid
graph TB
    TopFile["salt/top.sls"]
    
    TopFile --> AllNodes["Match: '*'<br/>All nodes"]
    TopFile --> SaltUpgrade["Match: 'not G@saltversion:X.X.X'<br/>Nodes needing upgrade"]
    TopFile --> Managers["Match: '*_manager or *_eval...'<br/>Manager-type nodes"]
    TopFile --> Sensors["Match: '*_sensor'<br/>Sensor nodes"]
    TopFile --> Other["Match: '*_searchnode, *_heavynode...'<br/>Other node types"]
    
    AllNodes --> CommonStates["- cron.running<br/>- repo.client<br/>- ntp<br/>- schedule<br/>- logrotate"]
    
    SaltUpgrade --> UpgradeStates["- salt.minion-state-apply-test<br/>- salt.minion"]
    
    Managers --> MgrStates["- salt.master<br/>- registry<br/>- manager<br/>- elasticsearch<br/>- kibana<br/>..."]
    
    Sensors --> SensorStates["- sensor<br/>- pcap<br/>- suricata<br/>- zeek<br/>- strelka<br/>..."]
```

### Compound Matchers

The top file uses compound matching syntax to target nodes precisely:

| Matcher Pattern | Example | Meaning |
|----------------|---------|---------|
| `*_manager` | `so-manager_eval` | Grain role ends with `_manager` |
| `G@saltversion:3006.9` | Grain match | Salt version equals 3006.9 |
| `I@node_data:False` | Pillar match | Pillar `node_data` is False |
| `or`, `and`, `not` | Logical operators | Combine conditions |

Example compound matcher from the top file:

```yaml
'( *_manager* or *_eval or *_import or *_standalone ) and G@saltversion:3006.9 and not I@node_data:False':
  - match: compound
  - salt.minion
  - ca
  - patch.os.schedule
  ...
```

This matches nodes that are:
1. Manager-type nodes (manager, eval, import, or standalone), AND
2. Running Salt version 3006.9, AND  
3. Have pillar `node_data` that is NOT False

**Sources:** [salt/top.sls:1-304](), [salt/allowed_states.map.jinja:1-162]()

### Version-Conditional State Application

States are only applied when the minion is running the correct Salt version:

```yaml
'*':
  - cron.running
  - repo.client
  - ntp
  
'not G@saltversion:{{saltversion}}':
  - match: compound
  - salt.minion-state-apply-test
  - salt.minion

'G@saltversion:{{saltversion}}':
  - match: compound
  - ca
  - common
  - docker
  ...
```

This prevents configuration drift during Salt version upgrades by only applying full states after the upgrade completes.

**Sources:** [salt/top.sls:17-48]()

## Pillar Targeting with pillar/top.sls

The pillar top file follows a similar structure but focuses on configuration data distribution:

```mermaid
graph TB
    PillarTop["pillar/top.sls"]
    
    PillarTop --> AllPillars["Match: '*'<br/>All nodes"]
    PillarTop --> MgrPillars["Match: '*_manager or *_managersearch...'"]
    PillarTop --> SensorPillars["Match: '*_sensor'"]
    PillarTop --> NodeSpecific["Match: grains.id<br/>Node-specific"]
    
    AllPillars --> GlobalData["- ca<br/>- global.soc_global<br/>- docker.soc_docker<br/>- telegraf.soc_telegraf"]
    
    MgrPillars --> MgrData["- secrets<br/>- elasticsearch.auth<br/>- kibana.secrets<br/>- manager.soc_manager<br/>- soc.soc_soc"]
    
    NodeSpecific --> MinionPillar["- minions.{{ grains.id }}<br/>- minions.adv_{{ grains.id }}"]
```

### Per-Minion Pillar Files

Each node gets its own pillar file:
- `/opt/so/saltstack/local/pillar/minions/MINION_ID.sls` - Node-specific configuration
- `/opt/so/saltstack/local/pillar/minions/adv_MINION_ID.sls` - Advanced overrides

These files are created during setup by the `so-minion` script and contain node-specific data like:
- Node type (`node_type`)
- Network interface (`host.mainint`)
- IP address (`host.ip`)
- CPU cores allocated (`sensor.config.lbprocs` for sensors)
- Heap sizes (`elasticsearch.heap`, `logstash.heap`)

**Sources:** [pillar/top.sls:1-332]()

## Salt Version Management

Salt version is managed through a defaults file and enforced during minion state application.

### Version Upgrade Process

```mermaid
sequenceDiagram
    participant State as salt.minion state
    participant Check as Version Check
    participant Bootstrap as bootstrap-salt.sh
    participant Service as salt-minion
    
    State->>Check: Compare INSTALLEDSALTVERSION vs SALTVERSION
    alt Versions don't match
        Check->>Bootstrap: Execute upgrade command
        Bootstrap->>Bootstrap: Install new Salt packages
        Bootstrap-->>State: Upgrade complete
        State->>Service: Schedule restart (sleep 30)
        Note over Service: Minion restarts after state run
    else Versions match
        Check->>State: Hold packages at current version
        State->>Service: Ensure service running
    end
```

The version comparison logic:

```jinja
{% from 'salt/map.jinja' import SALTVERSION %}
{% from 'salt/map.jinja' import INSTALLEDSALTVERSION %}

{% if INSTALLEDSALTVERSION|string != SALTVERSION|string %}
  # Perform upgrade
{% else %}
  # Hold packages
{% endif %}
```

The upgrade command for RPM-based systems:

```bash
yum clean all ; /usr/sbin/bootstrap-salt.sh -X -r -F stable 3006.9
```

After upgrade, the minion service is restarted asynchronously to avoid disrupting the current state run:

```yaml
start_minion_post_upgrade:
  cmd.run:
    - name: |
        exec 0>&- # close stdin
        exec 1>&- # close stdout  
        exec 2>&- # close stderr
        nohup /bin/sh -c 'sleep 30; systemctl start salt-minion' &
```

**Sources:** [salt/salt/minion/init.sls:1-107](), [salt/salt/map.jinja:1-39]()

### Package Holds

When the correct version is installed, packages are held to prevent accidental upgrades:

```yaml
hold_salt-minion_package:
  pkg.held:
    - name: salt-minion
    - version: 3006.9-0.*
```

This applies to all Salt packages: `salt-common`, `salt-master`, `salt-minion`, `salt-cloud` (on applicable systems).

**Sources:** [salt/salt/minion/init.sls:64-75](), [salt/salt/map.jinja:22-28]()

## Soup Update Process

The `soup` update utility handles updates to Salt configuration and code while the system is running.

### Soup Update Scripts

During soup execution, several Salt-related scripts are updated:

```mermaid
graph LR
    UpdateDir["/tmp/sogh/securityonion<br/>(or /tmp/soagupdate)"]
    
    UpdateDir -->|"Copy"| SoupScripts["soup scripts to<br/>/opt/so/saltstack/default"]
    UpdateDir -->|"Copy"| LiveScripts["soup scripts to<br/>/usr/sbin/"]
    
    SoupScripts --> SaltDir["salt/common/tools/sbin/<br/>- so-common<br/>- so-image-common"]
    SoupScripts --> MgrDir["salt/manager/tools/sbin/<br/>- soup<br/>- so-firewall<br/>- bootstrap-salt.sh"]
    
    LiveScripts --> Executables["/usr/sbin/<br/>- so-common<br/>- so-image-common<br/>- soup<br/>- so-firewall<br/>- bootstrap-salt.sh"]
```

This two-step copy ensures:
1. Salt file server has updated scripts for state runs
2. Currently executing soup has latest versions of helper scripts

The soup script updates itself by sourcing the updated `so-common` and `so-image-common` files:

```bash
. /usr/sbin/so-common
. /usr/sbin/so-image-common
```

**Sources:** [salt/common/soup_scripts.sls:1-144](), [salt/manager/tools/sbin/soup:9-10]()

### Salt Minion Restart During Soup

When soup updates the Salt minion package, it must carefully restart the service without disrupting the update:

```bash
stop_salt_minion() {
  salt-call service.stop salt-minion
}

systemctl_func "start" "salt-minion"
```

The restart is deferred until after critical configuration changes are complete.

**Sources:** [salt/manager/tools/sbin/soup:1-1462]()

---

# Page: Salt States and Pillars

# Salt States and Pillars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/top.sls](pillar/top.sls)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



## Purpose and Scope

This document explains Security Onion's configuration management system built on SaltStack. It covers the organization of Salt states, pillar data hierarchy, state orchestration patterns, and how configuration flows from defaults through customization layers to deployed services. For information about the Salt Master and Minion service configuration, see [Salt Master and Minion Setup](#3.1). For details on the common states that establish base system configuration, see [Common States and System Setup](#3.3).

## Salt Architecture Overview

Security Onion uses SaltStack to manage configuration across distributed deployments. Manager nodes run `salt-master`, while all nodes (including managers) run `salt-minion`.

```mermaid
graph TB
    subgraph "Manager Node"
        SaltMaster["salt-master<br/>Process"]
        FileServer["Salt File Server<br/>/opt/so/saltstack"]
        Reactor["Salt Reactor<br/>Event System"]
    end
    
    subgraph "File Structure"
        DefaultDir["/opt/so/saltstack/default/<br/>States & Pillars from Repo"]
        LocalDir["/opt/so/saltstack/local/<br/>Customizations & Overrides"]
    end
    
    subgraph "All Nodes"
        SaltMinion["salt-minion<br/>Process"]
        Grains["Grains<br/>Node Metadata"]
        StateCache["State Cache<br/>/var/cache/salt"]
    end
    
    subgraph "State Files"
        TopSLS["top.sls<br/>State Assignment"]
        StateSLS["service.sls<br/>State Definitions"]
        MapJinja["map.jinja<br/>Config Merging"]
    end
    
    subgraph "Pillar Files"
        PillarTop["top.sls<br/>Pillar Assignment"]
        Defaults["defaults.yaml<br/>Base Config"]
        SocPillar["soc_*.sls<br/>Standard Pillars"]
        AdvPillar["adv_*.sls<br/>Advanced Pillars"]
        MinionPillar["minions/*.sls<br/>Node-Specific"]
    end
    
    SaltMaster --> FileServer
    SaltMaster --> Reactor
    FileServer --> DefaultDir
    FileServer --> LocalDir
    
    DefaultDir --> StateSLS
    DefaultDir --> Defaults
    LocalDir --> SocPillar
    LocalDir --> AdvPillar
    LocalDir --> MinionPillar
    
    SaltMinion --> SaltMaster
    SaltMinion --> Grains
    SaltMinion --> StateCache
    
    TopSLS --> StateSLS
    PillarTop --> SocPillar
    MapJinja --> Defaults
    MapJinja --> SocPillar
    MapJinja --> AdvPillar
```

**Sources**: [salt/top.sls:1-304](), [pillar/top.sls:1-332](), [setup/so-functions:786-800]()

## Top Files and State Assignment

The `top.sls` files determine which states and pillars apply to each node based on grain matching and compound expressions.

### Salt State Top File

The [salt/top.sls]() file uses compound matching to assign states based on:
- Node role (via grains like `*_manager`, `*_sensor`, `*_eval`)
- Salt version matching to prevent version conflicts
- Pillar data conditions (e.g., `I@node_data:False`)

```mermaid
graph LR
    subgraph "Matching Logic"
        GrainMatch["Grain Matching<br/>*_manager, *_sensor, etc."]
        VersionCheck["Salt Version Check<br/>G@saltversion:3009.3"]
        PillarCheck["Pillar Conditions<br/>I@node_data:False"]
        CompoundMatch["Compound Expressions<br/>AND/OR/NOT logic"]
    end
    
    subgraph "Node Types"
        Manager["Manager Nodes"]
        Sensor["Sensor Nodes"]
        Search["Search Nodes"]
        Heavy["Heavy Nodes"]
        Fleet["Fleet Nodes"]
    end
    
    subgraph "Assigned States"
        CommonStates["common<br/>docker<br/>firewall<br/>ca"]
        ManagerStates["salt.master<br/>manager<br/>elasticsearch<br/>kibana"]
        SensorStates["sensor<br/>suricata<br/>zeek<br/>pcap"]
        SearchStates["elasticsearch<br/>logstash<br/>redis"]
    end
    
    GrainMatch --> CompoundMatch
    VersionCheck --> CompoundMatch
    PillarCheck --> CompoundMatch
    
    CompoundMatch --> Manager
    CompoundMatch --> Sensor
    CompoundMatch --> Search
    
    Manager --> CommonStates
    Manager --> ManagerStates
    Sensor --> CommonStates
    Sensor --> SensorStates
    Search --> CommonStates
    Search --> SearchStates
```

**Key Patterns in top.sls**:

| Match Pattern | Example | States Applied |
|---------------|---------|----------------|
| Version mismatch | `not G@saltversion:{{saltversion}}` | `salt.minion` only (upgrades Salt) |
| Manager without data | `*_manager and I@node_data:False` | `salt.master.mine_update_highstate` |
| Eval node | `*_eval and G@saltversion:{{saltversion}}` | Full stack: manager, sensor, elasticsearch, kibana |
| Sensor node | `*_sensor and G@saltversion:{{saltversion}}` | sensor, suricata, zeek, pcap, telegraf |
| Heavy node | `*_heavynode and G@saltversion:{{saltversion}}` | sensor + elasticsearch + logstash |

**Sources**: [salt/top.sls:10-304](), [salt/allowed_states.map.jinja:1-162]()

### Pillar Top File

The [pillar/top.sls]() file assigns pillar data hierarchically:

```mermaid
graph TB
    AllNodes["'*'<br/>All Nodes"]
    NotDesktop["'* and not *_desktop'<br/>Non-Desktop Nodes"]
    ManagerNodes["'*_manager or *_managersearch'<br/>Manager Nodes"]
    
    AllNodes --> GlobalPillars["global.soc_global<br/>docker.soc_docker<br/>telegraf.soc_telegraf"]
    NotDesktop --> FirewallPillars["firewall.soc_firewall<br/>nginx.soc_nginx"]
    ManagerNodes --> ManagerPillars["manager.soc_manager<br/>elasticsearch.soc_elasticsearch<br/>secrets<br/>minions.grains.id"]
    
    AllNodes --> AdvGlobal["global.adv_global<br/>docker.adv_docker<br/>telegraf.adv_telegraf"]
    NotDesktop --> AdvFirewall["firewall.adv_firewall<br/>nginx.adv_nginx"]
    ManagerNodes --> AdvManager["manager.adv_manager<br/>elasticsearch.adv_elasticsearch<br/>minions.adv_grains.id"]
```

**Sources**: [pillar/top.sls:1-332]()

## Pillar Hierarchy and Configuration Merging

Pillar data follows a four-tier hierarchy with each layer overriding the previous:

```mermaid
graph TB
    subgraph "Tier 1: Defaults"
        Defaults["defaults.yaml<br/>Base configuration values<br/>Example: elasticsearch/defaults.yaml"]
    end
    
    subgraph "Tier 2: SOC Metadata"
        SocYaml["soc_*.yaml<br/>UI metadata and descriptions<br/>Example: elasticsearch/soc_elasticsearch.yaml"]
    end
    
    subgraph "Tier 3: Global Configuration"
        GlobalPillar["global/soc_global.sls<br/>System-wide settings<br/>airgap, url, fleet_output"]
        ServicePillar["service/soc_service.sls<br/>Service-specific settings<br/>elasticsearch.config"]
    end
    
    subgraph "Tier 4: Node-Specific"
        MinionPillar["minions/MINION_ID.sls<br/>Per-node customization<br/>ES heap, Zeek workers"]
        AdvPillar["minions/adv_MINION_ID.sls<br/>Advanced overrides"]
    end
    
    subgraph "Merge Process"
        MapJinja["map.jinja<br/>Jinja2 merge logic<br/>YAML + dict merge"]
        MergedConfig["SERVICEMERGED variable<br/>Final configuration"]
    end
    
    Defaults --> MapJinja
    SocYaml --> MapJinja
    GlobalPillar --> MapJinja
    ServicePillar --> MapJinja
    MinionPillar --> MapJinja
    AdvPillar --> MapJinja
    
    MapJinja --> MergedConfig
    
    MergedConfig --> StateFiles["State Files<br/>config.sls, enabled.sls"]
```

**Example Configuration Flow** (Elasticsearch):

1. **Tier 1**: [salt/elasticsearch/defaults.yaml]() defines `version: 8.11.1`, `heap: 1000m`, cluster settings
2. **Tier 2**: [salt/elasticsearch/soc_elasticsearch.yaml]() adds UI descriptions for fields
3. **Tier 3**: `/opt/so/saltstack/local/pillar/elasticsearch/soc_elasticsearch.sls` sets cluster-wide overrides
4. **Tier 4**: `/opt/so/saltstack/local/pillar/minions/manager_eval.sls` sets node-specific heap size

**Sources**: [salt/elasticsearch/defaults.yaml]() (referenced in diagrams), [pillar/top.sls:35-76]()

## Map.jinja Configuration Merging

Each service uses a `map.jinja` file to merge the pillar hierarchy into a single configuration object:

```mermaid
graph LR
    subgraph "Input Sources"
        DefaultsYAML["defaults.yaml<br/>import_yaml"]
        SocMetadata["soc_service.yaml<br/>import_yaml"]
        GlobalPillar["pillar.get('global')"]
        ServicePillar["pillar.get('service')"]
        NodePillar["pillar.get('minions')"]
    end
    
    subgraph "Merge Operations"
        LoadDefaults["load_yaml()<br/>Parse defaults"]
        MergeMetadata["merge()<br/>Add metadata"]
        MergePillar["merge()<br/>Deep dict merge"]
        MergeAdv["merge()<br/>Advanced overrides"]
    end
    
    subgraph "Output"
        MergedVar["SERVICEMERGED<br/>Exported to states"]
    end
    
    DefaultsYAML --> LoadDefaults
    SocMetadata --> MergeMetadata
    GlobalPillar --> MergePillar
    ServicePillar --> MergePillar
    NodePillar --> MergeAdv
    
    LoadDefaults --> MergeMetadata
    MergeMetadata --> MergePillar
    MergePillar --> MergeAdv
    MergeAdv --> MergedVar
```

**Common map.jinja Pattern**:

```jinja2
{% import_yaml 'service/defaults.yaml' as service_defaults %}
{% set service = salt['pillar.get']('service', {}) %}
{% set SERVICEMERGED = salt['slsutil.merge'](service_defaults, service) %}
```

The `slsutil.merge` function performs a recursive dictionary merge where later values override earlier ones.

**Sources**: Pattern observed across multiple state directories

## State Application Flow

States are applied through a controlled flow that ensures dependencies and proper ordering:

```mermaid
sequenceDiagram
    participant User
    participant SaltMinion as salt-minion
    participant SaltMaster as salt-master
    participant TopFile as top.sls
    participant AllowedStates as allowed_states.map.jinja
    participant MapJinja as map.jinja
    participant StateSLS as state.sls
    
    User->>SaltMinion: salt-call state.highstate
    SaltMinion->>SaltMaster: Request pillar data
    SaltMaster->>TopFile: Evaluate pillar top.sls
    SaltMaster-->>SaltMinion: Return merged pillars
    
    SaltMinion->>SaltMaster: Request state assignments
    SaltMaster->>TopFile: Evaluate state top.sls
    SaltMaster-->>SaltMinion: Return state list
    
    SaltMinion->>AllowedStates: Check if state allowed
    alt State allowed
        AllowedStates-->>SaltMinion: True
        SaltMinion->>MapJinja: Merge configuration
        MapJinja-->>SaltMinion: SERVICEMERGED config
        SaltMinion->>StateSLS: Execute state
        StateSLS-->>SaltMinion: State result
    else State not allowed
        AllowedStates-->>SaltMinion: False
        SaltMinion->>StateSLS: Skip state
    end
    
    SaltMinion-->>User: Highstate summary
```

**State Execution Order**:

1. **Pillar Compilation**: Master compiles pillars based on [pillar/top.sls]()
2. **State Assignment**: Master determines states from [salt/top.sls]()
3. **Allowed State Check**: Each state checks [salt/allowed_states.map.jinja:1-162]()
4. **Configuration Merge**: `map.jinja` merges pillar data
5. **State Application**: States execute in dependency order (via `include:` directives)

**Sources**: [salt/top.sls:10-304](), [salt/allowed_states.map.jinja:1-162](), [salt/common/init.sls:1-6]()

## State Organization Patterns

Security Onion states follow a consistent organizational pattern:

```mermaid
graph TB
    subgraph "State Directory: /salt/servicename/"
        InitSLS["init.sls<br/>Entry point, includes enabled/disabled"]
        ConfigSLS["config.sls<br/>Generate config files"]
        EnabledSLS["enabled.sls<br/>Start Docker container"]
        DisabledSLS["disabled.sls<br/>Stop/remove container"]
        SostatusSLS["sostatus.sls<br/>Add to monitoring"]
        MapJinja["map.jinja<br/>Merge configuration"]
        DefaultsYAML["defaults.yaml<br/>Base settings"]
        SocYAML["soc_servicename.yaml<br/>UI metadata"]
    end
    
    subgraph "File Templates"
        ConfigJinja["files/config.yaml.jinja<br/>Service config template"]
        DockerCompose["files/docker-compose.yaml<br/>Container definition"]
    end
    
    InitSLS --> EnabledSLS
    InitSLS --> DisabledSLS
    EnabledSLS --> ConfigSLS
    EnabledSLS --> SostatusSLS
    ConfigSLS --> MapJinja
    MapJinja --> DefaultsYAML
    ConfigSLS --> ConfigJinja
    EnabledSLS --> DockerCompose
```

**Common State File Purposes**:

| File | Purpose | Example |
|------|---------|---------|
| `init.sls` | Entry point that includes enabled/disabled based on pillar | [salt/strelka/backend/init.sls:1-14]() |
| `config.sls` | Generates configuration files from templates | [salt/strelka/backend/config.sls:1-60]() |
| `enabled.sls` | Starts Docker container with proper configuration | Pattern across services |
| `disabled.sls` | Stops and removes container | [salt/strelka/backend/disabled.sls:1-28]() |
| `sostatus.sls` | Adds service to `/opt/so/conf/so-status/so-status.conf` | [salt/strelka/backend/sostatus.sls:1-22]() |
| `map.jinja` | Merges pillar hierarchy into SERVICEMERGED variable | Pattern across services |

**Sources**: [salt/strelka/backend/init.sls:1-14](), [salt/strelka/backend/config.sls:1-60](), [salt/strelka/backend/disabled.sls:1-28]()

## Pillar Creation During Setup

During installation, [setup/so-functions]() creates the initial pillar structure:

```mermaid
graph TB
    subgraph "Setup Functions"
        CreatePillars["create_manager_pillars()<br/>setup/so-functions:809-829"]
        ElasticPillar["elasticsearch_pillar()"]
        LogstashPillar["logstash_pillar()"]
        ManagerPillar["manager_pillar()"]
        SocPillar["soc_pillar()"]
        GlobalPillar["create_global()"]
    end
    
    subgraph "Generated Files"
        ESPillar["/opt/so/saltstack/local/<br/>pillar/elasticsearch/<br/>soc_elasticsearch.sls"]
        LSPillar["/opt/so/saltstack/local/<br/>pillar/logstash/<br/>soc_logstash.sls"]
        MgrPillar["/opt/so/saltstack/local/<br/>pillar/manager/<br/>soc_manager.sls"]
        GlobalSLS["/opt/so/saltstack/local/<br/>pillar/global/<br/>soc_global.sls"]
        Secrets["/opt/so/saltstack/local/<br/>pillar/secrets.sls"]
    end
    
    CreatePillars --> ElasticPillar
    CreatePillars --> LogstashPillar
    CreatePillars --> ManagerPillar
    CreatePillars --> SocPillar
    CreatePillars --> GlobalPillar
    
    ElasticPillar --> ESPillar
    LogstashPillar --> LSPillar
    ManagerPillar --> MgrPillar
    GlobalPillar --> GlobalSLS
    ManagerPillar --> Secrets
```

**Example: Elasticsearch Pillar Creation**:

[setup/so-functions:1015-1038]() creates initial Elasticsearch configuration:

```yaml
elasticsearch:
  config:
    cluster:
      name: securityonion
      routing:
        allocation:
          disk:
            threshold_enabled: true
            watermark:
              low: 80%
              high: 85%
              flood_stage: 90%
```

**Sources**: [setup/so-functions:809-829](), [setup/so-functions:1015-1038](), [setup/so-functions:1348-1393]()

## Node-Specific Pillars

Each minion gets a dedicated pillar file in `/opt/so/saltstack/local/pillar/minions/`:

```mermaid
graph TB
    subgraph "Minion Pillar Files"
        MinionSLS["MINION_ID.sls<br/>Node configuration"]
        AdvMinionSLS["adv_MINION_ID.sls<br/>Advanced overrides"]
    end
    
    subgraph "Common Settings"
        NodeType["Node Type<br/>eval, manager, sensor"]
        ESHeap["Elasticsearch Heap<br/>NODE_ES_HEAP_SIZE"]
        LSHeap["Logstash Heap<br/>LSHEAP"]
        Workers["Zeek Workers<br/>CORECOUNT"]
        Interface["Network Interface<br/>MNIC, INTERFACE"]
    end
    
    subgraph "Generated By"
        SoMinion["so-minion script<br/>Creates/updates pillars"]
        Setup["so-setup<br/>Initial creation"]
    end
    
    Setup --> MinionSLS
    SoMinion --> MinionSLS
    SoMinion --> AdvMinionSLS
    
    MinionSLS --> NodeType
    MinionSLS --> ESHeap
    MinionSLS --> LSHeap
    MinionSLS --> Workers
    MinionSLS --> Interface
```

**Minion Pillar Content** (generated by [setup/so-functions:714-732]()):

```yaml
host:
  mainint: 'ens5'
  mainip: '10.0.0.100'
node:
  es_heap: '4000m'
  ls_heap: '1000m'
sensor:
  interface: 'bond0'
  bpf: ''
zeek:
  lb_procs: 4
```

**Sources**: [setup/so-functions:714-732](), [pillar/top.sls:72-95]()

## State Orchestration with Include Directives

States use `include:` directives to establish dependencies and execution order:

```mermaid
graph TB
    subgraph "Common State"
        CommonInit["common/init.sls"]
        CommonGrains["common/grains"]
        CommonPackages["common/packages"]
    end
    
    subgraph "Manager Dependencies"
        ManagerES["manager/elasticsearch"]
        ManagerKibana["manager/kibana"]
    end
    
    subgraph "Service States"
        ServiceConfig["service/config.sls"]
        ServiceEnabled["service/enabled.sls"]
    end
    
    CommonInit --> CommonGrains
    CommonInit --> CommonPackages
    CommonInit --> ManagerES
    CommonInit --> ManagerKibana
    
    ServiceEnabled --> ServiceConfig
```

**Example from [salt/common/init.sls:6-12]()**:

```sls
include:
  - common.grains
  - common.packages
{% if GLOBALS.role in GLOBALS.manager_roles %}
  - manager.elasticsearch
  - manager.kibana
{% endif %}
```

This ensures that grains are set and packages installed before attempting to configure Elasticsearch.

**Sources**: [salt/common/init.sls:6-12](), [salt/strelka/backend/config.sls:10-12]()

## Configuration Update Process (soup)

The [salt/manager/tools/sbin/soup]() utility updates Salt states and pillars:

```mermaid
sequenceDiagram
    participant Admin
    participant Soup as soup script
    participant Git as GitHub/Airgap
    participant SaltFiles as /opt/so/saltstack/default
    participant LocalFiles as /opt/so/saltstack/local
    participant PreUpgrade as preupgrade_changes()
    participant SaltCall as salt-call
    participant PostUpgrade as postupgrade_changes()
    
    Admin->>Soup: Execute soup
    Soup->>Soup: check_airgap()
    
    alt Network Install
        Soup->>Git: clone_to_tmp()
        Git-->>Soup: /tmp/sogh/securityonion
    else Airgap Install
        Soup->>Git: airgap_mounted()
        Git-->>Soup: /tmp/soagupdate/SecurityOnion
    end
    
    Soup->>Soup: backup_old_states_pillars()
    Soup->>PreUpgrade: Run version-specific migrations
    PreUpgrade-->>Soup: Complete
    
    Soup->>SaltFiles: copy_new_files()
    Git-->>SaltFiles: Update states/pillars
    
    Note over LocalFiles: Local customizations preserved
    
    Soup->>SaltCall: salt-call state.highstate
    SaltCall-->>Soup: States applied
    
    Soup->>PostUpgrade: Run post-upgrade tasks
    PostUpgrade-->>Soup: Complete
    
    Soup-->>Admin: Update complete
```

**Key soup Functions**:

| Function | Purpose | Location |
|----------|---------|----------|
| `check_airgap()` | Detect airgap vs network install | [salt/manager/tools/sbin/soup:204-215]() |
| `backup_old_states_pillars()` | Save current config to `/nsm/backup/` | [salt/manager/tools/sbin/soup:191-196]() |
| `preupgrade_changes()` | Version-specific pre-upgrade migrations | [salt/manager/tools/sbin/soup:439-471]() |
| `copy_new_files()` | Rsync new states/pillars to default dir | [salt/common/tools/sbin/so-common:222-240]() |
| `postupgrade_changes()` | Version-specific post-upgrade tasks | [salt/manager/tools/sbin/soup:473-505]() |

**Sources**: [salt/manager/tools/sbin/soup:1-1797](), [salt/common/tools/sbin/so-common:222-240]()

## Allowed States Control

The [salt/allowed_states.map.jinja]() file prevents unauthorized state execution:

```mermaid
graph TB
    subgraph "State Execution Check"
        StateFile["State File<br/>service/init.sls"]
        CheckAllowed["{% from 'allowed_states.map.jinja'<br/>import allowed_states %}"]
        IfCheck["{% if sls in allowed_states %}"]
    end
    
    subgraph "Allowed States Logic"
        SaltVersion["Salt version matches?"]
        RoleMatch["Node role defined?"]
        StateMap["Role-to-state mapping"]
    end
    
    subgraph "Outcomes"
        Execute["Execute State<br/>Apply configuration"]
        Skip["Skip State<br/>test.fail_without_changes"]
    end
    
    StateFile --> CheckAllowed
    CheckAllowed --> IfCheck
    
    IfCheck --> SaltVersion
    SaltVersion --> RoleMatch
    RoleMatch --> StateMap
    
    StateMap --> Execute
    StateMap --> Skip
    
    Execute --> Services["Docker containers<br/>Config files<br/>System changes"]
    Skip --> NoChanges["No changes made"]
```

**Example Check** in every state file:

```sls
{% from 'allowed_states.map.jinja' import allowed_states %}
{% if sls in allowed_states %}
  # State logic here
{% else %}
{{sls}}_state_not_allowed:
  test.fail_without_changes:
    - name: {{sls}}_state_not_allowed
{% endif %}
```

**Role-to-State Mapping** ([salt/allowed_states.map.jinja:72-145]()):

- `so-eval`: manager + sensor + elastic stack (no kafka)
- `so-manager`: manager + elastic stack + kafka + stig
- `so-sensor`: sensor states + nginx + stig
- `so-searchnode`: elasticsearch + logstash + kafka + stig
- `so-heavynode`: sensor + elasticsearch + logstash + redis

**Sources**: [salt/allowed_states.map.jinja:1-162](), [salt/strelka/backend/config.sls:6-8]()

## Common State Pattern Example

A typical service state follows this pattern ([salt/strelka/backend/]() as example):

**Directory Structure**:
```
salt/strelka/backend/
├── init.sls           # Entry point
├── config.sls         # Configuration generation
├── enabled.sls        # Container startup
├── disabled.sls       # Container removal
├── sostatus.sls       # Monitoring registration
└── files/
    ├── backend.yaml.jinja      # Config template
    ├── logging.yaml.jinja      # Logging config
    └── taste/taste.yara        # Static files
```

**Flow**:
1. [init.sls:1-14]() checks pillar and includes enabled/disabled
2. [config.sls:1-60]() merges pillars via `map.jinja` and generates configs
3. [enabled.sls]() (not in provided files) starts Docker container
4. [sostatus.sls:9-14]() adds to monitoring

**Sources**: [salt/strelka/backend/init.sls:1-14](), [salt/strelka/backend/config.sls:1-60](), [salt/strelka/backend/sostatus.sls:1-22]()

---

# Page: Common States and System Setup

# Common States and System Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)

</details>



## Purpose and Scope

This document covers the common Salt states applied to all Security Onion nodes regardless of their role. These states establish the foundational system configuration, user accounts, directory structure, and monitoring infrastructure that all other service-specific states depend upon. 

For information about Salt Master/Minion installation and service startup, see [Salt Master and Minion Setup](#3.1). For details on the pillar hierarchy and state orchestration patterns, see [Salt States and Pillars](#3.2).

---

## State Application Flow

The `common` state is applied to all nodes as part of the base configuration. It includes dependencies on other foundational states and conditionally includes service-specific states based on node role.

```mermaid
graph TB
    top["top.sls<br/>State Orchestrator"]
    allowed["allowed_states.map.jinja<br/>State Guard"]
    common["common/init.sls<br/>Common State"]
    grains["common.grains"]
    packages["common.packages"]
    es["manager.elasticsearch"]
    kibana["manager.kibana"]
    
    top --> allowed
    allowed -->|"if sls in allowed_states"| common
    common --> grains
    common --> packages
    common -->|"if manager role"| es
    common -->|"if manager role"| kibana
    
    common -.->|creates| socore["socore user:group<br/>UID:GID 939:939"]
    common -.->|creates| dirs["Directory Structure<br/>/opt/so/*"]
    common -.->|deploys| tools["Common Tools<br/>/usr/sbin/*"]
    common -.->|configures| crons["Cron Jobs<br/>Monitoring & Cleanup"]
```

**Sources:** [salt/common/init.sls:1-12]()

---

## socore User and Group

All Security Onion services run under a common `socore` user and group with fixed UID/GID 939. This provides consistent file ownership across the system and simplifies permission management for shared directories.

### User Configuration

| Attribute | Value |
|-----------|-------|
| User | `socore` |
| UID | 939 |
| GID | 939 |
| Home Directory | `/opt/so` |
| Shell | `/bin/bash` |
| Create Home | True |

```mermaid
graph LR
    state["common/init.sls"]
    
    state -->|"group.present"| group["socoregroup<br/>GID: 939"]
    state -->|"user.present"| user["socore<br/>UID: 939<br/>GID: 939<br/>home: /opt/so"]
    
    user --> dirs["File Ownership<br/>All /opt/so/* directories"]
    user --> containers["Docker Containers<br/>Run as 939:939"]
```

The group is created first to ensure it exists when the user is created. This ordering is critical during initial system setup.

**Sources:** [salt/common/init.sls:28-41]()

---

## Directory Structure

The common state creates a standardized directory hierarchy under `/opt/so` that all services use for configuration, logs, state tracking, and temporary files.

### Core Directory Layout

```mermaid
graph TB
    optso["/opt/so<br/>Owner: 939:939"]
    
    optso --> conf["/opt/so/conf<br/>dir_mode: 770<br/>Service Configurations"]
    optso --> log["/opt/so/log<br/>dir_mode: 755<br/>Service Logs"]
    optso --> state["/opt/so/state<br/>Persistent State Data"]
    optso --> tmp["/opt/so/tmp<br/>Temporary Files"]
    
    conf --> sostatus_conf["/opt/so/conf/so-status<br/>dir_mode: 770"]
    conf --> es_conf["/opt/so/conf/elasticsearch<br/>(manager/search nodes)"]
    
    log --> sostatus_log["/opt/so/log/sostatus<br/>status.log<br/>Owner: 0:0"]
    
    sostatus_conf --> status_file["so-status.conf<br/>Container List"]
```

### Directory Ownership and Permissions

| Directory | Owner | Group | Mode | Purpose |
|-----------|-------|-------|------|---------|
| `/opt/so` | 939 | 939 | - | Base directory for all SO data |
| `/opt/so/conf` | 939 | 939 | 770 | Service configuration files |
| `/opt/so/conf/so-status` | 939 | 939 | 770 | Status monitoring configuration |
| `/opt/so/log` | - | - | 755 | Service log files |
| `/opt/so/log/sostatus` | 0 | 0 | - | Status check outputs (root-owned) |
| `/opt/so/state` | 939 | 939 | - | Persistent state data |
| `/opt/so/tmp` | 939 | 939 | - | Temporary working files |

The `/opt/so/log/sostatus` directory is root-owned because the `so-status` cron job runs as root to access Docker container information.

**Sources:** [salt/common/init.sls:43-86](), [salt/common/init.sls:194-206]()

---

## System Configuration

The common state applies several system-level configurations that affect kernel behavior, networking, and time management.

### Sysctl Parameters

```mermaid
graph LR
    sysctl["sysctl.present"]
    
    sysctl --> wmem["net.core.wmem_default<br/>26214400<br/>(25MB write buffer)"]
    sysctl --> printk["kernel.printk<br/>3 4 1 3<br/>(suppress console msgs)"]
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `net.core.wmem_default` | 26214400 | Default write buffer size (25MB) for network sockets |
| `kernel.printk` | "3 4 1 3" | Console logging levels (suppress verbose kernel messages) |

The write buffer increase improves network throughput for high-bandwidth sensor operations. The printk setting reduces console message noise that users find distracting.

**Sources:** [salt/common/init.sls:14-21]()

### Timezone Configuration

All nodes are configured to use UTC timezone for consistent log timestamps across distributed deployments:

```yaml
Etc/UTC:
  timezone.system
```

This ensures that logs from multiple sensors in different geographic locations can be correlated accurately without timezone conversion.

**Sources:** [salt/common/init.sls:106-107]()

### Package Management

Critical security packages are kept up-to-date on every state application:

```yaml
alwaysupdated:
  pkg.latest:
    - pkgs:
      - openssl
      - openssh-server
      - bash
    - skip_suggestions: True
```

These packages are essential for system security and SSH access. The `skip_suggestions` flag prevents automatic installation of recommended packages.

**Sources:** [salt/common/init.sls:97-103]()

---

## Common Tools Deployment

The common state deploys system administration and monitoring tools to `/usr/sbin` on all nodes. These tools are distributed via two mechanisms: static files and Jinja-templated files.

### Tool Distribution Architecture

```mermaid
graph TB
    common["common/init.sls"]
    
    common --> sbin["common_sbin<br/>file.recurse"]
    common --> sbin_jinja["common_sbin_jinja<br/>file.recurse + template"]
    
    sbin -->|"salt://common/tools/sbin"| static["Static Scripts<br/>Owner: 939:939<br/>Mode: 755"]
    sbin_jinja -->|"salt://common/tools/sbin_jinja"| templated["Templated Scripts<br/>Owner: 939:939<br/>Mode: 755<br/>template: jinja"]
    
    static --> exclude1["exclude: so-pcap-import<br/>(heavynode)"]
    templated --> exclude2["exclude: so-import-pcap<br/>(heavynode)"]
    
    static --> tools1["/usr/sbin/so-status<br/>/usr/sbin/so-sensor-clean<br/>/usr/sbin/so-common-status-check"]
    templated --> tools2["/usr/sbin/so-*<br/>(rendered with pillar data)"]
```

### Tool Exclusions by Node Role

Heavy nodes exclude certain tools because they conflict with the combined sensor/search functionality:

| Tool | Excluded From | Reason |
|------|---------------|--------|
| `so-pcap-import` | Heavy Nodes | Incompatible with heavy node PCAP architecture |
| `so-import-pcap` | Heavy Nodes | Incompatible with heavy node PCAP architecture |
| `soup` | Non-Manager Nodes | Update utility only needed on manager |
| `so-firewall` | Non-Manager Nodes | Firewall management centralized on manager |

The removal of `soup` and `so-firewall` from non-manager nodes was implemented in version 2.4.50 to clean up legacy distribution patterns.

**Sources:** [salt/common/init.sls:125-172]()

### so-status Script

The `so-status` script is deployed to all nodes and provides container health information:

```yaml
so-status_script:
  file.managed:
    - name: /usr/sbin/so-status
    - source: salt://common/tools/sbin/so-status
    - mode: 755
```

This script is called by multiple cron jobs to generate machine-readable status output.

**Sources:** [salt/common/init.sls:174-178]()

---

## Elasticsearch Authentication Configuration

Nodes that run Elasticsearch (managers, search nodes, heavy nodes) receive a curl configuration file for authenticated API access:

```mermaid
graph TB
    common["common/init.sls"]
    es_state["manager.elasticsearch"]
    
    common -->|"if is_manager or role in<br/>[heavynode, searchnode]"| curl_config["elastic_curl_config<br/>file.managed"]
    
    curl_config --> file["/opt/so/conf/elasticsearch/curl.config<br/>mode: 600<br/>show_changes: False"]
    
    es_state -->|"if manager role"| distributed["elastic_curl_config_distributed<br/>(prerequisite)"]
    
    curl_config -.->|requires| distributed
    
    file --> scripts["Used by:<br/>so-elasticsearch-*<br/>maintenance scripts"]
```

The configuration file is created with restrictive permissions (600) and `show_changes: False` to prevent credential exposure in Salt logs.

**Sources:** [salt/common/init.sls:110-122]()

---

## Monitoring and Health Checks

The common state configures several cron jobs that monitor system health and perform automated maintenance tasks.

### Cron Job Architecture

```mermaid
graph TB
    subgraph "All Nodes"
        sostatus["so-status Check<br/>cron: */1 * * * *<br/>(every minute)"]
        common_check["Common Status Check<br/>cron: */10 * * * *<br/>(every 10 minutes)"]
    end
    
    subgraph "Sensor Nodes Only"
        sensor_clean["Sensor Cleanup<br/>cron: * * * * *<br/>(every minute)"]
    end
    
    subgraph "Hardware Nodes Only"
        raid_status["RAID Status<br/>cron: */15 * * * *<br/>(every 15 minutes)"]
    end
    
    sostatus --> output1["/opt/so/log/sostatus/status.log<br/>(JSON format)"]
    common_check --> reboot_check["Checks for:<br/>- Reboot required<br/>- Other status conditions"]
    sensor_clean --> cleanup["Disk cleanup:<br/>- Old PCAP files<br/>- Log rotation"]
    raid_status --> raid_output["/dev/null<br/>(alerts via other channels)"]
```

### so-status Monitoring Cron

This cron job runs every minute and provides current container status in JSON format:

```yaml
so-status_check_cron:
  cron.present:
    - name: '/usr/sbin/so-status -j > /opt/so/log/sostatus/status.log 2>&1'
    - identifier: so-status_check_cron
    - user: root
    - minute: '*/1'
    - hour: '*'
    - daymonth: '*'
    - month: '*'
    - dayweek: '*'
```

The output file is read by the Grid interface in the SOC UI to display node health across the deployment.

**Sources:** [salt/common/init.sls:209-218]()

### Common Status Check Cron

This cron job checks for system conditions that require attention, such as pending reboots:

```yaml
common_status_check_cron:
  cron.present:
    - name: '/usr/sbin/so-common-status-check > /dev/null 2>&1'
    - identifier: common_status_check
    - user: root
    - minute: '*/10'
```

It runs every 10 minutes and silently performs checks, using other mechanisms (like telegraf metrics) to report issues.

**Sources:** [salt/common/init.sls:221-226]()

### Sensor Cleanup Cron

Sensor nodes (including heavy nodes) run a cleanup job every minute to manage disk space:

```yaml
so-sensor-clean:
  cron.present:
    - name: /usr/sbin/so-sensor-clean
    - identifier: so-sensor-clean
    - user: root
    - minute: '*'
```

This script removes old PCAP files and rotates logs according to configured retention policies. It only applies when `GLOBALS.is_sensor` evaluates to true.

**Sources:** [salt/common/init.sls:180-192]()

### RAID Status Monitoring

Physical hardware nodes (excluding cloud instances) receive RAID monitoring:

```yaml
so-raid-status:
  cron.present:
    - name: '/usr/sbin/so-raid-status > /dev/null 2>&1'
    - identifier: so-raid-status
    - user: root
    - minute: '*/15'
```

This cron job is only installed if:
- `GLOBALS.so_model` is set (physical hardware)
- The model is not a cloud instance (SO2AMI01, SO2AZI01, SO2GCI01)
- The OS is Oracle Enterprise Linux (where `securityonion-raidtools` and `securityonion-megactl` packages are available)

**Sources:** [salt/common/init.sls:244-267]()

---

## so-status Configuration System

The `so-status` tool uses a configuration file to track which containers should be monitored on each node. Service-specific states add their container names to this file.

### so-status Configuration Pattern

```mermaid
graph TB
    init["common/init.sls"]
    service1["Service State<br/>(e.g. strelka.backend)"]
    service2["Service State<br/>(e.g. elasticsearch)"]
    
    init -->|"file.touch"| conf["so-status.conf<br/>/opt/so/conf/so-status/so-status.conf"]
    
    service1 -->|"file.append"| conf
    service2 -->|"file.append"| conf
    
    conf --> entries["Container Names:<br/>so-elasticsearch<br/>so-kibana<br/>so-strelka-backend<br/>..."]
    
    sostatus_script["/usr/sbin/so-status"]
    sostatus_script -.->|reads| conf
    sostatus_script --> output["Status Output<br/>(containers + health)"]
```

### Example: Strelka Backend Status Registration

Service states include a `sostatus.sls` file that registers their container:

```yaml
append_so-strelka-backend_so-status.conf:
  file.append:
    - name: /opt/so/conf/so-status/so-status.conf
    - text: so-strelka-backend
    - unless: grep -q so-strelka-backend /opt/so/conf/so-status/so-status.conf
```

When a service is disabled, it comments out its entry:

```yaml
so-strelka-backend_so-status.disabled:
  file.comment:
    - name: /opt/so/conf/so-status/so-status.conf
    - regex: ^so-strelka-backend$
```

**Sources:** [salt/common/init.sls:50-60](), [salt/strelka/backend/sostatus.sls:9-13](), [salt/strelka/backend/disabled.sls:16-19]()

---

## VIM Configuration

A default `.vimrc` configuration is deployed to `/root/.vimrc` for administrator convenience:

```yaml
vimconfig:
  file.managed:
    - name: /root/.vimrc
    - source: salt://common/files/vimrc
    - replace: False
```

The `replace: False` flag ensures that if an administrator customizes their vimrc, it won't be overwritten on subsequent state applications.

**Sources:** [salt/common/init.sls:88-93]()

---

## Version File Distribution

Non-manager nodes receive a version file that identifies the Security Onion release:

```yaml
soversionfile:
  file.managed:
    - name: /etc/soversion
    - source: salt://common/files/soversion
    - mode: 644
    - template: jinja
```

This file is excluded from manager/standalone nodes because they maintain version information through other mechanisms (the repository system and `soup` utility).

**Sources:** [salt/common/init.sls:233-242]()

---

## Legacy Cleanup

The common state removes obsolete configuration that was present in earlier versions:

### Removed Post-Setup Cron

During initial installation, `so-setup` creates a temporary cron job to complete configuration. The common state ensures this is removed:

```yaml
remove_post_setup_cron:
  cron.absent:
    - name: 'PATH=$PATH:/usr/sbin salt-call state.highstate'
    - identifier: post_setup_cron
```

This prevents unnecessary state applications after setup is complete.

**Sources:** [salt/common/init.sls:228-231]()

### Temporary Variables File

A temporary file used during setup is removed:

```yaml
rmvariablesfile:
  file.absent:
    - name: /tmp/variables.txt
```

**Sources:** [salt/common/init.sls:23-26]()

---

## Integration with Service States

Service-specific states build upon the common state foundation. Here's how a typical service state integrates:

```mermaid
graph TB
    common["common/init.sls"]
    service["Service State<br/>(e.g. strelka/backend)"]
    
    common --> socore["socore user:group<br/>939:939"]
    common --> dirs["/opt/so/conf<br/>/opt/so/log"]
    
    service -->|"include: common"| common
    service -->|"file.managed"| config["/opt/so/conf/strelka/backend/backend.yaml<br/>user: 939<br/>group: 939"]
    service -->|"file.append"| sostatus["Add to so-status.conf"]
    service -->|"docker_container.running"| container["so-strelka-backend<br/>volumes:<br/>- /opt/so/conf/strelka<br/>- /opt/so/log/strelka"]
    
    socore -.->|provides| config
    dirs -.->|provides| config
```

### Example: Strelka Backend Configuration

The Strelka backend state demonstrates this pattern:

1. **Include common configuration state:**
   ```yaml
   include:
     - strelka.config
     - strelka.backend.sostatus
   ```

2. **Create service-specific configuration files:**
   ```yaml
   backend_backend_config:
     file.managed:
       - name: /opt/so/conf/strelka/backend/backend.yaml
       - source: salt://strelka/backend/files/backend.yaml.jinja
       - template: jinja
       - user: 939
       - group: 939
       - makedirs: True
   ```

3. **Register with monitoring:**
   - The `sostatus.sls` file appends the container name to `/opt/so/conf/so-status/so-status.conf`

**Sources:** [salt/strelka/backend/config.sls:10-23](), [salt/strelka/backend/sostatus.sls:9-13]()

---

## State Execution Safeguards

All common states are protected by the allowed states guard system:

```yaml
{% from 'allowed_states.map.jinja' import allowed_states %}
{% if sls in allowed_states %}
  # ... actual state content ...
{% else %}
{{sls}}_state_not_allowed:
  test.fail_without_changes:
    - name: {{sls}}_state_not_allowed
{% endif %}
```

This prevents states from being applied to nodes where they shouldn't run, protecting against misconfiguration during distributed deployments.

**Sources:** [salt/common/init.sls:1-2](), [salt/common/init.sls:268-274]()

---

## Summary

The common state provides:

1. **User Management:** The `socore` user/group (939:939) for consistent service execution
2. **Directory Structure:** Standardized paths under `/opt/so` for configuration, logs, and state
3. **System Configuration:** Kernel parameters, timezone, and critical package updates
4. **Tool Distribution:** Common administrative scripts deployed to all nodes
5. **Monitoring Infrastructure:** Cron jobs for status checks, cleanup, and hardware monitoring
6. **Integration Foundation:** Base infrastructure that service-specific states build upon

All subsequent service states depend on these common foundations, making this the most fundamental layer of the Salt configuration system after the Salt Master/Minion infrastructure itself.

---

# Page: Security and Certificates

# Security and Certificates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/ca/init.sls](pillar/ca/init.sls)
- [salt/ca/files/signing_policies.conf](salt/ca/files/signing_policies.conf)
- [salt/ca/init.sls](salt/ca/init.sls)
- [salt/ca/map.jinja](salt/ca/map.jinja)
- [salt/ca/remove.sls](salt/ca/remove.sls)
- [salt/ca/server.sls](salt/ca/server.sls)
- [salt/ca/signing_policy.sls](salt/ca/signing_policy.sls)
- [salt/ca/trustca.sls](salt/ca/trustca.sls)
- [salt/elasticfleet/ssl.sls](salt/elasticfleet/ssl.sls)
- [salt/elasticsearch/ssl.sls](salt/elasticsearch/ssl.sls)
- [salt/influxdb/ssl.sls](salt/influxdb/ssl.sls)
- [salt/kafka/ssl.sls](salt/kafka/ssl.sls)
- [salt/logstash/ssl.sls](salt/logstash/ssl.sls)
- [salt/nginx/ssl.sls](salt/nginx/ssl.sls)
- [salt/redis/ssl.sls](salt/redis/ssl.sls)
- [salt/registry/ssl.sls](salt/registry/ssl.sls)
- [salt/ssl/remove.sls](salt/ssl/remove.sls)
- [salt/telegraf/ssl.sls](salt/telegraf/ssl.sls)

</details>



## Purpose and Scope

This document describes Security Onion's Public Key Infrastructure (PKI) implementation, including the internal Certificate Authority (CA), service certificate generation, signing policies, certificate format conversions, and trust distribution mechanisms. All inter-service communication in Security Onion is encrypted using X.509 certificates issued by the internal CA.

For information about the initial setup process that creates the CA, see [Installation Process (so-setup)](#2.1). For details on how Salt manages certificate deployment, see [Salt States and Pillars](#3.2).

---

## Certificate Authority Architecture

Security Onion implements a self-contained PKI system with an internal Certificate Authority that issues all service certificates. The CA infrastructure consists of three primary components:

### CA Key and Certificate

The CA private key and self-signed certificate are generated on the manager node during initial setup. The CA configuration is defined in [salt/ca/server.sls:10-42]():

- **CA Private Key**: `/etc/pki/ca.key` - 4096-bit RSA key without passphrase
- **CA Certificate**: `/etc/pki/ca.crt` - 10-year validity (3650 days)
- **Common Name**: Set to the manager hostname
- **Basic Constraints**: `critical CA:true` - Identifies this as a CA certificate
- **Key Usage**: `critical cRLSign, keyCertSign` - Authorizes certificate signing operations

The CA certificate is created as a self-signed certificate where both the signing key and subject are the CA itself. A symlink is created at `/opt/so/saltstack/local/salt/ca/files/ca.crt` [salt/ca/server.sls:43-48]() to enable distribution to minions via Salt's file server.

### Signing Policies

Security Onion defines six distinct signing policies, each tailored to specific service security requirements. These policies are configured in [salt/ca/files/signing_policies.conf:1-84]() and control certificate attributes, key usage constraints, and validity periods.

| Policy Name | Services | Key Usage | Extended Key Usage | Validity | Notes |
|-------------|----------|-----------|-------------------|----------|-------|
| `filebeat` | Filebeat, general logging | digitalSignature, nonRepudiation | None | 820 days | Basic encryption for log shipping |
| `registry` | Docker Registry, Redis, Elasticsearch (data) | critical keyEncipherment | serverAuth | 820 days | Server authentication only |
| `managerssl` | Nginx (web UI) | critical keyEncipherment digitalSignature | serverAuth | 820 days | HTTPS for user interfaces |
| `influxdb` | InfluxDB, Telegraf | critical keyEncipherment | serverAuth | 820 days | Metrics collection encryption |
| `elasticfleet` | Fleet Server, Elastic Agents | digitalSignature, nonRepudiation | None | 820 days | Agent enrollment and communication |
| `kafka` | Kafka brokers and clients | digitalSignature, keyEncipherment | serverAuth, clientAuth | 820 days | Mutual TLS support |

All signing policies use the same CA key and certificate [salt/ca/files/signing_policies.conf:4-5,17-18,31-32,45-46,59-60,72-73](), with certificates copied to `/etc/pki/issued_certs/` [salt/ca/files/signing_policies.conf:14,28,42,56,69,83]() on the manager for archival purposes.

The 820-day validity period aligns with certificate authority best practices while the `days_remaining: 7` parameter triggers automatic renewal when certificates have less than 7 days of validity remaining.

### Trust Distribution

The CA certificate must be trusted by all nodes to validate service certificates. Trust distribution is implemented in [salt/ca/trustca.sls:12-26]():

```
/etc/pki/ca.crt (manager)
    → Salt file server: salt://ca/files/ca.crt
        → /etc/pki/tls/certs/intca.crt (all nodes)
            → /etc/ssl/certs/intca.crt (Debian systems, symlink)
```

This file is monitored by the Docker service, triggering a restart when the CA is updated [salt/ca/trustca.sls:16-17]().

**Sources**: [salt/ca/server.sls:1-64](), [salt/ca/files/signing_policies.conf:1-84](), [salt/ca/trustca.sls:1-27]()

---

## Certificate Authority State Orchestration

The CA is orchestrated through a hierarchy of Salt states that determine which components are deployed based on node role:

```mermaid
graph TD
    ca_init["ca/init.sls<br/>Entry Point"]
    ca_server["ca/server.sls<br/>CA Generation"]
    ca_trustca["ca/trustca.sls<br/>CA Distribution"]
    signing_policy["ca/signing_policy.sls<br/>Policy Configuration"]
    
    ca_init -->|"is_manager == true"| ca_server
    ca_init --> ca_trustca
    ca_server --> signing_policy
    
    ca_key["/etc/pki/ca.key<br/>4096-bit RSA"]
    ca_cert["/etc/pki/ca.crt<br/>10-year validity"]
    ca_symlink["/opt/so/saltstack/local/salt<br/>/ca/files/ca.crt"]
    trust_cert["/etc/pki/tls/certs/intca.crt<br/>All Nodes"]
    issued_dir["/etc/pki/issued_certs/<br/>Certificate Archive"]
    signing_conf["/etc/salt/minion.d<br/>/signing_policies.conf"]
    
    ca_server --> ca_key
    ca_server --> ca_cert
    ca_server --> ca_symlink
    ca_trustca --> trust_cert
    signing_policy --> issued_dir
    signing_policy --> signing_conf
```

The [salt/ca/init.sls:1-13]() state includes `ca.server` only on manager nodes (where `GLOBALS.is_manager` is true), while `ca.trustca` is included on all nodes to establish trust.

**Sources**: [salt/ca/init.sls:1-13](), [salt/ca/server.sls:1-64](), [salt/ca/trustca.sls:1-27](), [salt/ca/signing_policy.sls:1-16]()

---

## Service Certificate Generation

Each service requires certificates with specific attributes and formats. Certificate generation follows a consistent pattern across all services:

1. **Private Key Generation**: Using `x509.private_key_managed` with 4096-bit RSA
2. **Certificate Signing Request**: Using `x509.certificate_managed` with appropriate signing policy
3. **Format Conversion**: Converting to PKCS#8 or PKCS#12 as needed
4. **Permission Setting**: Ensuring proper ownership and permissions

### Certificate Generation Pattern

```mermaid
graph LR
    key_gen["x509.private_key_managed<br/>4096-bit RSA<br/>new: True"]
    cert_req["x509.certificate_managed<br/>ca_server<br/>signing_policy<br/>subjectAltName"]
    format_convert["openssl pkcs8/pkcs12<br/>Format Conversion"]
    perms["file.managed<br/>mode: 640<br/>group: 939"]
    
    key_gen -->|"onchanges"| cert_req
    cert_req -->|"onchanges"| format_convert
    format_convert --> perms
    
    key_gen -.->|"prereq if exists"| cert_req
```

The `prereq` relationship ensures that if a key already exists, the certificate is regenerated before the key is replaced [salt/kafka/ssl.sls:22-25,70-73](), preventing certificate/key mismatches.

**Sources**: [salt/kafka/ssl.sls:16-45](), [salt/elasticsearch/ssl.sls:12-44]()

---

## Service-Specific Certificates

### Kafka Certificates

Kafka requires mutual TLS authentication, supporting both server and client roles. Three distinct certificate pairs are generated based on node role:

| Certificate | Node Roles | Purpose | Format |
|-------------|-----------|---------|--------|
| `kafka.key/crt/p12` | Manager, Receiver, Standalone | Kafka broker server | PKCS#12 |
| `kafka-client.key/crt` | Manager, Managersearch, Standalone | Kafka producer client | PEM |
| `kafka-logstash.key/crt/p12` | Manager, Managersearch, Searchnode, Standalone | Logstash consumer client | PKCS#12 |

The Kafka signing policy includes `extendedKeyUsage: "serverAuth, clientAuth"` [salt/ca/files/signing_policies.conf:81]() to enable mutual authentication. PKCS#12 keystores are created with the Kafka password from pillar data [salt/kafka/ssl.sls:94,156]():

```bash
openssl pkcs12 -inkey /etc/pki/kafka.key -in /etc/pki/kafka.crt \
  -export -out /etc/pki/kafka.p12 -nodes -passout pass:{{ kafka_password }}
```

File ownership is set to user 960 (Kafka) and group 939 (socore) [salt/kafka/ssl.sls:51-52,103-104,165-166]().

**Sources**: [salt/kafka/ssl.sls:1-193](), [salt/ca/files/signing_policies.conf:70-83]()

### Elasticsearch Certificates

Elasticsearch uses PKCS#12 keystores for node-to-node communication. The certificate generation is defined in [salt/elasticsearch/ssl.sls:12-59]():

```
/etc/pki/elasticsearch.key (4096-bit RSA)
    → /etc/pki/elasticsearch.crt (signed with 'registry' policy)
        → /etc/pki/elasticsearch.p12 (PKCS#12 keystore, no password)
```

The PKCS#12 conversion uses an empty password [salt/elasticsearch/ssl.sls:42]() as Elasticsearch's PKCS#12 implementation doesn't require password protection when used with file permissions. Files are owned by group 930 (Elasticsearch) [salt/elasticsearch/ssl.sls:51,58]().

**Sources**: [salt/elasticsearch/ssl.sls:1-67]()

### Logstash Certificates

Logstash requires PKCS#8 formatted keys for compatibility with its Ruby-based implementation. Two primary certificate types are generated:

#### Filebeat Input Certificates

For receiving logs from Filebeat agents [salt/logstash/ssl.sls:145-217]():

- **Manager/Receiver/HeavyNode**: `/etc/pki/filebeat.key/crt/p8` for Logstash input
- **All Node Types**: `/opt/so/conf/filebeat/etc/pki/filebeat.key/crt/p8` for Filebeat output

The PKCS#8 conversion for Logstash compatibility [salt/logstash/ssl.sls:176,260]():

```bash
openssl pkcs8 -in /etc/pki/filebeat.key -topk8 \
  -out /etc/pki/filebeat.p8 -passout pass:
```

The empty passphrase (`-passout pass:`) creates an unencrypted PKCS#8 key. Symlinks are created on managers [salt/logstash/ssl.sls:197-214]() to distribute certificates via Salt file server.

#### Elastic Fleet Input Certificates

For receiving data from Elastic Agents [salt/logstash/ssl.sls:15-142]():

- `elasticfleet-logstash.key/crt/p8`: Direct input from Fleet agents
- `elasticfleet-lumberjack.key/crt/p8`: Lumberjack protocol input/output

Both use the `elasticfleet` signing policy and include custom FQDNs in subjectAltName if configured [salt/logstash/ssl.sls:37,98]():

```jinja
DNS:{{ GLOBALS.hostname }},DNS:{{ GLOBALS.url_base }},IP:{{ GLOBALS.node_ip }}
{% if ELASTICFLEETMERGED.config.server.custom_fqdn | length > 0 %}
  ,DNS:{{ ELASTICFLEETMERGED.config.server.custom_fqdn | join(',DNS:') }}
{% endif %}
```

All Logstash keys are owned by user 931 (Logstash) and group 939 (socore) [salt/logstash/ssl.sls:62-63,123-124,192-193]().

**Sources**: [salt/logstash/ssl.sls:1-288]()

### Elastic Fleet Certificates

Fleet Server manages Elastic Agents and requires multiple certificates for different communication channels [salt/elasticfleet/ssl.sls:1-187]():

| Certificate | Purpose | Format | Nodes |
|-------------|---------|--------|-------|
| `elasticfleet-server.key/crt` | Fleet Server HTTPS | PEM | Manager, Fleet, Standalone |
| `elasticfleet-agent.key/crt/p8` | Agent mutual TLS | PKCS#8 | Manager, Fleet, HeavyNode, Receiver, Standalone |
| `elasticfleet-kafka.key/crt` | Kafka output | PEM | Manager, Managersearch, Standalone |

The Fleet Server certificate includes extensive subjectAltName entries [salt/elasticfleet/ssl.sls:37]() to support various access methods (hostname, IP, URL base, custom FQDNs). Files are owned by user 947 (Fleet) [salt/elasticfleet/ssl.sls:58-59,118-119,168-169]().

**Sources**: [salt/elasticfleet/ssl.sls:1-187]()

### Web Interface Certificates

Nginx provides the HTTPS interface to the Security Onion Console. The certificate can be either auto-generated or user-provided [salt/nginx/ssl.sls:14-70]():

#### Auto-Generated Certificate

When `NGINXMERGED.ssl.replace_cert` is false (default), certificates are generated using the `managerssl` policy:

```
/etc/pki/managerssl.key (4096-bit RSA)
    → /etc/pki/managerssl.crt (signed with 'managerssl' policy)
```

The certificate includes the hostname, node IP, and URL base in subjectAltName [salt/nginx/ssl.sls:59]() to support different access methods.

#### User-Provided Certificate

When `NGINXMERGED.ssl.replace_cert` is true, Salt copies the certificate from `salt://nginx/ssl/ssl.key` and `salt://nginx/ssl/ssl.crt` [salt/nginx/ssl.sls:18-19,28](), allowing custom trusted certificates.

Files are owned by group 939 (socore) with mode 640 for keys and 644 for certificates [salt/nginx/ssl.sls:20-21,29]().

**Sources**: [salt/nginx/ssl.sls:1-88](), [salt/ca/files/signing_policies.conf:29-42]()

### Docker Registry Certificates

The Docker registry uses certificates for securing image distribution [salt/registry/ssl.sls:21-70]():

```
/etc/pki/registry.key (4096-bit RSA)
    → /etc/pki/registry.crt (signed with 'registry' policy)
```

The certificate is issued to the manager hostname and includes the manager IP in subjectAltName [salt/registry/ssl.sls:49,52](). A cleanup step [salt/registry/ssl.sls:15-28,38-43]() removes any directories that exist at the key/cert paths, addressing a legacy issue where these paths were incorrectly created as directories.

**Sources**: [salt/registry/ssl.sls:1-78](), [salt/ca/files/signing_policies.conf:15-28]()

### Monitoring Certificates

Two services handle metrics collection:

#### InfluxDB Certificates

InfluxDB stores time-series metrics from Telegraf agents [salt/influxdb/ssl.sls:11-48]():

```
/etc/pki/influxdb.key (4096-bit RSA)
    → /etc/pki/influxdb.crt (signed with 'influxdb' policy)
```

#### Telegraf Certificates

Telegraf collects system metrics on all nodes [salt/telegraf/ssl.sls:11-48]():

```
/etc/pki/telegraf.key (4096-bit RSA)
    → /etc/pki/telegraf.crt (signed with 'influxdb' policy)
```

Prior to version 2.4.220, minions used `influxdb.crt/key` for Telegraf. These legacy files are now cleaned up [salt/telegraf/ssl.sls:49-58]() to avoid confusion.

Both use the `influxdb` signing policy with `critical keyEncipherment` and `serverAuth` extended key usage [salt/ca/files/signing_policies.conf:43-56]().

**Sources**: [salt/influxdb/ssl.sls:1-56](), [salt/telegraf/ssl.sls:1-67](), [salt/ca/files/signing_policies.conf:43-56]()

### Redis Certificates

Redis uses TLS for secure data queuing [salt/redis/ssl.sls:11-47]():

```
/etc/pki/redis.key (4096-bit RSA)
    → /etc/pki/redis.crt (signed with 'registry' policy)
```

Despite using the `registry` policy name, Redis certificates are distinct and include the hostname and IP in subjectAltName [salt/redis/ssl.sls:29]().

**Sources**: [salt/redis/ssl.sls:1-55]()

---

## Certificate Format Conversions

Security Onion services use three primary certificate formats depending on their implementation language and cryptographic libraries:

### PEM Format (Default)

Most certificates are initially generated in PEM (Privacy Enhanced Mail) format:

```
-----BEGIN CERTIFICATE-----
Base64-encoded X.509 certificate
-----END CERTIFICATE-----

-----BEGIN PRIVATE KEY-----
Base64-encoded private key
-----END PRIVATE KEY-----
```

Services using PEM format include:
- Nginx (web interface)
- Docker Registry
- Redis
- Kafka client certificates

### PKCS#8 Format

PKCS#8 (Public Key Cryptography Standards #8) is used by services implemented in Ruby, Go, or Python that require a specific key format. The conversion from PEM is performed using OpenSSL [salt/logstash/ssl.sls:176]():

```bash
openssl pkcs8 -in input.key -topk8 -out output.p8 -nocrypt
```

The `-nocrypt` flag creates an unencrypted PKCS#8 key. File permissions provide security instead of password encryption.

Services using PKCS#8:
- Logstash (all certificates)
- Elastic Fleet agents

File extension: `.p8`

### PKCS#12 Format

PKCS#12 (Public Key Cryptography Standards #12) is a binary format used primarily by Java applications. It combines the certificate and private key into a single keystore file. Conversion from PEM [salt/kafka/ssl.sls:94]():

```bash
openssl pkcs12 -inkey input.key -in input.crt \
  -export -out output.p12 -nodes -passout pass:{{ password }}
```

For Kafka, the keystore is password-protected with the Kafka password from pillar data. For Elasticsearch, an empty password is used [salt/elasticsearch/ssl.sls:42]():

```bash
openssl pkcs12 -inkey /etc/pki/elasticsearch.key \
  -in /etc/pki/elasticsearch.crt \
  -export -out /etc/pki/elasticsearch.p12 -nodes -passout pass:
```

Services using PKCS#12:
- Kafka (both server and client)
- Elasticsearch

File extension: `.p12`

### Conversion Flow Diagram

```mermaid
graph TD
    key_gen["x509.private_key_managed<br/>/etc/pki/service.key<br/>PEM Format"]
    cert_gen["x509.certificate_managed<br/>/etc/pki/service.crt<br/>PEM Format"]
    
    pem_use["PEM Users<br/>Nginx, Registry, Redis"]
    pkcs8_convert["openssl pkcs8 -topk8<br/>/etc/pki/service.p8<br/>PKCS#8 Format"]
    pkcs12_convert["openssl pkcs12 -export<br/>/etc/pki/service.p12<br/>PKCS#12 Format"]
    
    logstash["Logstash<br/>Ruby/JRuby"]
    fleet["Elastic Fleet<br/>Go"]
    kafka["Kafka<br/>Java"]
    elastic["Elasticsearch<br/>Java"]
    
    key_gen --> cert_gen
    cert_gen --> pem_use
    cert_gen -->|"onchanges"| pkcs8_convert
    cert_gen -->|"onchanges"| pkcs12_convert
    
    pkcs8_convert --> logstash
    pkcs8_convert --> fleet
    pkcs12_convert --> kafka
    pkcs12_convert --> elastic
```

The `onchanges` requisite ensures format conversions only occur when the source certificate or key is regenerated [salt/kafka/ssl.sls:95-96,156-158](), minimizing unnecessary operations.

**Sources**: [salt/kafka/ssl.sls:94,156](), [salt/elasticsearch/ssl.sls:42](), [salt/logstash/ssl.sls:176,260](), [salt/elasticfleet/ssl.sls:102]()

---

## Certificate Lifecycle Management

### Certificate Generation and Renewal

All service certificates use consistent lifecycle parameters:

- **Validity Period**: 820 days from issuance [salt/ca/files/signing_policies.conf:13,27,41,55,68,82]()
- **Renewal Threshold**: 7 days remaining [salt/kafka/ssl.sls:38,86,148]()
- **Key Size**: 4096-bit RSA [salt/kafka/ssl.sls:19,67,129]()
- **Backup**: Enabled for all certificates [salt/kafka/ssl.sls:20,68,130]()

The renewal process is triggered automatically by Salt's `x509.certificate_managed` state when `days_remaining` is less than 7. The `prereq` relationship [salt/kafka/ssl.sls:22-25]() ensures that if a key is being regenerated, the certificate is created first to prevent service disruption:

```yaml
kafka_key:
  x509.private_key_managed:
    - name: /etc/pki/kafka.key
    {% if salt['file.file_exists']('/etc/pki/kafka.key') -%}
    - prereq:
      - x509: /etc/pki/kafka.crt
    {%- endif %}
```

This means: "If the key exists, create the new certificate before replacing the key."

### Retry Logic

Certificate generation includes retry logic to handle transient CA communication failures [salt/kafka/ssl.sls:26-28,41-44,74-76,89-92]():

```yaml
- retry:
    attempts: 5
    interval: 30
```

This provides resilience during Salt highstate runs, especially in distributed deployments where network issues may temporarily prevent CA communication.

### Certificate Validation

The CA server validates certificate requests against the signing policy requirements. Key validation points include:

- **Subject Alternative Names**: Must include at minimum the node hostname and IP
- **Key Usage**: Must match the signing policy constraints
- **Extended Key Usage**: Must be appropriate for the service role
- **Validity Period**: Must not exceed policy maximum (820 days)

Invalid requests are rejected, and the Salt state fails, preventing service deployment with incorrect certificates.

**Sources**: [salt/ca/files/signing_policies.conf:1-84](), [salt/kafka/ssl.sls:16-92](), [salt/elasticsearch/ssl.sls:12-44]()

---

## Certificate Distribution Architecture

```mermaid
graph TB
    subgraph Manager["Manager Node"]
        ca_key["/etc/pki/ca.key<br/>CA Private Key"]
        ca_cert["/etc/pki/ca.crt<br/>CA Certificate"]
        ca_symlink["/opt/so/saltstack/local/salt<br/>/ca/files/ca.crt<br/>Symlink"]
        issued_certs["/etc/pki/issued_certs/<br/>Certificate Archive"]
        filebeat_symlinks["/opt/so/saltstack/local/salt<br/>/filebeat/files/<br/>filebeat.crt, filebeat.p8"]
    end
    
    subgraph Salt["Salt Infrastructure"]
        salt_master["Salt Master<br/>File Server"]
        salt_states["Salt States<br/>Certificate Generation"]
    end
    
    subgraph Minions["Minion Nodes"]
        trust_cert["/etc/pki/tls/certs/intca.crt<br/>Trusted CA"]
        service_certs["/etc/pki/service.key/crt<br/>Service Certificates"]
        filebeat_certs["/opt/so/conf/filebeat<br/>/etc/pki/filebeat.key/crt/p8"]
        signing_policies["/etc/salt/minion.d<br/>/signing_policies.conf"]
    end
    
    ca_cert --> ca_symlink
    ca_symlink --> salt_master
    filebeat_symlinks --> salt_master
    
    salt_master -->|"salt://ca/files/ca.crt"| trust_cert
    salt_master -->|"salt://filebeat/files/*"| filebeat_certs
    salt_master -->|"signing_policies.conf"| signing_policies
    
    salt_states -->|"x509.certificate_managed<br/>ca_server: manager"| service_certs
    
    salt_states -->|"copypath: /etc/pki/issued_certs/"| issued_certs
```

### Distribution Mechanisms

**CA Trust Distribution**: The CA certificate is distributed via Salt's file server to `/etc/pki/tls/certs/intca.crt` on all nodes [salt/ca/trustca.sls:13-19](). On Debian-based systems, an additional symlink is created at `/etc/ssl/certs/intca.crt` [salt/ca/trustca.sls:21-26]().

**Service Certificate Generation**: Service certificates are generated locally on each node by communicating with the Salt Master's CA server. The `ca_server` parameter [salt/kafka/ssl.sls:33,81,143]() specifies the manager node for certificate signing.

**Filebeat Certificate Distribution**: Filebeat certificates are unique in being generated on the manager and distributed via symlinks [salt/logstash/ssl.sls:197-214](). This allows sensors to receive pre-generated certificates without CA access.

**Signing Policy Distribution**: The signing policies configuration file is distributed to all nodes at `/etc/salt/minion.d/signing_policies.conf` [salt/ca/signing_policy.sls:12-15](), enabling local certificate validation.

**Sources**: [salt/ca/trustca.sls:1-27](), [salt/ca/signing_policy.sls:1-16](), [salt/logstash/ssl.sls:197-214]()

---

## File Permissions and Ownership

Certificate files use consistent permissions across the system to ensure security while allowing service access:

### Standard Permissions

| File Type | Mode | Owner | Group | User ID | Group ID |
|-----------|------|-------|-------|---------|----------|
| Private Keys | 640 | root | socore | 0 | 939 |
| Certificates | 644 | root | root | 0 | 0 |
| PKCS#8/PKCS#12 | 640 | service | socore | varies | 939 |

### Service User IDs

The following service-specific user IDs are used for certificate ownership:

| Service | User ID | Group ID | Files |
|---------|---------|----------|-------|
| Elasticsearch | 930 | 930 | `elasticsearch.key`, `elasticsearch.p12` |
| Logstash | 931 | 939 | `*.p8` files, Logstash certificates |
| Fleet | 947 | 939 | `elasticfleet-*.key/crt` |
| Kafka | 960 | 939 | `kafka*.key/crt/p12` |

Group 939 (socore) is used consistently across services to allow management utilities to access certificates when needed.

### Permission Application

Permissions are set using `file.managed` states with `replace: False` [salt/kafka/ssl.sls:46-60,98-120]() to ensure permissions are enforced without modifying file contents:

```yaml
kafka_key_perms:
  file.managed:
    - replace: False
    - name: /etc/pki/kafka.key
    - mode: 640
    - user: 960
    - group: 939
```

The `replace: False` parameter is critical—it prevents Salt from overwriting the file if it exists, only updating metadata (permissions, ownership).

**Sources**: [salt/kafka/ssl.sls:46-60,98-120](), [salt/elasticsearch/ssl.sls:46-58](), [salt/logstash/ssl.sls:50-63,180-193](), [salt/elasticfleet/ssl.sls:46-67,106-127]()

---

## Certificate Removal and Cleanup

Certificate removal is controlled by two state files:

### Service Certificate Removal

[salt/ssl/remove.sls:1-158]() removes all service certificates:

- InfluxDB certificates [salt/ssl/remove.sls:6-20]()
- Redis certificates [salt/ssl/remove.sls:22-28]()
- Filebeat certificates and directories [salt/ssl/remove.sls:30-42,79-82]()
- Registry certificates [salt/ssl/remove.sls:43-49]()
- Elasticsearch certificates [salt/ssl/remove.sls:51-62]()
- Manager SSL certificates [salt/ssl/remove.sls:63-69]()
- Fleet certificates [salt/ssl/remove.sls:71-77]()
- Kafka certificates [salt/ssl/remove.sls:83-102]()
- Elastic Fleet certificates [salt/ssl/remove.sls:103-158]()

This state is applied during certificate regeneration or system reconfiguration.

### CA Removal

[salt/ca/remove.sls:1-36]() removes the CA infrastructure, but only during `so-setup` execution:

```yaml
{% set setup_running = salt['cmd.retcode']('pgrep -x so-setup') == 0 %}
{% if setup_running %}
  # Remove CA and certificates
{% else %}
  # Show notification that state is reserved for so-setup
{% endif %}
```

This safety check [salt/ca/remove.sls:6-35]() prevents accidental CA deletion during normal operations. CA removal includes:

- CA private key `/etc/pki/ca.key` [salt/ca/remove.sls:13-15]()
- CA certificate `/etc/pki/ca.crt` [salt/ca/remove.sls:17-19]()
- Trusted CA certificate `/etc/pki/tls/certs/intca.crt` [salt/ca/remove.sls:21-23]()
- CA certificate symlink [salt/ca/remove.sls:25-27]()
- Inclusion of `ssl.remove` state [salt/ca/remove.sls:11]()

**Sources**: [salt/ssl/remove.sls:1-158](), [salt/ca/remove.sls:1-36]()

---

## Certificate Monitoring and Troubleshooting

### Certificate Expiration Monitoring

Certificates are automatically renewed when they have 7 or fewer days of validity remaining. This is configured via the `days_remaining` parameter in all certificate states [salt/kafka/ssl.sls:38,86,148]().

To manually check certificate expiration:

```bash
# Check certificate validity period
openssl x509 -in /etc/pki/kafka.crt -noout -dates

# Check days until expiration
openssl x509 -in /etc/pki/kafka.crt -noout -checkend 604800  # 7 days in seconds
```

### Manual Certificate Regeneration

To force certificate regeneration without waiting for expiration:

1. Remove the certificate file: `rm /etc/pki/service.crt`
2. Apply the relevant Salt state: `salt-call state.apply service.ssl`

The `prereq` relationship ensures the key remains valid during regeneration [salt/kafka/ssl.sls:22-25]().

### Common Issues

**Certificate/Key Mismatch**: If a service fails to start with TLS errors, verify the certificate matches the key:

```bash
# Compare key and certificate modulus
openssl rsa -in /etc/pki/service.key -noout -modulus | md5sum
openssl x509 -in /etc/pki/service.crt -noout -modulus | md5sum
# These should match
```

**CA Communication Failures**: If minions cannot reach the CA server, verify:
- Salt Master is running and accessible
- `ca_server` pillar is correctly set (typically to manager hostname)
- Network connectivity between minion and manager
- CA certificate exists at `/opt/so/saltstack/local/salt/ca/files/ca.crt` on manager

**Permission Issues**: Services may fail to read certificates if permissions are incorrect. Verify:
- Private keys are mode 640 with appropriate group ownership
- Service user is member of group 939 (socore) or has specific ownership
- SELinux contexts are correct (if SELinux is enabled)

### Certificate Archive

All issued certificates are archived on the manager at `/etc/pki/issued_certs/` [salt/ca/files/signing_policies.conf:14,28,42,56,69,83](). This directory can be used to:
- Audit certificate issuance history
- Recover from accidental deletion
- Verify certificate attributes during troubleshooting

The archive is managed by the CA signing policies and updated automatically when certificates are issued.

**Sources**: [salt/ca/files/signing_policies.conf:1-84](), [salt/kafka/ssl.sls:16-92](), [salt/ca/signing_policy.sls:7-10]()

---

# Page: Certificate Authority

# Certificate Authority

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/ca/init.sls](pillar/ca/init.sls)
- [salt/ca/files/signing_policies.conf](salt/ca/files/signing_policies.conf)
- [salt/ca/init.sls](salt/ca/init.sls)
- [salt/ca/map.jinja](salt/ca/map.jinja)
- [salt/ca/remove.sls](salt/ca/remove.sls)
- [salt/ca/server.sls](salt/ca/server.sls)
- [salt/ca/signing_policy.sls](salt/ca/signing_policy.sls)
- [salt/ca/trustca.sls](salt/ca/trustca.sls)
- [salt/elasticfleet/ssl.sls](salt/elasticfleet/ssl.sls)
- [salt/elasticsearch/ssl.sls](salt/elasticsearch/ssl.sls)
- [salt/influxdb/ssl.sls](salt/influxdb/ssl.sls)
- [salt/kafka/ssl.sls](salt/kafka/ssl.sls)
- [salt/logstash/ssl.sls](salt/logstash/ssl.sls)
- [salt/nginx/ssl.sls](salt/nginx/ssl.sls)
- [salt/redis/ssl.sls](salt/redis/ssl.sls)
- [salt/registry/ssl.sls](salt/registry/ssl.sls)
- [salt/ssl/remove.sls](salt/ssl/remove.sls)
- [salt/telegraf/ssl.sls](salt/telegraf/ssl.sls)

</details>



## Purpose and Scope

The Certificate Authority (CA) subsystem in Security Onion provides an internal Public Key Infrastructure (PKI) that generates and manages X.509 certificates for securing all inter-service communication. This document covers CA initialization, signing policies, certificate generation, format conversions, and lifecycle management.

For information about how individual services consume these certificates, see [Service Certificates](#4.2). For overall security architecture, see [Security and Certificates](#4).

**Sources:** [salt/ca/init.sls:1-13](), [salt/ca/server.sls:1-64](), [salt/ca/files/signing_policies.conf:1-84]()

## CA Initialization and Setup

The CA is initialized only on manager nodes during the initial deployment. The CA generates a self-signed root certificate with a 10-year validity period and a 4096-bit RSA private key.

```mermaid
graph TB
    Setup["so-setup<br/>Installation Process"]
    CAState["salt/ca/init.sls"]
    IsManager{"Node Role<br/>is Manager?"}
    ServerState["salt/ca/server.sls"]
    TrustState["salt/ca/trustca.sls"]
    
    CAKey["CA Private Key<br/>/etc/pki/ca.key<br/>4096-bit RSA"]
    CACert["CA Certificate<br/>/etc/pki/ca.crt<br/>10-year validity"]
    Symlink["Symlink<br/>/opt/so/saltstack/local/salt/ca/files/ca.crt"]
    TrustCert["/etc/pki/tls/certs/intca.crt<br/>Trusted CA Certificate"]
    
    Setup --> CAState
    CAState --> IsManager
    IsManager -->|Yes| ServerState
    IsManager -->|Always| TrustState
    
    ServerState --> CAKey
    CAKey --> CACert
    CACert --> Symlink
    TrustState --> TrustCert
```

**CA Certificate Generation Process**

The CA private key and certificate are created using SaltStack's x509 module with the following attributes:

| Property | Value | Purpose |
|----------|-------|---------|
| **Key Size** | 4096 bits | RSA private key strength |
| **Validity** | 3650 days (10 years) | CA certificate lifespan |
| **Common Name (CN)** | Manager hostname | Certificate identification |
| **Country (C)** | US | Subject field |
| **State (ST)** | Utah | Subject field |
| **Locality (L)** | Salt Lake City | Subject field |
| **Basic Constraints** | critical CA:true | Marks as CA certificate |
| **Key Usage** | critical cRLSign, keyCertSign | CA signing capabilities |
| **Extended Key Usage** | serverAuth, clientAuth | TLS authentication |
| **Authority Key Identifier** | keyid:always, issuer | CA key identification |

The CA key is created first with a prerequisite relationship to the certificate, ensuring the key exists before certificate generation. After creation, a symlink is established at `/opt/so/saltstack/local/salt/ca/files/ca.crt` to enable distribution via Salt's fileserver.

**Sources:** [salt/ca/server.sls:10-48](), [salt/ca/init.sls:8-12]()

## Signing Policies

Security Onion defines six signing policies, each tailored to specific service requirements. These policies control certificate attributes including key usage, extended key usage, and validity periods.

```mermaid
graph TD
    SigningConfig["signing_policies.conf<br/>/etc/salt/minion.d/"]
    
    Filebeat["filebeat<br/>Log Shipping"]
    Registry["registry<br/>Docker Registry"]
    ManagerSSL["managerssl<br/>Web UI/Nginx"]
    InfluxDB["influxdb<br/>Metrics DB"]
    ElasticFleet["elasticfleet<br/>Fleet Server"]
    Kafka["kafka<br/>Message Queue"]
    
    FilebeatAttrs["Key Usage:<br/>digitalSignature, nonRepudiation<br/>Extended: None<br/>820 days"]
    RegistryAttrs["Key Usage:<br/>critical keyEncipherment<br/>Extended: serverAuth<br/>820 days"]
    ManagerAttrs["Key Usage:<br/>critical keyEncipherment, digitalSignature<br/>Extended: serverAuth<br/>820 days"]
    InfluxAttrs["Key Usage:<br/>critical keyEncipherment<br/>Extended: serverAuth<br/>820 days"]
    FleetAttrs["Key Usage:<br/>digitalSignature, nonRepudiation<br/>Extended: None<br/>820 days"]
    KafkaAttrs["Key Usage:<br/>digitalSignature, keyEncipherment<br/>Extended: serverAuth, clientAuth<br/>820 days"]
    
    SigningConfig --> Filebeat
    SigningConfig --> Registry
    SigningConfig --> ManagerSSL
    SigningConfig --> InfluxDB
    SigningConfig --> ElasticFleet
    SigningConfig --> Kafka
    
    Filebeat --> FilebeatAttrs
    Registry --> RegistryAttrs
    ManagerSSL --> ManagerAttrs
    InfluxDB --> InfluxAttrs
    ElasticFleet --> FleetAttrs
    Kafka --> KafkaAttrs
```

**Signing Policy Configuration Table**

| Policy Name | Key Usage | Extended Key Usage | Days Valid | Primary Use Case |
|-------------|-----------|-------------------|------------|------------------|
| **filebeat** | digitalSignature, nonRepudiation | None | 820 | Logstash input encryption |
| **registry** | critical keyEncipherment | serverAuth | 820 | Docker registry TLS |
| **managerssl** | critical keyEncipherment, digitalSignature | serverAuth | 820 | Web UI reverse proxy |
| **influxdb** | critical keyEncipherment | serverAuth | 820 | InfluxDB and Telegraf TLS |
| **elasticfleet** | digitalSignature, nonRepudiation | None | 820 | Fleet server and agent communication |
| **kafka** | digitalSignature, keyEncipherment | serverAuth, clientAuth | 820 | Kafka mutual TLS authentication |

All signing policies share common attributes:
- **Signing CA**: `/etc/pki/ca.key` and `/etc/pki/ca.crt`
- **Subject Fields**: C=US, ST=Utah, L=Salt Lake City
- **Basic Constraints**: critical CA:false
- **Authority Key Identifier**: keyid, issuer:always
- **Subject Key Identifier**: hash
- **Copy Path**: `/etc/pki/issued_certs/` (stores signed certificate copies)

The `kafka` policy is unique in supporting both `serverAuth` and `clientAuth` extended key usage, enabling mutual TLS authentication where both client and server verify each other's certificates.

**Sources:** [salt/ca/files/signing_policies.conf:1-84](), [salt/ca/signing_policy.sls:1-16]()

## Certificate Generation Flow

When a service requires a certificate, Salt states orchestrate a multi-step generation process involving key creation, certificate signing by the CA, and format conversion when necessary.

```mermaid
sequenceDiagram
    participant State as "Service SSL State<br/>(e.g., kafka/ssl.sls)"
    participant X509 as "Salt x509 Module"
    participant CAServer as "CA Server<br/>(Manager Node)"
    participant OpenSSL as "openssl Command"
    participant FilePerms as "File Permissions"
    
    State->>X509: x509.private_key_managed<br/>/etc/pki/kafka.key<br/>4096-bit, new: True
    X509->>X509: Generate RSA key<br/>if not exists or prereq
    
    State->>X509: x509.certificate_managed<br/>/etc/pki/kafka.crt
    X509->>CAServer: Request certificate signing<br/>signing_policy: kafka<br/>CN: hostname<br/>subjectAltName: DNS, IP
    
    CAServer->>CAServer: Validate signing policy
    CAServer->>CAServer: Sign certificate with CA key<br/>Apply policy attributes<br/>days_valid: 820
    CAServer->>X509: Return signed certificate
    
    X509->>State: Certificate created
    
    opt Format Conversion Required
        State->>OpenSSL: openssl pkcs12 -export<br/>Create .p12 keystore<br/>Password protected
        OpenSSL->>State: /etc/pki/kafka.p12 created
    end
    
    State->>FilePerms: Set ownership<br/>user: 960, group: 939
    State->>FilePerms: Set mode: 640
```

**Certificate Generation States**

Each service implements a consistent pattern in its SSL state file:

1. **Private Key Generation** (`x509.private_key_managed`):
   - 4096-bit RSA key
   - `new: True` ensures fresh key generation
   - `prereq` relationship to certificate prevents key change unless certificate renewal
   - Retry logic: 5 attempts with 30-second intervals

2. **Certificate Request** (`x509.certificate_managed`):
   - `ca_server` points to manager node (from `CA.server` pillar)
   - `signing_policy` selects appropriate policy from signing_policies.conf
   - `CN` set to hostname
   - `subjectAltName` includes DNS names and IP addresses
   - `days_remaining: 7` triggers renewal when certificate expires within 7 days
   - `days_valid: 820` sets certificate validity period

3. **Format Conversion** (conditional `cmd.run`):
   - `onchanges` watches the private key state
   - PKCS#12 conversion: `openssl pkcs12 -export` for Java services
   - PKCS#8 conversion: `openssl pkcs8 -topk8` for Go/Python services

4. **Permission Assignment** (`file.managed`):
   - `replace: False` preserves file content
   - Sets appropriate user/group ownership
   - Mode 640 for private keys, 644 for certificates

**Example: Kafka Certificate Generation**

The Kafka service generates multiple certificate pairs for different roles:

```mermaid
graph LR
    KafkaSSL["salt/kafka/ssl.sls"]
    
    subgraph "Manager/Standalone Nodes"
        ClientKey["/etc/pki/kafka-client.key<br/>4096-bit RSA"]
        ClientCert["/etc/pki/kafka-client.crt<br/>kafka signing policy"]
    end
    
    subgraph "Manager/Receiver Nodes"
        ServerKey["/etc/pki/kafka.key<br/>4096-bit RSA"]
        ServerCert["/etc/pki/kafka.crt<br/>kafka signing policy"]
        ServerP12["/etc/pki/kafka.p12<br/>PKCS#12 keystore"]
    end
    
    subgraph "Logstash Consumer Nodes"
        LogstashKey["/etc/pki/kafka-logstash.key<br/>4096-bit RSA"]
        LogstashCert["/etc/pki/kafka-logstash.crt<br/>kafka signing policy"]
        LogstashP12["/etc/pki/kafka-logstash.p12<br/>PKCS#12 keystore"]
    end
    
    KafkaSSL --> ClientKey
    KafkaSSL --> ServerKey
    KafkaSSL --> LogstashKey
    
    ClientKey --> ClientCert
    ServerKey --> ServerCert
    ServerCert --> ServerP12
    LogstashKey --> LogstashCert
    LogstashCert --> LogstashP12
```

Different node roles receive different certificate sets based on their function:
- **Client certificates**: Used by services that produce to Kafka
- **Server certificates**: Used by Kafka brokers for mutual TLS
- **Logstash certificates**: Used by Logstash for consuming from Kafka

**Sources:** [salt/kafka/ssl.sls:16-121](), [salt/elasticsearch/ssl.sls:12-58](), [salt/logstash/ssl.sls:145-217]()

## Certificate Format Conversions

Security Onion services use different programming languages and TLS libraries that require certificates in specific formats. The CA system automatically converts certificates after generation.

```mermaid
graph TB
    PEMKey["PEM Format<br/>/etc/pki/service.key<br/>/etc/pki/service.crt"]
    
    JavaServices["Java Services<br/>Kafka<br/>Elasticsearch"]
    GoServices["Go Services<br/>Logstash<br/>Fleet"]
    NginxServices["Nginx<br/>Web UI"]
    
    PKCS12["PKCS#12 Format<br/>.p12 files<br/>Password protected"]
    PKCS8["PKCS#8 Format<br/>.p8 files<br/>Unencrypted"]
    PEMCert["PEM Format<br/>No conversion"]
    
    PEMKey --> JavaServices
    PEMKey --> GoServices
    PEMKey --> NginxServices
    
    JavaServices --> PKCS12
    GoServices --> PKCS8
    NginxServices --> PEMCert
    
    PKCS12Cmd["openssl pkcs12 -export<br/>-inkey key -in crt<br/>-out .p12<br/>-passout pass:password"]
    PKCS8Cmd["openssl pkcs8 -topk8<br/>-in key<br/>-out .p8<br/>-nocrypt"]
    
    PKCS12 -.Conversion.-> PKCS12Cmd
    PKCS8 -.Conversion.-> PKCS8Cmd
```

**Format Conversion Details**

| Format | Extension | Use Case | Conversion Command | Services |
|--------|-----------|----------|-------------------|----------|
| **PEM** | .key, .crt | Original format, Nginx, Redis | None (default) | nginx, redis, registry |
| **PKCS#12** | .p12 | Java keystore format | `openssl pkcs12 -inkey <key> -in <crt> -export -out <p12> -nodes -passout pass:<password>` | kafka, elasticsearch |
| **PKCS#8** | .p8 | Go/Python TLS libraries | `openssl pkcs8 -in <key> -topk8 -out <p8> -nocrypt` | logstash (filebeat input), elasticfleet |

**PKCS#12 Conversion Example**

For Kafka certificates, the conversion command uses the Kafka password from pillar data:

```
/usr/bin/openssl pkcs12 -inkey /etc/pki/kafka.key -in /etc/pki/kafka.crt 
  -export -out /etc/pki/kafka.p12 -nodes -passout pass:{{ kafka_password }}
```

The `-nodes` flag prevents encryption of the private key before PKCS#12 export, while `-passout` sets the PKCS#12 archive password. This state includes `onchanges` watching the key generation, ensuring conversion only occurs when keys are regenerated.

**PKCS#8 Conversion Example**

For Logstash's Filebeat input, certificates are converted to PKCS#8 format without encryption:

```
/usr/bin/openssl pkcs8 -in /etc/pki/filebeat.key -topk8 
  -out /etc/pki/filebeat.p8 -nocrypt
```

The `-nocrypt` flag creates an unencrypted PKCS#8 key, allowing Logstash to read it without additional password configuration.

**Sources:** [salt/kafka/ssl.sls:94-96](), [salt/elasticsearch/ssl.sls:41-44](), [salt/logstash/ssl.sls:45-48](), [salt/logstash/ssl.sls:175-178]()

## Certificate Lifecycle Management

Certificates automatically renew when approaching expiration and can be explicitly removed during system reconfiguration.

```mermaid
stateDiagram-v2
    [*] --> KeyGeneration: Initial Setup
    KeyGeneration --> CertRequest: Key Exists
    CertRequest --> SignedCert: CA Signs
    SignedCert --> Active: Deployed to Service
    
    Active --> CheckExpiry: Daily Check
    CheckExpiry --> Active: days_remaining > 7
    CheckExpry --> RenewalRequired: days_remaining <= 7
    
    RenewalRequired --> KeyGeneration: Generate New Key
    
    Active --> RemovalTriggered: so-setup runs ca.remove
    RemovalTriggered --> Removed: Files Deleted
    Removed --> [*]
```

**Automatic Renewal Process**

Salt's x509 module automatically checks certificate validity during state application. The `days_remaining: 7` parameter triggers renewal when a certificate expires within 7 days:

1. **State Application**: When `salt-call state.apply` runs (via cron or manual execution)
2. **Validity Check**: x509 module checks certificate expiration date
3. **Renewal Decision**: If `days_remaining <= 7`, mark certificate for renewal
4. **Key Regeneration**: The `prereq` relationship ensures a new private key generates first
5. **Certificate Request**: New certificate signed with new key
6. **Format Conversion**: Conversion states trigger via `onchanges` watching key state
7. **Service Restart**: Docker containers restart via `watch_in` relationships

**Certificate Renewal Trigger Points**

| Trigger | Frequency | Scope | Notes |
|---------|-----------|-------|-------|
| **Highstate** | During `soup` updates | All nodes | Full state application |
| **Service States** | On-demand via `so-<service>-restart` | Specific service | Targeted renewal |
| **Salt Cron** | Configurable intervals | All nodes | Periodic consistency checks |
| **Manual Execution** | Administrator action | Selected nodes | Troubleshooting |

**Certificate Removal**

The `ca.remove` state explicitly deletes all CA and service certificates. This state is restricted to execution during `so-setup` to prevent accidental removal:

```mermaid
graph TD
    RemoveState["salt/ca/remove.sls"]
    SetupCheck{"so-setup<br/>Process Running?"}
    
    RemoveCA["Remove CA Key<br/>/etc/pki/ca.key"]
    RemoveCACert["Remove CA Cert<br/>/etc/pki/ca.crt"]
    RemoveTrust["Remove Trust Cert<br/>/etc/pki/tls/certs/intca.crt"]
    RemoveSymlink["Remove Symlink<br/>/opt/so/.../ca.crt"]
    
    SSLRemove["Include ssl.remove"]
    RemoveServices["Remove All Service Certs:<br/>kafka, elasticsearch, logstash,<br/>filebeat, fleet, influxdb, etc."]
    
    RemoveState --> SetupCheck
    SetupCheck -->|Yes| RemoveCA
    SetupCheck -->|Yes| SSLRemove
    SetupCheck -->|No| Notification["Show Notification:<br/>Reserved for so-setup"]
    
    RemoveCA --> RemoveCACert
    RemoveCACert --> RemoveTrust
    RemoveTrust --> RemoveSymlink
    
    SSLRemove --> RemoveServices
```

The removal process is two-phased:
1. **CA Removal**: Deletes the root CA key, certificate, trust certificate, and distribution symlink
2. **Service Certificate Removal**: The included `ssl.remove` state deletes all service-specific certificates and converted formats

This ensures a clean slate for CA regeneration during re-initialization scenarios like changing deployment types or resetting the grid.

**Sources:** [salt/ca/remove.sls:1-36](), [salt/ssl/remove.sls:1-158](), [salt/kafka/ssl.sls:38-39](), [salt/elasticsearch/ssl.sls:34-35]()

## Trust Distribution

All nodes in a Security Onion deployment must trust the internal CA to validate certificates presented by other services. Trust distribution occurs via Salt's fileserver mechanism.

```mermaid
graph TB
    CAServer["Manager Node<br/>CA Server"]
    CACert["/etc/pki/ca.crt<br/>CA Certificate"]
    Symlink["/opt/so/saltstack/local/salt/ca/files/ca.crt<br/>Fileserver Path"]
    
    SaltFileserver["Salt Fileserver<br/>tcp/4505-4506"]
    
    subgraph "All Nodes (Managers, Sensors, Search, etc.)"
        TrustState["salt/ca/trustca.sls"]
        TrustCert["/etc/pki/tls/certs/intca.crt<br/>Trusted CA"]
        DebianSymlink["/etc/ssl/certs/intca.crt<br/>Debian Systems Only"]
        DockerRestart["Docker Service<br/>Restart on Change"]
    end
    
    CAServer --> CACert
    CACert --> Symlink
    Symlink --> SaltFileserver
    
    SaltFileserver --> TrustState
    TrustState --> TrustCert
    TrustCert --> DebianSymlink
    TrustCert --> DockerRestart
```

**Trust Establishment Process**

The `trustca.sls` state runs on all nodes regardless of role:

1. **File Management**: Salt's `file.managed` state syncs `/etc/pki/tls/certs/intca.crt` from `salt://ca/files/ca.crt`
2. **Source Resolution**: Salt resolves `salt://` paths to the fileserver running on the manager
3. **Symlink Retrieval**: The fileserver serves the symlink target at `/etc/pki/ca.crt`
4. **Local Installation**: The CA certificate is written to `/etc/pki/tls/certs/intca.crt`
5. **OS-Specific Handling**: On Debian-based systems, an additional symlink at `/etc/ssl/certs/intca.crt` accommodates different trust paths
6. **Docker Restart**: The `watch_in` relationship triggers Docker service restart to reload trust stores in all containers

**Trust Certificate Properties**

The trusted CA certificate contains:
- **Issuer**: Self-signed (issuer = subject)
- **Subject**: CN=<manager_hostname>, C=US, ST=Utah, L=Salt Lake City
- **Validity**: 10 years from generation
- **Extensions**: CA:true, keyCertSign, cRLSign

**Docker Container Trust**

All Docker containers inherit the host's trust store through volume mounts. When the CA certificate changes, Docker service restarts to propagate the new trust anchor to running containers. Individual containers then validate certificates against this trusted CA when establishing TLS connections.

**Sources:** [salt/ca/trustca.sls:1-27](), [salt/ca/server.sls:43-48](), [salt/ca/init.sls:8-12]()

## Certificate File Locations and Permissions

Security Onion maintains a standardized directory structure for certificate storage with role-based file permissions.

**Certificate Storage Hierarchy**

```
/etc/pki/
├── ca.key                          # CA private key (manager only)
├── ca.crt                          # CA certificate (manager only)
├── issued_certs/                   # Signed certificate copies
├── tls/certs/intca.crt            # Trusted CA certificate (all nodes)
│
├── kafka.key                       # Kafka server private key
├── kafka.crt                       # Kafka server certificate
├── kafka.p12                       # Kafka PKCS#12 keystore
├── kafka-client.key                # Kafka client private key
├── kafka-client.crt                # Kafka client certificate
├── kafka-logstash.key              # Kafka Logstash consumer key
├── kafka-logstash.crt              # Kafka Logstash consumer cert
├── kafka-logstash.p12              # Kafka Logstash keystore
│
├── elasticsearch.key               # Elasticsearch node key
├── elasticsearch.crt               # Elasticsearch node certificate
├── elasticsearch.p12               # Elasticsearch PKCS#12 keystore
│
├── managerssl.key                  # Nginx web UI private key
├── managerssl.crt                  # Nginx web UI certificate
│
├── filebeat.key                    # Filebeat/Logstash key
├── filebeat.crt                    # Filebeat/Logstash certificate
├── filebeat.p8                     # Filebeat PKCS#8 key
│
├── elasticfleet-server.key         # Fleet Server private key
├── elasticfleet-server.crt         # Fleet Server certificate
├── elasticfleet-agent.key          # Fleet Agent private key
├── elasticfleet-agent.crt          # Fleet Agent certificate
├── elasticfleet-agent.p8           # Fleet Agent PKCS#8 key
├── elasticfleet-logstash.key       # Fleet Logstash input key
├── elasticfleet-logstash.crt       # Fleet Logstash input cert
├── elasticfleet-logstash.p8        # Fleet Logstash input PKCS#8
├── elasticfleet-lumberjack.key     # Fleet Lumberjack key
├── elasticfleet-lumberjack.crt     # Fleet Lumberjack certificate
├── elasticfleet-lumberjack.p8      # Fleet Lumberjack PKCS#8
├── elasticfleet-kafka.key          # Fleet Kafka output key
├── elasticfleet-kafka.crt          # Fleet Kafka output certificate
│
├── influxdb.key                    # InfluxDB private key
├── influxdb.crt                    # InfluxDB certificate
├── telegraf.key                    # Telegraf private key
├── telegraf.crt                    # Telegraf certificate
│
├── registry.key                    # Docker registry private key
└── registry.crt                    # Docker registry certificate
```

**File Permissions Table**

| File Type | Mode | User | Group | GID | Purpose |
|-----------|------|------|-------|-----|---------|
| **Private Keys (.key)** | 640 | varies | socore | 939 | Service access to private key |
| **Certificates (.crt)** | 640-644 | varies | socore | 939 | Certificate readable by service |
| **CA Private Key** | 640 | root | socore | 939 | Restricted CA key access |
| **PKCS#12 (.p12)** | 640 | service | socore | 939 | Java keystore files |
| **PKCS#8 (.p8)** | 640 | service | socore | 939 | Logstash key files |
| **Trust Certificate** | 644 | root | root | 0 | System-wide trust |

**Service-Specific Ownership**

Different services run as different UIDs/GIDs, requiring appropriate certificate ownership:

| Service | UID | GID | Files Owned |
|---------|-----|-----|-------------|
| **Kafka** | 960 | 939 | kafka*.key, kafka*.crt, kafka*.p12 |
| **Elasticsearch** | varies | 930 | elasticsearch.key, elasticsearch.crt, elasticsearch.p12 |
| **Logstash** | 931 | 939 | filebeat.p8, elasticfleet-*.p8 |
| **Fleet** | 947 | 939 | elasticfleet-server.*, elasticfleet-agent.* |
| **Nginx** | root | 939 | managerssl.key, managerssl.crt |

The `socore` group (GID 939) serves as the common group for all certificates, allowing multiple services to read the CA certificate and shared resources while maintaining individual ownership of service-specific private keys.

**Sources:** [salt/kafka/ssl.sls:46-60](), [salt/elasticsearch/ssl.sls:46-58](), [salt/logstash/ssl.sls:50-72](), [salt/elasticfleet/ssl.sls:46-67](), [salt/nginx/ssl.sls:72-78]()

## CA Server Configuration

The CA server runs only on manager nodes and responds to certificate signing requests from minions. The CA configuration is minimal but critical to the entire PKI infrastructure.

```mermaid
graph TB
    PillarData["pillar/ca/init.sls<br/>ca.server: hostname"]
    MapJinja["salt/ca/map.jinja<br/>CA variable"]
    
    subgraph "Manager Node"
        SigningPolicies["/etc/salt/minion.d/signing_policies.conf<br/>Policy Definitions"]
        CAKey["/etc/pki/ca.key<br/>Signing Key"]
        CACert["/etc/pki/ca.crt<br/>CA Certificate"]
        IssuedCerts["/etc/pki/issued_certs/<br/>Signed Certificate Copies"]
    end
    
    subgraph "Minion Node"
        ServiceState["Service SSL State<br/>(e.g., kafka/ssl.sls)"]
        X509Module["x509.certificate_managed<br/>ca_server: CA.server"]
        Request["Certificate Signing Request<br/>CN, SANs, Policy"]
    end
    
    Response["Signed Certificate<br/>Returned to Minion"]
    
    PillarData --> MapJinja
    MapJinja --> X509Module
    
    ServiceState --> X509Module
    X509Module --> Request
    
    Request --> SigningPolicies
    SigningPolicies --> CAKey
    CAKey --> CACert
    CACert --> Response
    Response --> IssuedCerts
    Response --> X509Module
```

**CA Server Resolution**

All certificate-requesting states reference the CA server via `{{ CA.server }}`, which resolves through the pillar data hierarchy:

1. **Pillar Definition**: `pillar/ca/init.sls` defines the `ca.server` key (typically empty or set to manager hostname)
2. **Map Jinja**: `salt/ca/map.jinja` reads pillar data and creates the `CA` dictionary
3. **State Templates**: Service SSL states include `from 'ca/map.jinja' import CA`
4. **CA Server Reference**: States use `ca_server: {{ CA.server }}` in certificate_managed declarations

When `ca.server` is empty or unset, Salt's x509 module defaults to contacting the master, which in Security Onion is always the manager node.

**Signing Request Validation**

When a minion requests certificate signing, the CA server performs validation:

1. **Policy Lookup**: Verify the requested `signing_policy` exists in `signing_policies.conf`
2. **Minion Authorization**: Check that the minion's ID matches the policy's `minions` pattern (typically `'*'`)
3. **Attribute Validation**: Ensure requested attributes (CN, SANs) don't violate policy constraints
4. **Key Verification**: Confirm the CSR is signed with the minion's private key
5. **Certificate Generation**: Create certificate with policy-defined attributes and CA signature
6. **Copy Creation**: Store a copy in `/etc/pki/issued_certs/` as specified by policy `copypath`

This validation ensures that only authorized minions can request certificates and that all certificates conform to their designated policies.

**Sources:** [pillar/ca/init.sls:1-2](), [salt/ca/map.jinja:1-3](), [salt/ca/signing_policy.sls:1-16](), [salt/kafka/ssl.sls:33-34]()

---

# Page: Service Certificates

# Service Certificates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/ca/init.sls](pillar/ca/init.sls)
- [salt/ca/files/signing_policies.conf](salt/ca/files/signing_policies.conf)
- [salt/ca/init.sls](salt/ca/init.sls)
- [salt/ca/map.jinja](salt/ca/map.jinja)
- [salt/ca/remove.sls](salt/ca/remove.sls)
- [salt/ca/server.sls](salt/ca/server.sls)
- [salt/ca/signing_policy.sls](salt/ca/signing_policy.sls)
- [salt/ca/trustca.sls](salt/ca/trustca.sls)
- [salt/elasticfleet/ssl.sls](salt/elasticfleet/ssl.sls)
- [salt/elasticsearch/ssl.sls](salt/elasticsearch/ssl.sls)
- [salt/influxdb/ssl.sls](salt/influxdb/ssl.sls)
- [salt/kafka/ssl.sls](salt/kafka/ssl.sls)
- [salt/logstash/ssl.sls](salt/logstash/ssl.sls)
- [salt/nginx/ssl.sls](salt/nginx/ssl.sls)
- [salt/redis/ssl.sls](salt/redis/ssl.sls)
- [salt/registry/ssl.sls](salt/registry/ssl.sls)
- [salt/ssl/remove.sls](salt/ssl/remove.sls)
- [salt/telegraf/ssl.sls](salt/telegraf/ssl.sls)

</details>



## Purpose and Scope

This document describes the service-specific certificates generated by Security Onion's PKI infrastructure. Each service receives TLS certificates for encrypting network communications and, in some cases, mutual authentication. For information about the Certificate Authority itself and trust distribution, see [Certificate Authority](#4.1).

This page covers:
- Certificate signing policies and their cryptographic requirements
- Service-specific certificate generation patterns
- Certificate format conversions (PKCS#12, PKCS#8, PEM)
- Renewal mechanisms and lifecycle management
- File permissions and ownership per service

---

## Signing Policies

Security Onion defines six signing policies that dictate certificate properties for different service categories. Each policy specifies key usage, extended key usage, validity period, and cryptographic constraints.

### Policy Definitions

```mermaid
graph TB
    subgraph "Signing Policies"
        filebeat["filebeat<br/>Digital Signature<br/>Non-repudiation"]
        registry["registry<br/>Key Encipherment<br/>serverAuth"]
        managerssl["managerssl<br/>Key Encipherment + Digital Signature<br/>serverAuth"]
        influxdb["influxdb<br/>Key Encipherment<br/>serverAuth"]
        elasticfleet["elasticfleet<br/>Digital Signature<br/>Non-repudiation"]
        kafka["kafka<br/>Digital Signature + Key Encipherment<br/>serverAuth + clientAuth"]
    end
    
    subgraph "Service Applications"
        fb[Filebeat/Logstash]
        reg[Docker Registry]
        nginx[Nginx/Web UI]
        inf[InfluxDB/Telegraf]
        fleet[Fleet Server/Agents]
        kaf[Kafka Brokers/Clients]
    end
    
    filebeat --> fb
    registry --> reg
    managerssl --> nginx
    influxdb --> inf
    elasticfleet --> fleet
    kafka --> kaf
```

| Policy | Key Usage | Extended Key Usage | Supports Mutual TLS |
|--------|-----------|-------------------|---------------------|
| `filebeat` | digitalSignature, nonRepudiation | None | No |
| `registry` | critical keyEncipherment | serverAuth | No |
| `managerssl` | critical keyEncipherment digitalSignature | serverAuth | No |
| `influxdb` | critical keyEncipherment | serverAuth | No |
| `elasticfleet` | digitalSignature, nonRepudiation | None | No |
| `kafka` | digitalSignature, keyEncipherment | serverAuth, clientAuth | Yes |

All policies use:
- **Validity Period**: 820 days
- **Renewal Threshold**: 7 days remaining
- **Key Size**: 4096-bit RSA (generated by individual states)
- **CA**: Issued by Security Onion's internal CA at `/etc/pki/ca.crt`

**Sources**: [salt/ca/files/signing_policies.conf:1-84]()

---

## Certificate Generation Pattern

Each service follows a standard pattern managed through Salt states. The workflow ensures idempotent certificate generation with proper renewal timing.

### Standard Certificate Lifecycle

```mermaid
sequenceDiagram
    participant State as Salt State
    participant Minion as salt-minion
    participant CA as CA Server
    participant FS as Filesystem
    
    State->>Minion: x509.private_key_managed
    Minion->>FS: Generate 4096-bit RSA key
    
    State->>Minion: x509.certificate_managed
    Minion->>CA: Request certificate signing
    Note over Minion,CA: Includes CN, subjectAltName, signing_policy
    CA->>CA: Sign with CA key (/etc/pki/ca.key)
    CA->>Minion: Return signed certificate
    Minion->>FS: Write certificate
    
    opt Format Conversion Required
        State->>Minion: cmd.run (openssl)
        Minion->>FS: Convert to PKCS#12 or PKCS#8
    end
    
    State->>Minion: file.managed (permissions)
    Minion->>FS: Set ownership and mode
    
    Note over State,FS: Certificate valid for 820 days
    Note over State,FS: Renewal begins at 7 days remaining
```

### Common Parameters

Every certificate generation state includes:
- **Key Generation**: 4096-bit RSA with backup enabled
- **CN (Common Name)**: Node hostname from `GLOBALS.hostname`
- **subjectAltName**: DNS hostname and IP address
- **CA Server**: Retrieved from pillar via `CA.server`
- **Retry Logic**: 5 attempts with 30-second intervals
- **Timeout**: 30 seconds for CA communication
- **Prerequisite Check**: Key regeneration triggers certificate renewal

**Sources**: [salt/kafka/ssl.sls:16-44](), [salt/elasticsearch/ssl.sls:12-40](), [salt/nginx/ssl.sls:35-68]()

---

## Service-Specific Certificates

### Kafka Certificates

Kafka requires three certificate types for different communication patterns:

```mermaid
graph LR
    subgraph "Kafka Certificate Types"
        server["kafka.crt/kafka.key<br/>Server Certificate<br/>PKCS#12 Format"]
        client["kafka-client.crt/kafka-client.key<br/>Client Certificate<br/>PEM Format"]
        logstash["kafka-logstash.crt/kafka-logstash.key<br/>Logstash Client<br/>PKCS#12 Format"]
    end
    
    subgraph "Roles"
        manager["Manager/Standalone<br/>Receiver"]
        searchnode["Search Node<br/>Manager Search"]
    end
    
    server --> manager
    client --> manager
    logstash --> manager
    logstash --> searchnode
```

#### kafka.crt (Server Certificate)
- **Generated On**: Manager, Standalone, Receiver nodes
- **Signing Policy**: `kafka` (supports serverAuth and clientAuth)
- **Format**: PEM + PKCS#12 conversion
- **Conversion**: `openssl pkcs12 -inkey /etc/pki/kafka.key -in /etc/pki/kafka.crt -export -out /etc/pki/kafka.p12 -nodes -passout pass:{{ kafka_password }}`
- **Ownership**: User 960 (Kafka), Group 939 (socore)
- **Permissions**: 640

#### kafka-client.crt (Client Certificate)
- **Generated On**: Manager, Standalone, Manager Search nodes
- **Format**: PEM only
- **Use Case**: SOC and other services connecting to Kafka
- **Ownership**: User 960, Group 939
- **Permissions**: 640

#### kafka-logstash.crt (Logstash Consumer)
- **Generated On**: Standalone, Manager Search, Search Node, Manager
- **Format**: PEM + PKCS#12 conversion
- **Use Case**: Logstash consuming from Kafka topics
- **Ownership**: User 931 (Logstash), Group 939
- **Permissions**: 640

**Sources**: [salt/kafka/ssl.sls:15-184]()

---

### Elasticsearch Certificates

Elasticsearch uses certificates for node-to-node communication and HTTP API encryption.

- **Certificate Path**: `/etc/pki/elasticsearch.crt`, `/etc/pki/elasticsearch.key`
- **PKCS#12 Path**: `/etc/pki/elasticsearch.p12`
- **Signing Policy**: `registry` (keyEncipherment, serverAuth)
- **Generated On**: All nodes with Elasticsearch role
- **Format Conversion**: `openssl pkcs12 -inkey /etc/pki/elasticsearch.key -in /etc/pki/elasticsearch.crt -export -out /etc/pki/elasticsearch.p12 -nodes -passout pass:`
- **Ownership**: Group 930 (Elasticsearch)
- **Permissions**: 640
- **Usage**: Configured in `elasticsearch.yml` for transport and HTTP TLS

**Sources**: [salt/elasticsearch/ssl.sls:11-59]()

---

### Logstash Certificates

Logstash requires multiple certificates for different input types, with PKCS#8 format for Go-based agents.

```mermaid
graph TB
    subgraph "Logstash Certificate Types"
        filebeat_cert["/etc/pki/filebeat.crt<br/>/etc/pki/filebeat.p8<br/>Filebeat Input"]
        filebeat_conf["/opt/so/conf/filebeat/etc/pki/filebeat.crt<br/>/opt/so/conf/filebeat/etc/pki/filebeat.p8<br/>Filebeat Client"]
        fleet_logstash["/etc/pki/elasticfleet-logstash.crt<br/>/etc/pki/elasticfleet-logstash.p8<br/>Fleet Agent Input"]
        fleet_lumberjack["/etc/pki/elasticfleet-lumberjack.crt<br/>/etc/pki/elasticfleet-lumberjack.p8<br/>Lumberjack Protocol"]
    end
    
    subgraph "Distribution"
        symlinks["/opt/so/saltstack/local/salt/filebeat/files/<br/>Symlinks for Minion Distribution"]
    end
    
    filebeat_cert --> symlinks
```

#### Filebeat Input Certificate (`/etc/pki/filebeat.crt`)
- **Generated On**: Manager, Standalone, Heavy Node, Receiver
- **Signing Policy**: `filebeat`
- **Format Conversion**: `openssl pkcs8 -in /etc/pki/filebeat.key -topk8 -out /etc/pki/filebeat.p8 -nocrypt`
- **Ownership**: Key - Group 939, P8 - User 931/Group 939
- **Permissions**: 640
- **Distribution**: Manager creates symlinks at `/opt/so/saltstack/local/salt/filebeat/files/` for Salt file server distribution

#### Filebeat Client Certificate (`/opt/so/conf/filebeat/etc/pki/filebeat.crt`)
- **Generated On**: All node types except pure managers
- **Use Case**: Filebeat container client authentication
- **Format Conversion**: PKCS#8 conversion for Logstash compatibility
- **Ownership**: Key - Group 939, P8 - User 931/Group 939
- **Permissions**: 640

#### ElasticFleet-Logstash Certificate
- **Generated On**: Manager, Fleet, Receiver (not Heavy Node)
- **Signing Policy**: `elasticfleet`
- **subjectAltName**: Includes custom FQDNs from `ELASTICFLEETMERGED.config.server.custom_fqdn`
- **Format Conversion**: PKCS#8 for Elastic Agent compatibility
- **Ownership**: User 931 (Logstash), Group 939
- **Permissions**: 640

#### ElasticFleet-Lumberjack Certificate
- **Generated On**: Manager, Fleet, Heavy Node, Receiver
- **Signing Policy**: `elasticfleet`
- **CN**: Uses node IP address (not hostname)
- **Format Conversion**: PKCS#8
- **Use Case**: Lumberjack protocol for fleet agent data forwarding
- **Ownership**: User 931, Group 939
- **Permissions**: 640

**Sources**: [salt/logstash/ssl.sls:12-287]()

---

### Fleet Server Certificates

Fleet Server uses multiple certificates for server operation and agent outputs.

```mermaid
graph TB
    subgraph "Fleet Certificate Types"
        server["/etc/pki/elasticfleet-server.crt<br/>Fleet Server HTTPS"]
        agent["/etc/pki/elasticfleet-agent.crt<br/>/etc/pki/elasticfleet-agent.p8<br/>Agent Client Auth"]
        kafka_fleet["/etc/pki/elasticfleet-kafka.crt<br/>Kafka Output"]
    end
    
    subgraph "Generated On"
        manager_fleet["Manager/Standalone<br/>Fleet Node"]
        all_fleet["Manager/Fleet/Heavy/Receiver"]
        manager_only["Manager/Standalone<br/>Manager Search"]
    end
    
    server --> manager_fleet
    agent --> all_fleet
    kafka_fleet --> manager_only
```

#### elasticfleet-server.crt (Fleet Server Certificate)
- **Generated On**: Manager, Standalone, Fleet (not Heavy Node or Receiver)
- **Signing Policy**: `elasticfleet`
- **subjectAltName**: `DNS:{{ GLOBALS.hostname }},DNS:{{ GLOBALS.url_base }},IP:{{ GLOBALS.node_ip }}` plus custom FQDNs
- **Ownership**: User 947 (Fleet), Group 939
- **Permissions**: 640
- **Use Case**: Fleet Server HTTPS endpoint for agent enrollment

#### elasticfleet-agent.crt (Agent Client Certificate)
- **Generated On**: Manager, Standalone, Fleet, Heavy Node, Receiver
- **Signing Policy**: `elasticfleet`
- **Format Conversion**: PKCS#8 for agent client authentication
- **Ownership**: User 947, Group 939
- **Permissions**: 640
- **Use Case**: Mutual TLS authentication to Logstash outputs

#### elasticfleet-kafka.crt (Kafka Output Certificate)
- **Generated On**: Manager, Standalone, Manager Search
- **Signing Policy**: `kafka` (serverAuth + clientAuth)
- **Ownership**: User 947, Group 939
- **Permissions**: 640
- **Use Case**: Fleet agents writing to Kafka topics

**Sources**: [salt/elasticfleet/ssl.sls:12-179]()

---

### Web Interface Certificate (managerssl.crt)

The Nginx reverse proxy uses the `managerssl` certificate for HTTPS access to the web interface.

- **Certificate Path**: `/etc/pki/managerssl.crt`, `/etc/pki/managerssl.key`
- **Signing Policy**: `managerssl` (keyEncipherment + digitalSignature, serverAuth)
- **Generated On**: Manager, Standalone, Manager Search (not Fleet nodes)
- **subjectAltName**: `DNS:{{ GLOBALS.hostname }}, IP:{{ GLOBALS.node_ip }}, DNS:{{ GLOBALS.url_base }}`
- **Ownership**: Key - Group 939
- **Permissions**: Key 640, Certificate 644
- **Custom Certificate**: Can be replaced via SOC UI by setting `NGINXMERGED.ssl.replace_cert` and providing files at `salt://nginx/ssl/ssl.key` and `salt://nginx/ssl/ssl.crt`
- **Container Watch**: Changes trigger `so-nginx` container restart

**Sources**: [salt/nginx/ssl.sls:12-79]()

---

### Docker Registry Certificate

The Docker registry requires a certificate for secure image distribution.

- **Certificate Path**: `/etc/pki/registry.crt`, `/etc/pki/registry.key`
- **Signing Policy**: `registry` (critical keyEncipherment, serverAuth)
- **Generated On**: All nodes (for pulling images)
- **CN**: Manager hostname (`GLOBALS.manager`)
- **subjectAltName**: `DNS:{{ GLOBALS.manager }}, IP:{{ GLOBALS.manager_ip }}`
- **Ownership**: Key - Group 939
- **Permissions**: Key 640
- **Cleanup Logic**: States remove directory if it exists at key/cert paths before generation (prevents directory-file conflicts)
- **Retry Logic**: 15 attempts with 10-second intervals (more lenient than other certificates)

**Sources**: [salt/registry/ssl.sls:14-70]()

---

### Monitoring Certificates

#### InfluxDB Certificate
- **Certificate Path**: `/etc/pki/influxdb.crt`, `/etc/pki/influxdb.key`
- **Signing Policy**: `influxdb` (critical keyEncipherment, serverAuth)
- **Generated On**: Manager nodes only
- **Ownership**: Key - Group 939
- **Permissions**: Key 640
- **Use Case**: InfluxDB HTTPS API for metrics storage

#### Telegraf Certificate
- **Certificate Path**: `/etc/pki/telegraf.crt`, `/etc/pki/telegraf.key`
- **Signing Policy**: `influxdb` (reuses influxdb policy)
- **Generated On**: All nodes (for metrics collection)
- **Ownership**: Key - Group 939
- **Permissions**: Key 640
- **Legacy Cleanup**: Versions prior to 2.4.220 used `influxdb.crt` on minions; these are removed if found on non-manager nodes

**Sources**: [salt/influxdb/ssl.sls:11-48](), [salt/telegraf/ssl.sls:11-58]()

---

### Redis Certificate

- **Certificate Path**: `/etc/pki/redis.crt`, `/etc/pki/redis.key`
- **Signing Policy**: `registry` (reuses registry policy)
- **Generated On**: Nodes with Redis role (typically standalone/manager)
- **Ownership**: Key - Group 939
- **Permissions**: Key 640
- **Use Case**: TLS encryption for Redis pub/sub communication

**Sources**: [salt/redis/ssl.sls:11-47]()

---

## Certificate Format Conversions

Security Onion performs format conversions to ensure compatibility with different service implementations.

### Conversion Types

```mermaid
graph LR
    subgraph "PEM (Default)"
        pem_key["Private Key<br/>PKCS#1/PKCS#8"]
        pem_cert["Certificate<br/>X.509 PEM"]
    end
    
    subgraph "Conversions"
        pkcs12["PKCS#12 Keystore<br/>Java Services<br/>(Kafka, Elasticsearch)"]
        pkcs8["PKCS#8 Key<br/>Go Services<br/>(Elastic Agent, Logstash)"]
    end
    
    pem_key --> pkcs12
    pem_cert --> pkcs12
    pem_key --> pkcs8
```

### PKCS#12 Conversion (Java Services)

Used by Kafka and Elasticsearch for keystore/truststore management.

**Command Pattern**:
```bash
openssl pkcs12 -inkey <key.key> -in <cert.crt> -export -out <output.p12> -nodes -passout pass:<password>
```

**Services**:
- **Kafka**: `/etc/pki/kafka.p12`, `/etc/pki/kafka-logstash.p12`
  - Password: `{{ kafka_password }}` from pillar
- **Elasticsearch**: `/etc/pki/elasticsearch.p12`
  - Password: Empty string (no password)

**Trigger**: Conversion runs on key changes via `onchanges` watch

**Sources**: [salt/kafka/ssl.sls:93-97](), [salt/elasticsearch/ssl.sls:41-44]()

### PKCS#8 Conversion (Go/Python Services)

Used by Elastic Agent, Logstash, and other services requiring PKCS#8 format.

**Command Pattern**:
```bash
openssl pkcs8 -in <key.key> -topk8 -out <output.p8> -nocrypt
```

**Services**:
- **Filebeat**: `/etc/pki/filebeat.p8`, `/opt/so/conf/filebeat/etc/pki/filebeat.p8`
- **Fleet Agent**: `/etc/pki/elasticfleet-agent.p8`
- **Fleet Logstash**: `/etc/pki/elasticfleet-logstash.p8`
- **Fleet Lumberjack**: `/etc/pki/elasticfleet-lumberjack.p8`

**Trigger**: Conversion runs on key changes via `onchanges` watch

**Sources**: [salt/logstash/ssl.sls:45-48](), [salt/elasticfleet/ssl.sls:101-104]()

---

## File Permissions and Ownership

Certificate files use specific UIDs and GIDs to ensure proper access control. The `socore` group (939) provides read access across services.

### Permission Matrix

| Service | UID | GID | Username | Key Mode | Cert Mode |
|---------|-----|-----|----------|----------|-----------|
| Elasticsearch | - | 930 | elasticsearch | 640 | - |
| Logstash | 931 | 939 | logstash | 640 | 640 |
| Fleet | 947 | 939 | sofleet | 640 | 640 |
| Kafka | 960 | 939 | kafka | 640 | 640 |
| Nginx | - | 939 | socore | 640 | 644 |
| General | - | 939 | socore | 640 | - |

### Permission Application Pattern

Salt states use `file.managed` with `replace: False` to set permissions without modifying file content:

```yaml
<service>_key_perms:
  file.managed:
    - replace: False
    - name: /etc/pki/<service>.key
    - mode: 640
    - group: 939
```

This pattern ensures:
1. Permissions are enforced on every state application
2. Certificate content is not overwritten
3. Ownership can be set separately for different file types (key vs. P8 vs. P12)

**Sources**: [salt/kafka/ssl.sls:98-121](), [salt/elasticsearch/ssl.sls:46-58]()

---

## Certificate Renewal

Certificates automatically renew when they have 7 or fewer days remaining until expiration.

### Renewal Mechanism

```mermaid
sequenceDiagram
    participant Salt as Salt Highstate
    participant Minion as salt-minion
    participant CA as CA Server
    
    Salt->>Minion: x509.certificate_managed
    Minion->>Minion: Check days_remaining
    
    alt Days Remaining <= 7
        Minion->>CA: Request new certificate
        CA->>CA: Sign with same policy
        CA->>Minion: Return new certificate
        Minion->>Minion: Backup old certificate
        Minion->>Minion: Write new certificate
        
        opt Format Conversion Needed
            Minion->>Minion: Trigger onchanges for conversion
            Minion->>Minion: Regenerate PKCS#12/PKCS#8
        end
        
        opt Container Watch Configured
            Minion->>Minion: Trigger container restart
        end
    else Days Remaining > 7
        Minion->>Minion: No action required
    end
```

### Renewal Parameters

- **Trigger**: `days_remaining: 7` in certificate state
- **Backup**: Previous certificate backed up with timestamp
- **Validity**: New certificate valid for 820 days
- **Cascade**: Key renewal (via `prereq`) triggers certificate renewal
- **Format Sync**: PKCS#12/PKCS#8 conversions triggered via `onchanges` watch

### Service Restart Triggers

Some services watch certificate changes:
- **Nginx**: `watch_in: - docker_container: so-nginx` triggers container restart
- **Other Services**: Typically reload certificates without restart (monitored via file mounts)

**Sources**: [salt/nginx/ssl.sls:48-68](), [salt/kafka/ssl.sls:38-44]()

---

## Certificate Distribution

Certificates are distributed through multiple mechanisms depending on the use case.

### Distribution Methods

```mermaid
graph TB
    subgraph "CA Certificate"
        ca_file["/etc/pki/ca.crt<br/>Manager Node"]
        ca_symlink["/opt/so/saltstack/local/salt/ca/files/ca.crt<br/>Salt File Server"]
        ca_trust["/etc/pki/tls/certs/intca.crt<br/>All Nodes"]
    end
    
    subgraph "Filebeat Certificates"
        fb_etc["/etc/pki/filebeat.crt<br/>filebeat.p8<br/>Manager"]
        fb_symlinks["/opt/so/saltstack/local/salt/filebeat/files/<br/>filebeat.crt<br/>filebeat.p8"]
        fb_minion["/opt/so/conf/filebeat/etc/pki/<br/>On Minions"]
    end
    
    ca_file --> ca_symlink
    ca_symlink --> ca_trust
    
    fb_etc --> fb_symlinks
    fb_symlinks --> fb_minion
```

### CA Certificate Distribution

1. **Manager Generation**: CA certificate created at `/etc/pki/ca.crt` on manager
2. **Symlink Creation**: Symlink created at `/opt/so/saltstack/local/salt/ca/files/ca.crt`
3. **File Server Distribution**: Salt serves file via `salt://ca/files/ca.crt`
4. **Minion Installation**: All minions retrieve and install to `/etc/pki/tls/certs/intca.crt`

**Sources**: [salt/ca/server.sls:43-48](), [salt/ca/trustca.sls:12-19]()

### Filebeat Certificate Distribution

1. **Manager Generation**: Certificates created at `/etc/pki/filebeat.crt` and `/etc/pki/filebeat.p8`
2. **Symlink Creation**: Symlinks created in `/opt/so/saltstack/local/salt/filebeat/files/`
3. **Minion Retrieval**: Minions pull via Salt file server
4. **Local Generation**: Each node also generates its own certificate at `/opt/so/conf/filebeat/etc/pki/` for client authentication

**Sources**: [salt/logstash/ssl.sls:195-215]()

---

## Certificate Cleanup

The `ssl.remove` state removes all service certificates during node reinitialization or decommissioning.

### Removed Certificates

```yaml
# Core Service Certificates
- /etc/pki/influxdb.{key,crt}
- /etc/pki/telegraf.{key,crt}
- /etc/pki/redis.{key,crt}
- /etc/pki/filebeat.{key,crt,p8}
- /etc/pki/registry.{key,crt}
- /etc/pki/elasticsearch.{key,crt,p12}
- /etc/pki/managerssl.{key,crt}

# Kafka Certificates
- /etc/pki/kafka.{key,crt}
- /etc/pki/kafka-logstash.{key,crt,p12}

# Fleet Certificates
- /etc/pki/fleet.{key,crt}
- /etc/pki/elasticfleet-server.{key,crt}
- /etc/pki/elasticfleet-agent.{key,crt,p8}
- /etc/pki/elasticfleet-kafka.{key,crt}
- /etc/pki/elasticfleet-logstash.{key,crt,p8}
- /etc/pki/elasticfleet-lumberjack.{key,crt,p8}

# Distribution Directories
- /opt/so/saltstack/local/salt/filebeat/files/
- /opt/so/conf/filebeat/etc/pki/
```

**Usage**: Invoked during `so-setup` execution via `ca.remove` state

**Sources**: [salt/ssl/remove.sls:1-158](), [salt/ca/remove.sls:1-36]()

---

## Role-Based Certificate Matrix

The following table shows which certificates are generated on each node role:

| Certificate | Manager | Standalone | Search | Heavy | Sensor | Fleet | Receiver |
|-------------|---------|-----------|--------|-------|--------|-------|----------|
| elasticsearch | ✓ | ✓ | ✓ | ✓ | - | - | - |
| kafka | ✓ | ✓ | - | - | - | - | ✓ |
| kafka-client | ✓ | ✓ | - | - | - | - | - |
| kafka-logstash | ✓ | ✓ | ✓ | ✓ | - | - | - |
| managerssl | ✓ | ✓ | - | - | - | - | - |
| registry | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| influxdb | ✓ | ✓ | - | - | - | - | - |
| telegraf | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| redis | ✓ | ✓ | - | - | - | - | - |
| filebeat (server) | ✓ | ✓ | - | ✓ | - | - | ✓ |
| filebeat (client) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| elasticfleet-server | ✓ | ✓ | - | - | - | ✓ | - |
| elasticfleet-agent | ✓ | ✓ | - | ✓ | - | ✓ | ✓ |
| elasticfleet-kafka | ✓ | ✓ | - | - | - | - | - |
| elasticfleet-logstash | ✓ | ✓ | - | - | - | ✓ | ✓ |
| elasticfleet-lumberjack | ✓ | ✓ | - | ✓ | - | ✓ | ✓ |

**Sources**: [salt/kafka/ssl.sls:15-184](), [salt/elasticsearch/ssl.sls:6-66](), [salt/logstash/ssl.sls:12-287](), [salt/elasticfleet/ssl.sls:12-179]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/top.sls](pillar/top.sls)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



## Purpose and Scope

This document describes Security Onion's Docker-based container infrastructure, including the local registry architecture, image verification process, container deployment mechanisms, and volume management. For information about specific containerized services, see their respective state documentation. For orchestration of containers via Salt, see [Configuration Management (Salt)](#3).

---

## Overview

Security Onion runs all services as Docker containers managed through Salt states. The system maintains a local Docker registry on manager nodes to serve images to distributed deployments and airgap installations. All images are cryptographically verified before deployment.

**Key Components:**
- **Local Registry**: Hostname-based registry at port 5000
- **Image Source**: GitHub Container Registry (`ghcr.io/security-onion-solutions`)
- **Verification**: GPG signature validation for all images
- **Deployment**: Salt state-driven container lifecycle management
- **Storage**: Standardized volume bindings for configuration and data

**Sources:** [salt/common/tools/sbin/so-image-common:11-12](), [setup/so-functions:988-1007]()

---

## Docker Registry Architecture

```mermaid
graph TB
    subgraph "External Sources"
        GHCR["ghcr.io/security-onion-solutions"]
        SIGSERVER["sigs.securityonion.net"]
        KEYSOURCE["GitHub KEYS file"]
    end
    
    subgraph "Manager Node"
        DOWNLOAD["Image Download Process"]
        VERIFY["GPG Signature Verification"]
        LOCALREG["Local Docker Registry<br/>hostname:5000"]
        REGSTORE["/nsm/docker-registry/docker/"]
        REGCONTAINER["so-dockerregistry container"]
    end
    
    subgraph "Grid Nodes"
        SENSOR["Sensor Nodes"]
        SEARCH["Search Nodes"]
        HEAVY["Heavy Nodes"]
        FLEET["Fleet Nodes"]
    end
    
    GHCR -->|"docker pull"| DOWNLOAD
    SIGSERVER -->|".sig files"| VERIFY
    KEYSOURCE -->|"Public Key"| VERIFY
    DOWNLOAD --> VERIFY
    VERIFY -->|"docker tag"| LOCALREG
    VERIFY -->|"docker push"| LOCALREG
    LOCALREG --> REGCONTAINER
    REGCONTAINER --> REGSTORE
    
    LOCALREG -->|"Pull images"| SENSOR
    LOCALREG -->|"Pull images"| SEARCH
    LOCALREG -->|"Pull images"| HEAVY
    LOCALREG -->|"Pull images"| FLEET
```

### Registry Seeding

During installation, the manager node establishes the local registry through `docker_seed_registry()`:

1. **Extract Pre-staged Images** (ISO/airgap): If `/nsm/docker-registry/docker/registry.tar` exists, extract to registry directory
2. **Download Images** (network): Call `update_docker_containers()` with `netinstall` type
3. **Registry Container**: Deploy `so-dockerregistry` container via `registry` Salt state

The registry serves as the single source of truth for all container images in the deployment.

**Sources:** [setup/so-functions:988-1007](), [setup/so-setup:792-796]()

---

## Container Images and Versioning

### Image Naming Convention

```
hostname:5000/security-onion-solutions/so-<service>:<version>[-<suffix>]
```

**Components:**
- `hostname:5000`: Local registry endpoint
- `security-onion-solutions`: Organization namespace
- `so-<service>`: Service-specific container name
- `<version>`: Security Onion version or Elasticsearch version
- `<suffix>`: Optional tag suffix (e.g., for airgap)

### Container Inventory by Node Type

```mermaid
graph LR
    subgraph "Container Lists"
        IMPORT["Import Node Containers"]
        STANDARD["Standard Node Containers"]
    end
    
    subgraph "Import Node (so-import)"
        I1["so-elasticsearch"]
        I2["so-kibana"]
        I3["so-kratos"]
        I4["so-nginx"]
        I5["so-pcaptools"]
        I6["so-suricata"]
        I7["so-zeek"]
        I8["so-elastic-agent"]
    end
    
    subgraph "Standard Nodes"
        S1["so-elastalert"]
        S2["so-kafka"]
        S3["so-logstash"]
        S4["so-redis"]
        S5["so-strelka-backend"]
        S6["so-strelka-manager"]
        S7["+ Import containers"]
    end
    
    IMPORT --> I1
    IMPORT --> I2
    IMPORT --> I3
    IMPORT --> I4
    IMPORT --> I5
    IMPORT --> I6
    IMPORT --> I7
    IMPORT --> I8
    
    STANDARD --> S1
    STANDARD --> S2
    STANDARD --> S3
    STANDARD --> S4
    STANDARD --> S5
    STANDARD --> S6
    STANDARD --> S7
```

The `container_list()` function in `so-image-common` defines different container sets based on node role. Import nodes receive a minimal set (13 containers), while standard deployments include the full stack (18 containers).

**Elasticsearch Version Handling:**

Certain containers (`so-elasticsearch`) use version tags derived from `salt/elasticsearch/defaults.yaml` rather than the Security Onion version. The `update_docker_containers()` function compares versions and uses the highest:

```python
# Pseudo-code representation of version logic
if container in IMAGES_USING_ES_VERSION:
    v1 = extract_version_from("/tmp/sogh/securityonion/salt/elasticsearch/defaults.yaml")
    v2 = extract_version_from("/opt/so/saltstack/default/salt/elasticsearch/defaults.yaml")
    version = compare_es_versions(v1, v2)
else:
    version = SECURITY_ONION_VERSION
```

**Sources:** [salt/common/tools/sbin/so-image-common:14-81](), [salt/common/tools/sbin/so-image-common:143-164]()

---

## Image Verification and Security

### GPG Signature Verification Flow

```mermaid
sequenceDiagram
    participant DL as Docker Pull
    participant INS as Docker Inspect
    participant SIG as Signature Download
    participant GPG as GPG Verification
    participant TAG as Tag & Push
    participant REG as Local Registry
    
    DL->>DL: docker pull ghcr.io/...
    INS->>INS: docker inspect image
    INS->>INS: Extract RepoDigests, Created, RootFS.Layers
    INS->>INS: Write to /root/sosigs/image.txt
    SIG->>SIG: curl sigs.securityonion.net/.../image.sig
    SIG->>SIG: Save to /root/sosigs/image.sig
    GPG->>GPG: gpg --verify image.sig image.txt
    alt Verification Success
        TAG->>TAG: docker tag to hostname:5000/...
        TAG->>REG: docker push to local registry
    else Verification Failure
        GPG->>GPG: Exit with error
    end
```

### Verification Implementation

The `update_docker_containers()` function implements cryptographic verification:

1. **Key Import**: Import GPG keys from `https://raw.githubusercontent.com/Security-Onion-Solutions/securityonion/master/KEYS`
2. **Image Inspection**: Extract container metadata including `RepoDigests`, `Created` timestamp, and `RootFS.Layers`
3. **Signature Download**: Retrieve `.sig` file from `https://sigs.securityonion.net/<version>/<image>.sig`
4. **Verification**: Execute `gpg --verify` against extracted metadata
5. **Rejection**: Exit immediately if verification fails

**Signature Storage:**
- Temporary directory: `/root/sosigs/`
- Per-image files: `<image-name>.txt` (metadata), `<image-name>.sig` (signature)

**User Agent Telemetry:**

During download, curl sends telemetry in the User-Agent header:
```
<CURLTYPE>/<CURRENTVERSION>/<OS>/<kernel-version>
```

Where `CURLTYPE` is typically `soup`, `netinstall`, or `airgap`.

**Sources:** [salt/common/tools/sbin/so-image-common:116-201]()

---

## Container Deployment via Salt

### State-Based Deployment

Each service has a three-tier Salt state structure:

```mermaid
graph TD
    INIT["service/init.sls"]
    ENABLED["service/enabled.sls"]
    DISABLED["service/disabled.sls"]
    CONFIG["service/config.sls"]
    SOSTATUS["service/sostatus.sls"]
    
    INIT -->|"if service.enabled"| ENABLED
    INIT -->|"else"| DISABLED
    ENABLED --> CONFIG
    ENABLED --> SOSTATUS
    ENABLED --> CONTAINER["docker_container.running"]
    DISABLED --> REMOVE["docker_container.absent"]
    
    CONFIG -->|"file.managed"| CONFFILES["/opt/so/conf/service/"]
    SOSTATUS -->|"file.append"| STATUSCONF["/opt/so/conf/so-status/so-status.conf"]
```

**Example: Strelka Backend Deployment**

The `strelka.backend` state demonstrates the standard pattern:

- **init.sls**: Conditionally includes `enabled.sls` or `disabled.sls` based on pillar value `STRELKAMERGED.backend.enabled`
- **enabled.sls**: Declares `docker_container.running` with volume bindings and network settings
- **disabled.sls**: Declares `docker_container.absent` and comments out status tracking
- **config.sls**: Manages configuration files at `/opt/so/conf/strelka/backend/`
- **sostatus.sls**: Appends container name to `/opt/so/conf/so-status/so-status.conf`

**Container State Declaration Pattern:**

```sls
so-<service>:
  docker_container.running:
    - image: {{ MANAGER }}:5000/{{ IMAGE }}
    - hostname: <service>
    - environment:
      - ENV_VAR=value
    - binds:
      - /opt/so/conf/<service>:/etc/<service>:ro
      - /opt/so/log/<service>:/var/log/<service>:rw
      - /nsm/<data>:/data:rw
    - network_mode: host
    - auto_remove: True
    - watch:
      - file: /opt/so/conf/<service>/*
```

**Sources:** [salt/strelka/backend/init.sls:1-14](), [salt/strelka/backend/config.sls:1-59](), [salt/strelka/backend/sostatus.sls:1-22]()

### Top File Orchestration

The `salt/top.sls` file maps containers to node roles:

| Node Role | Docker States Applied |
|-----------|----------------------|
| `*_eval` | `docker`, `docker_clean` |
| `*_manager` | `docker`, `docker_clean`, `registry` |
| `*_sensor` | `docker`, `docker_clean` |
| `*_heavynode` | `docker`, `docker_clean` |
| `*_searchnode` | `docker`, `docker_clean` |

The `docker` state is universally applied to all nodes with correct Salt version, while `registry` state only applies to manager nodes.

**Sources:** [salt/top.sls:46-47](), [salt/top.sls:59-60]()

---

## Volume Management

### Standard Volume Bindings

All containers follow a consistent volume binding pattern:

```mermaid
graph LR
    subgraph "Host Filesystem"
        CONF["/opt/so/conf/&lt;service&gt;/"]
        LOG["/opt/so/log/&lt;service&gt;/"]
        NSM["/nsm/&lt;data-type&gt;/"]
    end
    
    subgraph "Container Filesystem"
        CCONF["/etc/&lt;service&gt;/"]
        CLOG["/var/log/&lt;service&gt;/"]
        CDATA["/data/"]
    end
    
    CONF -->|"Read-Only"| CCONF
    LOG -->|"Read-Write"| CLOG
    NSM -->|"Read-Write"| CDATA
    
    style CONF fill:#f9f9f9
    style LOG fill:#f9f9f9
    style NSM fill:#f9f9f9
```

### Directory Creation During Setup

The `common` state ensures base directories exist with proper ownership:

```yaml
Directory: /opt/so/conf
  Owner: socore (939)
  Group: socore (939)
  Mode: 770

Directory: /opt/so/log
  Owner: root (0)
  Group: root (0)
  Mode: 755

Directory: /opt/so/state
  Owner: socore (939)
  Group: socore (939)
```

**Registry Data Volume:**

The Docker registry container uses persistent storage at `/nsm/docker-registry/docker/` to maintain the image cache across container restarts.

**Sources:** [salt/common/init.sls:43-71](), [setup/so-functions:988-1007]()

---

## Container Lifecycle Management

### Automated Status Monitoring

```mermaid
graph TD
    CRON["Cron: so-status (every minute)"]
    SCRIPT["/usr/sbin/so-status -j"]
    STATUSLOG["/opt/so/log/sostatus/status.log"]
    STATUSCONF["/opt/so/conf/so-status/so-status.conf"]
    
    CRON --> SCRIPT
    SCRIPT --> STATUSCONF
    STATUSCONF -->|"Read container list"| SCRIPT
    SCRIPT -->|"docker ps check"| CONTAINERS["Running Containers"]
    SCRIPT --> STATUSLOG
    
    style STATUSLOG fill:#f9f9f9
    style STATUSCONF fill:#f9f9f9
```

The `/opt/so/conf/so-status/so-status.conf` file maintains the authoritative list of containers that should be monitored. Each service's `sostatus.sls` state appends its container name to this file.

**Status Check Cron:**
```
*/1 * * * * /usr/sbin/so-status -j > /opt/so/log/sostatus/status.log 2>&1
```

**Sources:** [salt/common/init.sls:50-60](), [salt/common/init.sls:209-218]()

### Container Cleanup

The `docker_clean` state runs periodic cleanup via `docker system prune`:

```bash
docker system prune -a -f --volumes
```

This removes:
- Stopped containers
- Unused networks
- Dangling images
- Unused volumes

**Sources:** [salt/manager/tools/sbin/soup:307-311]()

### Update Process During soup

When `soup` runs to update Security Onion:

1. **Stop Highstate**: Disable automatic Salt highstate execution
2. **Update Scripts**: Copy new `so-common`, `so-image-common`, `soup` to `/usr/sbin/`
3. **Download Images**: Execute `update_docker_containers('soup', ...)`
4. **Verify Signatures**: GPG verification for each new image
5. **Push to Registry**: Tag and push verified images to local registry
6. **Apply States**: Run `salt-call state.highstate` to redeploy containers with new images
7. **Re-enable Highstate**: Restore automatic execution

**Sources:** [salt/manager/tools/sbin/soup:383-396](), [salt/common/soup_scripts.sls:1-86]()

---

## Installation and Seeding

### Initial Registry Setup

```mermaid
sequenceDiagram
    participant SETUP as so-setup
    participant SALTCALL as salt-call
    participant IMPORT as import_registry_docker
    participant SEED as docker_seed_registry
    participant REGISTRY as Registry State
    
    SETUP->>IMPORT: Load registry image
    IMPORT->>IMPORT: Check /nsm/.../registry_image.tar
    alt Image exists
        IMPORT->>IMPORT: docker load -i registry_image.tar
    else Need download
        IMPORT->>IMPORT: Download from repository
    end
    
    SETUP->>SALTCALL: state.apply registry
    SALTCALL->>REGISTRY: Deploy so-dockerregistry container
    
    SETUP->>SEED: Seed registry with images
    alt Airgap/ISO
        SEED->>SEED: Extract /nsm/.../registry.tar
    else Network
        SEED->>SEED: update_docker_containers('netinstall')
    end
```

**Airgap Installation:**

For airgap installations, all container images are pre-staged in `/nsm/docker-registry/docker/registry.tar` on the ISO. The `docker_seed_registry()` function extracts this tarball rather than downloading from the Internet.

**Network Installation:**

Network installations call `update_docker_containers()` with type `'netinstall'` to download all required images from `ghcr.io`, verify them, and push to the local registry.

**Sources:** [setup/so-setup:791-796](), [setup/so-functions:988-1007](), [setup/so-functions:1200-1207]()

---

## Security Considerations

### Image Trust Model

1. **Signature Verification**: All images must pass GPG signature verification before deployment
2. **Single Source**: Manager's local registry is the only authorized source for grid nodes
3. **No Direct Internet**: Grid nodes never pull directly from `ghcr.io`, preventing MITM attacks
4. **Signature Isolation**: Verification occurs in `/root/sosigs/` with immediate cleanup on failure

### Registry Security

The local registry container:
- Binds only to localhost on manager nodes
- Serves grid nodes via Salt-managed firewall rules
- Maintains image integrity through read-only registry storage

**Sources:** [salt/common/tools/sbin/so-image-common:116-201]()

---

## Troubleshooting

### Common Issues

**Container fails to start:**
1. Check `/opt/so/log/<service>/` for container logs
2. Verify configuration files in `/opt/so/conf/<service>/`
3. Confirm image exists: `docker images | grep <service>`
4. Check Salt state: `salt-call state.apply <service> test=True`

**Registry connectivity issues:**
1. Verify registry container: `docker ps | grep so-dockerregistry`
2. Check registry storage: `ls -la /nsm/docker-registry/docker/`
3. Test registry access: `curl http://$(hostname):5000/v2/_catalog`

**Image verification failures:**
1. Review `/root/sosigs/` for signature files
2. Verify GPG keyring: `gpg --list-keys`
3. Check Internet connectivity to `sigs.securityonion.net`

**Sources:** [salt/common/tools/sbin/so-image-common:185-201](), [salt/common/init.sls:196-218]()

---

# Page: Container Management

# Container Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/top.sls](pillar/top.sls)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/elastalert/init.sls](salt/elastalert/init.sls)
- [salt/elasticsearch/files/ingest/logscan.alert](salt/elasticsearch/files/ingest/logscan.alert)
- [salt/elasticsearch/init.sls](salt/elasticsearch/init.sls)
- [salt/kibana/init.sls](salt/kibana/init.sls)
- [salt/logstash/init.sls](salt/logstash/init.sls)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/redis/init.sls](salt/redis/init.sls)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



This document details how Docker containers are configured and managed within Security Onion. It covers the Docker installation process, network configuration, container settings, and deployment patterns across different node types. For information about Docker registry management, see [Registry Management](#4.2).

## Docker Installation and Setup

Security Onion installs specific versions of Docker packages and explicitly holds these versions to ensure compatibility and stability across the platform.

```mermaid
flowchart LR
    subgraph "Docker Installation Process"
        A["Package Installation"] --> B["Docker Group Creation"]
        B --> C["Daemon Configuration"]
        C --> D["Service Start"]
        D --> E["Network Creation"]
    end
```

Sources: [salt/docker/init.sls:13-125](), [salt/common/packages.sls:1-88]()

### Package Management

Security Onion installs and pins specific Docker package versions based on the operating system:

| OS | Packages | Version |
|----|----------|---------|
| Ubuntu Jammy | containerd.io<br>docker-ce<br>docker-ce-cli<br>docker-ce-rootless-extras | 1.7.21-1<br>5:27.2.0-1~ubuntu.22.04~jammy<br>5:27.2.0-1~ubuntu.22.04~jammy<br>5:27.2.0-1~ubuntu.22.04~jammy |
| Debian Bookworm | containerd.io<br>docker-ce<br>docker-ce-cli<br>docker-ce-rootless-extras | 1.7.21-1<br>5:27.2.0-1~debian.12~bookworm<br>5:27.2.0-1~debian.12~bookworm<br>5:27.2.0-1~debian.12~bookworm |
| RedHat/Oracle Linux | containerd.io<br>docker-ce<br>docker-ce-cli<br>docker-ce-rootless-extras | 1.7.21-3.1.el9<br>3:27.2.0-1.el9<br>1:27.2.0-1.el9<br>27.2.0-1.el9 |

Sources: [salt/docker/init.sls:18-60]()

### Service Configuration

Docker is configured to not manage iptables rules, as Security Onion manages firewall rules separately:

```
[Service]
ExecStart=
ExecStart=/usr/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock --iptables=false
```

This configuration is applied via a systemd override file.

Sources: [salt/docker/files/iptables-disabled.conf:1-4](), [salt/docker/init.sls:63-71]()

## Docker Network Configuration

Security Onion creates a custom Docker bridge network called "sobridge" with the following configuration:

```mermaid
flowchart TD
    subgraph "Docker Network Configuration"
        A["sobridge Network"] --> B["Subnet: 172.17.1.0/24"]
        A --> C["Gateway: 172.17.1.1"]
        A --> D["Bridge Name: sobridge"]
        A --> E["MTU: 1500"]
        A --> F["IP Masquerade: enabled"]
        A --> G["Inter-container Communication: enabled"]
    end
```

Sources: [salt/docker/init.sls:110-121]()

## Container IP Address Assignment

Each container's IP address is composed of the network prefix from the bridge subnet combined with a configured final octet:

```mermaid
flowchart LR
    subgraph "Container IP Address Calculation"
        A["Network Prefix (172.17.1)"] --> C["Container IP"]
        B["Final Octet (container-specific)"] --> C
    end
```

For example, the Elasticsearch container with final octet 22 gets the IP address 172.17.1.22.

Sources: [salt/docker/docker.map.jinja:1-9](), [salt/docker/defaults.yaml:1-208]()

## Container Configuration Options

Each container in Security Onion can be configured with several options:

### Container Configuration Schema

```mermaid
classDiagram
    class ContainerConfig {
        final_octet: int
        port_bindings: string[]
        custom_bind_mounts: string[]
        extra_hosts: string[]
        extra_env: string[]
    }
    
    class SuricataConfig {
        final_octet: int
        port_bindings: string[]
        custom_bind_mounts: string[]
        extra_hosts: string[]
        extra_env: string[]
        ulimits: string[]
    }
    
    ContainerConfig <|-- SuricataConfig
```

Sources: [salt/docker/soc_docker.yaml:1-105](), [salt/docker/defaults.yaml:1-208]()

### Port Bindings

Port bindings allow container ports to be exposed to the host network:

| Format | Example | Description |
|--------|---------|-------------|
| HOST_IP:HOST_PORT:CONTAINER_PORT[/PROTOCOL] | 0.0.0.0:9200:9200/tcp | Bind container port 9200 to host port 9200 on all interfaces |
| HOST_PORT:CONTAINER_PORT | 5601:5601 | Bind container port 5601 to host port 5601 on all interfaces |

Sources: [salt/docker/defaults.yaml:5-177](), [salt/firewall/iptables.jinja:10-44]()

### Example Container Configurations

| Container | Final Octet | Port Bindings |
|-----------|-------------|---------------|
| so-elasticsearch | 22 | 0.0.0.0:9200:9200/tcp, 0.0.0.0:9300:9300/tcp |
| so-kibana | 27 | 0.0.0.0:5601:5601 |
| so-logstash | 29 | 0.0.0.0:5044:5044, 0.0.0.0:5055:5055, etc. |
| so-nginx | 31 | 80:80, 443:443, 8443:8443 |
| so-suricata | 99 | (no port bindings) |

Sources: [salt/docker/defaults.yaml:5-191]()

## Container Deployment by Node Type

Security Onion deploys different containers based on the node type:

```mermaid
flowchart TD
    subgraph "Node Type Container Mapping"
        A["Node Types"] --> B["Manager/Standalone"]
        A --> C["Sensor"]
        A --> D["Search Node"]
        A --> E["Heavy Node"]
        A --> F["Fleet Node"]
        A --> G["IDH Node"]
        
        B --> B1["Registry, ELK Stack, SOC UI, etc."]
        C --> C1["Empty container set (managed outside containers)"]
        D --> D1["Elasticsearch, Logstash, Nginx"]
        E --> E1["Elasticsearch, Logstash, Redis, Strelka"]
        F --> F1["Elastic Fleet, Logstash, Nginx"]
        G --> G1["so-idh"]
    end
```

Sources: [salt/firewall/containers.map.jinja:1-108]()

### Manager Node Containers

Manager nodes run core services including:
- Docker registry (`so-dockerregistry`)
- Elasticsearch (`so-elasticsearch`)
- Kibana (`so-kibana`)
- Logstash (`so-logstash`)
- Nginx (`so-nginx`)
- SOC interface (`so-soc`)
- Redis (`so-redis`)
- Authentication services (`so-kratos`, `so-hydra`)
- Strelka file analysis (`so-strelka-*`)
- Elastic Fleet (`so-elastic-fleet`, `so-elastic-fleet-package-registry`)
- Kafka (`so-kafka`) for message queuing

Sources: [salt/firewall/containers.map.jinja:24-45]()

### Sensor Node Containers

Pure sensor nodes (so-sensor role) don't run any containers by default. The network monitoring functions are typically managed outside of containers.

Sources: [salt/firewall/containers.map.jinja:102-103]()

### Heavy Node Containers

Heavy nodes combine search and sensor capabilities, running:
- Elasticsearch (`so-elasticsearch`)
- Logstash (`so-logstash`)
- Nginx (`so-nginx`)
- Redis (`so-redis`)
- Strelka file analysis system (`so-strelka-*`)
- Elastic Agent (`so-elastic-agent`)

Sources: [salt/firewall/containers.map.jinja:54-67]()

## Firewall Configuration for Containers

Security Onion generates iptables rules based on container port bindings:

```mermaid
flowchart LR
    subgraph "Container Firewall Rules"
        A["Container Port Bindings"] --> B["DNAT Rules"]
        A --> C["MASQUERADE Rules"]
        B --> D["Traffic to Container"]
        C --> E["Traffic from Container"]
    end
```

The system generates three types of iptables rules for each port binding:
1. POSTROUTING MASQUERADE rules for container traffic
2. DOCKER DNAT rules to route traffic from host ports to container ports
3. DOCKER ACCEPT rules to allow traffic to containers

Sources: [salt/firewall/iptables.jinja:1-121]()

## Container-specific Configuration

Some containers have special configurations:

### Sensoroni Configuration

Sensoroni is configured with node-specific settings:
- Node ID (hostname)
- Role
- Network information
- Module configurations for functions like packet capture queries

Sources: [salt/sensoroni/files/sensoroni.json:1-42]()

### Suricata Configuration

Suricata has special settings like memory ulimits to handle high-performance packet processing:

```
ulimits:
  - memlock=524288000
```

Sources: [salt/docker/defaults.yaml:187-193]()

## Time Synchronization for Containers

All containers inherit time settings from the host, which uses chrony for NTP synchronization. This ensures consistent timestamps across services.

Sources: [salt/ntp/init.sls:1-31](), [salt/ntp/chrony.conf:1-12]()

## Container Management Architecture

```mermaid
flowchart TB
    subgraph "Container Management System"
        A["SaltStack Configuration Management"] --> B["Docker Configuration"]
        B --> C["Container Management"]
        B --> D["Network Configuration"]
        B --> E["Firewall Rules"]
        
        C --> F["Container Deployment"]
        C --> G["Container Configuration"]
        C --> H["Container Updates"]
        
        F --> I["Role-based Container Deployment"]
        G --> J["Container-specific Settings"]
        H --> K["Version Pinning"]
    end
```

Sources: [salt/docker/init.sls:1-122](), [salt/firewall/containers.map.jinja:1-108](), [salt/docker/defaults.yaml:1-208]()

---

# Page: Docker Registry

# Docker Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/top.sls](pillar/top.sls)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



## Purpose and Scope

The Docker Registry is a local container image registry that runs on manager-type nodes in Security Onion. It serves as a centralized repository for all Security Onion container images, eliminating the need for individual nodes to pull images directly from external registries. This page documents the registry's architecture, image management workflows, and update processes.

For information about container deployment and orchestration, see [Container Management](#5.1). For information about the Docker environment configuration, see [Docker Environment](#5).

---

## Architecture Overview

The Docker Registry operates as a containerized service (`so-dockerregistry`) that listens on port 5000 of manager nodes. All distributed nodes (sensors, search nodes, heavy nodes, etc.) pull their required container images from the manager's local registry rather than external sources.

```mermaid
graph TB
    subgraph "External Sources"
        GHCR["GitHub Container Registry<br/>ghcr.io"]
        SigServer["Signature Server<br/>sigs.securityonion.net"]
    end
    
    subgraph "Manager Node"
        Registry["Docker Registry<br/>so-dockerregistry<br/>port 5000"]
        RegStorage["/nsm/docker-registry"]
        SaltState["registry salt state"]
    end
    
    subgraph "Distributed Nodes"
        Sensor["Sensor Node"]
        Search["Search Node"]
        Heavy["Heavy Node"]
    end
    
    GHCR -->|"docker pull"| Registry
    SigServer -->|"verify .sig files"| Registry
    SaltState -->|"manages"| Registry
    Registry -->|"stores images"| RegStorage
    
    Registry -->|"pull images"| Sensor
    Registry -->|"pull images"| Search
    Registry -->|"pull images"| Heavy
```

**Sources:** [setup/so-functions:988-1007](), [setup/so-setup:791-794](), [salt/common/tools/sbin/so-image-common:83-202]()

---

## Node Role Deployment

The Docker Registry is deployed exclusively on manager-type nodes during initial setup. The registry state is applied before container images are seeded.

| Node Type | Registry Deployed | Purpose |
|-----------|------------------|---------|
| Manager | Yes | Central image repository for grid |
| Managersearch | Yes | Central image repository for grid |
| Managerhype | Yes | Central image repository for grid |
| Eval | Yes | Self-contained image repository |
| Standalone | Yes | Self-contained image repository |
| Import | Yes | Self-contained image repository |
| Sensor | No | Pulls images from manager |
| Search Node | No | Pulls images from manager |
| Heavy Node | No | Pulls images from manager |

**Sources:** [salt/top.sls:66-93](), [salt/allowed_states.map.jinja:28]()

---

## Image Seeding Process

During installation, the registry is seeded with verified container images through a multi-step process that includes signature verification and local tagging.

### Initial Registry Setup Flow

```mermaid
sequenceDiagram
    participant Setup as so-setup
    participant Docker as Docker Service
    participant RegTar as registry_image.tar
    participant RegState as registry salt state
    participant SeedFunc as docker_seed_registry
    participant UpdateFunc as update_docker_containers
    participant LocalReg as Local Registry<br/>hostname:5000
    
    Setup->>Docker: Start docker service
    Setup->>Docker: docker load registry_image.tar
    Note over Docker: Registry container image loaded
    
    Setup->>RegState: salt-call state.apply registry
    RegState->>Docker: Start so-dockerregistry container
    Note over Docker,LocalReg: Registry running on port 5000
    
    Setup->>SeedFunc: docker_seed_registry()
    
    alt Airgap Install
        SeedFunc->>RegTar: Extract /nsm/docker-registry/docker/registry.tar
        Note over RegTar: Pre-packaged images extracted
    else Network Install
        SeedFunc->>UpdateFunc: update_docker_containers()
        UpdateFunc->>UpdateFunc: Pull from ghcr.io
        UpdateFunc->>UpdateFunc: Verify GPG signatures
        UpdateFunc->>LocalReg: Tag and push images
    end
```

**Sources:** [setup/so-setup:791-796](), [setup/so-functions:988-1007](), [setup/so-functions:1200-1207]()

---

## Image Verification Workflow

All container images undergo cryptographic verification before being stored in the local registry. This ensures image integrity and authenticity.

### Download and Verification Process

```mermaid
graph TD
    Start[Container List] --> Download
    
    Download["Pull from ghcr.io<br/>CONTAINER_REGISTRY/$IMAGEREPO/$image"] --> InspectImage["docker inspect<br/>Extract RepoDigests & RootFS"]
    
    InspectImage --> DownloadSig["Download .sig file<br/>from sigs.securityonion.net"]
    
    DownloadSig --> ImportKey["Import GPG KEYS<br/>from GitHub"]
    
    ImportKey --> Verify["gpg --verify<br/>signature against image hash"]
    
    Verify -->|Valid| Tag["docker tag to<br/>$HOSTNAME:5000/$IMAGEREPO/$image"]
    Verify -->|Invalid| Fail["Exit with error<br/>signature verification failed"]
    
    Tag --> Push["docker push to<br/>local registry"]
    
    Push --> NextImage{More Images?}
    NextImage -->|Yes| Download
    NextImage -->|No| Complete[Seeding Complete]
```

The verification process inspects the following image attributes and writes them to a temporary file for signature verification:
- RepoDigests from the external registry
- Image creation timestamp
- RootFS layer hashes

**Sources:** [salt/common/tools/sbin/so-image-common:166-201]()

---

## Container List Management

The system maintains a curated list of trusted containers based on node role. The `container_list()` function defines which images should be available.

### Trusted Container Definitions

```bash
# Key container list definitions
TRUSTED_CONTAINERS=(
    "so-elastalert"
    "so-elastic-agent"
    "so-elastic-agent-builder"
    "so-elastic-fleet-package-registry"
    "so-elasticsearch"
    "so-idh"
    "so-influxdb"
    "so-kafka"
    "so-kibana"
    "so-kratos"
    "so-hydra"
    "so-logstash"
    "so-nginx"
    "so-pcaptools"
    "so-redis"
    "so-soc"
    "so-steno"
    "so-strelka-backend"
    "so-strelka-manager"
    "so-suricata"
    "so-telegraf"
    "so-zeek"
)
```

Import nodes use a reduced container set that excludes monitoring tools like Strelka and Kafka.

**Sources:** [salt/common/tools/sbin/so-image-common:14-81]()

---

## Image Versioning Strategy

Security Onion uses a dual-versioning strategy for container images:

| Component Type | Version Source | Example |
|---------------|---------------|---------|
| Standard Containers | Security Onion Version (`/etc/soversion`) | `so-soc:2.4.210` |
| Elasticsearch Containers | Elasticsearch version from `defaults.yaml` | `so-elasticsearch:8.11.1` |

The system determines the highest Elasticsearch version between the currently installed and update versions to ensure compatibility during upgrades.

**Sources:** [salt/common/tools/sbin/so-image-common:143-164]()

---

## Airgap Registry Operation

In airgap environments where internet access is unavailable, the registry is seeded from pre-packaged tar archives provided on the Security Onion ISO.

### Airgap Seeding Process

```mermaid
graph LR
    subgraph "ISO/Media"
        RegistryTar["/tmp/soagupdate/docker/<br/>registry.tar"]
        RegImage["registry_image.tar"]
    end
    
    subgraph "System"
        Soup["soup script<br/>airgap_update_dockers()"]
        RegContainer["so-dockerregistry<br/>container"]
    end
    
    subgraph "Storage"
        RegDir["/nsm/docker-registry/docker"]
    end
    
    RegistryTar -->|"tar extract"| RegDir
    RegImage -->|"docker load"| RegContainer
    RegDir -->|"contains all<br/>pre-pulled images"| RegContainer
    
    Soup -->|"stops and removes<br/>old registry"| RegContainer
    Soup -->|"reapplies<br/>registry state"| RegContainer
```

The airgap workflow:
1. Mounts the Security Onion ISO at `/tmp/soagupdate`
2. Stops the existing `so-dockerregistry` container
3. Extracts `registry.tar` to `/nsm/docker-registry/docker`
4. Loads the registry container image from `registry_image.tar`
5. Reapplies the registry Salt state to start the updated container

**Sources:** [salt/manager/tools/sbin/soup:171-189](), [salt/manager/tools/sbin/soup:122-169]()

---

## Registry Update Process

During system updates via `soup`, the registry is refreshed with new container images. The process differs between network-connected and airgap installations.

### Network Update Workflow

```mermaid
sequenceDiagram
    participant Soup as soup script
    participant Clone as Git Clone
    participant UpdateFunc as update_docker_containers
    participant GHCR as ghcr.io
    participant Verify as GPG Verification
    participant Reg as Local Registry
    
    Soup->>Clone: Clone Security Onion repo<br/>to /tmp/sogh/securityonion
    Soup->>UpdateFunc: Call update_docker_containers('soup')
    
    loop For each trusted container
        UpdateFunc->>GHCR: docker pull image
        UpdateFunc->>Verify: Download .sig file
        UpdateFunc->>Verify: Verify signature
        Verify-->>UpdateFunc: Valid
        UpdateFunc->>Reg: docker tag hostname:5000/...
        UpdateFunc->>Reg: docker push
    end
    
    Note over Soup,Reg: Registry now contains updated images
```

The `update_registry()` function in soup performs a clean restart:
```bash
docker stop so-dockerregistry
docker rm so-dockerregistry
salt-call state.apply registry queue=True
```

**Sources:** [salt/manager/tools/sbin/soup:198-202](), [salt/manager/tools/sbin/soup:313-330]()

---

## Registry Storage Structure

The Docker Registry stores image data in a filesystem directory structure on the manager node.

### Storage Locations

| Path | Purpose |
|------|---------|
| `/nsm/docker-registry/docker` | Registry data directory containing image layers |
| `/nsm/docker-registry/docker/registry/` | Extracted registry data (if unpacked from tar) |
| `/nsm/docker-registry/docker/registry.tar` | Compressed registry archive (airgap) |
| `/nsm/docker-registry/docker/registry_image.tar` | Registry container image (airgap) |

During network installs, images are stored directly in the registry's blob storage. In airgap scenarios, a pre-populated registry tar is extracted to provide immediate access to all required images.

**Sources:** [setup/so-functions:988-1007](), [salt/manager/tools/sbin/soup:171-189]()

---

## Image Tag Format

Images in the local registry follow a consistent naming convention:

```
$HOSTNAME:5000/security-onion-solutions/$IMAGE_NAME:$VERSION$SUFFIX
```

Where:
- `$HOSTNAME` - The manager's hostname
- `5000` - Registry port
- `security-onion-solutions` - Organization name constant (`IMAGEREPO`)
- `$IMAGE_NAME` - Container name (e.g., `so-elasticsearch`)
- `$VERSION` - Either Security Onion version or Elasticsearch version
- `$SUFFIX` - Optional tag suffix (used during development)

**Sources:** [salt/common/tools/sbin/so-image-common:11](), [salt/common/tools/sbin/so-image-common:188-193]()

---

## Integration with Setup Process

The registry is initialized early in the setup sequence to ensure all subsequent container deployments can pull from the local registry.

### Setup State Application Order

```mermaid
graph TD
    Start[so-setup begins] --> CommonStates["Apply common states<br/>packages, docker, firewall"]
    CommonStates --> CA["Generate CA certificates<br/>state.apply ca"]
    CA --> DownloadAgent["Download Elastic Agent<br/>download_elastic_agent_artifacts()"]
    DownloadAgent --> ImportReg["Import registry image<br/>docker load registry_image.tar"]
    ImportReg --> ApplyReg["Apply registry state<br/>state.apply registry"]
    ApplyReg --> SeedReg["Seed registry<br/>docker_seed_registry()"]
    SeedReg --> HighState["Continue with<br/>remaining highstate"]
```

**Sources:** [setup/so-setup:779-800]()

---

## Security Considerations

The Docker Registry implements multiple security mechanisms:

### Signature Verification

Every container image downloaded from external sources must pass GPG signature verification:

1. **Key Import**: GPG public keys are downloaded from `https://raw.githubusercontent.com/Security-Onion-Solutions/securityonion/master/KEYS`
2. **Signature Download**: Each image has a corresponding `.sig` file at `https://sigs.securityonion.net/$VERSION/$image.sig`
3. **Hash Generation**: The system extracts image RepoDigests and RootFS layers for verification
4. **GPG Verification**: Signature is verified against the generated hash file
5. **Failure Handling**: If verification fails, setup/soup exits with an error

### User Agent Tracking

The download process includes telemetry in the curl user agent string:
```bash
curl -A '$CURLTYPE/$CURRENTVERSION/$OS/$(uname -r)'
```

This allows the Security Onion team to understand deployment patterns and OS distributions in use.

**Sources:** [salt/common/tools/sbin/so-image-common:118-201]()

---

## Troubleshooting

### Registry Not Running

Check if the registry container is running:
```bash
docker ps | grep so-dockerregistry
```

If not running, reapply the registry state:
```bash
salt-call state.apply registry queue=True
```

### Image Pull Failures

Verify the registry is accessible from distributed nodes:
```bash
curl -k https://MANAGER_HOSTNAME:5000/v2/_catalog
```

### Disk Space Issues

The registry stores all container images, which can consume significant disk space. Check available space:
```bash
df -h /nsm
```

Consider cleaning old Docker images:
```bash
docker system prune -a -f --volumes
```

**Sources:** [setup/so-functions:988-1007](), [salt/manager/tools/sbin/soup:307-312]()

---

# Page: Elasticsearch Stack

# Elasticsearch Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elastalert/init.sls](salt/elastalert/init.sls)
- [salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json](salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list](salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list)
- [salt/elasticsearch/config.map.jinja](salt/elasticsearch/config.map.jinja)
- [salt/elasticsearch/defaults.yaml](salt/elasticsearch/defaults.yaml)
- [salt/elasticsearch/enabled.sls](salt/elasticsearch/enabled.sls)
- [salt/elasticsearch/files/ingest/elasticagent.monitor](salt/elasticsearch/files/ingest/elasticagent.monitor)
- [salt/elasticsearch/files/ingest/logscan.alert](salt/elasticsearch/files/ingest/logscan.alert)
- [salt/elasticsearch/init.sls](salt/elasticsearch/init.sls)
- [salt/elasticsearch/soc_elasticsearch.yaml](salt/elasticsearch/soc_elasticsearch.yaml)
- [salt/elasticsearch/template.map.jinja](salt/elasticsearch/template.map.jinja)
- [salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json](salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json)
- [salt/kibana/init.sls](salt/kibana/init.sls)
- [salt/logstash/enabled.sls](salt/logstash/enabled.sls)
- [salt/logstash/init.sls](salt/logstash/init.sls)
- [salt/logstash/map.jinja](salt/logstash/map.jinja)
- [salt/manager/defaults.yaml](salt/manager/defaults.yaml)
- [salt/manager/managed_soc_annotations.sls](salt/manager/managed_soc_annotations.sls)
- [salt/manager/map.jinja](salt/manager/map.jinja)
- [salt/manager/soc_manager.yaml](salt/manager/soc_manager.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-agent-monitor](salt/manager/tools/sbin_jinja/so-elastic-agent-monitor)
- [salt/redis/init.sls](salt/redis/init.sls)

</details>



The Elasticsearch Stack in Security Onion provides centralized storage, analysis, and visualization of security data. This document covers the architecture, configuration, and management of the Elasticsearch, Logstash, and Kibana (ELK) components that form the core data platform of Security Onion.

## Overview

The Elasticsearch Stack provides centralized storage, indexing, and search capabilities for Security Onion. It consists of three primary components: Elasticsearch (storage and search engine), Logstash (data processing pipeline), and Kibana (visualization interface). Data flows from collection sources through Logstash pipelines into Elasticsearch indices, where it is made available for search, analysis, and visualization.

The stack operates as Docker containers managed by Salt states, with configuration controlled through a hierarchical merge of defaults, global settings, and node-specific overrides.

```mermaid
flowchart TB
    subgraph DataPipeline["Data Pipeline Layer"]
        Redis["Redis Queue"]
        Kafka["Kafka Queue"]
        Logstash["so-logstash container"]
    end
    
    subgraph Storage["Storage & Search Layer"]
        ES["so-elasticsearch container"]
        ILM["Index Lifecycle Management"]
        Templates["Index Templates"]
    end
    
    subgraph Presentation["Presentation Layer"]
        Kibana["so-kibana container"]
        SOC["SOC Console"]
    end
    
    subgraph Detection["Detection Layer"]
        ElastAlert["so-elastalert container"]
    end
    
    Redis --> Logstash
    Kafka --> Logstash
    Logstash -->|"Ingest Pipelines"| ES
    ES --> ILM
    Templates --> ES
    ES --> Kibana
    ES --> SOC
    ES --> ElastAlert
```

Sources: [salt/elasticsearch/defaults.yaml:1-3](), [salt/elasticsearch/init.sls:23-27](), [salt/logstash/init.sls:28-32](), [salt/kibana/init.sls:9-16]()

## Component Architecture

The Elasticsearch Stack is deployed as Docker containers managed by Salt states. Each component has specific roles and configurations.

```mermaid
flowchart TB
    subgraph "Salt Configuration"
        SC["Salt States"]
    end
    
    subgraph "Elasticsearch"
        ES["Elasticsearch Container"]
        IDX["Index Management"]
        ILM["Index Lifecycle Management"]
        SEARCH["Search"]
        INGEST["Ingest Pipelines"]
    end
    
    subgraph "Logstash"
        LS["Logstash Container"]
        INPUTS["Input Plugins"]
        FILTERS["Filter Plugins"]
        OUTPUTS["Output Plugins"]
    end
    
    subgraph "Kibana"
        KB["Kibana Container"]
        DASH["Dashboards"]
        VIZ["Visualizations"]
        DISC["Discover"]
        SEC["Security Solution"]
    end
    
    SC --> ES
    SC --> LS
    SC --> KB
    
    INPUTS --> FILTERS
    FILTERS --> OUTPUTS
    OUTPUTS --> ES
    
    ES --> KB
    IDX --> ILM
    ES --> INGEST
    
    KB --> DASH
    KB --> VIZ
    KB --> DISC
    KB --> SEC
```

Sources: `salt/elasticsearch/init.sls`, `salt/logstash/init.sls`, `salt/kibana/init.sls`

## Elasticsearch Configuration

Elasticsearch is the core data storage and search component. It manages indices, handles data retention, and processes queries from other components.

### Basic Configuration

Elasticsearch configuration flows through a multi-stage merge process defined in [salt/elasticsearch/config.map.jinja](). The process combines:

1. **Base defaults** from [salt/elasticsearch/defaults.yaml]()
2. **Global overrides** from pillar data
3. **Node-specific configuration** based on node role
4. **Runtime discovery** settings for cluster formation

Key configuration settings:

| Setting | Description | Default | Reference |
|---------|-------------|---------|-----------|
| `enabled` | Enables/disables Elasticsearch | `false` | [salt/elasticsearch/defaults.yaml:2]() |
| `version` | Elasticsearch version | `9.0.8` | [salt/elasticsearch/defaults.yaml:3]() |
| `index_clean` | Enable disk-based index cleanup | `true` | [salt/elasticsearch/defaults.yaml:4]() |
| `esheap` | JVM heap size allocation | Calculated from node resources | [salt/elasticsearch/enabled.sls:47]() |
| `config.network.host` | Network binding address | `0.0.0.0` | [salt/elasticsearch/defaults.yaml:27]() |
| `config.transport.publish_port` | Transport layer port | `9300` | [salt/elasticsearch/defaults.yaml:35]() |

The `ELASTICSEARCHMERGED` variable in [salt/elasticsearch/config.map.jinja:52]() represents the final merged configuration used for container deployment.

Sources: [salt/elasticsearch/defaults.yaml:1-36](), [salt/elasticsearch/config.map.jinja:1-64](), [salt/elasticsearch/enabled.sls:23-101]()

### Index Management

Index management in Security Onion uses a template system defined in [salt/elasticsearch/defaults.yaml:62-1456](). Each index configuration consists of:

- **index_template**: Defines index patterns, component templates, and base settings
- **policy**: Defines ILM phases (hot, warm, cold, delete)
- **index_sorting**: Optional field-based index sorting

The [salt/elasticsearch/template.map.jinja]() file processes these configurations to generate final index templates and ILM policies loaded via [so-elasticsearch-templates-load]() and [so-elasticsearch-ilm-policy-load]().

#### Index Template Generation Workflow

```mermaid
flowchart TD
    Defaults["salt/elasticsearch/defaults.yaml<br/>index_settings section"]
    GlobalOverrides["Pillar: elasticsearch.index_settings<br/>global_overrides"]
    IndexOverrides["Pillar: index-specific<br/>overrides"]
    
    TemplateJinja["salt/elasticsearch/template.map.jinja<br/>ES_INDEX_SETTINGS variable"]
    
    ComponentTemplates["salt/elasticsearch/templates/component/<br/>ECS mappings"]
    BaseTemplate["salt/elasticsearch/base-template.json.jinja"]
    
    GeneratedTemplates["/opt/so/conf/elasticsearch/templates/index/<br/>*-template.json"]
    
    LoadScript["so-elasticsearch-templates-load"]
    ESCluster["Elasticsearch Cluster<br/>Index Templates API"]
    
    Defaults --> TemplateJinja
    GlobalOverrides --> TemplateJinja
    IndexOverrides --> TemplateJinja
    
    TemplateJinja --> GeneratedTemplates
    BaseTemplate --> GeneratedTemplates
    ComponentTemplates --> ESCluster
    GeneratedTemplates --> LoadScript
    LoadScript --> ESCluster
```

#### Key Index Types

| Index Name | Pattern | Purpose | Reference |
|------------|---------|---------|-----------|
| `so-common` | `logs-*-so*` | General log data from Elastic Agents | [salt/elasticsearch/defaults.yaml:149-265]() |
| `so-logs` | `logs-*-*` | Fleet-managed log streams | [salt/elasticsearch/defaults.yaml:1070-1149]() |
| `so-case` | `so-case*` | Case management data | [salt/elasticsearch/defaults.yaml:111-148]() |
| `so-detection` | `so-detection*` | Detection rule metadata | [salt/elasticsearch/defaults.yaml:266-303]() |
| `so-endgame` | `endgame*` | Endpoint security data | [salt/elasticsearch/defaults.yaml:397-509]() |
| `so-import` | `logs-import-so*` | Imported PCAP/log data | [salt/elasticsearch/defaults.yaml:617-730]() |

Sources: [salt/elasticsearch/defaults.yaml:62-1456](), [salt/elasticsearch/template.map.jinja:1-116](), [salt/elasticsearch/enabled.sls:108-133]()

### Index Lifecycle Management (ILM)

ILM policies control index lifecycle phases and are defined in the `policy` section of each index configuration. The [salt/elasticsearch/template.map.jinja:66-112]() file processes these policies, applying advanced actions like shrink and forcemerge based on configuration.

#### Default ILM Configuration (global_overrides)

The `global_overrides` policy in [salt/elasticsearch/defaults.yaml:71-110]() defines default phase timings applied to all indices unless overridden:

| Phase | Min Age | Actions | Reference |
|-------|---------|---------|-----------|
| **Hot** | `0ms` | `set_priority: 100`, `rollover` (30d or 50GB) | [salt/elasticsearch/defaults.yaml:84-96]() |
| **Warm** | `30d` | `set_priority: 50` | [salt/elasticsearch/defaults.yaml:98-110]() |
| **Cold** | `60d` | `set_priority: 0`, `allocate` | [salt/elasticsearch/defaults.yaml:73-79]() |
| **Delete** | `365d` | `delete` | [salt/elasticsearch/defaults.yaml:80-83]() |

#### Advanced ILM Actions

The template processor in [salt/elasticsearch/template.map.jinja:66-112]() enables advanced actions:

**Shrink Action** (reduce shard count):
- **Method**: `COUNT` or `SIZE` (configured via `shrink.method`)
- **COUNT mode**: Shrinks to specified `number_of_shards`
- **SIZE mode**: Shrinks shards to `max_primary_shard_size`
- Processing logic: [salt/elasticsearch/template.map.jinja:78-95]()

**Forcemerge Action** (segment optimization):
- **max_num_segments**: Target segment count per shard
- **index_codec**: Optional `best_compression` for higher compression ratio
- Processing logic: [salt/elasticsearch/template.map.jinja:98-108]()

#### ILM Policy Loading

ILM policies are loaded via [salt/elasticsearch/enabled.sls:166-174]():

```yaml
so-elasticsearch-ilm-policy-load:
  cmd.run:
    - name: /usr/sbin/so-elasticsearch-ilm-policy-load
    - require:
      - docker_container: so-elasticsearch
```

The script reads policy definitions from [/opt/so/conf/elasticsearch/templates/index/]() and loads them using the Elasticsearch ILM API.

Sources: [salt/elasticsearch/defaults.yaml:62-110](), [salt/elasticsearch/template.map.jinja:66-112](), [salt/elasticsearch/enabled.sls:166-174](), [salt/elasticsearch/soc_elasticsearch.yaml:115-260]()

### Security Configuration

Elasticsearch implements comprehensive security through X-Pack Security features configured in [salt/elasticsearch/defaults.yaml:36-61](). Security is enforced at both transport and HTTP layers.

#### TLS/SSL Configuration

```mermaid
flowchart TD
    CA["/etc/pki/ca.crt<br/>Internal CA"]
    
    ESCert["/etc/pki/elasticsearch.crt"]
    ESKey["/etc/pki/elasticsearch.key"]
    ESP12["/etc/pki/elasticsearch.p12<br/>PKCS#12 keystore"]
    
    TransportSSL["xpack.security.transport.ssl<br/>Node-to-node encryption"]
    HTTPSSL["xpack.security.http.ssl<br/>Client API encryption"]
    
    ESContainer["so-elasticsearch container"]
    
    CA --> ESCert
    CA --> TransportSSL
    CA --> HTTPSSL
    
    ESCert --> TransportSSL
    ESKey --> TransportSSL
    ESCert --> HTTPSSL
    ESKey --> HTTPSSL
    ESP12 --> ESContainer
    
    TransportSSL --> ESContainer
    HTTPSSL --> ESContainer
```

Certificate paths are mounted into the container in [salt/elasticsearch/enabled.sls:66-70]():

```yaml
binds:
  - /etc/pki/tls/certs/intca.crt:/usr/share/elasticsearch/config/ca.crt:ro
  - /etc/pki/elasticsearch.crt:/usr/share/elasticsearch/config/elasticsearch.crt:ro
  - /etc/pki/elasticsearch.key:/usr/share/elasticsearch/config/elasticsearch.key:ro
  - /etc/pki/elasticsearch.p12:/usr/share/elasticsearch/config/elasticsearch.p12:ro
```

#### X-Pack Security Settings

| Setting | Value | Purpose | Reference |
|---------|-------|---------|-----------|
| `xpack.security.enabled` | `true` | Enable X-Pack Security | [salt/elasticsearch/defaults.yaml:45]() |
| `xpack.security.http.ssl.enabled` | `true` | Require HTTPS for API | [salt/elasticsearch/defaults.yaml:52]() |
| `xpack.security.http.ssl.client_authentication` | `none` | Optional client cert auth | [salt/elasticsearch/defaults.yaml:51]() |
| `xpack.security.transport.ssl.enabled` | `true` | Encrypt inter-node traffic | [salt/elasticsearch/defaults.yaml:59]() |
| `xpack.security.transport.ssl.verification_mode` | `none` | Trust all cluster certs | [salt/elasticsearch/defaults.yaml:61]() |

#### Authentication and Authorization

User authentication is managed through file-based realms configured in:
- `/usr/share/elasticsearch/config/users` - User definitions
- `/usr/share/elasticsearch/config/users_roles` - Role mappings

These files are mounted as read-only volumes in [salt/elasticsearch/enabled.sls:71-72]().

Sources: [salt/elasticsearch/defaults.yaml:36-61](), [salt/elasticsearch/enabled.sls:66-72](), [salt/ssl/init.sls]()

## Logstash Configuration

Logstash provides the data processing pipeline layer, transforming raw security data into structured, enriched events before indexing. The pipeline architecture varies based on deployment role and configured queue system (Redis vs Kafka).

### Pipeline Architecture

The [salt/logstash/map.jinja]() file determines which pipelines are assigned to each node role. Pipeline assignment is controlled by `LOGSTASH_MERGED.assigned_pipelines.roles[GLOBALS.role]` and pipeline definitions are stored in `LOGSTASH_MERGED.defined_pipelines[pipeline_name]`.

#### Pipeline Assignment by Role

```mermaid
flowchart TD
    subgraph Manager["Manager/Standalone Node"]
        ManagerPipelines["Assigned Pipelines:<br/>- manager"]
        ManagerConfigs["so/9998_output_elasticsearch.conf.jinja<br/>so/9999_output_redis.conf.jinja<br/>OR so/0800_input_kafka.conf.jinja"]
    end
    
    subgraph Search["Search Node"]
        SearchPipelines["Assigned Pipelines:<br/>- search"]
        SearchConfigs["so/0900_input_redis.conf.jinja<br/>OR so/0800_input_kafka.conf.jinja<br/>so/9998_output_elasticsearch.conf.jinja"]
    end
    
    subgraph Fleet["Fleet/Receiver Node"]
        FleetPipelines["Assigned Pipelines:<br/>- receiver"]
        FleetConfigs["so/0010_input_beats.conf.jinja<br/>so/0011_input_elasticagent.conf.jinja<br/>so/9998_output_elasticsearch.conf.jinja"]
    end
    
    RedisKafka["Redis or Kafka?"]
    
    RedisKafka -->|Redis| ManagerConfigs
    RedisKafka -->|Kafka| ManagerConfigs
    RedisKafka -->|Redis| SearchConfigs
    RedisKafka -->|Kafka| SearchConfigs
```

#### Pipeline Configuration Files

Logstash pipeline files are synchronized from Salt to [/opt/so/conf/logstash/pipelines/]() and loaded based on role. Key pipeline types:

| Pipeline Type | File Pattern | Purpose | Reference |
|--------------|--------------|---------|-----------|
| Input (Beats) | `so/0010_input_beats.conf.jinja` | Receive data from Filebeat | Deployed on manager/receiver |
| Input (Elastic Agent) | `so/0011_input_elasticagent.conf.jinja` | Receive data from Elastic Agents | Deployed on manager/fleet/receiver |
| Input (Redis) | `so/0900_input_redis.conf.jinja` | Pull from Redis queue | Deployed on search nodes |
| Input (Kafka) | `so/0800_input_kafka.conf.jinja` | Pull from Kafka topics | Added when `GLOBALS.pipeline == 'KAFKA'` |
| Output (Elasticsearch) | `so/9998_output_elasticsearch.conf.jinja` | Send to Elasticsearch | All nodes with Logstash |
| Output (Redis) | `so/9999_output_redis.conf.jinja` | Push to Redis queue | Manager nodes (Redis mode) |

#### Redis vs Kafka Pipeline Selection

The [salt/logstash/map.jinja:34-54]() logic dynamically adjusts pipelines based on `GLOBALS.pipeline`:

```jinja
{% if GLOBALS.pipeline == 'KAFKA' %}
{%   if 'so/0900_input_redis.conf.jinja' in LOGSTASH_MERGED.defined_pipelines.search %}
{%     do LOGSTASH_MERGED.defined_pipelines.search.remove('so/0900_input_redis.conf.jinja') %}
{%   endif %}
{%   if 'so/0800_input_kafka.conf.jinja' not in LOGSTASH_MERGED.defined_pipelines.search %}
{%     do LOGSTASH_MERGED.defined_pipelines.search.append('so/0800_input_kafka.conf.jinja') %}
{%   endif %}
```

When Kafka is enabled:
- Manager nodes may have Logstash disabled unless explicitly configured
- Search nodes consume from Kafka topics instead of Redis
- Kafka client certificates are required ([salt/logstash/enabled.sls:84-86]())

Sources: [salt/logstash/map.jinja:1-55](), [salt/logstash/init.sls:1-14](), [salt/logstash/enabled.sls:1-157]()

### Container Deployment

The Logstash container is deployed via [salt/logstash/enabled.sls:28-99]() with role-specific configurations:

```yaml
so-logstash:
  docker_container.running:
    - image: {{ GLOBALS.registry_host }}:5000/{{ GLOBALS.image_repo }}/so-logstash:{{ GLOBALS.so_version }}
    - hostname: so-logstash
    - networks:
      - sobridge:
        - ipv4_address: {{ DOCKER.containers['so-logstash'].ip }}
    - environment:
      - LS_JAVA_OPTS=-Xms{{ lsheap }} -Xmx{{ lsheap }}
    - binds:
      - /opt/so/conf/logstash/pipelines:/usr/share/logstash/pipelines:ro
      - /opt/so/conf/elasticsearch/templates/:/templates/:ro
```

#### Volume Mounts by Role

| Volume | Purpose | Mounted On |
|--------|---------|------------|
| `/opt/so/conf/logstash/pipelines` | Pipeline configuration files | All nodes |
| `/opt/so/conf/elasticsearch/templates/` | Index templates for output | All nodes |
| `/etc/pki/filebeat.crt`, `/etc/pki/filebeat.p8` | Beats input SSL | Manager/receiver nodes |
| `/etc/pki/elasticfleet-logstash.crt/key` | Elastic Agent input SSL | Manager/fleet/receiver nodes |
| `/etc/pki/kafka-logstash.p12` | Kafka client auth | Kafka-enabled nodes |
| `/opt/so/conf/ca/cacerts` | Java truststore | Non-receiver/fleet nodes |

See [salt/logstash/enabled.sls:59-98]() for complete mount configuration.

### Security Configuration

Logstash secures communications using multiple certificates based on input/output types:

#### Beats Input Certificates

For receiving data from Filebeat, Logstash uses certificates generated with the `filebeat` signing policy. The private key is converted to PKCS#8 format for use with the Beats input plugin:

```yaml
# Certificate mounted as:
- /etc/pki/filebeat.crt:/usr/share/logstash/filebeat.crt:ro
- /etc/pki/filebeat.p8:/usr/share/logstash/filebeat.key:ro
```

Reference: [salt/logstash/enabled.sls:76-77]()

#### Elastic Agent Input Certificates

For Elastic Agent connections, separate certificates are used:
- `elasticfleet-logstash.crt/key` - Main Elastic Agent input
- `elasticfleet-lumberjack.crt/key` - Lumberjack protocol input

Reference: [salt/logstash/enabled.sls:71-74]()

#### Kafka Authentication (when enabled)

When using Kafka as the pipeline queue:
```yaml
- /etc/pki/kafka-logstash.p12:/usr/share/logstash/kafka-logstash.p12:ro
- /opt/so/conf/kafka/kafka-truststore.jks:/etc/pki/kafka-truststore.jks:ro
```

The PKCS#12 keystore contains client certificate and key for mutual TLS authentication with Kafka brokers.

Reference: [salt/logstash/enabled.sls:84-86]()

Sources: [salt/logstash/enabled.sls:28-99](), [salt/logstash/enabled.sls:59-98]()

## Kibana Configuration

Kibana provides the web-based interface for querying and visualizing Elasticsearch data. In Security Onion, Kibana is primarily accessed through the SOC Console, but it also provides backend services for Fleet Server and Security Solution features.

### Deployment Architecture

Kibana is deployed as the `so-kibana` container via [salt/kibana/init.sls:8-16]():

```sls
include:
{% if KIBANAMERGED.enabled %}
  - kibana.enabled
  - kibana.so_config_load
  - kibana.so_securitySolution_load
  - kibana.so_dashboard_load
{% else %}
  - kibana.disabled
{% endif %}
```

The deployment includes:
- **kibana.enabled**: Core Kibana container deployment
- **kibana.so_config_load**: Security Onion-specific configuration
- **kibana.so_securitySolution_load**: Security Solution feature enablement
- **kibana.so_dashboard_load**: Pre-built dashboard installation

### Integration with SOC Console

While Kibana provides visualization capabilities, Security Onion uses the SOC Console as the primary user interface. The relationship is:

```mermaid
flowchart TD
    Users["Security Analysts"]
    
    SOC["SOC Web Console<br/>so-soc container<br/>Port 443"]
    Kibana["Kibana<br/>so-kibana container<br/>Port 5601"]
    FleetAPI["Fleet Server API<br/>Agent Management"]
    
    ES["Elasticsearch<br/>so-elasticsearch<br/>Port 9200"]
    
    Users -->|"HTTPS"| SOC
    SOC -->|"API Proxy"| Kibana
    SOC -->|"Direct Queries"| ES
    Kibana -->|"Fleet API"| FleetAPI
    Kibana -->|"Search/Aggregate"| ES
    FleetAPI -.->|"Stored in"| ES
```

Key integration points:
- SOC proxies specific Kibana API endpoints for dashboards and saved objects
- Fleet Server agent management APIs are exposed through Kibana
- Kibana Security Solution features are used for detection rules
- Direct Elasticsearch queries bypass Kibana for performance

Sources: [salt/kibana/init.sls:1-17]()

## Ingest Pipelines

Elasticsearch ingest pipelines provide document-level processing before indexing. Security Onion uses ingest pipelines for field normalization, enrichment, and data transformation.

### Pipeline Management

Ingest pipelines are managed through [salt/elasticsearch/enabled.sls:189-194]():

```sls
so-elasticsearch-pipelines:
  cmd.run:
    - name: /usr/sbin/so-elasticsearch-pipelines {{ GLOBALS.hostname }}
    - require:
      - docker_container: so-elasticsearch
```

Pipeline definitions are stored in [salt/elasticsearch/files/ingest/]() and loaded into Elasticsearch using the Ingest API.

### Custom Pipeline Support

Custom ingest pipelines can be defined in pillar data under `elasticsearch.pipelines`. Each pipeline consists of:

```yaml
elasticsearch:
  pipelines:
    custom001:
      description: "Custom pipeline description"
      processors: |
        [
          { "set": { "field": "custom.field", "value": "custom_value" } }
        ]
```

Configuration options are documented in [salt/elasticsearch/soc_elasticsearch.yaml:66-86]().

### Example: Agent Monitor Pipeline

The `elasticagent.monitor` pipeline processes agent health monitoring logs:

**Pipeline definition** ([salt/elasticsearch/files/ingest/elasticagent.monitor]()):
```json
{
  "processors": [
    { "set": { "field": "event.dataset", "value": "gridmetrics.agents" } },
    { "set": { "field": "event.module", "value": "gridmetrics" } },
    { "remove": { "field": ["host", "elastic_agent", "agent"] } },
    { "json": { "field": "message", "add_to_root": true } }
  ]
}
```

**Associated component template** ([salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json]()):
```json
{
  "template": {
    "mappings": {
      "properties": {
        "agent": {
          "properties": {
            "hostname": { "type": "keyword" },
            "status": { "type": "keyword" },
            "offline_duration_hours": { "type": "integer" }
          }
        }
      }
    }
  }
}
```

This pipeline is used by the agent monitoring system configured in [salt/manager/defaults.yaml:8-16]().

Sources: [salt/elasticsearch/enabled.sls:189-194](), [salt/elasticsearch/files/ingest/elasticagent.monitor](), [salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json](), [salt/elasticsearch/soc_elasticsearch.yaml:66-86]()

## Cluster Configuration

Elasticsearch operates as a distributed cluster, with node discovery and role assignment managed through Salt configuration.

### Node Discovery

The [salt/elasticsearch/config.map.jinja:11-43]() logic builds a list of seed hosts for cluster formation:

```jinja
{% set ELASTICSEARCH_SEED_HOSTS = [] %}
{% set node_data = salt['pillar.get']('elasticsearch:nodes', {}) %}
{% for node_type, node_details in node_data.items() | sort %}
{%   if node_type != 'heavynode' %}
{%     for hostname in node_data[node_type].keys() %}
{%       do ELASTICSEARCH_SEED_HOSTS.append({hostname:node_details[hostname].ip}) %}
{%     endfor %}
{%   endif %}
{% endfor %}
```

Heavy nodes are excluded from the seed host list as they run single-node clusters. For multi-node deployments, the seed hosts are added to the `discovery.seed_hosts` configuration.

### Node Roles

Elasticsearch node roles are defined in [salt/elasticsearch/defaults.yaml:656-676]() under the `so_roles` section and applied per node type:

```yaml
so_roles:
  so-manager:
    config:
      node:
        roles: ["data", "ingest", "master", "ml", "remote_cluster_client", "transform"]
  so-searchnode:
    config:
      node:
        roles: ["data", "ingest", "remote_cluster_client"]
```

The final role assignment happens in [salt/elasticsearch/config.map.jinja:63]():
```jinja
{% do ELASTICSEARCHMERGED.config.node.update({'roles': ELASTICSEARCHMERGED.so_roles[GLOBALS.role].config.node.roles}) %}
```

#### Node Role Definitions

| Node Type | Roles | Purpose | Reference |
|-----------|-------|---------|-----------|
| `so-manager` | `data, ingest, master, ml, remote_cluster_client, transform` | Full-featured master node | [salt/elasticsearch/defaults.yaml:657-660]() |
| `so-searchnode` | `data, ingest, remote_cluster_client` | Data storage and search | [salt/elasticsearch/defaults.yaml:668-671]() |
| `so-standalone` | `data, ingest, master, ml, remote_cluster_client, transform` | Single-node deployment | [salt/elasticsearch/defaults.yaml:661-664]() |
| `so-heavynode` | `data, ingest, master, ml, remote_cluster_client, transform` | Combined sensor+search | [salt/elasticsearch/defaults.yaml:665-667]() |

### Cluster Name and Hostname

Each node's cluster name and hostname are dynamically set in [salt/elasticsearch/config.map.jinja:48-50]():

```jinja
{% do ELASTICSEARCHDEFAULTS.elasticsearch.config.node.update({'name': GLOBALS.hostname}) %}
{% do ELASTICSEARCHDEFAULTS.elasticsearch.config.cluster.update({'name': GLOBALS.hostname}) %}
{% do ELASTICSEARCHDEFAULTS.elasticsearch.config.transport.update({'publish_host': GLOBALS.hostname}) %}
```

This ensures proper node identification in distributed deployments with multiple Elasticsearch instances.

Sources: [salt/elasticsearch/config.map.jinja:1-64](), [salt/elasticsearch/defaults.yaml:656-676]()

## Data Retention and Storage Management

### Disk Space Management

Elasticsearch monitors disk usage and takes protective actions based on configurable thresholds defined in [salt/elasticsearch/defaults.yaml:10-18]():

```yaml
cluster:
  routing:
    allocation:
      disk:
        threshold_enabled: true
        watermark:
          flood_stage: 90%
          high: 85%
          low: 80%
```

| Threshold | Default | Action | Configuration Key |
|-----------|---------|--------|-------------------|
| Low Watermark | 80% | Warning, no action | `cluster.routing.allocation.disk.watermark.low` |
| High Watermark | 85% | No new shards allocated to node | `cluster.routing.allocation.disk.watermark.high` |
| Flood Stage | 90% | Block writes to indices on node | `cluster.routing.allocation.disk.watermark.flood_stage` |

These settings are configurable via SOC UI under Elasticsearch cluster configuration ([salt/elasticsearch/soc_elasticsearch.yaml:37-52]()).

Sources: [salt/elasticsearch/defaults.yaml:10-18](), [salt/elasticsearch/soc_elasticsearch.yaml:37-52]()

### Index Cleanup

The `index_clean` setting ([salt/elasticsearch/defaults.yaml:4]()) enables disk-based index cleanup in addition to ILM-based deletion. This is particularly important for standalone, evaluation, and heavy node deployments where disk space is limited.

#### Cleanup Process

The cleanup runs via cron on applicable nodes ([salt/elasticsearch/enabled.sls:208-226]()):

```sls
{% if grains.role in ['so-eval', 'so-standalone', 'so-heavynode'] %}
{%   if ELASTICSEARCHMERGED.index_clean %}
so-elasticsearch-indices-delete:
  cron.present:
    - name: /usr/sbin/so-elasticsearch-indices-delete > /opt/so/log/elasticsearch/cron-elasticsearch-indices-delete.log 2>&1
    - identifier: so-elasticsearch-indices-delete
    - minute: '*/5'
```

The `so-elasticsearch-indices-delete` script runs every 5 minutes and:
1. Checks cluster disk usage against configured retention percentage
2. Identifies indices eligible for deletion based on age
3. Deletes oldest indices first when disk usage exceeds retention threshold
4. Respects ILM delete phase settings as minimum retention

#### Configuration

Cleanup behavior is controlled by:

| Setting | Purpose | Reference |
|---------|---------|-----------|
| `elasticsearch.index_clean` | Enable/disable disk-based cleanup | [salt/elasticsearch/defaults.yaml:4]() |
| `elasticsearch.retention.retention_pct` | Target disk usage percentage for multi-node | [salt/elasticsearch/soc_elasticsearch.yaml:18-22]() |
| ILM `delete.min_age` | Minimum retention period per index | [salt/elasticsearch/defaults.yaml:80-83]() |

**Note**: Managed clusters (manager + search nodes) use only ILM policies. Index cleanup by disk is disabled ([salt/elasticsearch/enabled.sls:205-207]()).

Sources: [salt/elasticsearch/defaults.yaml:4](), [salt/elasticsearch/enabled.sls:205-226](), [salt/elasticsearch/soc_elasticsearch.yaml:14-22]()

## Integration with Fleet and Managed Integrations

Security Onion dynamically extends Elasticsearch configuration based on Fleet-managed integrations. This allows the system to automatically adapt index templates and ILM policies for newly installed integration packages.

### Dynamic Integration Index Generation

The [salt/elasticfleet/integration-defaults.map.jinja]() file (referenced by [salt/elasticsearch/template.map.jinja:18-26]()) generates index configurations for Fleet integrations:

```jinja
{% if salt['file.file_exists']('/opt/so/state/esfleet_package_components.json') %}
{%   from 'elasticfleet/integration-defaults.map.jinja' import ADDON_INTEGRATION_DEFAULTS %}
{%   for index, settings in ADDON_INTEGRATION_DEFAULTS.items() %}
{%     do ES_INDEX_SETTINGS_ORIG.update({index: settings}) %}
{%   endfor %}
{% endif %}
```

This process reads metadata from:
- `/opt/so/state/esfleet_package_components.json` - Component template mappings
- `/opt/so/state/esfleet_component_templates.json` - Template definitions

These files are populated by the Fleet package registry when integrations are installed.

### Managed Integration UI Configuration

The `manager.managed_integrations` pillar setting ([salt/manager/soc_manager.yaml:81-87]()) controls which integrations appear in the SOC configuration interface:

```yaml
manager:
  managed_integrations:
    description: List of integrations to add into SOC config UI. Enter the full or partial integration name.
    forcedType: "[]string"
    multiline: True
    global: True
```

The [salt/manager/managed_soc_annotations.sls]() state dynamically updates:
1. `salt/elasticsearch/soc_elasticsearch.yaml` - Adds UI metadata for matched integrations
2. `salt/elasticsearch/defaults.yaml` - Adds default configuration for "Revert to default" functionality

This allows administrators to configure index settings and ILM policies for custom integrations through the SOC interface without manually editing configuration files.

### Example: Endpoint Metrics Index

Fleet-managed Elastic Defend endpoints generate metrics stored in the `so-metrics-endpoint.metadata` index:

**Index Configuration** ([salt/elasticsearch/defaults.yaml]() - dynamically added):
```yaml
so-metrics-endpoint_x_metadata:
  index_template:
    index_patterns:
    - metrics-endpoint.metadata-*
    composed_of:
    - endpoint-metadata-mappings
    - common-settings
```

**UI Configuration** ([salt/elasticsearch/soc_elasticsearch.yaml:582-584]()):
```yaml
so-metrics-endpoint_x_metadata: *indexSettings
```

This configuration is generated when the Elastic Defend integration is installed and `endpoint` is listed in `manager.managed_integrations`.

Sources: [salt/elasticsearch/template.map.jinja:18-26](), [salt/manager/managed_soc_annotations.sls:1-55](), [salt/manager/soc_manager.yaml:81-87](), [salt/manager/defaults.yaml:1-17]()

## Complete Data Flow Architecture

This diagram shows the complete flow of security data through the Elasticsearch Stack, including all processing stages and component interactions:

```mermaid
flowchart TD
    subgraph Sources["Data Collection Sources"]
        Zeek["Zeek NSM<br/>zeek.log"]
        Suricata["Suricata IDS<br/>eve.json"]
        Filebeat["Filebeat<br/>System Logs"]
        Agents["Elastic Agents<br/>Endpoint Data"]
    end
    
    subgraph Queue["Queue Layer - Redis or Kafka"]
        Redis["so-redis container<br/>Lists: suricata, zeek"]
        Kafka["Kafka Brokers<br/>Topics: suricata, zeek"]
    end
    
    subgraph Pipeline["Logstash Processing"]
        LSInput["Input Plugins<br/>0010_input_beats.conf<br/>0800_input_kafka.conf<br/>0900_input_redis.conf"]
        LSFilter["Filter Plugins<br/>Grok, Mutate, GeoIP"]
        LSOutput["Output Plugin<br/>9998_output_elasticsearch.conf"]
    end
    
    subgraph Ingest["Elasticsearch Ingest"]
        IngestPipelines["Ingest Pipelines<br/>common, logscan.alert<br/>elasticagent.monitor"]
        Templates["Index Templates<br/>so-common-template.json<br/>so-zeek-template.json"]
    end
    
    subgraph Storage["Elasticsearch Storage"]
        HotIndices["Hot Indices<br/>logs-*-so-YYYY.MM.DD-000001"]
        WarmIndices["Warm Indices<br/>After 30d rollover"]
        ColdIndices["Cold Indices<br/>After 60d from rollover"]
    end
    
    subgraph Lifecycle["ILM Management"]
        Rollover["Rollover Action<br/>30d or 50GB"]
        Shrink["Shrink Action<br/>Reduce shard count"]
        Delete["Delete Action<br/>After 365d"]
    end
    
    subgraph Access["Query & Visualization"]
        Kibana["so-kibana container<br/>Port 5601"]
        SOC["SOC Console<br/>so-soc container<br/>Port 443"]
        ElastAlert["so-elastalert<br/>Sigma Rules"]
    end
    
    Zeek --> Filebeat
    Suricata --> Filebeat
    Filebeat --> Redis
    Filebeat --> Kafka
    Agents --> LSInput
    
    Redis --> LSInput
    Kafka --> LSInput
    
    LSInput --> LSFilter
    LSFilter --> LSOutput
    LSOutput --> IngestPipelines
    
    IngestPipelines --> Templates
    Templates --> HotIndices
    
    HotIndices --> Rollover
    Rollover --> WarmIndices
    WarmIndices --> ColdIndices
    ColdIndices --> Delete
    
    Shrink -.->|"Applied during<br/>warm/cold"| WarmIndices
    
    HotIndices --> Kibana
    HotIndices --> SOC
    HotIndices --> ElastAlert
```

### Key Components and File References

| Component | Container Name | Configuration | Port |
|-----------|----------------|---------------|------|
| Elasticsearch | `so-elasticsearch` | [salt/elasticsearch/enabled.sls:23-101]() | 9200, 9300 |
| Logstash | `so-logstash` | [salt/logstash/enabled.sls:28-99]() | 5044, 9600 |
| Kibana | `so-kibana` | [salt/kibana/init.sls:8-16]() | 5601 |
| Redis | `so-redis` | [salt/redis/init.sls:9-14]() | 6379 |
| ElastAlert | `so-elastalert` | [salt/elastalert/init.sls:8-13]() | N/A |

Sources: [salt/elasticsearch/enabled.sls:23-101](), [salt/logstash/enabled.sls:28-99](), [salt/logstash/map.jinja:34-54](), [salt/elasticsearch/template.map.jinja:1-116](), [salt/kibana/init.sls:8-16]()

## Configuration Management via Salt

The Elasticsearch Stack configuration uses a hierarchical merge system that combines defaults, global settings, and node-specific overrides. This section describes the Salt-based configuration management flow.

### Configuration Merge Hierarchy

```mermaid
flowchart TD
    Defaults["salt/elasticsearch/defaults.yaml<br/>Base configuration"]
    SOCAnnotations["salt/elasticsearch/soc_elasticsearch.yaml<br/>UI metadata"]
    GlobalPillar["Pillar: elasticsearch (global)<br/>System-wide overrides"]
    NodePillar["Pillar: minion-specific<br/>Node customizations"]
    
    ConfigMap["salt/elasticsearch/config.map.jinja<br/>ELASTICSEARCHMERGED variable"]
    TemplateMap["salt/elasticsearch/template.map.jinja<br/>ES_INDEX_SETTINGS variable"]
    
    ConfigYAML["/opt/so/conf/elasticsearch/elasticsearch.yml"]
    IndexTemplates["/opt/so/conf/elasticsearch/templates/index/"]
    ILMPolicies["Elasticsearch ILM API"]
    
    Container["so-elasticsearch container<br/>Docker deployment"]
    
    Defaults --> ConfigMap
    GlobalPillar --> ConfigMap
    NodePillar --> ConfigMap
    
    Defaults --> TemplateMap
    GlobalPillar --> TemplateMap
    NodePillar --> TemplateMap
    
    ConfigMap --> ConfigYAML
    TemplateMap --> IndexTemplates
    TemplateMap --> ILMPolicies
    
    ConfigYAML --> Container
    SOCAnnotations -.->|"Defines UI"| GlobalPillar
```

### Configuration Variables

| Variable | Defined In | Purpose |
|----------|------------|---------|
| `ELASTICSEARCHDEFAULTS` | [salt/elasticsearch/config.map.jinja:7]() | Imported base defaults |
| `ELASTICSEARCHMERGED` | [salt/elasticsearch/config.map.jinja:52]() | Final merged configuration for deployment |
| `ES_INDEX_SETTINGS` | [salt/elasticsearch/template.map.jinja:34]() | Processed index templates and ILM policies |
| `ELASTICSEARCH_SEED_HOSTS` | [salt/elasticsearch/config.map.jinja:12]() | Cluster discovery seed hosts |
| `ELASTICSEARCH_NODES` | [salt/elasticsearch/config.map.jinja:23]() | All nodes running Elasticsearch |

### Salt State Application Flow

1. **State Execution**: `salt-call state.apply elasticsearch` triggers [salt/elasticsearch/init.sls:8-13]()
2. **Configuration Merge**: [salt/elasticsearch/config.map.jinja]() produces `ELASTICSEARCHMERGED`
3. **Template Processing**: [salt/elasticsearch/template.map.jinja]() produces `ES_INDEX_SETTINGS`
4. **File Generation**: Salt states render configuration files from templates
5. **Container Deployment**: [salt/elasticsearch/enabled.sls:23-101]() creates Docker container
6. **Post-Deployment**: Scripts load templates, ILM policies, and roles

### Template Generation Example

The [salt/elasticsearch/enabled.sls:120-133]() loop generates index templates:

```sls
{% for index, settings in ES_INDEX_SETTINGS.items() %}
{%  if settings.index_template is defined %}
es_index_template_{{index}}:
  file.managed:
    - name: /opt/so/conf/elasticsearch/templates/index/{{ index }}-template.json
    - source: salt://elasticsearch/base-template.json.jinja
    - defaults:
      TEMPLATE_CONFIG: {{ settings.index_template }}
    - template: jinja
{%  endif %}
{% endfor %}
```

This creates files like:
- `/opt/so/conf/elasticsearch/templates/index/so-common-template.json`
- `/opt/so/conf/elasticsearch/templates/index/so-zeek-template.json`

Each template file is then loaded by `so-elasticsearch-templates-load` ([salt/elasticsearch/enabled.sls:180-187]()).

Sources: [salt/elasticsearch/config.map.jinja:1-64](), [salt/elasticsearch/template.map.jinja:1-116](), [salt/elasticsearch/init.sls:6-13](), [salt/elasticsearch/enabled.sls:1-237]()

## Advanced Configuration Topics

### Elasticsearch Cluster Settings

Global cluster settings can be managed via the `so-elasticsearch-cluster-settings` script ([salt/elasticsearch/enabled.sls:156-164]()):

```sls
so-es-cluster-settings:
  cmd.run:
    - name: /usr/sbin/so-elasticsearch-cluster-settings
    - require:
      - docker_container: so-elasticsearch
```

This script applies cluster-wide settings like:
- Default replica counts
- Cluster routing allocation
- Search and indexing performance tuning

### Custom Ingest Pipelines

Define custom ingest pipelines in pillar data ([salt/elasticsearch/soc_elasticsearch.yaml:66-86]()):

```yaml
elasticsearch:
  pipelines:
    custom001:
      description: "Custom pipeline for special processing"
      processors: |
        [
          { "set": { "field": "custom.category", "value": "security" } },
          { "uppercase": { "field": "custom.category" } }
        ]
```

Up to 10 custom pipelines can be configured (custom001 through custom010).

### Heap Size Tuning

Elasticsearch heap size is configured in the container environment ([salt/elasticsearch/enabled.sls:47]()):

```yaml
- ES_JAVA_OPTS=-Xms{{ GLOBALS.elasticsearch.es_heap }} -Xmx{{ GLOBALS.elasticsearch.es_heap }}
```

The `GLOBALS.elasticsearch.es_heap` value is calculated based on node resources and can be overridden via pillar. Logstash heap is similarly configured in [salt/logstash/enabled.sls:49]().

### Index Sorting Optimization

Index sorting can improve query performance for time-series data. Enable via [salt/elasticsearch/defaults.yaml:142-143]():

```yaml
index_sorting: true
index_template:
  template:
    settings:
      index:
        sort:
          field: '@timestamp'
          order: desc
```

When enabled, documents are sorted at index time. The [salt/elasticsearch/template.map.jinja:60-62]() logic removes sort configuration when `index_sorting: false`.

### Repository Snapshots

Snapshot repositories can be configured for backup purposes. Add repository paths in pillar:

```yaml
elasticsearch:
  config:
    path:
      repo:
        - /nsm/elasticsearch/backup
```

The [salt/elasticsearch/config.map.jinja:54-61]() logic verifies directory existence before mounting. Repositories are mounted in the container ([salt/elasticsearch/enabled.sls:73-76]()):

```yaml
{% if ELASTICSEARCHMERGED.config.path.get('repo', False) %}
  {% for repo in ELASTICSEARCHMERGED.config.path.repo %}
- {{ repo }}:{{ repo }}:rw
  {% endfor %}
{% endif %}
```

Sources: [salt/elasticsearch/enabled.sls:47-99](), [salt/elasticsearch/soc_elasticsearch.yaml:66-86](), [salt/elasticsearch/template.map.jinja:59-63](), [salt/elasticsearch/config.map.jinja:54-61]()

## Related Wiki Pages

For information about the Security Onion Console (SOC) web interface, see [SOC Web Interface](#7).

For information about Elastic Fleet and agent management, see [Elastic Fleet and Agent Management](#8).

---

# Page: Elasticsearch Configuration

# Elasticsearch Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elastalert/init.sls](salt/elastalert/init.sls)
- [salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json](salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list](salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list)
- [salt/elasticsearch/config.map.jinja](salt/elasticsearch/config.map.jinja)
- [salt/elasticsearch/defaults.yaml](salt/elasticsearch/defaults.yaml)
- [salt/elasticsearch/enabled.sls](salt/elasticsearch/enabled.sls)
- [salt/elasticsearch/files/ingest/elasticagent.monitor](salt/elasticsearch/files/ingest/elasticagent.monitor)
- [salt/elasticsearch/files/ingest/logscan.alert](salt/elasticsearch/files/ingest/logscan.alert)
- [salt/elasticsearch/init.sls](salt/elasticsearch/init.sls)
- [salt/elasticsearch/soc_elasticsearch.yaml](salt/elasticsearch/soc_elasticsearch.yaml)
- [salt/elasticsearch/template.map.jinja](salt/elasticsearch/template.map.jinja)
- [salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json](salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json)
- [salt/kibana/init.sls](salt/kibana/init.sls)
- [salt/logstash/enabled.sls](salt/logstash/enabled.sls)
- [salt/logstash/init.sls](salt/logstash/init.sls)
- [salt/logstash/map.jinja](salt/logstash/map.jinja)
- [salt/manager/defaults.yaml](salt/manager/defaults.yaml)
- [salt/manager/managed_soc_annotations.sls](salt/manager/managed_soc_annotations.sls)
- [salt/manager/map.jinja](salt/manager/map.jinja)
- [salt/manager/soc_manager.yaml](salt/manager/soc_manager.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-agent-monitor](salt/manager/tools/sbin_jinja/so-elastic-agent-monitor)
- [salt/redis/init.sls](salt/redis/init.sls)

</details>



Elasticsearch provides the core data storage and search capabilities for Security Onion. This page details how Elasticsearch is configured through Salt states, including cluster setup, node discovery, heap sizing, security settings, and role-based node configuration. For index lifecycle management, see page [6.2](). For Logstash pipeline configuration, see page [6.3]().

## Overview

Elasticsearch is deployed as the `so-elasticsearch` Docker container, configured via Salt states in [salt/elasticsearch/]() with settings merged from [salt/elasticsearch/defaults.yaml]() and pillar overrides. The configuration process involves:

1. Merging default settings with pillar data via [salt/elasticsearch/config.map.jinja]()
2. Generating `elasticsearch.yml` from templates
3. Creating index templates and ILM policies from [salt/elasticsearch/template.map.jinja]()
4. Configuring node roles and discovery based on deployment type
5. Mounting SSL certificates generated by the internal CA

**Key Configuration Flow**

```mermaid
flowchart TD
    A["defaults.yaml"] --> B["config.map.jinja"]
    C["Pillar Data"] --> B
    B --> D["ELASTICSEARCHMERGED"]
    
    D --> E["elasticsearch.yml"]
    D --> F["Node Roles"]
    D --> G["Discovery Settings"]
    
    H["template.map.jinja"] --> I["ES_INDEX_SETTINGS"]
    I --> J["Index Templates"]
    I --> K["ILM Policies"]
    
    L["SSL States"] --> M["Certificates"]
    M --> N["so-elasticsearch Container"]
    E --> N
    F --> N
    G --> N
    J --> N
    K --> N
```

Sources: [salt/elasticsearch/config.map.jinja:1-64](), [salt/elasticsearch/template.map.jinja:1-116](), [salt/elasticsearch/enabled.sls:1-237]()

## Configuration Hierarchy

Elasticsearch configuration follows Security Onion's four-tier hierarchy (defaults → global pillars → node pillars → SOC overrides), with settings merged in [salt/elasticsearch/config.map.jinja]().

**Configuration Merge Process**

```mermaid
flowchart TD
    A["defaults.yaml<br/>Base Configuration"] --> B["config.map.jinja"]
    C["Global Pillar<br/>elasticsearch:config"] --> B
    D["Node Pillar<br/>Per-node Settings"] --> B
    
    B --> E["ELASTICSEARCHMERGED"]
    
    E --> F["Node Discovery<br/>seed_hosts/single-node"]
    E --> G["Node Roles<br/>master/data/ingest"]
    E --> H["Cluster Name<br/>hostname-based"]
    E --> I["Security Settings<br/>xpack.security"]
    
    F --> J["elasticsearch.yml"]
    G --> J
    H --> J
    I --> J
```

**Generated Configuration Files**

| File Path | Generated By | Purpose |
|-----------|--------------|---------|
| `/opt/so/conf/elasticsearch/elasticsearch.yml` | [salt/elasticsearch/config.sls]() | Main cluster configuration |
| `/opt/so/conf/elasticsearch/log4j2.properties` | [salt/elasticsearch/files/log4j2.properties]() | Logging configuration |
| `/opt/so/conf/elasticsearch/templates/index/*.json` | [salt/elasticsearch/enabled.sls:122-133]() | Index templates |
| `/opt/so/conf/elasticsearch/ingest/*.json` | [salt/elasticsearch/config.sls]() | Ingest pipelines |
| `/opt/so/conf/elasticsearch/users` | [salt/elasticsearch/config.sls]() | X-Pack native user store |
| `/opt/so/conf/elasticsearch/users_roles` | [salt/elasticsearch/config.sls]() | Role mappings |

Sources: [salt/elasticsearch/config.map.jinja:6-64](), [salt/elasticsearch/enabled.sls:6-14]()

## Container Deployment

The `so-elasticsearch` container is deployed via [salt/elasticsearch/enabled.sls:23-101]() with configuration determined by node role and cluster topology.

**Container Configuration Architecture**

```mermaid
flowchart TD
    A["docker_container.running<br/>so-elasticsearch"] --> B["Image"]
    A --> C["Networks"]
    A --> D["Environment"]
    A --> E["Binds"]
    
    B --> B1["{{ GLOBALS.registry_host }}:5000/so-elasticsearch"]
    
    C --> C1["sobridge<br/>{{ DOCKER.containers['so-elasticsearch'].ip }}"]
    
    D --> D1["ES_JAVA_OPTS<br/>-Xms{{ es_heap }} -Xmx{{ es_heap }}"]
    D --> D2["discovery.type=single-node<br/>(eval/standalone/heavynode)"]
    
    E --> E1["/opt/so/conf/elasticsearch/elasticsearch.yml:/usr/share/elasticsearch/config/elasticsearch.yml:ro"]
    E --> E2["/nsm/elasticsearch:/usr/share/elasticsearch/data:rw"]
    E --> E3["/etc/pki/elasticsearch.crt:/usr/share/elasticsearch/config/elasticsearch.crt:ro"]
    E --> E4["/opt/so/conf/ca/cacerts:/usr/share/elasticsearch/jdk/lib/security/cacerts:ro"]
```

**Node Discovery Configuration**

The discovery mechanism is set in [salt/elasticsearch/enabled.sls:44-46]():

```yaml
# Single-node mode for standalone deployments
{% if (GLOBALS.role in GLOBALS.manager_roles and ELASTICSEARCH_SEED_HOSTS | length == 1) or GLOBALS.role == 'so-heavynode' %}
  - discovery.type=single-node
{% endif %}
```

For multi-node clusters, seed hosts are configured in [salt/elasticsearch/config.map.jinja:32-36]():

```jinja
{% if ELASTICSEARCH_SEED_HOSTS | length > 1 %}
  {% do ELASTICSEARCHDEFAULTS.elasticsearch.config.update({'discovery': {'seed_hosts': []}}) %}
  {% for NODE in ELASTICSEARCH_SEED_HOSTS %}
    {% do ELASTICSEARCHDEFAULTS.elasticsearch.config.discovery.seed_hosts.append(NODE.keys()|first) %}
  {% endfor %}
{% endif %}
```

**Extra Hosts for Cluster Communication**

Node-to-node communication uses hostname resolution via [salt/elasticsearch/enabled.sls:33-37]():

```yaml
extra_hosts:
{% for node in ELASTICSEARCH_NODES %}
  {% for hostname, ip in node.items() %}
    - {{hostname}}:{{ip}}
  {% endfor %}
{% endfor %}
```

Sources: [salt/elasticsearch/enabled.sls:23-101](), [salt/elasticsearch/config.map.jinja:11-43]()

## Node Roles and Cluster Configuration

Elasticsearch node roles are configured based on the Security Onion role, defined in [salt/elasticsearch/defaults.yaml:656-668]() and applied in [salt/elasticsearch/config.map.jinja:63]().

**Node Role Mapping**

| Security Onion Role | Elasticsearch Roles | Configuration Path |
|---------------------|---------------------|-------------------|
| `so-manager` | `['master', 'data_hot', 'data_warm', 'data_cold', 'data_content', 'ingest', 'remote_cluster_client']` | `ELASTICSEARCHMERGED.so_roles['so-manager'].config.node.roles` |
| `so-standalone` | Same as manager | `ELASTICSEARCHMERGED.so_roles['so-standalone']` |
| `so-eval` | Same as manager | `ELASTICSEARCHMERGED.so_roles['so-eval']` |
| `so-searchnode` | `['data_hot', 'data_warm', 'data_cold', 'data_content', 'ingest', 'remote_cluster_client']` | `ELASTICSEARCHMERGED.so_roles['so-searchnode']` |
| `so-heavynode` | `['data_hot', 'data_warm', 'data_cold', 'data_content', 'ingest', 'remote_cluster_client']` | `ELASTICSEARCHMERGED.so_roles['so-heavynode']` |

**Cluster Name and Node Name**

Set in [salt/elasticsearch/config.map.jinja:48-50]():

```jinja
{% do ELASTICSEARCHDEFAULTS.elasticsearch.config.node.update({'name': GLOBALS.hostname}) %}
{% do ELASTICSEARCHDEFAULTS.elasticsearch.config.cluster.update({'name': GLOBALS.hostname}) %}
{% do ELASTICSEARCHDEFAULTS.elasticsearch.config.transport.update({'publish_host': GLOBALS.hostname}) %}
```

**Cluster Discovery for Search Nodes**

Search nodes connect to the manager in [salt/elasticsearch/config.map.jinja:38-43]():

```jinja
{% elif grains.id.split('_') | last == 'searchnode' %}
  {% if HIGHLANDER %}
    {% do ELASTICSEARCHDEFAULTS.elasticsearch.config.node.roles.extend(['ml', 'master', 'transform']) %}
  {% endif %}
  {% do ELASTICSEARCHDEFAULTS.elasticsearch.config.update({'discovery': {'seed_hosts': [GLOBALS.manager]}}) %}
{% endif %}
```

Sources: [salt/elasticsearch/config.map.jinja:31-63](), [salt/elasticsearch/defaults.yaml:656-668]()

## Security Configuration

### SSL/TLS Settings

Elasticsearch security is configured via `xpack.security` in [salt/elasticsearch/defaults.yaml:39-61]().

**HTTP SSL Configuration**

```yaml
xpack:
  security:
    enabled: true
    http:
      ssl:
        enabled: true
        certificate: /usr/share/elasticsearch/config/elasticsearch.crt
        key: /usr/share/elasticsearch/config/elasticsearch.key
        certificate_authorities:
          - /usr/share/elasticsearch/config/ca.crt
        client_authentication: none
```

**Transport SSL Configuration**

```yaml
    transport:
      ssl:
        enabled: true
        certificate: /usr/share/elasticsearch/config/elasticsearch.crt
        key: /usr/share/elasticsearch/config/elasticsearch.key
        certificate_authorities:
          - /usr/share/elasticsearch/config/ca.crt
        verification_mode: none
```

**Certificate Mounts**

Certificates are mounted into the container in [salt/elasticsearch/enabled.sls:66-70]():

```yaml
binds:
  - /etc/pki/tls/certs/intca.crt:/usr/share/elasticsearch/config/ca.crt:ro
  - /etc/pki/elasticsearch.crt:/usr/share/elasticsearch/config/elasticsearch.crt:ro
  - /etc/pki/elasticsearch.key:/usr/share/elasticsearch/config/elasticsearch.key:ro
  - /etc/pki/elasticsearch.p12:/usr/share/elasticsearch/config/elasticsearch.p12:ro
```

The PKCS#12 keystore is generated via the `influxdb` signing policy in the SSL states for Java applications.

Sources: [salt/elasticsearch/defaults.yaml:39-61](), [salt/elasticsearch/enabled.sls:66-70]()

## Resource Management

### Heap Sizing

The Java heap is configured via the `ES_JAVA_OPTS` environment variable in [salt/elasticsearch/enabled.sls:47]():

```yaml
environment:
  - ES_JAVA_OPTS=-Xms{{ GLOBALS.elasticsearch.es_heap }} -Xmx{{ GLOBALS.elasticsearch.es_heap }} -Des.transport.cname_in_publish_address=true -Dlog4j2.formatMsgNoLookups=true
```

The `esheap` parameter is documented in [salt/elasticsearch/soc_elasticsearch.yaml:11-13]() and defaults are calculated based on available system memory.

### Disk Watermark Thresholds

Configured in [salt/elasticsearch/defaults.yaml:11-18]():

```yaml
cluster:
  routing:
    allocation:
      disk:
        threshold_enabled: true
        watermark:
          flood_stage: 90%
          high: 85%
          low: 80%
```

| Watermark | Default | Effect |
|-----------|---------|--------|
| `low` | 80% | Prevents allocation of new shards to node |
| `high` | 85% | Elasticsearch relocates shards away from node |
| `flood_stage` | 90% | Sets index.blocks.read_only_allow_delete on all indices |

### Process Limits

Set in [salt/elasticsearch/enabled.sls:48-51]():

```yaml
ulimits:
  - memlock=-1:-1
  - nofile=65536:65536
  - nproc=4096
```

Sources: [salt/elasticsearch/enabled.sls:47-51](), [salt/elasticsearch/defaults.yaml:11-18](), [salt/elasticsearch/soc_elasticsearch.yaml:11-13]()

## Authentication and Authorization

### Native User Store

Elasticsearch uses X-Pack's native realm for authentication. User files are generated by Salt and mounted into the container:

- `/opt/so/conf/elasticsearch/users` - User credentials (hashed)
- `/opt/so/conf/elasticsearch/users_roles` - Role mappings

These files are mounted read-only in [salt/elasticsearch/enabled.sls:71-72]():

```yaml
binds:
  - /opt/so/conf/elasticsearch/users_roles:/usr/share/elasticsearch/config/users_roles:ro
  - /opt/so/conf/elasticsearch/users:/usr/share/elasticsearch/config/users:ro
```

### Anonymous Access

Configured in [salt/elasticsearch/defaults.yaml:40-44]():

```yaml
xpack:
  security:
    authc:
      anonymous:
        authz_exception: true
        roles: []
        username: _anonymous
```

Anonymous users have no roles by default and receive authorization exceptions.

### Roles

Elasticsearch roles are loaded via [salt/elasticsearch/enabled.sls:196-203]():

```yaml
so-elasticsearch-roles-load:
  cmd.run:
    - name: /usr/sbin/so-elasticsearch-roles-load
    - cwd: /opt/so
    - template: jinja
    - require:
      - docker_container: so-elasticsearch
```

Sources: [salt/elasticsearch/enabled.sls:71-72,196-203](), [salt/elasticsearch/defaults.yaml:40-44]()

## Component Integration

### Logstash Output

Logstash connects to Elasticsearch using the Elasticsearch output plugin. Connection details are configured through the Logstash pipeline templates. See page [6.3]() for details.

### Kibana Connection

Kibana connects to Elasticsearch via the `sobridge` Docker network. Configuration is managed in the Kibana Salt states. See page [6.4]() for details.

### SOC API Access

The Security Onion Console accesses Elasticsearch using credentials stored in `/opt/so/conf/elasticsearch/curl.config`. This file contains:

- Authentication credentials
- Connection URL (typically `http://localhost:9200`)
- SSL verification settings

Scripts using the API (e.g., `so-elasticsearch-templates-load`) reference this config file via the `-K` curl option.

### Elastic Fleet Integration

Fleet Server writes data to Elasticsearch through Logstash or directly, depending on the Fleet output configuration. Fleet-managed indices use component templates prefixed with `so-fleet_*`.

Sources: [salt/elasticsearch/enabled.sls:156-188](), [salt/manager/tools/sbin_jinja/so-elastic-agent-monitor:12]()

## Configuration Management via SOC

### SOC Configuration Schema

UI configuration options are defined in [salt/elasticsearch/soc_elasticsearch.yaml](). This file maps pillar paths to UI elements with metadata:

```yaml
elasticsearch:
  config:
    cluster:
      name: 
        description: The name of the Security Onion Elasticsearch cluster
        readonly: True
        global: True
        helpLink: elasticsearch.html
```

### Managed Integration Annotations

When Fleet integrations are installed, their index settings can be exposed in the SOC UI via [salt/manager/managed_soc_annotations.sls:1-55](). This state:

1. Reads installed integrations from `/opt/so/state/esfleet_package_components.json`
2. Matches integration names against `manager:managed_integrations` pillar
3. Updates `soc_elasticsearch.yaml` to include matched integration settings
4. Updates `defaults.yaml` to enable "Revert to default" functionality

**Managed Integration Flow**

```mermaid
flowchart TD
    A["manager:managed_integrations<br/>Pillar List"] --> B["managed_soc_annotations.sls"]
    C["esfleet_package_components.json<br/>Installed Integrations"] --> B
    
    B --> D["ADDON_INTEGRATION_DEFAULTS<br/>integration-defaults.map.jinja"]
    
    D --> E["Update soc_elasticsearch.yaml<br/>Add UI Config Items"]
    D --> F["Update defaults.yaml<br/>Enable Revert to Default"]
    
    E --> G["SOC UI<br/>Configuration Display"]
    F --> G
```

Sources: [salt/elasticsearch/soc_elasticsearch.yaml:1-668](), [salt/manager/managed_soc_annotations.sls:1-55]()

## Ingest Pipelines

Ingest pipelines transform documents before indexing. Pipelines are stored in `/opt/so/conf/elasticsearch/ingest/` and loaded via [salt/elasticsearch/enabled.sls:189-195]():

```yaml
so-elasticsearch-pipelines:
  cmd.run:
    - name: /usr/sbin/so-elasticsearch-pipelines {{ GLOBALS.hostname }}
    - require:
      - docker_container: so-elasticsearch
      - file: so-elasticsearch-pipelines-script
```

### Pipeline Examples

**elasticagent.monitor Pipeline**

Defined in [salt/elasticsearch/files/ingest/elasticagent.monitor:1-36](), this pipeline processes agent monitoring logs:

```json
{
  "processors": [
    {
      "set": {
        "field": "event.dataset",
        "value": "gridmetrics.agents"
      }
    },
    {
      "json": {
        "field": "message",
        "add_to_root": true
      }
    }
  ]
}
```

**logscan.alert Pipeline**

Defined in [salt/elasticsearch/files/ingest/logscan.alert:1-30](), processes logscan alerts:

```json
{
  "processors": [
    { "set": { "field": "event.severity", "value": 2 } },
    { "json": { "field": "message", "add_to_root": true } },
    { "date": { "field": "start_time", "target_field": "@timestamp", "formats": [ "ISO8601", "UNIX" ] } }
  ]
}
```

### Custom Pipelines

Custom ingest pipelines can be defined in [salt/elasticsearch/defaults.yaml:65-86]():

```yaml
pipelines:
  custom001:
    description: Description of the ingest node pipeline
    processors: |
      - set:
          field: custom.field
          value: custom_value
```

Sources: [salt/elasticsearch/enabled.sls:189-195](), [salt/elasticsearch/files/ingest/elasticagent.monitor:1-36](), [salt/elasticsearch/files/ingest/logscan.alert:1-30](), [salt/elasticsearch/defaults.yaml:65-86]()

## Troubleshooting

Common issues and troubleshooting approaches:

| Issue | Troubleshooting Steps |
|-------|------------------------|
| High resource usage | Check JVM heap settings, disk watermarks, query load |
| Cluster status yellow/red | Verify node discovery, shard allocation, disk space |
| Index failures | Check templates, mappings, field limits |
| SSL errors | Verify certificates, trust chain, permissions |

Logs are available in `/opt/so/log/elasticsearch/` and can be viewed with standard Docker log commands.

Sources: [salt/elasticsearch/config.sls:175-181](), [salt/elasticsearch/enabled.sls:187-206]()

---

# Page: Index Management and Lifecycle Policies

# Index Management and Lifecycle Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json](salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list](salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list)
- [salt/elasticsearch/config.map.jinja](salt/elasticsearch/config.map.jinja)
- [salt/elasticsearch/defaults.yaml](salt/elasticsearch/defaults.yaml)
- [salt/elasticsearch/enabled.sls](salt/elasticsearch/enabled.sls)
- [salt/elasticsearch/files/ingest/elasticagent.monitor](salt/elasticsearch/files/ingest/elasticagent.monitor)
- [salt/elasticsearch/soc_elasticsearch.yaml](salt/elasticsearch/soc_elasticsearch.yaml)
- [salt/elasticsearch/template.map.jinja](salt/elasticsearch/template.map.jinja)
- [salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json](salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json)
- [salt/logstash/enabled.sls](salt/logstash/enabled.sls)
- [salt/logstash/map.jinja](salt/logstash/map.jinja)
- [salt/manager/defaults.yaml](salt/manager/defaults.yaml)
- [salt/manager/managed_soc_annotations.sls](salt/manager/managed_soc_annotations.sls)
- [salt/manager/map.jinja](salt/manager/map.jinja)
- [salt/manager/soc_manager.yaml](salt/manager/soc_manager.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-agent-monitor](salt/manager/tools/sbin_jinja/so-elastic-agent-monitor)

</details>



This page documents the Elasticsearch index management system in Security Onion, including index templates, component templates, Index Lifecycle Management (ILM) policies, and the configuration hierarchy that controls index behavior throughout their lifecycle.

For information about the overall Elasticsearch cluster configuration, see [Elasticsearch Configuration](#6.1). For details on Logstash data transformation pipelines, see [Logstash Configuration](#6.3).

## Overview

Security Onion manages Elasticsearch indices using a multi-layered template and policy system that provides:

- **Composable Index Templates**: Define index patterns, mappings, and settings
- **Component Templates**: Reusable mapping and settings fragments
- **ILM Policies**: Automate index lifecycle through hot/warm/cold/delete phases
- **Global Overrides**: Apply consistent settings across all indices
- **Index-Specific Configurations**: Fine-tune individual index behaviors

The system balances storage efficiency, query performance, and data retention requirements through automated lifecycle management.

Sources: [salt/elasticsearch/defaults.yaml:1-1411](), [salt/elasticsearch/soc_elasticsearch.yaml:1-671]()

## Index Template Architecture

Security Onion uses Elasticsearch's composable index template feature, where each index template references multiple component templates and defines lifecycle policies. Templates are automatically generated from pillar configuration and loaded into Elasticsearch during deployment.

```mermaid
graph TB
    subgraph "Configuration Sources"
        Defaults["defaults.yaml<br/>Base Settings"]
        SocConfig["soc_elasticsearch.yaml<br/>UI Metadata"]
        Pillars["Pillar Data<br/>Custom Settings"]
        GlobalOverrides["global_overrides<br/>System-Wide Settings"]
    end
    
    subgraph "Template Generation"
        TemplateMap["template.map.jinja<br/>Merge Logic"]
        BaseTemplate["base-template.json.jinja<br/>Template Renderer"]
    end
    
    subgraph "Generated Artifacts"
        IndexTemplates["Index Templates<br/>/opt/so/conf/elasticsearch/templates/index/"]
        ComponentTemplates["Component Templates<br/>/opt/so/conf/elasticsearch/templates/component/"]
        ILMPolicies["ILM Policies<br/>Generated from policy section"]
    end
    
    subgraph "Loading Process"
        TemplateLoader["so-elasticsearch-templates-load<br/>Load Templates"]
        PolicyLoader["so-elasticsearch-ilm-policy-load<br/>Load Policies"]
        ES["Elasticsearch<br/>Active Templates & Policies"]
    end
    
    Defaults --> TemplateMap
    SocConfig --> TemplateMap
    Pillars --> TemplateMap
    GlobalOverrides --> TemplateMap
    
    TemplateMap --> BaseTemplate
    BaseTemplate --> IndexTemplates
    TemplateMap --> ILMPolicies
    
    ComponentTemplates --> TemplateLoader
    IndexTemplates --> TemplateLoader
    ILMPolicies --> PolicyLoader
    
    TemplateLoader --> ES
    PolicyLoader --> ES
```

**Sources**: [salt/elasticsearch/template.map.jinja:1-116](), [salt/elasticsearch/enabled.sls:108-153]()

### Index Template Structure

Each index template in Security Onion follows this structure:

| Field | Purpose | Example |
|-------|---------|---------|
| `index_patterns` | Patterns to match index names | `["logs-*-so*"]` |
| `priority` | Template matching priority | `500` (higher = more specific) |
| `composed_of` | Component templates to include | `["agent-mappings", "base-mappings", "common-settings"]` |
| `template.settings` | Index settings | Shards, replicas, refresh interval, lifecycle policy |
| `template.mappings` | Field mappings | Dynamic templates, field types |
| `data_stream` | Data stream configuration | Hidden status, custom routing |

**Sources**: [salt/elasticsearch/defaults.yaml:113-242]()

## Component Template System

Component templates provide reusable mapping and settings fragments. Security Onion organizes these by ECS (Elastic Common Schema) field sets and custom mappings.

```mermaid
graph LR
    subgraph "ECS Component Templates"
        AgentMap["agent-mappings"]
        BaseMap["base-mappings"]
        ClientMap["client-mappings"]
        DestMap["destination-mappings"]
        DNSMap["dns-mappings"]
        EventMap["event-mappings"]
        FileMap["file-mappings"]
        HostMap["host-mappings"]
        NetworkMap["network-mappings"]
        ProcessMap["process-mappings"]
        SourceMap["source-mappings"]
    end
    
    subgraph "Custom Component Templates"
        CommonSettings["common-settings"]
        CommonDynamic["common-dynamic-mappings"]
        DetectionMap["detection-mappings"]
        CaseMap["case-mappings"]
        EndgameMap["endgame-mappings"]
    end
    
    subgraph "DTC Component Templates"
        DTCAgent["dtc-agent-mappings<br/>DTC Extensions"]
        DTCBase["dtc-base-mappings"]
        DTCHost["dtc-host-mappings"]
    end
    
    subgraph "Example Index Template"
        SoCommon["so-common<br/>Index Template"]
    end
    
    AgentMap --> SoCommon
    BaseMap --> SoCommon
    ClientMap --> SoCommon
    DestMap --> SoCommon
    DNSMap --> SoCommon
    EventMap --> SoCommon
    FileMap --> SoCommon
    HostMap --> SoCommon
    NetworkMap --> SoCommon
    ProcessMap --> SoCommon
    SourceMap --> SoCommon
    CommonSettings --> SoCommon
    CommonDynamic --> SoCommon
    DTCAgent --> SoCommon
    DTCBase --> SoCommon
    DTCHost --> SoCommon
```

Component templates are stored in [salt/elasticsearch/templates/component/]() and recursively synced to nodes during state application. The `composed_of` field in each index template determines which component templates are merged.

**Sources**: [salt/elasticsearch/defaults.yaml:154-214](), [salt/elasticsearch/enabled.sls:108-117]()

## ILM Policy Phases

Index Lifecycle Management policies control index behavior through four distinct phases. Each phase can have multiple actions and transitions based on age or size criteria.

```mermaid
stateDiagram-v2
    [*] --> Hot
    
    Hot --> Warm: min_age reached
    Warm --> Cold: min_age reached
    Cold --> Delete: min_age reached
    Delete --> [*]
    
    note right of Hot
        Actions:
        - rollover (max_age, max_primary_shard_size)
        - set_priority (100)
        - shrink (optional)
        - forcemerge (optional)
    end note
    
    note right of Warm
        Actions:
        - set_priority (50)
        - shrink (reduce shards)
        - forcemerge (reduce segments)
        - allocate (adjust replicas)
    end note
    
    note right of Cold
        Actions:
        - set_priority (0)
        - allocate (minimize replicas)
    end note
    
    note right of Delete
        Actions:
        - delete (remove index)
    end note
```

**Sources**: [salt/elasticsearch/defaults.yaml:72-110](), [salt/elasticsearch/soc_elasticsearch.yaml:116-260]()

### Phase Configuration Details

#### Hot Phase

The hot phase contains actively written indices. Rollover creates new indices when size or age thresholds are met.

| Action | Parameters | Purpose |
|--------|------------|---------|
| `rollover` | `max_age: 30d`<br/>`max_primary_shard_size: 50gb` | Create new index when limits reached |
| `set_priority` | `priority: 100` | Prioritize recovery after restart |
| `shrink` | `method: COUNT/SIZE`<br/>`number_of_shards` or `max_primary_shard_size` | Reduce shard count (optional) |
| `forcemerge` | `max_num_segments`<br/>`index_codec: best_compression` | Merge segments and compress (optional) |

**Sources**: [salt/elasticsearch/defaults.yaml:84-96](), [salt/elasticsearch/soc_elasticsearch.yaml:117-174]()

#### Warm Phase

The warm phase handles indices no longer receiving writes. Age is calculated from rollover time, not creation time.

| Action | Parameters | Purpose |
|--------|------------|---------|
| `set_priority` | `priority: 50` | Lower recovery priority |
| `shrink` | Same as hot phase | Reduce storage overhead |
| `forcemerge` | Same as hot phase | Optimize for queries |
| `allocate` | `number_of_replicas` | Adjust replica count |

The `min_age` for warm phase is relative to rollover. For example, with `max_age: 30d` in hot and `min_age: 30d` in warm, the total age before warm is 60 days (30 days until rollover + 30 days until warm transition).

**Sources**: [salt/elasticsearch/defaults.yaml:98-110](), [salt/elasticsearch/soc_elasticsearch.yaml:194-253]()

#### Cold Phase

The cold phase stores searchable but rarely accessed data with minimal resource allocation.

| Action | Parameters | Purpose |
|--------|------------|---------|
| `set_priority` | `priority: 0` | Lowest recovery priority |
| `allocate` | `number_of_replicas: ""` | Optional replica adjustment |

**Sources**: [salt/elasticsearch/defaults.yaml:73-79](), [salt/elasticsearch/soc_elasticsearch.yaml:175-193]()

#### Delete Phase

The delete phase permanently removes indices. Age is calculated from rollover time.

| Action | Purpose |
|--------|---------|
| `delete` | Remove index and all data |

With default settings (`max_age: 30d` rollover, `min_age: 365d` delete), indices exist for 395 days total (30 + 365).

**Sources**: [salt/elasticsearch/defaults.yaml:80-83](), [salt/elasticsearch/soc_elasticsearch.yaml:254-260]()

## Global Overrides Mechanism

The `global_overrides` section in index settings applies consistent configuration across all managed indices. This provides a single control point for system-wide settings.

```mermaid
graph TD
    subgraph "Global Overrides Definition"
        GO["global_overrides<br/>in defaults.yaml"]
        GOTemplate["index_template.template.settings"]
        GOPolicy["policy.phases.*"]
    end
    
    subgraph "Per-Index Defaults"
        SoCommon["so-common"]
        SoCase["so-case"]
        SoDetection["so-detection"]
        SoLogs["so-logs"]
        SoEndgame["so-endgame"]
    end
    
    subgraph "Merge Process"
        Merge["template.map.jinja<br/>ES_INDEX_SETTINGS_GLOBAL_OVERRIDES"]
    end
    
    subgraph "Final Configuration"
        Final["ES_INDEX_SETTINGS<br/>Merged Settings"]
    end
    
    GO --> Merge
    SoCommon --> Merge
    SoCase --> Merge
    SoDetection --> Merge
    SoLogs --> Merge
    SoEndgame --> Merge
    
    Merge --> Final
    
    GOTemplate -.Applied to all.-> Final
    GOPolicy -.Applied to all.-> Final
```

**Sources**: [salt/elasticsearch/template.map.jinja:7-32]()

### Global Override Settings

Settings defined in `global_overrides` are merged with each index's defaults:

| Setting | Default | Description |
|---------|---------|-------------|
| `number_of_replicas` | `default_placeholder` | Replicas for all indices |
| `refresh_interval` | Varies by index | Index refresh frequency |
| `number_of_shards` | Varies by index | Shards per index |
| `sort.field` | `@timestamp` | Index sorting field |
| `sort.order` | `desc` | Index sorting order |

ILM policy phases from `global_overrides.policy.phases` are similarly merged, but only if the target index already defines that phase. This prevents inadvertently adding phases to indices that don't require them.

**Sources**: [salt/elasticsearch/defaults.yaml:63-110](), [salt/elasticsearch/template.map.jinja:29-55]()

## Index-Specific Configuration

Security Onion defines multiple index patterns with tailored settings for different data types.

### Common Index Patterns

| Index Pattern | Policy Name | Description | Default Retention |
|---------------|-------------|-------------|-------------------|
| `logs-*-so*` | `so-common-logs` | General log data from agents | 365d |
| `so-case*` | `so-case-logs` | Case management data | No delete phase |
| `so-detection*` | `so-detection-logs` | Detection rules metadata | No delete phase |
| `endgame*` | `so-endgame-logs` | Elastic Endgame telemetry | 365d |
| `so-idh-*` | `so-idh-logs` | IDH (Import/Data Handler) | 365d |
| `logs-import-so*` | `so-import-logs` | Imported external data | 365d |
| `logs-kratos-so*` | `so-kratos-logs` | Kratos authentication logs | 365d |
| `logs-kismet-so*` | `so-kismet-logs` | Kismet wireless data | 365d |
| `so-suricata*` | `so-suricata-logs` | Suricata IDS data | 365d |
| `so-zeek*` | `so-zeek-logs` | Zeek NSM data | 365d |
| `so-strelka*` | `so-strelka-logs` | Strelka file analysis | 365d |

**Sources**: [salt/elasticsearch/defaults.yaml:149-1070]()

### Index Settings Examples

#### so-common (General Logs)

```yaml
index_patterns: ["logs-*-so*"]
priority: 1
number_of_shards: 1
number_of_replicas: 0
refresh_interval: 30s
mapping.total_fields.limit: 5000
lifecycle.name: so-common-logs

policy:
  hot:
    rollover:
      max_age: 30d
      max_primary_shard_size: 50gb
  warm:
    min_age: 30d
  cold:
    min_age: 60d
  delete:
    min_age: 365d
```

**Sources**: [salt/elasticsearch/defaults.yaml:149-265]()

#### so-case (Case Management)

```yaml
index_patterns: ["so-case*"]
priority: 500
number_of_shards: 1
number_of_replicas: 0
auto_expand_replicas: 0-2
refresh_interval: 30s
mapping.total_fields.limit: 1500

policy:
  hot: {}  # No automatic deletion
```

Case data uses `auto_expand_replicas: 0-2` to maintain availability across cluster size changes while avoiding explicit delete phases to preserve investigation history.

**Sources**: [salt/elasticsearch/defaults.yaml:111-148]()

#### so-detection (Detection Rules)

```yaml
index_patterns: ["so-detection*"]
priority: 500
number_of_shards: 1
number_of_replicas: 0
auto_expand_replicas: 0-2
refresh_interval: 1s  # Fast refresh for rule updates

policy:
  hot: {}  # No automatic deletion
```

Detection indices use a 1-second refresh interval to make rule changes quickly searchable, unlike the 30-second default for data indices.

**Sources**: [salt/elasticsearch/defaults.yaml:266-303]()

## Advanced ILM Actions

The template generation process in `template.map.jinja` implements advanced logic for optional ILM actions based on configuration.

### Shrink Action

The shrink action reduces the number of primary shards in an index, improving search performance and reducing overhead.

```mermaid
graph TD
    ShrinkDefined{"shrink action<br/>defined?"}
    MethodDefined{"method<br/>defined?"}
    MethodCount{"method == COUNT?"}
    CountDefined{"number_of_shards<br/>defined and not empty?"}
    SizeDefined{"max_primary_shard_size<br/>defined and not empty?"}
    
    ShrinkDefined -->|No| End1[No shrink action]
    ShrinkDefined -->|Yes| MethodDefined
    MethodDefined -->|No| RemoveShrink[Remove shrink action]
    MethodDefined -->|Yes| MethodCount
    MethodCount -->|Yes| CountDefined
    MethodCount -->|No| SizeDefined
    CountDefined -->|Yes| UseCOUNT[Use COUNT method<br/>Remove max_primary_shard_size]
    CountDefined -->|No| RemoveShrink
    SizeDefined -->|Yes| UseSIZE[Use SIZE method<br/>Remove number_of_shards]
    SizeDefined -->|No| RemoveShrink
    
    UseCOUNT --> RemoveMethod[Remove method field<br/>from policy]
    UseSIZE --> RemoveMethod
```

The `method` field is a SOC UI configuration aid and is always removed from the final ILM policy sent to Elasticsearch.

**Sources**: [salt/elasticsearch/template.map.jinja:77-95](), [salt/elasticsearch/soc_elasticsearch.yaml:134-161]()

### Forcemerge Action

Forcemerge reduces the number of Lucene segments per shard and optionally applies best_compression codec.

```mermaid
graph TD
    FMDefined{"forcemerge<br/>defined?"}
    SegmentsDefined{"max_num_segments<br/>defined and not empty?"}
    CodecDefined{"index_codec<br/>true?"}
    
    FMDefined -->|No| End1[No forcemerge]
    FMDefined -->|Yes| SegmentsDefined
    SegmentsDefined -->|No| RemoveFM[Remove forcemerge action]
    SegmentsDefined -->|Yes| CodecDefined
    CodecDefined -->|Yes| SetCodec["Set index_codec:<br/>best_compression"]
    CodecDefined -->|No| RemoveCodec[Remove index_codec field]
    
    SetCodec --> KeepFM[Keep forcemerge action]
    RemoveCodec --> KeepFM
```

When `index_codec: true`, it's converted to `index_codec: best_compression` in the actual policy. This improves compression at the cost of slower indexing (acceptable in warm/cold phases).

**Sources**: [salt/elasticsearch/template.map.jinja:98-108](), [salt/elasticsearch/soc_elasticsearch.yaml:162-174]()

### Allocate Action

The allocate action adjusts replica counts during lifecycle transitions.

```mermaid
graph TD
    AllocateDefined{"allocate<br/>action defined?"}
    ReplicasDefined{"number_of_replicas<br/>defined and not empty?"}
    
    AllocateDefined -->|No| End1[No allocate action]
    AllocateDefined -->|Yes| ReplicasDefined
    ReplicasDefined -->|No| RemoveAllocate[Remove allocate action]
    ReplicasDefined -->|Yes| KeepAllocate[Keep allocate action]
```

If `number_of_replicas` is undefined or empty string, the entire allocate action is removed, leaving replica count unchanged from the previous phase.

**Sources**: [salt/elasticsearch/template.map.jinja:71-76]()

## Template and Policy Loading

The template and policy loading process occurs during Elasticsearch state application and on configuration changes.

```mermaid
sequenceDiagram
    participant Salt as Salt State
    participant TemplateGen as Template Generation
    participant FS as File System
    participant LoadScript as Load Scripts
    participant ES as Elasticsearch
    
    Salt->>TemplateGen: Apply elasticsearch.enabled
    TemplateGen->>TemplateGen: Merge defaults + pillar
    TemplateGen->>TemplateGen: Process global_overrides
    TemplateGen->>TemplateGen: Generate per-index configs
    
    TemplateGen->>FS: Write component templates
    Note over FS: /opt/so/conf/elasticsearch/templates/component/
    
    TemplateGen->>FS: Render index templates
    Note over FS: /opt/so/conf/elasticsearch/templates/index/
    
    TemplateGen->>FS: Generate ILM policies
    
    Salt->>LoadScript: Execute so-elasticsearch-ilm-policy-load
    LoadScript->>ES: Load ILM policies via API
    
    Salt->>LoadScript: Execute so-elasticsearch-templates-load
    LoadScript->>ES: Load component templates
    LoadScript->>ES: Load index templates
    
    ES->>ES: Apply templates to matching indices
```

**Sources**: [salt/elasticsearch/enabled.sls:108-188]()

### Template Loading Process

Template loading is managed by the `so-elasticsearch-templates-load` script, triggered by state changes:

1. **Component Template Sync**: [salt/elasticsearch/enabled.sls:108-117]() recursively syncs component templates from `salt://elasticsearch/templates/component` to `/opt/so/conf/elasticsearch/templates/component/`

2. **Index Template Generation**: [salt/elasticsearch/enabled.sls:120-133]() iterates through `ES_INDEX_SETTINGS` and renders each index template using `base-template.json.jinja`

3. **Custom Template Support**: [salt/elasticsearch/enabled.sls:135-153]() syncs any custom templates defined in pillar's `elasticsearch:templates` list

4. **Load Trigger**: Changes to any template file trigger [salt/elasticsearch/enabled.sls:176-188](), which executes `/usr/sbin/so-elasticsearch-templates-load`

**Sources**: [salt/elasticsearch/enabled.sls:108-188]()

### ILM Policy Loading Process

ILM policies are loaded separately via `so-elasticsearch-ilm-policy-load`:

1. **Policy Generation**: Policies are extracted from the `policy` section of each index setting in `ES_INDEX_SETTINGS`

2. **Index Filtering**: Only indices with a defined `policy` section generate ILM policies [salt/elasticsearch/template.map.jinja:42-46]()

3. **Phase Inheritance Control**: Indices only inherit global_override phases that exist in their original definition [salt/elasticsearch/template.map.jinja:48-55]()

4. **Loading**: [salt/elasticsearch/enabled.sls:166-174]() executes the policy loader, which creates or updates policies in Elasticsearch

**Sources**: [salt/elasticsearch/enabled.sls:166-174](), [salt/elasticsearch/template.map.jinja:42-55]()

## Configuration Hierarchy and Merging

The configuration system follows a specific merge order to allow customization while maintaining defaults.

```mermaid
graph TD
    subgraph "Layer 1: Base Defaults"
        DefaultsYAML["defaults.yaml<br/>Base index settings"]
    end
    
    subgraph "Layer 2: Global Overrides"
        GO["global_overrides section<br/>System-wide settings"]
    end
    
    subgraph "Layer 3: Pillar Overrides"
        Pillar["elasticsearch:index_settings<br/>in pillar data"]
    end
    
    subgraph "Layer 4: Integration Defaults"
        IntegrationDefaults["ADDON_INTEGRATION_DEFAULTS<br/>from Fleet packages"]
    end
    
    subgraph "Merge Operations"
        MergeGO["Apply global_overrides<br/>to each index"]
        MergePillar["Apply pillar overrides<br/>per index"]
        PhaseFilter["Filter phases<br/>based on defaults"]
        ActionFilter["Filter actions<br/>based on config"]
    end
    
    subgraph "Output"
        Final["ES_INDEX_SETTINGS<br/>Final configuration"]
    end
    
    DefaultsYAML --> MergeGO
    IntegrationDefaults --> MergeGO
    GO --> MergeGO
    
    MergeGO --> MergePillar
    Pillar --> MergePillar
    
    MergePillar --> PhaseFilter
    PhaseFilter --> ActionFilter
    ActionFilter --> Final
```

**Sources**: [salt/elasticsearch/template.map.jinja:1-116]()

### Merge Process Details

1. **Initial State**: `ES_INDEX_SETTINGS_ORIG` contains defaults from `defaults.yaml` plus any integration defaults from Fleet packages [salt/elasticsearch/template.map.jinja:15-27]()

2. **Global Override Application**: Each index in `ES_INDEX_SETTINGS_ORIG` is merged with `global_overrides` to create `ES_INDEX_SETTINGS_GLOBAL_OVERRIDES` [salt/elasticsearch/template.map.jinja:29-32]()

3. **Pillar Merge**: Pillar data from `elasticsearch:index_settings` is merged with `ES_INDEX_SETTINGS_GLOBAL_OVERRIDES` [salt/elasticsearch/template.map.jinja:34-36]()

4. **Phase Filtering**: Indices only receive ILM phases that existed in their original defaults [salt/elasticsearch/template.map.jinja:48-55]()

5. **Action Filtering**: Advanced actions (shrink, forcemerge, allocate) are conditionally removed based on parameter presence [salt/elasticsearch/template.map.jinja:65-112]()

6. **Index Sorting**: If `index_sorting: false`, the `sort` configuration is removed from template settings [salt/elasticsearch/template.map.jinja:59-63]()

**Sources**: [salt/elasticsearch/template.map.jinja:1-116]()

### Integration Defaults

For Fleet integrations, index settings are dynamically generated from installed packages:

```mermaid
graph LR
    FleetPackages["Fleet Package Registry<br/>Installed Integrations"]
    ComponentMap["esfleet_package_components.json<br/>Package -> Components"]
    TemplateMap["esfleet_component_templates.json<br/>Component Details"]
    IntegrationJinja["integration-defaults.map.jinja<br/>ADDON_INTEGRATION_DEFAULTS"]
    IndexSettings["ES_INDEX_SETTINGS_ORIG<br/>Merged with defaults"]
    
    FleetPackages --> ComponentMap
    FleetPackages --> TemplateMap
    ComponentMap --> IntegrationJinja
    TemplateMap --> IntegrationJinja
    IntegrationJinja --> IndexSettings
```

The integration defaults are only generated if `/opt/so/state/esfleet_package_components.json` exists and is non-empty [salt/elasticsearch/template.map.jinja:18-26](). This file is populated by Fleet package installation processes.

**Sources**: [salt/elasticsearch/template.map.jinja:18-26]()

## Index Cleanup and Retention

Security Onion provides two mechanisms for managing index retention: ILM-based deletion and disk space-based cleanup.

### ILM-Based Retention

ILM policies automatically delete indices when they reach the `delete` phase `min_age`. Age is calculated from rollover time, not creation time.

**Example Calculation**:
- Hot phase `max_age: 30d` → rollover at 30 days
- Delete phase `min_age: 365d` → delete at 395 days total (30 + 365)

### Disk Space-Based Cleanup

For standalone deployments (EVAL, STANDALONE, HEAVY NODE), an additional cleanup mechanism deletes indices based on available disk space:

```mermaid
graph TD
    IndexClean{"index_clean<br/>enabled?"}
    RoleCheck{"Role is EVAL,<br/>STANDALONE, or<br/>HEAVYNODE?"}
    CronPresent["Cron job<br/>so-elasticsearch-indices-delete<br/>runs every 5 minutes"]
    CronAbsent["No disk-based cleanup"]
    
    IndexClean -->|false| CronAbsent
    IndexClean -->|true| RoleCheck
    RoleCheck -->|No| CronAbsent
    RoleCheck -->|Yes| CronPresent
```

The cleanup script runs as a cron job defined in [salt/elasticsearch/enabled.sls:215-226](). It monitors disk usage and deletes oldest indices when space thresholds are reached, independent of ILM policies.

**Configuration**:
- Setting: `elasticsearch.index_clean` [salt/elasticsearch/defaults.yaml:4]()
- Default: `true` for standalone deployments
- UI Description: "Determines if indices should be considered for deletion by available disk space in the cluster. Otherwise, indices will only be deleted by the age defined in the ILM settings." [salt/elasticsearch/soc_elasticsearch.yaml:14-17]()

**Sources**: [salt/elasticsearch/enabled.sls:205-226](), [salt/elasticsearch/soc_elasticsearch.yaml:14-17]()

## Index Sorting

Index sorting pre-sorts documents within each segment by a specified field (typically `@timestamp`), improving compression and query performance for time-based queries.

```mermaid
graph LR
    IndexSortingFlag["index_sorting: true/false<br/>in index settings"]
    SortConfig["template.settings.index.sort<br/>field & order"]
    TemplateMap["template.map.jinja<br/>Sort Removal Logic"]
    FinalTemplate["Final Index Template<br/>With or without sort"]
    
    IndexSortingFlag --> TemplateMap
    SortConfig --> TemplateMap
    TemplateMap -->|index_sorting: false| RemoveSort[Remove sort config]
    TemplateMap -->|index_sorting: true| KeepSort[Keep sort config]
    RemoveSort --> FinalTemplate
    KeepSort --> FinalTemplate
```

**Default Sort Configuration**:
```yaml
sort:
  field: "@timestamp"
  order: "desc"
```

Sorting is disabled (`index_sorting: false`) for indices where it's not beneficial, such as:
- `so-case`: Case data doesn't benefit from time-based sorting
- `so-detection`: Small indices with frequent updates
- `so-items`, `so-lists`: Non-time-series data

**Sources**: [salt/elasticsearch/template.map.jinja:59-63](), [salt/elasticsearch/defaults.yaml:239-241]()

## Managed Integration Configuration

Security Onion can automatically add Fleet integration indices to the SOC UI configuration, allowing users to manage retention and other settings through the web interface.

```mermaid
graph TD
    ManagedList["manager:managed_integrations<br/>List of integration names"]
    PackageComponents["esfleet_package_components.json<br/>Installed packages"]
    AddonDefaults["ADDON_INTEGRATION_DEFAULTS<br/>Generated settings"]
    Match["Pattern Matching<br/>Find matching integrations"]
    SocAnnotate["Update soc_elasticsearch.yaml<br/>Add UI configuration"]
    DefaultsAnnotate["Update defaults.yaml<br/>Enable 'Revert to default'"]
    
    ManagedList --> Match
    PackageComponents --> AddonDefaults
    AddonDefaults --> Match
    Match --> SocAnnotate
    Match --> DefaultsAnnotate
```

This process is managed by [salt/manager/managed_soc_annotations.sls:1-55](), which:

1. Reads `manager:managed_integrations` pillar (list of integration name patterns)
2. Matches patterns against keys in `ADDON_INTEGRATION_DEFAULTS`
3. Updates `/opt/so/saltstack/default/salt/elasticsearch/soc_elasticsearch.yaml` to add matched integrations with the same settings structure as `so-logs`
4. Updates `/opt/so/saltstack/default/salt/elasticsearch/defaults.yaml` to enable the "Revert to default" function in SOC UI

**Example Configuration**:
```yaml
manager:
  managed_integrations:
    - 1password
    - azure
    - cloudflare
```

This would make any integration containing "1password", "azure", or "cloudflare" in its name appear in the SOC UI for configuration.

**Sources**: [salt/manager/managed_soc_annotations.sls:1-55](), [salt/manager/soc_manager.yaml:81-87]()

## Cluster Settings

In addition to index-level settings, Elasticsearch cluster-wide settings are managed through the `so-es-cluster-settings` script, executed on manager nodes.

The script applies settings from `elasticsearch:config` that affect cluster behavior, such as:
- Disk watermark thresholds [salt/elasticsearch/defaults.yaml:13-18]()
- Script compilation rates [salt/elasticsearch/defaults.yaml:31-32]()
- Boolean query clause limits [salt/elasticsearch/soc_elasticsearch.yaml:58-64]()

This script runs during state application [salt/elasticsearch/enabled.sls:156-164]() and applies settings via the Elasticsearch cluster settings API.

**Sources**: [salt/elasticsearch/enabled.sls:156-164](), [salt/elasticsearch/soc_elasticsearch.yaml:23-64]()

---

# Page: Logstash Configuration

# Logstash Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elastalert/init.sls](salt/elastalert/init.sls)
- [salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json](salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list](salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list)
- [salt/elasticsearch/config.map.jinja](salt/elasticsearch/config.map.jinja)
- [salt/elasticsearch/defaults.yaml](salt/elasticsearch/defaults.yaml)
- [salt/elasticsearch/enabled.sls](salt/elasticsearch/enabled.sls)
- [salt/elasticsearch/files/ingest/elasticagent.monitor](salt/elasticsearch/files/ingest/elasticagent.monitor)
- [salt/elasticsearch/files/ingest/logscan.alert](salt/elasticsearch/files/ingest/logscan.alert)
- [salt/elasticsearch/init.sls](salt/elasticsearch/init.sls)
- [salt/elasticsearch/soc_elasticsearch.yaml](salt/elasticsearch/soc_elasticsearch.yaml)
- [salt/elasticsearch/template.map.jinja](salt/elasticsearch/template.map.jinja)
- [salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json](salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json)
- [salt/kibana/init.sls](salt/kibana/init.sls)
- [salt/logstash/enabled.sls](salt/logstash/enabled.sls)
- [salt/logstash/init.sls](salt/logstash/init.sls)
- [salt/logstash/map.jinja](salt/logstash/map.jinja)
- [salt/manager/defaults.yaml](salt/manager/defaults.yaml)
- [salt/manager/managed_soc_annotations.sls](salt/manager/managed_soc_annotations.sls)
- [salt/manager/map.jinja](salt/manager/map.jinja)
- [salt/manager/soc_manager.yaml](salt/manager/soc_manager.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-agent-monitor](salt/manager/tools/sbin_jinja/so-elastic-agent-monitor)
- [salt/redis/init.sls](salt/redis/init.sls)

</details>



Logstash is a critical data processing component in the Security Onion platform, serving as the pipeline between data collection and storage. This document explains how Logstash is configured and managed in Security Onion, including its architecture, pipeline structure, and role-specific configurations. For information about Elasticsearch configuration, see [Elasticsearch Configuration](#5.1).

## Architecture Overview

Logstash operates as a containerized service within the Security Onion framework, processing data from various input sources before forwarding it to appropriate destinations:

```mermaid
graph TD
    A["Data Sources"] --> B["Transport Layer"]
    B --> C["Logstash Processing"]
    C --> D["Storage/Output"]
    
    subgraph "Data Sources"
    A1["Network Traffic<br>(Zeek/Suricata)"]
    A2["System Logs"]
    A3["Elastic Agents"]
    A4["Imported Files"]
    end
    
    subgraph "Transport Layer"
    B1["Filebeat"]
    B2["Elastic Agent"]
    B3["Kafka (optional)"]
    end
    
    subgraph "Logstash Processing"
    C1["Input Plugins"]
    C2["Filter Plugins"]
    C3["Output Plugins"]
    end
    
    subgraph "Storage/Output"
    D1["Elasticsearch"]
    D2["Redis"]
    D3["Kafka"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B2
    A4 --> B2
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    C1 --> C2
    C2 --> C3
    
    C3 --> D1
    C3 --> D2
    C3 --> D3
```

Sources: [salt/logstash/enabled.sls:21-57](), [salt/logstash/defaults.yaml:1-70]()

## Configuration Structure

Security Onion manages Logstash configuration through Salt states and configuration files:

```mermaid
graph TD
    A["Salt States"] --> B["Docker Container<br>Configuration"]
    A --> C["Pipeline Definitions"]
    A --> D["Role-based<br>Assignments"]
    
    B --> E["Container Settings"]
    B --> F["Network Configuration"]
    B --> G["Volume Mounts"]
    B --> H["SSL Certificates"]
    
    C --> I["Input Configurations<br>(0xxx files)"]
    C --> J["Filter Configurations<br>(5xxx files)"]
    C --> K["Output Configurations<br>(9xxx files)"]
    
    D --> L["Manager Pipeline"]
    D --> M["Search Pipeline"]
    D --> N["Receiver Pipeline"]
    D --> O["Fleet Pipeline"]
    D --> P["Custom Pipelines"]
```

Sources: [salt/logstash/init.sls:1-14](), [salt/logstash/enabled.sls:1-145]()

### Main Configuration Files

| File | Purpose |
|------|---------|
| `/salt/logstash/init.sls` | Entry point for Logstash configuration |
| `/salt/logstash/enabled.sls` | Container setup when Logstash is enabled |
| `/salt/logstash/defaults.yaml` | Default pipeline and setting values |
| `/salt/logstash/soc_logstash.yaml` | Configuration descriptions for UI |
| `/salt/logstash/pipelines/config/` | Pipeline configuration files |

### Container Configuration

Logstash runs as a Docker container with specific settings:

- **Image**: `so-logstash` from the Security Onion registry
- **Network**: Connected to the `sobridge` network with a static IP
- **Resources**: Configurable Java heap size (default: 500MB)
- **Security**: Uses SSL certificates for secure communication
- **Volume Mounts**: Configuration files, certificates, and log directories

Sources: [salt/logstash/enabled.sls:27-102]()

## Pipeline Configuration

Logstash processes data through pipelines that define the data flow from input to output. Security Onion configures different pipelines based on node roles:

```mermaid
graph LR
    subgraph "Pipeline Components"
    I["Inputs"] --> F["Filters"]
    F --> O["Outputs"]
    end
    
    subgraph "Input Types"
    I1["Beats (5044/5644)"]
    I2["Elastic Agent (5055)"]
    I3["Lumberjack (5056)"]
    I4["Redis Input"]
    I5["Kafka Input"]
    end
    
    subgraph "Output Types"
    O1["Elasticsearch"]
    O2["Redis"]
    O3["Lumberjack"]
    O4["Kafka"]
    end
    
    I1 --> I
    I2 --> I
    I3 --> I
    I4 --> I
    I5 --> I
    
    O --> O1
    O --> O2
    O --> O3
    O --> O4
```

Sources: [salt/logstash/defaults.yaml:20-38](), [salt/logstash/pipelines/config/so/0012_input_elastic_agent.conf.jinja:1-20]()

### Default Pipelines

Security Onion defines several default pipelines:

| Pipeline | Purpose | Key Components |
|----------|---------|----------------|
| `manager` | Collects data on manager nodes | Inputs from agents, outputs to Redis |
| `search` | Processes stored data | Input from Redis, output to Elasticsearch |
| `receiver` | Receives external data | Various inputs, output to Redis |
| `fleet` | Handles fleet-managed agents | Elastic Agent input, Lumberjack output |
| `custom0-4` | Custom configurations | User-defined configurations |

Sources: [salt/logstash/defaults.yaml:20-38]()

### Pipeline Assignments by Role

Different node roles are assigned specific pipelines:

| Node Role | Assigned Pipelines |
|-----------|-------------------|
| Standalone | manager, search |
| Manager | manager |
| Manager+Search | manager, search |
| Search Node | search |
| Heavy Node | (none by default) |
| Receiver | receiver |
| Fleet | fleet |

Sources: [salt/logstash/defaults.yaml:3-19]()

### Pipeline Configuration Files

Pipeline configurations follow a naming convention:

- `0xxx_*.conf` files: Input configurations
- `5xxx_*.conf` files: Filter configurations
- `9xxx_*.conf` files: Output configurations

Example of an input configuration:

```
input {
  elastic_agent {
    port => 5055
    tags => [ "elastic-agent", "input-{{ GLOBALS.hostname }}" ]
    ssl => true
    ssl_certificate_authorities => ["/usr/share/filebeat/ca.crt"]
    ssl_certificate => "/usr/share/logstash/elasticfleet-logstash.crt"
    ssl_key => "/usr/share/logstash/elasticfleet-logstash.key"
    ssl_verify_mode => "force_peer"
    ecs_compatibility => v8
  }
}
```

Sources: [salt/logstash/pipelines/config/so/0012_input_elastic_agent.conf.jinja:1-13]()

## Secured Communication

Logstash uses SSL/TLS to secure communications with other components:

```mermaid
graph TD
    subgraph "Certificate Authority"
    CA["Security Onion CA"]
    end
    
    subgraph "Certificates"
    C1["filebeat.crt/key"]
    C2["elasticfleet-logstash.crt/key"]
    C3["elasticfleet-lumberjack.crt/key"]
    end
    
    subgraph "Secure Connections"
    S1["Filebeat → Logstash"]
    S2["Elastic Agent → Logstash"]
    S3["Logstash → Elasticsearch"]
    S4["Logstash → Logstash"]
    end
    
    CA --> C1
    CA --> C2
    CA --> C3
    
    C1 --> S1
    C2 --> S2
    C3 --> S4
```

Sources: [salt/ssl/init.sls:64-389](), [salt/logstash/enabled.sls:58-90]()

### Certificate Management

The necessary certificates are generated by Salt states and mounted into the Logstash container:

- `/etc/pki/filebeat.*` - For Filebeat connections
- `/etc/pki/elasticfleet-logstash.*` - For Elastic Agent connections
- `/etc/pki/elasticfleet-lumberjack.*` - For Logstash-to-Logstash connections
- `/etc/pki/tls/certs/intca.crt` - CA certificate

Sources: [salt/ssl/init.sls:203-259](), [salt/logstash/enabled.sls:68-82]()

## Input Configurations

Logstash accepts inputs from multiple sources:

### 1. Beats Input (Filebeat)

- **Port**: 5044 (unencrypted), 5644 (encrypted)
- **Purpose**: Collects logs from Filebeat agents

### 2. Elastic Agent Input

- **Port**: 5055
- **Purpose**: Collects data from Elastic Agents
- **Configuration**: Uses SSL certificates for secure communication

Example configuration:
```
input {
  elastic_agent {
    port => 5055
    tags => [ "elastic-agent", "input-{{ GLOBALS.hostname }}" ]
    ssl => true
    ssl_certificate => "/usr/share/logstash/elasticfleet-logstash.crt"
    ssl_key => "/usr/share/logstash/elasticfleet-logstash.key"
    ecs_compatibility => v8
  }
}
```

Sources: [salt/logstash/pipelines/config/so/0012_input_elastic_agent.conf.jinja:1-13]()

### 3. Lumberjack Input (Fleet)

- **Port**: 5056
- **Purpose**: Accepts data from other Logstash instances in fleet configuration

Example configuration:
```
input {
  elastic_agent {
    port => 5056
    tags => [ "elastic-agent", "fleet-lumberjack-input" ]
    ssl => true
    ssl_certificate => "/usr/share/logstash/elasticfleet-lumberjack.crt"
    ssl_key => "/usr/share/logstash/elasticfleet-lumberjack.key"
    ecs_compatibility => v8
    id => "fleet-lumberjack-in"  
    codec => "json"
  }
}
```

Sources: [salt/logstash/pipelines/config/so/0013_input_lumberjack_fleet.conf:1-14]()

### 4. Redis Input

- **Purpose**: Used in distributed setups where Redis acts as a buffer
- **Used by**: Search pipeline

### 5. Kafka Input (Optional)

- **Purpose**: Alternative to Redis for high-throughput environments
- **Configuration**: Configured with SSL for secure communication

Example configuration:
```
input {
    kafka {
        codec => json
        topics_pattern => '.*-securityonion$'
        group_id => 'searchnodes'
        consumer_threads => 3
        client_id => '{{ GLOBALS.hostname }}'
        security_protocol => 'SSL'
        bootstrap_servers => '{{ bootstrap_servers }}'
        ssl_keystore_location => '/usr/share/logstash/kafka-logstash.p12'
        ssl_keystore_password => '{{ kafka_password }}'
        ssl_keystore_type => 'PKCS12'
        ssl_truststore_location => '/etc/pki/kafka-truststore.jks'
        ssl_truststore_password => '{{ kafka_trustpass }}'
        decorate_events => true
        tags => [ "elastic-agent", "input-{{ GLOBALS.hostname}}", "kafka" ]
    }
}
```

Sources: [salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja:1-39]()

## Output Configurations

Logstash can send processed data to various destinations:

### 1. Elasticsearch Output

- **Purpose**: Primary storage for processed events
- **Used by**: Search pipeline
- **Configuration**: Uses SSL for secure communication

### 2. Redis Output

- **Purpose**: Buffer storage for distributed processing
- **Used by**: Manager pipeline
- **Configuration**: Events are sent to Redis for later processing by search nodes

### 3. Lumberjack Output (Fleet)

- **Purpose**: Forwards data from fleet nodes to manager nodes
- **Used by**: Fleet pipeline
- **Configuration**: Uses SSL certificates for secure communication

Example configuration:
```
output { 
    lumberjack { 
        codec => json 
        hosts => {{  FAILOVER_LOGSTASH_NODES }}
        ssl_certificate => "/usr/share/filebeat/ca.crt"
        port => 5056 
        id => "fleet-lumberjack-{{ GLOBALS.hostname }}"
    } 
}
```

Sources: [salt/logstash/pipelines/config/so/9806_output_lumberjack_fleet.conf.jinja:17-25]()

### 4. Kafka Output (Optional)

- **Purpose**: Alternative to Redis for high-throughput environments
- **Used when**: Kafka pipeline is enabled

## Firewall Configuration

Logstash requires specific firewall rules to function properly:

| Port | Protocol | Purpose |
|------|----------|---------|
| 5044 | TCP | Beats input (unencrypted) |
| 5644 | TCP | Beats input (encrypted) |
| 5055 | TCP | Elastic Agent data |
| 5056 | TCP | Elastic Agent Lumberjack |

These ports are configured in the Security Onion firewall based on node roles:

Sources: [salt/firewall/defaults.yaml:47-61](), [salt/firewall/defaults.yaml:194-283]()

## Customizing Logstash

Security Onion allows several methods to customize Logstash:

### 1. Custom Pipeline Configurations

You can define custom pipeline configurations in the pillar data:

```yaml
logstash:
  pipeline_config:
    custom001: |-
      filter {
        if [event][module] =~ "zeek" {
          mutate {
            add_tag => ["network_stuff"]
          }
        }
      }
```

Sources: [salt/logstash/defaults.yaml:43-60]()

### 2. Adjust System Settings

You can modify Logstash performance settings:

| Setting | Description | Default |
|---------|-------------|---------|
| lsheap | Java heap size | 500m |
| pipeline_x_workers | Number of worker threads | 1 |
| pipeline_x_batch_x_size | Batch size for processing | 125 |

Sources: [salt/logstash/defaults.yaml:61-68](), [salt/logstash/soc_logstash.yaml:54-81]()

### 3. Custom Pipeline Assignments

You can assign different pipelines to node roles:

```yaml
logstash:
  assigned_pipelines:
    roles:
      heavynode:
        - custom0
        - custom1
```

Sources: [salt/logstash/defaults.yaml:3-19](), [salt/logstash/soc_logstash.yaml:5-19]()

## Data Flow in Security Onion Deployments

The flow of data through Logstash varies based on deployment architecture:

```mermaid
graph TD
    subgraph "Standalone Deployment"
    SA["Data Sources"] --> SB["Logstash<br>(manager+search pipelines)"] --> SC["Elasticsearch"]
    end
    
    subgraph "Distributed Deployment"
    DA["Sensor Node<br>Data Sources"] --> DB["Filebeat/Elastic Agent"]
    DB --> DC["Manager Node<br>Logstash (manager pipeline)"]
    DC --> DD["Redis/Kafka"]
    DD --> DE["Search Node<br>Logstash (search pipeline)"]
    DE --> DF["Elasticsearch"]
    end
    
    subgraph "Fleet Deployment"
    FA["Fleet-managed Agents"] --> FB["Fleet Node<br>Logstash (fleet pipeline)"]
    FB --> FC["Manager Node<br>Logstash (manager pipeline)"]
    FC --> FD["Redis/Kafka"]
    FD --> FE["Search Node<br>Logstash (search pipeline)"]
    FE --> FF["Elasticsearch"]
    end
```

Sources: [salt/logstash/defaults.yaml:3-38](), [salt/elasticfleet/enabled.sls:1-181]()

## Troubleshooting Logstash

Common issues and their resolutions:

1. **Container not starting**:
   - Check Docker status: `sudo docker ps -a | grep logstash`
   - View logs: `sudo docker logs so-logstash`

2. **Pipeline failures**:
   - Check Logstash logs: `sudo cat /opt/so/log/logstash/logstash-plain.log`
   - Verify pipeline configurations: `sudo ls -la /opt/so/conf/logstash/pipelines/`

3. **SSL/Certificate Issues**:
   - Verify certificates exist: `sudo ls -la /etc/pki/ | grep logstash`
   - Check certificate expiration: `sudo openssl x509 -in /etc/pki/elasticfleet-logstash.crt -noout -dates`

4. **Performance Issues**:
   - Increase heap size in settings
   - Adjust pipeline workers and batch size
   - Monitor with: `sudo so-logstash-stats`

Sources: [salt/logstash/enabled.sls:27-125](), [salt/logstash/defaults.yaml:61-68]()

This document covers the key aspects of Logstash configuration in Security Onion. For more advanced topics, refer to the official documentation and source code.

Sources: [salt/logstash/init.sls:1-14](), [salt/logstash/enabled.sls:1-145](), [salt/logstash/defaults.yaml:1-70](), [salt/logstash/soc_logstash.yaml:1-88]()

---

# Page: Kibana Configuration

# Kibana Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/DISCUSSION_TEMPLATE/2-4.yml](.github/DISCUSSION_TEMPLATE/2-4.yml)
- [DOWNLOAD_AND_VERIFY_ISO.md](DOWNLOAD_AND_VERIFY_ISO.md)
- [HOTFIX](HOTFIX)
- [README.md](README.md)
- [VERSION](VERSION)
- [salt/common/tools/sbin/so-checkin](salt/common/tools/sbin/so-checkin)
- [salt/common/tools/sbin_jinja/so-desktop-install](salt/common/tools/sbin_jinja/so-desktop-install)
- [salt/elastalert/init.sls](salt/elastalert/init.sls)
- [salt/elasticsearch/files/ingest/logscan.alert](salt/elasticsearch/files/ingest/logscan.alert)
- [salt/elasticsearch/init.sls](salt/elasticsearch/init.sls)
- [salt/kibana/files/saved_objects.ndjson](salt/kibana/files/saved_objects.ndjson)
- [salt/kibana/init.sls](salt/kibana/init.sls)
- [salt/logstash/init.sls](salt/logstash/init.sls)
- [salt/redis/init.sls](salt/redis/init.sls)
- [sigs/securityonion-2.4.111-20241217.iso.sig](sigs/securityonion-2.4.111-20241217.iso.sig)
- [sigs/securityonion-2.4.210-20260302.iso.sig](sigs/securityonion-2.4.210-20260302.iso.sig)
- [sigs/securityonion-2.4.90-20240729.iso.sig](sigs/securityonion-2.4.90-20240729.iso.sig)

</details>



## Purpose and Overview

This page documents the configuration of Kibana within Security Onion. Kibana serves as the visualization and dashboard platform for exploring, analyzing, and managing security data stored in Elasticsearch. This document covers the Kibana container setup, configuration files, saved objects, and integration with other components. For information about Elasticsearch configuration, see [Elasticsearch Configuration](#5.1), and for Logstash configuration, see [Logstash Configuration](#5.2).

## Kibana in the Security Onion Architecture

```mermaid
graph TD
    sokibana["so-kibana Container"] --> soelasticsearch["so-elasticsearch Container"]
    sologstash["so-logstash Container"] --> soelasticsearch
    soc["SOC Web Interface"] --> sokibana
    sofleet["so-elastic-fleet Container"] --> sokibana
    soelasticsearch --> indices["Elasticsearch Indices"]
    sokibana --> dashboards["Kibana Saved Objects<br/>Dashboards/Visualizations"]
    sokibana --> secsolution["Security Solution<br/>Interface"]
    browser["User Browser<br/>HTTPS Port 443"] --> soc
    browser --> sokibana
```

**Kibana Role**: Kibana serves as the primary visualization and exploration interface for Elasticsearch data. It provides dashboards, the Security Solution interface, and Fleet management capabilities. Access is typically proxied through the SOC web interface.

Sources:
- [salt/kibana/init.sls:1-17]()
- [salt/elasticsearch/init.sls:1-14]()
- [salt/logstash/init.sls:1-14]()

## Initialization and Configuration Process

Kibana is initialized through Salt states with the primary entry point at `salt/kibana/init.sls`, which includes various SLS files based on whether Kibana is enabled:

**Kibana Salt State Application Flow**

```mermaid
sequenceDiagram
    participant initSLS as "kibana/init.sls"
    participant mapJinja as "kibana/map.jinja"
    participant enabledSLS as "kibana/enabled.sls"
    participant configLoad as "kibana/so_config_load.sls"
    participant secLoad as "kibana/so_securitySolution_load.sls"
    participant dashLoad as "kibana/so_dashboard_load.sls"
    participant script as "so-kibana-config-load"
    participant container as "so-kibana Container"
    
    initSLS->>mapJinja: "Load KIBANAMERGED pillar"
    mapJinja-->>initSLS: "Configuration merged"
    
    alt KIBANAMERGED.enabled == true
        initSLS->>enabledSLS: "Include kibana.enabled"
        enabledSLS->>container: "Deploy Docker container"
        
        initSLS->>configLoad: "Include kibana.so_config_load"
        configLoad->>script: "Execute with config_saved_objects.ndjson"
        script->>container: "POST /api/saved_objects/_import"
        script-->>configLoad: "Create /opt/so/state/kibana_config.txt"
        
        initSLS->>secLoad: "Include kibana.so_securitySolution_load"
        secLoad->>script: "Execute with securitySolution_saved_objects.ndjson"
        script->>container: "POST /api/saved_objects/_import"
        script-->>secLoad: "Create /opt/so/state/kibana_securitySolution.txt"
        
        initSLS->>dashLoad: "Include kibana.so_dashboard_load"
        dashLoad->>script: "Execute with saved_objects.ndjson"
        script->>container: "POST /api/saved_objects/_import"
        script-->>dashLoad: "Create /opt/so/state/kibana_dashboard.txt"
    else KIBANAMERGED.enabled == false
        initSLS->>enabledSLS: "Include kibana.disabled"
        enabledSLS->>container: "Stop and remove container"
    end
```

The Salt orchestration follows a conditional pattern where `kibana/init.sls` merges pillar data via `kibana/map.jinja` to determine if Kibana should be enabled. When enabled, it sequentially includes states for container deployment, configuration loading, Security Solution setup, and dashboard loading. Each loading state creates a marker file in `/opt/so/state/` to track completion status.

Sources:
- [salt/kibana/init.sls:1-17]()

## Docker Container Configuration

Kibana runs as a Docker container named `so-kibana` with the following configuration:

| Configuration Item | Value | Purpose |
|-------------------|-------|---------|
| **Image** | `{{ GLOBALS.registry_host }}:5000/{{ GLOBALS.image_repo }}/so-kibana:{{ GLOBALS.so_version }}` | Pulled from local Docker registry |
| **Container Name** | `so-kibana` | Standard naming convention |
| **Hostname** | `kibana` | Internal DNS resolution |
| **User** | `kibana` | Non-root container execution |
| **Network** | `sobridge` | Shared Docker bridge network |
| **Network Address** | Assigned from pillar data | Static IP within Docker network |
| **Environment Variables** | `ELASTICSEARCH_HOST`<br>`ELASTICSEARCH_PORT=9200`<br>`MANAGER` | Connection configuration |
| **Volume Mounts** | `/opt/so/conf/kibana/etc:/usr/share/kibana/config:rw`<br>`/opt/so/log/kibana:/var/log/kibana:rw`<br>`/opt/so/conf/kibana/customdashboards:/usr/share/kibana/custdashboards:ro` | Config, logs, and custom content |
| **Restart Policy** | `unless-stopped` | Automatic restart on failure |

### Key Configuration Files

The container references several configuration files mounted from the host:

- **`/opt/so/conf/kibana/etc/kibana.yml`**: Main Kibana configuration file specifying Elasticsearch connection, server settings, and SSL/TLS parameters
- **`/opt/so/conf/kibana/customdashboards/`**: Optional directory for custom dashboard definitions that administrators can add
- **Certificate files**: Mounted SSL/TLS certificates for secure communication with Elasticsearch

Sources:
- [salt/kibana/init.sls:1-17]()

## Saved Objects and Content Configuration

Kibana's functionality is largely defined by saved objects that are loaded into the platform during initialization:

### 1. General Configuration

The general configuration in `config_saved_objects.ndjson.jinja` includes:
- Default index pattern: `logs-*`
- Default route to a specific dashboard
- Dark mode enabled by default
- Default time range of 24 hours

### 2. Security Solution Configuration

This configuration sets the default index patterns for the Security Solution interface:

```json
{"attributes": {"securitySolution:defaultIndex": ["apm-*-transaction*", "traces-apm*", "auditbeat-*", "endgame-*", "filebeat-*", "logs-*", "packetbeat-*", "winlogbeat-*", "*:so-*"]}}
```

### 3. Dashboards and Visualizations

The `saved_objects.ndjson` file contains extensive Security Onion-specific content:

**Index Patterns**:
- `*:logstash-*` - Main index pattern for log data
- `*:elastalert_status*` - ElastAlert detection status tracking

**Field Formatters**:
The file defines custom field formatters that enhance data display:

| Field Type | Format | Example Use Case |
|-----------|---------|------------------|
| `duration` | `asSeconds` with 6 decimal precision | Connection duration display |
| `*_bytes` fields | `bytes` formatter | Memory and data size fields |
| `port` fields | Number with 3 decimal places | Port number display |
| IP address fields | URL formatter with Hunt link | Click-to-pivot functionality |
| `uid`, `fuid` fields | URL formatter | Zeek unique identifier linking |

**Drilldown URLs**:
Many fields are formatted as clickable URLs that pivot to Hunt or other dashboards with pre-populated queries. For example:
- `source_ip` and `destination_ip` link to Hunt with IP-based queries
- `uid` fields link to related Zeek connection data
- `_id` fields link to Hunt with the ability to pivot to PCAP or Cases

**Saved Objects Structure**:
```json
{
  "attributes": {
    "fieldFormatMap": "{...field format definitions...}",
    "fields": "[...field metadata array...]",
    "timeFieldName": "@timestamp",
    "title": "*:logstash-*"
  },
  "type": "index-pattern"
}
```

Sources:
- [salt/kibana/files/saved_objects.ndjson:1-2]()

## Configuration Loading Tool

The `so-kibana-config-load` script is a bash utility that manages the import of saved objects into Kibana. It is located at `/usr/sbin/so-kibana-config-load` after Salt state application.

**Configuration Loading Process**

```mermaid
graph TD
    start["so-kibana-config-load<br/>Execution"] --> checkFile["Check if NDJSON<br/>file exists"]
    checkFile --> checkState["Check for state<br/>marker file"]
    checkState -->|"Marker exists"| skip["Skip loading<br/>already imported"]
    checkState -->|"No marker"| process["Process template<br/>with sed"]
    process --> replace1["Replace PLACEHOLDER<br/>with SOC URL"]
    replace1 --> replace2["Replace ENDGAMEHOST<br/>with endpoint config"]
    replace2 --> waitAPI["Wait for Kibana API<br/>GET /api/status"]
    waitAPI --> getCookie["Get kbn-xsrf<br/>session cookie"]
    getCookie --> import["POST to<br/>/api/saved_objects/_import"]
    import -->|"Success"| marker["Create state marker<br/>/opt/so/state/kibana_*.txt"]
    import -->|"Failure"| error["Log error and exit"]
    marker --> done["Complete"]
    skip --> done
    error --> done
```

**Script Parameters**:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `-i <file>` | Import saved objects | `-i config_saved_objects.ndjson` |
| `-u <file>` | Update existing saved objects | `-u saved_objects.ndjson` |

**Template Variable Replacement**:

The script performs dynamic configuration by replacing template variables:

- **`PLACEHOLDER`**: Replaced with the Security Onion base URL (e.g., `https://securityonion.local`)
- **`ENDGAMEHOST`**: Replaced with Elastic Endpoint host configuration for osquery live query links

**State Tracking**:

After successful import, the script creates marker files:
- `/opt/so/state/kibana_config.txt` - General configuration loaded
- `/opt/so/state/kibana_securitySolution.txt` - Security Solution loaded  
- `/opt/so/state/kibana_dashboard.txt` - Dashboards and visualizations loaded

These markers prevent duplicate imports on subsequent Salt runs unless the marker files are manually removed.

Sources:
- [salt/kibana/init.sls:1-17]()

## Advanced Configuration Options

### Highlander Mode

Security Onion includes support for specialized deployment configurations through "Highlander Mode". This is a pillar-controlled feature that loads additional custom configurations:

```yaml
{% set HIGHLANDER = salt['pillar.get']('global:highlander', False) %}
{%- if HIGHLANDER %}
# Load supplemental configurations from hl.ndjson
{%- endif %}
```

When `global:highlander` is set to `True` in pillar data, the system loads additional saved objects from `hl.ndjson`. This mechanism allows for deployment-specific customizations without modifying core configuration files.

### Custom Dashboard Directory

The `/opt/so/conf/kibana/customdashboards/` directory is mounted read-only into the container at `/usr/share/kibana/custdashboards:ro`. Administrators can place custom NDJSON dashboard files in this directory for manual import through the Kibana UI.

Sources:
- [salt/kibana/init.sls:1-17]()

## SSL/TLS Configuration

Kibana uses SSL/TLS certificates for secure communications. These certificates:
- Are generated during initial Security Onion setup
- Are managed by Salt states in the `ssl` module
- Include certificates for Elasticsearch, which Kibana connects to
- Are used to secure communications between components

Sources:
- [salt/ssl/init.sls:68-101]()
- [salt/ca/init.sls:18-64]()
- [salt/ca/files/signing_policies.conf:1-83]()

## Integration with Elasticsearch and Fleet

**Kibana Component Integration**

```mermaid
graph TD
    subgraph "Kibana Container"
        kibana["Kibana Application<br/>Port 5601"]
        kbnAPI["Kibana API<br/>/api/*"]
        savedObjects["Saved Objects<br/>Repository"]
        secSolution["Security Solution<br/>Interface"]
    end
    
    subgraph "Elasticsearch Container"
        esHTTP["Elasticsearch HTTP<br/>Port 9200"]
        indices["Data Indices<br/>logs-*, metrics-*"]
        sysIndices["System Indices<br/>.kibana, .fleet-*"]
        ingestPipe["Ingest Pipelines"]
    end
    
    subgraph "Fleet Container"
        fleetAPI["Fleet Server API<br/>Port 8220"]
        artifacts["Package Artifacts"]
        policies["Agent Policies"]
    end
    
    kibana -->|"HTTPS<br/>elasticsearch.hosts"| esHTTP
    kibana -->|"Store dashboards/<br/>visualizations"| sysIndices
    kbnAPI -->|"Query data"| indices
    secSolution -->|"Fleet management<br/>UI"| fleetAPI
    kibana -->|"Ingest pipeline<br/>configuration"| ingestPipe
    fleetAPI -->|"Store agent<br/>metadata"| sysIndices
    policies -->|"Store in"| sysIndices
```

### Elasticsearch Integration

Kibana connects to Elasticsearch using configuration from pillar data:

**Connection Parameters**:
- **Host**: Value from `ELASTICSEARCH_HOST` environment variable (typically the manager node hostname)
- **Port**: `9200` (Elasticsearch HTTP API port)
- **Protocol**: HTTPS with SSL/TLS certificate verification
- **Authentication**: Service account tokens managed by Elasticsearch security

**Data Operations**:
- **Index Queries**: Kibana queries data indices (`logs-*`, `metrics-*`, etc.) to populate visualizations
- **System Indices**: Kibana stores its configuration in `.kibana` and `.kibana_*` system indices
- **Index Patterns**: Kibana maintains index pattern definitions that map to Elasticsearch indices
- **Ingest Pipelines**: Kibana can create and manage Elasticsearch ingest pipelines through the UI

### Fleet Server Integration

Kibana provides the management interface for Elastic Fleet:

**Fleet Management Operations**:
- **Agent Policies**: Create and modify agent policies through Kibana UI, stored in `.fleet-policies` index
- **Agent Enrollment**: Generate enrollment tokens and manage agent lifecycle
- **Package Management**: Install integration packages from the Elastic Package Registry
- **Artifact Configuration**: Configure artifact URLs and proxy settings

**Fleet Configuration in Kibana**:
The Fleet Server URL and settings are configured through Kibana's Fleet settings interface, which stores configuration in Elasticsearch system indices. The SOC interface can also modify these settings programmatically.

Sources:
- [salt/elasticsearch/init.sls:1-14]()
- [salt/kibana/init.sls:1-17]()

## Troubleshooting

Common troubleshooting approaches for Kibana configuration issues:

1. **Check Kibana container status**:
   ```bash
   sudo docker ps | grep so-kibana
   ```

2. **Examine Kibana logs**:
   ```bash
   sudo less /opt/so/log/kibana/kibana.log
   ```

3. **Verify configuration loading status files**:
   Check the existence of marker files in `/opt/so/state/kibana_*.txt`

4. **Force reload configurations**:
   ```bash
   # Remove state marker files
   sudo rm /opt/so/state/kibana_*.txt
   # Re-run Salt state
   sudo salt-call state.apply kibana
   ```

5. **Test Elasticsearch connectivity**:
   ```bash
   curl -K /opt/so/conf/elasticsearch/curl.config https://localhost:5601/api/status
   ```

Sources:
- [salt/kibana/tools/sbin_jinja/so-kibana-config-load:10-113]()
- [salt/kibana/so_config_load.sls:17-22]()
- [salt/kibana/so_dashboard_load.sls:18-24]()
- [salt/kibana/so_securitySolution_load.sls:16-21]()

---

# Page: Network Security Monitoring

# Network Security Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/zeek/init.sls](pillar/zeek/init.sls)
- [salt/global/defaults.yaml](salt/global/defaults.yaml)
- [salt/global/soc_global.yaml](salt/global/soc_global.yaml)
- [salt/pcap/init.sls](salt/pcap/init.sls)
- [salt/sensoroni/disabled.sls](salt/sensoroni/disabled.sls)
- [salt/sensoroni/enabled.sls](salt/sensoroni/enabled.sls)
- [salt/sensoroni/map.jinja](salt/sensoroni/map.jinja)
- [salt/sensoroni/sostatus.sls](salt/sensoroni/sostatus.sls)
- [salt/soc/init.sls](salt/soc/init.sls)
- [salt/strelka/init.sls](salt/strelka/init.sls)
- [salt/suricata/classification/classification.config](salt/suricata/classification/classification.config)
- [salt/suricata/config.sls](salt/suricata/config.sls)
- [salt/suricata/defaults.yaml](salt/suricata/defaults.yaml)
- [salt/suricata/disabled.sls](salt/suricata/disabled.sls)
- [salt/suricata/enabled.sls](salt/suricata/enabled.sls)
- [salt/suricata/files/threshold.conf](salt/suricata/files/threshold.conf)
- [salt/suricata/init.sls](salt/suricata/init.sls)
- [salt/suricata/map.jinja](salt/suricata/map.jinja)
- [salt/suricata/pcap.sls](salt/suricata/pcap.sls)
- [salt/suricata/soc_suricata.yaml](salt/suricata/soc_suricata.yaml)
- [salt/suricata/sostatus.sls](salt/suricata/sostatus.sls)
- [salt/suricata/suricata_mdengine.yaml](salt/suricata/suricata_mdengine.yaml)
- [salt/suricata/tools/sbin/so-suricata-reload-rules](salt/suricata/tools/sbin/so-suricata-reload-rules)
- [salt/vars/sensor.map.jinja](salt/vars/sensor.map.jinja)
- [salt/zeek/config.map.jinja](salt/zeek/config.map.jinja)
- [salt/zeek/defaults.yaml](salt/zeek/defaults.yaml)
- [salt/zeek/files/local.zeek.jinja](salt/zeek/files/local.zeek.jinja)
- [salt/zeek/files/networks.cfg.jinja](salt/zeek/files/networks.cfg.jinja)
- [salt/zeek/files/node.cfg.jinja](salt/zeek/files/node.cfg.jinja)
- [salt/zeek/files/zeekctl.cfg.jinja](salt/zeek/files/zeekctl.cfg.jinja)
- [salt/zeek/init.sls](salt/zeek/init.sls)
- [salt/zeek/policy/securityonion/communityid.zeek](salt/zeek/policy/securityonion/communityid.zeek)
- [salt/zeek/policy/securityonion/file-extraction/extract.zeek](salt/zeek/policy/securityonion/file-extraction/extract.zeek)

</details>



Network Security Monitoring (NSM) in Security Onion provides comprehensive visibility into network traffic through multiple complementary tools. This document details the technical implementation, configuration, and operation of NSM components in the Security Onion platform. For information about the overall Security Onion architecture, see [Security Onion Overview](#1) and [Architecture Overview](#1.1).

## Core Components

Security Onion's NSM capability consists of four primary components:

1. **Zeek** - A network analysis framework that generates protocol metadata and performs behavioral analysis
2. **Suricata** - An intrusion detection/prevention system that provides signature-based detection and can serve dual roles as both metadata engine and PCAP engine
3. **PCAP** - Full packet capture for forensic analysis, with support for both Stenographer and Suricata as capture engines
4. **Strelka** - A file analysis platform that scans extracted files using YARA rules and other scanners

These components work together to provide layered detection capabilities and comprehensive network visibility.

**NSM Component Architecture**

```mermaid
graph TB
    NetworkTraffic["Network Traffic"] --> NetworkInterface["bond0 / Monitor Interface"]
    
    NetworkInterface --> ZeekProcess["so-zeek Container"]
    NetworkInterface --> SuricataProcess["so-suricata Container"]
    NetworkInterface --> PCAPEngine["PCAP Engine"]
    
    ZeekProcess --> ZeekLogs["/nsm/zeek/logs/*.log"]
    ZeekProcess --> ExtractedFiles["/nsm/zeek/extracted/"]
    
    SuricataProcess --> EVELog["/nsm/eve-*.json"]
    SuricataProcess --> SuricataExtracted["/nsm/suricata/extracted"]
    
    PCAPEngine --> StenoPCAP["/nsm/pcap/*"]
    PCAPEngine --> SuriPCAP["/nsm/suripcap/*"]
    
    ExtractedFiles --> StrelkaFrontend["so-strelka-frontend"]
    SuricataExtracted --> StrelkaFrontend
    
    StrelkaFrontend --> StrelkaBackend["so-strelka-backend"]
    StrelkaBackend --> YARARules["YARA Scanning"]
    
    ZeekLogs --> Redis["Redis/Kafka Queue"]
    EVELog --> Redis
    
    Redis --> Logstash["so-logstash"]
    Logstash --> Elasticsearch["Elasticsearch"]
    
    StrelkaBackend --> Elasticsearch
    
    Elasticsearch --> SOC["SOC Console"]
    StenoPCAP -.-> Sensoroni["so-sensoroni PCAP API"]
    SuriPCAP -.-> Sensoroni
    Sensoroni -.-> SOC
```

Sources: [salt/zeek/init.sls:1-18](), [salt/suricata/init.sls:1-18](), [salt/pcap/init.sls:1-42](), [salt/strelka/init.sls:1-44]()

## Component Configuration and Management

Each NSM component is enabled or disabled through SaltStack configuration, allowing granular control of deployment options based on node roles and resource availability.

### Component Activation Logic

**Salt State Decision Tree**

```mermaid
flowchart TD
    Setup["so-setup or Salt Highstate"] --> CheckRole{"GLOBALS.role"}
    
    CheckRole -->|"so-import"| ImportMode["Import Mode"]
    CheckRole -->|"Other Roles"| NormalMode["Normal Mode"]
    
    ImportMode --> ImportZeek["zeek.config + zeek.disabled"]
    ImportMode --> ImportSuri["suricata.config + suricata.disabled"]
    ImportMode --> ImportPCAP["pcap.config + pcap.disabled"]
    
    NormalMode --> CheckZeek{"ZEEKMERGED.enabled<br/>AND<br/>GLOBALS.md_engine != SURICATA"}
    CheckZeek -->|"True"| EnableZeek["zeek.enabled"]
    CheckZeek -->|"False"| DisableZeek["zeek.disabled"]
    
    NormalMode --> CheckSuri{"SURICATAMERGED.enabled"}
    CheckSuri -->|"True"| SuriPCAP["Include suricata.pcap"]
    CheckSuri -->|"False"| DisableSuri["suricata.disabled"]
    
    SuriPCAP --> EnableSuri["suricata.enabled"]
    
    NormalMode --> CheckPCAP{"PCAPMERGED.enabled"}
    CheckPCAP -->|"True"| EnablePCAP["pcap.enabled"]
    CheckPCAP -->|"False"| DisablePCAP["pcap.disabled"]
    
    NormalMode --> CheckStrelka{"Component.enabled"}
    CheckStrelka -->|"coordinator.enabled"| StrelkaCoord["strelka.coordinator.enabled"]
    CheckStrelka -->|"backend.enabled"| StrelkaBack["strelka.backend.enabled"]
    CheckStrelka -->|"frontend.enabled"| StrelkaFront["strelka.frontend.enabled"]
```

Sources: [salt/zeek/init.sls:9-17](), [salt/suricata/init.sls:9-18](), [salt/pcap/init.sls:9-17](), [salt/strelka/init.sls:8-44]()

## Zeek Configuration

Zeek provides protocol-specific analysis of network traffic, generating structured JSON logs that capture network behaviors. The configuration is controlled through Salt states and pillar data.

### Architecture and Process Modes

**Zeek Process Architecture**

```mermaid
flowchart TB
    Interface["GLOBALS.sensor.interface"] --> AFPacket["AF_PACKET Fanout"]
    
    AFPacket --> CheckMode{"NODE.lb_procs > 0<br/>OR<br/>NODE.pins_enabled"}
    
    CheckMode -->|"False"| Standalone["[zeeksa]<br/>type=standalone<br/>interface=bond0"]
    
    CheckMode -->|"True"| Cluster["Cluster Mode"]
    
    Cluster --> Manager["[manager]<br/>type=manager<br/>host=localhost"]
    Cluster --> Logger["[logger]<br/>type=logger<br/>host=localhost"]
    Cluster --> Proxy["[proxy]<br/>type=proxy<br/>host=localhost"]
    Cluster --> Worker["[worker-1]<br/>type=worker<br/>lb_method=custom<br/>lb_procs=N"]
    
    Worker --> Pins{"NODE.pins?"}
    Pins -->|"Defined"| PinCPUs["pin_cpus=0,1,2,3"]
    Pins -->|"Not Defined"| NoPins["No CPU Pinning"]
    
    Worker --> FanoutConfig["af_packet_fanout_id=23<br/>af_packet_fanout_mode=FANOUT_HASH<br/>af_packet_buffer_size=128MB"]
    
    Standalone --> LocalZeek["/opt/zeek/share/zeek/site/local.zeek"]
    Manager --> LocalZeek
    Worker --> LocalZeek
    
    LocalZeek --> LoadScripts["@load policies and scripts"]
    LoadScripts --> LogFiles["/nsm/zeek/logs/"]
```

The Zeek configuration is generated from several key files:

| Configuration File | Generated By | Purpose |
|--------------------|--------------|---------|
| `/opt/zeek/etc/node.cfg` | [salt/zeek/files/node.cfg.jinja:1-36]() | Process layout, CPU pinning, interface binding |
| `/opt/zeek/etc/networks.cfg` | [salt/zeek/files/networks.cfg.jinja:1-6]() | HOME_NET definition for internal networks |
| `/opt/zeek/share/zeek/site/local.zeek` | [salt/zeek/files/local.zeek.jinja:1-12]() | Script loading and policy definitions |
| `/opt/zeek/etc/zeekctl.cfg` | [salt/zeek/files/zeekctl.cfg.jinja:1-10]() | ZeekControl operational parameters |

Sources: [salt/zeek/files/node.cfg.jinja:1-36](), [salt/zeek/config.map.jinja:1-20](), [salt/zeek/defaults.yaml:1-9]()

### Loaded Scripts and Frameworks

Zeek comes preconfigured with numerous scripts defined in `ZEEKMERGED.config.local.load`:

| Category | Scripts | Purpose |
|----------|---------|---------|
| Protocol Analysis | `protocols/http/software`, `protocols/dns/detect-external-names`, `protocols/conn/known-hosts` | Detailed protocol-specific logging and detection |
| File Analysis | `frameworks/files/hash-all-files`, `frameworks/files/detect-MHR` | Hash all files and detect magic header replacement |
| Detection | `protocols/ssh/detect-bruteforcing`, `protocols/http/detect-sql-injection` | Identify specific attack patterns |
| Fingerprinting | `ja3`, `ja4`, `hassh` | TLS and SSH client/server fingerprinting |
| Industrial Protocols | `icsnpp-modbus`, `icsnpp-dnp3`, `icsnpp-bacnet`, `icsnpp-enip`, `icsnpp-s7comm` | ICS/SCADA protocol analysis |
| VPN Protocols | `zeek-spicy-wireguard`, `zeek-spicy-ipsec`, `zeek-spicy-openvpn` | Modern VPN protocol parsing |
| Correlation | `policy/protocols/conn/community-id-logging`, `securityonion/community-id-extended` | Cross-tool event correlation via Community ID |
| Security Onion | `securityonion/bpfconf`, `securityonion/file-extraction` | Custom Security Onion integrations |

The complete list includes 35+ scripts loaded via `@load` directives and signature files loaded via `@load-sigs`.

Sources: [salt/zeek/defaults.yaml:27-77](), [salt/zeek/files/local.zeek.jinja:1-12]()

### File Extraction

Zeek extracts files from network traffic based on MIME type using the custom `securityonion/file-extraction` policy:

**File Extraction Workflow**

```mermaid
sequenceDiagram
    participant Traffic as "Network Traffic"
    participant Zeek as "Zeek file_sniff Event"
    participant Extract as "Files::ANALYZER_EXTRACT"
    participant Stage as "/nsm/zeek/extracted/"
    participant Validate as "file_state_remove Event"
    participant Complete as "/nsm/zeek/extracted/complete/"
    
    Traffic->>Zeek: File Transfer Detected
    Zeek->>Zeek: Check meta$mime_type in _mime_whitelist
    
    alt MIME Type Match
        Zeek->>Extract: fname = f$source-f$id.ext
        Extract->>Stage: Write file to staging
        Stage->>Validate: File extraction complete
        
        Validate->>Validate: Check f$info?$md5
        Validate->>Validate: Check f$total_bytes > 0
        Validate->>Validate: Check f$missing_bytes == 0
        Validate->>Validate: Check !f$info$timedout
        
        alt Validation Failed
            Validate->>Stage: rm staged file
        else Validation Passed
            Validate->>Complete: cp to complete/f$source-f$id-f$info$md5.ext
            Validate->>Stage: rm staged file
        end
    else MIME Type Not Matched
        Zeek->>Zeek: Continue without extraction
    end
```

**File Extraction Configuration**

The extraction whitelist is defined in `ZEEKMERGED.file_extraction` and includes 28 MIME types:

| MIME Type Family | Extensions | Count |
|------------------|------------|-------|
| Executables | `exe` | 1 |
| PDF Documents | `pdf` | 1 |
| Office Documents | `doc` | 26 (Word, Excel, PowerPoint, various formats) |

Key configuration parameters:
- `FileExtract::prefix`: `/nsm/zeek/extracted/` - staging directory
- `FileExtract::default_limit`: `9000000` bytes (9 MB) - maximum file size

Sources: [salt/zeek/policy/securityonion/file-extraction/extract.zeek:1-64](), [salt/zeek/defaults.yaml:88-114]()

## Suricata Configuration

Suricata is a multi-threaded IDS/IPS engine that can serve three distinct roles in Security Onion based on global configuration:

1. **Alert Generation** (always enabled when Suricata is running)
2. **Metadata Engine** (`GLOBALS.md_engine == "SURICATA"`) - generates protocol logs similar to Zeek
3. **PCAP Engine** (`GLOBALS.pcap_engine == "SURICATA"` or `"TRANSITION"`) - captures full packets

### Engine Selection Configuration

The behavior of Suricata is determined by global pillar settings:

| Configuration | Values | Effect |
|---------------|--------|--------|
| `GLOBALS.md_engine` | `ZEEK` or `SURICATA` | Controls which tool generates protocol metadata |
| `GLOBALS.pcap_engine` | `STENO`, `SURICATA`, or `TRANSITION` | Controls which tool captures packets |
| `GLOBALS.ids` | `SURICATA` | IDS engine (currently only Suricata supported) |

Sources: [salt/global/soc_global.yaml:12-32](), [salt/suricata/map.jinja:1-127]()

### AF_PACKET Configuration

Suricata uses AF_PACKET for high-performance packet capture with the following architecture:

**AF_PACKET Thread Configuration**

```mermaid
flowchart LR
    Interface["GLOBALS.sensor.interface"] --> AFPacket["AF_PACKET Interface Config"]
    
    AFPacket --> ClusterConfig["cluster-id: 59<br/>cluster-type: cluster_flow<br/>defrag: yes"]
    AFPacket --> MemConfig["use-mmap: yes<br/>tpacket-v3: yes<br/>ring-size: 5000<br/>block-size: 69632"]
    AFPacket --> ThreadConfig["threads: N<br/>buffer-size: 32768"]
    
    ClusterConfig --> Workers["Worker Thread Pool"]
    MemConfig --> Workers
    ThreadConfig --> Workers
    
    Workers --> Thread1["Worker 1<br/>CPU Affinity"]
    Workers --> Thread2["Worker 2<br/>CPU Affinity"]
    Workers --> ThreadN["Worker N<br/>CPU Affinity"]
    
    Thread1 --> Processing["Packet Processing"]
    Thread2 --> Processing
    ThreadN --> Processing
    
    Processing --> EVELog["EVE JSON Output<br/>/nsm/eve-*.json"]
    Processing --> PCAPOutput["PCAP Output<br/>/nsm/suripcap/*"]
```

Key AF_PACKET settings from `SURICATAMERGED.config.af-packet`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `cluster-type` | `cluster_flow` | Flow-based load balancing across threads |
| `ring-size` | `5000` | Packet buffer per thread |
| `block-size` | `69632` | Memory block size (must be power of 2) |
| `block-timeout` | `10` ms | Timeout for partial blocks |
| `buffer-size` | `32768` | Receive buffer size |
| `checksum-checks` | `kernel` | Kernel handles checksum validation |

Sources: [salt/suricata/defaults.yaml:27-42](), [salt/suricata/map.jinja:37-59](), [salt/suricata/soc_suricata.yaml:71-133]()

### CPU Affinity and Threading

**CPU Affinity Configuration**

```mermaid
flowchart TB
    SetAffinity{"SURICATAMERGED.config.threading<br/>set-cpu-affinity == 'yes'"}
    
    SetAffinity -->|"No"| NoAffinity["No CPU Binding"]
    
    SetAffinity -->|"Yes"| ManagementSet["Management Thread CPU Set"]
    SetAffinity -->|"Yes"| WorkerSet["Worker Thread CPU Set"]
    
    ManagementSet --> MgmtCPU["management-cpu-set.cpu<br/>Default: [1]"]
    WorkerSet --> WorkerCPU["worker-cpu-set.cpu<br/>Default: [2-3]"]
    
    MgmtCPU --> Bind1["Bind management to CPU 1"]
    WorkerCPU --> Bind2["Bind workers to CPUs 2-3<br/>mode: exclusive<br/>prio: high"]
```

The CPU affinity can be configured per-thread-type to optimize performance on multi-core systems.

Sources: [salt/suricata/defaults.yaml:15-26](), [salt/suricata/soc_suricata.yaml:134-150]()

### Variables and Address Groups

Suricata uses address and port variables for flexible rule matching:

**Address Group Configuration**

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `HOME_NET` | `[192.168.0.0/16, 10.0.0.0/8, 172.16.0.0/12]` | Internal networks |
| `EXTERNAL_NET` | `[any]` | External networks |
| `HTTP_SERVERS` | `[$HOME_NET]` | HTTP server locations |
| `DNS_SERVERS` | `[$HOME_NET]` | DNS server locations |
| `SMTP_SERVERS` | `[$HOME_NET]` | SMTP server locations |
| `SQL_SERVERS` | `[$HOME_NET]` | Database server locations |

**Port Group Configuration**

| Variable | Default Value | Protocol |
|----------|---------------|----------|
| `HTTP_PORTS` | `[80]` | HTTP traffic |
| `SSH_PORTS` | `[22]` | SSH traffic |
| `DNS_PORTS` | (various) | DNS traffic |
| `MODBUS_PORTS` | `[502]` | MODBUS ICS traffic |
| `DNP3_PORTS` | `[20000]` | DNP3 ICS traffic |

These variables are converted from lists to comma-separated strings in brackets during pillar merge via `SURICATAMERGED.config.vars`.

Sources: [salt/suricata/defaults.yaml:43-104](), [salt/suricata/map.jinja:108-126](), [salt/suricata/soc_suricata.yaml:151-194]()

### EVE Logging and Metadata Generation

When `GLOBALS.md_engine == "SURICATA"`, additional protocol logging is enabled via `suricata_mdengine.yaml`:

**Metadata Engine Protocol Coverage**

```mermaid
flowchart LR
    EVELog["EVE Log Output"] --> Protocols["Protocol Loggers"]
    
    Protocols --> HTTP["http: extended: yes"]
    Protocols --> DNS["dns: version: 3, formats: grouped"]
    Protocols --> TLS["tls: extended: yes<br/>ja3/ja3s fingerprints"]
    Protocols --> Files["files: force-magic: yes<br/>force-hash: md5,sha1"]
    Protocols --> SMTP["smtp: extended: yes"]
    Protocols --> SMB["smb"]
    Protocols --> SSH["ssh"]
    Protocols --> RDP["rdp"]
    Protocols --> ICS["dnp3, modbus, enip"]
    Protocols --> Other["ftp, tftp, nfs, sip, dhcp, ikev2, krb5, snmp"]
    
    Files --> FileStore["file-store: enabled: yes<br/>dir: /nsm/extracted"]
```

The metadata engine configuration is merged into the base Suricata config when the metadata engine is set to Suricata.

Sources: [salt/suricata/suricata_mdengine.yaml:1-73](), [salt/suricata/map.jinja:83-96]()

### PCAP Capture Configuration

When `GLOBALS.pcap_engine` is `SURICATA` or `TRANSITION`, PCAP logging is enabled with the following settings:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `filesize` | `1000mb` | Maximum individual PCAP file size |
| `maxsize` | `25` GB | Total disk space for PCAP |
| `compression` | `none` | Compression algorithm (none, lz4) |
| `lz4-level` | `8` | LZ4 compression level (0-16) |
| `conditional` | `all` | Capture mode: `all`, `alerts`, or `tag` |
| `use-stream-depth` | `no` | Capture full flows or truncate |

The system calculates `max-files` per thread automatically:
```
max-files = (maxsize * 1000) / (filesize_mb / threads)
```

**PCAP Directory Structure**

For each Suricata worker thread, a subdirectory is created:
- `/nsm/suripcap/1/` for thread 1
- `/nsm/suripcap/2/` for thread 2
- etc.

Sources: [salt/suricata/defaults.yaml:3-13](), [salt/suricata/map.jinja:12-33](), [salt/suricata/pcap.sls:1-29](), [salt/suricata/soc_suricata.yaml:24-69]()

### Rule Management and Thresholding

Suricata rules are managed through the detection system (see [Detection Engines](#8.3)) but configuration files are deployed via Salt:

| File | Location | Purpose |
|------|----------|---------|
| Rules | `/opt/so/rules/suricata/` | Signature files |
| Thresholds | `/opt/so/conf/suricata/threshold.conf` | Rate limiting and suppression |
| Classifications | `/opt/so/conf/suricata/classification.config` | Alert severity mappings |

The rule reload process is handled by `so-suricata-reload-rules`:
```bash
docker exec so-suricata /opt/suricata/bin/suricatasc -c reload-rules
docker exec so-suricata /opt/suricata/bin/suricatasc -c ruleset-reload-nonblocking
```

Sources: [salt/suricata/config.sls:122-170](), [salt/suricata/tools/sbin/so-suricata-reload-rules:1-12](), [salt/suricata/classification/classification.config:1-52]()

## PCAP Configuration

Security Onion supports two PCAP engines: Stenographer (default) and Suricata. The choice is controlled by `GLOBALS.pcap_engine`.

### PCAP Engine Selection

| Engine Value | Active PCAP Engine | Use Case |
|--------------|-------------------|----------|
| `STENO` | Stenographer only | Traditional Security Onion setup |
| `SURICATA` | Suricata only | Single-engine PCAP capture |
| `TRANSITION` | Both engines | Migration period between engines |

### Directory Structure

**PCAP Storage Layout**

```mermaid
flowchart TB
    PCAP["/nsm/pcap"]
    PCAPOut["/nsm/pcapout"]
    SuriPCAP["/nsm/suripcap"]
    
    PCAP --> StenoFiles["Stenographer PCAP files<br/>uid: 941 (stenographer)<br/>gid: 941"]
    PCAPOut --> ExtractedPCAP["Extracted PCAP from queries<br/>uid: 939 (socore)<br/>gid: 939"]
    SuriPCAP --> ThreadDirs["Per-thread directories"]
    
    ThreadDirs --> Thread1["/nsm/suripcap/1/<br/>uid: 940 (suricata)"]
    ThreadDirs --> Thread2["/nsm/suripcap/2/<br/>uid: 940 (suricata)"]
    ThreadDirs --> ThreadN["/nsm/suripcap/N/<br/>uid: 940 (suricata)"]
```

**UID/GID Mappings**

| User | UID | Directory Ownership |
|------|-----|-------------------|
| `stenographer` | 941 | `/nsm/pcap` |
| `socore` | 939 | `/nsm/pcapout` |
| `suricata` | 940 | `/nsm/suripcap` and subdirectories |

The system handles the case where Stenographer user doesn't exist (when Suricata is the PCAP engine) by using `socore` (939) as fallback.

Sources: [salt/pcap/init.sls:19-42](), [salt/suricata/pcap.sls:1-29]()

### PCAP Access via Sensoroni

The `so-sensoroni` container provides PCAP retrieval capabilities through its API:

**Sensoroni PCAP Integration**

```mermaid
flowchart LR
    SOC["SOC Console"] --> SensoroniAPI["so-sensoroni API"]
    
    SensoroniAPI --> CheckEngine{"PCAP Engine?"}
    
    CheckEngine -->|"STENO"| Steno["/nsm/pcap<br/>Stenographer Data"]
    CheckEngine -->|"SURICATA"| Suri["/nsm/suripcap<br/>Suricata PCAP"]
    
    Steno --> Extract["PCAP Extraction"]
    Suri --> Extract
    
    Extract --> Out["/nsm/pcapout<br/>Output Files"]
    Out --> Download["Download to Analyst"]
```

The `so-sensoroni` container has bind mounts to both PCAP directories for unified access regardless of engine choice.

Sources: [salt/sensoroni/enabled.sls:10-59]()

## Data Flow

The NSM data follows a structured flow from capture through processing to storage and visualization:

```mermaid
flowchart TD
    A["Network Traffic"] --> B["Network Interfaces"]
    
    B --> C["Zeek"]
    B --> D["Suricata"]
    B --> E["PCAP Capture"]
    
    C --> F["Zeek Logs"]
    D --> G["Suricata Alerts"]
    
    F --> H["Logstash"]
    G --> H
    
    H --> I["Elasticsearch"]
    
    I --> J["SOC Web Interface"]
    I --> K["Kibana Dashboards"]
    
    E --> L["PCAP Storage"]
    L -.-> J
```

### Logstash Integration

Logstash processes NSM data before indexing in Elasticsearch:

1. **Data sources** - Receives data from Zeek, Suricata, and other agents
2. **Processing** - Normalizes and enriches the data
3. **Output** - Forwards to Elasticsearch for storage and search

The logstash pipeline configurations are tailored to different node types:

| Node Type | Input Pipelines | Output Pipelines |
|-----------|----------------|------------------|
| Manager | Elastic Agent, Endgame, Fleet | Redis |
| Sensor | None (generates data only) | None |
| Receiver | Elastic Agent, Endgame, Fleet | Redis |
| Searchnode | Redis | Elasticsearch |

Sources: [salt/logstash/defaults.yaml:3-38](), [salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja]()

## Firewall Configuration

Security Onion implements comprehensive firewall rules to protect NSM components:

```mermaid
flowchart TD
    A["Firewall Configuration"] --> B["Host Groups"]
    A --> C["Port Groups"]
    A --> D["Chain Rules"]
    
    B --> B1["sensor"]
    B --> B2["manager"]
    B --> B3["analyst"]
    
    C --> C1["external_suricata: 7789/tcp"]
    C --> C2["beats_5044: 5044/tcp"]
    C --> C3["all: 0-65535/tcp+udp"]
    
    D --> D1["DOCKER-USER Chain"]
    D --> D2["INPUT Chain"]
    
    D1 --> E["Container Traffic Rules"]
    D2 --> F["Host Traffic Rules"]
```

Firewall rules vary by node role:

1. **Sensor nodes** - Allow specific NSM traffic
2. **Manager nodes** - Accept connections from sensors
3. **Standalone nodes** - Combine both rule sets
4. **Search nodes** - Allow Elasticsearch and related traffic

Sources: [salt/firewall/defaults.yaml](), [salt/firewall/soc_firewall.yaml]()

## Node Role-Specific Configuration

NSM components are deployed differently based on node roles:

| Node Role | Zeek | Suricata | PCAP | Search |
|-----------|------|----------|------|--------|
| Standalone | ✓ | ✓ | ✓ | ✓ |
| Manager | ✗ | ✗ | ✗ | ✓ |
| Sensor | ✓ | ✓ | ✓ | ✗ |
| Heavy Node | ✓ | ✓ | ✓ | ✓ |
| Search Node | ✗ | ✗ | ✗ | ✓ |

For detailed information about node types and roles, see [Node Types and Roles](#1.2).

Sources: [salt/firewall/defaults.yaml:179-1201]()

## Zeek-Specific Configuration Options

Zeek provides numerous configuration options that can be managed through the Security Onion UI:

| Option | Description | Default |
|--------|-------------|---------|
| `enabled` | Controls whether Zeek runs | `False` |
| `lb_procs` | Number of worker processes | `0` (auto) |
| `pins_enabled` | Enable CPU affinity | `False` |
| `pins` | List of CPU cores to pin workers to | `[]` |
| `buffer` | Packet buffer size | `128*1024*1024` |
| `HOME_NET` | Internal network definition | `[192.168.0.0/16, 10.0.0.0/8, 172.16.0.0/12]` |

Custom scripts can be added to extend Zeek functionality, and the HOME_NET configuration defines which networks are considered internal.

Sources: [salt/zeek/soc_zeek.yaml](), [salt/zeek/defaults.yaml]()

## Community Integration and Correlation

Zeek implements the Community ID protocol to enable cross-tool correlation:

```zeek
module CommunityID;

export {
    const seed: count = 0 &redef;
    const do_base64: bool = T &redef;
    const verbose: bool = F &redef;

    redef record Conn::Info += {
        community_id: string &optional &log;
    };
}

event connection_state_remove(c: connection) {
    c$conn$community_id = hash_conn(c);
}
```

This provides a consistent identifier across different security tools analyzing the same traffic.

Sources: [salt/zeek/policy/securityonion/communityid.zeek]()

## Custom Filtering Capabilities

Zeek supports custom filtering to reduce log volume for high-traffic environments:

```zeek
module Filterconn;

export {
     global ignore_services: set[string] = {"dns", "krb", "krb_tcp"};
  }

hook Conn::log_policy(rec: Conn::Info, id: Log::ID, filter: Log::Filter)
    {
    # Record only connections not in the ignored services
    if ( ! rec?$service || rec$service in ignore_services )
        break;
    }
```

This allows administrators to focus on the most relevant traffic while reducing storage requirements.

Sources: [salt/zeek/policy/custom/filters/conn]()

## Firewall Management

Security Onion provides tools to manage firewall rules for NSM components, including the `so-firewall-minion` script:

```bash
so-firewall-minion --role=<ROLE> --ip=<IP ADDRESS>
```

This script configures appropriate firewall rules based on node role:

- For sensor nodes: `so-firewall includehost sensor "$IP" --apply`
- For heavy nodes: `so-firewall includehost sensor "$IP"` and `so-firewall includehost heavynode "$IP" --apply`

Sources: [salt/manager/tools/sbin/so-firewall-minion]()

## Related Documentation

For more detailed information about specific NSM components, see:
- [Zeek Configuration](#6.1)
- [Suricata Configuration](#6.2)
- [PCAP Configuration](#6.3)

For information about log management and visualization, see:
- [Elasticsearch Stack](#5)
- [SOC Web Interface](#7)

---

# Page: Zeek Configuration

# Zeek Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/zeek/init.sls](pillar/zeek/init.sls)
- [salt/pcap/init.sls](salt/pcap/init.sls)
- [salt/soc/init.sls](salt/soc/init.sls)
- [salt/strelka/init.sls](salt/strelka/init.sls)
- [salt/suricata/init.sls](salt/suricata/init.sls)
- [salt/vars/sensor.map.jinja](salt/vars/sensor.map.jinja)
- [salt/zeek/config.map.jinja](salt/zeek/config.map.jinja)
- [salt/zeek/defaults.yaml](salt/zeek/defaults.yaml)
- [salt/zeek/files/local.zeek.jinja](salt/zeek/files/local.zeek.jinja)
- [salt/zeek/files/networks.cfg.jinja](salt/zeek/files/networks.cfg.jinja)
- [salt/zeek/files/node.cfg.jinja](salt/zeek/files/node.cfg.jinja)
- [salt/zeek/files/zeekctl.cfg.jinja](salt/zeek/files/zeekctl.cfg.jinja)
- [salt/zeek/init.sls](salt/zeek/init.sls)
- [salt/zeek/policy/securityonion/communityid.zeek](salt/zeek/policy/securityonion/communityid.zeek)
- [salt/zeek/policy/securityonion/file-extraction/extract.zeek](salt/zeek/policy/securityonion/file-extraction/extract.zeek)

</details>



## Overview

This page documents the configuration of Zeek within Security Onion. Zeek (formerly Bro) is a network analysis framework that serves as a critical component of Security Onion's network security monitoring capabilities. This document covers how Zeek is configured, managed, and integrated with other Security Onion components.

For information about Suricata configuration, see [Suricata Configuration](#6.2). For details on packet capture configuration, see [PCAP Configuration](#6.3).

Sources: [salt/zeek/init.sls](), [salt/zeek/config.sls](), [salt/zeek/defaults.yaml]()

## Zeek Architecture in Security Onion

Zeek analyzes network traffic to generate structured logs that provide insights into network activity. These logs are then processed and stored for analysis through the Security Onion platform.

```mermaid
flowchart TD
    A["Network Traffic"] --> B["Zeek Docker Container"]
    B --> C["Zeek Process"]
    C --> D["Log Files<br>/nsm/zeek/logs"]
    C --> E["Extracted Files<br>/nsm/zeek/extracted"]
    D --> F["Logstash"]
    F --> G["Elasticsearch"]
    G --> H["SOC Web Interface"]
    
    subgraph "Zeek Configuration Files"
        I["node.cfg<br>Node Configuration"] --> C
        J["networks.cfg<br>Network Definitions"] --> C
        K["local.zeek<br>Policy Configuration"] --> C
        L["zeekctl.cfg<br>Operational Settings"] --> C
        M["BPF Filters"] --> C
    end
```

Sources: [salt/zeek/enabled.sls](), [salt/zeek/config.sls](), [salt/zeek/files/node.cfg.jinja]()

## Enablement and Deployment

Zeek can be enabled or disabled in Security Onion. The state is controlled by the `zeek.enabled` configuration parameter.

```mermaid
flowchart TD
    A["zeek.enabled setting"] -->|True| B["Enabled State"]
    A -->|False| C["Disabled State"]
    
    B --> D["Deploy Zeek Container"]
    B --> E["Configure Monitoring"]
    B --> F["Manage Zeek Services"]
    
    C --> G["Remove Zeek Container"]
    C --> H["Disable Monitoring"]
```

The decision whether to enable Zeek is determined by checking several conditions:

- `zeek.enabled` must be set to `True` in the configuration
- The node role must not be `so-import`
- The metadata engine must not be set to `SURICATA`

Sources: [salt/zeek/init.sls:10-17](), [salt/zeek/enabled.sls](), [salt/zeek/disabled.sls]()

## Core Configuration Files

Zeek configuration in Security Onion is managed through several key files:

| Configuration File | Purpose | Location |
|-------------------|---------|----------|
| node.cfg | Defines Zeek node topology and resources | /opt/so/conf/zeek/node.cfg |
| networks.cfg | Defines monitored networks | /opt/so/conf/zeek/networks.cfg |
| local.zeek | Defines policy scripts and settings | /opt/so/conf/zeek/local.zeek |
| zeekctl.cfg | Controls Zeek operational settings | /opt/so/conf/zeek/zeekctl.cfg |
| BPF filters | Filters for traffic capture | /opt/so/conf/zeek/bpf |

These files are generated from templates in the Salt states based on the Zeek configuration in pillar data.

Sources: [salt/zeek/config.sls:116-187](), [salt/zeek/files/node.cfg.jinja](), [salt/zeek/files/networks.cfg.jinja](), [salt/zeek/files/local.zeek.jinja](), [salt/zeek/files/zeekctl.cfg.jinja]()

## Node Configuration

The `node.cfg` file defines the Zeek node topology. Security Onion supports two deployment modes:

1. **Standalone Mode**: Simple single-node configuration
2. **Clustered Mode**: Multi-process configuration with manager, logger, proxy, and worker nodes

### Standalone Mode Configuration

When no CPU pinning or load balancing is configured:

```
[zeeksa]
type=standalone
host=localhost
interface=<interface_name>
```

### Clustered Mode Configuration

When CPU pinning or load balancing is enabled:

```
[manager]
type=manager
host=localhost

[logger]
type=logger
host=localhost

[proxy]
type=proxy
host=localhost

[worker-1]
type=worker
host=localhost
interface=af_packet::<interface_name>
lb_method=custom
lb_procs=<number_of_processes>
pin_cpus=<cpu_list>
af_packet_fanout_id=23
af_packet_fanout_mode=AF_Packet::FANOUT_HASH
af_packet_buffer_size=<buffer_size>
```

The configuration is controlled by these key parameters:

- `interface`: The network interface to monitor
- `lb_procs`: Number of worker processes for load balancing
- `pins_enabled`: Whether to enable CPU pinning
- `pins`: List of CPU cores to pin Zeek processes to
- `buffer`: Buffer size for packet capture

Sources: [salt/zeek/files/node.cfg.jinja](), [salt/zeek/defaults.yaml:4-9](), [salt/zeek/config.map.jinja:9]()

## Network Configuration

The `networks.cfg` file defines which networks are considered "home" or internal networks:

```
[networks.cfg content]
192.168.0.0/16
10.0.0.0/8
172.16.0.0/12
```

These network definitions are used by various Zeek scripts to differentiate between internal and external traffic.

Sources: [salt/zeek/files/networks.cfg.jinja](), [salt/zeek/defaults.yaml:80-85]()

## Policy Configuration

The `local.zeek` file defines which policy scripts are loaded by Zeek:

```mermaid
flowchart LR
    A["local.zeek"] --> B["@load Statements"]
    A --> C["@load-sigs Statements"]
    A --> D["redef Statements"]
    
    B --> E["Module/Protocol Scripts"]
    B --> F["Framework Scripts"]
    B --> G["Detection Scripts"]
    B --> H["Custom Scripts"]
```

Security Onion includes a large set of default scripts that are enabled in Zeek:

- Protocol analyzers: HTTP, DNS, SSH, TLS, etc.
- File extraction and analysis
- Known hosts and services tracking
- Intelligence framework
- Industrial control systems protocols (MODBUS, DNP3, BACnet, etc.)

Sources: [salt/zeek/files/local.zeek.jinja](), [salt/zeek/defaults.yaml:27-79]()

## File Extraction Configuration

Zeek can be configured to extract files from network traffic based on MIME types. The configuration is defined in the file extraction policy:

```mermaid
flowchart TD
    A["Network Traffic"] --> B["Zeek File Analysis"]
    B -->|"MIME Type Match"| C["File Extraction"]
    C --> D["Temporary Storage<br>/nsm/zeek/extracted"]
    D -->|"Validation Checks"| E["Complete Storage<br>/nsm/zeek/extracted/complete"]
    D -->|"Failed Checks"| F["Delete File"]
```

The file extraction policy extracts files based on a whitelist of MIME types:
- Windows executables
- PDFs
- Office documents
- Various other document formats

Files are initially extracted to a temporary location and then moved to a "complete" directory after validation checks.

Sources: [salt/zeek/policy/securityonion/file-extraction/extract.zeek](), [salt/zeek/defaults.yaml:86-112]()

## BPF Filter Configuration

Zeek can use Berkeley Packet Filter (BPF) expressions to filter network traffic before analysis. This can improve performance by reducing the volume of traffic Zeek needs to process.

BPF filters are compiled using the `so-bpf-compile` script and stored in `/opt/so/conf/zeek/bpf`.

If BPF compilation fails, a default filter of "ip or not ip" is used, which effectively captures all IP traffic.

Sources: [salt/zeek/config.sls:153-177]()

## Zeekctl Configuration

The `zeekctl.cfg` file contains operational settings for Zeek:

| Setting | Default Value | Description |
|---------|---------------|-------------|
| LogDir | /nsm/zeek/logs | Directory for Zeek logs |
| SpoolDir | /nsm/zeek/spool | Directory for temporary data |
| LogRotationInterval | 3600 | Log rotation interval in seconds |
| LogExpireInterval | 0 | How long to keep logs (0 = indefinitely) |
| MinDiskSpace | 5 | Minimum free disk space (%) |
| CompressLogs | 1 | Whether to compress logs |
| ZeekPort | 27760 | Port for Zeek communication |

Sources: [salt/zeek/files/zeekctl.cfg.jinja](), [salt/zeek/defaults.yaml:9-26]()

## Docker Container Configuration

In Security Onion, Zeek runs as a Docker container named `so-zeek`. The container configuration includes:

- Network mode: Host
- Privileged mode: Enabled
- Volume mounts for configuration and logs
- Watch on configuration files for changes

The container exposes Zeek's logs and configuration to the host system through volume mounts.

Sources: [salt/zeek/enabled.sls:16-71]()

## Monitoring and Telemetry

Zeek's health and performance are monitored through Telegraf, which collects metrics on:

- Packet loss
- Capture loss
- Log generation

The following scripts are used for Zeek monitoring:
- `zeekloss.sh`: Monitors Zeek log output for signs of issues
- `zeekcaptureloss.sh`: Monitors packet capture loss

A cron job (`packetloss.sh`) runs every 10 minutes to check for packet loss:

```
zeekpacketlosscron:
  cron.present:
    - name: /usr/local/bin/packetloss.sh
    - identifier: zeekpacketlosscron
    - user: root
    - minute: '*/10'
```

Sources: [salt/telegraf/defaults.yaml:74-76](), [salt/zeek/enabled.sls:73-82](), [salt/telegraf/map.jinja:12-16]()

## Directory Structure

Zeek uses several directories in Security Onion:

| Directory | Purpose |
|-----------|---------|
| /nsm/zeek/logs | Zeek log files |
| /nsm/zeek/spool | Temporary Zeek data |
| /nsm/zeek/extracted | Extracted files from network traffic |
| /opt/so/conf/zeek | Zeek configuration files |
| /opt/so/conf/zeek/policy | Zeek policy scripts |

The directories are created and managed by the Salt state system.

Sources: [salt/zeek/config.sls:28-65]()

## Default Configuration Values

The default Zeek configuration is defined in `salt/zeek/defaults.yaml`. Key default settings include:

- Zeek is disabled by default (`enabled: False`)
- Default network configuration includes common private IP ranges
- Default file extraction for common document and executable types
- A comprehensive set of analysis scripts is loaded by default

These defaults can be overridden through pillar data in Security Onion.

Sources: [salt/zeek/defaults.yaml](), [salt/zeek/config.map.jinja]()

## Integration with Other Components

Zeek integrates with other Security Onion components:

```mermaid
flowchart TD
    A["Zeek"] --> B["Logstash<br>Log Processing"]
    A --> C["File Extraction"]
    A --> D["Telegraf<br>Monitoring"]
    
    B --> E["Elasticsearch<br>Storage"]
    E --> F["Kibana<br>Visualization"]
    E --> G["SOC Web Interface"]
    
    D --> H["InfluxDB<br>Metrics Storage"]
    H --> I["Metrics Dashboards"]
```

This integration allows for seamless analysis of Zeek data within the Security Onion platform.

Sources: [salt/telegraf/etc/telegraf.conf](), [salt/zeek/enabled.sls]()

---

# Page: Suricata Configuration

# Suricata Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/zeek/init.sls](pillar/zeek/init.sls)
- [salt/global/defaults.yaml](salt/global/defaults.yaml)
- [salt/global/soc_global.yaml](salt/global/soc_global.yaml)
- [salt/pcap/init.sls](salt/pcap/init.sls)
- [salt/sensoroni/disabled.sls](salt/sensoroni/disabled.sls)
- [salt/sensoroni/enabled.sls](salt/sensoroni/enabled.sls)
- [salt/sensoroni/map.jinja](salt/sensoroni/map.jinja)
- [salt/sensoroni/sostatus.sls](salt/sensoroni/sostatus.sls)
- [salt/soc/init.sls](salt/soc/init.sls)
- [salt/strelka/init.sls](salt/strelka/init.sls)
- [salt/suricata/classification/classification.config](salt/suricata/classification/classification.config)
- [salt/suricata/config.sls](salt/suricata/config.sls)
- [salt/suricata/defaults.yaml](salt/suricata/defaults.yaml)
- [salt/suricata/disabled.sls](salt/suricata/disabled.sls)
- [salt/suricata/enabled.sls](salt/suricata/enabled.sls)
- [salt/suricata/files/threshold.conf](salt/suricata/files/threshold.conf)
- [salt/suricata/init.sls](salt/suricata/init.sls)
- [salt/suricata/map.jinja](salt/suricata/map.jinja)
- [salt/suricata/pcap.sls](salt/suricata/pcap.sls)
- [salt/suricata/soc_suricata.yaml](salt/suricata/soc_suricata.yaml)
- [salt/suricata/sostatus.sls](salt/suricata/sostatus.sls)
- [salt/suricata/suricata_mdengine.yaml](salt/suricata/suricata_mdengine.yaml)
- [salt/suricata/tools/sbin/so-suricata-reload-rules](salt/suricata/tools/sbin/so-suricata-reload-rules)
- [salt/vars/sensor.map.jinja](salt/vars/sensor.map.jinja)
- [salt/zeek/config.map.jinja](salt/zeek/config.map.jinja)
- [salt/zeek/defaults.yaml](salt/zeek/defaults.yaml)
- [salt/zeek/files/local.zeek.jinja](salt/zeek/files/local.zeek.jinja)
- [salt/zeek/files/networks.cfg.jinja](salt/zeek/files/networks.cfg.jinja)
- [salt/zeek/files/node.cfg.jinja](salt/zeek/files/node.cfg.jinja)
- [salt/zeek/files/zeekctl.cfg.jinja](salt/zeek/files/zeekctl.cfg.jinja)
- [salt/zeek/init.sls](salt/zeek/init.sls)
- [salt/zeek/policy/securityonion/communityid.zeek](salt/zeek/policy/securityonion/communityid.zeek)
- [salt/zeek/policy/securityonion/file-extraction/extract.zeek](salt/zeek/policy/securityonion/file-extraction/extract.zeek)

</details>



This document explains how Suricata is configured and used for intrusion detection in Security Onion. It covers enabling/disabling Suricata, configuration files, rule management, performance monitoring, and integration with other Security Onion components.

For information about Zeek configuration, see [Zeek Configuration](#6.1). For information about PCAP configuration, see [PCAP Configuration](#6.3).

## Suricata in Security Onion Architecture

Suricata is one of the core network security monitoring tools in Security Onion. It works alongside Zeek and PCAP capture to provide comprehensive network traffic analysis and intrusion detection capabilities.

### Suricata in the Security Onion Data Flow

```mermaid
graph TD
    A["Network Traffic"] --> B["Suricata"]
    A --> C["Zeek"]
    A --> D["PCAP Capture"]
    
    B --> E["Alerts & Events"]
    B --> F["Network Statistics"]
    
    E --> G["Logstash"]
    F --> H["Telegraf"]
    
    G --> I["Elasticsearch"]
    H --> J["InfluxDB"]
    
    I --> K["Kibana & SOC Interface"]
    J --> L["Metrics Dashboards"]
```

Sources: 
- [salt/suricata/init.sls:6-18]()
- [salt/zeek/init.sls:6-17]()
- [salt/pcap/init.sls:9-17]()

## Enabling and Disabling Suricata

Suricata can be enabled or disabled through Security Onion's configuration system using SaltStack. The state of Suricata is determined by configuration settings and the role of the node.

### Suricata Enablement Logic

```mermaid
flowchart TD
    A["Security Onion Node"] --> B{"Is Suricata Enabled?"}
    B -->|"Yes"| C{"Node Role = so-import?"}
    B -->|"No"| D["Apply suricata.disabled"]
    C -->|"Yes"| E["Apply suricata.config and suricata.disabled"]
    C -->|"No"| F["Apply suricata.enabled"]
```

The enablement logic is implemented in the Salt states:

```yaml
include:
  - suricata.pcap
{% if SURICATAMERGED.enabled and GLOBALS.role != 'so-import' %}
  - suricata.enabled
{% elif GLOBALS.role == 'so-import' %}
  - suricata.config
  - suricata.disabled
{% else %}
  - suricata.disabled
{% endif %}
```

Sources:
- [salt/suricata/init.sls:9-18]()

## Deployment Configuration

When Suricata is enabled, Security Onion deploys it as a Docker container. The container configuration is managed by SaltStack, similar to how Zeek and other components are deployed.

### Metadata Engine Configuration

Security Onion can be configured to use either Zeek or Suricata as the primary metadata engine. This is controlled by the `GLOBALS.md_engine` setting. When Suricata is set as the metadata engine (`SURICATA`), Zeek is automatically disabled:

```yaml
include:
{% if ZEEKMERGED.enabled and GLOBALS.role != 'so-import' and GLOBALS.md_engine != 'SURICATA' %}
  - zeek.enabled
{% elif GLOBALS.role == 'so-import' %}
  - zeek.config
  - zeek.disabled
{% else %}
  - zeek.disabled
{% endif %}
```

Sources:
- [salt/zeek/init.sls:9-17]()

## Performance Monitoring

Suricata performance is monitored through Telegraf, which collects metrics and sends them to InfluxDB for storage and visualization.

### Suricata Metrics Collection

The primary script for monitoring Suricata performance is `suriloss.sh`, which tracks packet loss statistics. This script is automatically included in the Telegraf configuration for appropriate node types:

| Node Type | Suricata Loss Monitoring |
|-----------|--------------------------|
| Standalone | Enabled |
| Eval | Enabled |
| Sensor | Enabled |
| Heavy Node | Enabled |
| Manager | Not applicable |
| Search Node | Not applicable |
| Import | Not applicable |

```mermaid
graph TD
    A["Suricata Process"] --> B["suriloss.sh Script"]
    B --> C["Telegraf Agent"]
    C --> D["InfluxDB"]
    D --> E["Metrics Dashboards"]
```

The Telegraf agent runs these scripts at configured intervals to collect metrics:

```yaml
[[inputs.exec]]
   commands = [
      "/scripts/suriloss.sh"
      # other scripts
   ]
  data_format = "influx"
  timeout = "15s"
```

Sources:
- [salt/telegraf/defaults.yaml:22-75]()
- [salt/telegraf/map.jinja:10-24]()
- [salt/telegraf/etc/telegraf.conf:292-302]()

## Integration with Other Components

Suricata integrates with multiple components in the Security Onion ecosystem:

1. **Logstash**: Processes Suricata alerts and events
2. **Elasticsearch**: Stores indexed Suricata data
3. **Kibana/SOC Interface**: Provides visualization and analysis tools
4. **Telegraf/InfluxDB**: Monitors Suricata performance metrics

### Component Relationship Diagram

```mermaid
graph TD
    subgraph "Network Security Monitoring"
        A["Suricata"] 
        B["Zeek"]
        C["PCAP Capture"]
    end
    
    subgraph "Data Processing"
        D["Logstash"]
    end
    
    subgraph "Storage"
        E["Elasticsearch"]
        F["InfluxDB"]
    end
    
    subgraph "Visualization"
        G["Kibana"]
        H["SOC Interface"]
        I["Metrics Dashboards"]
    end
    
    A --> D
    B --> D
    D --> E
    E --> G
    E --> H
    
    A --> J["Telegraf"]
    J --> F
    F --> I
```

Sources:
- [salt/telegraf/etc/telegraf.conf:73-86]()
- [salt/telegraf/enabled.sls:17-87]()

## BPF Filtering

Like Zeek, Suricata can be configured with Berkeley Packet Filters (BPF) to filter network traffic. The BPF compilation process is similar to how it's done for other components:

1. BPF expressions are specified in configuration
2. The `so-bpf-compile` script compiles these expressions
3. The compiled filter is passed to Suricata

If BPF compilation fails, the system logs an error and discards the specified BPF:

```yaml
bpfcompilationfailure:
  test.configurable_test_state:
   - changes: False
   - result: False
   - comment: "BPF Compilation Failed - Discarding Specified BPF"
```

Sources:
- [salt/pcap/config.sls:43-55]()
- Inferred from Zeek configuration in [salt/zeek/config.sls:154-177]()

## Troubleshooting

Common Suricata issues in Security Onion can be monitored and troubleshooted using the following approaches:

1. **Packet Loss**: The `suriloss.sh` script monitors packet loss. Persistent high packet loss may indicate inadequate resources or misconfiguration.

2. **Container Status**: Use `so-status` to check if the Suricata container is running properly.

3. **Logs**: Examine Suricata logs for errors or warnings:
   - Docker container logs
   - Suricata internal logs
   - System logs

4. **Performance Metrics**: Review metrics in the Security Onion interface to identify potential performance bottlenecks.

Sources:
- [salt/telegraf/defaults.yaml:22-75]()
- [salt/telegraf/scripts references in salt/telegraf/config.sls:35-46]()

## Conclusion

Suricata is a critical component in Security Onion's network security monitoring capabilities. Its configuration is managed through SaltStack, and its performance is monitored through Telegraf. Understanding how Suricata is configured and integrated with other components is essential for effective network security monitoring with Security Onion.

---

# Page: PCAP and File Analysis (Strelka)

# PCAP and File Analysis (Strelka)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/zeek/init.sls](pillar/zeek/init.sls)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/pcap/init.sls](salt/pcap/init.sls)
- [salt/soc/init.sls](salt/soc/init.sls)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)
- [salt/strelka/init.sls](salt/strelka/init.sls)
- [salt/suricata/init.sls](salt/suricata/init.sls)
- [salt/vars/sensor.map.jinja](salt/vars/sensor.map.jinja)
- [salt/zeek/config.map.jinja](salt/zeek/config.map.jinja)
- [salt/zeek/defaults.yaml](salt/zeek/defaults.yaml)
- [salt/zeek/files/local.zeek.jinja](salt/zeek/files/local.zeek.jinja)
- [salt/zeek/files/networks.cfg.jinja](salt/zeek/files/networks.cfg.jinja)
- [salt/zeek/files/node.cfg.jinja](salt/zeek/files/node.cfg.jinja)
- [salt/zeek/files/zeekctl.cfg.jinja](salt/zeek/files/zeekctl.cfg.jinja)
- [salt/zeek/init.sls](salt/zeek/init.sls)
- [salt/zeek/policy/securityonion/communityid.zeek](salt/zeek/policy/securityonion/communityid.zeek)
- [salt/zeek/policy/securityonion/file-extraction/extract.zeek](salt/zeek/policy/securityonion/file-extraction/extract.zeek)

</details>



This document describes PCAP storage and the Strelka file analysis system in Security Onion. PCAP provides full packet capture for forensic analysis, while Strelka performs deep file analysis using YARA rules and multiple scanners to identify malicious files extracted from network traffic.

## Overview

Security Onion implements two key capabilities for preserving and analyzing network artifacts:

1. **PCAP Storage**: Captures full packet data using either Stenographer or Suricata as the PCAP engine
2. **File Analysis**: Extracts files from network traffic (via Zeek or Suricata) and analyzes them through the Strelka platform

These systems work together to provide comprehensive visibility into network activity and file-based threats.

## Architecture

The following diagram shows how PCAP storage and file analysis integrate:

```mermaid
graph TB
    NetworkTraffic["Network Traffic"]
    
    subgraph "PCAP Capture"
        Stenographer["Stenographer<br/>(PCAP Engine)"]
        SuricataPCAP["Suricata<br/>(Alternative PCAP Engine)"]
        PCAPStorage["/nsm/pcap"]
        PCAPIndex["/nsm/pcapindex"]
    end
    
    subgraph "File Extraction"
        Zeek["Zeek<br/>File Extraction"]
        SuricataExtract["Suricata<br/>File Extraction"]
        ZeekExtracted["/nsm/zeek/extracted"]
    end
    
    subgraph "Strelka File Analysis"
        Coordinator["strelka-coordinator"]
        Gatekeeper["strelka-gatekeeper"]
        Frontend["strelka-frontend"]
        Backend["strelka-backend"]
        Manager["strelka-manager"]
        Filestream["strelka-filestream"]
    end
    
    subgraph "Analysis Rules"
        TasteYARA["taste.yara<br/>File Type Detection"]
        CustomYARA["/nsm/rules/yara<br/>Custom Rules"]
    end
    
    NetworkTraffic --> Stenographer
    NetworkTraffic --> SuricataPCAP
    NetworkTraffic --> Zeek
    NetworkTraffic --> SuricataExtract
    
    Stenographer --> PCAPStorage
    Stenographer --> PCAPIndex
    SuricataPCAP --> PCAPStorage
    
    Zeek --> ZeekExtracted
    SuricataExtract --> ZeekExtracted
    
    ZeekExtracted --> Filestream
    Filestream --> Coordinator
    Coordinator --> Gatekeeper
    Gatekeeper --> Frontend
    Frontend --> Backend
    
    Backend --> TasteYARA
    Backend --> CustomYARA
    
    Manager -.manages.-> Backend
```

Sources: [salt/pcap/init.sls:1-42](), [salt/zeek/policy/securityonion/file-extraction/extract.zeek:1-65](), [salt/strelka/init.sls:1-44](), [salt/strelka/backend/files/taste/taste.yara:1-749]()

## PCAP Storage

Security Onion supports two PCAP capture engines, selectable via the `GLOBALS.pcap_engine` configuration:

### PCAP Engine Selection

| Engine | Description | User ID |
|--------|-------------|---------|
| `STENOGRAPHER` | Default engine, uses Stenographer for packet capture | 941 |
| `SURICATA` | Alternative engine, uses Suricata for PCAP | 939 |

The engine choice determines which service captures full packets and which user owns the PCAP directories.

Sources: [salt/pcap/init.sls:22-28]()

### Directory Structure

| Directory | Purpose | Owner |
|-----------|---------|-------|
| `/nsm/pcap` | Main storage for packet capture data | 941 (Stenographer) or 939 (Suricata) |
| `/nsm/pcapout` | Output directory for extracted PCAP files | 939 (socore) |

The `/nsm/pcap` directory exists regardless of which PCAP engine is enabled, to support access to historical data from either engine.

Sources: [salt/pcap/init.sls:29-42]()

### Enabling PCAP Capture

PCAP capture is controlled through Salt pillar configuration. When disabled, PCAP directories remain accessible for historical data retrieval:

```yaml
pcap:
  enabled: True  # Set to False to disable capture
```

Sources: [salt/pcap/init.sls:10-17]()

## File Extraction from Network Traffic

Files are extracted from network traffic by Zeek and Suricata, then staged for analysis by Strelka.

### Zeek File Extraction

Zeek extracts files matching specific MIME types and stages them through a multi-step process:

```mermaid
flowchart TD
    NetworkFile["File in Network Traffic"]
    Sniff["file_sniff Event<br/>Check MIME Type"]
    WhiteList["_mime_whitelist Table"]
    Extract["Files::ANALYZER_EXTRACT"]
    Staging["/nsm/zeek/extracted/<br/>source-id.ext"]
    Validate["file_state_remove Event<br/>Check MD5, Bytes, Timeout"]
    Complete["/nsm/zeek/extracted/complete/<br/>source-id-md5.ext"]
    Delete["Delete Incomplete File"]
    
    NetworkFile --> Sniff
    Sniff --> WhiteList
    WhiteList -->|Match| Extract
    Extract --> Staging
    Staging --> Validate
    Validate -->|Valid| Complete
    Validate -->|Invalid| Delete
```

File extraction configuration in Zeek specifies MIME types to extract:

| MIME Type | Category | Extension |
|-----------|----------|-----------|
| `application/x-dosexec` | Executable | exe |
| `application/pdf` | Document | pdf |
| `application/msword` | Document | doc |
| `application/vnd.openxmlformats-officedocument.*` | Office Document | doc |

Only files that complete successfully (with valid MD5, no missing bytes, no timeout) are moved to the `complete/` directory for Strelka processing.

Sources: [salt/zeek/policy/securityonion/file-extraction/extract.zeek:1-64](), [salt/zeek/defaults.yaml:88-127]()

### File Extraction Configuration

The file extraction prefix and size limit are configured in Zeek policy:

- `FileExtract::prefix`: `/nsm/zeek/extracted/` (staging directory)
- `FileExtract::default_limit`: 9000000 bytes (9 MB default limit)

Sources: [salt/zeek/policy/securityonion/file-extraction/extract.zeek:1-4]()

## Strelka File Analysis System

Strelka is a distributed file analysis platform that scans extracted files using multiple scanners and YARA rules. The system consists of six containerized components.

### Strelka Components

```mermaid
graph TB
    subgraph "File Input"
        Filestream["strelka-filestream<br/>Watches /nsm/zeek/extracted/complete"]
    end
    
    subgraph "Task Distribution"
        Coordinator["strelka-coordinator<br/>Receives File Metadata"]
        Gatekeeper["strelka-gatekeeper<br/>Manages Task Queue"]
    end
    
    subgraph "Analysis Execution"
        Frontend["strelka-frontend<br/>Coordinates Scanners"]
        Backend["strelka-backend<br/>Executes Scanners & YARA"]
    end
    
    subgraph "Management"
        Manager["strelka-manager<br/>YARA Rule Updates"]
    end
    
    Filestream -->|File Path| Coordinator
    Coordinator -->|Task| Gatekeeper
    Gatekeeper -->|Distribute| Frontend
    Frontend -->|Scan Request| Backend
    Manager -.syncs.-> Backend
```

Each component is enabled/disabled independently through Salt configuration:

```yaml
strelka:
  coordinator:
    enabled: True
  gatekeeper:
    enabled: True
  frontend:
    enabled: True
  backend:
    enabled: True
  manager:
    enabled: True
  filestream:
    enabled: True
```

Sources: [salt/strelka/init.sls:1-44]()

### Component Roles

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `strelka-filestream` | Monitors file extraction directory, sends files to coordinator | Watches `/nsm/zeek/extracted/complete` |
| `strelka-coordinator` | Receives file submission requests | Network listener |
| `strelka-gatekeeper` | Manages task queuing and distribution | Task queue manager |
| `strelka-frontend` | Orchestrates scanner execution | Scanner coordinator |
| `strelka-backend` | Executes file scanners and YARA rules | Scanner engine |
| `strelka-manager` | Synchronizes YARA rules to backend nodes | Rule management |

Sources: [salt/strelka/init.sls:9-43]()

### Backend Configuration

The Strelka backend performs the actual file analysis and is configured through three main files:

| File | Purpose | Location |
|------|---------|----------|
| `backend.yaml` | Scanner configuration, limits, logging | `/opt/so/conf/strelka/backend/backend.yaml` |
| `logging.yaml` | Backend logging configuration | `/opt/so/conf/strelka/backend/logging.yaml` |
| `passwords.dat` | Common passwords for archive extraction | `/opt/so/conf/strelka/backend/passwords.dat` |

Sources: [salt/strelka/backend/config.sls:14-43]()

## YARA Rules for File Analysis

Strelka uses YARA rules to identify file types and detect malicious patterns.

### Taste Rules (File Type Detection)

The `taste.yara` file contains rules for identifying file types based on magic bytes and headers. These rules categorize files before deeper analysis:

```mermaid
graph LR
    File["Extracted File"] --> Taste["taste.yara"]
    
    Taste --> Archive["Archive Type<br/>7zip, rar, zip, tar, etc."]
    Taste --> Document["Document Type<br/>PDF, Office, RTF, etc."]
    Taste --> Executable["Executable Type<br/>PE, ELF, Mach-O, etc."]
    Taste --> Compressed["Compressed Type<br/>gzip, bzip2, xz, etc."]
    Taste --> Email["Email Type<br/>MIME, TNEF, etc."]
    Taste --> Script["Script Type<br/>JavaScript, VB, Batch, etc."]
    Taste --> Image["Image Type<br/>PNG, JPEG, GIF, etc."]
```

Example taste rules:

| Rule Name | File Type | Detection |
|-----------|-----------|-----------|
| `pdf_file` | PDF Document | `uint32(0) == 0x46445025` (magic bytes "%PDF") |
| `zip_file` | ZIP Archive | `uint32(0) == 0x04034B50` (PK header) |
| `mz_file` | DOS/Windows Executable | `uint16(0) == 0x5A4D` (MZ header) |
| `elf_file` | Linux Executable | `uint32(0) == 0x464C457F` (ELF magic) |

Sources: [salt/strelka/backend/files/taste/taste.yara:1-749]()

### Custom YARA Rules

Custom YARA rules for malware detection are stored in `/nsm/rules/yara`. The Strelka manager component synchronizes these rules to backend nodes.

Directory structure:

```
/nsm/rules/yara/
  ├── (custom rule files)
  └── (synchronized from manager)
```

Sources: [salt/manager/init.sls:187-192]()

### YARA Rule Synchronization

The manager node maintains YARA rules and synchronizes them to backend nodes:

| Directory | Purpose | Owner |
|-----------|---------|-------|
| `/nsm/rules/yara` | YARA rule storage | socore (939:939) |
| `/opt/so/log/yarasync` | YARA sync logs | socore (939:939) |

Sources: [salt/manager/init.sls:57-64](), [salt/manager/init.sls:187-192]()

## File Analysis Workflow

The complete workflow from network traffic to file analysis results:

```mermaid
sequenceDiagram
    participant Network as Network Traffic
    participant Zeek as Zeek
    participant Staging as /nsm/zeek/extracted
    participant Complete as /nsm/zeek/extracted/complete
    participant Filestream as strelka-filestream
    participant Coordinator as strelka-coordinator
    participant Backend as strelka-backend
    participant YARA as YARA Rules
    participant ES as Elasticsearch
    
    Network->>Zeek: File transfer detected
    Zeek->>Zeek: Check MIME type whitelist
    Zeek->>Staging: Extract file (source-id.ext)
    Zeek->>Zeek: Validate (MD5, bytes, timeout)
    Zeek->>Complete: Move complete file (source-id-md5.ext)
    
    Filestream->>Complete: Watch for new files
    Filestream->>Coordinator: Submit file path
    Coordinator->>Backend: Analyze file
    Backend->>YARA: Scan with taste.yara
    Backend->>YARA: Scan with custom rules
    Backend->>Backend: Execute file scanners
    Backend->>ES: Index analysis results
```

Sources: [salt/zeek/policy/securityonion/file-extraction/extract.zeek:34-63](), [salt/strelka/init.sls:1-44]()

## Monitoring

The PCAP system includes monitoring to ensure proper operation:

### Telegraf Scripts

Specific scripts monitor the health and performance of the PCAP subsystem:

- `stenoloss.sh`: Monitors for packet capture loss, detecting when packets are dropped
- `oldpcap.sh`: Identifies old PCAP files that may need attention for data retention

These scripts run periodically via Telegraf and report metrics to InfluxDB.

Sources: [salt/telegraf/defaults.yaml:12-116](), [salt/telegraf/etc/telegraf.conf:279-308]()

### Status Integration

The PCAP system integrates with Security Onion's status monitoring system:

```mermaid
flowchart TD
    A["PCAP Enabled"] --> B["Add so-steno to so-status"]
    C["PCAP Disabled"] --> D["Remove so-steno from so-status"]
```

This integration allows administrators to monitor the Stenographer service status through the standard Security Onion status interface.

Sources: [salt/pcap/enabled.sls:51-54]()

## Integration with Other Components

The PCAP system integrates with other Security Onion components:

### Suricata Integration

Suricata can reference PCAP data for deeper analysis of detected threats.

Sources: [salt/suricata/init.sls:10]()

### Zeek Integration

Zeek can analyze captured packets for network security monitoring and protocol analysis.

Sources: [salt/zeek/policy/securityonion/file-extraction/extract.zeek:1-63]()

## Summary

The PCAP configuration in Security Onion provides flexible packet capture capabilities through Stenographer. By configuring directories, permissions, BPF filters, and container settings, you can customize the packet capture system to meet your specific requirements. The integrated monitoring ensures reliable operation and helps identify potential issues with packet loss or storage.

Sources: [salt/pcap/init.sls:1-34](), [salt/pcap/config.sls:1-103](), [salt/pcap/enabled.sls:1-63]()

---

# Page: SOC Web Interface

# SOC Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/soc/config.sls](salt/soc/config.sls)
- [salt/soc/defaults.yaml](salt/soc/defaults.yaml)
- [salt/soc/enabled.sls](salt/soc/enabled.sls)
- [salt/soc/files/soc/detections_custom_repo_template_readme.jinja](salt/soc/files/soc/detections_custom_repo_template_readme.jinja)
- [salt/soc/files/soc/so-detections-backup.py](salt/soc/files/soc/so-detections-backup.py)
- [salt/soc/files/soc/so-detections-backup_test.py](salt/soc/files/soc/so-detections-backup_test.py)
- [salt/soc/merged.map.jinja](salt/soc/merged.map.jinja)
- [salt/soc/soc_soc.yaml](salt/soc/soc_soc.yaml)
- [salt/suricata/files/so_extraction.rules](salt/suricata/files/so_extraction.rules)
- [salt/suricata/files/so_filters.rules](salt/suricata/files/so_filters.rules)

</details>



The Security Onion Console (SOC) web interface is the primary user interface for Security Onion. It provides a centralized web-based dashboard for accessing security data, managing alerts, hunting for threats, and configuring the Security Onion system. This document describes the architecture, components, and configuration options of the SOC web interface.

## Architecture Overview

The SOC web interface is served through NGINX which acts as a reverse proxy. The interface communicates with various backend services including Elasticsearch, Salt, Kratos (authentication), and Kibana to provide a comprehensive security monitoring platform.

### Component Architecture

```mermaid
graph TD
    User["Browser Client"] --> NGINX["NGINX Reverse Proxy"]
    NGINX --> SOC_Server["SOC Web Server (port 9822)"]
    NGINX --> Kratos["Kratos Authentication"]
    NGINX --> Kibana["Kibana Dashboards"]
    NGINX --> Navigator["ATT&CK Navigator"]
    NGINX --> CyberChef["CyberChef Tool"]
    
    SOC_Server --> ElasticAPI["Elasticsearch API"]
    SOC_Server --> SaltAPI["Salt API"]
    
    subgraph "SOC Features"
        SOC_Server --> Hunt["Hunt Interface"]
        SOC_Server --> Alerts["Alert Management"]
        SOC_Server --> Cases["Case Management"]
        SOC_Server --> Config["Configuration UI"]
        SOC_Server --> Detections["Detection Rules"]
    end
    
    ElasticAPI --> SecurityData["Security Event Data"]
```

Sources:
- `salt/nginx/etc/nginx.conf:184-212`
- `salt/nginx/enabled.sls:105-168`
- `salt/soc/merged.map.jinja:1-118`

### Network Flow

```mermaid
sequenceDiagram
    participant User as Browser
    participant NGINX as NGINX Reverse Proxy
    participant Auth as Kratos Auth
    participant SOC as SOC Web Server
    participant ES as Elasticsearch
    
    User->>NGINX: HTTPS Request
    NGINX->>Auth: Auth Request (/auth/sessions/whoami)
    
    alt Not Authenticated
        Auth->>NGINX: 401 Unauthorized
        NGINX->>User: Redirect to Login
        User->>NGINX: Submit Credentials
        NGINX->>Auth: Forward Auth Request
        Auth->>NGINX: Set Session Cookie
    end
    
    Auth->>NGINX: User ID
    NGINX->>SOC: Forward Request with User ID Header
    
    alt API Request
        SOC->>ES: Query Data
        ES->>SOC: Return Results
    end
    
    SOC->>NGINX: Response
    NGINX->>User: Render Web Interface
```

Sources:
- `salt/nginx/etc/nginx.conf:198-211`
- `salt/nginx/etc/nginx.conf:214-238`

## Authentication and Authorization

The SOC web interface uses Kratos for authentication and session management. The authentication flow is handled through NGINX, which acts as a reverse proxy between users and the authentication service.

### Authentication Flow

1. When a user attempts to access a protected resource, NGINX sends an authentication request to Kratos
2. If the user is not authenticated, they are redirected to the login page
3. After successful authentication, Kratos sets a session cookie
4. NGINX includes the user ID in requests to the SOC server
5. The SOC server uses the user ID to enforce authorization rules

The system can be configured to require Two-Factor Authentication (2FA) using Time-based One-Time Passwords (TOTP) by enabling the `forceUserOtp` setting.

Sources:
- `salt/nginx/etc/nginx.conf:198-211`
- `salt/nginx/etc/nginx.conf:214-238`
- `salt/soc/soc_soc.yaml:113-116`

### Security Features

The NGINX configuration includes several security features:

- TLS 1.2 and 1.3 support with strong cipher suites
- Security headers (Content-Security-Policy, X-Frame-Options, etc.)
- Rate limiting for login attempts to prevent brute force attacks

```
Rate Limiting Configuration:
- Burst: 12 requests
- Rate: 20 requests per minute
```

Sources:
- `salt/nginx/etc/nginx.conf:92-106`
- `salt/nginx/etc/nginx.conf:175-182`
- `salt/nginx/soc_nginx.yaml:34-41`

## Key Components

### Hunt Interface

The Hunt Interface is the core analysis tool in the SOC web interface, allowing analysts to search, filter, and analyze security events.

```mermaid
graph TD
    Hunt["Hunt Interface"] --> Query["Query Builder"]
    Hunt --> Results["Results Display"]
    Hunt --> GroupBy["Group By Function"]
    Hunt --> Actions["Event Actions"]
    
    Query --> ElasticSearch["Elasticsearch Query"]
    Results --> EventDetails["Event Details View"]
    GroupBy --> Aggregations["Elasticsearch Aggregations"]
    Actions --> PCAP["PCAP Viewer"]
    Actions --> CyberChef["CyberChef Analysis"]
    Actions --> VirusTotal["VirusTotal Lookup"]
    Actions --> Google["Google Search"]
    Actions --> Process["Process Tree Analysis"]
```

The Hunt Interface has configurable settings for:
- Items displayed per page
- Maximum events fetched per search
- Default time range
- Event fields to display for each event type

Sources:
- `salt/soc/defaults.yaml:7-101`
- `salt/soc/soc_soc.yaml:497-510`

### Alert Management

The Alert Management interface displays security alerts generated by detection rules (Sigma, Suricata, etc.). It provides features for:

- Viewing and filtering alerts
- Acknowledging and escalating alerts
- Adding alerts to cases
- Pivoting to the Hunt Interface for deeper analysis

Sources:
- `salt/soc/soc_soc.yaml:136-229`

### Case Management

The Case Management system allows analysts to create and track security incidents. Features include:

- Creating cases with title, description, and priority
- Adding events and alerts to cases
- Attaching observables (IPs, domains, hashes, etc.)
- Tracking case status and assignment

The case management system can be configured to use either the built-in SOC case management or Elastic Cases by modifying the `casesEnabled` setting.

Sources:
- `salt/soc/merged.map.jinja:19-36`
- `salt/soc/soc_soc.yaml:306-308`

### Configuration Interface

The Configuration Interface provides a UI for managing Security Onion settings. It communicates with the Salt API to apply configuration changes to the system.

Sources:
- `salt/soc/soc_soc.yaml:350-359`

## Event Actions

The SOC web interface supports a variety of actions that can be performed on events. These actions are configurable and can include:

| Action Name | Description | Icon | Function |
|-------------|-------------|------|----------|
| Hunt | Search for related events | fa-crosshairs | Open Hunt interface with a query for the selected value |
| Add to Case | Add event to a case | fa-briefcase | Open dialog to add to existing case or create new case |
| Correlate | Find related events by ID | fa-magnifying-glass-arrow-right | Search for events with matching IDs |
| PCAP | View packet capture | fa-stream | Fetch and display PCAP data |
| CyberChef | Analyze data with CyberChef | fa-bread-slice | Send data to CyberChef for analysis |
| Google | Search Google | fab fa-google | Open Google search for the selected value |
| VirusTotal | Look up in VirusTotal | fa-external-link-alt | Search VirusTotal for the selected value |
| Process Info | View process details | fa-person-running | Search for events related to a process |

Actions can be configured in the SOC settings, and custom actions can be added as needed.

Sources:
- `salt/soc/defaults.yaml:7-101`
- `salt/soc/soc_soc.yaml:62-92`

## Event Fields Configuration

The SOC web interface has configurable event fields for different event types. This allows administrators to specify which fields are displayed for each type of security event.

For example, DNS events display the following fields by default:
- Timestamp
- Event dataset
- Source IP and port
- Destination IP and port
- Network transport
- DNS query name and type
- DNS response code
- Unique identifiers

This configuration is extensively defined in the defaults.yaml file, with over 100 different event types specified.

Sources:
- `salt/soc/defaults.yaml:105-846`

## Customization Options

The SOC web interface supports several customization options:

### Login Banner
A custom markdown-formatted message can be displayed on the login page using the `banner__md` configuration.

Sources:
- `salt/soc/soc_soc.yaml:12-18`

### Overview Page
The overview page can be customized with markdown-formatted content using the `motd__md` configuration.

Sources:
- `salt/soc/soc_soc.yaml:19-25`

### Custom JavaScript
Custom JavaScript code can be added to extend the UI behavior using the `custom__js` configuration.

Sources:
- `salt/soc/soc_soc.yaml:26-32`

### Custom Roles
Role and permission mappings can be customized through the `custom_roles` configuration.

Sources:
- `salt/soc/soc_soc.yaml:33-39`

## Integration with External Tools

The SOC web interface integrates with several external tools:

### CyberChef
CyberChef is integrated for data analysis and manipulation. Users can send event data directly to CyberChef for processing.

Sources:
- `salt/nginx/etc/nginx.conf:271-280`
- `salt/soc/defaults.yaml:45-50`

### ATT&CK Navigator
The MITRE ATT&CK Navigator is integrated to map security events to the MITRE ATT&CK framework. This integration helps analysts understand the tactics and techniques used in security incidents.

Sources:
- `salt/nginx/etc/nginx.conf:282-291`
- `salt/nginx/files/navigator_config.json:1-90`

### Kibana
Kibana provides advanced data visualization and dashboards. The SOC web interface includes integration with Kibana for accessing these features.

Sources:
- `salt/nginx/etc/nginx.conf:342-358`

## Performance and Scaling

The SOC web interface includes several features to optimize performance:

- Configurable API timeout values
- Cache duration settings
- Limiting the number of events fetched per search
- Asynchronous processing for large operations

For operations that affect large numbers of events (exceeding the `asyncThreshold` value), the system performs updates in the background to prevent UI timeouts.

Sources:
- `salt/soc/soc_soc.yaml:309-332`
- `salt/soc/soc_soc.yaml:464-481`

## Deployment Architecture

The SOC web interface is deployed as a Docker container named `so-nginx` running on the manager node. The NGINX configuration proxies requests to the SOC server and other services based on the URL path.

In a distributed deployment, NGINX also handles cross-node communication, forwarding requests to the appropriate services based on their location in the grid.

Sources:
- `salt/nginx/enabled.sls:105-168`
- `salt/nginx/etc/nginx.conf:1-406`

## Conclusion

The SOC web interface provides a comprehensive platform for security monitoring, analysis, and response. Its modular architecture, extensive configuration options, and integration with external tools make it a powerful solution for security operations centers. Administrators can customize the interface to match their organization's needs and workflows, while analysts can use its features to efficiently detect and respond to security incidents.

---

# Page: SOC Configuration and Features

# SOC Configuration and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/soc/config.sls](salt/soc/config.sls)
- [salt/soc/defaults.yaml](salt/soc/defaults.yaml)
- [salt/soc/enabled.sls](salt/soc/enabled.sls)
- [salt/soc/files/soc/detections_custom_repo_template_readme.jinja](salt/soc/files/soc/detections_custom_repo_template_readme.jinja)
- [salt/soc/files/soc/so-detections-backup.py](salt/soc/files/soc/so-detections-backup.py)
- [salt/soc/files/soc/so-detections-backup_test.py](salt/soc/files/soc/so-detections-backup_test.py)
- [salt/soc/merged.map.jinja](salt/soc/merged.map.jinja)
- [salt/soc/soc_soc.yaml](salt/soc/soc_soc.yaml)
- [salt/suricata/files/so_extraction.rules](salt/suricata/files/so_extraction.rules)
- [salt/suricata/files/so_filters.rules](salt/suricata/files/so_filters.rules)

</details>



## Purpose and Scope

This document describes the Security Onion Console (SOC) configuration system, including its hierarchical configuration model, authentication modules, user interface customization options, role-based access control, and feature settings. For information about SOC's event field mapping system specifically, see [Event Field Mapping](#8.2). For details about SOC's integration with detection engines, see [Detection Engines](#8.3).

## Configuration Architecture

The SOC configuration system uses a multi-layered approach that merges default settings, global pillars, and node-specific pillars through Salt's Jinja templating system.

### Configuration Merge Hierarchy

```mermaid
graph TD
    defaults["defaults.yaml<br/>Base Configuration"]
    soc_yaml["soc_soc.yaml<br/>UI Metadata"]
    global["Global Pillar<br/>System-Wide Settings"]
    node["Node Pillar<br/>Node-Specific"]
    
    merge["merged.map.jinja<br/>Configuration Merge"]
    
    soc_json["soc.json<br/>Runtime Configuration"]
    container["so-soc Container<br/>Docker Service"]
    
    defaults --> merge
    soc_yaml --> merge
    global --> merge
    node --> merge
    
    merge --> soc_json
    soc_json --> container
    
    style merge fill:#f9f9f9
    style soc_json fill:#e8e8e8
```

**Sources:** [salt/soc/defaults.yaml:1-1374](), [salt/soc/soc_soc.yaml:1-538](), [salt/soc/merged.map.jinja:1-213]()

### Configuration Files and Locations

| File Path | Purpose | User/Group | Mode |
|-----------|---------|------------|------|
| `/opt/so/conf/soc/soc.json` | Main SOC configuration | 939:939 | 600 |
| `/opt/so/conf/soc/banner.md` | Login page banner | 939:939 | 600 |
| `/opt/so/conf/soc/motd.md` | Overview page content | 939:939 | 600 |
| `/opt/so/conf/soc/custom.js` | Custom JavaScript | 939:939 | 600 |
| `/opt/so/conf/soc/custom_roles` | Custom RBAC roles | 939:939 | 600 |
| `/opt/so/conf/soc/soc_users_roles` | User role mappings | 939:939 | 600 |
| `/opt/so/conf/soc/soc_clients_roles` | API client role mappings | 939:939 | 600 |
| `/opt/so/conf/soc/analytics.js` | Telemetry tracking | 939:939 | 600 |

**Sources:** [salt/soc/config.sls:71-195](), [salt/soc/enabled.sls:26-59]()

### Configuration Generation Process

```mermaid
graph LR
    subgraph "Salt State Application"
        state_apply["Salt Highstate"]
        config_sls["soc/config.sls"]
        enabled_sls["soc/enabled.sls"]
    end
    
    subgraph "Template Rendering"
        jinja_template["soc.json.jinja<br/>Template File"]
        merge_map["merged.map.jinja<br/>Configuration Merge"]
    end
    
    subgraph "Runtime Files"
        soc_config["/opt/so/conf/soc/soc.json"]
        analytics["/opt/so/conf/soc/analytics.js"]
        motd["/opt/so/conf/soc/motd.md"]
        banner["/opt/so/conf/soc/banner.md"]
        custom_js["/opt/so/conf/soc/custom.js"]
    end
    
    subgraph "Container Mount"
        volume_mount["Docker Volume Bind"]
        soc_container["so-soc Container"]
    end
    
    state_apply --> config_sls
    state_apply --> enabled_sls
    
    config_sls --> jinja_template
    jinja_template --> merge_map
    merge_map --> soc_config
    
    config_sls --> analytics
    config_sls --> motd
    config_sls --> banner
    config_sls --> custom_js
    
    soc_config --> volume_mount
    analytics --> volume_mount
    motd --> volume_mount
    banner --> volume_mount
    custom_js --> volume_mount
    
    volume_mount --> soc_container
```

**Sources:** [salt/soc/config.sls:71-79](), [salt/soc/enabled.sls:38-50]()

## Core Configuration Settings

### Telemetry

The SOC telemetry system provides feature usage data to Security Onion developers via Google Analytics when enabled and the grid is not in airgap mode. This setting is controlled globally.

```yaml
soc:
  telemetryEnabled: true
```

When `telemetryEnabled` is `true` and the grid is not in airgap mode, the `analytics.js` file is mounted into the container:

```yaml
- /opt/so/conf/soc/analytics.js:/opt/sensoroni/html/js/analytics.js:ro
```

**Configuration Parameters:**
- **Path:** `soc.telemetryEnabled`
- **Type:** Boolean
- **Default:** `true`
- **Scope:** Global
- **UI Refresh Required:** Hard browser cache refresh needed after changes

**Sources:** [salt/soc/defaults.yaml:3](), [salt/soc/soc_soc.yaml:6-9](), [salt/soc/enabled.sls:42-44]()

### Logging Configuration

The SOC logging system writes to `/opt/so/log/soc/sensoroni-server.log` with configurable log levels.

```yaml
soc:
  config:
    logFilename: /opt/sensoroni/logs/sensoroni-server.log
    logLevel: info
```

**Allowed Log Levels:**
- `debug` - Detailed troubleshooting information
- `info` - Standard operational messages (default)
- `warn` - Warning messages
- `error` - Error messages only

**Sources:** [salt/soc/defaults.yaml:5-6](), [salt/soc/soc_soc.yaml:53-61]()

### License Key

Optional Security Onion license key unlocks enterprise features including:
- Subgrid management (Manager of Managers)
- Advanced notification alerters
- Additional detection rule packages

```yaml
soc:
  config:
    licenseKey: ""
```

**Configuration Parameters:**
- **Path:** `soc.config.licenseKey`
- **Type:** String
- **Default:** Empty
- **Scope:** Global

**Sources:** [salt/soc/soc_soc.yaml:49-52]()

## Actions System

The actions system allows users to perform operations from the SOC UI on hunt results, alerts, and other records. Actions are defined as a list with URLs that support variable substitution.

### Actions Configuration Structure

```mermaid
graph TB
    subgraph "Action Definition"
        name["name: actionHunt"]
        description["description: actionHuntHelp"]
        icon["icon: fa-crosshairs"]
        target["target: (blank or _blank)"]
        links["links: []<br/>URL templates"]
        categories["categories: []<br/>(hunt, alerts, dashboards)"]
        jsCall["jsCall: JS function name"]
        background["background: boolean<br/>XHR request"]
    end
    
    subgraph "Variable Substitution"
        field_value["{value} - Field value"]
        field_specific["{:field.name} - Specific field"]
        escape["{value|escape} - Escaped"]
        base64["{value|base64} - Base64 encoded"]
        gridId["{gridId} - Current grid ID"]
    end
    
    subgraph "Action Types"
        nav_action["Navigation Action<br/>Opens URL in target"]
        js_action["JavaScript Action<br/>Calls JS function"]
        xhr_action["XHR Action<br/>Background request"]
    end
    
    links --> nav_action
    jsCall --> js_action
    background --> xhr_action
```

**Sources:** [salt/soc/defaults.yaml:7-104](), [salt/soc/soc_soc.yaml:62-114]()

### Built-in Actions

#### Hunt Action

Performs a hunt query based on the selected field value:

```yaml
- name: actionHunt
  description: actionHuntHelp
  icon: fa-crosshairs
  target: ''
  links:
    - '/#/hunt?q="{value|escape}" | groupby event.module* ...'
```

**Sources:** [salt/soc/defaults.yaml:8-13]()

#### Add to Case Action

Adds events to a case via JavaScript call:

```yaml
- name: actionAddToCase
  description: actionAddToCaseHelp
  icon: fa-briefcase
  jsCall: openAddToCaseDialog
  categories:
    - hunt
    - alerts
    - dashboards
```

**Sources:** [salt/soc/defaults.yaml:14-21]()

#### Correlate Action

Correlates events using UIDs and community IDs:

```yaml
- name: actionCorrelate
  description: actionCorrelateHelp
  icon: fa-magnifying-glass-arrow-right
  target: ''
  links:
    - '/#/hunt?q=("{:log.id.fuid}" OR "{:log.id.uid}" OR "{:network.community_id}") ...'
    - '/#/hunt?q=("{:log.id.fuid}" OR "{:log.id.uid}") ...'
    - '/#/hunt?q=("{:log.id.fuid}" OR "{:network.community_id}") ...'
    # ... more correlation patterns
```

The correlate action defines multiple link patterns that are tried in order until a suitable one matches the available fields in the event.

**Sources:** [salt/soc/defaults.yaml:22-33]()

#### PCAP Action

Pivots to PCAP data for network events:

```yaml
- name: actionPcap
  description: actionPcapHelp
  icon: fa-stream
  target: ''
  links:
    - '/joblookup?esid={:soc_id}&time={:@timestamp}&gridId={gridId}'
    - '/joblookup?ncid={:network.community_id}&time={:@timestamp}&gridId={gridId}'
  categories:
    - hunt
    - alerts
    - dashboards
```

**Sources:** [salt/soc/defaults.yaml:34-44]()

#### Process Investigation Actions

Multiple actions for process-based investigations:

| Action | Description | Links To |
|--------|-------------|----------|
| `actionProcessInfo` | Single process events | `process.entity_id` |
| `actionProcessChildInfo` | Process and its children | `process.entity_id` OR `process.parent.entity_id` |
| `actionProcessAllInfo` | All process-related events | Recursive search on `process.entity_id` |
| `actionProcessAncestors` | Process ancestry tree | Uses `process.Ext.ancestry` field |

**Sources:** [salt/soc/defaults.yaml:69-92]()

#### External Actions

Actions that link to external services:

```yaml
- name: actionCyberChef
  target: _blank
  links:
    - '/cyberchef/#input={value|base64}'

- name: actionGoogle
  target: _blank
  links:
    - 'https://www.google.com/search?q={value}'

- name: actionVirusTotal
  target: _blank
  links:
    - 'https://www.virustotal.com/gui/search/{value}'
```

**Sources:** [salt/soc/defaults.yaml:45-62]()

### Action Propagation

Actions are propagated to multiple SOC client modules during configuration merge:

```mermaid
graph TD
    standard_actions["Standard Actions<br/>from defaults.yaml"]
    endgame_action["Endgame Action<br/>(if configured)"]
    
    merge["Configuration Merge"]
    
    hunt["client.hunt.actions"]
    dashboards["client.dashboards.actions"]
    job["client.job.actions"]
    alerts["client.alerts.actions"]
    cases["client.cases.actions"]
    detections["client.detections.actions"]
    
    standard_actions --> merge
    endgame_action --> merge
    
    merge --> hunt
    merge --> dashboards
    merge --> job
    merge --> alerts
    merge --> cases
    merge --> detections
```

**Sources:** [salt/soc/merged.map.jinja:169-200]()

## User Interface Customization

### Login Banner

Customize the login page with markdown-formatted messages:

```yaml
soc:
  files:
    soc:
      banner__md:
        title: Login Banner
        description: Customize the login page with a specific markdown-formatted message.
        file: True
        global: True
        syntax: md
```

**File Location:** `/opt/so/conf/soc/banner.md`  
**Mount Point:** `/opt/sensoroni/html/login/banner.md:ro`

**Sources:** [salt/soc/soc_soc.yaml:12-18](), [salt/soc/enabled.sls:46]()

### Overview Page (MOTD)

Customize the overview page with markdown content:

```yaml
soc:
  files:
    soc:
      motd__md:
        title: Overview Page
        description: Customize the overview page with specific markdown-formatted content.
        file: True
        global: True
        syntax: md
```

**File Location:** `/opt/so/conf/soc/motd.md`  
**Mount Point:** `/opt/sensoroni/html/motd.md:ro`

**Note:** Images can be used but must be hosted from another accessible host.

**Sources:** [salt/soc/soc_soc.yaml:19-25](), [salt/soc/enabled.sls:45]()

### Custom JavaScript

Extend SOC UI behavior with custom JavaScript code:

```yaml
soc:
  files:
    soc:
      custom__js:
        title: Custom Javascript
        description: Customize SOC UI behavior with custom Javascript code.
        file: True
        global: True
        advanced: True
```

**File Location:** `/opt/so/conf/soc/custom.js`  
**Mount Point:** `/opt/sensoroni/html/js/custom.js:ro`

**Warning:** Custom JavaScript not provided by Security Onion Solutions is unsupported and should be removed prior to requesting support or performing upgrades.

**Sources:** [salt/soc/soc_soc.yaml:26-32](), [salt/soc/enabled.sls:49]()

### Customization File Management

```mermaid
graph LR
    subgraph "Salt Template Sources"
        banner_src["salt://soc/files/soc/banner.md"]
        motd_src["salt://soc/files/soc/motd.md"]
        custom_src["salt://soc/files/soc/custom.js"]
    end
    
    subgraph "Configuration Directory"
        banner_file["/opt/so/conf/soc/banner.md"]
        motd_file["/opt/so/conf/soc/motd.md"]
        custom_file["/opt/so/conf/soc/custom.js"]
    end
    
    subgraph "Container Mounts"
        banner_mount["/opt/sensoroni/html/login/banner.md"]
        motd_mount["/opt/sensoroni/html/motd.md"]
        custom_mount["/opt/sensoroni/html/js/custom.js"]
    end
    
    banner_src --> banner_file
    motd_src --> motd_file
    custom_src --> custom_file
    
    banner_file --> banner_mount
    motd_file --> motd_mount
    custom_file --> custom_mount
```

**Sources:** [salt/soc/config.sls:81-170]()

## Role-Based Access Control

### RBAC Configuration Files

SOC implements role-based access control through three configuration files:

| File | Purpose | Managed By |
|------|---------|------------|
| `/opt/so/conf/soc/custom_roles` | Custom role definitions | Administrator |
| `/opt/so/conf/soc/soc_users_roles` | User-to-role mappings | Sync process |
| `/opt/so/conf/soc/soc_clients_roles` | API client-to-role mappings | Administrator |

**Sources:** [salt/soc/soc_soc.yaml:33-39](), [salt/soc/config.sls:172-195]()

### Standard System Roles

```yaml
staticrbac:
  defaultRole: ""  # Options: limited-auditor, limited-analyst, auditor, analyst, superuser
```

**Role Hierarchy:**

| Role | Description | Typical Permissions |
|------|-------------|-------------------|
| `limited-auditor` | Read-only access to limited data | View events, no modification |
| `limited-analyst` | Analyst with limited access | View and escalate events |
| `auditor` | Full read-only access | View all data, generate reports |
| `analyst` | Full analyst capabilities | View, escalate, manage cases |
| `superuser` | Full administrative access | All permissions including configuration |

**Sources:** [salt/soc/soc_soc.yaml:458-462]()

### Custom Roles

Custom roles can be defined to extend or modify the standard role system:

```yaml
soc:
  files:
    soc:
      custom_roles:
        title: Custom Roles
        description: Customize role and permission mappings.
        file: True
        global: True
        advanced: True
```

**Warning:** Changing custom roles requires a complete understanding of the SOC RBAC system.

**Sources:** [salt/soc/soc_soc.yaml:33-39](), [salt/soc/enabled.sls:50]()

## Server Module Configuration

### Module Architecture

```mermaid
graph TB
    subgraph "Core Modules"
        elastic["elastic<br/>Elasticsearch Interface"]
        filedatastore["filedatastore<br/>Job File Storage"]
        sostatus["sostatus<br/>Grid Status"]
        salt["salt<br/>Salt API Interface"]
        staticrbac["staticrbac<br/>Role Management"]
    end
    
    subgraph "Detection Modules"
        elastalertengine["elastalertengine<br/>Sigma Rules"]
        strelkaengine["strelkaengine<br/>YARA Rules"]
        suricataengine["suricataengine<br/>Suricata Rules"]
    end
    
    subgraph "Case Management"
        cases["cases<br/>(soc or elasticcases)"]
    end
    
    subgraph "Orchestration"
        playbook["playbook<br/>Playbook Automation"]
    end
    
    elastic --> elastalertengine
    elastic --> cases
    
    filedatastore --> sostatus
    salt --> sostatus
```

**Sources:** [salt/soc/merged.map.jinja:19-36](), [salt/soc/soc_soc.yaml:127-537]()

### Elasticsearch Module

Configuration for SOC's interaction with Elasticsearch:

```yaml
elastic:
  index: "*:so-*,*:logs-*"  # Index patterns to search
  cacheMs: 10000             # Field cache duration
  timeoutMs: 300000          # Request timeout
  casesEnabled: true         # Enable native case management
  extractCommonObservables: []  # Fields to auto-extract
  timeShiftMs: 0             # PCAP time expansion
  defaultDurationMs: 0       # Default PCAP duration
  esSearchOffsetMs: 0        # Event lookup offset
  maxLogLength: 10000        # Max log line length
  asyncThreshold: 1000       # Async acknowledge threshold
  lookupTunnelParent: true   # Pivot to tunnel parent
  maxScrollSize: 10000       # Scroll request size
  bulkIndexWorkerCount: 0    # Bulk index workers
```

**Sources:** [salt/soc/soc_soc.yaml:379-426]()

### Salt Module

Configuration for SOC's interaction with the Salt API:

```yaml
salt:
  longRelayTimeoutMs: 300000  # Timeout for long-running tasks
  relayTimeoutMs: 60000       # Timeout for standard tasks
```

**Sources:** [salt/soc/soc_soc.yaml:447-457]()

### File Data Store Module

Configuration for job file management:

```yaml
filedatastore:
  jobDir: /opt/sensoroni/jobs       # Local job storage
  retryFailureIntervalMs: 600000    # Retry interval (10 minutes)
  retryFailureMaxAttempts: 144      # Max retry attempts (24 hours)
```

**Sources:** [salt/soc/soc_soc.yaml:427-437]()

### SO Status Module

Configuration for grid status monitoring:

```yaml
sostatus:
  refreshIntervalMs: 60000    # Status refresh interval
  offlineThresholdMs: 300000  # Offline detection threshold
```

**Sources:** [salt/soc/soc_soc.yaml:438-446]()

## Detection Engine Configuration

Detection engine settings control how SOC interfaces with ElastAlert (Sigma), Strelka (YARA), and Suricata detection engines. For detailed information about detection engine integration, see [Detection Engines](#8.3).

### AI Repository Settings

All three detection engines support AI-enhanced summaries:

```yaml
elastalertengine:
  aiRepoUrl: ""      # URL to AI repository
  aiRepoBranch: ""   # Branch name (blank = default)
  aiRepoPath: ""     # Path within repository
  showAiSummaries: false

strelkaengine:
  aiRepoUrl: ""
  aiRepoBranch: ""
  aiRepoPath: ""
  showAiSummaries: false

suricataengine:
  aiRepoUrl: ""
  aiRepoBranch: ""
  aiRepoPath: ""
  showAiSummaries: false
```

**Sources:** [salt/soc/soc_soc.yaml:188-203](), [salt/soc/soc_soc.yaml:464-478](), [salt/soc/soc_soc.yaml:522-537]()

### Auto-Update Configuration

Detection rules can be automatically updated on a schedule:

```yaml
elastalertengine:
  autoUpdateEnabled: true
  communityRulesImportFrequencySeconds: 86400  # 24 hours
  integrityCheckFrequencySeconds: 900          # 15 minutes

strelkaengine:
  autoUpdateEnabled: true
  communityRulesImportFrequencySeconds: 86400
  integrityCheckFrequencySeconds: 900

suricataengine:
  autoUpdateEnabled: true
  communityRulesImportFrequencySeconds: 86400
  integrityCheckFrequencySeconds: 900
```

**Note:** In airgap mode, auto-update is automatically disabled during configuration merge.

**Sources:** [salt/soc/soc_soc.yaml:336-348](), [salt/soc/soc_soc.yaml:479-496](), [salt/soc/merged.map.jinja:163-167]()

### Sigma Rule Packages

Sigma rules can be configured by package level:

```yaml
elastalertengine:
  sigmaRulePackages: "core"  # Options: core, core+, core++, all, emerging_threats_addon
```

**Warning:** Changing the ruleset removes all existing non-overlapping Sigma rules and their associated overrides. This removal cannot be undone.

**Sources:** [salt/soc/soc_soc.yaml:374-378]()

### Auto-Enabled Rules

Rules can be automatically enabled on import based on role:

```yaml
elastalertengine:
  enabledSigmaRules:
    default: |
      # YAML format filtering rules
    so-eval: |
      # Specific rules for eval deployments
    so-import: |
      # Specific rules for import deployments

strelkaengine:
  autoEnabledYaraRules: "securityonion-yara"
```

**Sources:** [salt/soc/soc_soc.yaml:317-335](), [salt/soc/soc_soc.yaml:483-487](), [salt/soc/merged.map.jinja:38-51]()

### Custom Rules Repositories

```mermaid
graph TB
    subgraph "Repository Types"
        git_repo["Git Repository<br/>Remote URL"]
        local_repo["Local Repository<br/>Filesystem Path"]
        es_repo["Elasticsearch<br/>so-detection Index"]
    end
    
    subgraph "Repository Configuration"
        rulesetName["rulesetName: Display name"]
        repo["repo: Git URL"]
        branch["branch: Branch name"]
        license["license: License type"]
        folder["folder: Subdirectory"]
        community["community: Read-only flag"]
    end
    
    subgraph "Local Templates"
        sigma_local["/nsm/rules/custom-local-repos/local-sigma"]
        yara_local["/nsm/rules/custom-local-repos/local-yara"]
        suricata_local["/nsm/rules/custom-local-repos/local-suricata"]
        etpro_local["/nsm/rules/custom-local-repos/local-etpro-suricata"]
    end
    
    git_repo --> rulesetName
    local_repo --> rulesetName
    
    rulesetName --> sigma_local
    rulesetName --> yara_local
    rulesetName --> suricata_local
    
    etpro_local -.Airgap ETPRO.-> suricata_local
```

**Sources:** [salt/soc/soc_soc.yaml:349-373](), [salt/soc/soc_soc.yaml:497-521](), [salt/soc/config.sls:218-283]()

#### Repository Templates

Salt automatically creates local repository templates:

```bash
# Sigma local repository
/nsm/rules/custom-local-repos/local-sigma/

# YARA local repository
/nsm/rules/custom-local-repos/local-yara/

# Suricata local repository
/nsm/rules/custom-local-repos/local-suricata/

# ETPRO airgap repository
/nsm/rules/custom-local-repos/local-etpro-suricata/
```

Each includes a README file explaining usage.

**Sources:** [salt/soc/config.sls:218-283](), [salt/soc/files/soc/detections_custom_repo_template_readme.jinja:1-149]()

## Notification Alerters

SOC supports severity-based notification alerters that integrate with ElastAlert 2. Requires a valid Security Onion license key.

### Severity Levels

```mermaid
graph TD
    sev0["Sev 0 / Default<br/>Base alerters"]
    sev1["Sev 1 / Informational<br/>Info level or higher"]
    sev2["Sev 2 / Low<br/>Low level or higher"]
    sev3["Sev 3 / Medium<br/>Medium level or higher"]
    sev4["Sev 4 / High<br/>High level or higher"]
    sev5["Sev 5 / Critical<br/>Critical level only"]
    
    sev0 --> sev1
    sev1 --> sev2
    sev2 --> sev3
    sev3 --> sev4
    sev4 --> sev5
    
    style sev5 fill:#f9f9f9
```

### Alerter Configuration

Each severity level has two configuration options:

```yaml
elastalertengine:
  additionalAlerters: []          # Sev 0 alerter names
  additionalSev0AlertersParams: "" # Sev 0 YAML parameters
  
  additionalSev1Alerters: []
  additionalSev1AlertersParams: ""
  
  additionalSev2Alerters: []
  additionalSev2AlertersParams: ""
  
  additionalSev3Alerters: []
  additionalSev3AlertersParams: ""
  
  additionalSev4Alerters: []
  additionalSev4AlertersParams: ""
  
  additionalSev5Alerters: []
  additionalSev5AlertersParams: ""
```

**Alerter Format:**
- Alerters: One alerter name per line (e.g., `email`, `slack`, `pagerduty`)
- Parameters: YAML format following ElastAlert 2 documentation

**Sources:** [salt/soc/soc_soc.yaml:204-299]()

### Custom User-Defined Notifications

Custom alerter configurations can be defined and referenced via Sigma rule tags:

```yaml
elastalertengine:
  additionalUserDefinedNotifications:
    customAlerters: []          # Tag: so.alerters.customAlerters
    customAlertersParams: ""    # Tag: so.params.customAlertersParams
```

Multiple custom alerter configurations can be created by duplicating these settings.

**Sources:** [salt/soc/soc_soc.yaml:300-316]()

## Subgrid Management (Manager of Managers)

SOC supports managing subordinate grids through a "Manager of Managers" configuration. Requires a valid Security Onion license key with subgrid allocations.

### Subgrid Configuration

```yaml
server:
  subgrids:
    - id: "subgrid1"                          # Unique identifier
      managerUrl: "https://subgrid.example"   # Subgrid manager URL
      clientId: "socl_api_client"             # API client ID (socl_*)
      clientSecret: "secret"                  # API client secret
      tlsSkipVerify: false                    # Skip TLS verification
      caCertificate: ""                       # Custom CA certificate
      enabled: false                          # Enable/disable subgrid
```

**Constraints:**
- Subgrid ID cannot start with underscore
- Client ID must follow `socl_*` pattern
- API Client must have most permissions on remote grid

**Sources:** [salt/soc/soc_soc.yaml:146-182]()

## Advanced Configuration

### Custom Reports

Custom markdown templates for PDF report generation:

```yaml
server:
  customReportsPath: ""  # Path to custom markdown templates
```

All markdown files in the specified directory will be available as custom reports in the SOC Reports interface.

**Sources:** [salt/soc/soc_soc.yaml:141-145]()

### TOTP Requirement

Force all users to enable Time-based One Time Passwords (MFA):

```yaml
server:
  forceUserOtp: false
```

**Sources:** [salt/soc/soc_soc.yaml:137-140]()

### Server Key

Unique key for protecting user-submitted data integrity via the web browser:

```yaml
server:
  srvKey: ""  # Auto-generated unique key
```

**Sources:** [salt/soc/soc_soc.yaml:128-132]()

### PCAP Viewer

Configure PCAP viewer limits:

```yaml
server:
  maxPacketCount: 5000  # Maximum packets to display
```

Larger values increase resource utilization on both the SOC server and browser.

**Sources:** [salt/soc/soc_soc.yaml:133-136]()

### Reverse DNS Lookups

Enable reverse DNS lookups for IP addresses:

```yaml
server:
  enableReverseLookup: false
```

To add custom local lookups, create a CSV file at `/nsm/custom-mappings/ip-descriptions.csv` with format: `IP, Description`

**Sources:** [salt/soc/soc_soc.yaml:183-186]()

## Detection Backup System

SOC automatically backs up custom detections and all overrides to a Git repository.

### Backup Configuration

```mermaid
graph LR
    subgraph "Elasticsearch"
        detection_index["so-detection Index<br/>Custom Rules & Overrides"]
    end
    
    subgraph "Backup Script"
        backup_script["so-detections-backup.py<br/>Python Script"]
        query_custom["Query Custom Rules<br/>ruleset: __custom__"]
        query_overrides["Query All Overrides<br/>exists: overrides"]
    end
    
    subgraph "Git Repository"
        repo_structure["/nsm/backup/detections/repo<br/>Git Repository"]
        sigma_dir["sigma/<br/>Sigma Rules"]
        yara_dir["yara/<br/>YARA Rules"]
        suricata_dir["suricata/<br/>Suricata Rules"]
        overrides_dir["*/overrides/<br/>Override Files"]
    end
    
    detection_index --> backup_script
    backup_script --> query_custom
    backup_script --> query_overrides
    
    query_custom --> repo_structure
    query_overrides --> repo_structure
    
    repo_structure --> sigma_dir
    repo_structure --> yara_dir
    repo_structure --> suricata_dir
    repo_structure --> overrides_dir
```

**Sources:** [salt/soc/files/soc/so-detections-backup.py:1-127]()

### Backup Schedule

The backup runs daily via cron:

```yaml
crondetectionsbackup:
  cron.present:
    - name: python3 /opt/so/conf/soc/so-detections-backup.py
    - identifier: detections-backup
    - user: root
    - minute: '0'
    - hour: '0'
```

**Output:** `/opt/so/log/soc/detections-backup.log`

**Sources:** [salt/soc/config.sls:110-119]()

### Backup Repository Structure

```
/nsm/backup/detections/repo/
├── .git/
├── sigma/
│   ├── {publicId}.yaml
│   └── overrides/
│       └── {publicId}.yaml
├── yara/
│   ├── {publicId}.txt
│   └── overrides/
│       └── {publicId}.txt
└── suricata/
    ├── {publicId}.txt
    └── overrides/
        └── {publicId}.txt
```

**Sources:** [salt/soc/files/soc/so-detections-backup.py:41-63]()

## Container Configuration

The SOC service runs as a Docker container with extensive volume mounts.

### Volume Mounts

| Host Path | Container Path | Purpose | Mode |
|-----------|---------------|---------|------|
| `/nsm/rules` | `/nsm/rules` | Detection rules | rw |
| `/opt/so/conf/strelka` | `/opt/sensoroni/yara` | YARA rules | rw |
| `/opt/so/conf/sigma` | `/opt/sensoroni/sigma` | Sigma rules | rw |
| `/opt/so/rules/elastalert/rules` | `/opt/sensoroni/elastalert` | ElastAlert rules | rw |
| `/opt/so/saltstack/local/salt/suricata/rules` | `/opt/sensoroni/suricata/rules` | Suricata rules | rw |
| `/opt/so/conf/soc/fingerprints` | `/opt/sensoroni/fingerprints` | Fingerprints | rw |
| `/nsm/soc/jobs` | `/opt/sensoroni/jobs` | Job files | rw |
| `/nsm/soc/uploads` | `/nsm/soc/uploads` | File uploads | rw |
| `/opt/so/log/soc/` | `/opt/sensoroni/logs/` | Log files | rw |
| `/opt/so/conf/soc/soc.json` | `/opt/sensoroni/sensoroni.json` | Configuration | ro |
| `/opt/so/conf/soc/playbooks/` | `/opt/sensoroni/playbooks/` | Playbooks | rw |
| `/opt/so/saltstack` | `/opt/so/saltstack` | Salt integration | rw |
| `/etc/pki/tls/certs/intca.crt` | `/opt/sensoroni/html/so-ca.crt` | CA certificate | ro |

**Sources:** [salt/soc/enabled.sls:26-59]()

### Network Configuration

The `so-soc` container connects to the `sobridge` network with a static IP address defined in Docker pillar data.

**Sources:** [salt/soc/enabled.sls:23-25]()

### Extra Hosts

The container includes extra host entries for all Elasticsearch nodes and InfluxDB:

```jinja
{% set DOCKER_EXTRA_HOSTS = ELASTICSEARCH_NODES %}
{% do DOCKER_EXTRA_HOSTS.append({GLOBALS.influxdb_host:pillar.node_data[GLOBALS.influxdb_host].ip}) %}
```

**Sources:** [salt/soc/merged.map.jinja:10-11](), [salt/soc/enabled.sls:60-70]()

## Salt Relay Integration

SOC integrates with Salt for grid management through a relay mechanism:

```yaml
salt-relay:
  cron.present:
    - name: '/opt/so/saltstack/default/salt/soc/files/bin/salt-relay.sh &'
    - identifier: salt-relay
```

The Salt relay allows SOC to execute Salt commands for grid orchestration tasks.

**Sources:** [salt/soc/enabled.sls:102-105]()

## Sigma Processing Pipelines

SOC uses Sigma processing pipelines to transform detection rules:

### Pipeline Files

| File | Purpose | Editable |
|------|---------|----------|
| `/opt/so/conf/soc/sigma_so_pipeline.yaml` | Security Onion pipeline | No |
| `/opt/so/conf/soc/sigma_final_pipeline.yaml` | Final processing pipeline | Yes |

**Container Mounts:**
- `/opt/sensoroni/sigma_so_pipeline.yaml` (read-only)
- `/opt/sensoroni/sigma_final_pipeline.yaml` (read-write)

**Sources:** [salt/soc/soc_soc.yaml:40-47](), [salt/soc/config.sls:121-135](), [salt/soc/enabled.sls:47-48]()

## Suricata Custom Rules Integration

SOC integrates with Suricata's custom filtering and extraction rules through reserved rulesets.

### Reserved Rulesets

```mermaid
graph TD
    subgraph "Suricata Rulesets"
        custom["__custom__<br/>User-created rules"]
        so_filters["SO_FILTERS<br/>Traffic filtering"]
        so_extractions["SO_EXTRACTIONS<br/>File extraction"]
    end
    
    subgraph "Metadata Engine"
        md_check{"GLOBALS.md_engine == 'SURICATA'"}
    end
    
    subgraph "Rule Files"
        filters["/nsm/suricata/rules/so_filters.rules"]
        extractions["/nsm/suricata/rules/so_extraction.rules"]
    end
    
    md_check -->|True| so_filters
    md_check -->|True| so_extractions
    
    so_filters --> filters
    so_extractions --> extractions
```

The `SO_FILTERS` and `SO_EXTRACTIONS` rulesets are automatically enabled when Suricata is configured as the metadata engine.

**Sources:** [salt/soc/merged.map.jinja:93-102](), [salt/suricata/files/so_filters.rules:1-12](), [salt/suricata/files/so_extraction.rules:1-27]()

### Custom Ruleset

The `__custom__` ruleset is always present and sourced from Elasticsearch:

```yaml
{
  'name': '__custom__',
  'description': 'User-created custom rules created via the Detections module in the SOC UI',
  'sourceType': 'elasticsearch',
  'sourcePath': 'so_detection.ruleset:__custom__',
  'readOnly': false,
  'deleteUnreferenced': false,
  'license': 'Custom',
  'enabled': true
}
```

**Sources:** [salt/soc/merged.map.jinja:72-90]()

---

**Sources:** [salt/soc/defaults.yaml:1-1374](), [salt/soc/soc_soc.yaml:1-538](), [salt/soc/merged.map.jinja:1-213](), [salt/soc/enabled.sls:1-114](), [salt/soc/config.sls:1-301](), [salt/soc/files/soc/so-detections-backup.py:1-127]()

---

# Page: Event Field Mapping

# Event Field Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/soc/config.sls](salt/soc/config.sls)
- [salt/soc/defaults.yaml](salt/soc/defaults.yaml)
- [salt/soc/enabled.sls](salt/soc/enabled.sls)
- [salt/soc/files/soc/detections_custom_repo_template_readme.jinja](salt/soc/files/soc/detections_custom_repo_template_readme.jinja)
- [salt/soc/files/soc/so-detections-backup.py](salt/soc/files/soc/so-detections-backup.py)
- [salt/soc/files/soc/so-detections-backup_test.py](salt/soc/files/soc/so-detections-backup_test.py)
- [salt/soc/merged.map.jinja](salt/soc/merged.map.jinja)
- [salt/soc/soc_soc.yaml](salt/soc/soc_soc.yaml)
- [salt/suricata/files/so_extraction.rules](salt/suricata/files/so_extraction.rules)
- [salt/suricata/files/so_filters.rules](salt/suricata/files/so_filters.rules)

</details>



## Purpose and Scope

This document describes the Event Field Mapping system in the Security Onion Console (SOC), which controls how event data from different sources is displayed in the web interface. This mapping system determines which fields are shown by default when viewing events from various datasets (Zeek logs, Suricata alerts, endpoint data, etc.) in the Hunt, Alerts, and Dashboards modules.

For information about general SOC configuration and features, see [SOC Configuration and Features](#8.1). For details about detection engines and rules, see [Detection Engines](#8.3).

## Overview

The Event Field Mapping system provides a flexible mechanism to customize which Elasticsearch fields are displayed for different event types in the SOC web interface. Rather than showing all available fields (which can number in the hundreds), the system uses mappings to display only the most relevant fields for each event dataset, improving analyst efficiency and reducing visual clutter.

The mapping system operates on a hierarchical key format that matches events based on their `event.module` and `event.dataset` values, allowing fine-grained control over field display for each data source.

**Sources:** [salt/soc/defaults.yaml:105-1460]()

## Configuration Format

### Mapping Key Structure

Event field mappings use a colon-delimited key format:

```
:event.module:event.dataset
```

Examples:
- `:zeek:dns` - Maps events from Zeek's DNS log
- `:suricata:alert` - Maps Suricata alerts
- `:endpoint:events.process` - Maps Elastic Agent endpoint process events
- `::conn` - Maps any event with dataset "conn" (module wildcard)
- `:zeek:` - Maps any Zeek event (dataset wildcard)

The `default` mapping is used as a fallback when no specific mapping matches an event.

**Sources:** [salt/soc/defaults.yaml:105-119](), [salt/soc/soc_soc.yaml:115-126]()

### Field Lists

Each mapping key is associated with an ordered list of field names that should be displayed:

```yaml
eventFields:
  default:
    - soc_timestamp
    - event.dataset
    - source.ip
    - source.port
    - destination.ip
    - destination.port
    - log.id.uid
    - network.community_id
```

Fields are displayed in the order specified. The `soc_timestamp` field is typically listed first as it represents the event time in a user-friendly format.

**Sources:** [salt/soc/defaults.yaml:106-114]()

## Mapping Resolution Logic

```mermaid
flowchart TD
    Event["Event Record<br/>(from Elasticsearch)"]
    Extract["Extract event.module<br/>and event.dataset"]
    BuildKey["Build Mapping Key:<br/>:module:dataset"]
    CheckExact["Check for Exact Match<br/>in eventFields"]
    CheckModule["Check for Module Wildcard<br/>:module:"]
    CheckDataset["Check for Dataset Wildcard<br/>::dataset"]
    UseDefault["Use 'default' Mapping"]
    DisplayFields["Display Matched Fields"]
    
    Event --> Extract
    Extract --> BuildKey
    BuildKey --> CheckExact
    CheckExact -->|"Found"| DisplayFields
    CheckExact -->|"Not Found"| CheckModule
    CheckModule -->|"Found"| DisplayFields
    CheckModule -->|"Not Found"| CheckDataset
    CheckDataset -->|"Found"| DisplayFields
    CheckDataset -->|"Not Found"| UseDefault
    UseDefault --> DisplayFields
```

**Mapping Priority (highest to lowest):**
1. Exact match: `:event.module:event.dataset`
2. Module-specific wildcard: `:event.module:`
3. Dataset-specific wildcard: `::event.dataset`
4. Default mapping: `default`

**Sources:** [salt/soc/defaults.yaml:105-1460](), [salt/soc/merged.map.jinja:210-212]()

## Configuration Processing Flow

```mermaid
flowchart LR
    Defaults["defaults.yaml<br/>eventFields config"]
    Pillar["Pillar Data<br/>(user overrides)"]
    MergeMap["merged.map.jinja<br/>SOCMERGED.config.eventFields"]
    Transform["Transform Keys<br/>(replace _x_ with .)"]
    StandardFields["standard_eventFields"]
    Hunt["client.hunt.eventFields"]
    Dashboards["client.dashboards.eventFields"]
    Job["client.job.eventFields"]
    
    Defaults --> MergeMap
    Pillar --> MergeMap
    MergeMap --> Transform
    Transform --> StandardFields
    StandardFields --> Hunt
    StandardFields --> Dashboards
    StandardFields --> Job
```

The configuration flows through Salt's pillar merge system, where user-defined overrides in pillar data are merged with defaults. The `merged.map.jinja` file performs key transformation and distributes the final configuration to multiple SOC client contexts.

**Key Transformation:**

The system transforms special endpoint event dataset keys during processing:
- `:endpoint:events_x_api` → `:endpoint:events.api`
- `:endpoint:events_x_process` → `:endpoint:events.process`
- `:endpoint:events_x_network` → `:endpoint:events.network`

This transformation is necessary because YAML key syntax doesn't support dots in keys.

**Sources:** [salt/soc/merged.map.jinja:202-212](), [salt/soc/soc_soc.yaml:115-126]()

## Common Dataset Mappings

### Network Protocol Mappings

| Dataset | Key | Common Fields |
|---------|-----|---------------|
| Zeek Connection Logs | `::conn` | soc_timestamp, event.dataset, source.ip, source.port, destination.ip, destination.port, network.transport, network.protocol, log.id.uid, network.community_id |
| Zeek DNS Logs | `::dns` | soc_timestamp, event.dataset, source.ip, source.port, destination.ip, destination.port, network.transport, dns.query.name, dns.query.type_name, dns.response.code_name, log.id.uid |
| Zeek HTTP Logs | `::http` | soc_timestamp, event.dataset, source.ip, source.port, destination.ip, destination.port, http.method, http.virtual_host, http.status_code, http.status_message, log.id.uid |
| Zeek SSL/TLS Logs | `:zeek:ssl` | soc_timestamp, event.dataset, source.ip, source.port, destination.ip, destination.port, ssl.server_name, ssl.validation_status, ssl.version, log.id.uid |

**Sources:** [salt/soc/defaults.yaml:129-251]()

### Security Alert Mappings

| Dataset | Key | Common Fields |
|---------|-----|---------------|
| Suricata Alerts | `:suricata:` | soc_timestamp, event.dataset, source.ip, source.port, destination.ip, destination.port, rule.name, rule.category, event.severity_label, log.id.uid, network.community_id |
| Zeek Notice Logs | `::notice` | soc_timestamp, event.dataset, source.ip, source.port, destination.ip, destination.port, notice.note, notice.message, log.id.fuid, log.id.uid |
| Zeek Intel Logs | `::intel` | soc_timestamp, event.dataset, source.ip, source.port, destination.ip, destination.port, intel.indicator, intel.indicator_type, intel.seen_where, log.id.uid |

**Sources:** [salt/soc/defaults.yaml:252-340](), [salt/soc/defaults.yaml:656-667]()

### Endpoint and Windows Event Mappings

| Dataset | Key | Common Fields |
|---------|-----|---------------|
| Windows Event Logs | `:windows_eventlog:` | soc_timestamp, event.dataset, user.name |
| Sysmon Process Creation | `::process_creation` | soc_timestamp, event.dataset, process.command_line, process.pid, process.parent.executable, process.working_directory |
| Sysmon Network Connection | `::network_connection` | soc_timestamp, event.dataset, source.ip, source.port, destination.ip, destination.port, source.hostname, process.executable, user.name |
| Sysmon File Create | `::file_create` | soc_timestamp, event.dataset, file.target, process.executable, process.pid, winlog.computer_name |

**Sources:** [salt/soc/defaults.yaml:668-781]()

### File Analysis Mappings

| Dataset | Key | Common Fields |
|---------|-----|---------------|
| Zeek Files | `::file` | soc_timestamp, event.dataset, source.ip, destination.ip, file.name, file.mime_type, file.source, file.bytes.total, log.id.fuid, log.id.uid |
| Strelka Results | `:strelka:` | soc_timestamp, event.dataset, file.name, file.size, hash.md5, file.source, file.mime_type, log.id.fuid |
| SMB Files | `::smb_files` | soc_timestamp, event.dataset, source.ip, source.port, destination.ip, destination.port, log.id.fuid, file.action, file.path, file.name, file.size |

**Sources:** [salt/soc/defaults.yaml:213-223](), [salt/soc/defaults.yaml:638-655](), [salt/soc/defaults.yaml:445-458]()

### Industrial Control System Mappings

Security Onion includes extensive mappings for ICS/OT protocols:

| Protocol | Key | Example Fields |
|----------|-----|----------------|
| Modbus | `::modbus` | source.ip, source.port, destination.ip, destination.port, modbus.function, log.id.uid |
| DNP3 | `::dnp3` | source.ip, source.port, destination.ip, destination.port, dnp3.fc_reply, log.id.uid |
| BACnet | `::bacnet` | source.ip, source.port, destination.ip, destination.port, bacnet.bclv.function, bacnet.result.code |
| EtherCAT | `::ecat_dev_info` | ecat.device.type, ecat.features, ecat.ram.size, ecat.revision, ecat.slave.address |
| OPC-UA | `::opcua_binary` | source.ip, source.port, destination.ip, destination.port, opcua.identifier_string, opcua.message_type |

**Sources:** [salt/soc/defaults.yaml:782-1143]()

## Field Mapping Architecture

```mermaid
flowchart TB
    subgraph "Configuration Layer"
        DefaultsYAML["defaults.yaml<br/>soc.config.eventFields"]
        PillarData["Pillar Overrides<br/>(user customization)"]
    end
    
    subgraph "Salt Processing"
        MergedMap["merged.map.jinja<br/>SOCMERGED merge"]
        KeyTransform["Key Transformation<br/>(_x_ to .)"]
        StandardEventFields["standard_eventFields<br/>variable"]
    end
    
    subgraph "SOC Configuration"
        SocJSON["soc.json<br/>(runtime config)"]
        HuntConfig["server.client.hunt.eventFields"]
        DashConfig["server.client.dashboards.eventFields"]
    end
    
    subgraph "SOC Runtime"
        WebUI["SOC Web Interface"]
        EventRenderer["Event Display Component"]
        FieldSelector["Field Selection Logic"]
    end
    
    DefaultsYAML --> MergedMap
    PillarData --> MergedMap
    MergedMap --> KeyTransform
    KeyTransform --> StandardEventFields
    StandardEventFields --> HuntConfig
    StandardEventFields --> DashConfig
    HuntConfig --> SocJSON
    DashConfig --> SocJSON
    SocJSON --> WebUI
    WebUI --> EventRenderer
    EventRenderer --> FieldSelector
```

**Sources:** [salt/soc/merged.map.jinja:202-212](), [salt/soc/config.sls:71-79](), [salt/soc/enabled.sls:38]()

## Customization

### Viewing Current Configuration

The eventFields configuration can be viewed and edited through the SOC web interface:

1. Navigate to **Configuration** → **soc** → **config** → **eventFields**
2. Select a specific mapping from the left panel (e.g., `:zeek:dns`)
3. View or modify the field list

**Sources:** [salt/soc/soc_soc.yaml:115-126]()

### Adding Custom Mappings

To add a custom mapping for a new dataset:

1. Access the SOC Configuration interface
2. Navigate to **soc.config.eventFields**
3. Click "Add New" to create a new mapping key
4. Use the format `:module:dataset` or `::dataset`
5. Define the ordered list of fields to display

Example custom mapping for a hypothetical custom log source:

```yaml
':custom:security':
  - soc_timestamp
  - event.dataset
  - user.name
  - source.ip
  - event.action
  - event.outcome
```

### Modifying Existing Mappings

To customize an existing mapping:

1. Navigate to the specific mapping key in SOC Configuration
2. Add or remove fields from the list
3. Reorder fields by adjusting their position in the list
4. Save the configuration
5. Wait for grid synchronization (typically within 15 minutes)
6. Perform a hard browser refresh to see changes

**Sources:** [salt/soc/soc_soc.yaml:117-119]()

## Special Field: soc_timestamp

The `soc_timestamp` field appears in most eventFields mappings and deserves special mention. This is a computed field that provides a user-friendly timestamp display, typically derived from the `@timestamp` field but formatted according to the user's timezone and display preferences.

Including `soc_timestamp` as the first field in mappings is a best practice, as it provides immediate temporal context for events.

**Sources:** [salt/soc/defaults.yaml:107]()

## Integration with SOC Actions

Event field mappings work in conjunction with SOC Actions (see [SOC Configuration and Features](#8.1)). Actions can reference specific fields from the displayed event using variable substitution syntax like `{:field.name}`. The fields available for substitution depend on what Elasticsearch has indexed for that event, not just the fields visible in the eventFields mapping.

Example action link using field substitution:

```
/#/hunt?q="{:log.id.uid}" | groupby event.dataset
```

This allows actions to pivot on fields even if they're not displayed in the default view.

**Sources:** [salt/soc/defaults.yaml:7-103]()

## Configuration File Locations

| Purpose | File Path | Format |
|---------|-----------|--------|
| Default Mappings | `/opt/so/saltstack/local/salt/soc/defaults.yaml` | YAML |
| Merged Configuration | Computed by `/opt/so/saltstack/local/salt/soc/merged.map.jinja` | Jinja2 Template |
| Runtime Configuration | `/opt/so/conf/soc/soc.json` | JSON |
| Configuration Metadata | `/opt/so/saltstack/local/salt/soc/soc_soc.yaml` | YAML |

**Sources:** [salt/soc/defaults.yaml:1](), [salt/soc/merged.map.jinja:1-213](), [salt/soc/config.sls:71-79](), [salt/soc/soc_soc.yaml:1]()

## Best Practices

### Field Selection Guidelines

1. **Include temporal context**: Always include `soc_timestamp` as the first field
2. **Include identifiers**: Include dataset identifiers like `event.dataset`
3. **Network context**: For network events, include source/destination IPs and ports
4. **Correlation fields**: Include fields like `log.id.uid`, `log.id.fuid`, and `network.community_id` for event correlation
5. **Protocol-specific fields**: Include the most relevant protocol-specific fields (e.g., `dns.query.name` for DNS, `http.virtual_host` for HTTP)
6. **Limit field count**: Display 8-15 fields to avoid overwhelming the interface
7. **Field ordering**: Order fields by analytical importance (timestamp → identifiers → network → protocol details)

### Mapping Granularity

Choose the appropriate level of mapping specificity:

- **Exact mappings** (`:zeek:ssl`) for datasets requiring unique field sets
- **Module wildcards** (`:zeek:`) for consistent display across all logs from a module
- **Dataset wildcards** (`::conn`) for protocols implemented by multiple modules
- **Default mapping** as a reasonable fallback for unknown datasets

**Sources:** [salt/soc/defaults.yaml:105-1460]()

## Example: Custom Application Log Mapping

Consider a custom application logging to Elasticsearch with the following structure:

```json
{
  "@timestamp": "2024-01-15T10:30:00.000Z",
  "event": {
    "module": "myapp",
    "dataset": "api_access"
  },
  "user": {
    "name": "john.doe",
    "email": "john.doe@example.com"
  },
  "http": {
    "request": {
      "method": "POST",
      "path": "/api/v1/users"
    },
    "response": {
      "status_code": 201
    }
  },
  "source": {
    "ip": "192.168.1.100"
  }
}
```

An appropriate eventFields mapping would be:

```yaml
':myapp:api_access':
  - soc_timestamp
  - event.dataset
  - user.name
  - source.ip
  - http.request.method
  - http.request.path
  - http.response.status_code
  - user.email
```

This mapping prioritizes the most relevant fields for API access analysis while keeping the display concise.

**Sources:** [salt/soc/defaults.yaml:105-119]()

---

# Page: Detection Engines

# Detection Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/soc/config.sls](salt/soc/config.sls)
- [salt/soc/defaults.yaml](salt/soc/defaults.yaml)
- [salt/soc/enabled.sls](salt/soc/enabled.sls)
- [salt/soc/files/soc/detections_custom_repo_template_readme.jinja](salt/soc/files/soc/detections_custom_repo_template_readme.jinja)
- [salt/soc/files/soc/so-detections-backup.py](salt/soc/files/soc/so-detections-backup.py)
- [salt/soc/files/soc/so-detections-backup_test.py](salt/soc/files/soc/so-detections-backup_test.py)
- [salt/soc/merged.map.jinja](salt/soc/merged.map.jinja)
- [salt/soc/soc_soc.yaml](salt/soc/soc_soc.yaml)
- [salt/suricata/files/so_extraction.rules](salt/suricata/files/so_extraction.rules)
- [salt/suricata/files/so_filters.rules](salt/suricata/files/so_filters.rules)

</details>



Detection Engines are the threat detection components in Security Onion that analyze data using different rule languages. Security Onion integrates three detection engines: **ElastAlert** for log-based detection using Sigma rules, **Strelka** for file analysis using YARA rules, and **Suricata** for network traffic analysis using Suricata signatures. Each engine operates on different data types and is managed through the SOC web interface.

For information about how detection alerts are presented and managed in the SOC UI, see [SOC Configuration and Features](#8.1). For custom rule development workflows, see [Custom Rule Management](#8.4).

## Detection Engine Overview

Security Onion implements a multi-engine detection architecture where each engine specializes in analyzing specific data types:

```mermaid
graph TB
    subgraph "Data Sources"
        ES["Elasticsearch<br/>Indexed Logs"]
        Files["File Uploads<br/>/nsm/soc/uploads"]
        NetTraffic["Network Traffic<br/>via Suricata"]
    end
    
    subgraph "Detection Engines"
        ElastAlert["ElastAlert Engine<br/>elastalertengine module"]
        Strelka["Strelka Engine<br/>strelkaengine module"]
        SuricataEng["Suricata Engine<br/>suricataengine module"]
    end
    
    subgraph "Rule Storage"
        SigmaRules["/opt/so/conf/sigma<br/>/opt/so/rules/elastalert/rules"]
        YaraRules["/opt/so/conf/strelka<br/>YARA Rules"]
        SuricataRules["/opt/so/saltstack/local/salt/suricata/rules<br/>Suricata Rules"]
    end
    
    subgraph "Detection Index"
        DetectionES["so-detection index<br/>Rule Metadata & Overrides"]
    end
    
    subgraph "Alert Pipeline"
        Alerts["Alert Generation"]
        Enrichment["Context Enrichment"]
        Notification["Notification System<br/>additionalAlerters"]
    end
    
    ES --> ElastAlert
    Files --> Strelka
    NetTraffic --> SuricataEng
    
    SigmaRules --> ElastAlert
    YaraRules --> Strelka
    SuricataRules --> SuricataEng
    
    DetectionES --> ElastAlert
    DetectionES --> Strelka
    DetectionES --> SuricataEng
    
    ElastAlert --> Alerts
    Strelka --> Alerts
    SuricataEng --> Alerts
    
    Alerts --> Enrichment
    Enrichment --> Notification
```

**Sources:** [salt/soc/defaults.yaml:1-1234](), [salt/soc/merged.map.jinja:1-213]()

### Engine Configuration Storage

All detection engines are configured through the SOC module and store their settings in `/opt/so/conf/soc/soc.json`. Engine-specific configuration is nested under `config.server.modules`:

| Engine Module | Configuration Path | Primary Rule Storage |
|--------------|-------------------|---------------------|
| `elastalertengine` | `config.server.modules.elastalertengine` | `/opt/so/conf/sigma` |
| `strelkaengine` | `config.server.modules.strelkaengine` | `/opt/so/conf/strelka` |
| `suricataengine` | `config.server.modules.suricataengine` | `/opt/so/saltstack/local/salt/suricata/rules` |

**Sources:** [salt/soc/enabled.sls:26-32](), [salt/soc/config.sls:71-79]()

## ElastAlert Engine (Sigma Rules)

The ElastAlert engine processes **Sigma rules** to detect threats in log data stored in Elasticsearch. Sigma is a generic signature format that can be converted to multiple query languages.

### Sigma Rule Processing Architecture

```mermaid
graph LR
    subgraph "Rule Sources"
        CommunityPkg["Community Rule Packages<br/>sigmaRulePackages"]
        GitRepos["Git Repositories<br/>rulesRepos"]
        CustomRepo["Custom Ruleset<br/>__custom__"]
    end
    
    subgraph "Rule Import"
        ImportSync["Rule Import Process<br/>communityRulesImportFrequencySeconds"]
        Pipeline["Sigma Pipeline<br/>sigma_so_pipeline.yaml<br/>sigma_final_pipeline.yaml"]
    end
    
    subgraph "Rule Storage"
        SigmaDir["/opt/so/conf/sigma/repos<br/>Source Rules"]
        ElastalertDir["/opt/so/rules/elastalert/rules<br/>Converted Rules"]
        DetectionIdx["so-detection index<br/>Metadata & State"]
    end
    
    subgraph "Execution"
        ElastAlert["ElastAlert 2<br/>Rule Execution"]
        ES["Elasticsearch<br/>Query Target"]
    end
    
    subgraph "Alerting"
        Alerters["Notification Alerters<br/>additionalSev0-5Alerters"]
        CustomAlert["Custom Alerters<br/>additionalUserDefinedNotifications"]
    end
    
    CommunityPkg --> ImportSync
    GitRepos --> ImportSync
    CustomRepo --> DetectionIdx
    
    ImportSync --> SigmaDir
    SigmaDir --> Pipeline
    Pipeline --> ElastalertDir
    
    DetectionIdx --> ElastAlert
    ElastalertDir --> ElastAlert
    
    ElastAlert --> ES
    ElastAlert --> Alerters
    ElastAlert --> CustomAlert
```

**Sources:** [salt/soc/soc_soc.yaml:188-378](), [salt/soc/merged.map.jinja:38-51]()

### Sigma Rule Package Selection

Security Onion offers four tiers of Sigma community rulesets configured via `sigmaRulePackages`:

- **core**: Essential detection rules for common threats
- **core+**: Core rules plus additional coverage
- **core++**: Extended ruleset with specialized detections  
- **all**: Complete Sigma community ruleset
- **emerging_threats_addon**: Optional add-on package

When the `sigmaRulePackages` setting changes, rules from the previous package that don't overlap are removed along with their overrides.

**Sources:** [salt/soc/soc_soc.yaml:374-378]()

### Enabled Sigma Rules Configuration

Rules are automatically enabled on import based on `enabledSigmaRules` configuration, which can be role-specific:

```yaml
enabledSigmaRules:
  default:
    - ruleset: "securityonion-*"
      level: ["high", "critical"]
  so-eval:
    - ruleset: "securityonion-*"
      level: ["medium", "high", "critical"]
```

The configuration supports filtering by `ruleset`, `level`, `product`, `category`, and `service` fields.

**Sources:** [salt/soc/soc_soc.yaml:317-335](), [salt/soc/merged.map.jinja:46-51]()

### Sigma Pipeline Processing

Sigma rules pass through two pipeline stages before execution:

1. **sigma_so_pipeline.yaml**: Security Onion's standard transformations
2. **sigma_final_pipeline.yaml**: User-customizable final processing

These pipelines modify field mappings, add transformations, and adapt rules for Security Onion's Elasticsearch schema.

**Sources:** [salt/soc/config.sls:121-135](), [salt/soc/enabled.sls:47-48]()

### ElastAlert Notification Configuration

The ElastAlert engine supports severity-based alerting with six severity levels (Sev 0-5):

| Severity Level | Configuration Parameter | Description |
|---------------|------------------------|-------------|
| Sev 0 (Default) | `additionalAlerters` | Default alerters used unless overridden |
| Sev 1 (Informational) | `additionalSev1Alerters` | Info severity or higher |
| Sev 2 (Low) | `additionalSev2Alerters` | Low severity or higher |
| Sev 3 (Medium) | `additionalSev3Alerters` | Medium severity or higher |
| Sev 4 (High) | `additionalSev4Alerters` | High or critical severity |
| Sev 5 (Critical) | `additionalSev5Alerters` | Critical severity only |

Each severity level has a corresponding `*AlertersParams` configuration for YAML-formatted alerter parameters following ElastAlert 2 documentation.

Custom alerters can be defined in `additionalUserDefinedNotifications` and triggered by adding tags to Sigma rules (e.g., `so.alerters.customAlerters`).

**Sources:** [salt/soc/soc_soc.yaml:204-316]()

## Strelka Engine (YARA Rules)

The Strelka engine performs file analysis using **YARA rules** to detect malicious file characteristics and patterns.

### YARA Rule Management Architecture

```mermaid
graph TB
    subgraph "Rule Sources"
        DefaultYara["Default YARA Rules<br/>securityonion-yara"]
        GitYara["Git Repositories<br/>rulesRepos"]
        CustomYara["Custom Rules<br/>via SOC UI"]
    end
    
    subgraph "Rule Storage"
        YaraDir["/opt/so/conf/strelka<br/>YARA Rule Files"]
        DetectionIdx["so-detection index<br/>Rule State"]
    end
    
    subgraph "File Processing"
        Upload["File Upload<br/>/nsm/soc/uploads"]
        Strelka["Strelka Scanner"]
        YaraExec["YARA Rule Execution"]
    end
    
    subgraph "Analysis Output"
        StrelkaES["Elasticsearch<br/>:strelka: dataset"]
        Alerts["Alert Generation"]
    end
    
    DefaultYara --> YaraDir
    GitYara --> YaraDir
    CustomYara --> DetectionIdx
    
    Upload --> Strelka
    YaraDir --> YaraExec
    DetectionIdx --> YaraExec
    
    Strelka --> YaraExec
    YaraExec --> StrelkaES
    StrelkaES --> Alerts
```

**Sources:** [salt/soc/soc_soc.yaml:463-521](), [salt/soc/enabled.sls:28]()

### YARA Rule Auto-Enable Configuration

Similar to Sigma rules, YARA rules can be automatically enabled on import:

```
autoEnabledYaraRules: "securityonion-yara"
```

This setting accepts a ruleset name pattern where rules matching `$Ruleset` format are enabled.

**Sources:** [salt/soc/soc_soc.yaml:483-487]()

### YARA Rule Repositories

Custom YARA repositories are configured through `rulesRepos` with the following structure:

```json
{
  "rulesetName": "my-yara-rules",
  "repo": "https://github.com/example/yara-rules",
  "branch": "main",
  "license": "Apache 2.0",
  "folder": "rules",
  "community": false
}
```

The `community` flag controls whether rules can be edited/deleted (`true`) or only tuned/duplicated (`false`).

**Sources:** [salt/soc/soc_soc.yaml:497-521]()

### AI-Enhanced YARA Analysis

Strelka supports AI-enhanced detection summaries through three configuration parameters:

- `aiRepoUrl`: URL to AI model repository
- `aiRepoBranch`: Branch to pull (defaults to default branch)
- `aiRepoPath`: Path within repository
- `showAiSummaries`: Enable/disable AI summary display

**Sources:** [salt/soc/soc_soc.yaml:464-478]()

## Suricata Engine (Network Signatures)

The Suricata engine provides network-based detection using **Suricata rules** (IDS signatures). Unlike ElastAlert and Strelka which are SOC modules, Suricata rules are managed through the SOC UI but deployed to Suricata sensors.

### Suricata Ruleset Architecture

```mermaid
graph TB
    subgraph "Rule Sources"
        ETOPEN["Emerging Threats Open<br/>ETOPEN ruleset"]
        ETPRO["Emerging Threats Pro<br/>ETPRO (with license)"]
        Custom["Custom Ruleset<br/>__custom__"]
        SOFilters["SO_FILTERS<br/>Logging Filters"]
        SOExtractions["SO_EXTRACTIONS<br/>File Extraction"]
    end
    
    subgraph "Ruleset Configuration"
        RulesetSources["rulesetSources array<br/>sourceType: url/directory/elasticsearch"]
    end
    
    subgraph "Deployment"
        LocalRules["/opt/so/saltstack/local/salt/suricata/rules"]
        Threshold["/opt/so/saltstack/local/salt/suricata/files<br/>threshold.config"]
    end
    
    subgraph "Sensor Execution"
        SuricataProc["Suricata Process<br/>on Sensor Nodes"]
    end
    
    subgraph "Alert Flow"
        EVE["EVE JSON<br/>alert/metadata"]
        Kafka["Kafka/Redis"]
        ESAlerts["Elasticsearch<br/>:suricata: dataset"]
    end
    
    ETOPEN --> RulesetSources
    ETPRO --> RulesetSources
    Custom --> RulesetSources
    SOFilters --> RulesetSources
    SOExtractions --> RulesetSources
    
    RulesetSources --> LocalRules
    RulesetSources --> Threshold
    
    LocalRules --> SuricataProc
    Threshold --> SuricataProc
    
    SuricataProc --> EVE
    EVE --> Kafka
    Kafka --> ESAlerts
```

**Sources:** [salt/soc/merged.map.jinja:71-102](), [salt/soc/enabled.sls:31-32]()

### Emerging Threats License Transformation

The Suricata engine automatically transforms the `Emerging-Threats` ruleset based on license key presence:

- **With license key**: Transforms to `ETPRO` with commercial rule URL
- **Without license key**: Uses `ETOPEN` with BSD-licensed rules
- **Airgap mode**: Sources from local directories (`/nsm/rules/suricata/etopen/` or `/nsm/rules/custom-local-repos/local-etpro-suricata/`)

**Sources:** [salt/soc/merged.map.jinja:104-148]()

### Custom Ruleset Management

The `__custom__` ruleset is automatically appended to `rulesetSources` if not present:

```python
CUSTOM_RULESET = {
  'name': '__custom__',
  'description': 'User-created custom rules created via the Detections module in the SOC UI',
  'sourceType': 'elasticsearch',
  'sourcePath': 'so_detection.ruleset:__custom__',
  'readOnly': false,
  'deleteUnreferenced': false,
  'license': 'Custom',
  'enabled': true
}
```

This ruleset stores user-created rules in the `so-detection` Elasticsearch index.

**Sources:** [salt/soc/merged.map.jinja:72-91]()

### SO_FILTERS and SO_EXTRACTIONS Rulesets

Security Onion provides two special rulesets enabled only when Suricata is the metadata engine (`GLOBALS.md_engine == 'SURICATA'`):

**SO_FILTERS** [salt/suricata/files/so_filters.rules:1-12]():
```
# Example filtering rules using config keyword
config dns any any -> any any (dns.query; content:"google.com"; 
  config: logging disable, type tx, scope tx; sid:1200000;)
```

**SO_EXTRACTIONS** [salt/suricata/files/so_extraction.rules:1-27]():
```
# File extraction rules
alert http any any -> any any (msg:"FILE pdf detected"; 
  filemagic:"PDF document"; filestore; noalert; sid:1100000; rev:1;)
```

**Sources:** [salt/soc/merged.map.jinja:93-102](), [salt/suricata/files/so_filters.rules:1-12](), [salt/suricata/files/so_extraction.rules:1-27]()

## Rule Repository Management

All detection engines share a common repository management system that supports multiple rule sources.

### Repository Source Types

Detection engines support three `sourceType` values for rule sources:

| Source Type | Description | Example Path |
|------------|-------------|--------------|
| `url` | HTTP/HTTPS repository | `https://github.com/example/rules` |
| `directory` | Local filesystem (airgap) | `/nsm/rules/custom-local-repos/local-sigma` |
| `elasticsearch` | So-detection index | `so_detection.ruleset:__custom__` |

**Sources:** [salt/soc/merged.map.jinja:53-68]()

### Airgap Mode Transformation

When `GLOBALS.airgap` is true, the system transforms repository sources from `url` to `directory` automatically:

```python
if GLOBALS.airgap:
  do SOCMERGED.config.server.modules.elastalertengine.update({
    'rulesRepos': SOCMERGED.config.server.modules.elastalertengine.rulesRepos.airgap
  })
  do SOCMERGED.config.server.modules.strelkaengine.update({
    'rulesRepos': SOCMERGED.config.server.modules.strelkaengine.rulesRepos.airgap
  })
```

In airgap mode, auto-update is also disabled:

```python
if pillar.global.airgap:
  do SOCMERGED.config.server.modules.elastalertengine.update({'autoUpdateEnabled': false})
  do SOCMERGED.config.server.modules.strelkaengine.update({'autoUpdateEnabled': false})
```

**Sources:** [salt/soc/merged.map.jinja:53-67](), [salt/soc/merged.map.jinja:163-167]()

### Custom Local Repositories

Security Onion creates template Git repositories for custom rules at installation:

- `/nsm/rules/custom-local-repos/local-sigma/`
- `/nsm/rules/custom-local-repos/local-yara/`
- `/nsm/rules/custom-local-repos/local-suricata/`
- `/nsm/rules/custom-local-repos/local-etpro-suricata/` (for ETPRO airgap)

Each repository includes a README with instructions for adding custom rules.

**Sources:** [salt/soc/config.sls:218-283]()

### Community Rules Import Frequency

Both ElastAlert and Strelka engines check for rule updates at configurable intervals:

- `communityRulesImportFrequencySeconds`: Frequency to check for new rules
- `integrityCheckFrequencySeconds`: Frequency to verify deployed rule integrity
- `autoUpdateEnabled`: Enable/disable automatic rule updates

**Sources:** [salt/soc/soc_soc.yaml:340-348](), [salt/soc/soc_soc.yaml:488-496]()

## AI-Enhanced Detections

All three detection engines support AI-enhanced detection summaries through a common configuration pattern:

```mermaid
graph LR
    subgraph "AI Configuration"
        RepoURL["aiRepoUrl<br/>AI Model Repository"]
        RepoBranch["aiRepoBranch<br/>Branch Selection"]
        RepoPath["aiRepoPath<br/>Path in Repo"]
    end
    
    subgraph "Local Storage"
        AIDir["/opt/so/conf/soc/ai_summary_repos"]
    end
    
    subgraph "Detection UI"
        Summaries["showAiSummaries<br/>Toggle Display"]
        DetectionView["Detection Details"]
    end
    
    RepoURL --> AIDir
    RepoBranch --> AIDir
    RepoPath --> AIDir
    
    AIDir --> DetectionView
    Summaries --> DetectionView
```

Each engine has identical AI configuration parameters:
- ElastAlert: `config.server.modules.elastalertengine.{aiRepoUrl,aiRepoBranch,aiRepoPath,showAiSummaries}`
- Strelka: `config.server.modules.strelkaengine.{aiRepoUrl,aiRepoBranch,aiRepoPath,showAiSummaries}`
- Suricata: `config.server.modules.suricataengine.{aiRepoUrl,aiRepoBranch,aiRepoPath,showAiSummaries}`

**Sources:** [salt/soc/soc_soc.yaml:189-203](), [salt/soc/soc_soc.yaml:464-478](), [salt/soc/soc_soc.yaml:523-537](), [salt/soc/config.sls:210-216]()

## Detection Backup and Version Control

Security Onion automatically backs up custom detections and all rule overrides to a Git repository using the `so-detections-backup.py` script.

### Detection Backup Architecture

```mermaid
graph TB
    subgraph "Elasticsearch Storage"
        CustomQuery["Query: so_detection.ruleset = __custom__"]
        OverrideQuery["Query: exists so_detection.overrides"]
        DetectionIndex["so-detection index"]
    end
    
    subgraph "Backup Script"
        BackupScript["/opt/so/conf/soc/so-detections-backup.py<br/>Python Script"]
        Auth["Authentication<br/>/opt/so/conf/elasticsearch/curl.config"]
    end
    
    subgraph "Git Repository"
        BackupRepo["/nsm/backup/detections/repo"]
        SigmaFolder["sigma/<br/>Custom Sigma Rules"]
        YaraFolder["yara/<br/>Custom YARA Rules"]
        SuricataFolder["suricata/<br/>Custom Suricata Rules"]
        OverrideFolder["*/overrides/<br/>Rule Overrides"]
    end
    
    subgraph "Scheduling"
        Cron["Cron Job<br/>Daily at midnight"]
    end
    
    DetectionIndex --> CustomQuery
    DetectionIndex --> OverrideQuery
    
    CustomQuery --> BackupScript
    OverrideQuery --> BackupScript
    Auth --> BackupScript
    
    BackupScript --> BackupRepo
    BackupRepo --> SigmaFolder
    BackupRepo --> YaraFolder
    BackupRepo --> SuricataFolder
    BackupRepo --> OverrideFolder
    
    Cron --> BackupScript
```

**Sources:** [salt/soc/files/soc/so-detections-backup.py:1-127](), [salt/soc/config.sls:99-119]()

### Backup Script Queries

The backup script uses two Elasticsearch queries:

**Custom Detections Query** [salt/soc/files/soc/so-detections-backup.py:24]():
```python
QUERY_DETECTIONS = '{"query": {"bool": {"must": [{"match_all": {}}, 
  {"term": {"so_detection.ruleset": "__custom__"}}]}},"size": 10000}'
```

**Overrides Query** [salt/soc/files/soc/so-detections-backup.py:25]():
```python
QUERY_OVERRIDES = '{"query": {"bool": {"must": [{"exists": 
  {"field": "so_detection.overrides"}}]}},"size": 10000}'
```

**Sources:** [salt/soc/files/soc/so-detections-backup.py:22-26]()

### Backup File Organization

The backup script organizes files by language and type:

- **Custom Rules**: `/{language}/{publicId}.{extension}`
  - Sigma: `.yaml` extension
  - YARA/Suricata: `.txt` extension
  
- **Overrides**: `/{language}/overrides/{publicId}.{extension}`
  - Each override stored as JSON or YAML

**Sources:** [salt/soc/files/soc/so-detections-backup.py:41-63]()

### Git Commit Process

The backup script automatically commits changes with these steps:

1. Initialize Git repository if not present [salt/soc/files/soc/so-detections-backup.py:65-69]()
2. Configure Git user as `securityonion@local.invalid` [salt/soc/files/soc/so-detections-backup.py:73-74]()
3. Stage all changes [salt/soc/files/soc/so-detections-backup.py:75]()
4. Commit with message "Update detections and overrides" [salt/soc/files/soc/so-detections-backup.py:78]()
5. Skip commit if no changes detected [salt/soc/files/soc/so-detections-backup.py:79-84]()

**Sources:** [salt/soc/files/soc/so-detections-backup.py:65-84]()

### Backup Schedule

The detection backup runs via cron daily at midnight:

```yaml
crondetectionsbackup:
  cron.present:
    - name: python3 /opt/so/conf/soc/so-detections-backup.py &>> /opt/so/log/soc/detections-backup.log
    - identifier: detections-backup
    - minute: '0'
    - hour: '0'
```

**Sources:** [salt/soc/config.sls:110-119]()

## Configuration Architecture

### Detection Engine Module Structure

All detection engines follow a common configuration pattern in SOC's `soc.json`:

```mermaid
graph TB
    subgraph "SOC Configuration Root"
        SocConfig["config.server.modules"]
    end
    
    subgraph "Engine Modules"
        ElastAlertMod["elastalertengine"]
        StrelkaMod["strelkaengine"]
        SuricataMod["suricataengine"]
    end
    
    subgraph "Common Configuration"
        RulesRepos["rulesRepos<br/>Git repositories"]
        AutoUpdate["autoUpdateEnabled<br/>Auto-update toggle"]
        ImportFreq["communityRulesImportFrequencySeconds<br/>Update interval"]
        IntegrityFreq["integrityCheckFrequencySeconds<br/>Integrity check interval"]
        AIConfig["AI Configuration<br/>aiRepoUrl, aiRepoBranch, aiRepoPath, showAiSummaries"]
    end
    
    subgraph "Engine-Specific Config"
        SigmaPackages["sigmaRulePackages<br/>Sigma only"]
        EnabledSigma["enabledSigmaRules<br/>Sigma only"]
        Alerters["Notification Alerters<br/>Sigma only"]
        RulesetSources["rulesetSources<br/>Suricata only"]
    end
    
    SocConfig --> ElastAlertMod
    SocConfig --> StrelkaMod
    SocConfig --> SuricataMod
    
    ElastAlertMod --> RulesRepos
    StrelkaMod --> RulesRepos
    SuricataMod --> RulesetSources
    
    ElastAlertMod --> AutoUpdate
    StrelkaMod --> AutoUpdate
    
    ElastAlertMod --> ImportFreq
    StrelkaMod --> ImportFreq
    
    ElastAlertMod --> IntegrityFreq
    StrelkaMod --> IntegrityFreq
    
    ElastAlertMod --> AIConfig
    StrelkaMod --> AIConfig
    SuricataMod --> AIConfig
    
    ElastAlertMod --> SigmaPackages
    ElastAlertMod --> EnabledSigma
    ElastAlertMod --> Alerters
```

**Sources:** [salt/soc/soc_soc.yaml:188-538]()

### Detection Module Lifecycle

Detection modules are conditionally included based on the `detectionsEnabled` flag:

```python
if not SOCMERGED.config.server.client.detectionsEnabled:
  do SOCMERGED.config.server.modules.pop('elastalertengine')
  do SOCMERGED.config.server.modules.pop('strelkaengine')
  do SOCMERGED.config.server.modules.pop('suricataengine')
```

**Sources:** [salt/soc/merged.map.jinja:158-167]()

### Volume Bindings for Detection Data

The SOC container mounts all detection-related directories:

| Volume Mount | Purpose | Permissions |
|--------------|---------|-------------|
| `/nsm/rules:/nsm/rules:rw` | Rule storage base | Read-write |
| `/opt/so/conf/strelka:/opt/sensoroni/yara:rw` | YARA rules | Read-write |
| `/opt/so/conf/sigma:/opt/sensoroni/sigma:rw` | Sigma rules | Read-write |
| `/opt/so/rules/elastalert/rules:/opt/sensoroni/elastalert:rw` | ElastAlert rules | Read-write |
| `/opt/so/saltstack/local/salt/suricata/rules:/opt/sensoroni/suricata/rules:rw` | Suricata rules | Read-write |
| `/opt/so/saltstack/local/salt/suricata/files:/opt/sensoroni/suricata/threshold:rw` | Threshold config | Read-write |
| `/opt/so/conf/soc/ai_summary_repos:/opt/sensoroni/ai_summary_repos:rw` | AI summaries | Read-write |

**Sources:** [salt/soc/enabled.sls:26-41]()

### Detection Runtime Status Monitoring

A cron job monitors detection engine runtime status every 10 minutes:

```yaml
crondetectionsruntime:
  cron.present:
    - name: /usr/sbin/so-detections-runtime-status cron
    - identifier: detections-runtime-status
    - minute: '*/10'
```

**Sources:** [salt/soc/config.sls:99-108]()

---

# Page: Custom Rule Management

# Custom Rule Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/soc/config.sls](salt/soc/config.sls)
- [salt/soc/defaults.yaml](salt/soc/defaults.yaml)
- [salt/soc/enabled.sls](salt/soc/enabled.sls)
- [salt/soc/files/soc/detections_custom_repo_template_readme.jinja](salt/soc/files/soc/detections_custom_repo_template_readme.jinja)
- [salt/soc/files/soc/so-detections-backup.py](salt/soc/files/soc/so-detections-backup.py)
- [salt/soc/files/soc/so-detections-backup_test.py](salt/soc/files/soc/so-detections-backup_test.py)
- [salt/soc/merged.map.jinja](salt/soc/merged.map.jinja)
- [salt/soc/soc_soc.yaml](salt/soc/soc_soc.yaml)
- [salt/suricata/files/so_extraction.rules](salt/suricata/files/so_extraction.rules)
- [salt/suricata/files/so_filters.rules](salt/suricata/files/so_filters.rules)

</details>



## Purpose and Scope

This document describes the custom rule management system in Security Onion, which enables users to maintain their own detection rules and rule overrides across three detection engines: ElastAlert (Sigma rules), Strelka (YARA rules), and Suricata (network signatures). It covers the Git-based workflow for custom rules, the automatic backup system for detections created via the SOC UI, and the override mechanism for tuning community rules.

## Custom Rule Management Architecture

The custom rule management system in Security Onion provides multiple pathways for managing detection rules across different engines. The architecture consists of Git-based local repositories for custom rules, an Elasticsearch-backed storage system for rules created through the SOC UI, and an automated backup mechanism.

**Custom Rule Management Data Flow**

```mermaid
flowchart TD
    subgraph "Rule Sources"
        A["Git Local Repos<br/>/nsm/rules/custom-local-repos/"]
        B["SOC UI<br/>Detections Module"]
        C["Community Repos<br/>rulesRepos config"]
    end
    
    subgraph "Detection Engines"
        D["ElastAlert<br/>Sigma Rules"]
        E["Strelka<br/>YARA Rules"]
        F["Suricata<br/>Network Signatures"]
    end
    
    subgraph "Storage"
        G["Elasticsearch<br/>so-detection index"]
        H["Filesystem<br/>/opt/so/rules/elastalert/rules<br/>/opt/so/conf/strelka<br/>/opt/so/saltstack/local/salt/suricata/rules"]
    end
    
    subgraph "Backup System"
        I["so-detections-backup.py<br/>Daily cron"]
        J["Git Backup Repo<br/>/nsm/backup/detections/repo"]
    end
    
    A --> D
    A --> E
    A --> F
    C --> D
    C --> E
    C --> F
    B --> G
    
    G --> D
    G --> E
    G --> F
    G --> I
    
    D --> H
    E --> H
    F --> H
    
    I --> J
```

The system supports three primary methods for managing custom rules:

1. **Local Git Repositories**: Template repositories are automatically created at `/nsm/rules/custom-local-repos/` for each detection engine
2. **SOC UI Creation**: Rules created through the Detections module are stored in the `so-detection` Elasticsearch index under the `__custom__` ruleset
3. **Remote Git Repositories**: Additional repositories can be configured through the `rulesRepos` settings

Sources:
- [salt/soc/config.sls:218-265]()
- [salt/soc/merged.map.jinja:71-91]()
- [salt/soc/files/soc/so-detections-backup.py:1-127]()

## Local Custom Rule Repositories

Security Onion automatically creates template Git repositories for each detection engine type, providing a standardized location for custom rules maintained outside the SOC UI.

**Repository Structure**

| Repository Path | Detection Engine | File Extensions | Purpose |
|----------------|------------------|-----------------|---------|
| `/nsm/rules/custom-local-repos/local-sigma/` | ElastAlert (Sigma) | `.yml`, `.yaml` | Custom Sigma rules for log-based detections |
| `/nsm/rules/custom-local-repos/local-yara/` | Strelka (YARA) | `.yar` | Custom YARA rules for file analysis |
| `/nsm/rules/custom-local-repos/local-suricata/` | Suricata | `.rules` | Custom Suricata rules for network traffic |
| `/nsm/rules/custom-local-repos/local-etpro-suricata/` | Suricata (ETPRO) | `.tar.gz` | ETPRO rules for airgap deployments |

Each repository is initialized with a README file that provides instructions for adding custom rules. The repositories are owned by the `socore` user (UID 939) and group (GID 939).

**Repository Configuration in Detection Engines**

The `__custom__` ruleset is automatically configured in the detection engines:

```yaml
# Example from merged.map.jinja
CUSTOM_RULESET = {
  'name': '__custom__',
  'description': 'User-created custom rules created via the Detections module in the SOC UI',
  'sourceType': 'elasticsearch',
  'sourcePath': 'so_detection.ruleset:__custom__',
  'readOnly': false,
  'deleteUnreferenced': false,
  'license': 'Custom',
  'enabled': true
}
```

This ruleset is automatically appended to `suricataengine.rulesetSources` and similarly configured for other engines.

Sources:
- [salt/soc/config.sls:218-292]()
- [salt/soc/merged.map.jinja:71-91]()
- [salt/soc/files/soc/detections_custom_repo_template_readme.jinja:1-149]()

## Git Workflow for Custom Rules

The local custom rule repositories use Git to track changes, enabling version control, change history, and rollback capabilities.

**Adding a Custom Rule (Example: Sigma)**

```bash
# Navigate to the Sigma custom repository
cd /nsm/rules/custom-local-repos/local-sigma

# Handle git ownership (first time only)
git config --global --add safe.directory /nsm/rules/custom-local-repos/local-sigma

# Configure git identity (first time only, omit --global)
git config user.email "analyst@example.com"
git config user.name "Security Analyst"

# Create a new Sigma rule
vi my_custom_rule.yml

# Stage the new rule
git add my_custom_rule.yml

# Commit the rule
git commit -m "Add custom Sigma rule for suspicious PowerShell"

# Ensure proper ownership
sudo chown -R socore:socore my_custom_rule.yml
```

The same workflow applies to YARA rules (`.yar` extension) in `/nsm/rules/custom-local-repos/local-yara/` and Suricata rules (`.rules` extension) in `/nsm/rules/custom-local-repos/local-suricata/`.

**Detection Engine Synchronization**

The detection engines automatically sync rules from configured repositories based on the `communityRulesImportFrequencySeconds` setting:

| Engine | Default Sync Frequency | Configuration Path |
|--------|----------------------|-------------------|
| ElastAlert (Sigma) | 86400 seconds (24 hours) | `soc.config.server.modules.elastalertengine.communityRulesImportFrequencySeconds` |
| Strelka (YARA) | 86400 seconds (24 hours) | `soc.config.server.modules.strelkaengine.communityRulesImportFrequencySeconds` |

Manual synchronization can be triggered through the SOC Detections module via **Options → [Engine] → Full Update**.

Sources:
- [salt/soc/files/soc/detections_custom_repo_template_readme.jinja:103-148]()
- [salt/soc/soc_soc.yaml:340-344]()
- [salt/soc/soc_soc.yaml:488-492]()

## Detection Backup System

The `so-detections-backup.py` script provides automated backup of custom detections and rule overrides from Elasticsearch to a Git repository on disk. This ensures that rules created through the SOC UI are preserved and versioned.

**Backup System Architecture**

```mermaid
sequenceDiagram
    participant Cron as "Daily Cron Job"
    participant Script as "so-detections-backup.py"
    participant ES as "Elasticsearch<br/>so-detection index"
    participant FS as "Filesystem<br/>/nsm/backup/detections/repo"
    participant Git as "Git Repository"
    
    Cron->>Script: Execute daily at midnight
    Script->>Script: Read auth from<br/>/opt/so/conf/elasticsearch/curl.config
    
    Script->>ES: Query custom detections<br/>ruleset:__custom__
    ES->>Script: Return custom detection documents
    
    Script->>ES: Query rule overrides<br/>exists:so_detection.overrides
    ES->>Script: Return override documents
    
    loop For each custom detection
        Script->>FS: Write detection content to<br/>language/publicId.ext
    end
    
    loop For each override
        Script->>FS: Write override to<br/>language/overrides/publicId.ext
    end
    
    Script->>Git: git add .
    Script->>Git: git commit -m "Update detections and overrides"
    Git->>Script: Commit status
    Script->>Cron: Backup complete
```

**Backup Script Implementation**

The backup script queries Elasticsearch using two specific queries:

1. **Custom Detections Query**: Retrieves all rules in the `__custom__` ruleset
   ```json
   {
     "query": {
       "bool": {
         "must": [
           {"match_all": {}},
           {"term": {"so_detection.ruleset": "__custom__"}}
         ]
       }
     },
     "size": 10000
   }
   ```

2. **Overrides Query**: Retrieves all rules with overrides defined
   ```json
   {
     "query": {
       "bool": {
         "must": [
           {"exists": {"field": "so_detection.overrides"}}
         ]
       }
     },
     "size": 10000
   }
   ```

**Backup Directory Structure**

The backup system creates the following directory structure:

```
/nsm/backup/detections/repo/
├── .git/                    # Git repository metadata
├── sigma/                   # Sigma rules
│   ├── rule-id-1.yaml
│   ├── rule-id-2.yaml
│   └── overrides/          # Sigma rule overrides
│       ├── rule-id-3.yaml
│       └── rule-id-4.yaml
├── yara/                    # YARA rules
│   ├── rule-id-5.txt
│   └── overrides/          # YARA rule overrides
│       └── rule-id-6.txt
└── suricata/               # Suricata rules
    ├── rule-id-7.txt
    └── overrides/          # Suricata rule overrides
        └── rule-id-8.txt
```

**Backup Schedule**

The backup runs daily via cron:

```bash
# From config.sls
0 0 * * * python3 /opt/so/conf/soc/so-detections-backup.py &>> /opt/so/log/soc/detections-backup.log
```

Manual backups can be triggered by running the script directly:

```bash
sudo python3 /opt/so/conf/soc/so-detections-backup.py
```

The script supports command-line options:
- `--output` or `-o`: Specify output directory (default: `/nsm/backup/detections/repo`)
- `--index` or `-i`: Specify Elasticsearch index (default: `so-detection`)

Sources:
- [salt/soc/files/soc/so-detections-backup.py:1-127]()
- [salt/soc/config.sls:91-119]()

## Rule Override Mechanisms

Rule overrides allow users to tune community rules without modifying the original rule content. Overrides are stored as part of the rule document in the `so-detection` Elasticsearch index and are automatically backed up by the detection backup system.

**Override Types by Detection Engine**

| Engine | Override Capabilities | Storage Format |
|--------|----------------------|----------------|
| ElastAlert (Sigma) | Modify severity, alerters, query logic | YAML object |
| Strelka (YARA) | Enable/disable rules, modify metadata | JSON object |
| Suricata | Modify thresholds, suppression, enable/disable | JSON object |

**Override Storage in Elasticsearch**

Overrides are stored in the `so_detection.overrides` field as an array of override objects:

```json
{
  "_source": {
    "so_detection": {
      "publicId": "rule-uuid",
      "content": "original rule content",
      "language": "sigma",
      "overrides": [
        {
          "type": "severity",
          "value": "high",
          "reason": "Increased severity for our environment"
        }
      ]
    }
  }
}
```

The backup system extracts these overrides and stores them separately in the `overrides/` subdirectory for each engine type, allowing for version control and easy restoration.

**Override Application**

Overrides are applied when the detection engine synchronizes rules:

1. The engine reads the rule from its source (community repository or custom repository)
2. The engine checks for any overrides in the `so-detection` index
3. Overrides are applied to the rule before deployment
4. The modified rule is written to the engine's active rule directory

Sources:
- [salt/soc/files/soc/so-detections-backup.py:52-63]()
- [salt/soc/files/soc/so-detections-backup.py:114-117]()

## Remote Rule Repository Configuration

In addition to local Git repositories, Security Onion supports configuring remote Git repositories for rule synchronization. This enables teams to maintain centralized rule repositories or consume rules from external sources.

**Repository Configuration Structure**

Remote repositories are configured through the SOC Configuration interface under the `rulesRepos` settings for each detection engine:

```yaml
# Example from soc_soc.yaml
rulesRepos:
  description: "Custom Git repositories to pull rules from"
  global: True
  advanced: True
  forcedType: "[]{}"
  syntax: json
  uiElements:
    - field: rulesetName
      label: Ruleset Name
    - field: repo
      label: Repo URL
      required: True
    - field: branch
      label: Branch
    - field: license
      label: License
      required: True
    - field: folder
      label: Folder
    - field: community
      label: Community
      forcedType: bool
```

**Repository Definition Example**

```json
[
  {
    "rulesetName": "Custom Enterprise Rules",
    "repo": "https://github.com/example/enterprise-sigma-rules.git",
    "branch": "main",
    "license": "MIT",
    "folder": "rules/windows",
    "community": false
  }
]
```

**Airgap vs Connected Mode**

The system automatically selects the appropriate repository configuration based on deployment mode:

```python
# From merged.map.jinja
if GLOBALS.airgap:
    SOCMERGED.config.server.modules.elastalertengine.rulesRepos = 
        SOCMERGED.config.server.modules.elastalertengine.rulesRepos.airgap
else:
    SOCMERGED.config.server.modules.elastalertengine.rulesRepos = 
        SOCMERGED.config.server.modules.elastalertengine.rulesRepos.default
```

In airgap mode, repositories are expected to be available locally or via local mirrors.

**Community vs Custom Repositories**

The `community` flag determines rule management capabilities:

| Flag Value | Edit Capability | Delete Capability | Duplicate Capability | Override Capability |
|------------|----------------|-------------------|---------------------|---------------------|
| `true` | No | No | Yes | Yes |
| `false` | Yes | Yes | Yes | Yes |

Community-flagged rules are treated as read-only in the SOC UI, but can be duplicated for customization and tuned via overrides.

Sources:
- [salt/soc/soc_soc.yaml:349-373]()
- [salt/soc/soc_soc.yaml:497-521]()
- [salt/soc/merged.map.jinja:53-68]()

## Best Practices

When managing users in Security Onion, consider the following best practices:

1. **Principle of Least Privilege**: Assign users only the permissions they need to perform their duties.
2. **Regular Access Reviews**: Periodically review user access and permissions to ensure they remain appropriate.
3. **Enable MFA**: Use the `forceUserOtp` setting to require multi-factor authentication for all users.
4. **Role Standardization**: Create standardized roles based on job functions to simplify user management.
5. **Documentation**: Maintain documentation of custom roles and their associated permissions.

By following these practices, administrators can maintain a secure and well-organized user management system in Security Onion.

## Summary

The user management system in Security Onion provides a flexible and secure way to control access to the platform. Through role-based access control and support for multi-factor authentication, administrators can ensure that users have appropriate access to the platform's features and data. The system is integrated with other components of Security Onion to provide unified access control across the platform.

---

# Page: Elastic Fleet and Agent Management

# Elastic Fleet and Agent Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elasticfleet/artifact_registry.sls](salt/elasticfleet/artifact_registry.sls)
- [salt/elasticfleet/config.sls](salt/elasticfleet/config.sls)
- [salt/elasticfleet/defaults.yaml](salt/elasticfleet/defaults.yaml)
- [salt/elasticfleet/enabled.sls](salt/elasticfleet/enabled.sls)
- [salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json](salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json)
- [salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json](salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json)
- [salt/elasticfleet/integration-defaults.map.jinja](salt/elasticfleet/integration-defaults.map.jinja)
- [salt/elasticfleet/soc_elasticfleet.yaml](salt/elasticfleet/soc_elasticfleet.yaml)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-common](salt/elasticfleet/tools/sbin/so-elastic-fleet-common)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update)
- [salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy](salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy)
- [salt/elasticsearch/tools/sbin_jinja/so-catrust](salt/elasticsearch/tools/sbin_jinja/so-catrust)
- [salt/kafka/ca.sls](salt/kafka/ca.sls)
- [salt/kafka/tools/sbin_jinja/so-kafka-trust](salt/kafka/tools/sbin_jinja/so-kafka-trust)
- [salt/logstash/defaults.yaml](salt/logstash/defaults.yaml)
- [salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja](salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja)
- [salt/logstash/soc_logstash.yaml](salt/logstash/soc_logstash.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-fleet-reset](salt/manager/tools/sbin_jinja/so-elastic-fleet-reset)

</details>



## Purpose and Scope

This document explains the Elastic Fleet and Agent Management components in Security Onion. These components facilitate the deployment, configuration, and management of Elastic Agents across the Security Onion environment. Elastic Fleet enables centralized management of data collection, while Elastic Agents serve as the lightweight data collectors deployed to endpoints.

Sources:
- [salt/elasticfleet/defaults.yaml]()
- [salt/elasticfleet/enabled.sls]()
- [salt/elasticagent/enabled.sls]()

## Architecture Overview

```mermaid
flowchart TD
    subgraph "Fleet Management"
        A["Fleet Server Container<br/>so-elastic-fleet"] --> B["Elasticsearch<br/>so-elasticsearch"]
        C["Package Registry<br/>so-elastic-fleet-package-registry"] --> A
    end
    
    subgraph "Agent Deployment"
        D["Elastic Agent<br/>so-elastic-agent"] --> A
        A --> D
    end
    
    subgraph "Data Flow"
        D --> E["Logstash<br/>so-logstash"]
        E --> B
        B --> F["Kibana<br/>so-kibana"]
    end
    
    subgraph "Configuration Management"
        G["Salt Configuration<br/>elasticfleet/*.sls"] --> A
        G --> D
        H["Integration Packages"] --> C
    end
```

The Elastic Fleet architecture in Security Onion consists of several key components working together to enable effective agent management and data collection.

Sources:
- [salt/elasticfleet/enabled.sls:74-125]()
- [salt/elasticagent/enabled.sls:15-59]()
- [salt/elastic-fleet-package-registry/enabled.sls:15-47]()

## Key Components

### Fleet Server

The Fleet Server is the central management component for Elastic Agents. It handles:
- Agent enrollment and authentication
- Policy distribution to agents
- Agent status monitoring
- Artifact distribution

The Fleet Server runs as a Docker container named `so-elastic-fleet` and communicates with Elasticsearch for storing agent information and configurations.

```mermaid
flowchart LR
    A["Client"] -- "HTTPS:8220" --> B["Fleet Server<br/>so-elastic-fleet"]
    B -- "HTTPS:9200" --> C["Elasticsearch<br/>so-elasticsearch"]
    B -- "Certificate-based auth" --> D["Elastic Agents"]
    E["Salt Configuration"] -- "Configures" --> B
```

Sources:
- [salt/elasticfleet/enabled.sls:74-125]()
- [salt/elasticfleet/config.sls:26-42]()

### Elastic Agent

Elastic Agents are lightweight, unified data collectors deployed across Security Onion nodes. Each agent:
- Collects data from various sources based on its configured integrations
- Securely transmits data to Logstash and Elasticsearch
- Manages its own lifecycle and configuration updates

Agents run in Docker containers and are managed by the Fleet Server.

Sources:
- [salt/elasticagent/enabled.sls:15-59]()
- [salt/elasticagent/files/elastic-agent.yml.jinja]()

### Package Registry

The Package Registry serves as a repository for integration packages that extend agent capabilities. It:
- Stores and serves integration packages
- Enables custom integrations for Security Onion
- Provides a catalog of available data collection methods

```mermaid
flowchart LR
    A["Fleet Server"] -- "Requests packages" --> B["Package Registry<br/>so-elastic-fleet-package-registry"]
    B -- "Provides integration packages" --> A
    A -- "Deploys integrations" --> C["Elastic Agents"]
    D["Custom Integration Files"] -- "Loaded into" --> B
```

Sources:
- [salt/elastic-fleet-package-registry/enabled.sls:15-47]()
- [salt/elasticfleet/config.sls:136-150]()

## Deployment and Configuration

### Fleet Server Configuration

Fleet Server configuration is managed through Salt states and includes:

| Configuration Aspect | Description | Configuration Path |
|---------------------|-------------|-------------------|
| Authentication | Certificate-based authentication with Elasticsearch | `/etc/pki/elasticfleet-server.crt` |
| Network Settings | Host and port bindings for agent communication | Docker port bindings |
| Elasticsearch Connection | Connection parameters for the backend datastore | Environment variables |
| Auto-configuration | Settings for automatic updates of configurations | `config.server.enable_auto_configuration` |

The Fleet Server automatically configures Logstash outputs and server URLs when enabled through the `enable_auto_configuration` setting.

Sources:
- [salt/elasticfleet/enabled.sls:27-45]()
- [salt/elasticfleet/config.sls:1-42]()

### Elastic Agent Configuration

Elastic Agents are configured using a YAML file that defines:

- Data collection inputs (logfile, tcp, udp)
- Output destinations (Elasticsearch)
- Processing pipelines
- Authentication settings

The configuration includes integrations for various data sources such as Zeek logs, Suricata events, and system logs.

Sources:
- [salt/elasticagent/files/elastic-agent.yml.jinja:1-484]()
- [salt/elasticagent/enabled.sls:15-59]()

### Integration Management

Integrations extend agent capabilities for collecting specific types of data. Security Onion includes:

- Base integrations for common data sources (logs, system, network)
- Optional integrations that can be enabled per node
- Custom integrations for Security Onion-specific collectors

Integration configurations are stored in `/opt/so/conf/elastic-fleet/integrations` and are managed through Salt states.

```mermaid
flowchart TB
    A["Integration Configuration<br/>/opt/so/conf/elastic-fleet/integrations"] -- "Applied to" --> B["Fleet Server"]
    B -- "Deploys to" --> C["Elastic Agents"]
    
    D["Optional Integrations<br/>/opt/so/conf/elastic-fleet/integrations-optional"] -- "Selectively enabled" --> B
    
    E["Integration Package Updates<br/>so-elastic-fleet-package-upgrade"] --> F["Package Registry"]
    F -- "Provides packages to" --> B
```

Sources:
- [salt/elasticfleet/config.sls:136-206]()
- [salt/elasticfleet/enabled.sls:127-165]()

## Data Flow

### Data Collection and Processing

```mermaid
flowchart LR
    subgraph "Data Sources"
        A1["Zeek Logs"]
        A2["Suricata Events"]
        A3["System Logs"]
        A4["Windows Events"]
        A5["Custom Sources"]
    end
    
    subgraph "Elastic Agent"
        B["Inputs<br/>(logfile, tcp, udp)"]
        C["Processors<br/>(filter, transform)"]
    end
    
    subgraph "Central Processing"
        D["Logstash<br/>Pipelines"]
        E["Elasticsearch<br/>Ingest Pipelines"]
    end
    
    subgraph "Storage"
        F["Elasticsearch<br/>Indices"]
    end
    
    A1 & A2 & A3 & A4 & A5 --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Elastic Agents collect data from various sources and send it for centralized processing in Logstash and Elasticsearch before storage in appropriate indices.

Sources:
- [salt/elasticagent/files/elastic-agent.yml.jinja:24-483]()
- [salt/logstash/enabled.sls:1-145]()
- [salt/elasticsearch/enabled.sls:1-233]()

### Index Management

Data collected by Elastic Agents is stored in Elasticsearch indices based on data type. Index lifecycle management (ILM) policies automatically handle index rotation, retention, and deletion.

| Index Pattern | Description | ILM Policy |
|---------------|-------------|------------|
| `logs-*-so*` | General logs from agents | so-common-logs |
| `logs-elastic_agent-*` | Agent operational logs | so-logs-elastic_agent-logs |
| `logs-import-so*` | Imported data logs | so-import-logs |
| `logs-kratos-so*` | Authentication logs | so-kratos-logs |

Sources:
- [salt/elasticsearch/defaults.yaml:131-1301]()
- [salt/elasticsearch/soc_elasticsearch.yaml]()

## Management Operations

### Agent Registration and Enrollment

New agents are enrolled with the Fleet Server through a token-based authentication process. The Fleet Server validates the agent identity and assigns appropriate policies.

```mermaid
sequenceDiagram
    participant A as "New Elastic Agent"
    participant B as "Fleet Server"
    participant C as "Elasticsearch"
    
    A->>B: Enrollment Request (with token)
    B->>C: Validate Token
    C->>B: Token Valid
    B->>A: Enrollment Successful
    B->>A: Send Agent Policy
    A->>B: Send Status & Data
```

Sources:
- [salt/elasticfleet/enabled.sls:73-125]()
- [salt/elasticfleet/enabled.sls:143-146]()

### Agent Updates and Upgrades

The system includes mechanisms for keeping Elastic Agents up to date:

1. `so-elastic-agent-grid-upgrade` - Upgrades all agents in the grid
2. `so-elastic-fleet-package-upgrade` - Updates integration packages
3. Automatic artifact synchronization to Fleet Nodes

Sources:
- [salt/elasticfleet/enabled.sls:143-157]()
- [salt/elasticfleet/enabled.sls:65-71]()

### Fleet Server URL Management

The system automatically configures Fleet Server URLs based on node settings. The `so-elastic-fleet-artifacts-url-update` script ensures that agent artifact URLs are properly configured.

This includes:
- Default URLs for the local Fleet Server
- URLs for additional Fleet Servers in the environment
- URLs for Elastic artifact downloads

Sources:
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-artifacts-url-update:1-91]()

## Integration with Security Onion Components

Elastic Fleet and Agent Management integrates with other Security Onion components:

```mermaid
flowchart TB
    A["Elastic Fleet<br/>Management"] --- B["Elasticsearch<br/>Data Storage"]
    A --- C["Kibana<br/>Visualization"]
    A --- D["Logstash<br/>Data Processing"]
    
    E["Elastic Agents"] --- F["Zeek<br/>Network Monitoring"]
    E --- G["Suricata<br/>Intrusion Detection"]
    E --- H["System Logs"]
    E --- I["Strelka<br/>File Analysis"]
    
    E --- A
```

The integration enables comprehensive data collection from Security Onion's various security tools and centralizes management of the collection process.

Sources:
- [salt/elasticsearch/enabled.sls:1-233]()
- [salt/logstash/enabled.sls:1-145]()
- [salt/kibana/enabled.sls:1-68]()
- [salt/elasticagent/files/elastic-agent.yml.jinja:24-483]()

## Configuring Optional Integrations

Security Onion supports optional integrations that can be enabled selectively per node. These include specialized data collectors like Kismet and Sublime Platform.

```mermaid
flowchart LR
    A["elasticfleet.optional_integrations<br/>Configuration"] --> B["Integration Loader<br/>so-elastic-fleet-optional-integrations-load"]
    B --> C["Node-specific<br/>Integration Files"]
    C --> D["Fleet Server<br/>Integration Deployment"]
    D --> E["Elastic Agents"]
```

To enable optional integrations:

1. Configure enabled nodes in the `elasticfleet.optional_integrations` settings
2. Provide necessary API keys and connection parameters
3. Run or wait for the integration loader to apply changes

Sources:
- [salt/elasticfleet/defaults.yaml:50-61]()
- [salt/elasticfleet/config.sls:160-199]()
- [salt/elasticfleet/enabled.sls:154-156]()

## Advanced Configuration: Defend Filters

Security Onion includes capabilities for managing Elastic Defend filters through the Elastic Fleet system. This feature allows for:

- Automated management of event filters
- Custom filter definitions
- Scheduled updates of filters

When enabled, the system automatically synchronizes filter configurations with Elastic Defend policies.

Sources:
- [salt/elasticfleet/config.sls:120-134]()
- [salt/elasticfleet/enabled.sls:158-165]()

## Conclusion

Elastic Fleet and Agent Management provides a robust framework for deploying, configuring, and managing data collection across Security Onion deployments. The system integrates directly with Security Onion's monitoring capabilities and enables efficient centralized management of the entire data collection infrastructure.

For more information about specific components:
- For Elasticsearch configuration, see [Elasticsearch Stack](#5)
- For agent deployment details, see [Agent Deployment](#8.2)

---

# Page: Fleet Server Setup

# Fleet Server Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elasticfleet/artifact_registry.sls](salt/elasticfleet/artifact_registry.sls)
- [salt/elasticfleet/config.sls](salt/elasticfleet/config.sls)
- [salt/elasticfleet/defaults.yaml](salt/elasticfleet/defaults.yaml)
- [salt/elasticfleet/enabled.sls](salt/elasticfleet/enabled.sls)
- [salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json](salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json)
- [salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json](salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json)
- [salt/elasticfleet/integration-defaults.map.jinja](salt/elasticfleet/integration-defaults.map.jinja)
- [salt/elasticfleet/soc_elasticfleet.yaml](salt/elasticfleet/soc_elasticfleet.yaml)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-common](salt/elasticfleet/tools/sbin/so-elastic-fleet-common)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update)
- [salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy](salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy)
- [salt/elasticsearch/tools/sbin_jinja/so-catrust](salt/elasticsearch/tools/sbin_jinja/so-catrust)
- [salt/kafka/ca.sls](salt/kafka/ca.sls)
- [salt/kafka/tools/sbin_jinja/so-kafka-trust](salt/kafka/tools/sbin_jinja/so-kafka-trust)
- [salt/logstash/defaults.yaml](salt/logstash/defaults.yaml)
- [salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja](salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja)
- [salt/logstash/soc_logstash.yaml](salt/logstash/soc_logstash.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-fleet-reset](salt/manager/tools/sbin_jinja/so-elastic-fleet-reset)

</details>



## Purpose and Scope

This document describes the Fleet Server setup process in Security Onion, including initial deployment, output configuration, URL management, and integration loading. Fleet Server is the central coordination point for managing Elastic Agents deployed across endpoints and grid nodes.

For information about agent deployment and enrollment, see [Agent Deployment and Policies](#9.2). For integration lifecycle management, see [Integration Lifecycle Management](#9.3). For general Elastic Fleet architecture, see [Elastic Fleet and Agent Management](#9).

---

## Fleet Server Architecture

Fleet Server operates as a containerized service that coordinates communication between Kibana's Fleet UI and deployed Elastic Agents. It manages agent enrollment, policy distribution, and data routing.

```mermaid
graph TB
    subgraph "Manager Node"
        Kibana[Kibana<br/>Fleet UI]
        ES[Elasticsearch<br/>Policy Storage]
        FleetContainer["so-elastic-fleet<br/>Container<br/>Port 8220"]
        Registry["Artifact Registry<br/>/nsm/elastic-fleet/artifacts"]
    end
    
    subgraph "Fleet Node (Optional)"
        FleetNodeContainer["so-elastic-fleet<br/>Container<br/>Port 8220"]
        FleetLogstash[Logstash<br/>Port 5055]
    end
    
    subgraph "Outputs"
        ManagerLogstash[Manager Logstash<br/>Port 5055]
        Kafka[Kafka Brokers<br/>Port 9092]
        ManagerES[Manager ES<br/>Port 9200]
    end
    
    subgraph "Agents"
        GridAgents[Grid Node Agents<br/>Policy: so-grid-nodes_general/heavy]
        EndpointAgents[Endpoint Agents<br/>Policy: endpoints-initial]
    end
    
    Kibana --> ES
    Kibana --> FleetContainer
    FleetContainer --> ES
    FleetContainer --> Registry
    FleetNodeContainer --> Registry
    
    GridAgents -->|Enroll via 8220| FleetContainer
    GridAgents -->|Enroll via 8220| FleetNodeContainer
    EndpointAgents -->|Enroll via 8220| FleetContainer
    EndpointAgents -->|Enroll via 8220| FleetNodeContainer
    
    GridAgents -->|Send Data| ManagerLogstash
    GridAgents -->|Send Data| FleetLogstash
    GridAgents -->|Send Data| Kafka
    GridAgents -->|Send Data| ManagerES
    
    EndpointAgents -->|Send Data| ManagerLogstash
    EndpointAgents -->|Send Data| FleetLogstash
    EndpointAgents -->|Send Data| Kafka
```

**Sources**: [salt/elasticfleet/enabled.sls:88-145](), [salt/elasticfleet/defaults.yaml:1-70]()

---

## Initial Fleet Server Setup

The `so-elastic-fleet-setup` script performs the complete initialization of Fleet Server, creating outputs, policies, and enrollment tokens.

```mermaid
sequenceDiagram
    participant Setup as so-elastic-fleet-setup
    participant ES as Elasticsearch
    participant Kibana as Kibana Fleet API
    participant Pillar as Salt Pillar
    participant State as Salt State
    
    Setup->>ES: Wait for Elasticsearch ready
    Setup->>Kibana: Wait for Fleet API ready
    Setup->>Setup: Delete existing Fleet indices
    Setup->>Kibana: Restart Kibana
    
    Setup->>Kibana: Create ES Service Token
    Kibana-->>Setup: ESTOKEN
    
    Setup->>Kibana: Create so-manager_elasticsearch output
    Setup->>Kibana: Set so-manager_elasticsearch as default
    
    Setup->>Kibana: Create FleetServer_hostname policy
    Setup->>Kibana: Add fleet_server integration
    
    Setup->>Kibana: Create so-manager_logstash output
    Setup->>Kibana: Create so-manager_kafka output
    Setup->>Kibana: Create grid-default Fleet URL
    
    Setup->>Setup: Load packages (so-elastic-fleet-package-load)
    Setup->>Setup: Load ES templates
    
    Setup->>Kibana: Create endpoints-initial policy
    Setup->>Kibana: Create so-grid-nodes_general policy
    Setup->>Kibana: Create so-grid-nodes_heavy policy
    
    Setup->>Setup: Load integrations for policies
    
    Setup->>Kibana: Set artifact registry URL
    Setup->>Kibana: Query enrollment tokens
    
    Setup->>Pillar: Store ESTOKEN in minion pillar
    Setup->>Pillar: Store enrollment tokens in global pillar
    
    Setup->>State: Apply elasticfleet state
    Setup->>State: Apply elasticfleet.install_agent_grid
```

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup:1-252]()

### Setup Script Execution Flow

The initial setup creates three critical outputs and three agent policies:

| Output | Type | Default | Hosts | Purpose |
|--------|------|---------|-------|---------|
| `so-manager_elasticsearch` | elasticsearch | Import/Eval only | Manager:9200 | Direct ES ingestion |
| `so-manager_logstash` | logstash | Yes (non-Import/Eval) | Manager:5055, Receivers:5055, Fleet Nodes:5055 | Primary data pipeline |
| `so-manager_kafka` | kafka | Only when KAFKA pipeline | Manager:9092, Kafka nodes:9092 | Kafka-based pipeline |

| Agent Policy | ID | Timeout | Purpose |
|--------------|-----|---------|---------|
| Fleet Server | `FleetServer_hostname` | 120s | Fleet Server itself |
| Initial Endpoints | `endpoints-initial` | 14 days | Endpoint agents (workstations, servers) |
| Grid Nodes - General | `so-grid-nodes_general` | 14 days | Search nodes, receiver nodes |
| Grid Nodes - Heavy | `so-grid-nodes_heavy` | 14 days | Heavy nodes (sensor + search) |

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup:62-142](), [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup:167-182]()

---

## Fleet Server Container Configuration

The Fleet Server runs as a Docker container with specific environment variables and certificate bindings.

### Container Deployment

```mermaid
graph LR
    SaltState[elasticfleet.enabled] --> CheckToken{ES Token<br/>exists?}
    CheckToken -->|No| Skip[Skip deployment]
    CheckToken -->|Yes| CreateContainer[Create so-elastic-fleet container]
    
    CreateContainer --> MountCerts[Mount certificates:<br/>/etc/pki/elasticfleet-server.crt<br/>/etc/pki/elasticfleet-server.key<br/>/etc/pki/tls/certs/intca.crt]
    
    CreateContainer --> MountLogs[Mount logs:<br/>/opt/so/log/elasticfleet]
    
    CreateContainer --> SetEnv["Set environment:<br/>FLEET_SERVER_ENABLE=true<br/>FLEET_URL<br/>FLEET_SERVER_ELASTICSEARCH_HOST<br/>FLEET_SERVER_SERVICE_TOKEN<br/>FLEET_SERVER_POLICY_ID"]
    
    MountCerts --> RunContainer[Container running]
    MountLogs --> RunContainer
    SetEnv --> RunContainer
```

### Container Environment Variables

| Variable | Value | Description |
|----------|-------|-------------|
| `FLEET_SERVER_ENABLE` | `true` | Enables Fleet Server mode |
| `FLEET_URL` | `https://hostname:8220` | Fleet Server URL for this instance |
| `FLEET_SERVER_ELASTICSEARCH_HOST` | `https://manager:9200` | Elasticsearch connection |
| `FLEET_SERVER_SERVICE_TOKEN` | `(generated)` | ES service token from pillar |
| `FLEET_SERVER_POLICY_ID` | `FleetServer_hostname` | Agent policy for this Fleet Server |
| `FLEET_SERVER_CERT` | `/etc/pki/elasticfleet-server.crt` | Server certificate path |
| `FLEET_SERVER_CERT_KEY` | `/etc/pki/elasticfleet-server.key` | Server key path |
| `FLEET_CA` | `/etc/pki/tls/certs/intca.crt` | CA certificate for agents |
| `FLEET_SERVER_ELASTICSEARCH_CA` | `/etc/pki/tls/certs/intca.crt` | CA certificate for ES |

**Sources**: [salt/elasticfleet/enabled.sls:87-145]()

---

## Output Configuration

Fleet Server manages three output types that determine where agent data is sent. The `so-elastic-fleet-outputs-update` script maintains these configurations automatically.

### Output Update Logic

```mermaid
graph TD
    Start[so-elastic-fleet-outputs-update] --> CheckNode{Is Manager<br/>Node?}
    CheckNode -->|No| Exit[Exit]
    CheckNode -->|Yes| CheckPipeline{GLOBALS.pipeline}
    
    CheckPipeline -->|KAFKA| GetKafkaNodes[Query kafka:nodes pillar]
    CheckPipeline -->|REDIS/Default| GetLogstashNodes[Query logstash:nodes pillar]
    
    GetKafkaNodes --> BuildKafkaList[Build host list:<br/>broker nodes + :9092]
    GetLogstashNodes --> BuildLogstashList[Build host list:<br/>url_base:5055<br/>hostname:5055<br/>custom_fqdn:5055<br/>receiver nodes:5055<br/>fleet nodes:5055]
    
    BuildKafkaList --> HashNew[Hash new list]
    BuildLogstashList --> HashNew
    
    HashNew --> QueryCurrent[Query current output from Fleet API]
    QueryCurrent --> HashCurrent[Hash current list]
    
    HashCurrent --> Compare{Hashes<br/>match?}
    Compare -->|Yes & !force| CheckDefault{Is default<br/>output correct?}
    Compare -->|No or force| UpdateOutput[Update output policy]
    
    CheckDefault -->|Yes| Exit
    CheckDefault -->|No| UpdateOutput
    
    UpdateOutput --> CheckCerts{Update<br/>certs?}
    CheckCerts -->|Yes| UpdateSSL[Update SSL config + secrets]
    CheckCerts -->|No| ReuseSSL[Reuse existing SSL config]
    
    UpdateSSL --> CallAPI[PUT /api/fleet/outputs/so-manager_*]
    ReuseSSL --> CallAPI
    CallAPI --> Exit
```

### Logstash Output Configuration

The Logstash output is the default for non-Import/Eval installations. It includes advanced configuration options from pillar data.

```mermaid
graph LR
    Pillar[elasticfleet.config.outputs.logstash] --> ConfigYAML[LOGSTASH_CONFIG_YAML]
    
    ConfigYAML --> BulkMaxSize[bulk_max_size]
    ConfigYAML --> Worker[worker]
    ConfigYAML --> QueueMemEvents[queue_mem_events]
    ConfigYAML --> Timeout[timeout]
    ConfigYAML --> Loadbalance[loadbalance]
    ConfigYAML --> CompressionLevel[compression_level]
    
    BulkMaxSize --> OutputPolicy[Fleet Logstash Output Policy]
    Worker --> OutputPolicy
    QueueMemEvents --> OutputPolicy
    Timeout --> OutputPolicy
    Loadbalance --> OutputPolicy
    CompressionLevel --> OutputPolicy
    
    OutputPolicy --> StateFile[/opt/so/state/esfleet_logstash_config_pillar]
```

**Logstash Output Host List Construction**:

1. Add `url_base:5055` (and `hostname:5055` if different from url_base)
2. Add custom FQDNs from `elasticfleet.config.server.custom_fqdn`
3. Query Salt pillar for `logstash:nodes`
4. Add all receiver nodes with `:5055` port
5. Add all fleet nodes with `:5055` port

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update:169-235](), [salt/elasticfleet/config.map.jinja]()

### Kafka Output Configuration

When `GLOBALS.pipeline` is set to `KAFKA`, the Kafka output is configured instead of Logstash.

**Kafka Output Host List Construction**:

1. Query Salt pillar for `kafka:nodes`
2. Filter nodes with `broker` role
3. Add broker hostname with `:9092` port

The `so-kafka-fleet-output-policy` script creates the initial Kafka output with SSL configuration.

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update:143-168](), [salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy:1-89]()

### Output SSL Certificate Management

All outputs include SSL certificates for encrypted communication:

| Output | Certificate | Key | CA |
|--------|------------|-----|-----|
| Logstash | `/etc/pki/elasticfleet-logstash.crt` | `/etc/pki/elasticfleet-logstash.key` | `/etc/pki/tls/certs/intca.crt` |
| Kafka | `/etc/pki/elasticfleet-kafka.crt` | `/etc/pki/elasticfleet-kafka.key` | `/etc/pki/tls/certs/intca.crt` |
| Elasticsearch | N/A (uses CA fingerprint) | N/A | `/etc/pki/tls/certs/intca.crt` |

Certificate updates trigger automatic output policy updates via the `--certs` flag.

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update:42-93](), [salt/elasticfleet/enabled.sls:38-47]()

---

## Fleet Server URLs and Enrollment

Fleet Server URL management ensures agents can connect to available Fleet Servers across the grid.

### URL Update Process

The `so-elastic-fleet-urls-update` script maintains the `grid-default` Fleet Server host configuration:

```mermaid
graph TD
    Start[so-elastic-fleet-urls-update] --> BuildList[Build URL list]
    
    BuildList --> AddBase[Add url_base:8220]
    AddBase --> CheckHostname{hostname ==<br/>url_base?}
    CheckHostname -->|No| AddHostname[Add hostname:8220]
    CheckHostname -->|Yes| AddCustom[Skip hostname]
    AddHostname --> AddCustom
    
    AddCustom --> IterateCustom[Iterate custom_fqdn list]
    IterateCustom --> AddFQDN[Add custom_name:8220]
    
    AddFQDN --> QueryNodes[Query logstash:nodes.fleet]
    QueryNodes --> AddFleetNodes[Add fleet_node:8220]
    
    AddFleetNodes --> HashNew[Hash new list]
    HashNew --> QueryCurrent[GET /api/fleet/fleet_server_hosts/grid-default]
    QueryCurrent --> HashCurrent[Hash current list]
    
    HashCurrent --> Compare{Hashes<br/>match?}
    Compare -->|Yes| Exit[Exit]
    Compare -->|No| UpdateURLs[PUT /api/fleet/fleet_server_hosts/grid-default]
    
    UpdateURLs --> RegenInstallers[so-elastic-agent-gen-installers]
    RegenInstallers --> Exit
```

**URL Priority Order**:

1. `url_base:8220` (primary manager access point)
2. `hostname:8220` (if different from url_base)
3. Custom FQDNs from `elasticfleet.config.server.custom_fqdn`
4. Dedicated fleet nodes from pillar

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update:1-83]()

### Enrollment Token Storage

Enrollment tokens are generated during setup and stored in pillar for later use:

**Minion Pillar** (`/opt/so/saltstack/local/pillar/minions/{minion_id}.sls`):
```yaml
elasticfleet:
  enabled: True
  config:
    server:
      es_token: '(service token)'
      endpoints_enrollment: '(endpoint enrollment key)'
      grid_enrollment_general: '(grid general enrollment key)'
      grid_enrollment_heavy: '(grid heavy enrollment key)'
```

**Global Pillar** (`/opt/so/saltstack/local/pillar/global/soc_global.sls`):
```yaml
global:
  fleet_grid_enrollment_token_general: '(grid general enrollment key)'
  fleet_grid_enrollment_token_heavy: '(grid heavy enrollment key)'
```

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup:202-242]()

---

## Agent Artifact Registry

The artifact registry serves Elastic Agent binaries and installers to enrolling agents.

### Artifact Storage Structure

```mermaid
graph TD
    Registry["/nsm/elastic-fleet/artifacts"] --> BeatsDir["beats/<br/>(Elastic Agent binaries)"]
    Registry --> Installers[so_agent-installers]
    
    BeatsDir --> LinuxArtifact["elastic-agent-*-linux-x86_64.tar.gz"]
    BeatsDir --> WindowsArtifact["elastic-agent-*-windows-x86_64.zip"]
    BeatsDir --> DarwinArtifact["elastic-agent-*-darwin-x86_64.tar.gz"]
    BeatsDir --> DarwinArmArtifact["elastic-agent-*-darwin-aarch64.tar.gz"]
    
    Installers --> LinuxInstaller[so-elastic-agent_linux_amd64]
    Installers --> WindowsInstaller[so-elastic-agent_windows_amd64]
    Installers --> WindowsMSI[so-elastic-agent_windows_amd64_msi]
    Installers --> DarwinInstaller[so-elastic-agent_darwin_amd64]
    Installers --> DarwinArmInstaller[so-elastic-agent_darwin_arm64]
    
    BeatsDir -->|Salt sync| FleetNode["/nsm/elastic-fleet/artifacts/beats<br/>(on fleet nodes)"]
```

### Installer Generation

The `so-elastic-agent-gen-installers` script creates custom installers with embedded enrollment tokens and Fleet URLs:

**Generation Process**:

1. Extract outer tarball: `elastic-agent_SO-{version}.tar.gz`
2. Extract individual platform archives
3. Remove unused components (fleet-server, packetbeat, apm-server, heartbeat, cloudbeat)
4. Re-tar cleaned agent directories
5. Build Go binary installers using `so-elastic-agent-builder` container
6. Embed `fleetHostURLsList` and `enrollmentToken` as ldflags
7. Generate MSI for Windows using `wixl`
8. Copy installers to `/nsm/elastic-fleet/so_agent-installers/`

**Supported Platforms**:
- Linux x86_64
- Windows x86_64 (exe and msi)
- macOS x86_64
- macOS ARM64

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers:1-93]()

### Artifact Registry URL Configuration

The artifact registry URL points agents to download binaries from Fleet Server:

```
http://{url_base}:8443/artifacts/
```

This is configured during setup via the Fleet API:

```json
{
  "name": "FleetServer_hostname",
  "host": "http://url_base:8443/artifacts/",
  "is_default": true
}
```

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup:187-197](), [salt/elasticfleet/artifact_registry.sls:1-15]()

---

## Integration and Package Management

Fleet Server manages Elastic integrations (packages) that define data collection and processing for agents.

### Package Loading

The `so-elastic-fleet-package-load` script installs default integration packages during initial setup:

**Default Packages** (from `elasticfleet:packages` pillar):
- `elastic_agent`
- `elasticsearch`
- `endpoint` (Elastic Defend)
- `fleet_server`
- `filestream`
- `http_endpoint`
- `httpjson`
- `log`
- `osquery_manager`
- `redis`
- `system`
- `tcp`
- `udp`
- `windows`
- `winlog`

**Loading Process**:

1. For each package, query current installed version
2. Call Fleet API: `POST /api/fleet/epm/packages/{package}/{version}`
3. Install with `force: true` to ensure proper setup

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load:1-26](), [salt/elasticfleet/defaults.yaml:43-58]()

### Package Upgrade

The `so-elastic-fleet-package-upgrade` script upgrades default packages to their latest available versions:

```mermaid
graph TD
    Start[so-elastic-fleet-package-upgrade] --> IteratePkgs[Iterate default packages]
    
    IteratePkgs --> GetLatest[Query latest version:<br/>elastic_fleet_package_latest_version_check]
    GetLatest --> Install[Install package:<br/>elastic_fleet_package_install]
    
    Install --> NextPkg{More<br/>packages?}
    NextPkg -->|Yes| IteratePkgs
    NextPkg -->|No| LoadTemplates[so-elasticsearch-templates-load]
    LoadTemplates --> Exit[Exit]
```

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade:1-26]()

### Integration Policy Loading

The `so-elastic-fleet-integration-policy-load` script loads integration configurations into agent policies:

**Integration Directories**:
- `/opt/so/conf/elastic-fleet/integrations/endpoints-initial/*.json` → `endpoints-initial` policy
- `/opt/so/conf/elastic-fleet/integrations/grid-nodes_general/*.json` → `so-grid-nodes_general` policy
- `/opt/so/conf/elastic-fleet/integrations/grid-nodes_heavy/*.json` → `so-grid-nodes_heavy` policy
- `/opt/so/conf/elastic-fleet/integrations-optional/FleetServer_*/*.json` → Fleet Server policies

**Loading Logic**:

1. Check if integration exists in policy
2. If exists: Update with `PUT /api/fleet/package_policies/{id}`
3. If not exists: Create with `POST /api/fleet/package_policies`
4. Skip `elasticsearch-logs` integration (special handling)

**Sources**: [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load:1-117]()

### Integration Upgrade

The `so-elastic-fleet-integration-upgrade` script upgrades integration policies when package versions change:

```mermaid
graph LR
    Start[so-elastic-fleet-integration-upgrade] --> GetPolicies[Query all agent policies]
    
    GetPolicies --> IterateIntegrations[Iterate integrations in each policy]
    
    IterateIntegrations --> GetVersions[Get package version<br/>and latest available]
    
    GetVersions --> Compare{Versions<br/>match?}
    Compare -->|Yes| Next[Next integration]
    Compare -->|No| DryRun[Dry run upgrade]
    
    DryRun --> CheckErrors{Dry run<br/>has errors?}
    CheckErrors -->|Yes| LogError[Log error, continue]
    CheckErrors -->|No| DoUpgrade[POST /api/fleet/package_policies/upgrade]
    
    DoUpgrade --> Next
    LogError --> Next
    Next --> IterateIntegrations
```

**Auto-Upgrade Control**:

When `elasticfleet:config:auto_upgrade_integrations` is `false`, only default packages from the `elasticfleet:packages` list are automatically upgraded. In-use non-default integrations are skipped.

**Sources**: [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade:1-96]()

---

## Auto-Configuration System

Fleet Server includes several auto-configuration scripts that run during Salt highstate to keep configurations synchronized.

### Auto-Configuration Scripts

| Script | Purpose | Trigger | Enabled When |
|--------|---------|---------|--------------|
| `so-elastic-fleet-outputs-update` | Update Logstash/Kafka outputs with current node list | Highstate | `enable_auto_configuration: true` |
| `so-elastic-fleet-urls-update` | Update Fleet Server URLs with available Fleet Servers | Highstate | `enable_auto_configuration: true` |
| `so-elastic-fleet-es-url-update` | Update Elasticsearch output URL | Highstate | Always (non-fleet nodes) |
| `so-elastic-fleet-artifacts-url-update` | Update artifact registry URL | Highstate | Always (non-fleet nodes) |
| `so-elastic-fleet-package-upgrade` | Upgrade default integration packages | Package list changes | Always |
| `so-elastic-fleet-integration-upgrade` | Upgrade integration policies | After package upgrades | Always |
| `so-elastic-fleet-optional-integrations-load` | Load optional third-party integrations | Highstate | Always |

**Sources**: [salt/elasticfleet/enabled.sls:28-181]()

### Configuration State Dependencies

```mermaid
graph TD
    Highstate[Salt Highstate] --> WaitES[wait_for_elasticsearch_elasticfleet]
    
    WaitES --> UpdateOutputs[so-elastic-fleet-outputs-update]
    WaitES --> UpdateURLs[so-elastic-fleet-urls-update]
    WaitES --> UpdateES[so-elastic-fleet-es-url-update]
    WaitES --> UpdateArtifacts[so-elastic-fleet-artifacts-url-update]
    
    UpdateOutputs --> CheckCerts{Certificate<br/>changed?}
    CheckCerts -->|Yes| ForceUpdateCerts[so-elastic-fleet-outputs-update --certs]
    CheckCerts -->|No| Continue[Continue]
    
    ForceUpdateCerts --> PackageState[Package state file]
    Continue --> PackageState
    
    PackageState --> CheckChange{Package list<br/>changed?}
    CheckChange -->|Yes| UpgradePackages[so-elastic-fleet-package-upgrade]
    CheckChange -->|No| LoadIntegrations[so-elastic-fleet-integrations]
    
    UpgradePackages --> LoadIntegrations
    LoadIntegrations --> UpgradeIntegrations[so-elastic-fleet-integration-upgrade]
    UpgradeIntegrations --> GridUpgrade[so-elastic-agent-grid-upgrade]
    GridUpgrade --> OptionalIntegrations[so-elastic-fleet-optional-integrations-load]
```

**Sources**: [salt/elasticfleet/enabled.sls:21-186]()

### Certificate-Triggered Updates

Certificate changes trigger forced output updates to ensure agents have current SSL configuration:

```yaml
so-elastic-fleet-auto-configure-logstash-outputs-force:
  cmd.run:
    - name: /usr/sbin/so-elastic-fleet-outputs-update --certs
    - onchanges:
        - x509: etc_elasticfleet_logstash_crt
        - x509: elasticfleet_kafka_crt
```

This ensures that when certificates are renewed (see [Service Certificates](#4.2)), the Fleet output policies are immediately updated with new certificate material.

**Sources**: [salt/elasticfleet/enabled.sls:38-47]()

---

## Optional Integrations

Fleet Server supports optional third-party integrations that can be enabled per-node.

### Supported Optional Integrations

| Integration | Configuration Keys | Purpose |
|-------------|-------------------|---------|
| Sublime Platform | `api_key`, `base_url`, `poll_interval`, `limit`, `enabled_nodes` | Email security threat intelligence |
| Kismet | `base_url`, `poll_interval`, `api_key`, `enabled_nodes` | Wireless network monitoring |

### Optional Integration Configuration

Optional integrations are configured in the `elasticfleet:optional_integrations` pillar:

```yaml
elasticfleet:
  optional_integrations:
    sublime_platform:
      enabled_nodes: []
      api_key: ""
      base_url: "https://api.platform.sublimesecurity.com"
      poll_interval: "5m"
      limit: 100
    kismet:
      base_url: "http://localhost:2501"
      poll_interval: "1m"
      api_key: ""
      enabled_nodes: []
```

### Dynamic Integration File Generation

The Salt state dynamically creates integration JSON files based on `enabled_nodes` configuration:

```mermaid
graph TD
    Config[elasticfleet.optional_integrations] --> IterateNodes[Iterate all manager/fleet nodes]
    
    IterateNodes --> CreateDir[Create /opt/so/conf/elastic-fleet/<br/>integrations-optional/FleetServer_node]
    
    CreateDir --> CheckIntegrations[Check each integration]
    CheckIntegrations --> NodeEnabled{Node in<br/>enabled_nodes?}
    
    NodeEnabled -->|Yes| CreateFile[Create integration JSON file<br/>with Jinja template]
    NodeEnabled -->|No| DeleteFile[Delete integration JSON file]
    
    CreateFile --> StateChange[File change detected]
    DeleteFile --> StateChange
    
    StateChange --> DeleteState[Delete /opt/so/state/eaintegrations.txt]
    DeleteState --> TriggerLoad[Trigger so-elastic-fleet-integration-policy-load]
```

**Sources**: [salt/elasticfleet/config.sls:174-214](), [salt/elasticfleet/defaults.yaml:59-70]()

---

## Elastic Defend Filter Management

Fleet Server includes automated management of Elastic Defend event filters for endpoint agents.

### Filter Management Architecture

```mermaid
graph LR
    Resources["/nsm/securityonion-resources/<br/>event_filters/"]
    Custom["/opt/so/conf/elastic-fleet/<br/>defend-exclusions/rulesets/<br/>custom-filters/"]
    Disabled["/opt/so/conf/elastic-fleet/<br/>defend-exclusions/<br/>disabled-filters.yaml"]
    
    Resources --> Script[so-elastic-defend-manage-filters.py]
    Custom --> Script
    Disabled --> Script
    
    Script --> FleetAPI[Fleet API<br/>Event Filter Endpoints]
    FleetAPI --> Agents[Elastic Defend Agents]
    
    CronJob["Cron Job<br/>(daily 3 AM)"] -.-> Script
    StateChange["File Watch<br/>(elasticdefendcustom,<br/>elasticdefenddisabled)"] -.-> Script
```

**Filter Sources**:

1. **Community Filters**: `/nsm/securityonion-resources/event_filters/` (from Git repository)
2. **Custom Filters**: `/opt/so/conf/elastic-fleet/defend-exclusions/rulesets/custom-filters/` (user-defined)
3. **Disabled Filters**: `/opt/so/conf/elastic-fleet/defend-exclusions/disabled-filters.yaml` (filter IDs to disable)

**Automation Control**:

```yaml
elasticfleet:
  config:
    defend_filters:
      enable_auto_configuration: true  # Enable cron job and file watches
```

When enabled:
- Cron job runs daily at 3 AM
- File changes trigger immediate script execution
- Script syncs filters to Fleet API

**Sources**: [salt/elasticfleet/config.sls:111-142](), [salt/elasticfleet/enabled.sls:187-194]()

---

## Fleet Server Reset

The `so-elastic-fleet-reset` script provides complete Fleet Server reinstallation for disaster recovery.

### Reset Process

```mermaid
sequenceDiagram
    participant Admin
    participant Script as so-elastic-fleet-reset
    participant Salt as Salt Master
    participant Fleet as Fleet Container
    participant Kibana
    participant Pillar
    
    Admin->>Script: Execute with AGREE confirmation
    Script->>Salt: Uninstall agents on all grid nodes
    Script->>Fleet: Stop Fleet container
    Script->>Pillar: Delete elasticfleet from minion pillar
    Script->>Pillar: Delete enrollment tokens from global pillar
    Script->>Kibana: Restart Kibana
    Script->>Script: Remove /opt/so/state/eaintegrations.txt
    Script->>Script: Run so-elastic-fleet-setup
    Script->>Salt: Re-install agents on all grid nodes
```

**Warning**: This operation:
- Uninstalls all deployed Elastic Agents across the grid
- Deletes all Fleet data and enrollment tokens
- Requires complete re-enrollment of all agents
- Only reinstalls Fleet Server on the manager (dedicated fleet nodes must be manually reinstalled)

**Sources**: [salt/manager/tools/sbin_jinja/so-elastic-fleet-reset:1-52]()

---

## Certificate Management

Fleet Server uses multiple SSL certificates for different communication channels.

### Certificate Types

| Certificate File | Purpose | Signing Policy | Used By |
|-----------------|---------|----------------|---------|
| `/etc/pki/elasticfleet-server.crt/key` | Fleet Server HTTPS (port 8220) | `elasticfleet` | Agent enrollment and communication |
| `/etc/pki/elasticfleet-logstash.crt/key` | Logstash output authentication | `filebeat` | Elastic Agent → Logstash |
| `/etc/pki/elasticfleet-kafka.crt/key` | Kafka output authentication | `kafka` | Elastic Agent → Kafka |
| `/etc/pki/tls/certs/intca.crt` | CA certificate | N/A | All SSL verification |

**Certificate Lifecycle**:

1. Certificates are generated by Salt SSL states (see [Service Certificates](#4.2))
2. Container watches certificate files for changes
3. Certificate changes trigger container restart
4. Output policies are updated with new certificate material

**Sources**: [salt/elasticfleet/enabled.sls:111-113](), [salt/elasticfleet/enabled.sls:136-145]()

---

## Configuration Files

### Key Configuration Directories

| Path | Owner:Group | Purpose |
|------|-------------|---------|
| `/opt/so/conf/elastic-fleet/` | 947:939 | Main configuration directory |
| `/opt/so/conf/elastic-fleet/integrations/` | 947:939 | Integration policy JSON files |
| `/opt/so/conf/elastic-fleet/integrations-optional/` | 947:939 | Optional integration JSON files |
| `/opt/so/conf/elastic-fleet/defend-exclusions/` | 947:939 | Elastic Defend filter configurations |
| `/opt/so/log/elasticfleet/` | 947:939 | Fleet Server logs |
| `/nsm/elastic-fleet/artifacts/` | 947:939 | Agent binaries and installers |
| `/nsm/elastic-fleet/so_agent-installers/` | root:root (644) | Published agent installers |

### State Files

| Path | Purpose |
|------|---------|
| `/opt/so/state/elastic_fleet_packages.txt` | Tracks installed package list (triggers upgrades on change) |
| `/opt/so/state/eaintegrations.txt` | Prevents re-loading integrations on every highstate |
| `/opt/so/state/esfleet_logstash_config_pillar` | Tracks Logstash advanced config (triggers update on change) |
| `/opt/so/state/esfleet_package_components.json` | Maps package names to datastream patterns |
| `/opt/so/state/esfleet_component_templates.json` | Lists installed Elasticsearch component templates |
| `/opt/so/state/esfleet_bulk_install_results.json` | Results from bulk package installations |

**Sources**: [salt/elasticfleet/config.sls:51-78](), [salt/elasticfleet/enabled.sls:147-160]()

---

## Common Functions

The `so-elastic-fleet-common` library provides reusable functions for Fleet API operations.

### Core API Functions

| Function | Purpose | API Endpoint |
|----------|---------|--------------|
| `fleet_api` | Generic Fleet API wrapper | `localhost:5601/api/fleet/{path}` |
| `elastic_fleet_policy_create` | Create agent policy | `POST /agent_policies` |
| `elastic_fleet_integration_create` | Add integration to policy | `POST /package_policies` |
| `elastic_fleet_integration_update` | Update integration configuration | `PUT /package_policies/{id}` |
| `elastic_fleet_integration_remove` | Remove integration from policy | `POST /package_policies/delete` |
| `elastic_fleet_integration_policy_upgrade` | Upgrade integration to latest package version | `POST /package_policies/upgrade` |
| `elastic_fleet_package_install` | Install/upgrade package | `POST /epm/packages/{name}/{version}` |
| `elastic_fleet_bulk_package_install` | Install multiple packages | `POST /epm/packages/_bulk` |

### Query Functions

| Function | Returns | API Endpoint |
|----------|---------|--------------|
| `elastic_fleet_agent_policy_ids` | List of agent policy IDs | `GET /agent_policies` |
| `elastic_fleet_integration_policy_names` | Integration names in policy | `GET /agent_policies/{id}` |
| `elastic_fleet_integration_id` | Integration ID | `GET /agent_policies/{id}` |
| `elastic_fleet_package_version_check` | Current installed package version | `GET /epm/packages/{name}` |
| `elastic_fleet_package_latest_version_check` | Latest available package version | `GET /epm/packages/{name}` |
| `elastic_fleet_installed_packages` | All installed packages | `GET /epm/packages/installed` |

**Sources**: [salt/elasticfleet/tools/sbin/so-elastic-fleet-common:26-227]()

---

# Page: Agent Deployment and Policies

# Agent Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elasticfleet/artifact_registry.sls](salt/elasticfleet/artifact_registry.sls)
- [salt/elasticfleet/config.sls](salt/elasticfleet/config.sls)
- [salt/elasticfleet/defaults.yaml](salt/elasticfleet/defaults.yaml)
- [salt/elasticfleet/enabled.sls](salt/elasticfleet/enabled.sls)
- [salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json](salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json)
- [salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json](salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json)
- [salt/elasticfleet/integration-defaults.map.jinja](salt/elasticfleet/integration-defaults.map.jinja)
- [salt/elasticfleet/soc_elasticfleet.yaml](salt/elasticfleet/soc_elasticfleet.yaml)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-common](salt/elasticfleet/tools/sbin/so-elastic-fleet-common)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update)
- [salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy](salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy)
- [salt/elasticsearch/tools/sbin_jinja/so-catrust](salt/elasticsearch/tools/sbin_jinja/so-catrust)
- [salt/kafka/ca.sls](salt/kafka/ca.sls)
- [salt/kafka/tools/sbin_jinja/so-kafka-trust](salt/kafka/tools/sbin_jinja/so-kafka-trust)
- [salt/logstash/defaults.yaml](salt/logstash/defaults.yaml)
- [salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja](salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja)
- [salt/logstash/soc_logstash.yaml](salt/logstash/soc_logstash.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-fleet-reset](salt/manager/tools/sbin_jinja/so-elastic-fleet-reset)

</details>



This page documents the deployment and configuration of Elastic Agents within Security Onion. Elastic Agents are lightweight, versatile data shippers that collect and forward data from various sources to Elasticsearch. This document covers how agents are deployed, configured, and managed within the Security Onion infrastructure. For information about Fleet Server configuration, see [Fleet Server Configuration](#8.1).

## Agent Architecture Overview

Elastic Agents are a critical component in Security Onion's data collection strategy, enabling monitoring of hosts, network traffic, and security events across the environment.

```mermaid
flowchart TB
    subgraph "Security Onion Infrastructure"
        ManagerNode["Manager Node"]
        FleetServer["Fleet Server"]
        FleetPackageRegistry["Fleet Package Registry"]
        Elasticsearch["Elasticsearch"]
        Logstash["Logstash"]
    end

    subgraph "Agent Deployment"
        ElasticAgent["Elastic Agent"]
        InputStreams["Input Streams
        - Syslog
        - Zeek
        - Suricata
        - System logs
        - etc."]
    end
    
    ElasticAgent -- "Enrolls with" --> FleetServer
    ElasticAgent -- "Downloads packages from" --> FleetPackageRegistry
    ElasticAgent -- "Sends data to" --> Logstash
    Logstash -- "Forwards processed data to" --> Elasticsearch
    FleetServer -- "Manages configuration of" --> ElasticAgent
    ManagerNode -- "Configures and controls" --> FleetServer
    
    class ElasticAgent,InputStreams emphasis
```

Sources: [salt/elasticfleet/enabled.sls](), [salt/elasticagent/enabled.sls](), [salt/elasticfleet/config.sls]()

## Deployment Methods

Security Onion deploys Elastic Agents as Docker containers via Salt states. The agent deployment is managed through the following components:

```mermaid
flowchart LR
    subgraph "Agent Deployment Process"
        SaltStates["Salt States"]
        Docker["Docker Container"]
        Config["Agent Configuration"]
        ServerEnrollment["Server Enrollment"]
    end
    
    SaltStates -- "1. Triggers deployment" --> Docker
    SaltStates -- "2. Generates" --> Config
    Docker -- "3. Runs with" --> Config
    Docker -- "4. Performs" --> ServerEnrollment
```

Sources: [salt/elasticagent/enabled.sls](), [salt/elasticfleet/enabled.sls]()

### Docker Container Configuration

The Elastic Agent is deployed as a Docker container with specific configurations for network, volumes, and environment variables.

```mermaid
flowchart TB
    subgraph "Docker Container Configuration"
        Container["so-elastic-agent"]
        Network["sobridge Network"]
        Volumes["Mounted Volumes"]
        Environment["Environment Variables"]
    end
    
    Container -- "Connected to" --> Network
    Container -- "Uses" --> Volumes
    Container -- "Configured with" --> Environment
    
    subgraph "Volumes"
        Config["/opt/so/conf/elastic-agent/elastic-agent.yml"]
        Logs["/opt/so/log/elasticagent"]
        CA["/etc/pki/tls/certs/intca.crt"]
        NSM["/nsm"]
        SOLogs["/opt/so/log"]
    end
    
    subgraph "Environment Variables"
        Fleet_CA["FLEET_CA"]
        Logs_Path["LOGS_PATH"]
    end
```

Sources: [salt/elasticagent/enabled.sls:15-64]()

## Agent Configuration

The Elastic Agent's behavior is determined by its configuration file, which defines the data collection inputs and outputs.

### Default Configuration

The default configuration connects the agent to the local Elasticsearch instance and sets up various data collection inputs.

| Configuration Element | Purpose |
|-----------------------|---------|
| Outputs | Defines where data is sent (Elasticsearch) |
| Agent Settings | Controls agent behavior and monitoring |
| Inputs | Defines data collection sources |

Sources: [salt/elasticagent/files/elastic-agent.yml.jinja]()

### Input Streams

The default configuration includes multiple input streams for collecting different types of data:

```mermaid
flowchart TB
    subgraph "Elastic Agent Inputs"
        LogFile["Logfile Inputs"]
        NetworkInputs["Network Inputs"]
    end
    
    subgraph "Logfile Input Types"
        ImportLogs["Import Logs"]
        SOCLogs["SOC/Server Logs"]
        SuricataLogs["Suricata Logs"]
        ZeekLogs["Zeek Logs"]
        StrelkaLogs["Strelka Logs"]
        RedisLogs["Redis Logs"]
    end
    
    subgraph "Network Input Types"
        TCPSyslog["TCP Syslog (514)"]
        UDPSyslog["UDP Syslog (514)"]
    end
    
    LogFile --> ImportLogs
    LogFile --> SOCLogs
    LogFile --> SuricataLogs
    LogFile --> ZeekLogs
    LogFile --> StrelkaLogs
    LogFile --> RedisLogs
    NetworkInputs --> TCPSyslog
    NetworkInputs --> UDPSyslog
```

Table of default input configurations:

| Input Type | Data Source | Dataset | Description |
|------------|-------------|---------|-------------|
| logfile | `/nsm/import/*/evtx/*.json` | import | Imported Windows event logs |
| logfile | `/opt/so/log/redis/redis.log` | redis.log | Redis service logs |
| logfile | `/nsm/import/*/suricata/eve*.json` | import | Imported Suricata logs |
| logfile | `/opt/so/log/soc/*.log` | soc | Security Onion Console logs |
| logfile | `/nsm/suricata/eve*.json` | suricata | Suricata IDS logs |
| logfile | `/nsm/strelka/log/strelka.log` | strelka | Strelka file analysis logs |
| logfile | `/nsm/zeek/logs/current/*.log` | zeek | Zeek network monitoring logs |
| udp | `0.0.0.0:514` | syslog | UDP syslog input |
| tcp | `0.0.0.0:514` | syslog | TCP syslog input |

Sources: [salt/elasticagent/files/elastic-agent.yml.jinja:24-483]()

## Agent Management

### Enrollment Process

When an Elastic Agent is deployed, it enrolls with the Fleet Server using the following process:

```mermaid
sequenceDiagram
    participant EA as "Elastic Agent"
    participant FS as "Fleet Server"
    participant ES as "Elasticsearch"
    
    EA->>FS: Connect and enroll
    FS->>ES: Verify authentication
    ES-->>FS: Authentication confirmed
    FS-->>EA: Enrollment successful
    FS->>EA: Send initial configuration
    EA->>EA: Apply configuration
    EA->>FS: Regular check-ins for updates
```

Sources: [salt/elasticfleet/enabled.sls:67-125]()

### Agent Upgrades

Security Onion provides mechanisms for upgrading Elastic Agents across the grid:

```mermaid
flowchart TB
    Initialize["Initialize upgrade process"] --> PackageCheck["Check for package updates"]
    PackageCheck --> DownloadArtifacts["Download new artifacts"]
    DownloadArtifacts --> UpdateAgents["Update agents"]
    UpdateAgents --> ApplyPolicies["Apply updated policies"]
```

The `so-elastic-agent-grid-upgrade` script manages this process.

Sources: [salt/elasticfleet/enabled.sls:143-147]()

### Artifact Management

Fleet Server manages agent binary artifacts, making them available for download during agent installation and upgrades.

```mermaid
flowchart LR
    Manager["Manager Node"] -- "Syncs artifacts to" --> FleetNode["Fleet Node"]
    FleetNode -- "Serves artifacts to" --> ElasticAgents["Elastic Agents"]
    Manager -- "Updates artifact URLs in" --> FleetConfiguration["Fleet Configuration"]
```

The process includes:
1. Syncing artifacts to Fleet Nodes
2. Updating artifact download URLs in Fleet configuration
3. Making artifacts available to agents during installation and upgrades

Sources: [salt/elasticfleet/enabled.sls:65-71](), [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-artifacts-url-update]()

## Integration with Security Onion Data Pipeline

The Elastic Agents form a critical part of Security Onion's data collection pipeline, working in conjunction with other components to provide comprehensive monitoring.

```mermaid
flowchart TB
    subgraph "Data Sources"
        NetworkTraffic["Network Traffic"]
        SystemLogs["System Logs"]
        SecurityEvents["Security Events"]
        ImportedData["Imported Data"]
    end
    
    subgraph "Processing Pipeline"
        ElasticAgents["Elastic Agents"]
        LogstashProcessing["Logstash Processing"]
    end
    
    subgraph "Storage and Analysis"
        Elasticsearch["Elasticsearch Storage"]
        Kibana["Kibana Visualization"]
    end
    
    NetworkTraffic --> ElasticAgents
    SystemLogs --> ElasticAgents
    SecurityEvents --> ElasticAgents
    ImportedData --> ElasticAgents
    
    ElasticAgents --> LogstashProcessing
    LogstashProcessing --> Elasticsearch
    Elasticsearch --> Kibana
```

Sources: [salt/elasticagent/enabled.sls](), [salt/logstash/enabled.sls](), [salt/elasticsearch/enabled.sls]()

## Integration Configuration Examples

Elastic Agents can be configured with various integrations to collect different types of data. The following table shows some of the key integrations available in Security Onion:

| Integration | Purpose | Data Collected |
|-------------|---------|----------------|
| System | Collect system logs and metrics | System logs, metrics, authentication events |
| Endpoint | Endpoint security monitoring | Process events, file events, network events |
| Fleet Server | Agent management | Agent status and metrics |
| Zeek | Network monitoring | Connection data, DNS, HTTP, SSL/TLS |
| Suricata | Intrusion detection | Alerts, network events, file events |
| Strelka | File analysis | File metadata and analysis results |
| Syslog | Generic syslog input | External device and system logs |

Sources: [salt/elasticfleet/defaults.yaml:35-49](), [salt/elasticagent/files/elastic-agent.yml.jinja]()

## Troubleshooting Agent Deployment

Common issues with agent deployment and their resolutions:

| Issue | Possible Causes | Resolution |
|-------|----------------|------------|
| Agent fails to enroll | Connectivity issues, certificate problems | Check network connectivity, verify certificates |
| Agent not collecting data | Misconfigured inputs, insufficient permissions | Verify input configuration, check permissions on log files |
| Agent not appearing in Fleet | Enrollment failure, agent stopped | Check enrollment token, restart agent |
| Data not appearing in Elasticsearch | Pipeline issues, Logstash configuration | Check Logstash pipelines, verify Elasticsearch connection |

Sources: [salt/elasticagent/enabled.sls](), [salt/elasticfleet/enabled.sls]()

---

# Page: Integration Lifecycle Management

# Integration Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/elasticfleet/artifact_registry.sls](salt/elasticfleet/artifact_registry.sls)
- [salt/elasticfleet/config.sls](salt/elasticfleet/config.sls)
- [salt/elasticfleet/defaults.yaml](salt/elasticfleet/defaults.yaml)
- [salt/elasticfleet/enabled.sls](salt/elasticfleet/enabled.sls)
- [salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json](salt/elasticfleet/files/integrations-dynamic/fleet-server/fleet-server.json)
- [salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json](salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json)
- [salt/elasticfleet/integration-defaults.map.jinja](salt/elasticfleet/integration-defaults.map.jinja)
- [salt/elasticfleet/soc_elasticfleet.yaml](salt/elasticfleet/soc_elasticfleet.yaml)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-common](salt/elasticfleet/tools/sbin/so-elastic-fleet-common)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-fleet-server)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load](salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-gen-installers)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-es-url-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-outputs-update)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup)
- [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update](salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-urls-update)
- [salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy](salt/elasticfleet/tools/sbin_jinja/so-kafka-fleet-output-policy)
- [salt/elasticsearch/tools/sbin_jinja/so-catrust](salt/elasticsearch/tools/sbin_jinja/so-catrust)
- [salt/kafka/ca.sls](salt/kafka/ca.sls)
- [salt/kafka/tools/sbin_jinja/so-kafka-trust](salt/kafka/tools/sbin_jinja/so-kafka-trust)
- [salt/logstash/defaults.yaml](salt/logstash/defaults.yaml)
- [salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja](salt/logstash/pipelines/config/so/0800_input_kafka.conf.jinja)
- [salt/logstash/soc_logstash.yaml](salt/logstash/soc_logstash.yaml)
- [salt/manager/tools/sbin_jinja/so-elastic-fleet-reset](salt/manager/tools/sbin_jinja/so-elastic-fleet-reset)

</details>



## Purpose and Scope

This document describes the lifecycle management of Elastic Fleet integrations within Security Onion, covering package installation, version upgrades, integration policy loading, and configuration management. Integration lifecycle management ensures that detection capabilities, data ingestion configurations, and agent policies remain current while maintaining system stability.

For information about the initial Elastic Fleet setup and enrollment, see [Agent Deployment and Policies](#9.2). For details about Fleet Server infrastructure, see [Fleet Server Setup](#9.1).

## Integration and Package Terminology

In the Elastic Fleet ecosystem, a **package** is a versioned bundle containing index templates, ingest pipelines, visualizations, and other artifacts. An **integration** is an instance of a package deployed to a specific agent policy with custom configuration. A single package can be instantiated as multiple integrations across different policies.

Security Onion distinguishes between:

- **Core integrations**: Essential packages listed in `elasticfleet:packages` that are required for basic Security Onion functionality
- **Optional integrations**: Additional packages that can be enabled per-node based on specific requirements (e.g., Sublime Platform, Kismet)
- **Addon integrations**: All other packages from the Elastic registry that do not require manual configuration

**Sources:** [salt/elasticfleet/defaults.yaml:43-70](), [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load:26-28]()

## Lifecycle Overview

```mermaid
graph TD
    Setup["so-elastic-fleet-setup"] --> LoadPackages["so-elastic-fleet-package-load<br/>Install Core Packages"]
    LoadPackages --> CreatePolicies["Create Agent Policies<br/>endpoints-initial<br/>so-grid-nodes_general<br/>so-grid-nodes_heavy"]
    CreatePolicies --> LoadIntegrations["so-elastic-fleet-integration-policy-load<br/>Load Integration Configs"]
    LoadIntegrations --> OptionalLoad["so-elastic-fleet-optional-integrations-load<br/>Load Addon Integrations"]
    
    OptionalLoad --> Running["System Running"]
    
    Running --> HighState["Salt Highstate<br/>elasticfleet.enabled"]
    
    HighState --> CheckPackageState["Check Package State File<br/>/opt/so/state/elastic_fleet_packages.txt"]
    CheckPackageState -->|Changed| PackageUpgrade["so-elastic-fleet-package-upgrade<br/>Upgrade Core Packages"]
    CheckPackageState -->|Unchanged| IntegrationLoad
    
    PackageUpgrade --> IntegrationLoad["so-elastic-fleet-integration-policy-load<br/>Update Integration Configs"]
    IntegrationLoad --> GridUpgrade["so-elastic-agent-grid-upgrade<br/>Upgrade Grid Node Agents"]
    GridUpgrade --> IntegrationUpgrade["so-elastic-fleet-integration-upgrade<br/>Upgrade Integration Policies"]
    IntegrationUpgrade --> OptionalIntegrations["so-elastic-fleet-addon-integrations<br/>Install/Upgrade Addon Packages"]
    
    OptionalIntegrations --> Complete["Lifecycle Complete"]
    
    style Setup fill:#f9f9f9
    style LoadPackages fill:#f9f9f9
    style PackageUpgrade fill:#f9f9f9
    style IntegrationUpgrade fill:#f9f9f9
```

The integration lifecycle progresses through distinct stages triggered by either initial setup or subsequent Salt highstates. The state file tracking mechanism prevents unnecessary operations during each highstate execution.

**Sources:** [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup:160-198](), [salt/elasticfleet/enabled.sls:147-195]()

## Core Package Management

### Initial Package Loading

Core packages are defined in the pillar configuration and loaded during initial setup. The `so-elastic-fleet-package-load` script installs each package at its current version from the Elastic registry.

```mermaid
graph LR
    Defaults["elasticfleet:packages<br/>defaults.yaml"] --> PillarMerge["Pillar Merge"]
    PillarMerge --> PackageLoad["so-elastic-fleet-package-load"]
    PackageLoad --> VersionCheck["elastic_fleet_package_version_check"]
    VersionCheck --> Install["elastic_fleet_package_install"]
    Install --> Template["so-elasticsearch-templates-load"]
    
    Install --> Package1["elastic_agent"]
    Install --> Package2["elasticsearch"]
    Install --> Package3["endpoint"]
    Install --> Package4["fleet_server"]
    Install --> Package5["system"]
    Install --> PackageN["..."]
```

The default core packages include:

| Package | Purpose |
|---------|---------|
| `elastic_agent` | Elastic Agent monitoring |
| `elasticsearch` | Elasticsearch monitoring |
| `endpoint` | Elastic Defend (EDR) |
| `fleet_server` | Fleet Server integration |
| `filestream` | File log ingestion |
| `system` | System metrics and logs |
| `redis` | Redis monitoring |
| `windows` | Windows event logs |
| `zeek` | Zeek/Corelight logs |

**Sources:** [salt/elasticfleet/defaults.yaml:43-58](), [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-load:11-24]()

### Package Upgrade Process

The `so-elastic-fleet-package-upgrade` script iterates through core packages and upgrades each to its latest available version. This script is triggered when the package state file changes.

```mermaid
sequenceDiagram
    participant Salt as Salt State
    participant StateFile as /opt/so/state/elastic_fleet_packages.txt
    participant Script as so-elastic-fleet-package-upgrade
    participant Fleet as Fleet API
    
    Salt->>StateFile: Write current package list
    StateFile-->>Salt: Content changed
    Salt->>Script: Execute with retries
    
    loop For each core package
        Script->>Fleet: elastic_fleet_package_latest_version_check
        Fleet-->>Script: Return latest version
        Script->>Fleet: elastic_fleet_package_install(package, version)
        Fleet-->>Script: Installation result
    end
    
    Script->>Script: so-elasticsearch-templates-load
```

The upgrade script uses the `elastic_fleet_package_install` function with `{"force":true}` to ensure packages are reinstalled even if the version matches, refreshing all associated templates and assets.

**Sources:** [salt/elasticfleet/enabled.sls:147-159](), [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-package-upgrade:11-25]()

## Integration Policy Management

### Policy and Integration Relationships

Integration policies bind packages to agent policies with specific configurations. Security Onion creates several default agent policies during setup.

```mermaid
graph TB
    subgraph "Agent Policies"
        EndpointsInitial["endpoints-initial<br/>Policy ID: endpoints-initial"]
        GridGeneral["so-grid-nodes_general<br/>Policy ID: so-grid-nodes_general"]
        GridHeavy["so-grid-nodes_heavy<br/>Policy ID: so-grid-nodes_heavy"]
        FleetServer["FleetServer_hostname<br/>Policy ID: FleetServer_hostname"]
    end
    
    subgraph "Integration Instances"
        ElasticDefend["elastic-defend-endpoints<br/>Package: endpoint"]
        SystemGrid["system-grid-general<br/>Package: system"]
        ZeekGrid["zeek-grid-heavy<br/>Package: zeek"]
        FleetIntegration["fleet_server-hostname<br/>Package: fleet_server"]
    end
    
    subgraph "Packages"
        EndpointPkg["endpoint<br/>Version: 9.0.2"]
        SystemPkg["system<br/>Version: X.X.X"]
        ZeekPkg["zeek<br/>Version: X.X.X"]
        FleetPkg["fleet_server<br/>Version: X.X.X"]
    end
    
    EndpointsInitial --> ElasticDefend
    GridGeneral --> SystemGrid
    GridHeavy --> ZeekGrid
    FleetServer --> FleetIntegration
    
    ElasticDefend --> EndpointPkg
    SystemGrid --> SystemPkg
    ZeekGrid --> ZeekPkg
    FleetIntegration --> FleetPkg
```

**Sources:** [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-setup:166-182](), [salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json:1-33]()

### Integration Loading Process

The `so-elastic-fleet-integration-policy-load` script manages integration lifecycle by checking for existing integrations and either creating or updating them based on JSON configuration files.

```mermaid
flowchart TD
    Start["so-elastic-fleet-integration-policy-load"] --> CheckState["Check /opt/so/state/eaintegrations.txt"]
    CheckState -->|Exists| Exit["Exit - Already Loaded"]
    CheckState -->|Missing| PackageUpgrade["Run so-elastic-fleet-package-upgrade"]
    
    PackageUpgrade --> FleetServer["Update FleetServer Policies<br/>so-elastic-fleet-integration-policy-elastic-fleet-server"]
    FleetServer --> ElasticDefend["Configure Elastic Defend<br/>so-elastic-fleet-integration-policy-elastic-defend"]
    
    ElasticDefend --> LoopEndpoints["Loop: /opt/so/conf/elastic-fleet/integrations/endpoints-initial/*.json"]
    LoopEndpoints --> CheckIntegration1["elastic_fleet_integration_check"]
    CheckIntegration1 -->|Exists| Update1["elastic_fleet_integration_update"]
    CheckIntegration1 -->|Missing| Create1["elastic_fleet_integration_create"]
    
    Update1 --> LoopGridGeneral
    Create1 --> LoopGridGeneral
    
    LoopGridGeneral["Loop: /opt/so/conf/elastic-fleet/integrations/grid-nodes_general/*.json"] --> CheckIntegration2["elastic_fleet_integration_check"]
    CheckIntegration2 -->|Exists| Update2["elastic_fleet_integration_update"]
    CheckIntegration2 -->|Missing| Create2["elastic_fleet_integration_create"]
    
    Update2 --> LoopGridHeavy
    Create2 --> LoopGridHeavy
    
    LoopGridHeavy["Loop: /opt/so/conf/elastic-fleet/integrations/grid-nodes_heavy/*.json"] --> CheckIntegration3["elastic_fleet_integration_check"]
    CheckIntegration3 -->|Exists| Update3["elastic_fleet_integration_update"]
    CheckIntegration3 -->|Missing| Create3["elastic_fleet_integration_create"]
    
    Update3 --> LoopOptional
    Create3 --> LoopOptional
    
    LoopOptional["Loop: /opt/so/conf/elastic-fleet/integrations-optional/FleetServer*/*.json"] --> CheckIntegration4["elastic_fleet_integration_check"]
    CheckIntegration4 -->|Exists| Update4["elastic_fleet_integration_update"]
    CheckIntegration4 -->|Missing| Create4["elastic_fleet_integration_create"]
    
    Update4 --> CreateState["Create /opt/so/state/eaintegrations.txt"]
    Create4 --> CreateState
    CreateState --> Complete["Complete"]
```

**Sources:** [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load:11-116]()

### Integration Check, Create, and Update Functions

The integration management functions provide CRUD operations for integration instances within agent policies:

| Function | Purpose | API Endpoint |
|----------|---------|--------------|
| `elastic_fleet_integration_check` | Retrieves integration ID by name within policy | `GET /api/fleet/agent_policies/{policy}` |
| `elastic_fleet_integration_create` | Creates new integration instance | `POST /api/fleet/package_policies` |
| `elastic_fleet_integration_update` | Updates existing integration configuration | `PUT /api/fleet/package_policies/{id}` |
| `elastic_fleet_integration_remove` | Deletes integration from policy | `POST /api/fleet/package_policies/delete` |

**Sources:** [salt/elasticfleet/tools/sbin/so-elastic-fleet-common:33-83]()

## Integration Upgrade Management

### Auto-Upgrade Configuration

The `auto_upgrade_integrations` pillar setting controls whether Security Onion automatically upgrades integration policies when package versions change.

```yaml
elasticfleet:
  config:
    auto_upgrade_integrations: False
```

When disabled (default), only core default packages are upgraded automatically. Non-default packages that are in use remain at their current version until manually upgraded.

**Sources:** [salt/elasticfleet/defaults.yaml:22](), [salt/elasticfleet/soc_elasticfleet.yaml:48-52]()

### Integration Upgrade Process

The `so-elastic-fleet-integration-upgrade` script performs dry-run validation before upgrading integration policies to match package versions.

```mermaid
flowchart TD
    Start["so-elastic-fleet-integration-upgrade"] --> GetPolicies["elastic_fleet_agent_policy_ids"]
    GetPolicies --> LoopPolicies["For each agent policy"]
    
    LoopPolicies --> GetIntegrations["elastic_fleet_integration_policy_names"]
    GetIntegrations --> LoopIntegrations["For each integration"]
    
    LoopIntegrations --> SkipCheck{"Skip elastic-defend-endpoints<br/>and fleet_server-* ?"}
    SkipCheck -->|Yes| NextIntegration["Next Integration"]
    SkipCheck -->|No| GetPackage["elastic_fleet_integration_policy_package_name"]
    
    GetPackage --> AutoUpgradeCheck{"auto_upgrade_integrations<br/>enabled?"}
    AutoUpgradeCheck -->|No| DefaultCheck{"Is default package?"}
    AutoUpgradeCheck -->|Yes| GetVersions
    DefaultCheck -->|No| NextIntegration
    DefaultCheck -->|Yes| GetVersions
    
    GetVersions["Get Current & Available Versions"] --> CompareVersions{"Versions differ?"}
    CompareVersions -->|No| NextIntegration
    CompareVersions -->|Yes| DryRun["elastic_fleet_integration_policy_dryrun_upgrade"]
    
    DryRun --> CheckErrors{"Errors in dry run?"}
    CheckErrors -->|Yes| SetError["ERROR = true"]
    CheckErrors -->|No| Upgrade["elastic_fleet_integration_policy_upgrade"]
    
    Upgrade --> NextIntegration
    SetError --> NextIntegration
    NextIntegration --> LoopIntegrations
```

The dry run checks for potential conflicts before applying the upgrade, such as configuration schema changes or incompatible settings.

**Sources:** [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-integration-upgrade:27-95]()

## Optional and Addon Integrations

### Optional Integration Configuration

Optional integrations are configured per Fleet node and dynamically generated based on pillar settings. These integrations require API keys or specific configuration.

```mermaid
graph TB
    subgraph "Optional Integration Configuration"
        Pillar["elasticfleet:optional_integrations"] --> Sublime["sublime_platform<br/>enabled_nodes: []<br/>api_key: <br/>base_url: <br/>poll_interval: 5m"]
        Pillar --> Kismet["kismet<br/>enabled_nodes: []<br/>api_key: <br/>base_url: <br/>poll_interval: 1m"]
    end
    
    subgraph "Dynamic File Generation"
        ConfigSLS["elasticfleet/config.sls"] --> CheckEnabled{"Node in enabled_nodes?"}
        CheckEnabled -->|Yes| CreateFile["Create integration JSON<br/>/opt/so/conf/elastic-fleet/integrations-optional/<br/>FleetServer_nodename/integration.json"]
        CheckEnabled -->|No| DeleteFile["Delete integration JSON"]
    end
    
    subgraph "Integration Loading"
        LoadScript["so-elastic-fleet-integration-policy-load"] --> ScanOptional["Scan /opt/so/conf/elastic-fleet/integrations-optional/FleetServer*/*.json"]
        ScanOptional --> LoadToPolicy["Load to Fleet Policy"]
    end
    
    Sublime --> CheckEnabled
    Kismet --> CheckEnabled
    CreateFile --> LoadScript
```

**Sources:** [salt/elasticfleet/defaults.yaml:59-70](), [salt/elasticfleet/config.sls:174-213]()

### Addon Integration Management

The `so-elastic-fleet-optional-integrations-load` script manages all non-core packages from the Elastic registry, automatically installing and upgrading them based on subscription settings and version availability.

```mermaid
flowchart TD
    Start["so-elastic-fleet-optional-integrations-load"] --> CheckState["Check /opt/so/state/estemplates.txt"]
    CheckState -->|Missing| Exit1["Exit - ES not ready"]
    CheckState -->|Exists| GetPackages["Get installed packages<br/>elastic_fleet_installed_packages"]
    
    GetPackages --> InitArrays["Initialize:<br/>in_use_integrations[]<br/>EXCLUDED_INTEGRATIONS[]"]
    
    InitArrays --> GetPolicies["elastic_fleet_agent_policy_ids"]
    GetPolicies --> LoopPolicies["For each agent policy"]
    
    LoopPolicies --> GetIntegrations["Get integrations in policy"]
    GetIntegrations --> CheckDefault{"Is default package?"}
    CheckDefault -->|Yes| NextPolicy
    CheckDefault -->|No| AddToInUse["Add to in_use_integrations[]"]
    
    AddToInUse --> NextPolicy["Next Policy"]
    NextPolicy --> LoopPolicies
    
    LoopPolicies --> CreateBulkList["Initialize bulk install list<br/>{packages: []}"]
    CreateBulkList --> LoopPackages["For each package in registry"]
    
    LoopPackages --> CheckExcluded{"In EXCLUDED_INTEGRATIONS?"}
    CheckExcluded -->|Yes| SkipPackage
    CheckExcluded -->|No| CheckSubscription{"subscription_integrations<br/>enabled?"}
    
    CheckSubscription -->|No| CheckBasic{"Requires basic<br/>license only?"}
    CheckSubscription -->|Yes| CheckInstalled
    CheckBasic -->|No| SkipPackage["Skip Package"]
    CheckBasic -->|Yes| CheckInstalled
    
    CheckInstalled{"Package installed?"}
    CheckInstalled -->|No| AddToBulk["Add to bulk install list"]
    CheckInstalled -->|Yes| CompareVersions{"Latest > Installed?"}
    
    CompareVersions -->|No| SkipPackage
    CompareVersions -->|Yes| CheckAutoUpgrade{"auto_upgrade_integrations<br/>enabled?"}
    
    CheckAutoUpgrade -->|No| CheckInUse{"In in_use_integrations?"}
    CheckAutoUpgrade -->|Yes| AddToBulk
    CheckInUse -->|Yes| SkipPackage
    CheckInUse -->|No| AddToBulk
    
    AddToBulk --> SkipPackage
    SkipPackage --> LoopPackages
    
    LoopPackages --> ChunkInstall["Chunk packages into groups of 25"]
    ChunkInstall --> BulkInstall["elastic_fleet_bulk_package_install"]
    BulkInstall --> UpdateComponents["Update package components file<br/>/opt/so/state/esfleet_package_components.json"]
    UpdateComponents --> Complete["Complete"]
```

The bulk installation API accepts up to 100 packages per request, but Security Onion chunks requests to 25 packages for reliability.

**Sources:** [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load:52-202]()

### Excluded Integrations

Certain integrations are excluded from automatic installation because they require manual Elastic Stack configuration:

| Integration | Reason for Exclusion |
|-------------|---------------------|
| `apm` | Requires APM Server configuration and separate infrastructure |

**Sources:** [salt/elasticfleet/tools/sbin_jinja/so-elastic-fleet-optional-integrations-load:26-28]()

## Integration Defaults Generation

### Dynamic Defaults for Addon Integrations

The `integration-defaults.map.jinja` file automatically generates Elasticsearch index template and ILM policy defaults for all installed addon integrations by inspecting the package registry.

```mermaid
graph TB
    subgraph "Input Files"
        PackageComponents["/opt/so/state/esfleet_package_components.json<br/>Package names and data streams"]
        ComponentTemplates["/opt/so/state/esfleet_component_templates.json<br/>Installed component templates"]
        CorePackages["elasticfleet:packages<br/>Core package list"]
    end
    
    subgraph "Processing"
        MapJinja["integration-defaults.map.jinja"] --> LoopPackages["For each package"]
        LoopPackages --> CheckCore{"Is core package?"}
        CheckCore -->|Yes| Skip["Skip"]
        CheckCore -->|No| LoopStreams["For each data stream"]
        
        LoopStreams --> DetermineType["Determine type<br/>logs- or metrics-"]
        DetermineType --> BuildKey["Build integration key<br/>so-logs-package_x_stream"]
        BuildKey --> CheckGeneric{"Uses .generic template?"}
        
        CheckGeneric -->|Yes| CheckExists{"Template exists?"}
        CheckGeneric -->|No| BuildDefaults
        CheckExists -->|No| UseFilestream["Use logs-filestream.generic@package"]
        CheckExists -->|Yes| BuildDefaults
        
        UseFilestream --> BuildDefaults["Generate defaults:<br/>index_template<br/>policy<br/>composed_of"]
        BuildDefaults --> AddToMap["Add to ADDON_INTEGRATION_DEFAULTS"]
    end
    
    subgraph "Output"
        AddToMap --> ESDefaults["Merge with elasticsearch:indices defaults"]
        ESDefaults --> TemplateCreation["Template creation by elasticsearch states"]
    end
    
    PackageComponents --> MapJinja
    ComponentTemplates --> MapJinja
    CorePackages --> MapJinja
```

The generated defaults include:

- **Index Template Configuration**: Composed component templates, index patterns, and priority settings
- **ILM Policy**: Hot/warm/cold/delete phase definitions with default timings
- **Component Template References**: Links to `@package`, `@custom`, and global templates

**Sources:** [salt/elasticfleet/integration-defaults.map.jinja:1-182]()

### Handling Generic Templates

Many integrations use generic component templates (e.g., `logs-aws.generic`) that may not exist in the registry. The system detects this and falls back to `logs-filestream.generic@package` while maintaining the ability to customize via `@custom` templates.

```mermaid
graph LR
    Integration["Integration:<br/>logs-gcp_pubsub.generic-*"] --> CheckTemplate{"Component template<br/>logs-gcp_pubsub.generic@package<br/>exists?"}
    CheckTemplate -->|Yes| UseSpecific["composed_of:<br/>- logs-gcp_pubsub.generic@package<br/>- logs-gcp_pubsub.generic@custom"]
    CheckTemplate -->|No| UseFilestream["composed_of:<br/>- logs-filestream.generic@package<br/>- logs-gcp_pubsub.generic@custom"]
    
    UseSpecific --> CustomizationAllowed["Custom ILM policy:<br/>so-logs-gcp_pubsub_x_generic-logs"]
    UseFilestream --> CustomizationAllowed
```

This approach allows users to customize ILM policies and index settings for integrations using generic templates without requiring package-specific component templates.

**Sources:** [salt/elasticfleet/integration-defaults.map.jinja:91-98]()

## Fleet API Integration Functions

### Core API Functions

The `so-elastic-fleet-common` library provides wrapper functions around the Kibana Fleet API:

| Function | Purpose | HTTP Method | Endpoint |
|----------|---------|-------------|----------|
| `fleet_api` | Base wrapper for all Fleet API calls | Various | `/api/fleet/{path}` |
| `elastic_fleet_package_version_check` | Get installed package version | GET | `/api/fleet/epm/packages/{package}` |
| `elastic_fleet_package_latest_version_check` | Get latest available version | GET | `/api/fleet/epm/packages/{package}` |
| `elastic_fleet_package_install` | Install/upgrade package | POST | `/api/fleet/epm/packages/{package}/{version}` |
| `elastic_fleet_bulk_package_install` | Bulk package installation | POST | `/api/fleet/epm/packages/_bulk` |
| `elastic_fleet_installed_packages` | List installed packages | GET | `/api/fleet/epm/packages/installed` |
| `elastic_fleet_integration_policy_upgrade` | Upgrade integration policy | POST | `/api/fleet/package_policies/upgrade` |
| `elastic_fleet_integration_policy_dryrun_upgrade` | Validate upgrade | POST | `/api/fleet/package_policies/upgrade/dryrun` |

All functions include retry logic and error handling. The `fleet_api` function automatically retries requests up to 3 times with 10-second delays.

**Sources:** [salt/elasticfleet/tools/sbin/so-elastic-fleet-common:26-227]()

### Authentication and Configuration

All Fleet API calls use credential files for authentication:

- **Elasticsearch credentials**: `/opt/so/conf/elasticsearch/curl.config`
- **Kibana credentials**: `/opt/so/conf/kibana/curl.config`

The credential files are generated during initial setup and contain authentication tokens for API access.

**Sources:** [salt/elasticfleet/tools/sbin/so-elastic-fleet-common:30]()

## State File Management

### State Files for Lifecycle Tracking

Security Onion uses state files to track integration lifecycle operations and prevent unnecessary re-execution:

| State File | Purpose | Trigger for Deletion |
|------------|---------|---------------------|
| `/opt/so/state/eaintegrations.txt` | Tracks successful integration loading | Integration config files change |
| `/opt/so/state/elastic_fleet_packages.txt` | Tracks current package list | Package list in pillar changes |
| `/opt/so/state/estemplates.txt` | Tracks Elasticsearch template loading | Core index settings change |
| `/opt/so/state/esfleet_package_components.json` | Package data stream metadata | After bulk package install |
| `/opt/so/state/esfleet_component_templates.json` | Installed component template names | After bulk package install |

When Salt detects configuration changes, it removes the relevant state file, triggering re-execution of the associated lifecycle scripts on the next highstate.

**Sources:** [salt/elasticfleet/config.sls:207-213](), [salt/elasticfleet/enabled.sls:147-160]()

## Integration Configuration Storage

### Configuration File Structure

Integration configurations are stored as JSON files in structured directories:

```
/opt/so/conf/elastic-fleet/integrations/
├── endpoints-initial/
│   ├── elastic-defend-endpoints.json
│   └── system-endpoints.json
├── grid-nodes_general/
│   ├── system-grid-general.json
│   └── elasticsearch-grid-general.json
├── grid-nodes_heavy/
│   ├── system-grid-heavy.json
│   └── zeek-grid-heavy.json
├── elastic-defend/
│   └── elastic-defend-endpoints.json
└── fleet-server/
    └── fleet-server.json

/opt/so/conf/elastic-fleet/integrations-optional/
└── FleetServer_{hostname}/
    ├── sublime_platform.json
    └── kismet.json
```

Each JSON file contains the complete integration policy configuration including package reference, input configurations, and variable settings.

**Sources:** [salt/elasticfleet/config.sls:143-165](), [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load:22-108]()

### Integration JSON Structure

Integration configuration files follow the Elastic Fleet package policy schema:

```json
{
  "name": "integration-name",
  "namespace": "default",
  "description": "",
  "package": {
    "name": "package_name",
    "title": "Package Title",
    "version": "X.X.X"
  },
  "enabled": true,
  "policy_ids": ["agent-policy-id"],
  "vars": {},
  "inputs": []
}
```

**Sources:** [salt/elasticfleet/files/integrations/elastic-defend/elastic-defend-endpoints.json:1-33]()

## Elastic Defend Special Handling

### Elastic Defend Integration Management

Elastic Defend receives special handling in the integration lifecycle due to its critical role in endpoint security. The integration is managed by a dedicated script that performs policy upgrades rather than simple updates.

```mermaid
sequenceDiagram
    participant Load as so-elastic-fleet-integration-policy-load
    participant Defend as so-elastic-fleet-integration-policy-elastic-defend
    participant Common as so-elastic-fleet-common
    participant Fleet as Fleet API
    
    Load->>Defend: Execute for Elastic Defend
    
    loop For each integration in elastic-defend/
        Defend->>Common: elastic_fleet_integration_check
        Common->>Fleet: GET agent_policies/endpoints-initial
        Fleet-->>Common: Return integration ID
        
        alt Integration exists
            Defend->>Common: elastic_fleet_integration_policy_upgrade(ID)
            Common->>Fleet: POST package_policies/upgrade
            Fleet-->>Common: Upgrade result
        else Integration missing
            Defend->>Common: elastic_fleet_integration_create
            Common->>Fleet: POST package_policies
            Fleet-->>Common: Create result
        end
    end
```

This approach ensures Elastic Defend integrations receive package updates automatically while preserving custom configuration settings.

**Sources:** [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-load:18-19](), [salt/elasticfleet/tools/sbin/so-elastic-fleet-integration-policy-elastic-defend:12-34]()

## Grid Agent Upgrade Coordination

### Automatic Agent Upgrades

The `so-elastic-agent-grid-upgrade` script identifies grid node agents running outdated versions and triggers bulk upgrades through the Fleet API.

```mermaid
flowchart LR
    Start["so-elastic-agent-grid-upgrade"] --> Query["Query Fleet API:<br/>agents NOT version: X.X.X<br/>AND policy_id: so-grid-nodes_*"]
    Query --> Check{"Agents found?"}
    Check -->|No| Exit["Exit - No upgrades needed"]
    Check -->|Yes| BuildList["Build agent ID list"]
    BuildList --> Upgrade["POST /api/fleet/agents/bulk_upgrade<br/>version: X.X.X<br/>agents: [IDs]"]
    Upgrade --> Complete["Complete"]
```

This operation runs during Salt highstates after integration upgrades to ensure grid node agents remain synchronized with package versions.

**Sources:** [salt/elasticfleet/tools/sbin_jinja/so-elastic-agent-grid-upgrade:16-41](), [salt/elasticfleet/enabled.sls:168-173]()

## Reset and Recovery

### Fleet Reset Procedure

The `so-elastic-fleet-reset` script provides complete teardown and recreation of the Fleet infrastructure. This operation should only be used as a last resort when Fleet has become unrecoverable.

```mermaid
graph TD
    Start["so-elastic-fleet-reset"] --> Confirm["User confirms with AGREE"]
    Confirm --> UninstallAgents["salt * cmd.run elastic-agent uninstall -f"]
    UninstallAgents --> StopFleet["so-elastic-fleet-stop --force"]
    StopFleet --> DeletePillars["Remove elasticfleet data from pillars"]
    DeletePillars --> RestartKibana["so-kibana-restart --force"]
    RestartKibana --> DeleteState["rm /opt/so/state/eaintegrations.txt"]
    DeleteState --> Setup["so-elastic-fleet-setup"]
    Setup --> ReinstallAgents["salt * state.apply elasticfleet.install_agent_grid"]
    ReinstallAgents --> Complete["Fleet reset complete"]
```

The reset operation:
1. Uninstalls all Elastic Agents from grid nodes
2. Stops the Fleet Server container
3. Removes Fleet configuration from Salt pillars
4. Restarts Kibana to clear Fleet indices
5. Runs full Fleet setup
6. Reinstalls agents on all grid nodes

**Warning**: All enrolled agents will lose their enrollment and require reinstallation. Fleet node configurations are removed and must be manually recreated.

**Sources:** [salt/manager/tools/sbin_jinja/so-elastic-fleet-reset:14-51]()

---

# Page: System Maintenance

# System Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/data/addtotab.sh](pillar/data/addtotab.sh)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/firewall/init.sls](salt/firewall/init.sls)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)

</details>



## Purpose and Scope

This document describes the operational maintenance subsystems of Security Onion, including automated health monitoring, periodic cleanup tasks, system status reporting, and dynamic configuration management. System Maintenance encompasses the cron-based automation, health check mechanisms, monitoring integrations, and operational utilities that keep a Security Onion deployment running smoothly.

For information about system updates and version migrations, see [Update Process (soup)](#2.3). For firewall configuration specifics, see [Firewall Management](#10.1). For detailed monitoring configuration, see [Monitoring and Telegraf](#10.2). For health check implementation details, see [System Health and Status](#10.3).

## Maintenance Architecture Overview

Security Onion implements a distributed maintenance architecture where Salt orchestrates system-wide tasks while local cron jobs handle node-specific maintenance operations. The system maintains comprehensive logging, automated health checks, and dynamic configuration updates across all node types.

```mermaid
graph TB
    subgraph "Salt Orchestration Layer"
        SaltMaster["Salt Master<br/>/opt/so/saltstack"]
        CommonStates["common.sls<br/>Base Maintenance"]
        ManagerStates["manager.sls<br/>Manager Tasks"]
    end
    
    subgraph "Automated Tasks"
        StatusCron["so-status_check_cron<br/>*/1 * * * *"]
        CommonCheck["common_status_check_cron<br/>*/10 * * * *"]
        SensorClean["so-sensor-clean<br/>* * * * *"]
        RaidCheck["so-raid-status<br/>*/15 * * * *"]
        RepoSync["so-repo-sync<br/>configurable"]
        AgentStatus["so_fleetagent_status<br/>*/5 * * * *"]
        AgentMonitor["so_fleetagent_monitor<br/>configurable"]
    end
    
    subgraph "Directory Structure"
        OptSo["/opt/so<br/>Base Directory"]
        ConfDir["/opt/so/conf<br/>Configuration"]
        LogDir["/opt/so/log<br/>Logs"]
        StateDir["/opt/so/state<br/>State Files"]
        StatusLog["/opt/so/log/sostatus/status.log"]
        AgentLog["/opt/so/log/agents/agentstatus.log"]
    end
    
    subgraph "Utilities"
        SoStatus["/usr/sbin/so-status<br/>Status Reporter"]
        SoCommonCheck["/usr/sbin/so-common-status-check<br/>Health Validator"]
        SoSensorClean["/usr/sbin/so-sensor-clean<br/>Sensor Cleanup"]
        SoRaidStatus["/usr/sbin/so-raid-status<br/>RAID Monitor"]
        SoRepoSync["/usr/sbin/so-repo-sync<br/>Repository Sync"]
        SoAgentStatus["/usr/sbin/so-elasticagent-status<br/>Agent Status"]
    end
    
    subgraph "Dynamic Updates"
        AddToTab["addtotab.sh<br/>Pillar Updates"]
        LocalPillars["/opt/so/saltstack/local/pillar/data"]
        NodeTabs["*tab.sls files<br/>Node Registry"]
    end
    
    SaltMaster --> CommonStates
    SaltMaster --> ManagerStates
    
    CommonStates --> StatusCron
    CommonStates --> CommonCheck
    CommonStates --> SensorClean
    CommonStates --> RaidCheck
    
    ManagerStates --> RepoSync
    ManagerStates --> AgentStatus
    ManagerStates --> AgentMonitor
    
    StatusCron --> SoStatus
    CommonCheck --> SoCommonCheck
    SensorClean --> SoSensorClean
    RaidCheck --> SoRaidStatus
    RepoSync --> SoRepoSync
    AgentStatus --> SoAgentStatus
    
    SoStatus --> StatusLog
    SoAgentStatus --> AgentLog
    
    CommonStates --> OptSo
    OptSo --> ConfDir
    OptSo --> LogDir
    OptSo --> StateDir
    
    AddToTab --> LocalPillars
    LocalPillars --> NodeTabs
    NodeTabs --> SaltMaster
```

**Sources:** [salt/common/init.sls:1-275](), [salt/manager/init.sls:1-243]()

## Core Directory Structure

Security Onion maintains a standardized directory hierarchy under `/opt/so` for configuration, logs, and state management. The `socore` user (UID/GID 939) owns most operational directories to enforce consistent permissions across services.

### Primary Directories

| Directory Path | Purpose | Owner | Permissions | Created By |
|---------------|---------|-------|-------------|------------|
| `/opt/so` | Base directory for all SO components | socore:socore | 755 | [common/init.sls:62-66]() |
| `/opt/so/conf` | Service configuration files | socore:socore | 770 | [common/init.sls:43-48]() |
| `/opt/so/conf/so-status` | Status check configuration | socore:socore | 770 | [common/init.sls:50-60]() |
| `/opt/so/log` | Service log files | root:root | 755 | [common/init.sls:68-71]() |
| `/opt/so/log/sostatus` | Status check logs | root:root | 755 | [common/init.sls:195-206]() |
| `/opt/so/state` | State tracking files | socore:socore | - | [common/init.sls:74-79]() |
| `/opt/so/tmp` | Temporary files | socore:socore | - | [common/init.sls:81-86]() |
| `/opt/so/saltstack/default` | Default Salt pillar data | socore:socore | - | [manager/init.sls:165-172]() |
| `/opt/so/saltstack/local` | Local Salt pillar overrides | socore:socore | 750/640 | [manager/init.sls:174-185]() |

### Manager-Specific Directories

Manager nodes maintain additional directories for repository management, agent monitoring, and rule storage:

| Directory Path | Purpose | Owner | Created By |
|---------------|---------|-------|------------|
| `/opt/so/log/reposync` | Repository sync logs | socore:socore | [manager/init.sls:19-26]() |
| `/opt/so/log/agents` | Fleet agent status logs | root:root | [manager/init.sls:28-35]() |
| `/opt/so/conf/agents` | Agent monitoring configuration | root:root | [manager/init.sls:37-44]() |
| `/opt/so/log/yarasync` | YARA rule sync logs | socore:socore | [manager/init.sls:57-64]() |
| `/opt/so/conf/reposync` | Repository sync configuration | socore:socore | [manager/init.sls:72-79]() |
| `/nsm/repo` | Local package repository | socore:socore | [manager/init.sls:81-89]() |
| `/nsm/rules/yara` | YARA rules directory | socore:socore | [manager/init.sls:187-192]() |
| `/nsm/rules/suricata/etopen` | Suricata ET Open rules | 939:939 | [manager/init.sls:215-220]() |

**Sources:** [salt/common/init.sls:43-86](), [salt/manager/init.sls:19-220]()

## Automated Maintenance Tasks

```mermaid
graph TD
    subgraph "Every Minute"
        StatusCheck["so-status_check_cron<br/>Identifier: so-status_check_cron<br/>Command: /usr/sbin/so-status -j"]
        SensorClean["so-sensor-clean<br/>Identifier: so-sensor-clean<br/>Command: /usr/sbin/so-sensor-clean<br/>(Sensors Only)"]
    end
    
    subgraph "Every 5 Minutes"
        AgentStatus["so_fleetagent_status<br/>Identifier: so_fleetagent_status<br/>Command: /usr/sbin/so-elasticagent-status<br/>(Manager Only)"]
    end
    
    subgraph "Every 10 Minutes"
        CommonCheck["common_status_check_cron<br/>Identifier: common_status_check<br/>Command: /usr/sbin/so-common-status-check"]
    end
    
    subgraph "Every 15 Minutes"
        RaidStatus["so-raid-status<br/>Identifier: so-raid-status<br/>Command: /usr/sbin/so-raid-status<br/>(Hardware Nodes Only)"]
    end
    
    subgraph "Configurable Schedule"
        RepoSync["so-repo-sync<br/>Identifier: so-repo-sync<br/>Hour: MANAGERMERGED.reposync.hour<br/>Minute: MANAGERMERGED.reposync.minute"]
        AgentMonitor["so_fleetagent_monitor<br/>Identifier: so_fleetagent_monitor<br/>Interval: MANAGERMERGED.agent_monitoring.config.run_interval<br/>Uses flock for mutual exclusion"]
    end
    
    StatusCheck -->|"Output"| StatusLog["/opt/so/log/sostatus/status.log"]
    AgentStatus -->|"Output"| AgentLog["/opt/so/log/agents/agentstatus.log"]
```

### Status Check Cron Job

The `so-status_check_cron` runs every minute on all nodes, executing `/usr/sbin/so-status -j` and writing JSON output to `/opt/so/log/sostatus/status.log`. This log file is consumed by the Grid interface to display node health status.

```yaml
# Configuration in common/init.sls
so-status_check_cron:
  cron.present:
    - name: '/usr/sbin/so-status -j > /opt/so/log/sostatus/status.log 2>&1'
    - identifier: so-status_check_cron
    - user: root
    - minute: '*/1'
```

**Sources:** [salt/common/init.sls:209-218]()

### Common Status Check

The `common_status_check_cron` runs every 10 minutes on all nodes to perform general health validation, including checks for pending system restarts. This utility ensures the system is in a healthy operational state.

**Sources:** [salt/common/init.sls:221-226]()

### Sensor Cleanup

On sensor nodes (eval, standalone, sensor, heavynode roles), the `so-sensor-clean` cron job runs every minute to perform automatic cleanup of temporary files and manage disk space on `/nsm` partitions.

**Sources:** [salt/common/init.sls:180-192]()

### RAID Status Monitoring

On hardware nodes (excluding cloud instances SO2AMI01, SO2AZI01, SO2GCI01), the `so-raid-status` cron job monitors RAID array health every 15 minutes. This requires the `securityonion-raidtools` and `securityonion-megactl` packages on Oracle Enterprise Linux systems.

```yaml
# RAID monitoring configuration
so-raid-status:
  cron.present:
    - name: '/usr/sbin/so-raid-status > /dev/null 2>&1'
    - identifier: so-raid-status
    - user: root
    - minute: '*/15'
```

**Sources:** [salt/common/init.sls:244-266]()

### Repository Synchronization

Manager nodes can enable automatic repository synchronization via the `so-repo-sync` cron job. This task downloads Security Onion package updates from configured mirrors to the local repository at `/nsm/repo`. The schedule is controlled by pillar values:

- `MANAGERMERGED.reposync.enabled` - Boolean flag to enable/disable
- `MANAGERMERGED.reposync.hour` - Hour to run (0-23)
- `MANAGERMERGED.reposync.minute` - Minute to run (0-59)

Configuration files:
- `/opt/so/conf/reposync/repodownload.conf` - Repository sources
- `/opt/so/conf/reposync/mirror.txt` - Mirror URLs

**Sources:** [salt/manager/init.sls:112-137]()

### Fleet Agent Monitoring

Manager nodes run two agent monitoring tasks:

1. **Agent Status Collection** (`so_fleetagent_status`): Runs every 5 minutes, collects status from all Fleet-managed agents and writes to `/opt/so/log/agents/agentstatus.log`

2. **Agent Health Monitor** (`so_fleetagent_monitor`): Runs at configurable intervals (via `MANAGERMERGED.agent_monitoring.config.run_interval`), actively monitors critical agents and can trigger alerts. Uses `flock` for mutual exclusion to prevent concurrent runs:

```bash
/bin/flock -n /opt/so/log/agents/agent-monitor.lock /usr/sbin/so-elastic-agent-monitor
```

Critical agent patterns are configured in `/opt/so/conf/agents/critical-agents.txt` when `MANAGERMERGED.agent_monitoring.config.critical_agents` is defined.

**Sources:** [salt/manager/init.sls:139-163](), [salt/manager/init.sls:46-55]()

## System Utilities

Security Onion deploys maintenance utilities to `/usr/sbin` via Salt file recursion states. These scripts are owned by the `socore` user and have 755 permissions.

### Common Utilities Deployment

```mermaid
graph LR
    subgraph "Salt States"
        CommonSbin["common_sbin<br/>salt://common/tools/sbin"]
        CommonSbinJinja["common_sbin_jinja<br/>salt://common/tools/sbin_jinja<br/>(templated)"]
    end
    
    subgraph "Deployed Scripts"
        SoStatus["/usr/sbin/so-status"]
        SoCommonCheck["/usr/sbin/so-common-status-check"]
        SoSensorClean["/usr/sbin/so-sensor-clean"]
        SoRaidStatus["/usr/sbin/so-raid-status"]
        OtherUtils["Other maintenance scripts"]
    end
    
    subgraph "Manager-Only Scripts"
        ManagerSbin["manager_sbin<br/>salt://manager/tools/sbin"]
        ManagerSbinJinja["manager_sbin_jinja<br/>salt://manager/tools/sbin_jinja"]
        SoRepoSync["/usr/sbin/so-repo-sync"]
        SoAgentStatus["/usr/sbin/so-elasticagent-status"]
        SoAgentMonitor["/usr/sbin/so-elastic-agent-monitor"]
    end
    
    CommonSbin --> SoStatus
    CommonSbin --> SoSensorClean
    CommonSbin --> SoRaidStatus
    CommonSbinJinja --> SoCommonCheck
    CommonSbinJinja --> OtherUtils
    
    ManagerSbin --> SoRepoSync
    ManagerSbin --> SoAgentStatus
    ManagerSbin --> SoAgentMonitor
```

The `common_sbin` state excludes certain scripts on Heavy Nodes:
- `so-pcap-import` is excluded via pattern matching
- `so-import-pcap` is excluded and explicitly removed

Non-manager nodes have `soup` and `so-firewall` scripts explicitly removed as these are manager-only utilities.

**Sources:** [salt/common/init.sls:125-172](), [salt/manager/init.sls:91-110]()

### Status Configuration

The `/opt/so/conf/so-status/so-status.conf` file lists Docker containers that should be monitored by the `so-status` utility. Each service's Salt state appends its container name to this file using the `append` state type. For example:

```yaml
append_so-strelka-backend_so-status.conf:
  file.append:
    - name: /opt/so/conf/so-status/so-status.conf
    - text: so-strelka-backend
    - unless: grep -q so-strelka-backend /opt/so/conf/so-status/so-status.conf
```

When a service is disabled, its entry is commented out using `file.comment`.

**Sources:** [salt/common/init.sls:57-60](), [salt/strelka/backend/sostatus.sls:9-13]()

## Dynamic Configuration Updates

The `addtotab.sh` script enables dynamic updates to Salt pillar data without manual editing of YAML files. This is primarily used during node addition and configuration changes.

```mermaid
graph TD
    Setup["so-setup or<br/>node join process"]
    
    AddToTab["addtotab.sh<br/>TYPE NAME IPADDRESS CPUS<br/>GUID MANINT ROOTFS NSM MONINT"]
    
    subgraph "Pillar File Updates"
        CheckExisting["Check if node exists<br/>grep $NAME in $TYPE.sls"]
        RemoveOld["Remove old entry<br/>awk pattern matching"]
        AppendNew["Append new node data:<br/>- ip<br/>- manint<br/>- totalcpus<br/>- guid<br/>- rootfs<br/>- nsmfs<br/>- monint (sensors)"]
    end
    
    subgraph "Pillar Files"
        SensorsTab["/opt/so/saltstack/local/pillar/data/sensorstab.sls"]
        NodesTab["/opt/so/saltstack/local/pillar/data/nodestab.sls"]
        EvalTab["/opt/so/saltstack/local/pillar/data/evaltab.sls"]
        StandaloneTab["/opt/so/saltstack/local/pillar/data/standalonetab.sls"]
    end
    
    subgraph "Post-Update Actions"
        ApplyUtility["salt-call state.apply utility<br/>(eval/standalone)"]
        ApplyES["salt-call state.apply elasticsearch<br/>(nodestab)"]
    end
    
    Setup --> AddToTab
    AddToTab --> CheckExisting
    CheckExisting -->|"Exists"| RemoveOld
    CheckExisting -->|"New"| AppendNew
    RemoveOld --> AppendNew
    
    AppendNew --> SensorsTab
    AppendNew --> NodesTab
    AppendNew --> EvalTab
    AppendNew --> StandaloneTab
    
    SensorsTab --> ApplyUtility
    EvalTab --> ApplyUtility
    StandaloneTab --> ApplyUtility
    NodesTab --> ApplyES
```

### Script Parameters

The `addtotab.sh` script accepts the following positional parameters:

1. `$TYPE` - Tab file type: `sensorstab`, `nodestab`, `evaltab`, or `standalonetab`
2. `$NAME` - Node hostname
3. `$IPADDRESS` - Node management IP address
4. `$CPUS` - Total CPU count
5. `$GUID` - Unique node identifier
6. `$MANINT` - Management interface name
7. `$ROOTFS` - Root filesystem size
8. `$NSM` - NSM filesystem size
9. `$MONINT` - Monitoring interface name

### Entry Format

Each node entry follows this YAML structure:

```yaml
  nodename:
    ip: 192.168.1.100
    manint: ens160
    totalcpus: 8
    guid: 550e8400-e29b-41d4-a716-446655440000
    rootfs: 200G
    nsmfs: 2T
    monint: bond0  # For sensors, eval, standalone nodes
```

### Automatic State Application

After updating pillar data, the script automatically applies relevant Salt states:
- `state.apply utility` for eval/standalone nodes (unless $10 parameter is set)
- `state.apply elasticsearch` for nodes in nodestab

**Sources:** [pillar/data/addtotab.sh:1-60]()

## Monitoring Integration

Security Onion integrates with Telegraf for metrics collection and InfluxDB for storage. The `telegraf` Salt module provides a `send()` function for submitting custom metrics via UDP.

```mermaid
graph LR
    Services["Docker Containers<br/>Service Metrics"]
    
    CustomScripts["Maintenance Scripts<br/>Custom Metrics"]
    
    TelegrafModule["telegraf.send data<br/>salt/_modules/telegraf.py"]
    
    subgraph "Transmission"
        MainInt["Main Interface IP<br/>from pillar sensor:mainint<br/>or manager:mainint"]
        Port8094["UDP Port 8094"]
    end
    
    TelegrafContainer["so-telegraf<br/>Container"]
    
    InfluxDB["so-influxdb<br/>Metrics Storage"]
    
    Services --> TelegrafModule
    CustomScripts --> TelegrafModule
    
    TelegrafModule --> MainInt
    MainInt --> Port8094
    Port8094 --> TelegrafContainer
    TelegrafContainer --> InfluxDB
```

### Telegraf Module Implementation

The `telegraf.send()` function sends UDP datagrams to port 8094 on the management interface:

```python
def send(data):
    mainint = __salt__['pillar.get']('sensor:mainint', 
                                     __salt__['pillar.get']('manager:mainint'))
    mainip = __salt__['grains.get']('ip_interfaces').get(mainint)[0]
    dstport = 8094
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sent = sock.sendto(data.encode('utf-8'), (mainip, dstport))
    
    return sent
```

This allows maintenance scripts and health checks to submit operational metrics to the monitoring system without direct Telegraf configuration.

**Sources:** [salt/_modules/telegraf.py:1-17]()

## System Configuration Management

### Package Updates

Security Onion ensures critical system packages remain up-to-date through the `alwaysupdated` state, which uses `pkg.latest` to maintain current versions of:

- `openssl` - SSL/TLS library
- `openssh-server` - SSH daemon
- `bash` - Shell interpreter

These packages are updated on every Salt highstate application with `skip_suggestions: True` to avoid interactive prompts.

**Sources:** [salt/common/init.sls:97-103]()

### System Configuration

Common system settings applied to all nodes:

| Setting | Value | Purpose |
|---------|-------|---------|
| `net.core.wmem_default` | 26214400 | Network buffer size |
| `kernel.printk` | "3 4 1 3" | Suppress console messages |
| `timezone` | Etc/UTC | Standardize timestamps |

**Sources:** [salt/common/init.sls:14-107]()

### Elasticsearch Authentication Configuration

On Manager, Search, and Heavy nodes, the `elastic_curl_config` state synchronizes a curl configuration file for Elasticsearch authentication:

- Path: `/opt/so/conf/elasticsearch/curl.config`
- Permissions: 600 (read/write for owner only)
- Source: `salt://elasticsearch/curl.config`
- Template: Jinja-rendered with credentials

This configuration enables administrative scripts to authenticate to Elasticsearch without embedding credentials.

**Sources:** [salt/common/init.sls:110-122]()

### Git Configuration for Rule Repositories

Manager nodes configure Git safe directories to allow the `socore` user to interact with multiple rule repositories without ownership warnings:

```yaml
git_config_set_safe_dirs:
  git.config_set:
    - name: safe.directory
    - global: True
    - user: socore
    - multivar:
      - /nsm/rules/custom-local-repos/local-sigma
      - /nsm/rules/custom-local-repos/local-yara
      - /nsm/rules/custom-local-repos/local-suricata
      - /nsm/securityonion-resources
      - /opt/so/conf/soc/ai_summary_repos/securityonion-resources
      - /nsm/airgap-resources/playbooks
      - /opt/so/conf/soc/playbooks
```

This enables automated rule synchronization and backup operations.

**Sources:** [salt/manager/init.sls:201-213]()

## Legacy Cleanup

Security Onion maintenance includes removal of obsolete states and files from previous versions to prevent conflicts:

### Post-Setup Cron Removal

The `post_setup_cron` job, which ran `salt-call state.highstate` after initial setup, is explicitly removed to prevent unnecessary highstate applications:

```yaml
remove_post_setup_cron:
  cron.absent:
    - name: 'PATH=$PATH:/usr/sbin salt-call state.highstate'
    - identifier: post_setup_cron
```

**Sources:** [salt/common/init.sls:228-231]()

### Non-Manager Script Removal

Scripts that should only exist on Manager nodes are removed from other node types:
- `/usr/sbin/soup` (update utility)
- `/usr/sbin/so-firewall` (firewall management)

These were distributed to all nodes prior to version 2.4.50 but are now manager-only.

**Sources:** [salt/common/init.sls:162-172]()

### Heavy Node Script Exclusions

Heavy Nodes exclude PCAP import scripts as they don't perform import operations:
- `so-pcap-import` excluded during file recursion
- `so-import-pcap` explicitly removed if present

**Sources:** [salt/common/init.sls:133-160]()

## Role-Specific Maintenance

Different node roles have specialized maintenance requirements based on their function in the deployment.

### Manager Node Maintenance

```mermaid
graph TB
    subgraph "Repository Management"
        RepoSync["so-repo-sync cron<br/>Configurable schedule"]
        RepoLog["/opt/so/log/reposync/reposync.log"]
        RepoConf["/opt/so/conf/reposync/repodownload.conf"]
        MirrorList["/opt/so/conf/reposync/mirror.txt"]
        RepoDir["/nsm/repo<br/>Local package cache"]
    end
    
    subgraph "Agent Management"
        AgentStatus["so_fleetagent_status<br/>Every 5 minutes"]
        AgentMonitor["so_fleetagent_monitor<br/>Configurable interval"]
        CriticalAgents["/opt/so/conf/agents/critical-agents.txt"]
        AgentLogs["/opt/so/log/agents"]
    end
    
    subgraph "Rule Management"
        YaraSync["YARA rule sync"]
        SuricataRules["/nsm/rules/suricata"]
        YaraRules["/nsm/rules/yara"]
        CustomRepos["/nsm/rules/custom-local-repos"]
    end
    
    RepoSync --> RepoLog
    RepoSync --> RepoDir
    RepoConf --> RepoSync
    MirrorList --> RepoSync
    
    AgentStatus --> AgentLogs
    AgentMonitor --> AgentLogs
    CriticalAgents --> AgentMonitor
    
    YaraSync --> YaraRules
```

**Sources:** [salt/manager/init.sls:1-243]()

### Sensor Node Maintenance

Sensor nodes (including eval, standalone, sensor, and heavynode roles) perform continuous cleanup operations:

- **so-sensor-clean**: Runs every minute to manage disk space
  - Monitors `/nsm` filesystem usage
  - Removes old PCAP files based on retention policies
  - Cleans temporary extraction directories

- **Bond Interface Assignment**: Sensor nodes automatically set `monint: bond0` in their pillar data for standardized interface configuration

**Sources:** [salt/common/init.sls:180-192](), [pillar/data/addtotab.sh:46-54]()

### Hardware Node Maintenance

Physical hardware deployments (excluding cloud instances) include RAID monitoring:

- **Required Packages**: `securityonion-raidtools`, `securityonion-megactl`
- **Monitoring Frequency**: Every 15 minutes
- **Detection**: Automatic based on `so_model` grain (excludes SO2AMI01, SO2AZI01, SO2GCI01)

**Sources:** [salt/common/init.sls:244-267]()

## Version Management

Non-manager nodes maintain a local version file for tracking installed Security Onion version:

- Path: `/etc/soversion`
- Source: `salt://common/files/soversion`
- Templated: Yes (Jinja)
- Roles: All except eval, manager, managersearch, standalone

This file is used by maintenance scripts to verify version compatibility and track deployment versions across distributed nodes.

**Sources:** [salt/common/init.sls:233-242]()

---

# Page: Firewall Management

# Firewall Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/data/addtotab.sh](pillar/data/addtotab.sh)
- [salt/firewall/init.sls](salt/firewall/init.sls)

</details>



This document details the firewall management system in Security Onion. It explains how firewall rules are configured, applied, and customized across different node types in a Security Onion deployment. This page focuses on the internal firewall implementation; for information about network configuration, see [Network Configuration](#2.2).

## Overview

Security Onion implements a comprehensive firewall management system using iptables (or its equivalents) across all nodes in a deployment. The firewall is automatically configured during setup and managed through SaltStack, which allows for centralized control and consistent application of firewall rules.

The firewall system is designed around three key concepts:
- **Host Groups**: Collections of IP addresses or CIDR blocks
- **Port Groups**: Collections of TCP and UDP ports
- **Roles**: Node types with predefined firewall configurations

Sources: [salt/firewall/init.sls](), [salt/firewall/defaults.yaml]()

## Architecture

The Security Onion firewall management system employs a layered approach to provide both security and ease of management.

```mermaid
flowchart TD
    subgraph "Firewall Management System"
        A["SaltStack Configuration"] --> B["iptables Configuration"]
        C["Host Groups"] --> D["Firewall Rules"]
        E["Port Groups"] --> D
        F["Node Roles"] --> D
        D --> G["iptables-restore"]
        G --> H["Applied Firewall Rules"]
    end

    subgraph "Management Tools"
        I["so-firewall Command"] --> A
        J["Pillar Data"] --> A
        K["Web Interface"] --> J
    end

    subgraph "Chains"
        L["INPUT Chain"] 
        M["DOCKER-USER Chain"]
    end
    
    H --> L
    H --> M
```

The firewall configuration is primarily divided into two chains:
- **INPUT**: Controls direct access to the host
- **DOCKER-USER**: Controls access to Docker containers (services)

Each Security Onion node has its firewall configured based on its role, which determines what services it provides and what communications it allows.

Sources: [salt/firewall/init.sls](), [salt/firewall/defaults.yaml:179-1200]()

## Host Groups

Host groups define collections of IP addresses or CIDR blocks that are allowed to access specific services. Security Onion provides predefined host groups and allows for custom host groups.

```mermaid
flowchart LR
    subgraph "Host Groups"
        A["analyst"] --> Z["Access Control"]
        B["anywhere"] --> Z
        C["beats_endpoint"] --> Z
        D["dockernet"] --> Z
        E["elasticsearch_rest"] --> Z
        F["localhost"] --> Z
        G["manager"] --> Z
        H["sensor"] --> Z
        I["standalone"] --> Z
        J["syslog"] --> Z
        K["customhostgroup0-9"] --> Z
    end
    
    Z --> Y["Firewall Rules"]
```

### Predefined Host Groups

| Host Group | Description | Default Value |
|------------|-------------|---------------|
| analyst | IPs allowed access to analyst interfaces | [] |
| anywhere | IPs allowed access from anywhere | ["0.0.0.0/0"] |
| beats_endpoint | IPs allowed to send beats data | [] |
| dockernet | Docker network addresses | [] |
| elasticsearch_rest | IPs allowed to access Elasticsearch REST API | [] |
| localhost | Localhost access | ["127.0.0.1"] |
| manager | Manager node IPs | [] |
| sensor | Sensor node IPs | [] |
| standalone | Standalone node IPs | [] |
| self | The node's own IP | [] |
| syslog | IPs allowed to send syslog data | [] |
| customhostgroup0-9 | User-defined host groups | [] |

Sources: [salt/firewall/defaults.yaml:1-40](), [salt/firewall/soc_firewall.yaml:1-68]()

## Port Groups

Port groups define collections of TCP and UDP ports that are used by specific services. As with host groups, Security Onion provides predefined port groups and allows for custom port groups.

```mermaid
flowchart LR
    subgraph "Port Groups"
        A["all"] --> Z["Service Access"]
        B["beats_5044"] --> Z
        C["elasticsearch_rest"] --> Z
        D["kibana"] --> Z
        E["nginx"] --> Z
        F["ssh"] --> Z
        G["redis"] --> Z
        H["kafka_data"] --> Z
        I["customportgroup0-9"] --> Z
    end
    
    Z --> Y["Firewall Rules"]
```

### Predefined Port Groups

| Port Group | Protocol | Ports | Description |
|------------|----------|-------|-------------|
| all | TCP/UDP | 0-65535 | All ports |
| beats_5044 | TCP | 5044 | Filebeat data ingestion |
| elasticsearch_rest | TCP | 9200 | Elasticsearch REST API |
| elasticsearch_node | TCP | 9300 | Elasticsearch node communication |
| kibana | TCP | 5601 | Kibana web interface |
| nginx | TCP | 80, 443 | HTTP/HTTPS web access |
| ssh | TCP | 22 | SSH access |
| salt_manager | TCP | 4505, 4506 | SaltStack management |
| syslog | TCP/UDP | 514 | Syslog ingestion |
| strelka_frontend | TCP | 57314 | Strelka file analysis |

Sources: [salt/firewall/defaults.yaml:40-178](), [salt/firewall/soc_firewall.yaml:69-192]()

## Role-Based Firewall Configuration

Security Onion applies different firewall configurations based on the role of each node in the deployment. Each role has predefined rules for both the INPUT and DOCKER-USER chains.

```mermaid
flowchart TD
    subgraph "Node Roles"
        A["manager"] --> Z["Role-Based Firewall Configuration"]
        B["managersearch"] --> Z
        C["standalone"] --> Z
        D["sensor"] --> Z
        E["searchnode"] --> Z
        F["heavynode"] --> Z
        G["fleet"] --> Z
        H["eval"] --> Z
        I["import"] --> Z
        J["receiver"] --> Z
        K["idh"] --> Z
    end
    
    Z --> Y["Firewall Rules"]
    Y --> X["INPUT Chain"]
    Y --> W["DOCKER-USER Chain"]
```

### Manager Role Configuration

Manager nodes require access to various services for central management:

- **INPUT Chain**:
  - SSH access from anywhere
  - Salt communication from all managed nodes
  - Full access from localhost and Docker network

- **DOCKER-USER Chain**:
  - Elasticsearch, Kibana, and Logstash access for managed nodes
  - Docker registry access for managed nodes
  - Redis and InfluxDB for metrics and caching

Sources: [salt/firewall/defaults.yaml:366-442]()

### Sensor Role Configuration

Sensor nodes have more restrictive firewall rules:

- **INPUT Chain**:
  - SSH access from anywhere
  - Salt communication with manager
  - Full access from localhost and Docker network

- **DOCKER-USER Chain**:
  - Strelka frontend access for file analysis

Sources: [salt/firewall/defaults.yaml:1046-1109]()

### Standalone Role Configuration

Standalone nodes combine manager and sensor functions with appropriate firewall rules:

- **INPUT Chain**:
  - SSH access from anywhere
  - Salt communication for management
  - Full access from localhost and Docker network

- **DOCKER-USER Chain**:
  - Access to all services for local processes
  - Controlled access for external nodes

Sources: [salt/firewall/defaults.yaml:758-962]()

## Command-line Management

Security Onion provides command-line tools for firewall management:

### so-firewall-minion

This command adds a minion (node) to the appropriate host groups based on its role:

```
so-firewall-minion --role=<ROLE> --ip=<IP ADDRESS>
```

Example:
```
so-firewall-minion --role=manager --ip=192.168.254.100
```

Sources: [salt/manager/tools/sbin/so-firewall-minion]()

### so-firewall

The `so-firewall` command allows direct manipulation of host groups:

```
so-firewall includehost <hostgroup> <ip-address> [--apply]
```

## Web Interface Configuration

Security Onion provides a web interface for managing firewall rules. The configuration schema is defined in `salt/firewall/soc_firewall.yaml` and allows for:

- Adding/removing IP addresses from host groups
- Customizing port groups
- Creating custom host groups and port groups

The web interface provides both basic and advanced options, with some settings marked as read-only or advanced to prevent accidental misconfiguration.

Sources: [salt/firewall/soc_firewall.yaml]()

## Implementation Details

The firewall is implemented using iptables (on Linux) with fallback to firewalld if needed. The implementation is defined in the SaltStack state file `salt/firewall/init.sls`.

```mermaid
flowchart TD
    A["salt/firewall/init.sls"] --> B["Install iptables package"]
    B --> C["Install persistence package"]
    C --> D["Enable iptables service"]
    D --> E["Create config file"]
    E --> F["Apply iptables rules"]
    F --> G["Load rules with iptables-restore"]
    
    subgraph "RedHat-specific"
        H["Disable firewalld"]
        I["Enable firewalld fallback"]
    end
    
    E --> H
    G --> I
```

The implementation follows these steps:
1. Install iptables package
2. Install persistence package to ensure rules survive reboots
3. Enable iptables service
4. Create configuration file from template
5. Apply the rules using iptables-restore
6. On RedHat systems, disable firewalld (unless iptables fails)

Sources: [salt/firewall/init.sls:5-55]()

## Customizing Firewall Rules

### Custom Host Groups

You can create custom host groups by adding IP addresses to the predefined `customhostgroup0` through `customhostgroup9` host groups via the web interface or by modifying the Salt pillar data directly.

### Custom Port Groups

Similarly, you can create custom port groups by adding ports to the predefined `customportgroup0` through `customportgroup9` port groups.

### Example: Adding a Custom Service

To add a custom service that allows access from a specific IP to a specific port:

1. Add the IP address to an appropriate host group (e.g., customhostgroup0)
2. Add the port to an appropriate port group (e.g., customportgroup0)
3. Configure the role to allow access from the host group to the port group

## Troubleshooting

### Common Issues

1. **Unable to connect to a service**: Check that the source IP is in an appropriate host group and the service port is in a port group allowed for that host group.

2. **Rules not applying**: Verify that the rules were properly loaded with `iptables-save` and that the iptables service is running.

3. **Management connections failing**: Ensure that Salt management ports (4505, 4506) are open between the manager and other nodes.

### Checking Current Rules

To view the current iptables rules:

```
sudo iptables -L -v
```

To specifically check the DOCKER-USER chain:

```
sudo iptables -L DOCKER-USER -v
```

## Related Documentation

For more information about:
- Network configuration, see [Network Configuration](#2.2)
- Node types and roles, see [Node Types and Roles](#1.2)
- Salt configuration, see [Salt Configuration](#3)

---

# Page: Monitoring and Telegraf

# Monitoring and Telegraf

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)

</details>



## Purpose and Scope

This document describes Security Onion's monitoring infrastructure, focusing on Telegraf's role in metrics collection and the integration with InfluxDB for time-series storage. It covers the configuration of Telegraf agents, custom monitoring scripts, and the mechanisms for transmitting metrics from distributed nodes to the Manager.

For information about system health checks and status reporting displayed in the Grid interface, see [System Health and Status](#10.3). For information about Salt-based orchestration that deploys these monitoring components, see [Configuration Management (Salt)](#3).

## Architecture Overview

Security Onion implements a centralized monitoring architecture where Telegraf agents on each node collect system and service metrics, then transmit them to InfluxDB running on the Manager node. This enables real-time performance monitoring, capacity planning, and alerting across distributed deployments.

### Monitoring Components

```mermaid
graph TB
    subgraph "Each Node (Manager/Sensor/Search/etc)"
        Telegraf["Telegraf Agent"]
        SoStatus["so-status<br/>/usr/sbin/so-status"]
        CommonStatus["so-common-status-check<br/>/usr/sbin/so-common-status-check"]
        StatusLog["/opt/so/log/sostatus/status.log"]
        
        SoStatus -->|"Cron: */1 * * * *"| StatusLog
        CommonStatus -->|"Cron: */10 * * * *"| CommonStatus
    end
    
    subgraph "Manager Node Only"
        AgentStatus["so-elasticagent-status<br/>/usr/sbin/so-elasticagent-status"]
        AgentMonitor["so-elastic-agent-monitor<br/>/usr/sbin/so-elastic-agent-monitor"]
        AgentLog["/opt/so/log/agents/agentstatus.log"]
        
        AgentStatus -->|"Cron: */5 * * * *"| AgentLog
        AgentMonitor -->|"Cron: configurable interval"| AgentMonitor
    end
    
    subgraph "Hardware Nodes with RAID"
        RaidStatus["so-raid-status<br/>/usr/sbin/so-raid-status"]
        RaidStatus -->|"Cron: */15 * * * *"| RaidStatus
    end
    
    subgraph "Manager Node Storage"
        InfluxDB["InfluxDB<br/>Time-Series Database"]
    end
    
    Telegraf -->|"UDP Port 8094"| Telegraf
    Telegraf -->|"Metrics"| InfluxDB
    
    StatusLog -.->|"Read by Grid UI"| StatusLog
    AgentLog -.->|"Read by Grid UI"| AgentLog
```

**Sources**: [salt/common/init.sls:209-218](), [salt/common/init.sls:220-226](), [salt/manager/init.sls:139-148](), [salt/manager/init.sls:150-163](), [salt/common/init.sls:256-265]()

### Data Flow Architecture

```mermaid
sequenceDiagram
    participant Cron as "Cron Jobs"
    participant Script as "Monitoring Scripts"
    participant TelegrafModule as "telegraf.py Salt Module"
    participant Socket as "UDP Socket"
    participant TelegrafAgent as "Telegraf Agent"
    participant InfluxDB as "InfluxDB"
    participant Log as "Status Logs"
    
    Cron->>Script: Execute (so-status, so-common-status-check, etc.)
    Script->>Script: Collect metrics/status
    Script->>Log: Write JSON/text output
    
    Note over Script,TelegrafModule: Custom metrics can use Salt module
    Script->>TelegrafModule: salt.call telegraf.send(data)
    TelegrafModule->>Socket: Get mainint IP from pillar/grains
    TelegrafModule->>Socket: sendto(data, (mainip, 8094))
    
    Note over TelegrafAgent: Telegraf listens on UDP 8094
    Socket->>TelegrafAgent: Metrics in line protocol
    TelegrafAgent->>InfluxDB: Store time-series data
    
    Note over Log: Logs polled by Grid UI
    Log->>Log: /opt/so/log/sostatus/status.log
    Log->>Log: /opt/so/log/agents/agentstatus.log
```

**Sources**: [salt/_modules/telegraf.py:1-16](), [salt/common/init.sls:209-218]()

## Telegraf Salt Execution Module

Security Onion provides a custom Salt execution module for transmitting metrics from any node to the local Telegraf agent, which then forwards them to the Manager's InfluxDB instance.

### Module Implementation

The `telegraf.py` module implements a single function `send(data)` that transmits metrics via UDP:

```mermaid
graph LR
    send["telegraf.send(data)"]
    pillar["Salt Pillar Lookup<br/>sensor:mainint or<br/>manager:mainint"]
    grains["Salt Grains Lookup<br/>ip_interfaces[mainint][0]"]
    socket["UDP Socket"]
    
    send --> pillar
    send --> grains
    pillar --> mainip["Main IP Address"]
    grains --> mainip
    mainip --> socket
    socket -->|"sendto(data, (mainip, 8094))"| port8094["UDP Port 8094"]
```

**Key characteristics**:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| Protocol | UDP | Fire-and-forget metrics transmission |
| Port | 8094 | Telegraf UDP input listener |
| Target | `mainip` | Always sends to local node's main interface IP |
| Data Format | UTF-8 encoded string | Typically InfluxDB line protocol |

**Sources**: [salt/_modules/telegraf.py:7-16]()

### Usage Pattern

Scripts or Salt states can use this module to send custom metrics:

```python
# From within a Salt state or execution module
__salt__['telegraf.send']('custom_metric,host=myhost value=42')
```

The module automatically resolves the correct target IP by:
1. Looking up `sensor:mainint` or `manager:mainint` from pillar data
2. Resolving the interface name to an IP address via grains
3. Sending to that IP on port 8094

**Sources**: [salt/_modules/telegraf.py:9-14]()

## Directory Structure and Permissions

Security Onion establishes a consistent directory hierarchy for monitoring-related files across all node types:

### Standard Monitoring Directories

| Directory | Owner:Group | Permissions | Purpose |
|-----------|-------------|-------------|---------|
| `/opt/so/conf/so-status` | 939:939 (socore) | 770 | Configuration files for so-status |
| `/opt/so/log/sostatus` | 0:0 (root) | 755 | Status log outputs |
| `/opt/so/log/agents` | 0:0 (root) | 755 | Agent monitoring logs (Manager only) |
| `/opt/so/conf/agents` | 0:0 (root) | 755 | Agent monitoring configs (Manager only) |

**Sources**: [salt/common/init.sls:50-60](), [salt/common/init.sls:195-206](), [salt/manager/init.sls:28-44]()

### Configuration File Management

The `so-status.conf` file lists all Docker containers that should be monitored:

```mermaid
graph TD
    sostatus_conf["/opt/so/conf/so-status/so-status.conf"]
    file_touch["file.touch state<br/>Creates if missing"]
    append_states["Multiple file.append states<br/>from enabled.sls files"]
    comment_states["file.comment states<br/>from disabled.sls files"]
    
    file_touch -->|"unless: file exists"| sostatus_conf
    append_states -->|"text: container-name<br/>unless: grep -q"| sostatus_conf
    comment_states -->|"regex: ^container-name$"| sostatus_conf
    
    sostatus_conf -->|"Read by"| so_status["/usr/sbin/so-status"]
```

Each service's `enabled.sls` or `sostatus.sls` file appends its container name to this configuration file. For example, Strelka backend:

**Sources**: [salt/common/init.sls:57-60](), [salt/strelka/backend/sostatus.sls:9-13](), [salt/strelka/backend/disabled.sls:16-19]()

## Cron-Based Monitoring Jobs

Security Onion deploys multiple cron jobs across different node types to perform periodic monitoring tasks:

### Universal Monitoring (All Nodes)

```mermaid
graph TB
    subgraph "Every Node"
        cron1["so-status_check_cron<br/>Identifier: so-status_check_cron<br/>Schedule: */1 * * * *"]
        cron2["common_status_check_cron<br/>Identifier: common_status_check<br/>Schedule: */10 * * * *"]
        
        cron1 -->|"Command"| cmd1["/usr/sbin/so-status -j > /opt/so/log/sostatus/status.log 2>&1"]
        cron2 -->|"Command"| cmd2["/usr/sbin/so-common-status-check > /dev/null 2>&1"]
    end
    
    cmd1 --> statuslog["/opt/so/log/sostatus/status.log"]
    statuslog -.->|"Consumed by"| grid["SOC Grid Interface"]
    
    cmd2 --> checks["System Status Checks<br/>- Reboot required?<br/>- Future extensibility"]
```

**`so-status` responsibilities**:
- Checks Docker container health
- Reads `/opt/so/conf/so-status/so-status.conf` for container list
- Outputs JSON status to log file
- Runs every minute to maintain near-real-time status

**`so-common-status-check` responsibilities**:
- Checks if system reboot is required
- Provides extensibility point for future status checks
- Runs every 10 minutes
- Output redirected to `/dev/null` (internal checks only)

**Sources**: [salt/common/init.sls:209-218](), [salt/common/init.sls:221-226]()

### Manager-Specific Monitoring

```mermaid
graph TB
    subgraph "Manager Node Only"
        cron3["so_fleetagent_status<br/>Identifier: so_fleetagent_status<br/>Schedule: */5 * * * *"]
        cron4["so_fleetagent_monitor<br/>Identifier: so_fleetagent_monitor<br/>Schedule: */interval * * * *"]
        
        cron3 -->|"Command"| cmd3["/usr/sbin/so-elasticagent-status > /opt/so/log/agents/agentstatus.log 2>&1"]
        cron4 -->|"Command (with flock)"| cmd4["/bin/flock -n /opt/so/log/agents/agent-monitor.lock /usr/sbin/so-elastic-agent-monitor"]
    end
    
    cmd3 --> agentlog["/opt/so/log/agents/agentstatus.log"]
    agentlog -.->|"Consumed by"| grid["SOC Grid Interface"]
    
    cmd4 --> monitoring["Agent Health Monitoring<br/>- Check critical agents<br/>- Alert on offline agents"]
    
    config["MANAGERMERGED.agent_monitoring<br/>- enabled: true/false<br/>- config.run_interval: minutes<br/>- config.critical_agents: list"] -.->|"Controls"| cron4
```

**`so-elasticagent-status` characteristics**:
- Polls Fleet Server for agent status
- Outputs status for all enrolled Elastic Agents
- Runs every 5 minutes
- Used by Grid interface to display agent health

**`so-elastic-agent-monitor` characteristics**:
- Conditional execution based on `agent_monitoring.enabled` pillar
- Uses `flock` to prevent concurrent runs
- Configurable interval via `agent_monitoring.config.run_interval`
- Checks critical agents defined in `/opt/so/conf/agents/critical-agents.txt`

**Sources**: [salt/manager/init.sls:139-163](), [salt/manager/init.sls:46-55]()

### Hardware RAID Monitoring

For Security Onion hardware appliances with RAID controllers (excluding cloud instances), an additional monitoring job is deployed:

```mermaid
graph TB
    condition{"GLOBALS.so_model<br/>and not in cloud models<br/>(SO2AMI01, SO2AZI01, SO2GCI01)"}
    
    condition -->|"True"| install["Install RAID Tools<br/>- securityonion-raidtools<br/>- securityonion-megactl"]
    
    install --> cron["so-raid-status cron<br/>Identifier: so-raid-status<br/>Schedule: */15 * * * *"]
    
    cron -->|"Command"| cmd["/usr/sbin/so-raid-status > /dev/null 2>&1"]
    
    cmd --> check["RAID Health Checks<br/>- Array status<br/>- Disk failures<br/>- Controller errors"]
```

**Characteristics**:
- Only deployed on physical hardware (not cloud/virtual instances)
- Requires Oracle Enterprise Linux (`GLOBALS.os == 'OEL'`)
- Runs every 15 minutes
- Silent operation (output to `/dev/null`)
- Alerts likely handled internally by the script

**Sources**: [salt/common/init.sls:244-267]()

### Sensor-Specific Monitoring

```mermaid
graph TB
    sensor_check{"GLOBALS.is_sensor"}
    
    sensor_check -->|"True"| cron["so-sensor-clean cron<br/>Identifier: so-sensor-clean<br/>Schedule: * * * * *"]
    
    cron -->|"Command"| cmd["/usr/sbin/so-sensor-clean"]
    
    cmd --> cleanup["Sensor Cleanup Tasks<br/>- Disk space management<br/>- Old PCAP cleanup<br/>- Log rotation"]
```

**Characteristics**:
- Runs every minute on sensor nodes
- Manages disk space for PCAP and log storage
- Prevents disk exhaustion on high-traffic sensors

**Sources**: [salt/common/init.sls:180-192]()

## Monitoring Script Locations

All monitoring scripts are deployed via Salt states to standard system locations:

### Common Scripts (All Nodes)

Scripts deployed from `salt://common/tools/sbin` and `salt://common/tools/sbin_jinja`:

| Script | Location | Purpose |
|--------|----------|---------|
| `so-status` | `/usr/sbin/so-status` | Container health checking |
| `so-common-status-check` | `/usr/sbin/so-common-status-check` | System status checks |
| `so-sensor-clean` | `/usr/sbin/so-sensor-clean` | Sensor disk cleanup |
| `so-raid-status` | `/usr/sbin/so-raid-status` | RAID health monitoring |

**Sources**: [salt/common/init.sls:125-150](), [salt/common/init.sls:174-178]()

### Manager-Specific Scripts

Scripts deployed from `salt://manager/tools/sbin` and `salt://manager/tools/sbin_jinja`:

| Script | Location | Purpose |
|--------|----------|---------|
| `so-elasticagent-status` | `/usr/sbin/so-elasticagent-status` | Fleet agent status reporting |
| `so-elastic-agent-monitor` | `/usr/sbin/so-elastic-agent-monitor` | Critical agent monitoring |

**Sources**: [salt/manager/init.sls:91-110]()

### File Permissions and Ownership

All monitoring scripts are deployed with consistent permissions:

| Attribute | Value |
|-----------|-------|
| Owner | 939 (socore) or root (depending on script) |
| Group | 939 (socore) or root |
| Mode | 755 (executable) |
| Template | Jinja (for scripts in `sbin_jinja` directories) |

**Sources**: [salt/common/init.sls:126-146](), [salt/manager/init.sls:92-110]()

## Critical Agent Monitoring Configuration

The Manager node supports monitoring of critical Elastic Agents with automatic alerting when they go offline:

```mermaid
graph TB
    pillar["MANAGERMERGED.agent_monitoring<br/>config.critical_agents: list"]
    
    condition{"critical_agents list<br/>has entries?"}
    
    pillar --> condition
    
    condition -->|"Yes"| create["file.managed state<br/>Create /opt/so/conf/agents/critical-agents.txt"]
    condition -->|"No"| remove["file.absent state<br/>Remove critical-agents.txt"]
    
    create -->|"Contents"| file["/opt/so/conf/agents/critical-agents.txt<br/>One pattern per line"]
    
    file -->|"Read by"| monitor["/usr/sbin/so-elastic-agent-monitor"]
    
    monitor -->|"Match against"| agents["Enrolled Fleet Agents"]
    
    agents -->|"Alert if offline"| alerting["Alerting Mechanism<br/>(email, webhook, etc.)"]
```

**Configuration example**:

```yaml
agent_monitoring:
  enabled: true
  config:
    run_interval: 5  # minutes
    critical_agents:
      - "dc-01"
      - "mail-server-*"
      - "dmz-fw*"
```

The patterns support wildcards for matching multiple agent hostnames. Each pattern is written to a separate line in the configuration file.

**Sources**: [salt/manager/init.sls:46-55]()

## Integration with so-status System

The monitoring infrastructure tightly integrates with the `so-status` system that provides container health information to the Grid interface:

```mermaid
graph TB
    subgraph "Service Deployment (Example: Strelka)"
        enabled_sls["strelka/backend/enabled.sls"]
        disabled_sls["strelka/backend/disabled.sls"]
        sostatus_sls["strelka/backend/sostatus.sls"]
    end
    
    subgraph "so-status.conf Management"
        sostatus_conf["/opt/so/conf/so-status/so-status.conf"]
        
        sostatus_sls -->|"file.append<br/>text: so-strelka-backend<br/>unless: grep -q"| sostatus_conf
        disabled_sls -->|"file.comment<br/>regex: ^so-strelka-backend$"| sostatus_conf
    end
    
    subgraph "Monitoring Execution"
        cron["Cron: */1 * * * *"]
        sostatus_script["/usr/sbin/so-status"]
        
        cron --> sostatus_script
        sostatus_conf -->|"Read container list"| sostatus_script
    end
    
    subgraph "Docker Interaction"
        docker["docker ps<br/>docker inspect"]
        sostatus_script -->|"Query"| docker
    end
    
    subgraph "Output"
        statuslog["/opt/so/log/sostatus/status.log"]
        sostatus_script -->|"Write JSON"| statuslog
        statuslog -->|"Read by"| grid["SOC Grid Interface"]
    end
```

**Process flow**:

1. When a service is enabled, its `sostatus.sls` or `enabled.sls` appends the container name to `so-status.conf`
2. When a service is disabled, its `disabled.sls` comments out the container name
3. The `so-status` cron job reads this configuration every minute
4. For each listed container, it queries Docker for status
5. Results are written as JSON to `/opt/so/log/sostatus/status.log`
6. The Grid interface reads this log file to display service health

**Sources**: [salt/strelka/backend/sostatus.sls:9-13](), [salt/strelka/backend/disabled.sls:16-19](), [salt/common/init.sls:209-218]()

## Cleanup and Migration States

The common states include cleanup logic for deprecated monitoring components:

```mermaid
graph LR
    version_check{"Version < 2.4.50"}
    
    version_check -->|"Non-manager nodes"| remove_soup["file.absent<br/>/usr/sbin/soup"]
    version_check -->|"Non-manager nodes"| remove_firewall["file.absent<br/>/usr/sbin/so-firewall"]
    
    version_check -->|"Heavy nodes"| remove_pcap1["file.absent<br/>/usr/sbin/so-pcap-import"]
    version_check -->|"Heavy nodes"| remove_pcap2["file.absent<br/>/usr/sbin/so-import-pcap"]
    
    cleanup_cron["cron.absent<br/>post_setup_cron<br/>PATH=$PATH:/usr/sbin salt-call state.highstate"] --> all_nodes["All Nodes"]
```

**Migration logic**:
- Prior to version 2.4.50, `soup` and `so-firewall` were distributed to all nodes
- Now these scripts only exist on Manager nodes
- Heavy nodes never receive PCAP import scripts
- Post-setup Salt highstate cron job is removed after initial deployment

**Sources**: [salt/common/init.sls:162-172](), [salt/common/init.sls:152-160](), [salt/common/init.sls:228-231]()

## Relationship to Telegraf Container

While this document describes the monitoring infrastructure that Telegraf supports, the actual Telegraf container configuration and deployment are managed separately through Salt states specific to the Telegraf service. The components described here (cron jobs, monitoring scripts, the `telegraf.py` module) provide the data collection layer that feeds metrics into Telegraf.

The key integration point is UDP port 8094, where the local Telegraf agent listens for incoming metrics in InfluxDB line protocol format. The `telegraf.py` Salt module provides a convenient interface for any script or Salt state to send custom metrics to this endpoint.

**Sources**: [salt/_modules/telegraf.py:11]()

---

# Page: System Health and Status

# System Health and Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/top.sls](pillar/top.sls)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json](salt/elasticfleet/files/integrations/grid-nodes_general/elastic-agent-monitor.json)
- [salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list](salt/elasticfleet/tools/sbin/so-elastic-fleet-package-list)
- [salt/elasticsearch/config.map.jinja](salt/elasticsearch/config.map.jinja)
- [salt/elasticsearch/defaults.yaml](salt/elasticsearch/defaults.yaml)
- [salt/elasticsearch/enabled.sls](salt/elasticsearch/enabled.sls)
- [salt/elasticsearch/files/ingest/elasticagent.monitor](salt/elasticsearch/files/ingest/elasticagent.monitor)
- [salt/elasticsearch/soc_elasticsearch.yaml](salt/elasticsearch/soc_elasticsearch.yaml)
- [salt/elasticsearch/template.map.jinja](salt/elasticsearch/template.map.jinja)
- [salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json](salt/elasticsearch/templates/component/elastic-agent/so-elastic-agent-monitor.json)
- [salt/logstash/enabled.sls](salt/logstash/enabled.sls)
- [salt/logstash/map.jinja](salt/logstash/map.jinja)
- [salt/manager/defaults.yaml](salt/manager/defaults.yaml)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/manager/managed_soc_annotations.sls](salt/manager/managed_soc_annotations.sls)
- [salt/manager/map.jinja](salt/manager/map.jinja)
- [salt/manager/soc_manager.yaml](salt/manager/soc_manager.yaml)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/manager/tools/sbin_jinja/so-elastic-agent-monitor](salt/manager/tools/sbin_jinja/so-elastic-agent-monitor)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



Security Onion includes a comprehensive system health and status monitoring infrastructure built around the `so-status` tool, cron-based health checks, agent monitoring, and RAID status monitoring. This page documents how these systems work together to provide real-time visibility into the operational health of Security Onion nodes.

## System Health and Status Overview

Security Onion implements several layers of health monitoring:

1. **so-status System** - Central status reporting tool that queries service states
2. **Cron-based Health Checks** - Scheduled tasks that periodically check system health
3. **Agent Monitoring** - Tracks Elastic Agent health and connectivity across the grid
4. **RAID Status Monitoring** - Monitors hardware RAID controllers on appliances
5. **Troubleshooting Utilities** - Tools for diagnosing and resolving issues

### System Health Architecture

```mermaid
graph TD
    A["System Health & Status"] --> B["so-status System"]
    A --> C["Cron-based Checks"]
    A --> D["Agent Monitoring"]
    A --> E["RAID Monitoring"]
    
    B --> F["/usr/sbin/so-status"]
    F --> G["/opt/so/conf/so-status/so-status.conf"]
    F --> H["/opt/so/log/sostatus/status.log"]
    
    C --> I["so-status_check_cron\n(every minute)"]
    C --> J["common_status_check_cron\n(every 10 minutes)"]
    C --> K["Component-specific Crons"]
    
    D --> L["so_fleetagent_status\n(every 5 minutes)"]
    D --> M["so_fleetagent_monitor\n(configurable)"]
    M --> N["/usr/sbin/so-elastic-agent-monitor"]
    
    E --> O["so-raid-status\n(every 15 minutes)"]
    O --> P["/usr/sbin/so-raid-status"]
```

Sources: [salt/common/init.sls:50-265](), [salt/manager/init.sls:139-160]()

## The so-status System

The `so-status` system is the central status reporting mechanism in Security Onion. It provides a unified interface for querying the operational state of services and containers running on a node.

### so-status Script

The `so-status` script is installed at `/usr/sbin/so-status` and provides various output formats for status information:

```bash
# View status in human-readable format
so-status

# Output status in JSON format
so-status -j

# View help
so-status -h
```

The script is deployed via Salt state and made executable:

```yaml
so-status_script:
  file.managed:
    - name: /usr/sbin/so-status
    - source: salt://common/tools/sbin/so-status
    - mode: 755
```

Sources: [salt/common/init.sls:174-178]()

### Status Configuration File

Services register themselves for status monitoring in `/opt/so/conf/so-status/so-status.conf`. This configuration file is created during system setup:

```yaml
sostatusconf:
  file.directory:
    - name: /opt/so/conf/so-status
    - user: 939
    - group: 939
    - dir_mode: 770

so-status.conf:
  file.touch:
    - name: /opt/so/conf/so-status/so-status.conf
    - unless: ls /opt/so/conf/so-status/so-status.conf
```

Each service adds its name to this file when enabled. For example, the Zeek service registration:

```yaml
append_so-zeek_so-status.conf:
  file.append:
    - name: /opt/so/conf/so-status/so-status.conf
    - text: so-zeek
    - unless: grep -q so-zeek /opt/so/conf/so-status/so-status.conf
```

When a service is disabled, its entry is commented out rather than removed:

```yaml
so-zeek_so-status.disabled:
  file.comment:
    - name: /opt/so/conf/so-status/so-status.conf
    - regex: ^so-zeek$
```

Sources: [salt/common/init.sls:50-60](), [salt/zeek/sostatus.sls:1-21](), [salt/zeek/disabled.sls:16-19]()

### Status Log Directory and File

The status system maintains logs in a dedicated directory:

```yaml
sostatusdir:
  file.directory:
    - name: /opt/so/log/sostatus
    - user: 0
    - group: 0
    - makedirs: True

sostatus_log:
  file.managed:
    - name: /opt/so/log/sostatus/status.log
    - mode: 644
    - replace: False
```

The main status log at `/opt/so/log/sostatus/status.log` contains JSON-formatted status output that is consumed by the SOC web interface and Telegraf for metrics reporting.

Sources: [salt/common/init.sls:195-206]()

### so-status Architecture

```mermaid
graph TD
    A["/usr/sbin/so-status"] --> B["Read /opt/so/conf/so-status/so-status.conf"]
    B --> C["Query Docker containers"]
    C --> D["Generate status output"]
    D --> E["JSON format (-j)"]
    D --> F["Human-readable format"]
    
    E --> G["/opt/so/log/sostatus/status.log"]
    G --> H["SOC Grid UI"]
    G --> I["Telegraf metrics"]
    
    J["Service States\n(enabled.sls/disabled.sls)"] --> B
    
    K["so-zeek"]
    L["so-elasticsearch"]
    M["so-suricata"]
    N["so-logstash"]
    
    K --> J
    L --> J
    M --> J
    N --> J
```

Sources: [salt/common/init.sls:174-178](), [salt/common/init.sls:50-60](), [salt/common/init.sls:195-206]()

## Cron-based Health Checks

Security Onion uses several cron jobs to perform periodic health checks and status monitoring. These cron jobs are configured during system setup and run at regular intervals.

### so-status Check Cron

The primary status check cron job runs every minute to collect current status information:

```yaml
so-status_check_cron:
  cron.present:
    - name: '/usr/sbin/so-status -j > /opt/so/log/sostatus/status.log 2>&1'
    - identifier: so-status_check_cron
    - user: root
    - minute: '*/1'
    - hour: '*'
    - daymonth: '*'
    - month: '*'
    - dayweek: '*'
```

This cron job:
- Executes `/usr/sbin/so-status -j` to generate JSON status output
- Writes the output to `/opt/so/log/sostatus/status.log`
- Runs every minute to provide near real-time status updates
- Enables the SOC Grid interface to display current node status

Sources: [salt/common/init.sls:209-218]()

### Common Status Check Cron

A secondary health check cron runs every 10 minutes to perform system-level checks:

```yaml
common_status_check_cron:
  cron.present:
    - name: '/usr/sbin/so-common-status-check > /dev/null 2>&1'
    - identifier: common_status_check
    - user: root
    - minute: '*/10'
```

This script (`so-common-status-check`) performs checks such as:
- Determining if the system needs a restart
- Checking for kernel updates
- Verifying system resource availability

Sources: [salt/common/init.sls:221-226]()

### Cron Job Cleanup

Security Onion also manages the removal of obsolete cron jobs. For example, the post-setup cron that was used during installation is removed:

```yaml
remove_post_setup_cron:
  cron.absent:
    - name: 'PATH=$PATH:/usr/sbin salt-call state.highstate'
    - identifier: post_setup_cron
```

Sources: [salt/common/init.sls:228-231]()

### Sensor-specific Health Checks

On sensor nodes, additional health monitoring is performed:

```yaml
so-sensor-clean:
  cron.present:
    - name: /usr/sbin/so-sensor-clean
    - identifier: so-sensor-clean
    - user: root
    - minute: '*'
```

This cron job runs continuously to perform sensor cleanup operations, ensuring optimal performance of network monitoring tools.

Sources: [salt/common/init.sls:182-192]()

## Agent Monitoring

Security Onion includes dedicated monitoring for Elastic Agents deployed across the grid. This monitoring tracks agent health, connectivity, and generates alerts for offline or unhealthy agents.

### Elastic Agent Status Collection

The `so-elasticagent-status` script collects current agent status information:

```yaml
so_fleetagent_status:
  cron.present:
    - name: /usr/sbin/so-elasticagent-status > /opt/so/log/agents/agentstatus.log 2>&1
    - identifier: so_fleetagent_status
    - user: root
    - minute: '*/5'
    - hour: '*'
    - daymonth: '*'
    - month: '*'
    - dayweek: '*'
```

This cron job:
- Runs every 5 minutes
- Queries Fleet Server for agent status
- Writes status information to `/opt/so/log/agents/agentstatus.log`
- Provides data for Telegraf metrics and agent monitoring

The agent status log is parsed by other scripts to determine agent counts. For example, in `salt/common/tools/sbin/so-common`:

```bash
get_agent_count() {
	if [ -f /opt/so/log/agents/agentstatus.log ]; then
		AGENTCOUNT=$(cat /opt/so/log/agents/agentstatus.log | grep -wF active | awk '{print $2}' | sed 's/,//')
		[[ -z "$AGENTCOUNT" ]] && AGENTCOUNT="0"
	else
		AGENTCOUNT=0
	fi
}
```

Sources: [salt/manager/init.sls:139-148](), [salt/common/tools/sbin/so-common:321-328]()

### Elastic Agent Monitor

The `so-elastic-agent-monitor` script performs active monitoring and alerting for agent health:

```yaml
so_fleetagent_monitor:
{% if MANAGERMERGED.agent_monitoring.enabled %}
  cron.present:
{% else %}
  cron.absent:
{% endif %}
  - name: /bin/flock -n /opt/so/log/agents/agent-monitor.lock /usr/sbin/so-elastic-agent-monitor
  - identifier: so_fleetagent_monitor
  - user: root
  - minute: '*/{{ MANAGERMERGED.agent_monitoring.config.interval }}'
```

Key features of the agent monitor:
- Uses `flock` to prevent concurrent executions
- Configurable monitoring interval (default configuration in pillar)
- Can be enabled/disabled via Salt pillar
- Generates alerts for offline agents

Sources: [salt/manager/init.sls:150-160]()

### Agent Monitoring Configuration

Agent monitoring behavior is configured through Salt pillars in `salt/manager/soc_manager.yaml` and `salt/manager/defaults.yaml`:

| Configuration Option | Description |
|---------------------|-------------|
| `agent_monitoring.enabled` | Enable or disable agent monitoring |
| `agent_monitoring.config.interval` | Monitoring interval in minutes |
| `agent_monitoring.config.offline_threshold` | Hours before agent considered offline |
| `agent_monitoring.config.page_size` | Number of agents per API query page |
| `agent_monitoring.config.critical_agents` | Patterns for critical agents requiring special handling |

The configuration structure:

```yaml
agent_monitoring:
  enabled: True
  config:
    interval: 30
    offline_threshold: 2
    page_size: 100
    critical_agents: []
    custom_kquery: ''
    realert_threshold: 0
```

Sources: [salt/manager/defaults.yaml:1-29](), [salt/manager/soc_manager.yaml:1-52]()

### Critical Agent Patterns

Administrators can configure patterns to identify critical agents that require special monitoring:

```yaml
{% if MANAGERMERGED.agent_monitoring.config.critical_agents | length > 0 %}
critical_agents_patterns:
  file.managed:
    - name: /opt/so/conf/agents/critical-agents.txt
    - contents: {{ MANAGERMERGED.agent_monitoring.config.critical_agents }}
{% else %}
remove_critical_agents_config:
  file.absent:
    - name: /opt/so/conf/agents/critical-agents.txt
{% endif %}
```

When critical agents are defined, the configuration is written to `/opt/so/conf/agents/critical-agents.txt` for the monitoring script to use.

Sources: [salt/manager/init.sls:46-55]()

### Agent Monitoring Architecture

```mermaid
graph TD
    A["Elastic Agents on Grid"] --> B["Fleet Server"]
    
    C["so_fleetagent_status\n(every 5 minutes)"] --> D["/usr/sbin/so-elasticagent-status"]
    D --> B
    D --> E["/opt/so/log/agents/agentstatus.log"]
    
    F["so_fleetagent_monitor\n(configurable interval)"] --> G["/usr/sbin/so-elastic-agent-monitor"]
    G --> B
    G --> H["/opt/so/conf/agents/critical-agents.txt"]
    G --> I["Alert Generation"]
    
    E --> J["Telegraf Metrics"]
    E --> K["so-common functions"]
    
    L["Agent Monitoring Config\nmanager.agent_monitoring"] --> F
    L --> H
```

Sources: [salt/manager/init.sls:139-160](), [salt/manager/init.sls:46-55](), [salt/manager/tools/sbin_jinja/so-elastic-agent-monitor:1-11325]()

## RAID Status Monitoring

Security Onion appliances with hardware RAID controllers include dedicated monitoring for RAID health. This monitoring is only enabled on physical appliances with supported RAID hardware.

### RAID Tools Installation

On supported appliances (excluding cloud instances), RAID management tools are installed:

```yaml
{% if GLOBALS.so_model and GLOBALS.so_model not in ['SO2AMI01', 'SO2AZI01', 'SO2GCI01'] %}
  {% if GLOBALS.os == 'OEL' %}     
# Install Raid tools
raidpkgs:
  pkg.installed:
    - skip_suggestions: True
    - pkgs:
      - securityonion-raidtools
      - securityonion-megactl
  {% endif %}
```

These packages provide:
- `securityonion-raidtools` - General RAID management utilities
- `securityonion-megactl` - MegaRAID controller management tools

Sources: [salt/common/init.sls:244-253]()

### RAID Status Cron Job

The RAID status check runs every 15 minutes to monitor controller health:

```yaml
so-raid-status:
  cron.present:
    - name: '/usr/sbin/so-raid-status > /dev/null 2>&1'
    - identifier: so-raid-status
    - user: root
    - minute: '*/15'
    - hour: '*'
    - daymonth: '*'
    - month: '*'
    - dayweek: '*'
```

The `so-raid-status` script:
- Queries hardware RAID controllers for status
- Detects degraded arrays or failed drives
- Generates alerts for RAID issues
- Integrates with Telegraf for metrics collection

Sources: [salt/common/init.sls:256-265]()

### RAID Monitoring Scope

RAID monitoring is conditionally applied based on the system model:

| Condition | Description |
|-----------|-------------|
| Physical Appliances | RAID monitoring enabled for on-premises hardware |
| Cloud Instances | RAID monitoring disabled (SO2AMI01, SO2AZI01, SO2GCI01) |
| Oracle Linux | RAID tools only installed on OEL-based systems |

The `GLOBALS.so_model` grain identifies the appliance type, and monitoring is only configured when appropriate RAID hardware is present.

Sources: [salt/common/init.sls:244-267]()

## Salt-relay Communication for Health Status

The `salt-relay.sh` script enables the SOC web UI to execute health check commands through Salt.

```mermaid
graph TD
    A["SOC Web UI"] --> B["Create Command Request\n(/opt/so/conf/soc/queue/{id})"]
    B --> C["salt-relay.sh\n(polls queue directory)"]
    
    C --> D{"Process Command"}
    
    D -->|"list-minions"| E["so-minion -o=list"]
    D -->|"manage-minion"| F["so-minion operations"]
    D -->|"manage-salt"| G["Salt state commands"]
    D -->|"Other commands"| H["Various operations"]
    
    E --> I["Write Response\n(/opt/so/conf/soc/queue/{id}.response)"]
    F --> I
    G --> I
    H --> I
    
    I --> J["SOC Web UI reads response"]
```

### Salt-relay Setup

The salt-relay script runs as a cron job:

```yaml
salt-relay:
  cron.present:
    - name: '/opt/so/saltstack/default/salt/soc/files/bin/salt-relay.sh &'
    - identifier: salt-relay
```

### Command Processing

The salt-relay processes various command types:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `list-minions` | List all Salt minions | `so-minion -o=list` |
| `manage-minion` | Manage minion operations | `so-minion` with parameters |
| `manage-user` | Manage user accounts | `so-user` operations |
| `manage-client` | Manage client accounts | `so-client` operations |
| `manage-salt` | Execute Salt commands | `salt --async` commands |
| `send-file` | Send files between nodes | File transfer with encryption |
| `import-file` | Import files for processing | Handles PCAP/EVTX imports |

Sources: [salt/soc/files/bin/salt-relay.sh:1-417](), [salt/soc/enabled.sls:95-99]()

## Conclusion

The health check system in Security Onion provides comprehensive monitoring of system components, services, and logs. By combining metrics collection, log analysis, service status tracking, and component-specific checks, Security Onion delivers real-time visibility into the health and performance of the system, helping administrators identify and resolve issues before they impact operations.