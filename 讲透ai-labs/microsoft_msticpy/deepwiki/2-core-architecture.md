<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msticpy · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda/conda-reqs-pip.txt](conda/conda-reqs-pip.txt)
- [conda/conda-reqs.txt](conda/conda-reqs.txt)
- [docs/source/api/msticpy.context.tiproviders.cyberint.rst](docs/source/api/msticpy.context.tiproviders.cyberint.rst)
- [docs/source/api/msticpy.context.tiproviders.rst](docs/source/api/msticpy.context.tiproviders.rst)
- [docs/source/api/msticpy.data.drivers.azure_search_driver.rst](docs/source/api/msticpy.data.drivers.azure_search_driver.rst)
- [docs/source/api/msticpy.data.drivers.rst](docs/source/api/msticpy.data.drivers.rst)
- [docs/source/data_acquisition/DataProv-MSSentinel.rst](docs/source/data_acquisition/DataProv-MSSentinel.rst)
- [msticpy/_version.py](msticpy/_version.py)
- [msticpy/context/domain_utils.py](msticpy/context/domain_utils.py)
- [msticpy/context/tiproviders/abuseipdb.py](msticpy/context/tiproviders/abuseipdb.py)
- [msticpy/data/core/query_defns.py](msticpy/data/core/query_defns.py)
- [msticpy/data/drivers/__init__.py](msticpy/data/drivers/__init__.py)
- [msticpy/data/drivers/azure_search_driver.py](msticpy/data/drivers/azure_search_driver.py)
- [msticpy/data/query_defns.py](msticpy/data/query_defns.py)
- [requirements-all.txt](requirements-all.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tools/toollib/import_analyzer.py](tools/toollib/import_analyzer.py)

</details>



This page documents the high-level architecture of MSTICPy, explaining its main components and how they interact. MSTICPy is designed as a modular framework for security analysts to acquire, enrich, analyze, and visualize security data across various sources.

