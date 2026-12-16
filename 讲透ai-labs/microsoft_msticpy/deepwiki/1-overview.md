<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msticpy · page 1 Overview · fetched 2026-11-19 -->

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

