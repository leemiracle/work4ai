<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msticpy · page 4 Threat Intelligence System · fetched 2026-11-19 -->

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

