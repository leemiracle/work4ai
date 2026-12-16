<!-- source: DeepWiki mcp.deepwiki.com · repo yeti-platform/yeti · page 5 Threat Intelligence Integration · fetched 2026-11-19 -->

# Threat Intelligence Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/analytics/public/circl_passive_ssl.py](plugins/analytics/public/circl_passive_ssl.py)
- [plugins/analytics/public/circl_pdns.py](plugins/analytics/public/circl_pdns.py)
- [plugins/analytics/public/macaddress_io.py](plugins/analytics/public/macaddress_io.py)
- [plugins/analytics/public/malshare.py](plugins/analytics/public/malshare.py)
- [plugins/analytics/public/passive_total.py](plugins/analytics/public/passive_total.py)
- [plugins/analytics/public/shodan_api.py](plugins/analytics/public/shodan_api.py)
- [plugins/analytics/public/virustotal_api.py](plugins/analytics/public/virustotal_api.py)
- [plugins/feeds/public/feodo_tracker_ip_blocklist.py](plugins/feeds/public/feodo_tracker_ip_blocklist.py)
- [plugins/feeds/public/futex_re.py](plugins/feeds/public/futex_re.py)
- [plugins/feeds/public/hybrid_analysis.py](plugins/feeds/public/hybrid_analysis.py)
- [plugins/feeds/public/misp.py](plugins/feeds/public/misp.py)
- [plugins/feeds/public/openphish.py](plugins/feeds/public/openphish.py)
- [plugins/feeds/public/phishtank.py](plugins/feeds/public/phishtank.py)
- [plugins/feeds/public/sslblacklist_fingerprints.py](plugins/feeds/public/sslblacklist_fingerprints.py)
- [plugins/feeds/public/sslblacklist_ip.py](plugins/feeds/public/sslblacklist_ip.py)
- [plugins/feeds/public/urlhaus.py](plugins/feeds/public/urlhaus.py)
- [plugins/feeds/public/vxvault_url.py](plugins/feeds/public/vxvault_url.py)

</details>



## Overview

The Threat Intelligence Integration system in YETI (Your Everyday Threat Intelligence) enables the ingestion, processing, and leveraging of data from external threat intelligence sources. This system forms a core component of YETI's functionality, allowing users to centralize and analyze threat intelligence from diverse sources in a unified platform.

This page documents the architecture, components, and functionality of YETI's threat intelligence integration system. For information about Task Management, see [Task Management System](#4).

Sources: plugins/feeds/public/misp.py, plugins/analytics/public/virustotal_api.py

## Architecture

YETI's threat intelligence integration is built around two primary mechanisms:

1. **Feed Tasks**: Scheduled tasks that automatically fetch data from external sources at regular intervals, process it, and store it in the YETI database.
2. **Analytics Tasks**: On-demand tasks that enrich existing observables by querying external APIs for additional context and information.

### Diagram: Threat Intelligence Integration Architecture

```mermaid
graph TD
    subgraph "YETI Platform"
        API["YETI API"]
        TM["Task Manager"]
        DB["ArangoDB Database"]
        
        API -->|"Schedule Tasks"| TM
        TM -->|"Execute"| FT["Feed Tasks"]
        TM -->|"Execute"| AT["Analytics Tasks"]
        
        FT -->|"Create/Update"| DB
        AT -->|"Enrich"| DB
    end
    
    subgraph "External Feed Sources"
        MISP["MISP"]
        URLhaus["URLhaus"]
        HAnal["Hybrid Analysis"]
        Feodo["Feodo Tracker"]
        PhishT["PhishTank"]
        VXVault["VX Vault"]
        OpenP["OpenPhish"]
        SSLBL["SSL Blacklist"]
        Futex["Futex Tracker"]
    end
    
    subgraph "External API Services"
        VT["VirusTotal API"]
        Shodan["Shodan API"]
        CIRCL["CIRCL Passive SSL/DNS"]
        PT["PassiveTotal"]
        MS["MalShare"]
        MacAddr["MacAddress.io"]
    end
    
    FT -->|"Fetch Data"| MISP
    FT -->|"Fetch Data"| URLhaus
    FT -->|"Fetch Data"| HAnal
    FT -->|"Fetch Data"| Feodo
    FT -->|"Fetch Data"| PhishT
    FT -->|"Fetch Data"| VXVault
    FT -->|"Fetch Data"| OpenP
    FT -->|"Fetch Data"| SSLBL
    FT -->|"Fetch Data"| Futex
    
    AT -->|"Query"| VT
    AT -->|"Query"| Shodan
    AT -->|"Query"| CIRCL
    AT -->|"Query"| PT
    AT -->|"Query"| MS
    AT -->|"Query"| MacAddr
```

