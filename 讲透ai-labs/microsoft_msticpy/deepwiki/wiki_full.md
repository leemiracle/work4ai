# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/notebooksamples.rst](docs/source/notebooksamples.rst)
- [msticpy/nbtools/wsconfig.py](msticpy/nbtools/wsconfig.py)

</details>



## Introduction and Purpose

MSTICPy (Microsoft Threat Intelligence Python) is a comprehensive library designed for InfoSec investigation and hunting in Jupyter Notebooks. It provides security analysts with tools to query data from multiple sources, enrich the data with threat intelligence, analyze security events, and visualize findings through interactive displays.

The library was initially developed to support Jupyter Notebook authoring for Azure Sentinel but has since expanded to support multiple data sources and security analysis workflows independent of the data source.

MSTICPy addresses three central needs for security investigators and hunters:
- Acquiring and enriching data
- Analyzing data
- Visualizing data

For detailed information about specific components, please refer to the relevant pages in this wiki.

Sources: [README.md:8-48]()

## High-Level Architecture

### Core MSTICPy Architecture

```mermaid
graph TD
    Analyst["Security Analyst"] -->|Uses| Notebook["Jupyter Notebook"]
    Notebook -->|Initializes| Init["init_notebook()"]
    
    subgraph "Core MSTICPy Framework"
        Init --> Config["ConfigProvider"]
        Config -->|Loads| ConfigFile["msticpyconfig.yaml"]
        Init --> DataProv["QueryProvider"]
        Init --> TI["TILookup"]
        Init --> Viz["Visualization Tools"]
        Init --> PivotFuncs["EntityPivot"]
        DataProv <-->|Uses| Config
        TI <-->|Uses| Config 
    end
    
    subgraph "Data Sources"
        DataProv -->|Connects to| AzSentinel["Azure Sentinel"]
        DataProv -->|Connects to| Kusto["Azure Data Explorer"]
        DataProv -->|Connects to| MDE["Microsoft Defender"]
        DataProv -->|Connects to| Splunk["Splunk"]
        DataProv -->|Connects to| OData["OData APIs"]
        DataProv -->|Connects to| Mordor["Mordor Data"]
        DataProv -->|Connects to| Local["LocalData"]
    end
    
    subgraph "Analysis & Enrichment"
        TI -->|Enriches| Entities["Entity Classes"]
        DataProv -->|Creates| Entities
        Entities -->|Displayed in| Viz
        Entities -->|Enhanced by| PivotFuncs
    end
```

The diagram shows how security analysts interact with MSTICPy through Jupyter notebooks. The core framework provides configuration management, data acquisition, threat intelligence lookups, visualization tools, and pivot functions. The library connects to multiple data sources and provides analysis and enrichment capabilities centered around security entities.

Sources: [README.md:10-24]()

## Core Components

### Data Acquisition System

MSTICPy's QueryProvider is an extensible query system that connects to multiple data sources including Azure Sentinel, Microsoft Defender, Splunk, and others. It provides a consistent interface for querying different data sources.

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
    
    class KqlDriver {
        +connect(connection_str)
        +query(query)
    }
    
    class SplunkDriver {
        +connect(connection_str)
        +query(query)
    }
    
    class MDATPDriver {
        +connect(connection_str)
        +query(query)
    }
    
    class MordorDriver {
        +connect()
        +query(query)
    }
    
    class QueryStore {
        +data_families: dict
        +import_files(source_path)
        +get_query(query_name)
    }

    QueryProvider --> DriverBase : uses
    DriverBase <|-- KqlDriver : extends
    DriverBase <|-- SplunkDriver : extends
    DriverBase <|-- MDATPDriver : extends
    DriverBase <|-- MordorDriver : extends
    QueryProvider --> QueryStore : uses
```

The diagram shows the driver architecture for data acquisition. The `DriverBase` abstract class defines a common interface for different data source drivers. The `QueryProvider` class acts as a facade, using the appropriate driver and a `QueryStore` to manage and execute queries.

Sources: [README.md:92-102]()

### Threat Intelligence and Enrichment System

The TILookup class enables looking up indicators of compromise (IoCs) across multiple threat intelligence providers. Built-in providers include AlienVault OTX, IBM XForce, VirusTotal, and Azure Sentinel.

```mermaid
graph TD
    subgraph "Threat Intelligence System"
        TILookup["TILookup"] --> TIProvider["TI Provider Base"]
        TIProvider --> VT["VirusTotal"]
        TIProvider --> OTX["AlienVault OTX"]
        TIProvider --> XForce["IBM XForce"]
        TIProvider --> GN["GreyNoise"]
        TIProvider --> AzSTI["Azure Sentinel TI"]
    end
    
    subgraph "IP and Domain Enrichment"
        IPUtils["IP Utilities"] --> GeoIP["GeoIP Lookup"]
        IPUtils --> Whois["IP Whois"]
        DomainUtils["Domain Utilities"] --> DNS["DNS Resolution"]
        DomainUtils --> Validator["Domain Validator"]
        GeoIP --> IPStack["IPStack"]
        GeoIP --> GeoLite["MaxMind GeoLite"]
    end
    
    subgraph "Entity System"
        Entity["Entity Base Class"] --> Host["Host Entity"]
        Entity --> Account["Account Entity"]
        Entity --> Process["Process Entity"]
        Entity --> File["File Entity"]
        Entity --> IpAddress["IP Address Entity"]
        Entity --> Url["URL Entity"]
        Host -.-> PivotFunc["Pivot Functions"]
        IpAddress -.-> PivotFunc
        Url -.-> PivotFunc
    end
    
    TILookup --> Entity : enriches
    IPUtils --> IpAddress : enriches
    DomainUtils --> Url : enriches
```

The diagram illustrates the threat intelligence and enrichment system. The `TILookup` class interfaces with multiple TI providers. IP and domain utilities provide enrichment capabilities. These components integrate with the entity system, which defines various entity types that can be enriched and have pivot functions attached to them.

Sources: [README.md:106-134]()

### Analysis Capabilities

MSTICPy includes several analysis modules to support security investigations:

1. **Anomalous Sequence Detection**: Detects unusual sequences of events in Office, Active Directory, or other log data.
2. **Time Series Analysis**: Identifies unusual patterns in log data, taking into account normal seasonal variations.
3. **Event Clustering**: Summarizes large numbers of events into clusters of different patterns to help identify unique and interesting items.
4. **Base64 Extraction and Decoding**: Extracts and decodes base64-encoded content from logs.
5. **IoC Extraction**: Uses regular expressions to identify indicators of compromise in text or data.

Sources: [README.md:147-162](), [README.md:244-258]()

### Visualization Tools

MSTICPy provides several visualization tools to help analysts understand security data:

```mermaid
graph TD
    subgraph "Visualization Components"
        Timeline["Timeline Visualization"] -->|Displays| Events["Security Events"]
        ProcessTree["Process Tree Visualization"] -->|Shows| Processes["Process Relationships"]
        FoliumMap["Folium Geo-map"] -->|Plots| IPLocations["IP Geolocations"]
        TimeSeriesViz["Time Series Analysis"] -->|Shows| Anomalies["Unusual Activity Patterns"]
    end
    
    subgraph "Notebook Widgets"
        QueryTime["Query Time Selector"] 
        EntityPicker["Entity Selector"]
        AlertBrowser["Alert Browser"]
    end
    
    Events -->|Input to| Timeline
    Processes -->|Input to| ProcessTree
    IPLocations -->|Input to| FoliumMap
```

The diagram shows MSTICPy's visualization components that help analysts interpret security data through timelines, process trees, geo-maps, and time series visualizations. The library also includes Jupyter notebook widgets for common tasks like setting time boundaries and selecting entities.

Sources: [README.md:176-196](), [README.md:284-296]()

## Pivot Functions: Entity-Centric Analysis

A key feature of MSTICPy is the pivot function system, which enables entity-centric analysis. All functions, queries, and lookups that relate to a particular entity type (e.g., Host, IpAddress, URL) are collected together as methods of that entity class. This allows analysts to explore data in an intuitive way, starting from an entity of interest.

```mermaid
graph TD
    subgraph "Entity Classes"
        IpAddress["IpAddress"]
        Host["Host"]
        Account["Account"]
        Url["URL/Domain"]
    end
    
    subgraph "IP Address Pivot Functions"
        IpAddress -->|Method| GeoIP["geo_location()"]
        IpAddress -->|Method| Whois["whois()"]
        IpAddress -->|Method| TILookup["lookup_in_ti()"]
        IpAddress -->|Method| IPConnections["get_logon_data()"]
    end
    
    subgraph "Host Pivot Functions"
        Host -->|Method| HostInfo["get_info()"]
        Host -->|Method| Alerts["get_alerts()"]
        Host -->|Method| Processes["get_process_tree()"]
        Host -->|Method| NetworkActivity["get_network_connections()"]
    end
```

The diagram shows how entity classes (like IpAddress and Host) expose methods that provide specific functionality relevant to that entity type. This enables analysts to explore data in an entity-centric way.

Sources: [README.md:212-221]()

## Configuration System

MSTICPy uses a configuration system based on YAML files to manage settings for data providers, authentication, and other components.

```mermaid
graph TD
    subgraph "Configuration Architecture"
        Config["msticpyconfig.yaml"] --> DefConfig["Default Config"]
        Config --> CustomConfig["User Custom Config"]
        
        DefConfig --> MPConfig["mpconfig_defaults.yaml"]
        
        CustomConfig --> EnvVar["MSTICPYCONFIG Environment Variable"]
        CustomConfig --> StdLoc["Standard Locations Search"]
        
        MPConfig --> DataProviders["Data Providers Settings"]
        MPConfig --> TIProviders["TI Providers Settings"]
        MPConfig --> AzureSettings["Azure Settings"]
        
        PKGConfig["pkg_config Module"] --> Get["get_config()"]
        PKGConfig --> Set["set_config()"]
        
        MPConfigEdit["MpConfigEdit"] --> EditUI["Interactive Config Editor"]
        EditUI --> Config
    end
    
    subgraph "Workspace Configuration"
        WSConfig["WorkspaceConfig"] --> WS_ID["Workspace ID"]
        WSConfig --> Tenant_ID["Tenant ID"]
        
        WSConfig --> AzureMonitorDriver["Azure Monitor Driver"]
    end
    
    MPConfig --> PKGConfig : loads
    Config --> WSConfig : defines
```

The diagram shows MSTICPy's configuration system. The library uses a hierarchical configuration approach with default settings in `mpconfig_defaults.yaml` and user customizations in `msticpyconfig.yaml`. The `pkg_config` module provides functions to access and modify settings, and the `WorkspaceConfig` class manages Azure workspace connections.

Sources: [README.md:52-73](), [msticpy/nbtools/wsconfig.py:1-18]()

## Getting Started with MSTICPy

To use MSTICPy, you first need to install it:

```
pip install msticpy            # Core installation
pip install msticpy[azsentinel] # With Azure Sentinel support
```

MSTICPy requires Python 3.8 or later and is OS-independent. The library provides extensive documentation and sample notebooks to help you get started.

For more detailed information about specific components, refer to the relevant wiki pages or explore the sample notebooks.

Sources: [README.md:52-76](), [README.md:326-329]()

---

# Page: Core Architecture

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

# Page: Notebook Integration

# Notebook Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/NotebookWidgets.ipynb](docs/notebooks/NotebookWidgets.ipynb)
- [msticpy/__init__.py](msticpy/__init__.py)
- [msticpy/init/azure_ml_tools.py](msticpy/init/azure_ml_tools.py)
- [msticpy/init/nbinit.py](msticpy/init/nbinit.py)
- [msticpy/init/pivot.py](msticpy/init/pivot.py)
- [msticpy/init/pivot_init/vt_pivot.py](msticpy/init/pivot_init/vt_pivot.py)
- [msticpy/nbtools/entityschema.py](msticpy/nbtools/entityschema.py)
- [msticpy/nbtools/nbdisplay.py](msticpy/nbtools/nbdisplay.py)
- [msticpy/nbtools/nbwidgets.py](msticpy/nbtools/nbwidgets.py)
- [msticpy/nbtools/security_alert.py](msticpy/nbtools/security_alert.py)
- [msticpy/nbtools/security_alert_graph.py](msticpy/nbtools/security_alert_graph.py)
- [msticpy/nbtools/security_base.py](msticpy/nbtools/security_base.py)
- [tests/init/test_azure_ml_tools.py](tests/init/test_azure_ml_tools.py)

</details>



## Purpose and Scope

Notebook Integration in MSTICPy provides the mechanisms that initialize and set up the MSTICPy environment within Jupyter notebooks. It handles importing common packages, configuring MSTICPy components, validating configuration files, and initializing data providers. This is typically the first touchpoint users have with MSTICPy functionality.

This page covers the initialization process, configuration validation, and environment detection features of MSTICPy's notebook integration system. For information about specific data providers or query capabilities, see [Data Acquisition System](#3).

## Overview

MSTICPy's notebook integration is designed to simplify the setup process for security analysts working in Jupyter notebooks. It provides a streamlined way to import necessary packages, configure the environment, and prepare data access components—all through a single function call.

```mermaid
flowchart TD
    User["Security Analyst"] -->|"import msticpy as mp\nmp.init_notebook()"| Init["init_notebook()"]
    
    subgraph "Notebook Integration Process"
        Init --> ConfigCheck["Check Configuration"]
        Init --> ImportPkgs["Import Packages"]
        Init --> EnvDetect["Environment Detection"]
        Init --> NbOptions["Set Notebook Options"]
        Init --> LoadPivots["Load Pivot Functions"]
        Init --> LoadDefaults["Load User Defaults"]
    end
    
    ConfigCheck --> Config["msticpyconfig.yaml"]
    EnvDetect --> AML["Azure ML Environment"]
    EnvDetect --> Synapse["Azure Synapse Environment"]
    
    ImportPkgs --> StdImports["Standard Libraries\n(pandas, numpy, etc.)"]
    ImportPkgs --> MpImports["MSTICPy Modules"]
    
    LoadPivots --> Pivot["Pivot Functions"]
    LoadDefaults --> Providers["Data Providers"]
```

Sources: 
- [msticpy/init/nbinit.py:234-438](msticpy/init/nbinit.py:234-438)
- [msticpy/__init__.py:96-112](msticpy/__init__.py:96-112)

## Key Components

### init_notebook Function

The primary entry point for notebook integration is the `init_notebook()` function. This function performs several initialization tasks:

1. Imports common packages like pandas, numpy, and IPython utilities
2. Imports MSTICPy modules and functions
3. Checks MSTICPy version
4. Validates the msticpyconfig.yaml configuration file
5. Detects and configures for specific environments (Azure ML, Azure Synapse)
6. Sets notebook display options
7. Loads pivot functions for entity-based analysis
8. Optionally configures friendly exception handling

```mermaid
sequenceDiagram
    participant User as "Notebook User"
    participant init as "init_notebook()"
    participant config as "Config System"
    participant envdetect as "Environment Detection"
    participant imports as "Package Imports"
    participant pivots as "Pivot Functions"
    
    User->>init: Call init_notebook()
    init->>imports: Import required packages
    init->>config: Check and validate configuration
    init->>envdetect: Detect environment (AML/Synapse)
    
    alt Azure ML Environment
        envdetect->>init: Azure ML detected
        init->>envdetect: check_aml_settings()
    else Azure Synapse Environment
        envdetect->>init: Synapse detected
        init->>envdetect: init_synapse()
    end
    
    init->>init: Set notebook options
    init->>pivots: Load pivot functions
    init->>init: Load user defaults
    init->>User: Return initialized environment
```

Sources:
- [msticpy/init/nbinit.py:234-286](msticpy/init/nbinit.py:234-286)
- [msticpy/init/nbinit.py:379-438](msticpy/init/nbinit.py:379-438)

### Configuration Validation

MSTICPy requires a valid configuration file (`msticpyconfig.yaml`) for many operations. The notebook integration system checks for this file and validates its contents. If the file doesn't exist or contains errors, the system displays warnings and guidance.

The configuration validation process:
1. Checks for existing configuration
2. Searches standard locations for msticpyconfig.yaml
3. Validates the configuration structure and settings
4. For Azure ML environments, attempts to import settings from config.json

Sources:
- [msticpy/init/nbinit.py:695-748](msticpy/init/nbinit.py:695-748)

### Environment Detection and Configuration

MSTICPy automatically detects special environments like Azure Machine Learning (AML) and Azure Synapse, and performs additional initialization steps appropriate for these environments.

#### Azure ML Environment

When running in an Azure ML environment, MSTICPy:
1. Checks Python and MSTICPy versions
2. Configures authentication methods
3. Helps with workspace configuration
4. Sets appropriate environment variables for KQL queries

Sources:
- [msticpy/init/azure_ml_tools.py:92-137](msticpy/init/azure_ml_tools.py:92-137)
- [msticpy/init/azure_ml_tools.py:384-399](msticpy/init/azure_ml_tools.py:384-399)

### Package Import System

The import system loads standard libraries and MSTICPy modules into the notebook's namespace, making them immediately available for use. This includes:

1. Standard Jupyter/data analysis libraries (pandas, numpy, etc.)
2. Core MSTICPy components (QueryProvider, pivot functions, etc.)
3. Optional additional packages specified by the user

```python
# Default imports provided by init_notebook
# Common libraries:
# - pandas as pd
# - numpy as np
# - IPython display functions
# - Path from pathlib

# MSTICPy components:
# - msticpy.data.QueryProvider
# - msticpy.common.utility.md
# - msticpy.common.wsconfig.WorkspaceConfig
# - msticpy.init.pivot.Pivot
# - msticpy.datamodel.entities
# - msticpy.vis.mp_pandas_plot
```

Sources:
- [msticpy/init/nbinit.py:179-216](msticpy/init/nbinit.py:179-216)
- [msticpy/init/nbinit.py:501-515](msticpy/init/nbinit.py:501-515)

### Pivot Functions

The notebook integration system loads pivot functions, which provide entity-centric analysis capabilities. These functions are attached to entity classes and allow for seamless analysis of security entities like hosts, accounts, and processes.

```mermaid
classDiagram
    class Pivot {
        +reload_pivots()
        +add_query_provider()
        +get_provider()
        +edit_query_time()
        +timespan
        +browse()
    }
    
    class Entity {
        <<Abstract>>
        +Type
        +TimeGenerated
    }
    
    class Host {
        +HostName
        +OSFamily
    }
    
    class Account {
        +Name
        +NTDomain
    }
    
    class PivotContainer {
        <<Container>>
        +ti
        +data
        +util
    }
    
    Pivot --* PivotContainer : creates
    Entity <|-- Host
    Entity <|-- Account
    Host --> PivotContainer : has
    Account --> PivotContainer : has
```

Sources:
- [msticpy/init/nbinit.py:489-498](msticpy/init/nbinit.py:489-498)
- [msticpy/init/pivot.py:51-187](msticpy/init/pivot.py:51-187)

## Usage Examples

### Basic Initialization

In a notebook, users can initialize the MSTICPy environment with a single import and function call:

```python
import msticpy as mp
mp.init_notebook()
```

This imports standard packages, loads MSTICPy modules, and validates configuration.

### Customized Initialization

Users can customize the initialization process:

```python
import msticpy as mp
mp.init_notebook(
    additional_packages=["matplotlib", "scikit-learn>=1.0"],
    extra_imports=["datetime, , dt"],
    verbose=2,
    friendly_exceptions=True
)
```

This example also installs additional packages, imports datetime as dt, enables verbose output, and enables friendly exception handling.

Sources:
- [msticpy/init/nbinit.py:234-355](msticpy/init/nbinit.py:234-355)

## Integration with MSTICPy Components

The notebook integration system connects with several other MSTICPy components:

```mermaid
graph TD
    NB["Notebook Integration"]
    
    subgraph "Core Components"
        Config["Configuration System"]
        Entities["Entity Data Model"]
        DataAcq["Data Acquisition"]
        Viz["Visualization Tools"]
    end
    
    subgraph "Advanced Features"
        Pivot["Pivot Functions"]
        TI["Threat Intelligence"]
        Auth["Authentication"]
    end
    
    NB --> Config
    NB --> Entities
    NB --> DataAcq
    NB --> Pivot
    
    Config --> Auth
    Entities --> Pivot
    DataAcq --> TI
    Pivot --> Viz
```

### Configuration System Connection

The notebook integration system works closely with the configuration system. It:
1. Checks for a valid msticpyconfig.yaml
2. Validates configuration settings
3. Helps create or update configuration files
4. Sets environment variables for configuration paths

Sources:
- [msticpy/init/nbinit.py:695-748](msticpy/init/nbinit.py:695-748)

### Data Provider Initialization

While the notebook integration system doesn't directly initialize data providers, it sets up the environment needed for them and can load previously initialized providers specified in user defaults.

Sources:
- [msticpy/init/nbinit.py:470-486](msticpy/init/nbinit.py:470-486)

## Environment-Specific Features

### Azure ML Integration

When running in Azure ML environments, the notebook integration system provides specific features:

1. Version compatibility checks for Python and MSTICPy
2. Configuration import from AML's config.json
3. Environment variable settings for Kqlmagic
4. Authentication method configuration

Sources:
- [msticpy/init/azure_ml_tools.py:92-137](msticpy/init/azure_ml_tools.py:92-137)
- [msticpy/init/azure_ml_tools.py:204-246](msticpy/init/azure_ml_tools.py:204-246)

### Azure Synapse Integration

For Azure Synapse environments, the system provides:

1. Environment detection
2. Identity type configuration
3. Storage service integration

Sources:
- [msticpy/init/nbinit.py:393-400](msticpy/init/nbinit.py:393-400)

## Advanced Features

### Friendly Exception Handling

The notebook integration system can intercept and provide user-friendly messages for MSTICPy exceptions, making it easier to troubleshoot issues.

```python
# Example of friendly exception handling hook
def _hook_ipython_exceptions(func):
    """Hooks the `func` and bypasses it if exception is MsticpyUserException."""
    @wraps(func)
    def showtraceback(*args, **kwargs):
        """Replace IPython showtraceback."""
        # extract exception type, value and traceback
        e_type, exception, _ = sys.exc_info()
        if e_type is not None and issubclass(e_type, MsticpyUserError):
            exception.display_exception()
            return None
        # otherwise run the original hook
        return func(*args, **kwargs)
    return showtraceback