For information about specific data sources, see [Data Acquisition System](#3). For details on how MSTICPy integrates with notebooks, see [Notebook Integration](#2.1).

## System Overview

MSTICPy is designed with a modular architecture to support security investigation workflows. At its core, MSTICPy facilitates data acquisition from multiple security data sources, provides threat intelligence enrichment capabilities, implements an entity-centric data model, and offers visualization components.

```mermaid
graph TD
    subgraph "Core Components"
        Config["Configuration System"]
        DataAcq["Data Acquisition"]
        TI["Threat Intelligence"]
        Entity["Entity System"]
        Viz["Visualization"]
    end

    subgraph "Extended Components"
        PivotFunc["Pivot Functions"]
        IPEnrich["IP Enrichment"]
        DomainEnrich["Domain Enrichment"]
    end

    Config --> DataAcq
    Config --> TI
    DataAcq --> Entity
    TI --> Entity
    Entity --> PivotFunc
    PivotFunc --> IPEnrich
    PivotFunc --> DomainEnrich
    Entity --> Viz
```

Sources: [msticpy/data/drivers/__init__.py:10-46](), [tools/toollib/import_analyzer.py:60-105]()

## Component Architecture

### Configuration System

MSTICPy uses a hierarchical configuration approach through YAML files:

```mermaid
graph TD
    subgraph "Configuration Architecture"
        Config["msticpyconfig.yaml"]
        DefConfig["Default Configuration"]
        CustomConfig["User Custom Configuration"]
        
        Config --> DefConfig
        Config --> CustomConfig
        
        DefConfig --> MPConfig["mpconfig_defaults.yaml"]
        
        CustomConfig --> EnvVar["MSTICPYCONFIG Environment Variable"]
        CustomConfig --> StdLoc["Standard Locations Search"]
        
        MPConfig --> DataConf["Data Provider Settings"]
        MPConfig --> TIConf["TI Provider Settings"]
        MPConfig --> AzConf["Azure Settings"]
        MPConfig --> UserDef["User Defaults"]
        
        PkgConf["pkg_config Module"] --> Get["get_config()"]
        PkgConf --> Set["set_config()"]
        PkgConf --> Refresh["refresh_config()"]
        
        MPConfig --> PkgConf
    end
```

The configuration system controls authentication, data provider settings, and threat intelligence provider connections. This centralized approach allows users to maintain credentials and connection parameters without embedding them in notebooks.

Sources: [msticpy/common/wsconfig.py](), [msticpy/data/core/query_defns.py:1-175]()

### Data Acquisition System

The data acquisition system enables querying data from multiple security sources with a consistent interface:

```mermaid
classDiagram
    class DriverBase {
        <<abstract>>
        +connect(connection_str)
        +query(query, query_source)
        +query_with_results(query)
    }
    
    class QueryProvider {
        -_query_provider: DriverBase
        +connect(connection_str)
        +list_queries()
        +search(terms)
        +exec_query(query)
    }
    
    class DataEnvironment {
        <<enum>>
        MSSentinel
        LogAnalytics
        Kusto
        MDE
        Splunk
        Mordor
        LocalData
        ...
    }
    
    DriverBase <|-- AzureMonitorDriver
    DriverBase <|-- KqlDriver
    DriverBase <|-- SplunkDriver
    DriverBase <|-- MDATPDriver
    DriverBase <|-- MordorDriver
    DriverBase <|-- LocalDataDriver
    
    QueryProvider --> DriverBase : uses
    DataEnvironment --> DriverBase : maps to
```

The architecture uses:

1. **DriverBase**: An abstract class providing a common interface for data access
2. **Specific Drivers**: Implementations for different data sources (Azure Sentinel, Splunk, etc.)
3. **QueryProvider**: A facade that manages drivers and provides a unified query interface
4. **DataEnvironment**: An enumeration that maps environment names to corresponding drivers

The `DataEnvironment` enumeration serves as a registry of supported data sources, with mappings to their respective driver implementations.

Sources: [msticpy/data/drivers/__init__.py:19-44](), [msticpy/data/core/query_defns.py:82-124](), [msticpy/data/drivers/azure_monitor_driver.py](), [msticpy/data/drivers/azure_search_driver.py:1-214]()

### Threat Intelligence System

The threat intelligence system provides context and enrichment for security entities:

```mermaid
graph TD
    subgraph "Threat Intelligence Architecture"
        TILookup["TILookup"] --> TIProvider["TI_PROVIDER_BASE"]
        
        TIProvider --> VT["VirusTotal"]
        TIProvider --> OTX["AlienVault OTX"]
        TIProvider --> XForce["IBM XForce"]
        TIProvider --> GN["GreyNoise"]
        TIProvider --> AzSTI["Azure Sentinel TI"]
        TIProvider --> AbuseIPDB["AbuseIPDB"]
        TIProvider --> Other["Other TI Providers..."]
    end
    
    subgraph "Enrichment Components"
        IPUtils["IP Utilities"] --> GeoIP["GeoIP Lookup"]
        IPUtils --> Whois["IP Whois"]
        IPUtils --> ASN["ASN Lookup"]
        
        DomainUtils["Domain Utilities"] --> DNS["DNS Resolution"]
        DomainUtils --> Screenshot["URL Screenshot"]
        DomainUtils --> Validator["Domain Validator"]
    end
    
    TILookup --> Entity["Entity Classes"]
    IPUtils --> Entity
    DomainUtils --> Entity
```

The system is comprised of:

1. **TILookup**: Central interface for threat intelligence lookups
2. **TI Providers**: Connectors to various threat intelligence sources
3. **Enrichment Utilities**: Components for IP and domain enrichment
4. **Result Severity**: Standardized severity assessments across providers

The modular design allows users to access multiple intelligence sources with a consistent interface.

Sources: [msticpy/context/tiproviders/abuseipdb.py:1-79](), [msticpy/context/domain_utils.py:55-157](), [msticpy/context/domain_utils.py:171-280](), [docs/source/api/msticpy.context.tiproviders.rst:1-35]()

### Entity System

The entity system provides an object-oriented representation of security-related concepts:

```mermaid
classDiagram
    class Entity {
        <<abstract>>
        +id
        +name
        +additional_properties
        +to_dict()
        +from_dict()
    }
    
    class Host {
        +fqdn
        +netbios_name
        +os_family
        +private_ips[]
        +public_ips[]
    }
    
    class Account {
        +upn
        +display_name
        +sid
        +domain
        +service_principal
    }
    
    class Process {
        +process_id
        +command_line
        +image_path
        +parent_process
    }
    
    class IpAddress {
        +address
        +ip_type
        +location
        +asn
    }
    
    class Url {
        +url
        +domain
        +path
    }
    
    Entity <|-- Host
    Entity <|-- Account
    Entity <|-- Process 
    Entity <|-- IpAddress
    Entity <|-- Url
    
    class PivotFunctions {
        +get_pivot_functions(entity)
        +list_pivot_functions()
    }
    
    Entity --> PivotFunctions : uses
```

The entity system:

1. Provides structured representations of security entities (hosts, accounts, IPs, etc.)
2. Enables entity-centric analysis through pivot functions
3. Facilitates integration between data acquisition and enrichment systems
4. Supports conversion between different data formats

Sources: [msticpy/context/domain_utils.py:171-280]()

### Driver Resolution System

MSTICPy implements a flexible resolution system to map data environment names to their corresponding driver implementations:

```mermaid
graph TD
    subgraph "Driver Resolution"
        DataEnv["DataEnvironment Enum"] --> ImportDriver["import_driver()"]
        ImportDriver --> DriverReg["_ENVIRONMENT_DRIVERS"]
        DriverReg --> DriverClass["Driver Class"]
        
        CustomProv["CUSTOM_PROVIDERS"] --> ImportDriver
    end
    
    subgraph "Environment Types"
        Sentinel["MSSentinel"] 
        Kusto["Kusto"]
        MDE["MDE/M365D"]
        Splunk["Splunk"]
        Local["LocalData"]
        Mordor["Mordor"]
    end
    
    Sentinel --> DataEnv
    Kusto --> DataEnv
    MDE --> DataEnv
    Splunk --> DataEnv
    Local --> DataEnv
    Mordor --> DataEnv
```

When a `QueryProvider` is instantiated with a specific data environment, the system:

1. Uses the `import_driver()` function to resolve the environment to a driver class
2. Dynamically imports the appropriate driver module
3. Instantiates the driver class
4. Supports custom providers through a registration mechanism

This design allows for extensibility and decoupling between the provider interface and driver implementations.

Sources: [msticpy/data/drivers/__init__.py:19-87](), [msticpy/data/core/query_defns.py:82-124]()

## Key Integration Points

MSTICPy components work together to provide an integrated analysis experience:

```mermaid
sequenceDiagram
    participant Notebook as "Jupyter Notebook"
    participant Config as "Configuration System"
    participant QP as "QueryProvider"
    participant Driver as "Data Driver"
    participant TI as "TI Lookup"
    participant Entity as "Entity System"
    
    Notebook->>Config: Load configuration
    Notebook->>QP: Create QueryProvider
    QP->>Config: Get connection settings
    QP->>Driver: Instantiate appropriate driver
    Notebook->>QP: Execute query
    QP->>Driver: Pass query to driver
    Driver-->>QP: Return results as DataFrame
    QP-->>Notebook: Return results
    Notebook->>Entity: Create entities from results
    Notebook->>TI: Enrich entities
    TI->>Config: Get TI provider settings
    TI-->>Entity: Add enrichment to entities
    Entity-->>Notebook: Display enriched entities
```

The flow shows how:

1. Configuration provides settings for all components
2. QueryProvider abstracts data source specifics
3. Entity system bridges data acquisition and enrichment
4. Threat intelligence adds context to entities

This integration enables analysts to move from data acquisition to enrichment and analysis with a consistent interface.

Sources: [msticpy/data/drivers/__init__.py:10-46](), [setup.py:30-57]()

## Dependencies and Requirements

MSTICPy is built on a foundation of key Python libraries:

| Component | Core Dependencies |
|-----------|------------------|
| Data Acquisition | azure-monitor-query, azure-kusto-data, splunk-sdk, sumologic-sdk |
| Threat Intelligence | httpx, vt-py, pycef |
| Entity System | pydantic |
| Visualization | bokeh, matplotlib, folium, panel |
| General | pandas, numpy, python-dateutil, pyyaml |

These dependencies are managed through the package's `setup.py` with different extras options for optional components.

Sources: [requirements.txt:1-47](), [setup.py:30-71]()

## Extension Points

MSTICPy provides several extension points for customization:

1. **Custom Data Drivers**: Register custom data source drivers via the `CUSTOM_PROVIDERS` registry
2. **Threat Intelligence Providers**: Create new providers by extending the `TI_PROVIDER_BASE` class
3. **Entity Types**: Define new entity types by extending the base Entity class
4. **Pivot Functions**: Add custom analysis functions for entities

These extension points allow users to adapt MSTICPy to specific environments and use cases.

Sources: [msticpy/data/drivers/__init__.py:47-87](), [msticpy/context/tiproviders/abuseipdb.py:1-79]()

---