Sources: plugins/feeds/public/misp.py, plugins/feeds/public/urlhaus.py, plugins/feeds/public/hybrid_analysis.py, plugins/feeds/public/feodo_tracker_ip_blocklist.py, plugins/analytics/public/virustotal_api.py, plugins/analytics/public/shodan_api.py

### Task Type Hierarchy

```mermaid
classDiagram
    class YetiTask {
        +name: str
        +description: str
        +group: str
    }
    
    class FeedTask {
        +frequency: timedelta
        +run()
        +analyze(item)
        +_filter_observables_by_time()
    }
    
    class OneShotTask {
        +acts_on: list[ObservableType]
        +each(observable)
    }
    
    class AnalyticsTask {
        +acts_on: list[ObservableType]
        +each(observable)
    }
    
    YetiTask <|-- FeedTask
    YetiTask <|-- OneShotTask
    YetiTask <|-- AnalyticsTask
```

Sources: plugins/feeds/public/misp.py, plugins/analytics/public/virustotal_api.py

## Feed System

The Feed System is responsible for ingesting data from external threat intelligence sources. Each feed is implemented as a `FeedTask` subclass with the following key characteristics:

- **Frequency**: How often the feed is scheduled to run
- **Source**: The URL or endpoint from which data is retrieved
- **Processing Logic**: How the raw data is transformed into YETI observables

### Data Flow for Feed Tasks

```mermaid
sequenceDiagram
    participant TM as "Task Manager"
    participant FT as "Feed Task"
    participant ES as "External Source"
    participant DB as "YETI Database"
    
    TM->>FT: Schedule task (based on frequency)
    activate FT
    FT->>ES: Make HTTP request
    ES-->>FT: Return raw data (CSV, JSON, etc.)
    FT->>FT: Parse and filter data
    loop For each item
        FT->>FT: analyze(item)
        FT->>DB: Create/update observables
        FT->>DB: Add context information
        FT->>DB: Create relationships
        FT->>DB: Apply tags
    end
    deactivate FT
```

Sources: plugins/feeds/public/urlhaus.py, plugins/feeds/public/hybrid_analysis.py

### Common Feed Tasks

| Feed Name | Source | Description | Update Frequency |
|-----------|--------|-------------|------------------|
| MispFeed | MISP instances | Parses events from MISP instances | 1 hour |
| UrlHaus | URLhaus | Shares malicious URLs used for malware distribution | 20 minutes |
| HybridAnalysis | Hybrid Analysis | Free malware analysis service | 1 hour |
| FeodoTrackerIPBlockList | Feodo Tracker | C2 servers for Feodo/Emotet | 24 hours |
| PhishTank | PhishTank | Collaborative phishing site database | 1 hour |
| VXVaultUrl | VX Vault | Community malware URL list | 1 hour |
| OpenPhish | OpenPhish | Community phishing URL feed | 1 hour |
| SSLBlackListIP | SSL Blacklist | Potentially malicious IPs using SSL | 1 hour |
| FutexTracker | Futex Tracker | Tracker for malicious URLs | 1 hour |