```

Sources:
- [msticpy/init/nbinit.py:899-923](msticpy/init/nbinit.py:899-923)

### Customized Jupyter Display Options

The integration sets various display options for pandas and other components to improve readability in notebooks:

```python
# Display settings
pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 50)
pd.set_option("display.max_colwidth", 100)
```

Sources:
- [msticpy/init/nbinit.py:751-770](msticpy/init/nbinit.py:751-770)

## Summary

The Notebook Integration component of MSTICPy provides a streamlined way to initialize the environment, import necessary packages, validate configuration, and set up data access components—all through a single function call. It adapts to different environments like Azure ML and Azure Synapse, and offers customization options for advanced users.

By abstracting away the complexity of setting up a security analysis environment, MSTICPy's notebook integration enables security analysts to focus on their investigations rather than environment configuration.

---

# Page: Entity Data Model

# Entity Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msticpy/datamodel/entities/alert.py](msticpy/datamodel/entities/alert.py)
- [msticpy/datamodel/entities/entity.py](msticpy/datamodel/entities/entity.py)
- [msticpy/datamodel/soc/__init__.py](msticpy/datamodel/soc/__init__.py)
- [msticpy/datamodel/soc/sentinel_alert.py](msticpy/datamodel/soc/sentinel_alert.py)
- [msticpy/nbtools/security_event.py](msticpy/nbtools/security_event.py)

</details>



The Entity Data Model is the foundation of MSTICPy's security data representation system. It provides a structured approach to working with security-related objects such as alerts, hosts, accounts, IP addresses, and processes. This page documents the entity model architecture, its key components, and how it integrates with other parts of the MSTICPy framework.

For information about how entities interact with pivot functions for security analysis, see [Pivot Functions](#4.2).

## Overview

The Entity Data Model is designed to transform raw security data into standardized, object-oriented representations that security analysts can use more effectively. By formalizing entities and their relationships, MSTICPy enables more intuitive analysis workflows and stronger integration between different data sources.

```mermaid
classDiagram
    class Entity {
        <<abstract>>
        +TimeGenerated: datetime
        +Type: str
        +AdditionalData: dict
        +properties()
        +to_json()
        +merge()
        +description_str()
        +name_str()
    }
    
    Entity <|-- Alert
    Entity <|-- Host
    Entity <|-- Account
    Entity <|-- Process
    Entity <|-- File
    Entity <|-- IpAddress
    Entity <|-- Url
    
    class Alert {
        +DisplayName: str
        +Severity: str
        +StartTimeUtc: datetime
        +EndTimeUtc: datetime
        +SystemAlertIds: List[str]
        +Entities: List[Entity]
    }
    
    class Host {
        +HostName: str
        +DnsDomain: str
        +NetBiosName: str
        +OsFamily: str
    }
    
    class Account {
        +Name: str
        +Domain: str
        +Sid: str
        +AadTenantId: str
    }
    
    class Process {
        +ProcessId: str
        +CommandLine: str
        +ImageFile: File
        +Host: Host
        +Account: Account
    }
    
    class IpAddress {
        +Address: str
        +Location: str
        +ThreatIntelligence: dict
    }
