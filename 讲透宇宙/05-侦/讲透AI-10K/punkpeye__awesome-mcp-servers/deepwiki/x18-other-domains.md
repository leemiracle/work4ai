<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Other Domains · fetched 2026-11-19 -->

# Other Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ko.md](README-ko.md)
- [README-th.md](README-th.md)
- [README.md](README.md)

</details>



This page documents MCP server implementations for specialized vertical domains beyond the major categories of Finance, Medicine, Legal, Gaming, and Arts & Culture. These servers address niche industry sectors and specialized use cases including aerospace operations, embedded systems control, location services, travel planning, sports data, translation, and marketing automation.

For major domain-specific servers, see:
- Finance & Fintech: [3.6.1](#3.6.1)
- Biology & Medicine: [3.6.2](#3.6.2)  
- Legal & Regulations: [3.6.3](#3.6.3)
- Gaming: [3.6.4](#3.6.4)
- Art, Culture & Media: [3.6.5](#3.6.5)

## Domain Taxonomy

The repository categorizes these specialized servers into several distinct vertical markets, each serving specific industry needs with dedicated APIs and data sources.

**Domain Categories Overview**

```mermaid
graph TB
    subgraph "Infrastructure Domains"
        Aerospace["🚀 Aerospace & Astrodynamics<br/>IO-Aerospace-software-community/mcp-server<br/>.NET-based ephemeris & orbital calculations"]
        Embedded["📟 Embedded Systems<br/>stack-chan/stack-chan (M5Stack)<br/>esp-rainmaker-mcp (ESP devices)"]
        Location["🗺️ Location Services<br/>Google Maps, Weather, QGIS<br/>Geocoding, IP geolocation"]
    end
    
    subgraph "Consumer Services"
        Travel["🚆 Travel & Transportation<br/>Airbnb, NS trains, National Parks<br/>TripAdvisor integration"]
        Sports["🏃 Sports & Recreation<br/>firstcycling-mcp<br/>mcp-afl-server"]
        Translation["🌎 Translation<br/>translated/lara-mcp<br/>Lara Translation API"]
    end
    
    subgraph "Business Domains"
        Marketing["🎯 Marketing<br/>TikTok Ads API<br/>OSP marketing tools"]
        CDP["👤 Customer Data Platforms<br/>iaptic, Tinybird, Unomi<br/>Chart generation (AntV, ECharts)"]
    end
    
    style Aerospace fill:#f9f9f9
    style Embedded fill:#f9f9f9
    style Location fill:#f9f9f9
```

Sources: [README.md:155-520]()

## Aerospace & Astrodynamics

The aerospace domain provides specialized computational tools for orbital mechanics, spacecraft trajectory calculations, and time system conversions critical for space mission planning.

### IO Aerospace MCP Server

The `IO-Aerospace-software-community/mcp-server` implements a .NET-based MCP server providing astrodynamics calculation capabilities through the Model Context Protocol.

| Feature | Implementation |
|---------|---------------|
| Language | C# (.NET) |
| Transport | STDIO and SSE |
| Deployment | Docker and native .NET |
| Key Functions | Ephemeris calculations, orbital conversions, DSS tools, time conversions, unit/math utilities |

**Architecture**

```mermaid
graph TB
    MCPClient[MCP Client<br/>Claude Desktop, etc.]
    
    subgraph "IO-Aerospace-Server"
        STDIOTransport[STDIO Transport<br/>local execution]
        SSETransport[SSE Transport<br/>HTTP endpoints]
        
        subgraph "Core Services"
            EphemerisService[Ephemeris Service<br/>spacecraft positions]
            OrbitalConv[Orbital Conversions<br/>coordinate transforms]
            DSSTools[DSS Tools<br/>Deep Space Network]
            TimeConv[Time Conversions<br/>UTC/TDB/TAI]
            MathUtils[Math Utilities<br/>vector operations]
        end
    end
    
    ExternalAPIs[External APIs<br/>JPL Horizons, SPICE]
    
    MCPClient -->|stdio/SSE| STDIOTransport
    MCPClient -->|HTTP| SSETransport
    
    STDIOTransport --> EphemerisService
    STDIOTransport --> OrbitalConv
    STDIOTransport --> DSSTools
    STDIOTransport --> TimeConv
    STDIOTransport --> MathUtils
    
    SSETransport --> EphemerisService
    SSETransport --> OrbitalConv
    SSETransport --> DSSTools
    SSETransport --> TimeConv
    SSETransport --> MathUtils
    
    EphemerisService -.queries.-> ExternalAPIs
```

Sources: [README.md:157-158]()

## Embedded Systems

Embedded systems servers enable AI control of IoT devices, microcontroller platforms, and specialized hardware through MCP interfaces.

### Stack-chan (M5Stack)

`stack-chan/stack-chan` is a JavaScript-based MCP server for controlling M5Stack embedded robots, providing AI-driven interaction and emotional expression capabilities.

| Component | Technology |
|-----------|-----------|
| Platform | M5Stack (ESP32-based) |
| Language | JavaScript (Node.js) |
| Features | AI control, emotional expressions, sensor integration |
| Scope | Local (📟 Embedded) |

### ESP RainMaker MCP

The official Espressif `esp-rainmaker-mcp` server provides management and control of ESP RainMaker IoT devices.

| Component | Details |
|-----------|---------|
| Vendor | Espressif (official 🎖️) |
| Language | Python |
| Platforms | Cloud ☁️, Local 🏠, Embedded 📟 |
| Capabilities | Device management, control commands, status monitoring |

**Embedded Systems Communication Flow**

```mermaid
graph LR
    AIClient[AI Client<br/>Claude, Cursor]
    
    subgraph "MCP Servers"
        StackChanServer[stack-chan-mcp<br/>JavaScript server]
        RainMakerServer[esp-rainmaker-mcp<br/>Python server]
    end
    
    subgraph "Embedded Devices"
        M5Stack[M5Stack Robot<br/>ESP32 + sensors]
        ESPDevices[ESP RainMaker Devices<br/>IoT endpoints]
    end
    
    RainMakerCloud[ESP RainMaker Cloud<br/>device registry]
    
    AIClient -->|MCP Protocol| StackChanServer
    AIClient -->|MCP Protocol| RainMakerServer
    
    StackChanServer -->|Serial/WiFi| M5Stack
    RainMakerServer -->|MQTT| ESPDevices
    RainMakerServer -->|REST API| RainMakerCloud
```

Sources: [README.md:517-520](), [README.md:261]()

## Location Services

Location services provide geospatial data, mapping, geocoding, weather information, and time zone handling through various API integrations.

### Core Location Services

| Server | Language | APIs/Services | Key Features |
|--------|----------|---------------|--------------|
| `@modelcontextprotocol/server-google-maps` | TypeScript 📇 | Google Maps API | Location services, routing, place details |
| `isdaniel/mcp_weather_server` | Python 🐍 | open-meteo.com | Weather data retrieval |
| `SecretiveShell/MCP-timeserver` | Python 🐍 | System time | Time zone access, local time |
| `webcoderz/MCP-Geo` | Python 🐍 | nominatim, ArcGIS, Bing | Geocoding services |
| `@briandconnelly/mcp-server-ipinfo` | Python 🐍 | IPInfo API | IP geolocation, network info |
| `QGIS MCP` | - | QGIS Desktop | GIS operations, project management |
| `kukapay/nearby-search-mcp` | Python 🐍 | IP-based detection | Nearby places search |

**Location Services Architecture**

```mermaid
graph TB
    subgraph "AI Client Layer"
        Claude[Claude Desktop]
        IDE[IDE with MCP<br/>Cursor, Windsurf]
    end
    
    subgraph "MCP Server Layer"
        GoogleMaps[server-google-maps<br/>TypeScript]
        Weather[mcp_weather_server<br/>Python]
        Timeserver[MCP-timeserver<br/>Python]
        Geocoding[MCP-Geo<br/>Python]
        IPInfo[mcp-server-ipinfo<br/>Python]
        QGIS[qgis_mcp<br/>QGIS integration]
        NearbySearch[nearby-search-mcp<br/>Python]
    end
    
    subgraph "External APIs"
        GMapsAPI[Google Maps API]
        OpenMeteo[open-meteo.com]
        Nominatim[Nominatim OSM]
        ArcGISAPI[ArcGIS API]
        BingAPI[Bing Maps API]
        IPInfoAPI[IPInfo.io API]
    end
    
    subgraph "Local Services"
        SystemTime[System Clock]
        QGISDesktop[QGIS Desktop App]
    end
    
    Claude -->|MCP| GoogleMaps
    Claude -->|MCP| Weather
    Claude -->|MCP| Timeserver
    IDE -->|MCP| Geocoding
    IDE -->|MCP| IPInfo
    IDE -->|MCP| QGIS
    IDE -->|MCP| NearbySearch
    
    GoogleMaps -->|REST| GMapsAPI
    Weather -->|REST| OpenMeteo
    Timeserver -->|Local| SystemTime
    Geocoding -->|REST| Nominatim
    Geocoding -->|REST| ArcGISAPI
    Geocoding -->|REST| BingAPI
    IPInfo -->|REST| IPInfoAPI
    QGIS -->|IPC| QGISDesktop
    NearbySearch -->|IP Detect| IPInfoAPI
```

Sources: [README.md:412-423]()

### QGIS Integration

The `qgis_mcp` server connects QGIS Desktop to Claude AI, enabling:
- Prompt-assisted project creation
- Layer loading and management
- Code execution within QGIS context
- Spatial analysis operations

Sources: [README.md:421]()

## Sports & Recreation

Sports domain servers provide access to competitive cycling data and Australian Football League statistics through specialized APIs.

### Sports Data Servers

| Server | Domain | Data Source | Features |
|--------|--------|-------------|----------|
| `r-huijts/firstcycling-mcp` | Cycling | firstcycling.com | Race data, results, rider stats, start lists |
| `willvelida/mcp-afl-server` | Australian Football | Squiggle API | AFL teams, ladder, match results, predictions, power rankings |

**Sports Data Architecture**

```mermaid
graph TB
    AIAssistant[AI Assistant<br/>sports analysis]
    
    subgraph "MCP Servers"
        CyclingMCP[firstcycling-mcp<br/>TypeScript]
        AFLMCP[mcp-afl-server<br/>TypeScript]
    end
    
    subgraph "Data Sources"
        FirstCycling[firstcycling.com<br/>cycling race database]
        SquiggleAPI[Squiggle API<br/>AFL statistics]
    end
    
    subgraph "Data Types"
        direction TB
        CyclingData["Race Results<br/>Rider Profiles<br/>Start Lists<br/>Historical Stats"]
        AFLData["Teams<br/>Ladder<br/>Match Results<br/>Predictions<br/>Power Rankings"]
    end
    
    AIAssistant -->|natural language queries| CyclingMCP
    AIAssistant -->|natural language queries| AFLMCP
    
    CyclingMCP -->|HTTP scraping| FirstCycling
    AFLMCP -->|REST API| SquiggleAPI
    
    FirstCycling -.provides.-> CyclingData
    SquiggleAPI -.provides.-> AFLData
```

Sources: [README.md:493-499]()

## Travel & Transportation

Travel servers integrate with accommodation platforms, transportation networks, and tourism databases to enable trip planning and travel information retrieval.

### Travel Service Integrations

| Server | Service | Language | Capabilities |
|--------|---------|----------|--------------|
| Airbnb MCP server | Airbnb | TypeScript 📇 | Search properties, accommodation details |
| NS MCP server | Dutch Railways | TypeScript 📇 | Train schedules, real-time updates, route planning |
| `KyrieTangSheng/mcp-server-nationalparks` | US National Parks | TypeScript 📇 | Park details, alerts, visitor centers, campgrounds, events |
| `pab1it0/tripadvisor-mcp` | TripAdvisor | TypeScript 📇 / Python 🐍 | Location data, reviews, photos |

**Travel Services Flow**

```mermaid
graph TB
    TravelPlanner[AI Travel Planner<br/>itinerary generation]
    
    subgraph "Accommodation"
        AirbnbMCP[mcp-server-airbnb<br/>TypeScript]
        AirbnbAPI[Airbnb Search API]
    end
    
    subgraph "Transportation"
        NSServer[ns-mcp-server<br/>TypeScript]
        NSRailAPI[NS Rail API<br/>Netherlands]
    end
    
    subgraph "Attractions"
        NPSServer[mcp-server-nationalparks<br/>TypeScript]
        NPSAPI[National Park Service API<br/>nps.gov]
        
        TripAdvisorServer[tripadvisor-mcp<br/>TypeScript/Python]
        TripAdvisorAPI[TripAdvisor API]
    end
    
    TravelPlanner -->|find accommodation| AirbnbMCP
    TravelPlanner -->|check trains| NSServer
    TravelPlanner -->|discover parks| NPSServer
    TravelPlanner -->|read reviews| TripAdvisorServer
    
    AirbnbMCP -->|REST| AirbnbAPI
    NSServer -->|REST| NSRailAPI
    NPSServer -->|REST| NPSAPI
    TripAdvisorServer -->|REST| TripAdvisorAPI
```

Sources: [README.md:506-514]()

### National Parks Service Integration

The `mcp-server-nationalparks` provides comprehensive access to US National Park data:
- Park details and descriptions
- Current alerts and warnings
- Visitor center locations and hours
- Campground availability
- Special events and programs

Sources: [README.md:512]()

## Translation Services

Translation domain focuses on language conversion capabilities for international content adaptation.

### Lara Translation MCP

The `translated/lara-mcp` server is the official implementation from Translated SRL, providing enterprise-grade translation through the Lara Translation API.

| Feature | Details |
|---------|---------|
| Vendor | Translated (official 🎖️) |
| Language | TypeScript 📇 |
| Scope | Cloud ☁️ |
| Capabilities | Language detection, context-aware translation |

**Translation Service Architecture**

```mermaid
graph LR
    AIApp[AI Application<br/>content localization]
    
    LaraMCP[lara-mcp<br/>TypeScript server]
    
    subgraph "Lara Translation API"
        LanguageDetection[Language Detection<br/>auto-identify source]
        ContextTranslation[Context-Aware Translation<br/>domain-specific]
        QualityControl[Quality Assurance<br/>terminology consistency]
    end
    
    TranslationMemory[Translation Memory<br/>previous translations]
    Glossaries[Domain Glossaries<br/>terminology databases]
    
    AIApp -->|MCP Protocol| LaraMCP
    LaraMCP -->|HTTPS API| LanguageDetection
    LaraMCP -->|HTTPS API| ContextTranslation
    LaraMCP -->|HTTPS API| QualityControl
    
    ContextTranslation -.references.-> TranslationMemory
    ContextTranslation -.uses.-> Glossaries
```

Sources: [README.md:500-505]()

## Marketing & Advertising

Marketing servers provide campaign management and content creation tools for digital advertising platforms.

### Marketing Automation Tools

| Server | Platform | Language | Capabilities |
|--------|----------|----------|--------------|
| `AdsMCP/tiktok-ads-mcp-server` | TikTok Ads | Python 🐍 | Campaign management, performance analysis, OAuth flow |
| Open Strategy Partners | Marketing tools | Python 🐍 | Writing style guides, product value mapping, editing |

**TikTok Ads Integration Architecture**

```mermaid
graph TB
    MarketingAI[AI Marketing Assistant<br/>campaign optimization]
    
    subgraph "MCP Server"
        TikTokMCP[tiktok-ads-mcp-server<br/>Python]
        OAuthHandler[OAuth Handler<br/>authentication flow]
    end
    
    subgraph "TikTok Ads API"
        CampaignMgmt[Campaign Management<br/>create/update campaigns]
        PerformanceAPI[Performance Analytics<br/>metrics/reporting]
        AudienceAPI[Audience Management<br/>targeting/segmentation]
        CreativeAPI[Creative Handling<br/>ad assets]
    end
    
    TikTokPlatform[TikTok Ads Platform<br/>advertiser account]
    
    MarketingAI -->|MCP Protocol| TikTokMCP
    TikTokMCP -->|OAuth 2.0| OAuthHandler
    OAuthHandler -->|authorize| TikTokPlatform
    
    TikTokMCP -->|REST| CampaignMgmt
    TikTokMCP -->|REST| PerformanceAPI
    TikTokMCP -->|REST| AudienceAPI
    TikTokMCP -->|REST| CreativeAPI
```

Sources: [README.md:424-430]()

### Open Strategy Partners Marketing Tools

The `osp_marketing_tools` provides content creation and brand management utilities:
- Writing style guides and tone management
- Editing code standards
- Product marketing value map generation
- Brand voice consistency tools

Sources: [README.md:429]()

## Customer Data Platforms

Customer Data Platforms (CDP) category includes servers for data visualization, customer profile management, and business intelligence aggregation.

### CDP Server Implementations

| Server | Vendor | Language | Purpose |
|--------|--------|----------|---------|
| `@antv/mcp-server-chart` | AntV (official 🎖️) | TypeScript 📇 | Chart generation using AntV |
| `hustcc/mcp-echarts` | - | TypeScript 📇 | Dynamic charts with Apache ECharts |
| `hustcc/mcp-mermaid` | - | TypeScript 📇 | Mermaid diagrams |
| `@iaptic/mcp-server-iaptic` | iaptic (official 🎖️) | TypeScript 📇 | Customer purchases, transaction data, app revenue |
| `OpenDataMCP/OpenDataMCP` | - | Python 🐍 | Connect open data to LLMs |
| `sergehuber/inoyu-mcp-unomi-server` | - | TypeScript 📇 | Apache Unomi CDP profiles |
| `tinybirdco/mcp-tinybird` | Tinybird (official 🎖️) | Python 🐍 | Tinybird workspace interaction |

**Customer Data Platform Architecture**

```mermaid
graph TB
    DataAnalyst[Data Analyst<br/>AI-assisted]
    
    subgraph "Visualization Servers"
        AntVServer[mcp-server-chart<br/>AntV visualizations]
        EChartsServer[mcp-echarts<br/>Apache ECharts]
        MermaidServer[mcp-mermaid<br/>diagram generation]
    end
    
    subgraph "CDP Servers"
        IapticServer[mcp-server-iaptic<br/>app revenue analytics]
        UnomiServer[inoyu-mcp-unomi-server<br/>Apache Unomi profiles]
        TinybirdServer[mcp-tinybird<br/>real-time analytics]
        OpenDataServer[OpenDataMCP<br/>open data integration]
    end
    
    subgraph "Data Sources"
        IapticPlatform[iaptic.com<br/>IAP data]
        UnomiDB[Apache Unomi CDP<br/>customer profiles]
        TinybirdWS[Tinybird Workspace<br/>streaming data]
        OpenDataSets[Public Datasets<br/>government, research]
    end
    
    DataAnalyst -->|create charts| AntVServer
    DataAnalyst -->|create charts| EChartsServer
    DataAnalyst -->|create diagrams| MermaidServer
    
    DataAnalyst -->|query revenue| IapticServer
    DataAnalyst -->|access profiles| UnomiServer
    DataAnalyst -->|analyze streams| TinybirdServer
    DataAnalyst -->|fetch open data| OpenDataServer
    
    IapticServer -->|REST API| IapticPlatform
    UnomiServer -->|REST API| UnomiDB
    TinybirdServer -->|REST API| TinybirdWS
    OpenDataServer -->|various APIs| OpenDataSets
```

Sources: [README.md:404-415]()

### Chart Generation Servers

Both `mcp-server-chart` (AntV) and `mcp-echarts` (Apache ECharts) enable AI-driven dynamic chart generation:

**AntV Features:**
- 20+ chart types (line, bar, pie, scatter, etc.)
- Statistical visualizations
- Geographic maps
- Relationship graphs

**ECharts Features:**
- Extensive chart library
- Real-time data updates
- Interactive visualizations
- Export capabilities (PNG, SVG, PDF)

Sources: [README.md:408-410]()

### Tinybird Integration

The `mcp-tinybird` server connects to Tinybird workspaces for real-time analytics on streaming data:
- Query time-series data
- Access API endpoints
- Analyze streaming pipelines
- Monitor data quality

Sources: [README.md:414]()

## Cross-Domain Patterns

Several architectural patterns emerge across these specialized domains:

**Common Implementation Patterns**

```mermaid
graph TB
    subgraph "API Integration Pattern"
        MCPServer1[MCP Server]
        ExternalAPI1[External REST API]
        MCPServer1 -->|HTTP/HTTPS| ExternalAPI1
    end
    
    subgraph "Cloud Platform Pattern"
        MCPServer2[MCP Server]
        CloudService[Cloud Platform<br/>OAuth/API Key]
        MCPServer2 -->|authenticated| CloudService
    end
    
    subgraph "Local Device Pattern"
        MCPServer3[MCP Server]
        LocalHW[Local Hardware/App]
        MCPServer3 -->|IPC/Serial/WiFi| LocalHW
    end
    
    subgraph "Data Aggregation Pattern"
        MCPServer4[MCP Server]
        MultiSource1[Data Source 1]
        MultiSource2[Data Source 2]
        MultiSource3[Data Source 3]
        MCPServer4 --> MultiSource1
        MCPServer4 --> MultiSource2
        MCPServer4 --> MultiSource3
    end
```

| Pattern | Examples | Authentication |
|---------|----------|----------------|
| API Integration | Google Maps, Weather, TripAdvisor | API keys |
| Cloud Platform | TikTok Ads, ESP RainMaker | OAuth 2.0 |
| Local Device | QGIS, M5Stack | Direct connection |
| Data Aggregation | Geocoding (multi-provider), Open Data | Mixed |

Sources: [README.md:155-520]()

## Deployment Considerations

These specialized domain servers typically require specific deployment configurations:

**Deployment Requirements by Domain**

| Domain | Common Requirements | Special Considerations |
|--------|---------------------|------------------------|
| Aerospace | .NET runtime, Docker support | High-precision math libraries |
| Embedded | Serial/WiFi access | Device firmware compatibility |
| Location | API keys (Google, IPInfo) | Rate limiting, quota management |
| Sports | Stable API endpoints | Data freshness, caching strategy |
| Travel | Multiple API keys | Booking integration complexity |
| Translation | Enterprise API access | Language model versions |
| Marketing | OAuth credentials | Campaign permission scopes |
| CDP | Database connections | Data privacy compliance |

Sources: [README.md:52-77](), [README.md:155-520]()

---