Sources: plugins/feeds/public/misp.py, plugins/feeds/public/urlhaus.py, plugins/feeds/public/hybrid_analysis.py, plugins/feeds/public/feodo_tracker_ip_blocklist.py, plugins/feeds/public/phishtank.py, plugins/feeds/public/vxvault_url.py, plugins/feeds/public/openphish.py, plugins/feeds/public/sslblacklist_ip.py, plugins/feeds/public/futex_re.py

## Analytics System

The Analytics System enriches existing observables with additional information from external API services. Each analytics task is implemented as either an `OneShotTask` or `AnalyticsTask` subclass with the following characteristics:

- **Acts On**: Types of observables the task can process (e.g., IP addresses, domains, file hashes)
- **API Integration**: The external service queried for enrichment
- **Processing Logic**: How the API response is processed and linked to observables

### Data Flow for Analytics Tasks

```mermaid
sequenceDiagram
    participant User as "User/API"
    participant TM as "Task Manager"
    participant AT as "Analytics Task"
    participant API as "External API"
    participant DB as "YETI Database"
    
    User->>TM: Trigger analytics task
    activate TM
    TM->>DB: Fetch targeted observables
    DB-->>TM: Return observables
    
    loop For each observable
        TM->>AT: each(observable)
        activate AT
        AT->>API: Query API with observable value
        API-->>AT: Return enrichment data
        AT->>DB: Update observable with context
        AT->>DB: Create related observables
        AT->>DB: Create relationships
        AT->>DB: Apply tags
        deactivate AT
    end
    deactivate TM
```

Sources: plugins/analytics/public/virustotal_api.py, plugins/analytics/public/shodan_api.py

### Common Analytics Tasks

| Task Name | Acts On | API | Description |
|-----------|---------|-----|-------------|
| VTFileReport | SHA256, MD5, SHA1 | VirusTotal | File hash reports from VirusTotal |
| VTDomainReport | Hostname | VirusTotal | Domain information from VirusTotal |
| VTIPResolution | IPv4 | VirusTotal | IP resolution history from VirusTotal |
| ShodanQuery | IPv4 | Shodan | Host information from Shodan |
| CirclPassiveSSLSearchIP | IPv4 | CIRCL | SSL certificates associated with IP |
| PassiveTotalPassiveDNS | Hostname, IPv4 | PassiveTotal | Passive DNS records |
| MalshareQuery | SHA1, SHA256, MD5 | MalShare | Malware information from MalShare |
| MacAddressIo | MAC Address | MacAddress.io | Vendor details for MAC addresses |

Sources: plugins/analytics/public/virustotal_api.py, plugins/analytics/public/shodan_api.py, plugins/analytics/public/circl_passive_ssl.py, plugins/analytics/public/passive_total.py, plugins/analytics/public/malshare.py, plugins/analytics/public/macaddress_io.py

## Key Integration Details

### MISP Integration

The MISP integration allows YETI to ingest events from one or more MISP instances. The integration supports:

- Multiple MISP server configurations
- Filtering by event age
- Galaxy filtering
- Organization mapping

The implementation can be found in [plugins/feeds/public/misp.py](), which defines the `MispFeed` class that handles connection to MISP servers, authentication, and event processing.

Key excerpt from MISP integration:

```python
def get_instances(self):
    instances = {}
    for instance in yeti_config.get("misp", "instances", "").split(","):
        config = {
            "name": yeti_config.get(instance, "name") or instance,
            "galaxy_filter": yeti_config.get(instance, "galaxy_filter"),
            "days": yeti_config.get(instance, "days"),
            "organisations": {},
        }

        config["url"] = yeti_config.get(instance, "url")
        config["key"] = yeti_config.get(instance, "key")
        config["verifycert"] = yeti_config.get(instance, "verifycert")
        instances[instance] = config

    return instances
```

Sources: plugins/feeds/public/misp.py

### VirusTotal Integration

