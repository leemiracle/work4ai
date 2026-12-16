<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 7 Network Security Monitoring · fetched 2026-11-19 -->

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

