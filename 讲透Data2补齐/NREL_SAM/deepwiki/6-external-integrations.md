<!-- source: DeepWiki mcp.deepwiki.com · repo NREL/SAM · page 6 External Integrations · fetched 2026-11-22 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/ui/Battery Model Simple with REopt.json](deploy/runtime/ui/Battery Model Simple with REopt.json)
- [deploy/runtime/ui/Battery REopt Optimization.json](deploy/runtime/ui/Battery REopt Optimization.json)
- [deploy/runtime/ui/Utility Rate - Billing Demand.json](deploy/runtime/ui/Utility Rate - Billing Demand.json)
- [deploy/runtime/webapis.conf](deploy/runtime/webapis.conf)
- [src/geotools.cpp](src/geotools.cpp)
- [src/nsrdb.cpp](src/nsrdb.cpp)
- [src/nsrdb.h](src/nsrdb.h)
- [src/troughloop.h](src/troughloop.h)
- [src/urdb.cpp](src/urdb.cpp)
- [src/urdb.h](src/urdb.h)
- [src/wavetoolkit.cpp](src/wavetoolkit.cpp)
- [src/wavetoolkit.h](src/wavetoolkit.h)

</details>



This document details how SAM interacts with external data sources, web services, and APIs. SAM employs various external integrations to access real-world data for simulations, including utility rates, weather information, and optimization services. For information about SAM's code generation and API interfaces for external software integration, see [Code Generation and API](#6.3).

## Web API Configuration Framework

SAM uses a centralized configuration file to manage its interactions with external web services. This configuration allows for flexible endpoint management without hardcoding URLs in the source code.

```mermaid
flowchart TB
    subgraph "SAM Application"
        Code[SAM Application Code]
        APIManager["SamApp::WebApi() Method"]
        Conf["webapis.conf File"]
    end
    
    subgraph "External Services"
        URDB["OpenEI Utility Rate Database"]
        NSRDB["NREL National Solar Radiation Database"]
        WAVE["NREL Wave Database"]
        GEO["Geocoding Services\n(NREL, Google, Bing)"]
        REopt["NREL REopt API"]
    end
    
    Code --> APIManager
    APIManager --> Conf
    Conf -- "urdb_*" --> URDB
    Conf -- "nsrdb_*" --> NSRDB
    Conf -- "wave_query_*" --> WAVE
    Conf -- "google_*/bing_*/nrel_*" --> GEO
    Conf -- "reopt_*" --> REopt
```

The web API configuration system defines service endpoints and placeholders for API keys, user credentials, and query parameters. The configuration is stored in `webapis.conf` and accessed through the `SamApp::WebApi()` method.

Sources: [deploy/runtime/webapis.conf](), [src/urdb.cpp:213-214](), [src/nsrdb.cpp:586-590]()

## Utility Rate Database Integration

SAM integrates with the OpenEI Utility Rate Database (URDB) to provide users with access to electricity rate structures across the United States.

```mermaid
sequenceDiagram
    participant User
    participant SAM as "SAM Application"
    participant URDB as "OpenEI URDB API"
    
    User->>SAM: Search for utility companies
    SAM->>URDB: QueryUtilityCompanies() or QueryUtilityCompaniesbyZipcode()
    URDB-->>SAM: Return list of utility companies
    SAM-->>User: Display utility companies
    
    User->>SAM: Select utility company
    SAM->>URDB: QueryUtilityRates()
    URDB-->>SAM: Return available rate structures
    SAM-->>User: Display rate options
    
    User->>SAM: Select rate structure
    SAM->>URDB: RetrieveUtilityRateData()
    URDB-->>SAM: Return detailed rate data
    SAM-->>User: Configure electricity rate inputs
```

The OpenEI URDB integration is implemented through the `OpenEI` class, which provides methods for querying utilities, rates, and retrieving detailed rate data. The main components include:

| Component | Description |
|-----------|-------------|
| `OpenEI` | Core class that handles API interactions with URDB |
| `OpenEI::RateData` | Structure that holds detailed rate information |
| `OpenEI::QueryUtilityCompanies` | Lists utility companies available in OpenEI |
| `OpenEI::QueryUtilityCompaniesbyZipcode` | Finds utility companies serving a specific zip code |
| `OpenEI::QueryUtilityRates` | Lists available rate structures for a utility |
| `OpenEI::RetrieveUtilityRateData` | Retrieves detailed rate structure data |
| `OpenEIUtilityRateDialog` | UI dialog for searching and selecting rate data |

Rate data is structured hierarchically to represent complex electricity billing components, including time-of-use periods, tiered rates, demand charges, and fixed charges.

Sources: [src/urdb.cpp](), [src/urdb.h]()

## Weather and Resource Data Integration

SAM connects to various NREL data services to provide users with location-specific weather and resource data for renewable energy simulations.

### National Solar Radiation Database (NSRDB)

```mermaid
flowchart TD
    User["User"] --> NSRDBDialog["NSRDBDialog"]
    NSRDBDialog --> GeoTools["GeoTools::GeocodeDeveloper()"]
    NSRDBDialog --> WebAPI["NSRDB Data Query API"]
    
    GeoTools --> LatLon["Latitude/Longitude"]
    LatLon --> WebAPI
    
    WebAPI --> ResourceList["Available Resource Data Files"]
    NSRDBDialog --> DownloadSelection["File Selection & Download"]
    ResourceList --> DownloadSelection
    DownloadSelection --> WeatherFiles["Downloaded Weather Files"]
    WeatherFiles --> SAM["SAM Simulation"]
```