The VirusTotal integration provides extensive capabilities for enriching observables with data from VirusTotal. It defines the base `VirustotalApi` class and multiple task classes for specific use cases:

- File analysis (VTFileReport)
- Domain intelligence (VTDomainReport, VTDomainResolution)
- IP intelligence (VTIPResolution)
- Relationship discovery (VTFileUrlContacted, VTDomainContacted)

Example task workflow from [plugins/analytics/public/virustotal_api.py:287-307]():

```python
class VTFileReport(task.OneShotTask, VirustotalApi):
    _defaults = {
        "group": "Virustotal",
        "name": "VT Hash Report",
        "description": "Perform a Virustotal query to have a report.",
    }

    acts_on: list[ObservableType] = [
        ObservableType.sha256,
        ObservableType.md5,
        ObservableType.sha1,
    ]

    def each(self, observable: Observable):
        endpoint = "/files/%s" % observable.value

        result = VirustotalApi.fetch(endpoint)

        if result:
            VirustotalApi.process_file(observable, result["data"]["attributes"])
```

Sources: plugins/analytics/public/virustotal_api.py

## Configuration

Most threat intelligence integrations require configuration, typically through the YETI configuration system. Below are examples of common configuration sections:

### VirusTotal Configuration

```ini
[vt]
key=YOUR_VIRUSTOTAL_API_KEY
```

### MISP Configuration

```ini
[misp]
instances=instance1,instance2

[instance1]
name=MISP Instance 1
url=https://misp1.example.com
key=YOUR_MISP_API_KEY
verifycert=True
galaxy_filter=misp-galaxy:threat-actor,misp-galaxy:ransomware
days=30

[instance2]
name=MISP Instance 2
url=https://misp2.example.com
key=YOUR_MISP_API_KEY
verifycert=False
```

### Shodan Configuration

```ini
[shodan]
api_key=YOUR_SHODAN_API_KEY
```

Sources: plugins/analytics/public/virustotal_api.py, plugins/feeds/public/misp.py, plugins/analytics/public/shodan_api.py

## Observable Enrichment Process

When an observable is enriched through an analytics task, the following operations typically occur:

1. Context addition: Metadata from the external source is added to the observable's context
2. Tagging: Relevant tags are applied to the observable
3. Relationship creation: Links are established to other observables or entities
4. Derived observable creation: New observables may be created based on the enrichment data

### Example: VirusTotal Domain Processing

```mermaid
graph TD
    subgraph "VTDomainReport Task"
        Fetch["Fetch domain data from VirusTotal"] --> Process["Process domain data"]
        Process --> AddContext["Add context to domain observable"]
        Process --> AddTags["Add tags from VirusTotal"]
        Process --> CreateRelatedObs["Create related observables (IP addresses, other domains)"]
        CreateRelatedObs --> LinkRelated["Link related observables to original domain"]
    end
```

Sources: plugins/analytics/public/virustotal_api.py

## Common Data Formats

Different threat intelligence sources provide data in various formats. YETI's integrations handle parsing these formats:

| Source | Format | Parser |
|--------|--------|--------|
| MISP | JSON API | PyMISP library |
| URLhaus | CSV | pandas |
| Hybrid Analysis | JSON API | Direct JSON parsing |
| Feodo Tracker | CSV | pandas |
| PhishTank | CSV | pandas |
| VX Vault | Plain text | Line splitting |
| OpenPhish | Plain text | Line splitting |
| VirusTotal | JSON API | Direct JSON parsing |
| Shodan | JSON API | shodan library |

Sources: plugins/feeds/public/misp.py, plugins/feeds/public/urlhaus.py, plugins/feeds/public/hybrid_analysis.py, plugins/analytics/public/virustotal_api.py

## Extending Threat Intelligence Integration

For information on creating custom feeds and analytics tasks, see [Creating Custom Feeds](#6.1) and [Creating Custom Analytics](#6.2).

---