```

Sources: [msticpy/datamodel/entities/entity.py](), [msticpy/datamodel/entities/alert.py]()

## Entity Base Class

The `Entity` class serves as the foundation for all entity types in MSTICPy. It provides common attributes and methods that all derived entity classes inherit. The base entity class provides:

1. Common identity management
2. Property access and manipulation
3. Serialization to/from various formats
4. Relationship management between entities
5. Graph representation capabilities

Key features of the base entity class include:

### Property Management

The base entity provides dictionary-like access to properties through custom `__getitem__`, `__setitem__`, and `__contains__` implementations. This allows both attribute-style and dictionary-style property access patterns:

```python
# Both of these work with Entity objects
entity.HostName = "host1"
entity["HostName"] = "host1"
```

### Entity Relationships

Entities can establish relationships with other entities to form a graph:

```mermaid
graph TD
    subgraph "Entity Relationship Example"
        Alert["Alert
        DisplayName: Suspicious Process
        Severity: High"]
        
        Host["Host
        HostName: WORKSTATION01
        DnsDomain: contoso.com"]
        
        Process["Process
        CommandLine: cmd.exe /c whoami
        ProcessId: 1234"]
        
        Account["Account
        Name: john.doe
        Domain: CONTOSO"]
        
        File["File
        Name: cmd.exe
        Directory: C:\\Windows\\System32"]
        
        Alert -->|"contains"| Process
        Process -->|"runs on"| Host
        Process -->|"executed by"| Account
        Process -->|"image"| File
    end
```

Sources: [msticpy/datamodel/entities/entity.py:39-105](), [msticpy/datamodel/entities/entity.py:539-600]()

### Entity Serialization

The `Entity` class supports serialization to various formats:

1. JSON representation via the `to_json()` method
2. Dictionary representation via the `_to_dict()` method
3. HTML representation for notebook display via the `to_html()` method
4. NetworkX graph representation via the `to_networkx()` method

### Entity Comparison and Merging

Entities can be compared for equality (`__eq__`), equivalence (`is_equivalent()`), and can be merged with other entities of the same type (`merge()`). This enables deduplication and consolidation of entity information from multiple sources.

Sources: [msticpy/datamodel/entities/entity.py:298-424]()

## Entity Types

MSTICPy provides several specialized entity types that inherit from the base `Entity` class. Each represents a specific security concept with relevant properties.

### Alert Entity

The `Alert` entity represents a security alert or notification. It includes properties like:

- AlertDisplayName/DisplayName: Human-readable alert name
- StartTimeUtc/EndTimeUtc: Time window of the alert
- Severity: Alert priority/severity
- SystemAlertIds: Unique identifiers for the alert
- Entities: List of related entities implicated in the alert

Sources: [msticpy/datamodel/entities/alert.py:25-82]()

### Other Common Entity Types

| Entity Type | Description | Key Properties |
|-------------|-------------|----------------|
| Host | Represents a computer system | HostName, DnsDomain, OsFamily |
| Account | Represents a user account | Name, Domain, Sid, AadTenantId |
| Process | Represents an operating system process | ProcessId, CommandLine, ImageFile |
| File | Represents a file on a file system | Name, Directory, FileHash |
| IpAddress | Represents an IP address | Address, Location, ThreatIntelligence |
| Url | Represents a web URL | Url, Domain, ThreatIntelligence |
| HostLogonSession | Represents a user login session on a host | StartTimeUtc, Account, Host |

### Specialized Entities

MSTICPy also includes more specialized entity types for specific domains, such as:

- `SentinelAlert`: Extends the base `Alert` class with Microsoft Sentinel-specific properties
- Security product-specific entities that adapt to the data schemas of different security products

Sources: [msticpy/datamodel/soc/sentinel_alert.py:59-159]()

## Entity Creation and Population

Entities can be created and populated from different sources using several mechanisms:

1. Direct instantiation with properties
2. Creation from existing entities or dictionaries
3. Creation from event data (like pandas Series)
4. Factory methods for dynamic entity creation

```mermaid
flowchart LR
    subgraph "Entity Creation Flows"
        RawData["Raw Data
        (JSON, CSV, etc.)"]
        
        QueryResults["Query Results
        (DataFrame)"]
        
        AlertEvent["Alert Event
        (Series)"]
        
        subgraph "Entity Creation"
            EntityClass["Entity.create()"]
            EntityConstructor["EntityType()"]
            InstantiateEntity["Entity.instantiate_entity()"]
        end
        
        Entity["Entity Instance"]
        
        RawData -->|"Dict or JSON"| EntityClass
        QueryResults -->|"row/Series"| EntityConstructor
        AlertEvent -->|"src_event parameter"| EntityConstructor
        
        EntityClass --> InstantiateEntity
        EntityConstructor --> Entity
        InstantiateEntity --> Entity
    end
```

Sources: [msticpy/datamodel/entities/entity.py:115-145](), [msticpy/datamodel/entities/entity.py:474-507](), [msticpy/datamodel/entities/alert.py:56-102]()

### Entity Factory Methods

The `Entity` class provides factory methods to create entities dynamically:

- `Entity.create()`: Creates an entity based on provided data and type
- `Entity.instantiate_entity()`: Class factory that returns an entity from raw dictionary representation

Sources: [msticpy/datamodel/entities/entity.py:115-145](), [msticpy/datamodel/entities/entity.py:474-507]()

## Entity Integration with MSTICPy Components

The Entity Data Model is a central component in MSTICPy's architecture, integrating with several other subsystems:

```mermaid
graph TD
    subgraph "Entity Integration"
        EntityModel["Entity Data Model"]
        
        DataAcq["Data Acquisition"]
        TILookup["Threat Intelligence"]
        PivotFunc["Pivot Functions"]
        VisTools["Visualization Tools"]
        AlertDisplay["Alert Processing"]
        
        DataAcq -->|"Creates entities from\nquery results"| EntityModel
        EntityModel -->|"Enriched by"| TILookup
        EntityModel -->|"Extended by"| PivotFunc
        EntityModel -->|"Visualized with"| VisTools
        EntityModel -->|"Used to represent\nalerts"| AlertDisplay
    end
```

Sources: [msticpy/nbtools/security_event.py:47-58](), [msticpy/datamodel/entities/entity.py:603-640]()

### Integration with Data Acquisition

Query results from data providers can be transformed into Entity objects. This allows analysts to work with structured representations of security data rather than raw table results.

### Integration with Threat Intelligence

Entities like IP addresses, URLs, and file hashes can be enriched with threat intelligence data. The enriched data is stored in the entity's properties.

### Integration with Pivot Functions

Pivot functions can be attached to entity classes to provide specialized analysis capabilities tailored to each entity type. For example, a pivot function attached to an IP address entity might check for geolocation data or perform threat intelligence lookups.

Sources: [msticpy/datamodel/entities/entity.py:603-640]()

### Integration with Visualization

Entities can be visualized using various visualization tools in MSTICPy. The `to_networkx()` method allows entities and their relationships to be represented as a graph for visualization.

Sources: [msticpy/datamodel/entities/entity.py:559-600]()

## Entity Schema Extensions

The entity model is extensible through:

1. Custom entity types that inherit from the base `Entity` class
2. Adding product-specific properties to existing entity types
3. Using the `AdditionalData` dictionary for properties that don't fit the standard schema

This flexibility allows MSTICPy to adapt to different security data sources and product-specific schemas while maintaining a consistent core data model.

Sources: [msticpy/datamodel/entities/alert.py:157-177]()

---

# Page: Data Acquisition System

# Data Acquisition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msticpy/data/core/data_providers.py](msticpy/data/core/data_providers.py)
- [msticpy/data/core/data_query_reader.py](msticpy/data/core/data_query_reader.py)
- [msticpy/data/core/query_provider_connections_mixin.py](msticpy/data/core/query_provider_connections_mixin.py)
- [msticpy/data/core/query_source.py](msticpy/data/core/query_source.py)
- [msticpy/data/core/query_store.py](msticpy/data/core/query_store.py)
- [msticpy/data/drivers/driver_base.py](msticpy/data/drivers/driver_base.py)
- [tests/data/test_async_queries.py](tests/data/test_async_queries.py)
- [tests/data/test_dataqueries.py](tests/data/test_dataqueries.py)
- [tests/data/test_query_source.py](tests/data/test_query_source.py)

</details>



The Data Acquisition System is a core component of MSTICPy that provides a unified interface for retrieving security data from various sources. It abstracts the complexity of connecting to different data services, executing queries, and processing results into a consistent pandas DataFrame format. This document covers the architecture and technical implementation of this system.

For specific information about implemented data sources, see:
- [Azure Data Sources](#3.1)
- [Microsoft Defender and OData Sources](#3.2)
- [Third-Party Security Products](#3.3)
- [Mordor Data Provider](#3.4)

## Architecture Overview

The Data Acquisition System is built around several key components that work together to provide a flexible and extensible data retrieval capability:

```mermaid
classDiagram
    class QueryProvider {
        +environment: str
        +query_store: QueryStore
        +connect(connection_str)
        +exec_query(query)
        +list_queries()
        +search(terms)
        +add_connection(connection_str, alias)
    }
    
    class DriverBase {
        <<abstract>>
        +loaded: bool
        +connected: bool
        +connect(connection_str)
        +query(query, query_source)
        +query_with_results(query)
    }
    
    class QueryProviderConnectionsMixin {
        +exec_query(query)
        +add_connection(connection_str, alias)
        +list_connections()
        #_exec_additional_connections(query)
        #_exec_split_query(split_by, query_source, query_params)
    }
    
    class QueryProviderUtilsMixin {
        +list_queries()
        +search(search_term)
        +browse_queries()
        +query_help(query_name)
    }
    
    class QueryStore {
        +environment: str
        +data_families: dict
        +import_file(query_file)
        +get_query(query_name, query_path)
        +find_query(query_name)
    }
    
    class QuerySource {
        +name: str
        +description: str
        +query: str
        +params: dict
        +metadata: dict
        +create_query(formatters, **kwargs)
        +help()
    }
    
    QueryProvider --|> QueryProviderConnectionsMixin : inherits
    QueryProvider --|> QueryProviderUtilsMixin : inherits
    QueryProvider --> DriverBase : uses
    QueryProvider --> QueryStore : contains
    QueryStore o-- QuerySource : contains
    DriverBase <|-- ConcreteDrivers : implements
```

Sources: [msticpy/data/core/data_providers.py:50-476](), [msticpy/data/core/query_provider_connections_mixin.py:39-531](), [msticpy/data/drivers/driver_base.py:25-314](), [msticpy/data/core/query_source.py:45-558](), [msticpy/data/core/query_store.py:29-403]()

## Core Components

### QueryProvider Class

The `QueryProvider` class serves as the main interface for the Data Acquisition System. It's responsible for:

1. Loading and managing query definitions through a `QueryStore`
2. Initializing data source drivers based on the specified environment
3. Connecting to data sources using the appropriate driver
4. Executing queries and processing results
5. Providing utility methods for listing, searching, and executing queries

```mermaid
flowchart TD
    User["User/Notebook"] -->|"Creates"| QP["QueryProvider"]
    QP -->|"Loads queries from"| QS["QueryStore"]
    QP -->|"Initializes"| Driver["DriverBase Implementation"]
    QP -->|"Executes queries via"| Driver
    Driver -->|"Connects to"| DataSource["Data Source\n(Sentinel, Splunk, etc.)"]
    Driver -->|"Returns results to"| QP
    QP -->|"Returns DataFrame to"| User
    QS -->|"Provides query definitions to"| QP
```

The `QueryProvider` class is implemented as a facade that coordinates the interactions between various components of the system. It inherits from two mixin classes:
- `QueryProviderConnectionsMixin`: Provides connection management capabilities
- `QueryProviderUtilsMixin`: Provides utility methods for query management

Sources: [msticpy/data/core/data_providers.py:52-443]()

### Driver System

The driver system is built on the abstract `DriverBase` class, which defines the interface for all data source drivers. Specific driver implementations handle the details of connecting to and querying different data sources.

```mermaid
classDiagram
    class DriverBase {
        <<abstract>>
        +loaded: bool
        +connected: bool
        +current_connection
        +connect(connection_str)
        +query(query, query_source)
        +query_with_results(query)
        +schema
        +driver_queries
        +public_attribs
    }
    
    class KqlDriver {
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class SplunkDriver {
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class AzureMonitorDriver {
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class OData {
        <<abstract>>
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class MDATPDriver {
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class MordorDriver {
        +connect()
        +query(query, query_source)
    }
    
    DriverBase <|-- KqlDriver : extends
    DriverBase <|-- SplunkDriver : extends
    DriverBase <|-- AzureMonitorDriver : extends
    DriverBase <|-- OData : extends
    DriverBase <|-- MordorDriver : extends
    OData <|-- MDATPDriver : extends
```

The `DriverBase` class defines properties and methods that all drivers must implement, including:
- Connection management (`connect` method, `loaded` and `connected` properties)
- Query execution (`query` and `query_with_results` methods)
- Schema information (`schema` property)
- Service-provided queries (`driver_queries` property)

Driver properties are managed through the `DriverProps` class, which defines standard properties and their types:

| Property | Type | Description |
|----------|------|-------------|
| `PUBLIC_ATTRS` | dict | Public attributes exposed by the driver |
| `FORMATTERS` | dict | Formatting functions for different data types |
| `USE_QUERY_PATHS` | bool | Whether the driver uses query paths |
| `HAS_DRIVER_QUERIES` | bool | Whether the driver provides its own queries |
| `EFFECTIVE_ENV` | str | The effective data environment |
| `SUPPORTS_THREADING` | bool | Whether the driver supports parallel execution |
| `SUPPORTS_ASYNC` | bool | Whether the driver supports async execution |
| `MAX_PARALLEL` | int | Maximum number of parallel queries |
| `FILTER_ON_CONNECT` | bool | Whether to filter queries when connecting |

Sources: [msticpy/data/drivers/driver_base.py:25-314]()

### Query Store and Query Source

The query system uses two main classes:
- `QueryStore`: A repository for query definitions, organized by data family
- `QuerySource`: Represents a specific query definition with its parameters and metadata

```mermaid
classDiagram
    class QueryStore {
        +environment: str
        +data_families: dict[str, dict[str, QuerySource]]
        +query_names: Iterable[str]
        +import_file(query_file)
        +import_files(source_path, recursive)
        +get_query(query_name, query_path)
        +find_query(query_name)
        +add_query(name, query, query_paths, description)
    }
    
    class QuerySource {
        +name: str
        +description: str
        +query: str
        +params: dict
        +metadata: dict
        +default_params: Dict[str, dict]
        +required_params: Dict[str, dict]
        +data_families: List[str]
        +create_query(formatters, **kwargs)
        +help()
        +validate()
        +create_doc_string()
    }
    
    QueryStore o-- QuerySource : contains
```

The `QueryStore` loads query definitions from YAML files and organizes them by data family. The `QuerySource` class handles:
- Parameter definitions and validation
- Parameter substitution in query templates
- Type-specific formatting for parameters
- Documentation generation for queries

Sources: [msticpy/data/core/query_store.py:29-403](), [msticpy/data/core/query_source.py:45-558]()

## Query Execution Flow

When a query is executed, several components work together to process the request:

```mermaid
sequenceDiagram
    participant User as User/Notebook
    participant QP as QueryProvider
    participant QS as QueryStore
    participant QSrc as QuerySource
    participant Driver as DriverBase Implementation
    participant DS as Data Source
    
    User->>QP: call query method (e.g., SecurityAlert.list_alerts)
    QP->>QS: get_query("SecurityAlert.list_alerts")
    QS->>QP: return QuerySource
    QP->>QSrc: extract and validate parameters
    QP->>QSrc: create_query(formatters, **parameters)
    QSrc->>QP: return formatted query string
    QP->>Driver: query(query_string)
    Driver->>DS: execute query
    DS->>Driver: return results
    Driver->>QP: return DataFrame
    QP->>User: return results
```

The process involves:
1. The user calls a query method on the `QueryProvider`
2. The provider retrieves the `QuerySource` from the `QueryStore`
3. Parameters are extracted and validated
4. The query string is created by substituting parameters
5. The query is executed through the driver
6. Results are returned as a pandas DataFrame

The `_execute_query` method in `QueryProvider` is responsible for orchestrating this process:

Sources: [msticpy/data/core/data_providers.py:237-325]()

## Connection Management

The `QueryProviderConnectionsMixin` adds connection management capabilities to the `QueryProvider`:

```mermaid
flowchart TD
    QP["QueryProvider"] -->|"Creates"| D1["Primary Driver"]
    QP -->|"add_connection()"| D2["Secondary Driver 1"]
    QP -->|"add_connection()"| D3["Secondary Driver 2"]
    QP -->|"exec_query(query)"| Exec["_exec_additional_connections()"]
    Exec -->|"Create task for each driver"| Tasks["Query Tasks"]
    Tasks -->|"Check threading support"| ThreadCheck{"Supports\nthreading?"}
    ThreadCheck -->|"Yes"| Threaded["_exec_queries_threaded()"]
    ThreadCheck -->|"No"| Sync["_exec_synchronous_queries()"]
    Threaded -->|"Execute tasks in parallel"| Results["Combined Results"]
    Sync -->|"Execute tasks sequentially"| Results
    Results -->|"Return DataFrame"| QP
```

Key features:
- Adding multiple connections with the `add_connection` method
- Listing connections with the `list_connections` method
- Executing queries across all connections
- Parallel execution when supported by the driver

Sources: [msticpy/data/core/query_provider_connections_mixin.py:56-156](), [msticpy/data/core/query_provider_connections_mixin.py:158-256]()

## Query Splitting

For large time ranges, the system can split queries into smaller chunks:

```mermaid
flowchart TD
    QP["QueryProvider._execute_query()"] -->|"Detects split_query_by"| Split["_exec_split_query()"]
    Split -->|"Calculate time ranges"| Ranges["_calc_split_ranges()"]
    Ranges -->|"Return list of start/end tuples"| TimeRanges["[(start1,end1), (start2,end2), ...]"]
    Split -->|"Create query for each range"| SubQueries["Dictionary of queries"]
    Split -->|"Check threading support"| ThreadCheck{"Supports\nthreading?"}
    ThreadCheck -->|"Yes"| Threaded["_exec_queries_threaded()"]
    ThreadCheck -->|"No"| Sync["_exec_synchronous_queries()"]
    Threaded -->|"Execute tasks in parallel"| Results["Combined Results"]
    Sync -->|"Execute tasks sequentially"| Results
    Results -->|"Return DataFrame"| QP
```

The process:
1. User specifies a `split_query_by` parameter (e.g., "1h", "1d")
2. The `_calc_split_ranges` function divides the time range into smaller chunks
3. A query is created for each time range
4. Queries are executed in parallel or sequentially
5. Results are combined into a single DataFrame

Sources: [msticpy/data/core/query_provider_connections_mixin.py:238-417](), [msticpy/data/core/query_provider_connections_mixin.py:499-531]()

## Parameter Handling

The `QuerySource.create_query` method handles parameter substitution and formatting:

```mermaid
flowchart TD
    Params["Parameters from user + defaults"] -->|"Resolve aliases"| Resolved["Resolved parameters"]
    Resolved -->|"Check for missing required params"| Missing{"Missing\nparams?"}
    Missing -->|"Yes"| Error["Raise ValueError"]
    Missing -->|"No"| Format["Format parameters"]
    Format -->|"Format datetime parameters"| DateTime["_convert_datetime()"]
    Format -->|"Format list parameters"| List["_parse_param_list()"]
    Format -->|"Apply custom formatters"| Custom["_format_parameter()"]
    Custom -->|"Substitute parameters in template"| Query["query.format(**param_dict)"]
    Query -->|"Return formatted query"| Result["Final query string"]
```

Parameter types supported:
- `string`: Basic string substitution
- `int` and `number`: Numeric values
- `datetime`: Date/time values with various input formats
- `list`: Arrays of values with proper formatting

Special datetime handling:
- ISO format strings
- Python datetime objects
- Numeric offsets (e.g., -1 for 1 day ago)
- String offsets (e.g., "-1d", "-7d@d" for 7 days ago rounded to day)

Driver-specific formatters can be provided to customize parameter formatting for different data sources.

Sources: [msticpy/data/core/query_source.py:211-296](), [msticpy/data/core/query_source.py:297-319](), [msticpy/data/core/query_source.py:405-426]()

## Query Definition Files

Query definitions are stored in YAML files and loaded by the `QueryStore`. A query definition includes:

- Query template with parameter placeholders
- Parameter definitions (name, type, description, default)
- Metadata (data families, data environments)
- Optional default parameter values

Example structure of a query definition file:
```yaml
metadata:
  version: 1
  description: Security Alert queries
  data_environments: [LogAnalytics]
  data_families: [SecurityAlert]
  
defaults:
  parameters:
    start:
      description: Query start time
      type: datetime
    end:
      description: Query end time
      type: datetime

sources:
  list_alerts:
    description: List security alerts
    args:
      query: |
        SecurityAlert
        | where TimeGenerated between(datetime({start})..datetime({end}))
    parameters:
      table:
        description: Table name
        type: str
        default: SecurityAlert
```

Query definition files are loaded from several locations:
1. Built-in queries in the MSTICPy package
2. Custom paths specified in the MSTICPy configuration
3. Paths provided when creating the `QueryProvider`

Sources: [msticpy/data/core/data_query_reader.py:1-141](), [msticpy/data/core/data_providers.py:341-374]()

## Conclusion

The Data Acquisition System provides a powerful and flexible way to retrieve security data from various sources. Its modular architecture allows for easy extension to new data sources while providing a consistent interface for users.

Key strengths of the system include:
- Unified interface across diverse data sources
- Parameter validation and type-specific formatting
- Multiple connection support
- Query splitting for large time ranges
- Parallel execution when supported by drivers

For more information about specific data sources and their implementation, refer to the linked wiki pages at the top of this document.

Sources: [msticpy/data/core/data_providers.py:50-476](), [msticpy/data/core/query_provider_connections_mixin.py:39-531](), [msticpy/data/drivers/driver_base.py:25-314]()

---

# Page: Azure Data Sources

# Azure Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [msticpy/common/azure_auth.py](msticpy/common/azure_auth.py)
- [msticpy/common/wsconfig.py](msticpy/common/wsconfig.py)
- [msticpy/data/azure/azure_blob_storage.py](msticpy/data/azure/azure_blob_storage.py)
- [msticpy/data/azure/azure_data.py](msticpy/data/azure/azure_data.py)
- [msticpy/data/azure_blob_storage.py](msticpy/data/azure_blob_storage.py)
- [msticpy/data/azure_data.py](msticpy/data/azure_data.py)
- [msticpy/data/azure_sentinel.py](msticpy/data/azure_sentinel.py)
- [msticpy/data/drivers/azure_monitor_driver.py](msticpy/data/drivers/azure_monitor_driver.py)
- [msticpy/data/drivers/kql_driver.py](msticpy/data/drivers/kql_driver.py)
- [msticpy/data/drivers/kusto_driver.py](msticpy/data/drivers/kusto_driver.py)
- [tests/common/test_wsconfig.py](tests/common/test_wsconfig.py)
- [tests/data/drivers/test_azure_monitor_driver.py](tests/data/drivers/test_azure_monitor_driver.py)
- [tests/data/drivers/test_kql_driver.py](tests/data/drivers/test_kql_driver.py)

</details>



This page documents the Azure-specific data sources available in MSTICPy, with a focus on how to connect to and query data from Microsoft Sentinel (formerly Azure Sentinel), Azure Log Analytics, and Azure Data Explorer (Kusto). For information about Microsoft Defender and OData sources, see [Microsoft Defender and OData Sources](#3.2). For third-party products like Splunk, see [Third-Party Security Products](#3.3).

## Azure Data Acquisition Architecture

MSTICPy provides drivers for connecting to various Azure data services, primarily focused on security data. The following diagram shows the architecture of the Azure data acquisition system:

```mermaid
graph TD
    subgraph "User Interface"
        Notebook["Jupyter Notebook"]
    end

    subgraph "MSTICPy Query System"
        QP["QueryProvider"]
        QS["QueryStore"]
        
        subgraph "Azure Drivers"
            AZM["AzureMonitorDriver"]
            KqlD["KqlDriver"]
            KustoD["KustoDriver"]
        end
        
        QP -->|"Uses"| QS
        QP -->|"Uses appropriate driver"| AZM
        QP -->|"Legacy driver"| KqlD
        QP -->|"For Data Explorer"| KustoD
    end

    subgraph "Azure Services"
        LA["Log Analytics/\nSentinel"]
        ADX["Azure Data Explorer"]
    end

    subgraph "Authentication"
        AzAuth["Azure Authentication"]
        Config["WorkspaceConfig"]
    end

    Notebook -->|"import msticpy\nquery = QueryProvider(\"MSSentinel\")"| QP
    AZM -->|"query_workspace()"| LA
    KqlD -->|"kql query"| LA
    KustoD -->|"kql query"| ADX
    
    AZM -->|"Uses"| AzAuth
    KqlD -->|"Uses"| AzAuth
    KustoD -->|"Uses"| AzAuth
    
    AzAuth -->|"Reads"| Config
```

Sources: [msticpy/data/drivers/kql_driver.py:83-589](), [msticpy/data/drivers/azure_monitor_driver.py:76-186](), [msticpy/data/drivers/kusto_driver.py:29-296]()

## Driver Architecture

MSTICPy offers three primary drivers for querying Azure data sources:

1. **AzureMonitorDriver** (recommended) - Modern driver using the Azure Monitor SDK
2. **KqlDriver** (legacy) - Uses KqlMagic for Log Analytics/Sentinel queries
3. **KustoDriver** - Specialized driver for Azure Data Explorer

```mermaid
classDiagram
    class DriverBase {
        <<abstract>>
        +connect()
        +query()
        +query_with_results()
    }
    
    class AzureMonitorDriver {
        -_query_client: LogsQueryClient
        -_ws_config: WorkspaceConfig
        -_workspace_id: str
        -_workspace_ids: list[str]
        +url_endpoint: str
        +schema: dict
        +connect()
        +query()
        +query_with_results()
    }
    
    class KqlDriver {
        -workspace_id: str
        -_schema: dict
        -kql_cloud: str
        -az_cloud: str
        +connect()
        +query()
        +query_with_results()
    }
    
    class KustoDriver {
        -_kusto_settings: dict
        -_cluster_uri: str
        +connect()
        +query()
        -_get_connection_string()
        -_format_connection_str()
    }
    
    DriverBase <|-- AzureMonitorDriver
    DriverBase <|-- KqlDriver
    KqlDriver <|-- KustoDriver
```

Sources: [msticpy/data/drivers/kql_driver.py:84-87](), [msticpy/data/drivers/azure_monitor_driver.py:76-186](), [msticpy/data/drivers/kusto_driver.py:29-49]()

## Workspace Configuration

Before connecting to Azure data sources, you need to configure your workspace. MSTICPy provides the `WorkspaceConfig` class to handle workspace configuration:

```mermaid
graph TD
    subgraph "Configuration Sources"
        MPCONF["msticpyconfig.yaml"]
        CONF_JSON["config.json"]
        ENV["Environment Variables"]
        PARAMS["Function Parameters"]
    end
    
    subgraph "WorkspaceConfig Object"
        WS["WorkspaceConfig"]
        WS_ATTRS["Attributes:
        - workspace_id
        - tenant_id
        - subscription_id
        - resource_group
        - workspace_name"]
    end
    
    subgraph "Used By"
        AZM["AzureMonitorDriver"]
        KQL["KqlDriver"]
    end
    
    MPCONF -->|"Primary source"| WS
    CONF_JSON -->|"Secondary source"| WS
    ENV -->|"Can override"| WS
    PARAMS -->|"Constructor params"| WS
    
    WS --- WS_ATTRS
    
    WS -->|"Used to configure"| AZM
    WS -->|"Used to configure"| KQL
```

Sources: [msticpy/common/wsconfig.py:74-470]()

## Azure Monitor Driver

The AzureMonitorDriver is the recommended driver for connecting to Azure Log Analytics and Microsoft Sentinel workspaces. It offers improved performance, better authentication, and more robust error handling compared to the legacy KqlDriver.

### Key Features

- Uses the official Azure Monitor SDK
- Supports multiple workspace queries
- Provides robust schema retrieval
- Includes comprehensive error handling

### Authentication

```mermaid
sequenceDiagram
    participant User as "User (Notebook)"
    participant Driver as "AzureMonitorDriver"
    participant Auth as "Azure Authentication"
    participant SDK as "Azure Monitor SDK"
    participant LA as "Log Analytics API"
    
    User->>Driver: connect(workspace="MyWorkspace")
    Driver->>Driver: _get_workspaces()
    Driver->>Auth: az_connect(auth_methods, tenant_id)
    Auth-->>Driver: credentials
    Driver->>SDK: LogsQueryClient(credential, endpoint)
    Driver->>LA: GET /tables API request
    LA-->>Driver: workspace schema
    Driver-->>User: "connected"
```

Sources: [msticpy/data/drivers/azure_monitor_driver.py:182-250](), [msticpy/data/drivers/azure_monitor_driver.py:386-418]()

### Usage Example

```python
from msticpy.data import QueryProvider

# For Microsoft Sentinel/Log Analytics
qry_prov = QueryProvider("MSSentinel")
qry_prov.connect(workspace="MyWorkspace")

# Run a query
df_results = qry_prov.exec_query("SecurityEvent | where EventID == 4624 | take 10")

# Or use a built-in query
df_results = qry_prov.WindowsSecurity.list_logons(
    host_name="mycomputer",
    start="2023-01-01",
    end="2023-01-02"
)
```

## Legacy KQL Driver

The KqlDriver uses the Kqlmagic library to execute KQL queries. While AzureMonitorDriver is recommended for new development, KqlDriver may be needed in some environments.

### Key Features

- Uses Kqlmagic extension
- Compatible with older environments
- Familiar interface for existing users

### Authentication

```mermaid
sequenceDiagram
    participant User as "User (Notebook)"
    participant KQL as "KqlDriver"
    participant Auth as "Azure Authentication"
    participant Magic as "Kqlmagic"
    participant LA as "Log Analytics API"
    
    User->>KQL: connect(connection_str="loganalytics://code...")
    KQL->>Auth: az_connect(auth_methods, tenant_id)
    Auth-->>KQL: credentials
    KQL->>KQL: _set_az_auth_option()
    KQL->>Auth: credentials.get_token()
    Auth-->>KQL: token
    KQL->>Magic: Set token via kql_exec
    KQL->>Magic: kql_exec(connection_str)
    Magic->>LA: Execute connection
    LA-->>Magic: Connection response
    Magic-->>KQL: Connection result
    KQL-->>User: "connected"
```

Sources: [msticpy/data/drivers/kql_driver.py:133-223](), [msticpy/data/drivers/kql_driver.py:540-586]()

### Usage Example

```python
from msticpy.data import QueryProvider

# For Microsoft Sentinel/Log Analytics using legacy driver
qry_prov = QueryProvider("MSSentinel_Legacy")
qry_prov.connect(workspace="MyWorkspace")

# Run a query
df_results = qry_prov.exec_query("SecurityEvent | where EventID == 4624 | take 10")
```

## Azure Data Explorer (Kusto)

The KustoDriver extends the KqlDriver to provide specialized support for Azure Data Explorer clusters. It offers additional configuration options for connecting to specific clusters and databases.

### Configuration

```mermaid
graph TD
    subgraph "msticpyconfig.yaml"
        KUSTO_CONFIG["DataProviders:
        Kusto-MyInstance:
          Args:
            Cluster: 'https://mykusto.kusto.windows.net'
            TenantId: 'tenant-id'
            ClientId: 'client-id'
            ClientSecret: 'secret-or-keyvault-ref'
        
        Kusto-AnotherInstance:
          Args:
            Cluster: 'https://another.kusto.windows.net'
            IntegratedAuth: true"]
    end
    
    subgraph "KustoDriver"
        DRIVER["KustoDriver"]
        SETTINGS["_kusto_settings"]
        CONN_STR["_format_connection_str()"]
    end
    
    subgraph "Query Execution"
        QUERY["query()"]
        DB["Database"]
        CLUSTER["Cluster"]
    end
    
    KUSTO_CONFIG -->|"Loads at init"| SETTINGS
    DRIVER -->|"Uses"| SETTINGS
    QUERY -->|"Requires"| DB
    QUERY -->|"Requires"| CLUSTER
    CLUSTER -->|"Looked up in"| SETTINGS
    DB -->|"From query or params"| CONN_STR
    CLUSTER -->|"From settings"| CONN_STR
    CONN_STR -->|"Creates"| QUERY
```

Sources: [msticpy/data/drivers/kusto_driver.py:29-150](), [msticpy/data/drivers/kusto_driver.py:272-296]()

### Usage Example

```python
from msticpy.data import QueryProvider

# For Azure Data Explorer (Kusto)
qry_prov = QueryProvider("Kusto")

# Connect to a specific cluster and database
qry_prov.connect(cluster="MyInstance", database="MyDatabase")

# Or use the cluster URI
qry_prov.connect(cluster="https://mykusto.kusto.windows.net", database="MyDatabase")

# Run a query
df_results = qry_prov.exec_query("MyTable | where Timestamp > ago(1d) | take 10")
```

## Working with Multiple Workspaces

AzureMonitorDriver supports querying multiple workspaces simultaneously:

```python
from msticpy.data import QueryProvider

# Create a query provider for Microsoft Sentinel
qry_prov = QueryProvider("MSSentinel")

# Connect to multiple workspaces by name (must have the same tenant ID)
qry_prov.connect(workspaces=["Workspace1", "Workspace2"])

# Or connect by workspace IDs
qry_prov.connect(
    workspace_ids=["id1", "id2"], 
    tenant_id="tenant-id"
)

# Queries will run against all workspaces
df_results = qry_prov.exec_query("SecurityEvent | where EventID == 4624 | take 10")
```

Sources: [msticpy/data/drivers/azure_monitor_driver.py:433-512]()

## Schema Access

Both AzureMonitorDriver and KqlDriver provide access to the workspace schema, which can be useful for exploring available tables and columns:

```python
# View available tables
tables = qry_prov.schema.keys()

# View columns in a specific table
columns = qry_prov.schema.get("SecurityEvent", {})

# Check if a table exists
if "SecurityEvent" in qry_prov.schema:
    # Table exists in the workspace
    pass
```

Sources: [msticpy/data/drivers/azure_monitor_driver.py:254-264](), [msticpy/data/drivers/azure_monitor_driver.py:563-702](), [msticpy/data/drivers/kql_driver.py:228-238]()

## Error Handling

MSTICPy defines several custom exception types to handle errors when working with Azure data sources:

| Exception | Description |
|-----------|-------------|
| `MsticpyKqlConnectionError` | Raised when connection to a workspace fails |
| `MsticpyDataQueryError` | Raised when a query fails to execute |
| `MsticpyNoDataSourceError` | Raised when a referenced table doesn't exist in the workspace |
| `MsticpyNotConnectedError` | Raised when trying to query without a connection |

Sources: [msticpy/data/drivers/azure_monitor_driver.py:300-304](), [msticpy/data/drivers/azure_monitor_driver.py:659-681](), [msticpy/data/drivers/kql_driver.py:446-538]()

## Best Practices

1. **Use AzureMonitorDriver** for new development - it offers better performance and features
2. **Configure via msticpyconfig.yaml** for consistent settings across sessions
3. **Use built-in query templates** rather than writing raw KQL when possible
4. **Handle connection failures gracefully**, especially in automated notebooks
5. **Use time filters** in your queries to improve performance
6. **Check schema availability** before executing queries that depend on specific tables

Sources: [msticpy/data/drivers/azure_monitor_driver.py:76-102]()

## Migration from Legacy KqlDriver to AzureMonitorDriver

If you're currently using the legacy KqlDriver through `QueryProvider("MSSentinel")` or `QueryProvider("MSSentinel_Legacy")`, you can migrate to the new AzureMonitorDriver by updating your code to use `QueryProvider("MSSentinel_New")`. Most methods remain compatible between the drivers, but there are a few differences to be aware of:

| Legacy KqlDriver | AzureMonitorDriver |
|------------------|-------------------|
| Connection string based | Parameter based connection |
| Uses Kqlmagic | Uses Azure Monitor SDK |
| Single workspace only | Multi-workspace support |
| Less robust error handling | Improved error handling |

Sources: [msticpy/data/drivers/azure_monitor_driver.py:1-16](), [msticpy/data/drivers/kql_driver.py:1-6]()

---

# Page: Microsoft Defender and OData Sources

# Microsoft Defender and OData Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/data_acquisition/DataProv-MSDefender.rst](docs/source/data_acquisition/DataProv-MSDefender.rst)
- [msticpy/data/drivers/mdatp_driver.py](msticpy/data/drivers/mdatp_driver.py)
- [msticpy/data/drivers/odata_driver.py](msticpy/data/drivers/odata_driver.py)
- [msticpy/data/drivers/security_graph_driver.py](msticpy/data/drivers/security_graph_driver.py)

</details>



This document covers the integration between MSTICPy and Microsoft Defender products through OData APIs. It explains how to authenticate with and query Microsoft Defender and other OData-based data sources. This page focuses specifically on the drivers that enable communication with Microsoft security products via their OData REST interfaces.

For information about other data sources like Azure Sentinel and Kusto, see [Azure Data Sources](#3.1). For third-party security products like Splunk, see [Third-Party Security Products](#3.3).

## Overview

MSTICPy provides specialized drivers for connecting to Microsoft security products through their respective APIs, primarily:

- Microsoft Defender for Endpoint (MDE/MDATP)
- Microsoft 365 Defender (M365D)
- Microsoft Graph Security API (M365DGraph)

These drivers inherit from a common OData base class that handles OAuth authentication flows, request formatting, and response processing. This enables security analysts to query advanced hunting data from Microsoft security products using the same QueryProvider interface used for other data sources in MSTICPy.

Sources: [msticpy/data/drivers/odata_driver.py:48-101](), [msticpy/data/drivers/mdatp_driver.py:59-64]()

## Architecture

The OData integration is built around a hierarchical class structure:

```mermaid
classDiagram
    class "DriverBase" {
        <<abstract>>
        +connect(connection_str)
        +query(query, query_source)
        +query_with_results(query)
    }
    
    class "OData" {
        -oauth_url: str
        -api_root: str
        -aad_token: str
        -req_body: dict
        +connect(connection_str)
        +query_with_results(query)
        -_get_token_delegate_auth()
        -_get_token_certificate_auth()
        -_get_token_standard_auth()
    }
    
    class "MDATPDriver" {
        -_m365d_params: M365DConfiguration
        -cloud: str
        -api_suffix: str
        +query(query)
    }
    
    class "SecurityGraphDriver" {
        -scopes: list
        -api_ver: str
        +query(query)
    }
    
    "DriverBase" <|-- "OData" : extends
    "OData" <|-- "MDATPDriver" : extends
    "OData" <|-- "SecurityGraphDriver" : extends
```

The abstract `DriverBase` class defines the common interface for all data source drivers. The `OData` class extends this with OAuth authentication and basic OData query capabilities. Specific implementations like `MDATPDriver` and `SecurityGraphDriver` customize the behavior for particular Microsoft security APIs.

Sources: [msticpy/data/drivers/odata_driver.py:48-101](), [msticpy/data/drivers/mdatp_driver.py:59-136](), [msticpy/data/drivers/security_graph_driver.py:21-54]()

## Microsoft Defender API Options

MSTICPy supports multiple Microsoft security APIs, each with different capabilities and authentication requirements:

```mermaid
graph TD
    subgraph "Microsoft Security APIs"
        "MDE"["Microsoft Defender for Endpoint\n(WindowsDefenderATP)"]
        "M365D"["Microsoft 365 Defender\n(Microsoft Threat Protection)"]
        "M365DGraph"["Microsoft Graph Security API"]
    end
    
    subgraph "MSTICPy Components"
        "QueryProvider"
        "MDATPDriver"["MDATPDriver Class"]
        "M365DConfiguration"["M365DConfiguration Class"]
    end
    
    "QueryProvider" --> "MDATPDriver"
    "MDATPDriver" --> "M365DConfiguration"
    "M365DConfiguration" --> "MDE"
    "M365DConfiguration" --> "M365D"
    "M365DConfiguration" --> "M365DGraph"
```

The `M365DConfiguration` class contains the specific API endpoints, authentication requirements, and scopes for each API type:

| Data Environment | API Name                    | Resource URI (global cloud)               | API Endpoint            | Permission Scope       |
|------------------|-----------------------------|-----------------------------------------|------------------------|----------------------|
| MDE, MDATP       | WindowsDefenderATP          | https://api.securitycenter.microsoft.com | /advancedqueries/run   | AdvancedQuery.Read    |
| M365D            | Microsoft Threat Protection | https://api.security.microsoft.com      | /advancedhunting/run   | AdvancedHunting.Read  |
| M365DGraph       | Microsoft Graph             | https://graph.microsoft.com/v1.0        | /security/runHuntingQuery | ThreatHunting.Read.All|

Sources: [msticpy/data/drivers/mdatp_driver.py:186-233](), [docs/source/data_acquisition/DataProv-MSDefender.rst:35-46]()

## Cloud Environment Support

Microsoft Defender endpoints vary based on cloud environments. MSTICPy supports the following environments:

| Cloud    | MDE Endpoint                                | M365D Endpoint                            |
|----------|---------------------------------------------|-------------------------------------------|
| global   | https://api.securitycenter.microsoft.com/   | https://api.security.microsoft.com/       |
| uk       | https://api-uk.securitycenter.microsoft.com/| https://api-uk.security.microsoft.com/    |
| us       | https://api-us.securitycenter.microsoft.com/| https://api-us.security.microsoft.com/    |
| eu       | https://api-eu.securitycenter.microsoft.com/| https://api-eu.security.microsoft.com/    |
| gcc      | https://api-gcc.securitycenter.microsoft.us/| N/A                                       |
| gcc-high | https://api-gov.securitycenter.microsoft.us/| N/A                                       |
| dod      | https://api-gov.securitycenter.microsoft.us/| N/A                                       |

The cloud environment can be specified in the configuration or at connection time.

Sources: [docs/source/data_acquisition/DataProv-MSDefender.rst:166-182](), [msticpy/data/drivers/mdatp_driver.py:99-105]()

## Authentication Methods

The OData driver supports three authentication methods:

```mermaid
graph TD
    subgraph "Authentication Methods"
        "ClientSecret"["Application Auth\nwith Client Secret"]
        "Certificate"["Application Auth\nwith Certificate"]
        "Delegated"["Delegated User\nAuthentication"]
    end
    
    subgraph "Authentication Flow"
        "Config"["Configuration\nmsticpyconfig.yaml or connect params"]
        "Connect"["connect() method"]
        "Token"["Token Acquisition"]
        "Query"["Query APIs"]
    end
    
    "Config" --> "Connect"
    "Connect" --> "ClientSecret"
    "Connect" --> "Certificate"
    "Connect" --> "Delegated"
    "ClientSecret" --> "Token"
    "Certificate" --> "Token"
    "Delegated" --> "Token"
    "Token" --> "Query"
```

1. **Application Authentication with Client Secret**
   - Requires client ID, tenant ID, and client secret
   - Suitable for automated scripts and non-interactive scenarios
   - Implementation in `_get_token_standard_auth` method

2. **Application Authentication with Certificate**
   - Requires client ID, tenant ID, certificate, and private key
   - Higher security compared to client secrets
   - Implementation in `_get_token_certificate_auth` method

3. **Delegated User Authentication**
   - Requires client ID, tenant ID, and username
   - Uses browser or device code flow for interactive authentication
   - Implementation in `_get_token_delegate_auth` method

Sources: [msticpy/data/drivers/odata_driver.py:120-314](), [docs/source/data_acquisition/DataProv-MSDefender.rst:19-32]()

## Configuration

Authentication settings are typically configured in the `msticpyconfig.yaml` file:

### Client Secret Authentication
```yaml
DataProviders:
  MicrosoftDefender:
    Args:
      ClientId: "CLIENT_ID"
      TenantId: "TENANT_ID"
      ClientSecret: "SECRET"  # Or KeyVault reference
      Cloud: "global"  # Optional
```

### Delegated Authentication
```yaml
DataProviders:
  MicrosoftDefender:
    Args:
      ClientId: "CLIENT_ID"
      TenantId: "TENANT_ID"
      UserName: "USER_NAME"
      Cloud: "global"  # Optional
```

### Certificate Authentication
```yaml
DataProviders:
  MicrosoftDefender:
    Args:
      ClientId: "CLIENT_ID"
      TenantId: "TENANT_ID"
      Certificate: "PATH_TO_CERTIFICATE"
      PrivateKey: "PATH_TO_PRIVATE_KEY"
      PrivateKeySecret: "SECRET"  # Optional, for protected keys
```

Multiple configurations can be defined by adding an instance name:
```yaml
DataProviders:
  MicrosoftDefender-Tenant1:
    Args:
      # Configuration for first tenant
  MicrosoftDefender-Tenant2:
    Args:
      # Configuration for second tenant
```

Sources: [docs/source/data_acquisition/DataProv-MSDefender.rst:51-136]()

## Query Execution Flow

When executing a query against Microsoft Defender APIs:

```mermaid
sequenceDiagram
    participant "QueryProvider"
    participant "MDATPDriver"
    participant "OData.query_with_results"
    participant "API" as "Microsoft Security API"
    
    "QueryProvider"->>+"MDATPDriver": query(query_text)
    "MDATPDriver"->>+"OData.query_with_results": query, body=True, api_end=api_suffix
    "OData.query_with_results"->>+"API": HTTP POST with query in body
    "API"->>-"OData.query_with_results": JSON Response
    "OData.query_with_results"-->>-"MDATPDriver": DataFrame, json_response
    "MDATPDriver"-->>-"QueryProvider": DataFrame with datetime conversion
```

The `MDATPDriver.query` method:
1. Delegates to the base `OData.query_with_results` method
2. Passes query with appropriate API endpoint
3. Processes the response, particularly handling datetime fields
4. Returns the result as a pandas DataFrame

Sources: [msticpy/data/drivers/mdatp_driver.py:137-183](), [msticpy/data/drivers/odata_driver.py:317-381]()

## Usage Examples

### Creating a Query Provider

```python
# For Microsoft Defender for Endpoint or MDATP
mde_provider = QueryProvider("MDE")  # or "MDATP"

# For Microsoft 365 Defender
m365d_provider = QueryProvider("M365D")

# For Microsoft 365 Defender via Graph API
graph_provider = QueryProvider("M365DGraph")
```

### Connecting to the API

```python
# Connect using configuration from msticpyconfig.yaml
mde_provider.connect()

# Connect to a specific configuration instance
mde_provider.connect(instance="Tenant2")

# Connect using delegated authentication
mde_provider.connect(delegated_auth=True, auth_type="device")

# Connect to a specific cloud environment
mde_provider.connect(cloud="gcc")

# Connect with explicit connection string
conn_str = (
    "tenant_id='TENANT_ID'; "
    "client_id='CLIENT_ID'; "
    "client_secret='CLIENT_SECRET'"
)
mde_provider.connect(conn_str)
```

### Executing Queries

```python
# List available queries
mde_provider.list_queries()

# Execute a predefined query
df = mde_provider.exec_query(
    "DeviceProcessEvents", 
    start="2023-01-01", 
    end="2023-01-02"
)

# Execute a query with additional filters
df = mde_provider.exec_query(
    "DeviceNetworkEvents", 
    start="2023-01-01", 
    end="2023-01-02",
    add_query_items="| where RemoteIP startswith '10.'"
)
```

Sources: [docs/source/data_acquisition/DataProv-MSDefender.rst:138-248]()

## Troubleshooting

Common issues with OData connections include:

1. **Authentication Failures**:
   - Check client ID, tenant ID, and credentials
   - Ensure application has proper API permissions
   - For delegated auth, ensure user has appropriate permissions

2. **API Throttling**:
   - Microsoft APIs have rate limits
   - The driver raises ConnectionRefusedError with message "You have likely hit the API limit"
   - Implement retry logic or reduce query frequency

3. **Configuration Issues**:
   - Use the MSTICPy settings editor to validate configuration
   - Ensure all required parameters are present
   - Check for correct cloud environment setting

Sources: [msticpy/data/drivers/odata_driver.py:385-400]()

---

# Page: Third-Party Security Products

# Third-Party Security Products

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/data_acquisition/SplunkProvider.rst](docs/source/data_acquisition/SplunkProvider.rst)
- [msticpy/auth/azure_auth.py](msticpy/auth/azure_auth.py)
- [msticpy/context/azure/azure_data.py](msticpy/context/azure/azure_data.py)
- [msticpy/context/contextlookup.py](msticpy/context/contextlookup.py)
- [msticpy/context/geoip.py](msticpy/context/geoip.py)
- [msticpy/context/ip_utils.py](msticpy/context/ip_utils.py)
- [msticpy/context/lookup.py](msticpy/context/lookup.py)
- [msticpy/context/provider_base.py](msticpy/context/provider_base.py)
- [msticpy/context/tilookup.py](msticpy/context/tilookup.py)
- [msticpy/context/vtlookupv3/vtfile_behavior.py](msticpy/context/vtlookupv3/vtfile_behavior.py)
- [msticpy/context/vtlookupv3/vtlookup.py](msticpy/context/vtlookupv3/vtlookup.py)
- [msticpy/context/vtlookupv3/vtlookupv3.py](msticpy/context/vtlookupv3/vtlookupv3.py)
- [msticpy/data/data_providers.py](msticpy/data/data_providers.py)
- [msticpy/data/drivers/cybereason_driver.py](msticpy/data/drivers/cybereason_driver.py)
- [msticpy/data/drivers/splunk_driver.py](msticpy/data/drivers/splunk_driver.py)
- [msticpy/sectools/vtlookup.py](msticpy/sectools/vtlookup.py)
- [tests/data/drivers/test_cybereason_driver.py](tests/data/drivers/test_cybereason_driver.py)
- [tests/data/drivers/test_splunk_driver.py](tests/data/drivers/test_splunk_driver.py)

</details>



This page covers MSTICPy's integration with third-party security products and services that extend its capabilities for security analysis. The focus is on specific implementations of data providers for security platforms (like Splunk and Cybereason), threat intelligence services, and IP/domain enrichment services. For information about the core data acquisition framework that these implementations build upon, see [Data Acquisition System](#3).

## Overview

MSTICPy integrates with several third-party security products and services to provide a comprehensive security analysis environment. These integrations are organized into three main categories:

1. **Security Platform Data Providers** - Connectors for security platforms like Splunk and Cybereason
2. **Threat Intelligence Services** - Integrations with VirusTotal and other TI providers
3. **IP and Domain Enrichment Services** - GeoIP lookup and Whois information providers

The diagram below illustrates how these third-party integrations fit into MSTICPy's architecture:

```mermaid
graph TD
    User["Security Analyst"] -->|"Uses"| Notebook["Jupyter Notebook"]
    
    subgraph "MSTICPy Core"
        Notebook -->|"Initializes"| DataProv["Data Acquisition Framework"]
        Notebook -->|"Utilizes"| TI["Threat Intelligence Framework"]
        Notebook -->|"Utilizes"| Enrich["Enrichment Services"]
    end
    
    subgraph "Third-Party Security Platforms"
        DataProv -->|"SplunkDriver"| Splunk["Splunk"]
        DataProv -->|"CybereasonDriver"| Cybereason["Cybereason"]
    end
    
    subgraph "Threat Intelligence Providers"
        TI -->|"VTLookupV3"| VT["VirusTotal"]
        TI -->|"TILookup"| OtherTI["Other TI Providers"]
    end
    
    subgraph "Enrichment Services"
        Enrich -->|"GeoLiteLookup"| MaxMind["MaxMind GeoLite2"]
        Enrich -->|"IPStackLookup"| IPStack["IPStack"]
        Enrich -->|"ip_whois"| Whois["IP Whois Services"]
    end
```

Sources: [msticpy/data/drivers/splunk_driver.py](), [msticpy/data/drivers/cybereason_driver.py](), [msticpy/context/vtlookupv3/vtlookupv3.py](), [msticpy/context/tilookup.py](), [msticpy/context/geoip.py](), [msticpy/context/ip_utils.py]()

## Security Platform Data Providers

MSTICPy provides specific implementations of data providers for security platforms that extend the base `DriverBase` class to connect to and query these platforms.

```mermaid
classDiagram
    class DriverBase {
        <<abstract>>
        +connect(connection_str)
        +query(query, query_source)
        +query_with_results(query)
    }
    
    class SplunkDriver {
        -service: SplunkService
        +connect(connection_str)
        +query(query)
        -_get_connect_args()
        -_exec_async_search()
        -_retrieve_job_status()
        -_retrieve_results()
    }
    
    class CybereasonDriver {
        -base_url: str
        -auth_endpoint: str
        -req_body: dict
        -search_endpoint: str
        +connect(connection_str)
        +query(query)
        -__execute_query()
        -_exec_paginated_queries()
        -_format_result_to_dataframe()
    }
    
    DriverBase <|-- SplunkDriver : extends
    DriverBase <|-- CybereasonDriver : extends
```

Sources: [msticpy/data/drivers/driver_base.py](), [msticpy/data/drivers/splunk_driver.py](), [msticpy/data/drivers/cybereason_driver.py]()

### Splunk Integration

The `SplunkDriver` class enables MSTICPy to connect to and query Splunk instances. It uses the Splunk Python SDK to interact with Splunk's REST API.

#### Key Features

- Supports username/password and bearer token authentication methods
- Handles both one-shot (blocking) and asynchronous search queries
- Automatic pagination for large result sets
- Access to saved searches and fired alerts

#### Configuration

Splunk connection details can be stored in the `msticpyconfig.yaml` file:

```yaml
DataProviders:
  Splunk:
    Args:
      host: splunk_host
      port: '8089'
      username: splunk_user
      password: [PLACEHOLDER]  # Can be stored in Azure Key Vault
```

Alternatively, you can connect by providing credentials directly in the code:

```python
splunk_prov = QueryProvider("Splunk")
splunk_prov.connect(host="hostname", username="user", password="pass")
# Or using bearer token
splunk_prov.connect(host="hostname", bearer_token="token_string")
```

Sources: [msticpy/data/drivers/splunk_driver.py:85-100](), [msticpy/data/drivers/splunk_driver.py:119-172](), [docs/source/data_acquisition/SplunkProvider.rst:32-92]()

### Cybereason Integration

The `CybereasonDriver` class enables MSTICPy to connect to and query Cybereason instances. It interacts with Cybereason's REST API to execute queries and retrieve results.

#### Key Features

- Authenticates using client ID and client secret
- Supports complex JSON-based queries
- Handles pagination for large result sets
- Provides result formatting to pandas DataFrame

#### Configuration

Cybereason connection details can be stored in the `msticpyconfig.yaml` file:

```yaml
DataProviders:
  Cybereason:
    Args:
      tenant_id: tenant_id
      client_id: client_id
      client_secret: [PLACEHOLDER]  # Can be stored in Azure Key Vault
```

To connect programmatically:

```python
cybereason_prov = QueryProvider("Cybereason")
cybereason_prov.connect(tenant_id="tenant", client_id="id", client_secret="secret")
```

Sources: [msticpy/data/drivers/cybereason_driver.py:56-118](), [msticpy/data/drivers/cybereason_driver.py:246-320]()

## Threat Intelligence Services

MSTICPy integrates with various threat intelligence services to enrich security data with threat intel context.

```mermaid
graph TD
    subgraph "MSTICPy TI Framework"
        TILookup["TILookup Class"] -->|"Orchestrates"| ProvBase["Provider Base Class"]
        ProvBase -->|"Implemented by"| VT3["VTLookupV3"]
        ProvBase -->|"Implemented by"| OtherProvs["Other TI Providers"]
    end
    
    subgraph "VirusTotal Components"
        VT3 -->|"Uses"| VTClient["vt.Client"]
        VT3 -->|"Uses"| VTGraph["VTGraph"]
        VT3 -->|"Uses"| VTFileBehavior["VTFileBehavior"]
    end
    
    TILookup -->|"lookup_ioc()"| Results["TI Results"]
    TILookup -->|"lookup_iocs()"| ResultsDF["Results DataFrame"]
```

Sources: [msticpy/context/tilookup.py](), [msticpy/context/vtlookupv3/vtlookupv3.py](), [msticpy/context/vtlookupv3/vtfile_behavior.py]()

### VirusTotal Integration

MSTICPy provides the `VTLookupV3` class for interacting with the VirusTotal API v3. This implementation supports a wide range of VirusTotal capabilities.

#### Key Features

- Look up file hashes, URLs, IP addresses, and domains
- Retrieve file behavior reports from sandbox detonations
- Visualize relationships between threat actors and indicators
- Access file details, detection statistics, and more

#### Supported Entity Types

| Entity Type | VirusTotal API Endpoint |
|-------------|-------------------------|
| `FILE`      | files                   |
| `URL`       | urls                    |
| `IP_ADDRESS`| ip_addresses            |
| `DOMAIN`    | domains                 |

#### Configuration

VirusTotal API key can be configured in the `msticpyconfig.yaml` file:

```yaml
TIProviders:
  VirusTotal:
    Args:
      AuthKey: [PLACEHOLDER]  # Can be stored in Azure Key Vault
    Primary: True
```

Sources: [msticpy/context/vtlookupv3/vtlookupv3.py:110-127](), [msticpy/context/vtlookupv3/vtlookupv3.py:227-246]()

### TI Provider Framework

The `TILookup` class serves as a framework for querying multiple threat intelligence providers. It provides a unified interface for looking up indicators across different providers.

#### Key Features

- Unified API for querying multiple TI providers
- Asynchronous querying for better performance
- Support for multiple input formats (single IoC, DataFrame, iterable)
- Automatic inference of IoC types

#### Example Usage

```python
ti_lookup = TILookup()
# Single IoC lookup
result = ti_lookup.lookup_ioc(ioc="example.com", ioc_type="dns")
# Multiple IoCs lookup
results_df = ti_lookup.lookup_iocs(data=ip_list)
```

Sources: [msticpy/context/tilookup.py:39-56](), [msticpy/context/tilookup.py:57-134](), [msticpy/context/tilookup.py:136-219]()

## IP and Domain Enrichment Services

MSTICPy provides services to enrich IP addresses and domains with additional context, such as geolocation and registration information.

```mermaid
graph TD
    subgraph "MSTICPy Enrichment Framework"
        IpUtils["IP Utilities"] -->|"Enriches"| IpAddress["IP Address Entity"]
        GeoIpLookup["GeoIpLookup Base Class"] -->|"Extended by"| GeoLite["GeoLiteLookup"]
        GeoIpLookup -->|"Extended by"| IPStack["IPStackLookup"]
    end
    
    subgraph "GeoIP Services"
        GeoLite -->|"Uses Local DB"| MaxMindDB["MaxMind GeoLite2 DB"]
        IPStack -->|"API Request"| IPStackAPI["IPStack API"]
    end
    
    subgraph "IP Whois Services"
        IpUtils -->|"ip_whois()"| WhoIs["IP WHOIS Lookup"]
        IpUtils -->|"get_asn_details()"| ASN["ASN Details"]
    end
    
    IpUtils -->|"Provides"| GeoData["Geographic Data"]
    IpUtils -->|"Provides"| WhoIsData["Whois Data"]
    IpUtils -->|"Provides"| ASNData["ASN Data"]
```

Sources: [msticpy/context/geoip.py](), [msticpy/context/ip_utils.py]()

### GeoIP Services

MSTICPy supports two GeoIP lookup services:

1. **MaxMind GeoLite2** - Uses a local database for IP geolocation
2. **IPStack** - Uses a web service API for IP geolocation

#### GeoLiteLookup

The `GeoLiteLookup` class provides geolocation lookup using the MaxMind GeoLite2 database.

##### Key Features

- Free offline database (requires download)
- Automatic database updates
- Returns location, country, city, and other geolocation information

##### Configuration

```yaml
DataProviders:
  GeoIPLite:
    Args:
      AuthKey: [PLACEHOLDER]  # MaxMind license key
      AccountID: [PLACEHOLDER]  # MaxMind account ID
      DBFolder: ~/.msticpy/GeoLite2  # Local folder for database
```

#### IPStackLookup

The `IPStackLookup` class provides geolocation lookup using the IPStack API.

##### Key Features

- Online API service (requires API key)
- Returns location, country, city, and other geolocation information
- Premium features available with paid accounts

##### Configuration

```yaml
DataProviders:
  IPStack:
    Args:
      AuthKey: [PLACEHOLDER]  # IPStack API key
```

Sources: [msticpy/context/geoip.py:66-196](), [msticpy/context/geoip.py:199-424](), [msticpy/context/geoip.py:427-916]()

### Whois and ASN Lookups

The `ip_utils` module provides functions for IP Whois and ASN lookups.

#### Key Features

- IP address Whois information lookup
- Autonomous System Number (ASN) details lookup
- Support for both single IPs and bulk lookups
- Integration with pandas DataFrames

#### Example Functions

| Function | Description |
|----------|-------------|
| `ip_whois()` | Retrieves Whois information for an IP address |
| `get_asn_details()` | Gets details about an ASN from its number |
| `get_asn_from_name()` | Finds ASNs that match a name |
| `get_asn_from_ip()` | Gets the ASN that an IP belongs to |

Sources: [msticpy/context/ip_utils.py:98-162](), [msticpy/context/ip_utils.py:451-507](), [msticpy/context/ip_utils.py:510-567]()

## Authentication and Configuration

MSTICPy provides a unified approach to authentication and configuration for third-party services. Configuration details are primarily stored in the `msticpyconfig.yaml` file.

### Configuration Structure

```mermaid
graph TD
    Config["msticpyconfig.yaml"] -->|"Defines"| DataProvs["DataProviders Section"]
    Config -->|"Defines"| TIProvs["TIProviders Section"]
    
    DataProvs -->|"Contains"| SplunkCfg["Splunk Config"]
    DataProvs -->|"Contains"| CbrCfg["Cybereason Config"]
    DataProvs -->|"Contains"| GeoIpCfg["GeoIP Config"]
    DataProvs -->|"Contains"| IPStackCfg["IPStack Config"]
    
    TIProvs -->|"Contains"| VTCfg["VirusTotal Config"]
    TIProvs -->|"Contains"| OtherTICfg["Other TI Config"]
    
    SplunkCfg -->|"Has"| SPArgs["Args Section"]
    CbrCfg -->|"Has"| CBRArgs["Args Section"]
    VTCfg -->|"Has"| VTArgs["Args Section"]
    VTCfg -->|"Has"| VTPrimary["Primary Flag"]
    
    SPArgs -->|"Contains"| SPParams["host, port, username, password"]
    CBRArgs -->|"Contains"| CBRParams["tenant_id, client_id, client_secret"]
    VTArgs -->|"Contains"| VTParams["AuthKey"]
```

Sources: [msticpy/common/provider_settings.py](), [docs/source/data_acquisition/SplunkProvider.rst:32-92]()

### Credential Management

MSTICPy supports several methods for managing credentials securely:

1. **Direct in config file** - Not recommended for production
2. **Environment variables** - More secure than config file
3. **Azure Key Vault** - Recommended for production environments

#### Azure Key Vault Integration

To store credentials in Azure Key Vault:

```yaml
DataProviders:
  Splunk:
    Args:
      host: splunk_host
      port: '8089'
      username: splunk_user
      password:
        KeyVault:
          Secret: splunk-password-secret
          Vault: my-key-vault
```

Sources: [msticpy/auth/azure_auth.py:36-128]()

## Summary

MSTICPy provides robust integration with third-party security products through a consistent framework. These integrations can be categorized into:

1. **Security Platform Data Providers** - Splunk and Cybereason drivers for data acquisition
2. **Threat Intelligence Services** - VirusTotal and other TI providers for threat context
3. **IP and Domain Enrichment Services** - GeoIP and Whois services for enriching network entities

All of these integrations are configurable through the `msticpyconfig.yaml` file, with support for secure credential management through Azure Key Vault.

---

# Page: Mordor Data Provider

# Mordor Data Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/notebooks/MordorData.ipynb](docs/notebooks/MordorData.ipynb)
- [msticpy/data/drivers/mordor_driver.py](msticpy/data/drivers/mordor_driver.py)
- [tests/data/drivers/test_mordor_driver.py](tests/data/drivers/test_mordor_driver.py)
- [tests/testdata/mordor/mordor_cache.json](tests/testdata/mordor/mordor_cache.json)

</details>



## Overview

The Mordor Data Provider is a specialized component within MSTICPy that enables security analysts to access pre-recorded security event datasets from the OTRF Security-Datasets repository. These datasets simulate various attack techniques mapped to the MITRE ATT&CK framework, allowing analysts to test detection rules and develop security analytics without needing complex lab environments.

As part of MSTICPy's [Data Acquisition System](#3), the Mordor provider integrates seamlessly with other data sources, offering a consistent interface for querying, searching, and retrieving datasets as pandas DataFrames.

## Architecture

```mermaid
classDiagram
    class DriverBase {
        <<abstract>>
        +connect(connection_str)
        +query(query, query_source)
        +query_with_results(query)
    }
    
    class MordorDriver {
        -mitre_techniques: DataFrame
        -mitre_tactics: DataFrame
        -mordor_data: Dict[str, MordorEntry]
        -mdr_idx_tech: Dict[str, Set[str]]
        -mdr_idx_tact: Dict[str, Set[str]]
        +connect()
        +query(query)
        +search_queries(search)
        +driver_queries
    }
    
    class MordorEntry {
        +title: str
        +id: str
        +description: str
        +files: List
        +attack_mappings: List
        +get_file_paths()
    }
    
    class MitreAttack {
        +technique: str
        +tactics: List
        +technique_name
        +tactics_full
    }
    
    class QueryProvider {
        -_query_provider: DriverBase
        +connect()
        +list_queries()
        +search_queries()
    }
    
    DriverBase <|-- MordorDriver : extends
    MordorDriver --> MordorEntry : contains
    MordorDriver --> MitreAttack : uses
    QueryProvider --> MordorDriver : uses
```

Key components:
- `MordorDriver`: Core implementation that inherits from the abstract `DriverBase` class
- `MordorEntry`: Container for dataset metadata including title, description, and MITRE mappings
- `MitreAttack`: Helper class that maps datasets to MITRE techniques and tactics
- Integration with `QueryProvider` provides a consistent interface for users

Sources: [msticpy/data/drivers/mordor_driver.py:55-102](), [msticpy/data/drivers/mordor_driver.py:281-415](), [msticpy/data/drivers/mordor_driver.py:446-526]()

## Data Flow

```mermaid
flowchart TD
    User["User"] -->|"QueryProvider('Mordor')"| QP["QueryProvider"]
    QP -->|"connect()"| MD["MordorDriver"]
    
    MD -->|"_get_mitre_categories()"| MITRE["MITRE ATT&CK Data"]
    MD -->|"_GET_MORDOR_METADATA()"| Meta["Mordor Metadata"]
    
    MITRE -->|"Cache"| MCache["MITRE Cache Files"]
    Meta -->|"Cache"| MDCache["Mordor Cache"]
    
    User -->|"list_queries()"| QP
    User -->|"search_queries(term)"| QP
    User -->|"query_path.query_name()"| QP
    
    QP -->|"driver_queries"| MD
    QP -->|"search_queries()"| MD
    QP -->|"query()"| MD
    
    MD -->|"download_mdr_file()"| Download["Download ZIP"]
    Download -->|"Extract JSON/CSV"| Parse["Parse Files"]
    Parse -->|"pd.DataFrame"| DF["DataFrame Result"]
    
    Download -->|"Optional"| FileCache["File Cache"]
    
    DF --> User
```

The data flow process:
1. When connected, the driver fetches MITRE ATT&CK data and Mordor metadata from GitHub
2. This data is cached locally to improve performance
3. When a dataset is requested, the driver downloads the corresponding ZIP file
4. Files within the ZIP are extracted and converted to pandas DataFrames
5. Downloaded files can be cached for future use

Sources: [msticpy/data/drivers/mordor_driver.py:84-120](), [msticpy/data/drivers/mordor_driver.py:123-184](), [msticpy/data/drivers/mordor_driver.py:710-814]()

## Dataset Structure

```mermaid
flowchart TD
    MordorEntry["MordorEntry"] -->|"contains"| Meta["Metadata
    - title
    - id
    - description
    - platform"]
    
    MordorEntry -->|"contains"| FilePaths["File Paths
    - file_type
    - file_path
    - relative_path"]
    
    MordorEntry -->|"contains"| ATT_CK["ATT&CK Mappings
    - technique
    - sub-technique
    - tactics"]
    
    FilePaths -->|"points to"| ZipFile["ZIP File on GitHub"]
    ZipFile -->|"contains"| DataFiles["JSON/CSV Files"]
    
    ATT_CK -->|"references"| Techniques["MITRE Techniques"]
    ATT_CK -->|"references"| Tactics["MITRE Tactics"]
    
    DataFiles -->|"converted to"| DataFrame["pandas DataFrame"]
```

Each dataset is represented by a `MordorEntry` object containing:
- Metadata (title, ID, description, platform)
- File paths pointing to ZIP files hosted on GitHub
- MITRE ATT&CK mappings linking to techniques and tactics

The file paths follow a hierarchical structure based on platform, tactic, and data type. For example:
```
atomic/windows/credential_access/host/empire_mimikatz_logonpasswords.zip
```

Sources: [msticpy/data/drivers/mordor_driver.py:446-526](), [tests/testdata/mordor/mordor_cache.json:1-50]()

## Key Features

### Hierarchical Query Structure

Datasets are accessed through a hierarchical path structure:

```
[provider].[category].[platform].[tactic].[datatype].[dataset_name]
```

Example: `mordor.atomic.windows.credential_access.host.empire_mimikatz_logonpasswords`

### MITRE ATT&CK Integration

The provider maintains two key DataFrames:
- `mitre_techniques`: Contains technique IDs, names, and descriptions
- `mitre_tactics`: Contains tactic IDs, names, and descriptions

These enable mapping between datasets and MITRE ATT&CK, allowing users to search for datasets by technique or tactic.

### Caching System

The provider implements a multi-level caching system:

| Cache Type | Content | File | Expiration |
|------------|---------|------|------------|
| MITRE Techniques | Technique data | `mitre_tech_cache.pkl` | 30 days |
| MITRE Tactics | Tactic data | `mitre_tact_cache.pkl` | 30 days |
| Mordor Metadata | Dataset metadata | `mordor_cache.json` | 30 days |
| Dataset Files | Downloaded files | ZIP files in cache folder | Controlled by `use_cached` |

This caching improves performance by reducing redundant downloads and processing.

Sources: [msticpy/data/drivers/mordor_driver.py:47-49](), [msticpy/data/drivers/mordor_driver.py:597-677](), [msticpy/data/drivers/mordor_driver.py:939-944]()

## Usage Examples

### Basic Usage

```python
from msticpy.data import QueryProvider

# Initialize and connect
mordor = QueryProvider("Mordor")
mordor.connect()

# List available datasets
datasets = mordor.list_queries()
print(datasets[:5])  # Show first 5 datasets

# Retrieve a dataset
df = mordor.atomic.windows.credential_access.host.empire_mimikatz_logonpasswords()
```

### Query Parameters

The provider supports several parameters when querying datasets:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_cached` | bool | `True` | Use locally cached files if available |
| `save_folder` | str | `"."` | Directory to save downloaded files |
| `silent` | bool | `False` | Suppress output messages |

Example with parameters:
```python
df = mordor.atomic.windows.credential_access.host.empire_mimikatz_logonpasswords(
    use_cached=True,
    save_folder="./mordor_data",
    silent=True
)
```

### Searching for Datasets

```python
# Simple search
aws_datasets = mordor.search_queries("AWS")

# AND search (both terms must match)
empire_cred = mordor.search_queries("Empire + Credential")

# OR search (either term can match)
empire_or_ps = mordor.search_queries("Empire, PowerShell")
```

### Getting Dataset Information

To view detailed information about a dataset without downloading it, use the `"?"` parameter:

```python
mordor.atomic.windows.credential_access.host.empire_mimikatz_logonpasswords("?")
```

This displays metadata including the Mordor ID, description, and MITRE mappings.

Sources: [docs/notebooks/MordorData.ipynb:30-108](), [docs/notebooks/MordorData.ipynb:293-486](), [docs/notebooks/MordorData.ipynb:572-637]()

## Implementation Details

### MordorDriver Class

The `MordorDriver` class inherits from `DriverBase` and implements the required methods:

```python
class MordorDriver(DriverBase):
    """Mordor data driver."""

    def __init__(self, **kwargs):
        # Initialize core attributes
        self.mitre_techniques: pd.DataFrame  # MITRE techniques
        self.mitre_tactics: pd.DataFrame     # MITRE tactics  
        self.mordor_data: Dict[str, MordorEntry]  # Dataset metadata
        self.mdr_idx_tech: Dict[str, Set[str]]  # Technique-to-dataset index
        self.mdr_idx_tact: Dict[str, Set[str]]  # Tactic-to-dataset index
        # ...

    def connect(self, connection_str: Optional[str] = None, **kwargs):
        # Fetch MITRE data and Mordor metadata
        # Build indexes for efficient searching
        # ...

    def query(self, query: str, query_source: QuerySource = None, **kwargs):
        # Download and process dataset based on query (file URI)
        # Return resulting DataFrame
        # ...

    def search_queries(self, search: str) -> Iterable[str]:
        # Search for datasets matching criteria
        # ...
```

Key methods:
- `connect()`: Fetches MITRE data and Mordor metadata
- `query()`: Downloads and processes dataset files
- `search_queries()`: Searches for datasets matching criteria
- `driver_queries`: Property returning available queries

Sources: [msticpy/data/drivers/mordor_driver.py:55-268]()

### Download and Processing Functions

The `download_mdr_file` function is responsible for acquiring and processing dataset files:

```python
def download_mdr_file(
    file_uri: str, use_cached: bool = True, save_folder: str = ".", silent: bool = False
) -> pd.DataFrame:
    """Download data file from Mordor."""
    # Implementation:
    # 1. Check for cached file if use_cached=True
    # 2. If not found or use_cached=False, download ZIP file
    # 3. Extract contents (JSON or CSV files)
    # 4. Convert to pandas DataFrame
    # 5. Return DataFrame
```

The extraction process handles both JSON and CSV files:

```python
def _extract_zip_file_to_df(
    zip_file: ZipFile,
    file_name: str,
    use_cached: bool = True,
    save_folder: str = ".",
    silent: bool = False,
) -> pd.DataFrame:
    """Extract from zip and parse json file to DataFrame."""
    # Implementation:
    # 1. Extract file from ZIP
    # 2. If JSON, use pd.read_json with lines=True
    # 3. If CSV, use pd.read_csv
    # 4. Return resulting DataFrame
```

Sources: [msticpy/data/drivers/mordor_driver.py:710-766](), [msticpy/data/drivers/mordor_driver.py:769-814]()

### Interactive Browser

MSTICPy includes a `MordorBrowser` class for interactive exploration of datasets:

```python
from msticpy.vis.mordor_browser import MordorBrowser

# Initialize the browser
browser = MordorBrowser()
```

The browser provides a graphical interface with:
- Dataset filtering by text, technique, or tactic
- Metadata display including MITRE mappings
- File path listings
- Dataset preview and download functionality

Sources: [docs/notebooks/MordorData.ipynb:638-747]()

## Conclusion

The Mordor Data Provider offers a valuable resource for security analysts using MSTICPy, providing easy access to pre-recorded security datasets mapped to MITRE ATT&CK techniques. Its integration with MSTICPy's data acquisition system, intuitive hierarchical query structure, and efficient caching mechanisms make it a powerful tool for security research, testing, and training.

---

# Page: Threat Intelligence System

# Threat Intelligence System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/data_acquisition/TIProviders.rst](docs/source/data_acquisition/TIProviders.rst)
- [msticpy/auth/azure_auth.py](msticpy/auth/azure_auth.py)
- [msticpy/context/azure/azure_data.py](msticpy/context/azure/azure_data.py)
- [msticpy/context/contextlookup.py](msticpy/context/contextlookup.py)
- [msticpy/context/geoip.py](msticpy/context/geoip.py)
- [msticpy/context/ip_utils.py](msticpy/context/ip_utils.py)
- [msticpy/context/lookup.py](msticpy/context/lookup.py)
- [msticpy/context/provider_base.py](msticpy/context/provider_base.py)
- [msticpy/context/tilookup.py](msticpy/context/tilookup.py)
- [msticpy/context/tiproviders/__init__.py](msticpy/context/tiproviders/__init__.py)
- [msticpy/context/tiproviders/binaryedge.py](msticpy/context/tiproviders/binaryedge.py)
- [msticpy/context/vtlookupv3/vtfile_behavior.py](msticpy/context/vtlookupv3/vtfile_behavior.py)
- [msticpy/context/vtlookupv3/vtlookup.py](msticpy/context/vtlookupv3/vtlookup.py)
- [msticpy/context/vtlookupv3/vtlookupv3.py](msticpy/context/vtlookupv3/vtlookupv3.py)
- [msticpy/data/drivers/cybereason_driver.py](msticpy/data/drivers/cybereason_driver.py)
- [msticpy/resources/mpconfig_defaults.yaml](msticpy/resources/mpconfig_defaults.yaml)
- [tests/context/test_tiproviders.py](tests/context/test_tiproviders.py)
- [tests/data/drivers/test_cybereason_driver.py](tests/data/drivers/test_cybereason_driver.py)
- [tests/msticpyconfig-test.yaml](tests/msticpyconfig-test.yaml)
- [tests/testdata/msticpyconfig.yaml](tests/testdata/msticpyconfig.yaml)

</details>



The Threat Intelligence System in MSTICPy provides a unified interface for querying multiple threat intelligence (TI) sources for information about indicators of compromise (IoCs). This system enables security analysts to enrich their investigation data with threat intelligence from various providers, helping to identify known malicious entities and assess the severity of potential threats.

## Overview

The Threat Intelligence System allows users to query a range of threat intelligence providers using a consistent interface. It supports various IoC types including IP addresses, domain names, URLs, and file hashes. The system is designed to handle both individual IoC lookups and batch processing of multiple indicators.

```mermaid
graph TD
    subgraph "TI System"
        TI["TILookup Class"]
        TI --> Providers["TI Providers"]
        TI --> Results["Results Processing"]
        
        Providers --> VT["VirusTotal"]
        Providers --> OTX["AlienVault OTX"]
        Providers --> XF["IBM XForce"]
        Providers --> GN["GreyNoise"]
        Providers --> MS["Azure Sentinel TI"]
        Providers --> Tor["Tor Exit Nodes"]
        Providers --> Other["Other Providers..."]
        
        Results --> Browser["TI Browser"]
        Results --> Dataframe["Pandas DataFrame"]
    end
    
    User[Security Analyst] -->|Uses| TI
    Input["Investigation Data<br>IoCs"] -->|Feeds| TI
    TI -->|Enriches| Output["Enriched Data"]
```

Sources: [msticpy/context/tilookup.py](), [msticpy/context/tiproviders/__init__.py]()

## Architecture

The Threat Intelligence System is structured around the `TILookup` class, which serves as the main interface for users. This class manages a collection of provider instances, each communicating with a specific threat intelligence service. The system uses a provider-based architecture that allows easy extension with new threat intelligence sources.

```mermaid
classDiagram
    class Lookup {
        <<abstract>>
        +PROVIDERS: dict
        +PACKAGE: str
        +lookup_item()
        +lookup_items()
    }
    
    class TILookup {
        +lookup_ioc()
        +lookup_iocs()
        +lookup_iocs_sync()
        +browse_results()
        +add_provider()
        +available_providers
        +provider_status
    }
    
    class Provider {
        <<abstract>>
        +lookup_item()
        +is_supported_type()
        +resolve_item_type()
    }
    
    class HttpTIProvider {
        +lookup_item()
        +parse_results()
    }
    
    class TIProvider {
        +lookup_item()
        +parse_results()
    }
    
    class ConcreteProviders {
        VirusTotal
        OTX
        XForce
        GreyNoise
        AzSTI
        ...
    }
    
    Lookup <|-- TILookup
    Provider <|-- HttpTIProvider
    Provider <|-- TIProvider
    HttpTIProvider <|-- ConcreteProviders
    TIProvider <|-- ConcreteProviders
    TILookup o-- Provider
```

Sources: [msticpy/context/tilookup.py](), [msticpy/context/lookup.py](), [msticpy/context/provider_base.py](), [msticpy/context/tiproviders/ti_provider_base.py](), [msticpy/context/tiproviders/ti_http_provider.py]()

### Key Components

#### TILookup Class

The `TILookup` class is the central component of the Threat Intelligence System. It provides methods for looking up individual IoCs (`lookup_ioc()`) and collections of IoCs (`lookup_iocs()`), and manages a collection of provider instances.

Key features:
- Managing primary and secondary providers
- Parallelized IoC lookups across multiple providers 
- Result caching to avoid duplicate requests
- Results browsing with visualization

Sources: [msticpy/context/tilookup.py]()

#### Provider Classes

The system uses a hierarchy of provider classes:

1. **Provider**: Abstract base class for all providers
2. **HttpTIProvider**: Base class for HTTP-based threat intelligence providers
3. **TIProvider**: Base class for other types of threat intelligence providers
4. **Concrete Provider Classes**: Implementation classes for specific threat intelligence sources

These classes handle:
- Communication with threat intelligence sources
- Authentication and rate limiting
- Result parsing and normalization
- IoC type validation and preprocessing

Sources: [msticpy/context/provider_base.py](), [msticpy/context/tiproviders/ti_provider_base.py](), [msticpy/context/tiproviders/ti_http_provider.py]()

## Provider Ecosystem

The Threat Intelligence System supports a wide range of built-in providers and can be extended with custom implementations.

```mermaid
graph LR
    subgraph "Provider Types"
        HTTP["HTTP-based Providers"]
        Other["Other Providers"]
    end
    
    subgraph "Commercial Providers"
        HTTP --> VT["VirusTotal"]
        HTTP --> XF["IBM XForce"]
        HTTP --> OTX["AlienVault OTX"]
        HTTP --> RiskIQ["RiskIQ"]
        HTTP --> IntSights["IntSights"]
    end
    
    subgraph "Free/Community Providers"
        HTTP --> GN["GreyNoise"]
        HTTP --> CrowdSec["CrowdSec"]
        HTTP --> IPQS["IPQualityScore"]
        HTTP --> AbuseIPDB["AbuseIPDB"]
        HTTP --> BE["BinaryEdge"]
    end
    
    subgraph "Platform Providers"
        HTTP --> AzSTI["Azure Sentinel TI"]
    end
    
    subgraph "Specialty Providers"
        Other --> Tor["Tor Exit Nodes"]
        Other --> OPR["OpenPageRank"]
    end
```

Sources: [msticpy/context/tiproviders/__init__.py](), [msticpy/resources/mpconfig_defaults.yaml]()

### Supported Providers

The system includes the following built-in providers:

| Provider | Type | Description | IoC Types Supported |
|----------|------|-------------|---------------------|
| VirusTotal | Commercial | Virus scanning service | IP, URL, Domain, File Hash |
| AlienVault OTX | Commercial | Open Threat Exchange | IP, URL, Domain, File Hash |
| IBM XForce | Commercial | Threat intelligence | IP, URL, Domain, File Hash |
| GreyNoise | Free/Commercial | Internet noise analysis | IP |
| Azure Sentinel TI | Platform | Microsoft Sentinel threat intelligence | IP, URL, Domain, File Hash |
| Tor Exit Nodes | Free | List of Tor exit nodes | IP |
| RiskIQ | Commercial | Threat intelligence | IP, URL, Domain |
| IntSights | Commercial | Threat intelligence | IP, URL, Domain, File Hash |
| OpenPageRank | Free | Domain reputation | Domain |
| CrowdSec | Free | Crowdsourced threat intelligence | IP |
| AbuseIPDB | Free/Commercial | IP abuse database | IP |
| IPQualityScore | Free/Commercial | IP reputation | IP |
| BinaryEdge | Free/Commercial | Attack surface monitoring | IP |

Sources: [msticpy/context/tiproviders/__init__.py](), [docs/source/data_acquisition/TIProviders.rst]()

## Data Flow

When a user performs a threat intelligence lookup, the data flows through the system as follows:

```mermaid
sequenceDiagram
    participant U as User
    participant TIL as TILookup
    participant PP as PreProcessor
    participant P as Providers
    participant API as TI APIs
    participant DF as DataFrame
    
    U->>TIL: lookup_ioc(ioc="malicious.com")
    TIL->>PP: preprocess_observable()
    PP-->>TIL: SanitizedObservable
    
    loop For each provider
        TIL->>P: lookup_item()
        P->>API: API request
        API-->>P: API response
        P->>P: parse_results()
        P-->>TIL: Lookup result
    end
    
    TIL->>DF: Create/update DataFrame
    DF-->>U: Return results DataFrame
```

Sources: [msticpy/context/tilookup.py](), [msticpy/context/lookup.py](), [msticpy/context/provider_base.py]()

## Configuration

To use the Threat Intelligence System, you need to configure the providers in the `msticpyconfig.yaml` file. Most providers require an API key or other credentials to access their services.

### Example Configuration

```yaml
TIProviders:
  OTX:
    Args:
      AuthKey: "<your-api-key>"
    Primary: True
    Provider: "OTX"
  VirusTotal:
    Args:
      AuthKey: "<your-api-key>"
      UseVT3PrivateAPI: False
    Primary: True
    Provider: "VirusTotal"
  XForce:
    Args:
      ApiID: "<your-api-id>"
      AuthKey: "<your-api-key>"
    Primary: False
    Provider: "XForce"
  AzureSentinel:
    Args:
      WorkspaceID: "<workspace-id>"
      TenantID: "<tenant-id>"
    Primary: True
    Provider: "AzSTI"
```

Sources: [msticpy/resources/mpconfig_defaults.yaml](), [tests/msticpyconfig-test.yaml]()

### Authentication Options

The system supports multiple ways to securely store and retrieve authentication credentials:

1. **Direct entry**: API keys stored directly in the configuration file (not recommended for production)
2. **Environment variables**: API keys stored in environment variables and referenced in the configuration
3. **Key Vault**: API keys stored in Azure Key Vault and retrieved securely

Example using environment variables:
```yaml
VirusTotal:
  Args:
    AuthKey:
      EnvironmentVar: "VIRUSTOTAL_AUTH"
  Primary: True
  Provider: "VirusTotal"
```

Sources: [msticpy/resources/mpconfig_defaults.yaml](), [tests/testdata/msticpyconfig.yaml]()

## Usage Examples

### Looking up a single IoC

```python
# Create a TILookup instance
ti_lookup = mp.TILookup()

# Look up a single IoC
result = ti_lookup.lookup_ioc(ioc="malicious.com")

# Or using entity pivot functions
result = IpAddress.tilookup_ip("10.20.30.40")
```

### Looking up multiple IoCs

```python
# Using a list
ips = ['10.20.30.40', '40.50.60.70', '90.80.70.60']
results_df = ti_lookup.lookup_iocs(data=ips)

# Using a DataFrame
ioc_df = pd.DataFrame({
    'ip_column': ['10.20.30.40', '40.50.60.70'],
    'type_column': ['ipv4', 'ipv4']
})
results_df = ti_lookup.lookup_iocs(data=ioc_df, ioc_col='ip_column', ioc_type_col='type_column')
```

### Browsing results

```python
# Browse all results
ti_lookup.browse_results(results_df)

# Filter by severity
ti_lookup.browse_results(results_df, severities=["high", "warning"])
```

Sources: [docs/source/data_acquisition/TIProviders.rst]()

## Integration with Other MSTICPy Components

The Threat Intelligence System integrates with other MSTICPy components to provide a seamless experience for security analysts:

1. **Entity System**: Pivot functions from entities (IpAddress, Url, Domain, FileHash) can invoke TI lookups
2. **Data Acquisition System**: Enriches data retrieved from security data sources
3. **Notebook Integration**: Works within the Jupyter notebook environment for interactive analysis

```mermaid
graph TD
    subgraph "MSTICPy Components"
        TI["Threat Intelligence System"]
        
        DataAcq["Data Acquisition System"]
        DataAcq -->|Provides Data To| TI
        
        Entity["Entity System"]
        Entity -->|Uses Pivot Functions| TI
        
        Pivot["Pivot Functions"]
        Pivot -->|Invoke| TI
        
        Viz["Visualization Tools"]
        TI -->|Feeds| Viz
    end
    
    subgraph "External Systems"
        TISources["TI Sources<br>(VirusTotal, OTX, etc)"]
    end
    
    TI <-->|Queries| TISources
```

Sources: [msticpy/context/tilookup.py](), [docs/source/data_acquisition/TIProviders.rst]()

## Extending the System

The Threat Intelligence System can be extended with custom providers by following these steps:

1. Create a new provider class that inherits from `HttpTIProvider` or `TIProvider`
2. Implement the required methods, particularly `lookup_item()` and `parse_results()`
3. Register the provider with `TILookup` using `add_provider()`

### Example: Creating a Custom Provider

```python
from msticpy.context.tiproviders.ti_http_provider import HttpTIProvider

class MyCustomProvider(HttpTIProvider):
    PROVIDER_NAME = "MyCustomProvider"
    _BASE_URL = "https://api.mycustomprovider.com/"
    
    _QUERIES = {
        "ipv4": APILookupParams(
            path="lookup/ip/{observable}",
            headers={"Authorization": "Bearer {AuthKey}"}
        )
    }
    
    def parse_results(self, response):
        # Process and return the results
        if not response or "RawResult" not in response:
            return False, ResultSeverity.information, "No data"
        
        # Process successful response
        return True, ResultSeverity.information, {"details": response["RawResult"]}
```

Sources: [msticpy/context/tiproviders/binaryedge.py](), [msticpy/context/tiproviders/ti_http_provider.py]()

## Conclusion

The Threat Intelligence System in MSTICPy provides a powerful, extensible framework for integrating threat intelligence into security investigations. By supporting multiple providers and IoC types, it enables analysts to quickly assess potential threats and make informed decisions.

For related systems, see:
- [IP and Domain Enrichment](#4.1) for additional enrichment capabilities
- [Pivot Functions](#4.2) for entity-centric analysis
- [Entity Data Model](#2.2) for information about the entity system

---

# Page: IP and Domain Enrichment

# IP and Domain Enrichment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msticpy/auth/azure_auth.py](msticpy/auth/azure_auth.py)
- [msticpy/context/azure/azure_data.py](msticpy/context/azure/azure_data.py)
- [msticpy/context/contextlookup.py](msticpy/context/contextlookup.py)
- [msticpy/context/geoip.py](msticpy/context/geoip.py)
- [msticpy/context/ip_utils.py](msticpy/context/ip_utils.py)
- [msticpy/context/lookup.py](msticpy/context/lookup.py)
- [msticpy/context/provider_base.py](msticpy/context/provider_base.py)
- [msticpy/context/tilookup.py](msticpy/context/tilookup.py)
- [msticpy/context/vtlookupv3/vtfile_behavior.py](msticpy/context/vtlookupv3/vtfile_behavior.py)
- [msticpy/context/vtlookupv3/vtlookup.py](msticpy/context/vtlookupv3/vtlookup.py)
- [msticpy/context/vtlookupv3/vtlookupv3.py](msticpy/context/vtlookupv3/vtlookupv3.py)
- [msticpy/data/drivers/cybereason_driver.py](msticpy/data/drivers/cybereason_driver.py)
- [tests/data/drivers/test_cybereason_driver.py](tests/data/drivers/test_cybereason_driver.py)

</details>



This page documents the IP address and domain enrichment capabilities in MSTICPy. These features allow security analysts to enrich IP addresses and domain names with additional context such as geolocation, whois information, and autonomous system number (ASN) details. For information about Threat Intelligence lookups, see [Threat Intelligence System](#4) and [Pivot Functions](#4.2).

## Overview

MSTICPy provides several utilities for IP address and domain name enrichment that add valuable context during security investigations. These features help analysts understand:

- The geographical location of IP addresses
- Who owns an IP address or domain
- Network information like ASN details
- Domain name resolution and validation

These enrichment capabilities work both standalone and integrate tightly with MSTICPy's entity system and pivot functions.

## IP and Domain Enrichment Architecture

The following diagram shows the main components of the IP and Domain enrichment system and how they relate to other MSTICPy components:

```mermaid
graph TD
    subgraph "User Interface"
        Notebook["Jupyter Notebook"]
        PivotFunc["Pivot Functions<br/>IpAddress.util.*<br/>Domain.util.*"]
    end
    
    subgraph "IP Enrichment"
        IPUtils["ip_utils.py<br/>IP Address Utilities"]
        WhoisLookup["ip_whois()<br/>get_whois_df()"]
        GetASN["get_asn_details()<br/>get_asn_from_ip()"]
        IPType["get_ip_type()"]
    end
    
    subgraph "GeoIP Services"
        GeoIPBase["GeoIpLookup<br/>(abstract base class)"]
        GeoLite["GeoLiteLookup<br/>(MaxMind GeoLite2)"]
        IPStack["IPStackLookup<br/>(IPStack API)"]
        
        GeoIPBase --> GeoLite
        GeoIPBase --> IPStack
    end
    
    subgraph "Domain Enrichment"
        DomainUtils["Domain Utilities<br/>- DNS Resolution<br/>- Domain Validation"]
    end
    
    subgraph "Entity System"
        IpEntity["IpAddress Entity"]
        DomainEntity["Domain Entity"]
        GeoEntity["GeoLocation Entity"]
    end
    
    Notebook --> PivotFunc
    PivotFunc --> IPUtils
    PivotFunc --> DomainUtils
    
    IPUtils --> WhoisLookup
    IPUtils --> GetASN
    IPUtils --> IPType
    IPUtils --> GeoIPBase
    
    IPUtils --> IpEntity
    DomainUtils --> DomainEntity
    GeoIPBase --> GeoEntity
    
    IpEntity --> GeoEntity
```

Sources: [msticpy/context/ip_utils.py](), [msticpy/context/geoip.py](), [msticpy/datamodel/entities.py]()

## IP Address Enrichment

### IP Address Type Identification

The `get_ip_type` function in `ip_utils.py` identifies the type of an IP address, such as:

- Public
- Private
- Multicast
- Loopback
- Reserved
- Link Local

This helps analysts quickly determine the network scope of an IP address.

Sources: [msticpy/context/ip_utils.py:228-272]()

### GeoIP Lookup

MSTICPy provides two implementations for IP geolocation:

1. **GeoLiteLookup** - Uses MaxMind's GeoLite2 database (downloadable)
2. **IPStackLookup** - Uses the IPStack web service (API key required)

Both services inherit from an abstract `GeoIpLookup` base class and provide information such as:

- Country/region code and name
- City name
- Latitude and longitude coordinates
- ASN (for some services)

```mermaid
classDiagram
    class GeoIpLookup {
        <<abstract>>
        +lookup_ip(ip_address, ip_addr_list, ip_entity)
        +df_lookup_ip(data, column)
        +lookup_ips(data, column)
        +print_license()
    }
    
    class IPStackLookup {
        -_api_key: str
        -bulk_lookup: bool
        +lookup_ip(ip_address, ip_addr_list, ip_entity)
        -_submit_request(ip_list)
        -_lookup_ip_list(ip_list)
    }
    
    class GeoLiteLookup {
        -_api_key: str
        -_account_id: str
        -_db_folder: str
        -_reader: GeoIP2Reader
        +lookup_ip(ip_address, ip_addr_list, ip_entity)
        -_check_and_update_db()
        -_download_and_extract_archive()
        -close()
    }
    
    GeoIpLookup <|-- IPStackLookup
    GeoIpLookup <|-- GeoLiteLookup
```

Sources: [msticpy/context/geoip.py:66-107](), [msticpy/context/geoip.py:199-422](), [msticpy/context/geoip.py:427-866]()

### IP WHOIS Lookup

The `ip_whois` function retrieves WHOIS information for IP addresses, including:

- ASN (Autonomous System Number) 
- Network range
- Organization information
- Registration details

```python
# Example usage
from msticpy.context.ip_utils import ip_whois

# Look up a single IP address
whois_results = ip_whois("40.76.4.15")

# Look up multiple IP addresses
ip_list = ["40.76.4.15", "40.112.72.205"]
multi_whois_results = ip_whois(ip_list)
```

The function can return results as either a Pandas DataFrame (for multiple IPs) or a dictionary (for a single IP).

Sources: [msticpy/context/ip_utils.py:451-507]()

MSTICPy also provides methods to get specific ASN information:

- `get_asn_details(asns)` - Gets details about specific ASNs
- `get_asn_from_ip(ip)` - Gets the ASN that an IP address belongs to
- `get_asn_from_name(name)` - Searches for ASNs by organization name

Sources: [msticpy/context/ip_utils.py:510-567]()

### Working with IP Entities

MSTICPy provides the `convert_to_ip_entities` function to convert IP address strings to `IpAddress` entities with optional geolocation enrichment:

```python
from msticpy.context.ip_utils import convert_to_ip_entities

# Create IP entities from a string with multiple addresses
ip_entities = convert_to_ip_entities("40.76.4.15, 40.112.72.205")

# Create IP entities from a DataFrame column
ip_entities = convert_to_ip_entities(data=my_dataframe, ip_col="IPAddress")
```

Sources: [msticpy/context/ip_utils.py:98-162]()

## Domain Enrichment

Domain enrichment capabilities include:

- DNS resolution
- Domain validation
- WHOIS information retrieval

These capabilities help analysts understand domain ownership, registration details, and associated infrastructure.

## Integration with Threat Intelligence

The IP and domain enrichment utilities integrate with MSTICPy's Threat Intelligence system through the `TILookup` class. This integration allows analysts to:

1. Enrich IP addresses and domains with contextual information
2. Look up the same entities in threat intelligence sources
3. Combine results for comprehensive analysis

```mermaid
graph TD
    subgraph "Investigation Workflow"
        Notebook["Jupyter Notebook"]
        Entity["Security Entity<br/>(IP, Domain, etc.)"]
        EnrichEntity["Enriched Entity<br/>with Context"]
        TIResult["Threat Intelligence<br/>Results"]
        Analysis["Analysis and<br/>Decision Making"]
        
        Notebook --> Entity
        Entity --> EnrichEntity
        EnrichEntity --> TIResult
        TIResult --> Analysis
    end
    
    subgraph "Enrichment System"
        IPUtils["IP Utilities<br/>ip_utils.py"]
        GeoIP["GeoIP Services<br/>geoip.py"]
        DomainUtils["Domain Utilities"]
    end
    
    subgraph "Threat Intelligence System"
        TILookup["TILookup"]
        VT["VirusTotal Provider"]
        OTX["OTX Provider"]
        XForce["XForce Provider"]
        Other["Other TI Providers"]
        
        TILookup --> VT
        TILookup --> OTX
        TILookup --> XForce
        TILookup --> Other
    end
    
    Entity --> IPUtils
    Entity --> DomainUtils
    IPUtils --> GeoIP
    
    EnrichEntity --> TILookup
```

Sources: [msticpy/context/tilookup.py](), [msticpy/context/ip_utils.py](), [msticpy/context/geoip.py]()

## Pivot Functions

The IP and domain enrichment capabilities are exposed through pivot functions on the `IpAddress` and `Domain` entities, making them easy to use in interactive analysis workflows:

```python
# Example IP pivot functions
ip_entity = IpAddress(Address="40.76.4.15")
ip_entity.util.whois()  # Get WHOIS information
ip_entity.util.ip_type()  # Check if public/private/etc.
ip_entity.util.geoip()  # Get geolocation information

# Example Domain pivot functions
domain_entity = Domain(DomainName="microsoft.com")
domain_entity.util.whois()  # Get domain WHOIS information
domain_entity.util.nslookup()  # Perform DNS resolution
```

These pivot functions provide a consistent interface to the underlying enrichment capabilities while handling data conversions and formatting.

Sources: [msticpy/datamodel/entities.py]()

## Usage Examples

### IP Address Geolocation

```python
from msticpy.context.geoip import GeoLiteLookup, IPStackLookup

# Using MaxMind GeoLite2
geo_lite = GeoLiteLookup()
ip_info = geo_lite.lookup_ip(ip_address="40.76.4.15")

# Using IPStack
ipstack = IPStackLookup(api_key="your_api_key")
ip_info = ipstack.lookup_ip(ip_address="40.76.4.15")

# Lookup IPs from a DataFrame
ip_df = pd.DataFrame({"ip": ["40.76.4.15", "40.112.72.205"]})
result_df = geo_lite.df_lookup_ip(ip_df, "ip")
```

### IP WHOIS Lookup

```python
from msticpy.context.ip_utils import ip_whois, get_asn_details

# Get WHOIS info for a single IP
whois_result = ip_whois("40.76.4.15")

# Get WHOIS info for multiple IPs
ip_list = ["40.76.4.15", "40.112.72.205"]
whois_results = ip_whois(ip_list)

# Get details about an ASN
asn_details = get_asn_details("AS8075")  # Microsoft Corporation
```

## Configuration

### GeoIP Configuration

Both GeoIP providers require configuration in the `msticpyconfig.yaml` file:

```yaml
GeoIPLite:
  Args:
    AuthKey: "your_maxmind_api_key"
    AccountID: "your_maxmind_account_id"
    DBFolder: "~/.msticpy/GeoLite2"  # Optional

IPStack:
  Args:
    AuthKey: "your_ipstack_api_key"
```

The GeoLiteLookup provider requires a MaxMind GeoLite2 account and API key to download the database. The IPStackLookup provider requires an IPStack API key.

Sources: [msticpy/context/geoip.py:464-476](), [msticpy/context/geoip.py:223-236]()

## Summary

The IP and domain enrichment capabilities in MSTICPy provide security analysts with powerful tools for adding context to network entities during investigations. These features integrate with MSTICPy's entity system and pivot functions, making them accessible through an intuitive and consistent interface.

Key components include:
- GeoIP lookups through MaxMind GeoLite2 and IPStack
- IP WHOIS and ASN information retrieval
- Domain validation and resolution
- Integration with the Threat Intelligence system

These enrichment capabilities help analysts quickly understand the context of observed network activity, which is essential for effective security investigations.

---

# Page: Pivot Functions

# Pivot Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msticpy/__init__.py](msticpy/__init__.py)
- [msticpy/init/azure_ml_tools.py](msticpy/init/azure_ml_tools.py)
- [msticpy/init/nbinit.py](msticpy/init/nbinit.py)
- [msticpy/init/pivot.py](msticpy/init/pivot.py)
- [msticpy/init/pivot_init/vt_pivot.py](msticpy/init/pivot_init/vt_pivot.py)
- [tests/init/test_azure_ml_tools.py](tests/init/test_azure_ml_tools.py)

</details>



Pivot Functions are a core capability in MSTICPy that enable entity-centric security analysis. They provide a consistent way to "pivot" from one entity (like an IP address, hostname, or file hash) to related information from various data sources, threat intelligence providers, and analysis tools. This page describes the pivot function architecture, how they are loaded and registered, and how to use them in your security investigations.

For information about threat intelligence lookups specifically, see [Threat Intelligence System](#4).

## Architecture Overview

Pivot functions follow an entity-centric design pattern that allows analysts to start with an entity object (like an IP address) and chain operations to discover relationships and context about that entity.

```mermaid
graph TD
    subgraph "Entity Layer"
        Entity["Entity Base Class"]
        Host["Host Entity"]
        IP["IP Address Entity"]
        File["File Entity"]
        Process["Process Entity"]
        Account["Account Entity"]
        URL["URL Entity"]
        Domain["Domain Entity"]
        
        Entity --> Host
        Entity --> IP
        Entity --> File
        Entity --> Process
        Entity --> Account
        Entity --> URL
        Entity --> Domain
    end
    
    subgraph "Pivot Function Layer"
        PivotFunc["Pivot Function System"]
        PivotReg["PivotRegistration"]
        PivotBrowser["PivotBrowser"]
        
        PivotContainers["Pivot Containers"]
        TIPivots["TI Pivots"]
        DataPivots["Data Query Pivots"] 
        UtilPivots["Utility Pivots"]
        CustomPivots["Custom Pivots"]
        
        PivotFunc --> PivotReg
        PivotFunc --> PivotBrowser
        PivotFunc --> PivotContainers
        
        PivotContainers --> TIPivots
        PivotContainers --> DataPivots
        PivotContainers --> UtilPivots
        PivotContainers --> CustomPivots
    end
    
    Host --> PivotContainers
    IP --> PivotContainers
    File --> PivotContainers
    Process --> PivotContainers
    Account --> PivotContainers
    URL --> PivotContainers
    Domain --> PivotContainers
    
    subgraph "Data Sources"
        TI["Threat Intelligence"]
        QueryProviders["Query Providers"]
        GeoIP["GeoIP Services"]
        Whois["Whois Services"]
        VT["VirusTotal"]
        Other["Other Sources..."]
    end
    
    TIPivots --> TI
    TIPivots --> VT
    DataPivots --> QueryProviders
    UtilPivots --> GeoIP
    UtilPivots --> Whois
    CustomPivots --> Other
```

Sources: [msticpy/init/pivot.py:48-450](), [msticpy/init/nbinit.py:489-499]()

## Core Components

The pivot system consists of the following core components:

### Pivot Singleton Class

The `Pivot` class is the central manager for the pivot function system. It's implemented as a singleton, meaning there's only one instance of it at runtime. It handles:

- Loading and registering pivot functions
- Managing timespan settings for time-based queries
- Providing access to various data providers
- Adding custom pivot functions

```mermaid
classDiagram
    class Pivot {
        <<singleton>>
        -_query_time: QueryTime
        -_providers: Dict[str, Any]
        +reload_pivots()
        +add_query_provider(prov: QueryProvider)
        +edit_query_time(timespan: TimeSpan)
        +get_timespan(): TimeSpan
        +add_pivot_function(func, pivot_reg, container)
        +remove_pivot_funcs(entity: str)
        +browse(): PivotBrowser
    }
    
    class PivotRegistration {
        +func_new_name: str
        +input_type: str
        +entity_map: Dict[str, str]
        +func_input_value_arg: str
        +can_iterate: bool
    }
    
    class Entity {
        +__class__
        +property1
        +property2
        +container1.func1()
        +container1.func2()
        +container2.func1()
    }
    
    Pivot --> PivotRegistration : uses
    Pivot --> Entity : attaches functions to
```

Sources: [msticpy/init/pivot.py:50-445]()

### Registration and Association with Entities

Pivot functions are registered and attached to entity classes using the `PivotRegistration` object, which defines:

- The input type the function accepts
- Which entity types and properties it can be used with
- Whether it can be used in iteration
- What container to group it under

Functions are organized into logical containers (like `ti`, `data`, `util`) on each entity class to help organize related functionality.

### Timespan Management

Many pivot functions (especially those that query data sources) require a time range to operate on. The Pivot system maintains a global timespan that is used by default by all pivot functions that need it. Users can:

- Set a default timespan for all pivot functions
- Use the `edit_query_time()` method to display a widget for time range selection
- Override the timespan for individual pivot function calls

## Built-in Pivot Function Types

MSTICPy includes several categories of built-in pivot functions:

| Container | Description | Examples |
|-----------|-------------|----------|
| `ti` | Threat Intelligence lookups | Lookup IP reputation, file hash information |
| `data` | Data query providers | Search for host events, process executions |
| `util` | Utility functions | GeoIP lookups, Whois lookups, DNS resolution |
| `VT` | VirusTotal specific functions | File relationships, domain connections |

Sources: [msticpy/init/pivot.py:164-166](), [msticpy/init/pivot_init/vt_pivot.py:85-99]()

## Initialization and Loading

The pivot function system is initialized as part of MSTICPy's notebook initialization process:

```mermaid
sequenceDiagram
    participant User
    participant NbInit as "msticpy.init_notebook()"
    participant PivotClass as "Pivot singleton"
    participant Entities as "Entity classes"
    participant TIProviders as "TI Providers"
    participant QueryProviders as "Query Providers"
    
    User->>NbInit: import msticpy as mp<br>mp.init_notebook()
    NbInit->>PivotClass: _load_pivot_functions(namespace)
    PivotClass->>PivotClass: reload_pivots()
    PivotClass->>TIProviders: get_provider("TILookup")
    PivotClass->>Entities: add_ioc_queries_to_entities()
    PivotClass->>Entities: register_ti_pivot_providers()
    PivotClass->>Entities: register_pivots()
    PivotClass->>Entities: _load_from_pivot_init()
    
    User->>Entities: entity.ti.lookup_ip()
    Entities->>TIProviders: lookup_ip()
    TIProviders-->>User: Results
    
    User->>Entities: entity.data.list_logons()
    Entities->>QueryProviders: execute_query()
    QueryProviders-->>User: Results
```

Sources: [msticpy/init/nbinit.py:489-499](), [msticpy/init/pivot.py:86-131]()

## Using Pivot Functions

### Entity-Based Access Pattern

Once pivot functions are loaded, they are accessible from entity instances through container attributes. For example:

```
# Create an IP address entity
ip_entity = mp.datamodel.entities.IpAddress(Address="10.0.0.1")

# Use threat intelligence lookup pivot function 
ti_results = ip_entity.ti.lookup_ip()

# Use data query pivot function
logon_events = ip_entity.data.list_logons_by_ip()

# Use utility pivot function
whois_info = ip_entity.util.whois()
```

### VirusTotal Pivot Functions Example

The VirusTotal pivot functions demonstrate how provider-specific pivots are registered with the system. These functions allow you to retrieve relationships between different entities in VirusTotal's data.

```mermaid
graph TD
    subgraph "Entity Types"
        File["File Entity"]
        IP["IP Address Entity"]
        Domain["DNS/Domain Entity"]
        URL["URL Entity"]
    end
    
    subgraph "VirusTotal Pivot Functions"
        direction LR
        
        File --> FP["file.VT
        - bundled_files
        - contacted_domains
        - contacted_ips
        - contacted_urls
        - dropped_files
        - execution_parents
        "]
        
        IP --> IPP["ip.VT
        - communicating_files
        - historical_whois
        - historical_ssl_certificates
        - referrer_files
        - resolutions
        - subdomains
        "]
        
        Domain --> DP["domain.VT
        - communicating_files
        - historical_whois
        - historical_ssl_certificates
        - parent
        - resolutions
        - subdomains
        "]
        
        URL --> UP["url.VT
        - last_serving_ip_address
        - network_location
        - communicating_files
        - contacted_domains
        - contacted_ips
        "]
    end
    
    subgraph "VirusTotal API"
        VT3API["VirusTotal API v3"]
    end
    
    FP --> VT3API
    IPP --> VT3API
    DP --> VT3API
    UP --> VT3API
```

Sources: [msticpy/init/pivot_init/vt_pivot.py:85-222]()

## Creating Custom Pivot Functions

You can add your own pivot functions to entities using the `add_pivot_function` method:

```python
def my_custom_pivot(ip_addr: str) -> pd.DataFrame:
    """Look up information about an IP address."""
    # Your code to look up information
    result_df = pd.DataFrame(...)
    return result_df

# Register the pivot function
pivot = mp.pivot
pivot_reg = mp.PivotRegistration(
    input_type="value",
    entity_map={"IpAddress": "Address"},
    func_input_value_arg="ip_addr",
)
pivot.add_pivot_function(
    my_custom_pivot, 
    pivot_reg=pivot_reg,
    container="custom"
)

# Now the function is available on IP entities
ip = mp.datamodel.entities.IpAddress(Address="10.0.0.1")
result = ip.custom.my_custom_pivot()
```

You can also register multiple pivot functions from a YAML configuration file using the `register_pivot_providers` method.

Sources: [msticpy/init/pivot.py:366-405]()

## Managing Pivot Functions

### Browsing Available Pivot Functions

The `PivotBrowser` class provides a way to explore all available pivot functions:

```python
browser = mp.pivot.browse()
```

This returns a browsable interface to view all registered pivot functions, their parameters, and documentation.

### Setting the Time Range

For time-based pivot functions, you can set the default time range:

```python
# Set a specific time range
mp.pivot.set_timespan(start="2023-01-01", end="2023-01-02")

# Or use the interactive widget
mp.pivot.edit_query_time()
```

Sources: [msticpy/init/pivot.py:226-329]()

## Conclusion

Pivot functions are a powerful capability in MSTICPy that enable efficient, entity-centric security investigations. By providing a consistent interface to access and analyze data from different sources, they streamline the investigation workflow and make it easier to discover relationships between different entities in your environment.

---

# Page: Visualization Components

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msticpy/vis/entity_graph_tools.py](msticpy/vis/entity_graph_tools.py)
- [msticpy/vis/matrix_plot.py](msticpy/vis/matrix_plot.py)
- [msticpy/vis/network_plot.py](msticpy/vis/network_plot.py)
- [msticpy/vis/process_tree.py](msticpy/vis/process_tree.py)
- [msticpy/vis/timeline.py](msticpy/vis/timeline.py)
- [msticpy/vis/timeline_common.py](msticpy/vis/timeline_common.py)
- [msticpy/vis/timeline_duration.py](msticpy/vis/timeline_duration.py)
- [msticpy/vis/timeline_values.py](msticpy/vis/timeline_values.py)
- [msticpy/vis/timeseries.py](msticpy/vis/timeseries.py)

</details>



## Purpose and Scope
This document details the visualization capabilities within MSTICPy that enable security analysts to represent and interact with security data visually. MSTICPy's visualization components provide tools for displaying entity relationships, process trees, timelines, network graphs, and other security-relevant data visualizations. These components are built on top of the Bokeh visualization library and are designed to work seamlessly with other MSTICPy components.

## Visualization Component Architecture

The visualization components in MSTICPy represent an important part of the core framework, providing various specialized visualizations for security analysis. The following diagram shows how these components fit into the broader MSTICPy architecture:

```mermaid
graph TD
    subgraph "MSTICPy Core Framework"
        DataAcq["Data Acquisition"]
        TI["Threat Intelligence"]
        VizTools["Visualization Tools"]
        PivotFuncs["Pivot Functions"]
        Entities["Entity System"]
    end
    
    subgraph "Visualization Components"
        EntityViz["Entity Visualizations"]
        TimeViz["Timeline Visualizations"]
        OtherViz["Other Visualizations"]
    end
    
    subgraph "Entity Visualizations"
        EntityGraph["EntityGraph"]
        ProcessTree["ProcessTree"]
        NetworkPlot["Network Plot"]
    end
    
    subgraph "Timeline Visualizations"
        BaseTimeline["Timeline"]
        TimeValues["Timeline Values"]
        TimeDuration["Timeline Duration"]
        TimeSeries["Time Series"]
    end
    
    subgraph "Other Visualizations"
        MatrixPlot["Matrix Plot"]
    end
    
    DataAcq --> Entities
    TI --> Entities
    Entities --> VizTools
    VizTools --> PivotFuncs
    
    VizTools --- EntityViz
    VizTools --- TimeViz
    VizTools --- OtherViz
    
    EntityViz --- EntityGraph
    EntityViz --- ProcessTree
    EntityViz --- NetworkPlot
    
    TimeViz --- BaseTimeline
    TimeViz --- TimeValues
    TimeViz --- TimeDuration
    TimeViz --- TimeSeries
    
    OtherViz --- MatrixPlot
```

Sources: [msticpy/vis/entity_graph_tools.py](), [msticpy/vis/process_tree.py](), [msticpy/vis/network_plot.py](), [msticpy/vis/timeline.py](), [msticpy/vis/timeline_values.py](), [msticpy/vis/timeline_duration.py](), [msticpy/vis/timeseries.py](), [msticpy/vis/matrix_plot.py]()

## Entity Visualizations

### Entity Graph Tools

The `EntityGraph` class provides functionality to create, manipulate, and visualize graphs representing relationships between security entities such as incidents, alerts, hosts, accounts, and processes.

```mermaid
classDiagram
    class EntityGraph {
        +alertentity_graph: nx.Graph
        +__init__(entity)
        +plot(hide, timeline)
        +add_entity(ent, attached_to)
        +add_incident(incident)
        +add_note(name, description, attached_to)
        +add_link(source, target)
        +remove_link(source, target)
        +remove_node(name)
        +to_df()
    }
    
    class plot_entitygraph {
        <<function>>
        +plot_entitygraph(entity_graph, node_size, font_size, height, width, scale, hide)
    }
    
    EntityGraph ..> plot_entitygraph : "uses for plotting"
```

Key features:
- Create a graph from incidents, alerts, or entities
- Add entities, notes, and links between nodes
- Remove nodes or links
- Plot the graph with customizable options
- Option to display a timeline alongside the graph
- Export graph data to a DataFrame

Example usage:
```python
# Create an entity graph from an incident
entity_graph = EntityGraph(incident)

# Add a note and link it to an entity
entity_graph.add_note(
    name="Suspicious behavior",
    description="Host showing unusual network activity",
    attached_to="host123"
)

# Plot the graph with timeline
entity_graph.plot(timeline=True)
```

Sources: [msticpy/vis/entity_graph_tools.py:48-398]()

### Process Tree Visualization

The Process Tree visualization tools display hierarchical relationships between processes, which is essential for analyzing process creation events in security investigations.

```mermaid
classDiagram
    class build_and_show_process_tree {
        <<function>>
        +build_and_show_process_tree(data, schema, output_var, legend_col)
    }
    
    class plot_process_tree {
        <<function>>
        +plot_process_tree(data, schema, output_var, legend_col, show_table)
    }
    
    class build_process_tree {
        <<function>>
        +build_process_tree(procs, schema, plot_args)
    }
    
    build_and_show_process_tree ..> plot_process_tree : "calls"
    build_and_show_process_tree ..> build_process_tree : "calls if needed"
```

Key features:
- Build and visualize process trees from process creation events
- Interactive tree with hover tooltips showing process details
- Support for filtering and highlighting processes by attributes
- Option to display a data table with detailed process information
- User selection capability with results stored in a variable

Example usage:
```python
# Build and show a process tree
plt_obj, layout = build_and_show_process_tree(
    data=process_events,
    output_var="selected_processes",  # Store selected processes here
    legend_col="EventID"  # Color nodes by EventID
)
```

Sources: [msticpy/vis/process_tree.py:92-346]()

### Network Plot

The Network Plot provides visualization of graph data with an emphasis on network and entity relationships.

```mermaid
classDiagram
    class plot_nx_graph {
        <<function>>
        +plot_nx_graph(nx_graph, title, node_size, font_size, height, width, scale, hide, source_attrs, target_attrs, edge_attrs, layout)
    }
    
    class plot_entity_graph {
        <<function>>
        +plot_entity_graph(entity_graph, node_size, font_size, height, width, scale, hide)
    }
    
    plot_entity_graph ..> plot_nx_graph : "simplified version of"
```

Key features:
- Plot NetworkX graphs with customizable appearance
- Interactive hover and selection functionality
- Support for different layout algorithms (spring, circular, spectral, etc.)
- Custom tooltips for nodes and edges
- Node and edge styling options

Example usage:
```python
# Plot a network graph
figure = plot_nx_graph(
    nx_graph=graph,
    title="Network Connections",
    source_attrs=["hostname", "ip_address"],
    target_attrs=["hostname", "ip_address"],
    edge_attrs=["protocol", "count"],
    layout="spring"
)
```

Sources: [msticpy/vis/network_plot.py:64-214](), [msticpy/vis/network_plot.py:282-374]()

## Timeline Visualizations

Timeline visualizations are crucial for security analysis as they help understand the sequence and timing of events. MSTICPy provides several timeline visualization types.

```mermaid
classDiagram
    class BaseTimeline {
        <<display_timeline>>
        +display_timeline(data, time_column, source_columns)
    }
    
    class TimelineValues {
        <<display_timeline_values>>
        +display_timeline_values(data, value_column, time_column, source_columns)
    }
    
    class TimelineDuration {
        <<display_timeline_duration>>
        +display_timeline_duration(data, group_by, time_column, end_time_column)
    }
    
    class TimeSeriesAnomalies {
        <<display_timeseries_anomalies>>
        +display_timeseries_anomalies(data, y, time_column, anomalies_column, period)
    }
    
    class TimelineCommon {
        <<utilities>>
        +create_range_tool()
        +plot_ref_line()
        +plot_ref_events()
        +get_tick_formatter()
    }
    
    BaseTimeline ..> TimelineCommon : "uses"
    TimelineValues ..> TimelineCommon : "uses"
    TimelineDuration ..> TimelineCommon : "uses"
    TimeSeriesAnomalies ..> TimelineCommon : "uses"
```

Sources: [msticpy/vis/timeline.py](), [msticpy/vis/timeline_values.py](), [msticpy/vis/timeline_duration.py](), [msticpy/vis/timeseries.py](), [msticpy/vis/timeline_common.py]()

### Base Timeline Visualization

The base timeline visualization displays events over time with customizable grouping and appearance.

Key features:
- Display events on a timeline with customizable attributes
- Group events by specified columns
- Add reference lines/events to mark important times
- Interactive zoom and pan with a range selection tool
- Customizable colors and appearance
- Support for multiple data series

Example usage:
```python
# Display a timeline of security events
timeline = display_timeline(
    data=security_events,
    time_column="TimeGenerated",
    source_columns=["EventID", "Computer", "Account"],
    group_by="EventID",
    title="Security Events Timeline"
)
```

Sources: [msticpy/vis/timeline.py:96-239]()

### Timeline Values Visualization

The Timeline Values visualization extends the base timeline by adding value representation for each event.

Key features:
- Visualize values (e.g., counts, metrics) over time
- Support for different plot types (vbar, circle, line)
- Customizable value representation
- All features of the base timeline

Example usage:
```python
# Display a timeline of event values
timeline = display_timeline_values(
    data=event_counts,
    value_column="Count",  # Y-axis values
    time_column="TimeGenerated",  # X-axis time
    group_by="EventID",
    kind=["vbar", "line"]  # Show both bars and line
)
```

Sources: [msticpy/vis/timeline_values.py:82-299]()

### Timeline Duration Visualization

The Timeline Duration visualization is designed to show events with start and end times, displaying them as duration bars.

Key features:
- Visualize events with durations
- Group events by one or more columns
- Show individual events as points within duration bars
- Interactive zoom and pan
- All features of the base timeline

Example usage:
```python
# Display a timeline of session durations
timeline = display_timeline_duration(
    data=sessions,
    group_by="Username",
    time_column="LoginTime",
    end_time_column="LogoffTime",
    title="User Session Durations"
)
```

Sources: [msticpy/vis/timeline_duration.py:84-256]()

### Time Series Anomalies Visualization

The Time Series Anomalies visualization is specifically designed to display time series data with anomalies highlighted.

Key features:
- Display time series data with observed values and baseline
- Highlight anomalous points with customizable markers
- Interactive legend to toggle series visibility
- Range selection tool for time window adjustment
- Reference line support

Example usage:
```python
# Display a time series with anomalies
timeseries = display_timeseries_anomalies(
    data=kql_anomaly_results,
    y="Count",
    time_column="TimeGenerated",
    anomalies_column="IsAnomaly",
    period=30,
    kind="circle_x"  # Use circle_x markers for anomalies
)
```

Sources: [msticpy/vis/timeseries.py:67-281]()

## Matrix Plot Visualization

The Matrix Plot visualization displays relationships between two dimensions as an intersection matrix, useful for analyzing relationships between entities like IPs, users, and resources.

```mermaid
classDiagram
    class plot_matrix {
        <<function>>
        +plot_matrix(data)
    }
    
    class PlotParams {
        +title: str
        +x: str
        +y: str
        +value_col: str
        +height: int
        +width: int
        +color: str
        +sort: Union[str, bool]
        +log_size: bool
        +invert: bool
    }
    
    plot_matrix ..> PlotParams : "uses for configuration"
```

Key features:
- Display relationships between two dimensions
- Size intersection points based on values or counts
- Apply transformations to values (log, inverse) to highlight patterns
- Sort and filter data
- Interactive hover tooltips
- Adjustable font sizing for readability

Example usage:
```python
# Create a matrix showing communication patterns
matrix = plot_matrix(
    data=network_flows,
    x="SourceIP",
    y="DestinationIP", 
    value_col="BytesTransferred",
    log_size=True,  # Use log scale for point sizes
    sort_x="asc",   # Sort source IPs ascending
    sort_y="desc"   # Sort destination IPs descending
)
```

Sources: [msticpy/vis/matrix_plot.py:71-318]()

## Common Utilities for Visualizations

MSTICPy provides several common utilities that support the visualization components, primarily in the `timeline_common.py` module.

Key components:
- Tools for data validation and formatting
- Functions for creating data groupings
- Color palette selection
- Range tool creation
- Tooltip generation
- Plotting reference lines and events
- Date/time formatting utilities

These utilities ensure consistent behavior across different visualizations and reduce code duplication.

Sources: [msticpy/vis/timeline_common.py:58-427]()

## Bokeh Version Compatibility

All visualization components use a wrapper function `bokeh_figure` to handle differences between Bokeh versions 2 and 3, ensuring compatibility across different environments.

```python
# wrap figure function to handle v2/v3 parameter renaming
figure = bokeh_figure(figure)
```

This wrapper is used throughout the visualization components to maintain compatibility with different Bokeh versions.

Sources: [msticpy/vis/entity_graph_tools.py:45](), [msticpy/vis/process_tree.py:88](), [msticpy/vis/network_plot.py:42](), [msticpy/vis/timeline.py:50](), [msticpy/vis/timeline_values.py:46](), [msticpy/vis/timeline_duration.py:53](), [msticpy/vis/timeseries.py:61](), [msticpy/vis/matrix_plot.py:28]()

## Integration with Other MSTICPy Components

The visualization tools integrate with other MSTICPy components to provide a seamless analysis experience:

```mermaid
graph TD
    subgraph "Data Sources"
        Sentinel["Azure Sentinel"]
        MDE["Microsoft Defender"]
        AzureData["Azure Data Explorer"]
        Splunk["Splunk"]
        LocalData["Local Data"]
    end
    
    subgraph "MSTICPy Core"
        DataProv["Data Acquisition"]
        TI["Threat Intelligence"]
        Entities["Entity System"]
        VizTools["Visualization Tools"]
        PivotFuncs["Pivot Functions"]
    end
    
    DataProv --> VizTools : "provides data for visualization"
    DataProv --> Entities : "creates entities"
    TI --> Entities : "enriches entities"
    Entities --> VizTools : "displayed in visualizations"
    VizTools --> PivotFuncs : "provides interactive selection"
    PivotFuncs --> VizTools : "generates additional visualizations"
    
    Sentinel --> DataProv
    MDE --> DataProv
    AzureData --> DataProv
    Splunk --> DataProv
    LocalData --> DataProv
```

Key integration points:
- Data from various sources can be directly visualized
- Entity information can be displayed in entity graphs and network plots
- Process data can be visualized as process trees
- Timeline visualizations can display events from any data source
- Interactive selection in visualizations can trigger pivot functions
- Visualization components can be used within notebooks or exported

Sources: [msticpy/vis/entity_graph_tools.py](), [msticpy/vis/process_tree.py](), [msticpy/vis/timeline.py]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/data_acquisition/TIProviders.rst](docs/source/data_acquisition/TIProviders.rst)
- [msticpy/common/pkg_config.py](msticpy/common/pkg_config.py)
- [msticpy/config/mp_config_control.py](msticpy/config/mp_config_control.py)
- [msticpy/config/mp_config_edit.py](msticpy/config/mp_config_edit.py)
- [msticpy/config/mp_config_file.py](msticpy/config/mp_config_file.py)
- [msticpy/context/tiproviders/__init__.py](msticpy/context/tiproviders/__init__.py)
- [msticpy/context/tiproviders/binaryedge.py](msticpy/context/tiproviders/binaryedge.py)
- [msticpy/resources/mpconfig_defaults.yaml](msticpy/resources/mpconfig_defaults.yaml)
- [tests/common/test_pkg_config.py](tests/common/test_pkg_config.py)
- [tests/config/test_mp_config.py](tests/config/test_mp_config.py)
- [tests/config/test_mp_config_edit.py](tests/config/test_mp_config_edit.py)
- [tests/context/test_tiproviders.py](tests/context/test_tiproviders.py)
- [tests/msticpyconfig-test.yaml](tests/msticpyconfig-test.yaml)
- [tests/testdata/msticpyconfig.yaml](tests/testdata/msticpyconfig.yaml)

</details>



The MSTICPy Configuration System manages settings for various components including data providers, threat intelligence services, authentication, and user defaults. This document explains how configuration is loaded, structured, and accessed programmatically.

For information about authentication specifically, see [Authentication](#6.1).

## Configuration Architecture

MSTICPy uses a hierarchical configuration approach where settings are loaded from multiple sources in a specific order of precedence.

```mermaid
graph TD
    subgraph "Configuration Files"
        DefaultConfig["Default Config\nmpconfig_defaults.yaml"] --> MergedConfig["Merged Configuration"]
        CustomConfig["User Custom Config\nmsticpyconfig.yaml"] --> MergedConfig
    end

    subgraph "Custom Config Sources"
        EnvVar["MSTICPYCONFIG\nEnvironment Variable"] --> CustomConfig
        CurrentDir["msticpyconfig.yaml\nin Current Directory"] --> CustomConfig
        HomeDir["~/.msticpy/msticpyconfig.yaml\nin Home Directory"] --> CustomConfig
    end

    subgraph "Configuration Access"
        MergedConfig --> ConfigFuncs["pkg_config Module"]
        ConfigFuncs --> GetConfig["get_config()"]
        ConfigFuncs --> SetConfig["set_config()"]
        ConfigFuncs --> RefreshConfig["refresh_config()"]
    end

    subgraph "Configuration Tools"
        MpConfigEdit["MpConfigEdit\nInteractive Editor"] --> CustomConfig
        MpConfigFile["MpConfigFile\nFile Operations"] --> CustomConfig
    end
```

Sources: [msticpy/common/pkg_config.py:295-346](), [msticpy/config/mp_config_file.py:1-504](), [msticpy/config/mp_config_edit.py:1-195]()

The configuration system loads settings in this order of precedence:
1. Default settings from the package's `mpconfig_defaults.yaml`
2. User-defined settings from:
   - File specified in the `MSTICPYCONFIG` environment variable
   - `msticpyconfig.yaml` in the current directory
   - `msticpyconfig.yaml` in the user's home directory (~/.msticpy/)

The custom settings override the default settings when merged.

## Configuration File Structure

The configuration file uses YAML format with several main sections:

```mermaid
classDiagram
    class MSTICPyConfig {
        AzureSentinel
        Azure
        QueryDefinitions
        TIProviders
        OtherProviders
        DataProviders
        msticpy
        KeyVault
        UserDefaults
    }

    class AzureSentinel {
        Workspaces: dict
    }

    class Workspace {
        WorkspaceName: str
        WorkspaceId: UUID
        TenantId: UUID
        SubscriptionId: UUID
        ResourceGroup: str
    }

    class TIProviders {
        Provider1: ProviderSettings
        Provider2: ProviderSettings
        ...
    }

    class ProviderSettings {
        Args: dict
        Primary: bool
        Provider: str
    }

    class DataProviders {
        Provider1: ProviderArgs
        Provider2: ProviderArgs
        ...
    }

    class ProviderArgs {
        Args: dict
    }

    MSTICPyConfig --> AzureSentinel
    AzureSentinel --> Workspace
    MSTICPyConfig --> TIProviders
    TIProviders --> ProviderSettings
    MSTICPyConfig --> DataProviders
    DataProviders --> ProviderArgs
```

Sources: [msticpy/resources/mpconfig_defaults.yaml:1-265]()

### Key Configuration Sections

#### AzureSentinel / MSSentinel
Contains workspace settings for Azure Sentinel, including workspace ID, tenant ID, subscription ID, and resource group.

Example:
```yaml
AzureSentinel:
  Workspaces:
    Default:
      WorkspaceId: "52b1ab41-869e-4138-9e40-2a4457f09bf3"
      TenantId: "72f988bf-86f1-41af-91ab-2d7cd011db49"
      SubscriptionId: "cd928da3-dcde-42a3-aad7-d2a1268c2f48"
      ResourceGroup: "myResourceGroup"
      WorkspaceName: "myWorkspace"
```

#### TIProviders
Configuration for threat intelligence providers such as VirusTotal, OTX, XForce, etc.

Example:
```yaml
TIProviders:
  VirusTotal:
    Args:
      AuthKey: "your-api-key-here"
    Primary: True
    Provider: "VirusTotal"
```

#### DataProviders
Configuration for data acquisition providers like Splunk, Microsoft Defender, etc.

Example:
```yaml
DataProviders:
  Splunk:
    Args:
      host: "splunk.example.com"
      username: "myusername"
      password: 
        EnvironmentVar: "SPLUNK_PASSWORD"
```

#### QueryDefinitions
Paths to query definition files.

Example:
```yaml
QueryDefinitions:
  Default:
    - "queries"
  Custom:
    - "/path/to/custom/queries"
```

#### UserDefaults
Settings for automatically loading components like TILookup, GeoIpLookup, etc.

## Managing Configuration

### Interactive Configuration Editor

MSTICPy provides an interactive configuration editor (`MpConfigEdit`) that can be used in Jupyter notebooks:

```python
import msticpy as mp
config_editor = mp.MpConfigEdit()
config_editor
```

This displays a tabbed interface for editing different sections of the configuration.

The editor allows you to:
- Edit existing settings
- Add new settings
- Import settings from a Sentinel portal URL
- Validate configurations
- Save configurations

### File-based Configuration Management

The `MpConfigFile` class provides methods for file-based configuration management:

```python
from msticpy.config.mp_config_file import MpConfigFile

# Load configuration
mp_config = MpConfigFile()
mp_config.load_from_file("path/to/msticpyconfig.yaml")

# View settings
mp_config.view_settings()

# Validate settings
mp_config.validate_settings()

# Save settings
mp_config.save_to_file("path/to/msticpyconfig.yaml")
```

Sources: [msticpy/config/mp_config_file.py:59-195](), [msticpy/config/mp_config_edit.py:32-195]()

## Accessing Configuration Programmatically

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PkgConfig as "pkg_config Module"
    participant Settings as "Configuration Store"
    
    User->>PkgConfig: get_config("path.to.setting")
    PkgConfig->>Settings: Retrieve setting
    Settings-->>PkgConfig: Return value
    PkgConfig-->>User: Return setting value
    
    User->>PkgConfig: set_config("path.to.setting", value)
    PkgConfig->>Settings: Update setting
    Settings-->>PkgConfig: Confirm update
    PkgConfig-->>User: Return updated value
    
    User->>PkgConfig: refresh_config()
    PkgConfig->>Settings: Reload from files
    Settings-->>PkgConfig: Configuration reloaded
    PkgConfig-->>User: Complete
```

Sources: [msticpy/common/pkg_config.py:101-146](), [msticpy/common/pkg_config.py:173-226]()

### Getting Configuration Values

Use the `get_config` function to retrieve configuration values:

```python
from msticpy.common.pkg_config import get_config

# Get a specific setting
workspace_id = get_config("AzureSentinel.Workspaces.Default.WorkspaceId")

# Get a section of the configuration
ti_providers = get_config("TIProviders")

# Provide a default value if the setting doesn't exist
api_key = get_config("TIProviders.VirusTotal.Args.AuthKey", default="default-key")
```

### Setting Configuration Values

Use the `set_config` function to update configuration values:

```python
from msticpy.common.pkg_config import set_config

# Set a specific setting
set_config("AzureSentinel.Workspaces.Default.WorkspaceId", "new-workspace-id")

# Create a path that doesn't exist
set_config("NewSection.SubSection.Value", "new-value", create_path=True)
```

### Refreshing Configuration

Use the `refresh_config` function to reload the configuration from files:

```python
from msticpy.common.pkg_config import refresh_config

# Reload the configuration
refresh_config()
```

Sources: [msticpy/common/pkg_config.py:101-146](), [msticpy/common/pkg_config.py:173-226]()

## Secure Credential Storage

MSTICPy provides several options for storing sensitive credentials securely:

### 1. Plain Text (not recommended for production)

```yaml
TIProviders:
  VirusTotal:
    Args:
      AuthKey: "your-api-key-here" # Not recommended for sensitive keys
```

### 2. Environment Variables

```yaml
TIProviders:
  VirusTotal:
    Args:
      AuthKey:
        EnvironmentVar: "VIRUSTOTAL_API_KEY"
```

### 3. Azure Key Vault

```yaml
TIProviders:
  VirusTotal:
    Args:
      AuthKey:
        KeyVault: "virustotal-api-key"
```

For Key Vault usage, you must also configure the Key Vault section:

```yaml
KeyVault:
  TenantId: "your-tenant-id"
  SubscriptionId: "your-subscription-id"
  ResourceGroup: "your-resource-group"
  VaultName: "your-keyvault-name"
  UseKeyring: true  # Cache secrets locally
```

Sources: [msticpy/resources/mpconfig_defaults.yaml:31-42](), [msticpy/resources/mpconfig_defaults.yaml:233-241]()

## Configuration Validation

MSTICPy includes functionality to validate your configuration:

```python
from msticpy.common.pkg_config import validate_config

# Validate the current configuration
errors, warnings = validate_config()
```

The validation checks for:
- Required settings that are missing
- Invalid UUIDs for workspace and tenant IDs
- Missing environment variables
- Invalid provider configurations

Sources: [msticpy/common/pkg_config.py:428-646]()

## Default Configuration Definitions

The default configuration definition file (`mpconfig_defaults.yaml`) defines the structure, types, and requirements for all configuration settings. It includes:

- Type definitions (string, boolean, integer, enum, multi-select enum)
- Required/optional flags
- Default values
- Format validators (e.g., UUID format)
- Options for list selections

This file serves as both documentation and validation for the configuration system.

Sources: [msticpy/resources/mpconfig_defaults.yaml:1-265]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azurepipelines/azure-pipelines-publish-pypi.yml](.azurepipelines/azure-pipelines-publish-pypi.yml)
- [msticpy/auth/azure_auth_core.py](msticpy/auth/azure_auth_core.py)
- [msticpy/common/utility/types.py](msticpy/common/utility/types.py)
- [tests/auth/test_azure_auth_core.py](tests/auth/test_azure_auth_core.py)

</details>



This document details the authentication mechanisms in MSTICPy for connecting to various data sources and services, with primary focus on Azure services. It covers the available authentication methods, configuration options, and usage patterns to properly authenticate when accessing security data sources.

For information about the overall configuration system, see [Configuration System](#6).

## Authentication Architecture

MSTICPy's authentication system provides a flexible approach to authenticating with multiple data sources. The system can try various authentication methods in sequence until one succeeds, making it adaptable to different environments and requirements.

```mermaid
graph TD
    subgraph "Authentication Flow"
        Start["Authentication Request"] --> ConfigCheck["Check Configuration"]
        ConfigCheck -->|"Use config or default"| AuthMethods["Determine Auth Methods"]
        
        AuthMethods --> TryAuth["Try Authentication Methods"]
        TryAuth --> Env["Environment Variables"]
        Env -->|"Success"| Return["Return Credentials"]
        Env -->|"Failure"| CLI["Azure CLI"]
        
        CLI -->|"Success"| Return
        CLI -->|"Failure"| MSI["Managed Identity"]
        
        MSI -->|"Success"| Return
        MSI -->|"Failure"| Interactive["Interactive Browser"]
        
        Interactive -->|"Success"| Return
        Interactive -->|"Failure"| DeviceCode["Device Code"]
        
        DeviceCode -->|"Success"| Return
        DeviceCode -->|"Failure"| Other["Other Methods..."]
        
        Other -->|"Success"| Return
        Other -->|"Failure"| Failure["Authentication Failed"]
    end
```

Sources: [msticpy/auth/azure_auth_core.py:318-423](), [msticpy/auth/azure_auth_core.py:428-505]()

The authentication system is primarily implemented in the `az_connect_core` function, which initializes the appropriate credential objects based on the configuration and attempts to authenticate using the specified methods.

## Authentication Classes and Types

MSTICPy uses several credential types from the Azure Identity library, wrapped in its own classes for easier management.

```mermaid
classDiagram
    class AzCredentials {
        +legacy: TokenCredential
        +modern: ChainedTokenCredential
        +__iter__()
        +__getitem__(item)
    }
    
    class TokenCredential {
        <<interface>>
        +get_token(scopes)
    }
    
    class ChainedTokenCredential {
        +credentials: List[TokenCredential]
        +get_token(scopes)
    }
    
    class CredentialWrapper {
        -_credential: TokenCredential
        -_resource_id: str
        +signed_session()
    }
    
    TokenCredential <|-- EnvironmentCredential
    TokenCredential <|-- AzureCliCredential
    TokenCredential <|-- ManagedIdentityCredential
    TokenCredential <|-- InteractiveBrowserCredential
    TokenCredential <|-- DeviceCodeCredential
    TokenCredential <|-- ClientSecretCredential
    TokenCredential <|-- CertificateCredential
    TokenCredential <|-- VisualStudioCodeCredential
    TokenCredential <|-- AzurePowerShellCredential
    
    AzCredentials o-- TokenCredential : legacy
    AzCredentials o-- ChainedTokenCredential : modern
    
    CredentialWrapper o-- TokenCredential : wraps
    
    ChainedTokenCredential o-- TokenCredential : contains multiple
```

Sources: [msticpy/auth/azure_auth_core.py:21-32](), [msticpy/auth/azure_auth_core.py:53-67](), [msticpy/auth/cred_wrapper.py]()

The `AzCredentials` class holds both legacy (ADAL) and modern (MSAL) credentials, allowing MSTICPy to work with both newer and older authentication systems. The `ChainedTokenCredential` class tries multiple authentication methods in sequence until one succeeds.

## Supported Authentication Methods

MSTICPy provides a wide variety of authentication methods:

| Authentication Method | Description | Environment Variable Requirements |
|------------------|-------------|----------------|
| Environment Variables (`env`) | Uses environment variables | `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`, `AZURE_TENANT_ID` |
| Azure CLI (`cli`) | Uses existing Azure CLI login | Requires Azure CLI installed and logged in |
| Managed Identity (`msi`) | Uses Azure Managed Identity | Requires running in Azure environment with managed identity |
| Interactive Browser (`interactive`) | Opens browser for login | None, requires user interaction |
| Device Code (`devicecode`) | Provides code for browser login | None, requires code entry in browser |
| Client Secret (`clientsecret`) | Uses client ID and secret | Requires client ID and secret parameters |
| Certificate (`certificate`) | Uses certificate for auth | Requires client ID and certificate parameters |
| Visual Studio Code (`vscode`) | Uses VS Code's authentication | Requires VS Code extension |
| PowerShell (`powershell`) | Uses Azure PowerShell session | Requires Azure PowerShell module |

Sources: [msticpy/auth/azure_auth_core.py:291-311](), [msticpy/auth/azure_auth_core.py:134-286]()

## Configuring Authentication

### Configuration File

Authentication methods can be configured in the `msticpyconfig.yaml` file:

```yaml
Azure:
  # Authentication methods to try (in order)
  auth_methods:
    - env
    - cli
    - msi
    - interactive
  # (Optional) Tenant ID to authenticate against
  tenant_id: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
  # (Optional) Azure cloud environment
  cloud: global  # Alternatives: usgov, china, germany
```

Sources: [msticpy/auth/azure_auth_core.py:318-423]()

### Code-Based Authentication

You can also specify authentication parameters when calling the authentication function:

```python
from msticpy.auth.azure_auth_core import az_connect_core

# Use default auth methods from config
credentials = az_connect_core()

# Specify auth methods explicitly
credentials = az_connect_core(auth_methods=["env", "cli", "interactive"])

# Specify tenant ID and cloud
credentials = az_connect_core(
    tenant_id="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    cloud="usgov"
)
```

Sources: [msticpy/auth/azure_auth_core.py:318-423]()

## Environment Variable Authentication

For non-interactive scenarios, environment variables provide a secure way to authenticate:

### Client Secret Authentication

```
AZURE_CLIENT_ID=<application-id>
AZURE_TENANT_ID=<tenant-id>
AZURE_CLIENT_SECRET=<client-secret>
```

### Certificate Authentication

```
AZURE_CLIENT_ID=<application-id>
AZURE_TENANT_ID=<tenant-id>
AZURE_CLIENT_CERTIFICATE_PATH=<path-to-certificate-file>
AZURE_CLIENT_CERTIFICATE_PASSWORD=<certificate-password>  # Optional
```

Sources: [msticpy/auth/azure_auth_core.py:71-111](), [msticpy/auth/azure_auth_core.py:134-146]()

## CLI Authentication

The `check_cli_credentials` function can verify if Azure CLI is installed and has valid credentials:

```python
from msticpy.auth.azure_auth_core import check_cli_credentials, AzureCliStatus

status, message = check_cli_credentials()
if status == AzureCliStatus.CLI_OK:
    print("Azure CLI credentials are available")
elif status == AzureCliStatus.CLI_NEEDS_SIGN_IN:
    print("Azure CLI is installed but not logged in")
elif status == AzureCliStatus.CLI_TOKEN_EXPIRED:
    print("Azure CLI token has expired")
```

Sources: [msticpy/auth/azure_auth_core.py:542-587]()

## Authentication Implementation Details

### Credential Creation

The `_create_chained_credential` function creates a `ChainedTokenCredential` by instantiating credential objects for each requested authentication method:

1. For each requested method, it creates the appropriate credential object
2. It filters out any invalid or unusable credential types
3. It adds valid credentials to the chain in the specified order
4. If no valid credentials can be created, it raises `MsticpyAzureConfigError`

Sources: [msticpy/auth/azure_auth_core.py:428-505]()

### Individual Credential Builders

MSTICPy provides specialized builder functions for each credential type:

- `_build_env_client`: Creates credentials from environment variables
- `_build_cli_client`: Creates credentials from Azure CLI
- `_build_msi_client`: Creates credentials from managed identity
- `_build_interactive_client`: Creates credentials for interactive browser login
- `_build_device_code_client`: Creates credentials for device code flow
- `_build_client_secret_client`: Creates credentials from client ID and secret
- `_build_certificate_client`: Creates credentials from client ID and certificate
- `_build_vscode_client`: Creates credentials from VS Code
- `_build_powershell_client`: Creates credentials from PowerShell

Sources: [msticpy/auth/azure_auth_core.py:134-286]()

## Azure Cloud Environments

MSTICPy supports multiple Azure cloud environments:

- `global`: Azure Public Cloud (default)
- `usgov`: Azure US Government Cloud
- `china`: Azure China Cloud
- `germany`: Azure Germany Cloud

The cloud environment determines the authority URI and token endpoint used for authentication.

Sources: [msticpy/auth/azure_auth_core.py:39-40](), [msticpy/auth/cloud_mappings.py]()

## Choosing the Right Authentication Method

Choose the appropriate authentication method based on your scenario:

- **Interactive Development**: `interactive` for best user experience
- **Automation Scripts**: `env`, `clientsecret`, or `certificate` for non-interactive use
- **Azure Environments**: `msi` when running in Azure services
- **Local Development**: `cli` when you already have Azure CLI configured 
- **CI/CD Pipelines**: Service principal with `clientsecret` or `certificate`

## Troubleshooting

Common authentication issues and solutions:

1. **Authentication fails with environment variables**: Ensure all required variables are set correctly
2. **Azure CLI authentication fails**: Run `az login` to sign in 
3. **Managed identity fails**: Confirm your Azure resource has a managed identity assigned
4. **Permission issues**: Verify the identity has appropriate permissions for the requested resources
5. **Expired tokens**: Log in again or refresh credentials
6. **Cloud environment mismatch**: Ensure you're using the correct cloud setting for your resources

Sources: [msticpy/auth/azure_auth_core.py:382-423](), [msticpy/auth/azure_auth_core.py:480-505]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azurepipelines/azure-pipelines-publish-pypi.yml](.azurepipelines/azure-pipelines-publish-pypi.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [azure-pipelines.yml](azure-pipelines.yml)
- [conda/conda-reqs-dev-pip.txt](conda/conda-reqs-dev-pip.txt)
- [conda/conda-reqs-dev.txt](conda/conda-reqs-dev.txt)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [msticpy/auth/azure_auth_core.py](msticpy/auth/azure_auth_core.py)
- [msticpy/common/utility/types.py](msticpy/common/utility/types.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [tests/auth/test_azure_auth_core.py](tests/auth/test_azure_auth_core.py)

</details>



This page documents the development workflows, Continuous Integration/Continuous Deployment (CI/CD) pipelines, and contribution guidelines for the MSTICPy project. It covers the tools, processes, and infrastructure used to maintain code quality, run automated tests, and deploy new versions of the package.

## Development Environment Setup

Setting up a development environment for MSTICPy requires installing the necessary dependencies specified in the requirements files.

```mermaid
flowchart TD
    subgraph "Development Environment Setup"
        A["Clone Repository"] --> B["Install Dependencies"]
        B --> C["Install Pre-commit Hooks"]
        C --> D["Configure Development Tools"]
        D --> E["Run Tests Locally"]
    end

    B --> B1["requirements-all.txt"]
    B --> B2["requirements-dev.txt"]
    B --> B3["conda/conda-reqs-dev.txt"]
    C --> C1[".pre-commit-config.yaml"]
```

Sources: [requirements-dev.txt](), [conda/conda-reqs-dev.txt](), [.pre-commit-config.yaml]()

### Development Dependencies

MSTICPy uses several development dependencies for testing, linting, and documentation:

```python
# Core testing dependencies
pytest>=5.0.1
pytest-cov>=2.11.1
pytest-xdist>=2.5.0
pytest-check>=1.0.1

# Code quality tools
black>=20.8b1, <25.0.0
flake8>=3.8.4
pylint>=2.5.3
mypy>=0.812
bandit>=1.7.0
pydocstyle>=6.0.0
ruff>=0.6.6
```

Source: [requirements-dev.txt]()

### Pre-commit Hooks

MSTICPy uses pre-commit hooks to ensure code quality before committing changes. The pre-commit configuration includes:

| Hook | Purpose |
|------|---------|
| `check-yaml`, `check-json`, `trailing-whitespace` | Basic file checks |
| `black` | Code formatting |
| `pylint` | Code analysis |
| `flake8` | Style guide enforcement |
| `isort` | Import sorting |
| `pydocstyle` | Documentation style checking |
| `ruff` | Fast Python linter |
| `check_reqs_all` | Ensure requirements files are up to date |

Source: [.pre-commit-config.yaml]()

## Code Quality and Testing

MSTICPy enforces high code quality standards through various automated tools and tests that run both locally and in CI pipelines.

```mermaid
flowchart TD
    subgraph "Code Quality Process"
        A["Developer Code Changes"] --> B["Pre-commit Hooks"]
        B --> C["Local Testing"]
        C --> D["Pull Request"]
        D --> E["CI Pipeline Tests"]
        E --> F["Code Review"]
        F --> G["Merge to Main"]
    end

    B --> B1["Formatting: black/isort"]
    B --> B2["Linting: pylint/flake8/ruff"]
    B --> B3["Type Checking: mypy"]
    B --> B4["Security: bandit"]
    
    C --> C1["Unit Tests"]
    C --> C2["Integration Tests"]
    C --> C3["Documentation Tests"]
    
    E --> E1["Multi-Python Version Tests"]
    E --> E2["OS Matrix Tests"]
    E --> E3["Security Scans"]
```

Sources: [.github/workflows/python-package.yml](), [.pre-commit-config.yaml]()

### Testing Framework

MSTICPy uses pytest as its testing framework. Tests are organized in the `tests` directory and include unit tests, integration tests, and documentation tests.

Key testing configurations:
- Tests are run against multiple Python versions (3.8, 3.9, 3.10, 3.11)
- Tests are run on multiple operating systems (Windows, macOS, Linux)
- Code coverage is tracked and reported

To run tests locally:

```bash
pytest tests -n auto --cov=msticpy --cov-report=xml
```

Sources: [.github/workflows/python-package.yml:87](), [azure-pipelines.yml:100]()

## CI/CD Pipelines

MSTICPy uses both GitHub Actions and Azure Pipelines for CI/CD. These pipelines automatically build, test, and deploy the package.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline Architecture"
        PR["Pull Request Created"] --> GH["GitHub Actions CI"]
        PR --> AZ["Azure Pipelines"]
        
        GH --> GH1["Build Job"]
        GH --> GH2["Docs Job"]
        GH --> GH3["Lint Job"]
        
        AZ --> AZ1["Python Tests"]
        AZ --> AZ2["Security Checks"]
        AZ --> AZ3["Sphinx Docs"]
        
        GH1 --> CheckStatus["Check Status Job"]
        GH2 --> CheckStatus
        GH3 --> CheckStatus
        
        AZ1 --> Package["Create Python Package"]
        AZ2 --> Package
        
        CheckStatus --> |"If main branch build fails"| Issue["Create GitHub Issue"]
        
        Package --> Deploy["PyPI Deployment"]
    end
```

Sources: [.github/workflows/python-package.yml](), [azure-pipelines.yml](), [.azurepipelines/azure-pipelines-publish-pypi.yml]()

### GitHub Actions Workflow

The GitHub Actions workflow is defined in `.github/workflows/python-package.yml` and includes:

1. **Build Job**: Runs tests on multiple Python versions
   - Sets up Python environment
   - Installs dependencies
   - Prepares test data
   - Runs pytest with coverage reporting

2. **Docs Job**: Builds documentation
   - Sets up Sphinx environment
   - Builds HTML documentation

3. **Lint Job**: Runs linting and static analysis
   - black for code formatting
   - flake8 for style checking
   - pylint for code analysis
   - mypy for type checking
   - bandit for security analysis
   - pydocstyle for documentation style
   - pyroma for package standards

4. **Check Status Job**: Creates a GitHub issue if the build fails on the main branch

The workflow is triggered on:
- Push to main branch
- Pull requests to main or release/* branches
- Schedule (runs every Sunday, Tuesday, and Thursday)

Sources: [.github/workflows/python-package.yml:6-13](), [.github/workflows/python-package.yml:15-94](), [.github/workflows/python-package.yml:96-128](), [.github/workflows/python-package.yml:129-220](), [.github/workflows/python-package.yml:221-234]()

### Azure Pipelines

Azure Pipelines are defined in `azure-pipelines.yml` and include:

1. **Python Tests Stage**: Runs tests on different operating systems
   - Windows and macOS testing
   - Installs dependencies and prepares test data
   - Runs pytest with coverage reporting

2. **Security Checks Stage**: Runs security analysis
   - CredScan for credential scanning
   - PoliCheck for policy compliance
   - Vulnerability Assessment
   - Component Governance
   - AntiMalware scanning
   - OWASP Dependency Check

3. **Create Python Package Stage**: Creates distribution package
   - Builds source distribution and wheel
   - Publishes package as artifact

Sources: [azure-pipelines.yml:36-133](), [azure-pipelines.yml:134-247](), [azure-pipelines.yml:247-271]()

### PyPI Publication Pipeline

The PyPI publication pipeline is defined in `.azurepipelines/azure-pipelines-publish-pypi.yml` and handles:
- Building the package wheel and source distribution
- Authenticating with PyPI or TestPyPI
- Uploading the package to the appropriate feed

This pipeline is manually triggered (not automatic) and can publish to either TestPyPI for testing or PyPI for official releases.

Sources: [.azurepipelines/azure-pipelines-publish-pypi.yml:3-4](), [.azurepipelines/azure-pipelines-publish-pypi.yml:42-101]()

## Documentation Build Process

MSTICPy documentation is built using Sphinx with the Read the Docs theme. The documentation source is in the `docs` directory.

```mermaid
flowchart TD
    subgraph "Documentation Build Process"
        A["Documentation Source"] --> B["Sphinx Build"]
        B --> C["HTML/PDF Output"]
        C --> D["Publication"]
        
        A --> A1["docs/source/*.rst"]
        A --> A2["docs/source/conf.py"]
        A --> A3["Package Docstrings"]
        
        B --> B1["sphinx-build"]
        B --> B2["Read the Docs Theme"]
        B --> B3["Extensions"]
        
        B3 --> B3A["autodoc"]
        B3 --> B3B["napoleon"]
        B3 --> B3C["autosectionlabel"]
    end
```

Sources: [docs/source/conf.py](), [docs/requirements.txt](), [.github/workflows/python-package.yml:96-128](), [azure-pipelines.yml:121-133]()

### Documentation Configuration

The Sphinx configuration is defined in `docs/source/conf.py`. Key configurations include:

- Theme: Read the Docs theme
- Extensions: autodoc, autosummary, napoleon, etc.
- Documentation style: NumPy style docstrings

Documentation is built during CI/CD processes and can be built locally using:

```bash
cd docs
make html
```

Sources: [docs/source/conf.py:57-67](), [docs/source/conf.py:104]()

## Release Process

```mermaid
flowchart TD
    subgraph "Release Process"
        A["Create Release Branch"] --> B["Version Bump"]
        B --> C["Update Change Log"]
        C --> D["Pull Request to main"]
        D --> E["Merge to main"]
        E --> F["Create GitHub Release"]
        F --> G["PyPI Publication"]
        
        B --> B1["Update Version in _version.py"]
        
        F --> F1["Tag Release"]
        F --> F2["Release Notes"]
        
        G --> G1["Test PyPI First"]
        G --> G2["Verify Package"]
        G --> G3["Official PyPI"]
    end
```

Sources: [.azurepipelines/azure-pipelines-publish-pypi.yml]()

The release process involves:

1. Creating a release branch (usually `release/X.Y.Z`)
2. Updating the version number in the `_version.py` file
3. Updating the change log with new features and fixes
4. Opening a pull request to merge changes to main
5. After approval and merge, creating a GitHub release with appropriate tags
6. Publishing to PyPI using the Azure Pipeline

### Version Management

Versions follow semantic versioning (MAJOR.MINOR.PATCH) and are defined in `msticpy/_version.py`.

## Contributing to MSTICPy

```mermaid
flowchart TD
    subgraph "Contribution Process"
        A["Fork Repository"] --> B["Create Feature Branch"]
        B --> C["Implement Changes"]
        C --> D["Write Tests"]
        D --> E["Verify Locally"]
        E --> F["Create Pull Request"]
        F --> G["Code Review"]
        G --> H["Address Feedback"]
        H --> I["Merge to main"]
        
        E --> E1["Run Tests"]
        E --> E2["Run Pre-commit"]
        E --> E3["Documentation Updates"]
    end
```

To contribute to MSTICPy:

1. Fork the repository
2. Create a feature branch
3. Make your changes following the coding standards
4. Add or update tests as needed
5. Run the pre-commit hooks and fix any issues
6. Create a pull request to the main branch
7. Address any feedback from code reviews

### Coding Standards

MSTICPy follows these coding standards:

- Code is formatted with Black
- Imports are sorted with isort
- Python type hints are used and checked with mypy
- Documentation follows NumPy style
- Tests are required for new features

Sources: [.pre-commit-config.yaml](), [pyproject.toml:12-23]()

## Development Tools Reference

| Tool | Purpose | Configuration |
|------|---------|--------------|
| pytest | Testing | `pytest.ini` |
| black | Code formatting | `pyproject.toml` |
| flake8 | Style checking | `.flake8` |
| pylint | Code analysis | `.pylintrc` |
| mypy | Type checking | `mypy.ini` |
| pydocstyle | Documentation checking | `pyproject.toml` |
| isort | Import sorting | `pyproject.toml` |
| pre-commit | Git hooks | `.pre-commit-config.yaml` |
| ruff | Fast linting | `pyproject.toml` |

Sources: [.pre-commit-config.yaml](), [pyproject.toml]()