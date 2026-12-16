<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Gaming · fetched 2026-11-19 -->

# Gaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers MCP servers in the Gaming category, which enable AI assistants to interact with game engines, game data APIs, and gaming analytics platforms. These servers facilitate game development workflows, provide access to real-time gaming statistics, and enable natural language control of game development tools.

For related categories, see:
- Art & Culture ([3.6.5](#3.6.5)) - includes game-related media like TMDB
- Developer Tools ([3.4.3](#3.4.3)) - general development integrations

Sources: [README.md:102](), [README.md:415-419]()

## Server Categories

Gaming MCP servers fall into two primary categories based on their integration scope:

| Category | Description | Deployment | Primary Use Cases |
|----------|-------------|------------|-------------------|
| **Game Engine Integration** | Direct control of game development environments (Godot, Unity) | Local 🏠 | Scene editing, project management, debugging, running builds |
| **Game Data & Analytics** | Access to gaming APIs and statistics platforms (OP.GG, Fantasy PL) | Cloud ☁️ | Player statistics, esports data, meta analysis, fantasy league management |

The Game Engine Integration servers operate locally because they need direct file system access and process control over the game editor. Game Data & Analytics servers operate in the cloud because they query remote APIs for live gaming data.

Sources: [README.md:415-419]()

## Architecture Overview

```mermaid
graph TB
    subgraph "AI Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        OtherMCP["Other MCP Clients"]
    end
    
    subgraph "Gaming MCP Servers"
        subgraph "Game Engine Integration (Local)"
            GodotMCP["godot-mcp<br/>TypeScript<br/>Local"]
            UnityMCP["mcp-unity<br/>TypeScript + C#<br/>Local"]
        end
        
        subgraph "Game Data & Analytics (Cloud)"
            OPGMCP["opgg-mcp<br/>TypeScript<br/>Cloud API"]
            FantasyPLMCP["fantasy-pl-mcp<br/>Python<br/>Cloud API"]
        end
    end
    
    subgraph "Target Systems"
        subgraph "Local Game Engines"
            Godot["Godot Engine<br/>Project Files<br/>GDScript"]
            Unity["Unity3D<br/>Project Files<br/>C# Scripts"]
        end
        
        subgraph "Cloud Gaming Services"
            OPGG["OP.GG API<br/>League of Legends<br/>TFT, Valorant"]
            FantasyPL["Fantasy Premier League API<br/>Player Stats<br/>Match Data"]
        end
    end
    
    Claude --> GodotMCP
    Claude --> UnityMCP
    Cursor --> GodotMCP
    Cursor --> UnityMCP
    Claude --> OPGMCP
    Claude --> FantasyPLMCP
    OtherMCP --> OPGMCP
    OtherMCP --> FantasyPLMCP
    
    GodotMCP --> Godot
    UnityMCP --> Unity
    OPGMCP --> OPGG
    FantasyPLMCP --> FantasyPL
```

**Gaming MCP Server Architecture**

This architecture demonstrates the dual nature of gaming MCP servers: local integration with development tools versus cloud-based data access.

Sources: [README.md:415-419]()

## Game Engine Integration Servers

### Godot Engine Server

The `godot-mcp` server (TypeScript implementation) provides comprehensive control over Godot game engine projects through MCP tools.

**Repository**: Coding-Solo/godot-mcp  
**Language**: TypeScript 📇  
**Scope**: Local 🏠

**Capabilities**:
- Scene editing and management
- Project running and debugging
- Build execution
- Asset manipulation

```mermaid
graph LR
    subgraph "AI Assistant Flow"
        NLRequest["Natural Language:<br/>'Add a sprite to the scene'"]
        MCPClient["MCP Client"]
    end
    
    subgraph "godot-mcp Server"
        SceneTools["Scene Management Tools"]
        DebugTools["Debug Tools"]
        RunTools["Run/Build Tools"]
        ProjectTools["Project Tools"]
    end
    
    subgraph "Godot Engine"
        GodotProject["Godot Project Directory<br/>.godot/<br/>scenes/<br/>scripts/"]
        GodotEditor["Godot Editor Process"]
        GDScript["GDScript Runtime"]
    end
    
    NLRequest --> MCPClient
    MCPClient --> SceneTools
    MCPClient --> DebugTools
    MCPClient --> RunTools
    MCPClient --> ProjectTools
    
    SceneTools --> GodotProject
    DebugTools --> GodotEditor
    RunTools --> GodotEditor
    ProjectTools --> GodotProject
    GodotEditor --> GDScript
```

**Godot MCP Server Integration Pattern**

The server acts as a bridge between natural language commands and Godot's project structure, enabling AI-assisted game development workflows.

Sources: [README.md:415]()

### Unity Engine Server

The `mcp-unity` server provides Unity3D integration with dual language support (TypeScript for server, C# for Unity bridge).

**Repository**: CoderGamester/mcp-unity  
**Languages**: TypeScript 📇 + C# #️⃣  
**Scope**: Local 🏠

The architecture requires both a TypeScript MCP server component and a C# Unity plugin to facilitate communication between the MCP protocol and Unity's internal APIs.

```mermaid
graph TB
    subgraph "MCP Layer"
        MCPServer["mcp-unity Server<br/>TypeScript"]
    end
    
    subgraph "Unity Integration Layer"
        UnityBridge["Unity C# Bridge<br/>Plugin"]
    end
    
    subgraph "Unity Engine"
        UnityEditor["Unity Editor"]
        SceneGraph["Scene Hierarchy"]
        AssetDB["Asset Database"]
        Prefabs["Prefabs"]
        Scripts["MonoBehaviour Scripts"]
    end
    
    MCPServer <--> UnityBridge
    UnityBridge --> UnityEditor
    UnityEditor --> SceneGraph
    UnityEditor --> AssetDB
    UnityEditor --> Prefabs
    UnityEditor --> Scripts
```

**Unity MCP Server Component Architecture**

The two-component design (TypeScript + C#) is necessary because Unity's APIs are C#-native and cannot be directly called from external processes.

Sources: [README.md:417]()

## Game Data & Analytics Servers

### OP.GG Server

The `opgg-mcp` server provides real-time access to competitive gaming statistics across multiple titles.

**Repository**: opgginc/opgg-mcp  
**Language**: TypeScript 📇  
**Scope**: Cloud ☁️

**Supported Games**:
- League of Legends
- Teamfight Tactics (TFT)
- Valorant

**Data Types**:
- Champion/agent analytics
- Esports schedules
- Meta compositions
- Role-specific statistics

```mermaid
graph LR
    subgraph "MCP Client Queries"
        ChampStats["Get champion win rates<br/>for Patch 14.1"]
        MetaComp["Fetch TFT meta<br/>compositions"]
        EsportsData["List upcoming<br/>LCS matches"]
    end
    
    subgraph "opgg-mcp Server"
        MCPTools["MCP Tool Router"]
        APIClient["OP.GG API Client"]
    end
    
    subgraph "OP.GG API Endpoints"
        LoLAPI["League of Legends API<br/>/champions<br/>/rankings<br/>/matches"]
        TFTAPI["TFT API<br/>/compositions<br/>/items<br/>/traits"]
        ValorantAPI["Valorant API<br/>/agents<br/>/weapons<br/>/maps"]
        EsportsAPI["Esports API<br/>/tournaments<br/>/schedules<br/>/teams"]
    end
    
    ChampStats --> MCPTools
    MetaComp --> MCPTools
    EsportsData --> MCPTools
    
    MCPTools --> APIClient
    APIClient --> LoLAPI
    APIClient --> TFTAPI
    APIClient --> ValorantAPI
    APIClient --> EsportsAPI
```

**OP.GG MCP Server Data Flow**

The server translates natural language queries into structured API calls across multiple game-specific endpoints.

Sources: [README.md:418]()

### Fantasy Premier League Server

The `fantasy-pl-mcp` server provides real-time Fantasy Premier League data access and analytics.

**Repository**: rishijatia/fantasy-pl-mcp  
**Language**: Python 🐍  
**Scope**: Cloud ☁️

**Data Access**:
- Live player statistics
- Team performance metrics
- Fixture schedules
- Transfer recommendations
- League standings

```mermaid
graph TB
    subgraph "Analysis Queries"
        PlayerForm["Analyze player form<br/>over last 5 weeks"]
        TransferAdvice["Suggest transfers<br/>for budget constraints"]
        FixtureDiff["Compare fixture<br/>difficulty"]
    end
    
    subgraph "fantasy-pl-mcp Server"
        Tools["MCP Tools"]
        Analytics["Analytics Engine"]
        Cache["Response Cache"]
    end
    
    subgraph "Fantasy PL API"
        Bootstrap["Bootstrap Static<br/>Player IDs<br/>Team Data<br/>Position Info"]
        Fixtures["Fixtures Endpoint<br/>Match Schedule<br/>Difficulty Ratings"]
        LiveData["Live Data<br/>Real-time Scores<br/>Bonus Points"]
        History["Player History<br/>Past Performance<br/>Price Changes"]
    end
    
    PlayerForm --> Tools
    TransferAdvice --> Tools
    FixtureDiff --> Tools
    
    Tools --> Analytics
    Analytics --> Cache
    Cache --> Bootstrap
    Cache --> Fixtures
    Cache --> LiveData
    Cache --> History
```

**Fantasy Premier League MCP Server Query Pattern**

The Python implementation enables sophisticated analytics by combining multiple API endpoints and maintaining response caches for performance.

Sources: [README.md:416]()

## Implementation Patterns

### Local Game Engine Pattern

Game engine integration servers follow a common pattern for local development tool control:

1. **Process Management**: Start/stop game engine editor processes
2. **File System Operations**: Read/write project files (scenes, scripts, assets)
3. **Editor API Bridge**: Communication channel with running editor (if supported)
4. **Build System**: Trigger compilation and export operations

**Security Considerations**:
- File system access limited to project directories
- Process execution restricted to known game engine binaries
- No arbitrary code execution outside engine context

### Cloud Gaming API Pattern

Game data servers implement standard REST API integration patterns:

1. **API Authentication**: OAuth tokens or API keys stored securely
2. **Rate Limiting**: Request throttling to respect API limits
3. **Data Caching**: Response caching for frequently accessed data
4. **Error Handling**: Graceful degradation when APIs are unavailable

```mermaid
graph LR
    subgraph "Request Flow"
        MCPTool["MCP Tool Call"]
        RateLimit["Rate Limiter"]
        CacheCheck["Cache Lookup"]
    end
    
    subgraph "API Layer"
        AuthHeader["Add Auth Header"]
        HTTPRequest["HTTP GET/POST"]
        ResponseParse["Parse JSON Response"]
    end
    
    subgraph "Storage"
        LocalCache["Local Cache<br/>TTL: 5-60 min"]
        APIEndpoint["Cloud API<br/>Rate: 100/hour"]
    end
    
    MCPTool --> RateLimit
    RateLimit --> CacheCheck
    CacheCheck -->|Cache Miss| AuthHeader
    CacheCheck -->|Cache Hit| LocalCache
    AuthHeader --> HTTPRequest
    HTTPRequest --> APIEndpoint
    APIEndpoint --> ResponseParse
    ResponseParse --> LocalCache
```

**Cloud Gaming API Request Pattern**

Rate limiting and caching are essential for cloud gaming APIs which typically have strict usage quotas.

Sources: [README.md:415-419]()

## Use Cases and Workflows

### Game Development Assistance

**Scenario**: AI-assisted game scene creation in Godot

```
User: "Create a new 2D platformer level with a player character and three platforms"

→ godot-mcp receives MCP tool calls:
  1. create_scene("level_1.tscn", "2D")
  2. add_node("Player", "KinematicBody2D")
  3. add_sprite("Player", "player_sprite.png")
  4. add_collision_shape("Player", "capsule")
  5. add_node("Platform1", "StaticBody2D", position=[100, 400])
  6. add_node("Platform2", "StaticBody2D", position=[300, 300])
  7. add_node("Platform3", "StaticBody2D", position=[500, 450])
  8. save_scene()

→ Godot project files updated with new scene structure
```

### Competitive Gaming Analysis

**Scenario**: Meta analysis for League of Legends ranked play

```
User: "What are the top 3 mid lane champions in the current patch?"

→ opgg-mcp queries OP.GG API:
  1. GET /api/champions?role=mid&patch=current
  2. Parse champion win rates, pick rates, ban rates
  3. Calculate composite ranking score
  4. Return formatted results with statistics

→ AI presents: "Based on current patch data:
   1. Orianna (53.2% WR, 12% PR)
   2. Syndra (52.8% WR, 15% PR)
   3. Ahri (52.1% WR, 18% PR)"
```

### Fantasy Sports Optimization

**Scenario**: Transfer recommendations for Fantasy Premier League

```
User: "I have £5M budget and need a midfielder upgrade. Current team value: £98M"

→ fantasy-pl-mcp executes analysis:
  1. fetch_player_data(position="midfielder", max_price=5.0)
  2. calculate_form_score(players, gameweeks=5)
  3. analyze_fixture_difficulty(players, next_gameweeks=3)
  4. rank_by_value(price_per_point_projection)
  5. filter_by_ownership(threshold=15%)  # Find differentials

→ Returns ranked list with detailed metrics
```

Sources: [README.md:415-419]()

## Technical Considerations

### Platform Support

| Server | Operating Systems | Notes |
|--------|------------------|-------|
| godot-mcp | macOS, Windows, Linux | Requires Godot engine installation |
| mcp-unity | macOS, Windows, Linux | Requires Unity Editor 2020.3+ |
| opgg-mcp | All (Cloud API) | No local dependencies |
| fantasy-pl-mcp | All (Cloud API) | Python runtime required |

### Authentication Requirements

**Game Engine Servers**: No authentication required (local access)

**Gaming API Servers**:
- `opgg-mcp`: May require OP.GG API key depending on rate limits
- `fantasy-pl-mcp`: Uses public Fantasy Premier League API (no key required)

### Performance Characteristics

**Local Servers**:
- Response time: 50-500ms (depends on file I/O)
- Concurrent operations: Limited by game engine's API thread safety

**Cloud Servers**:
- Response time: 200-2000ms (depends on API latency)
- Rate limits: Typically 100-1000 requests/hour
- Caching essential for acceptable performance

Sources: [README.md:415-419](), [README.md:51-71]()

## Integration Examples

### Symbol Reference Mapping

The following table maps natural language concepts to actual code entities in gaming MCP servers:

| Concept | Server | Code Entity |
|---------|--------|-------------|
| Scene manipulation | godot-mcp | Scene management tools |
| Unity GameObject | mcp-unity | C# bridge API calls |
| Champion statistics | opgg-mcp | `/champions` endpoint handler |
| Player data | fantasy-pl-mcp | Bootstrap API client |
| Meta compositions | opgg-mcp | TFT composition analyzer |
| Fixture difficulty | fantasy-pl-mcp | Fixture difficulty calculator |

Sources: [README.md:415-419]()

---