The NSRDB integration allows users to:
1. Search for a location by address or coordinates
2. View available solar resource data for that location
3. Filter by data resolution (5, 10, 15, 30, or 60-minute intervals) and type (TMY, TGY, TDY)
4. Download selected files for use in SAM simulations

Key components:
- `NSRDBDialog`: UI dialog for searching and downloading NSRDB data
- `NSRDBDialog::GetResources()`: Queries NSRDB API for available data
- `GeoTools::GeocodeDeveloper()`: Converts addresses to coordinates
- `LinkInfo`: Structure that stores metadata about available resources

Sources: [src/nsrdb.cpp](), [src/nsrdb.h](), [src/geotools.cpp]()

### Wave Resource Data

SAM also integrates with NREL's wave resource database for marine energy simulations, implemented through the `WaveDownloadDialog` class. This integration allows users to:

1. Select a dataset (U.S. West Coast, U.S. Atlantic Coast, Hawaii, or Alaska)
2. Specify coordinates
3. Select years of data to download
4. Obtain wave resource data for marine energy simulations

Sources: [src/wavetoolkit.cpp](), [src/wavetoolkit.h]()

## Geocoding Services

SAM uses external geocoding services to convert addresses to geographical coordinates, which are essential for location-specific data retrieval.

```mermaid
flowchart LR
    subgraph "SAM Geocoding"
        UserInput["User Address Input"]
        GeoTools["GeoTools Class"]
        GeocodeDeveloper["GeocodeDeveloper()"]
        GeocodeGoogle["GeocodeGoogle()"]
        StaticMap["StaticMap()"]
    end
    
    subgraph "External Services"
        NREL["NREL Developer API\n(MapQuest)"]
        Google["Google Maps API"]
        Bing["Bing Maps API"]
    end
    
    UserInput --> GeoTools
    GeoTools --> GeocodeDeveloper
    GeoTools --> GeocodeGoogle
    GeoTools --> StaticMap
    
    GeocodeDeveloper --> NREL
    NREL -- "Latitude/Longitude" --> GeocodeDeveloper
    GeocodeDeveloper --> Bing
    Bing -- "Timezone Information" --> GeocodeDeveloper
    
    GeocodeGoogle --> Google
    Google -- "Latitude/Longitude/Timezone" --> GeocodeGoogle
    
    StaticMap --> Google
    StaticMap --> Bing
    Google -- "Map Imagery" --> StaticMap
    Bing -- "Map Imagery" --> StaticMap
```

Key components:
- `GeoTools::GeocodeDeveloper()`: Primary geocoding method using NREL's API (powered by MapQuest)
- `GeoTools::GeocodeGoogle()`: Alternative geocoding using Google Maps API
- `GeoTools::StaticMap()`: Retrieves map imagery for visualization

The geocoding services are used by multiple components in SAM, including the NSRDB dialog, URDB zipcode search, and wave resource data retrieval.

Sources: [src/geotools.cpp](), [src/nsrdb.cpp:560-568](), [src/urdb.cpp:285-290]()

## REopt Integration

SAM integrates with NREL's REopt API to optimize battery sizing and dispatch for maximizing project net present value.

```mermaid
sequenceDiagram
    participant User
    participant SAM as "SAM Application"
    participant REopt as "NREL REopt API"
    
    User->>SAM: Request battery optimization
    SAM->>SAM: Validate inputs (time step, etc.)
    SAM->>SAM: Prepare system data for REopt
    SAM->>REopt: POST job request with system data
    REopt-->>SAM: Return job UUID
    
    loop Until Complete
        SAM->>REopt: Poll job status
        REopt-->>SAM: Return current status
    end
    
    REopt-->>SAM: Return optimization results
    SAM->>User: Display optimized battery size
    User->>SAM: Confirm application of results
    SAM->>SAM: Update battery capacity, power, and dispatch
```

The REopt integration provides:
1. Optimal battery sizing (capacity in kWh and power in kW)
2. Optimal battery dispatch schedule for maximizing economic value
3. Optional consideration of grid outage resilience

The integration is implemented through UI-level callbacks that:
1. Validate simulation inputs
2. Create a REopt API request with system data
3. Send data to the REopt API and poll for results
4. Apply the optimized battery size and dispatch to the SAM model

Sources: [deploy/runtime/ui/Battery REopt Optimization.json](), [deploy/runtime/ui/Battery Model Simple with REopt.json]()

## API Key Management

SAM uses a secure approach to manage API keys for external services. The keys are stored in the application and replaced at runtime in API requests.

```mermaid
flowchart TD
    APIRequest["API Request URL with\nPlaceholders"] 
    APIKeys["API Keys in SAM\n(Protected)"]
    ReplaceFn["URL Placeholder\nReplacement"]
    FinalRequest["Final API Request URL"]
    
    APIRequest --> ReplaceFn
    APIKeys --> ReplaceFn
    ReplaceFn --> FinalRequest
    FinalRequest --> ExternalService["External Web Service"]
```

Common placeholders in the `webapis.conf` file include:
- `<SAMAPIKEY>`: SAM's API key for NREL services
- `<GOOGLEAPIKEY>`: Google Maps API key
- `<BINGAPIKEY>`: Bing Maps API key
- `<GEOCODEAPIKEY>`: Geocoding service API key
- `<USEREMAIL>`: User's email for services requiring identification

This approach allows SAM to manage API access without exposing keys in configuration files or source code.

Sources: [deploy/runtime/webapis.conf](), [src/urdb.cpp:405](), [src/nsrdb.cpp:682-683]()

---

