<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Art, Culture & Media · fetched 2026-11-13 -->

# Art, Culture & Media

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ja.md](README-ja.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



This page documents MCP servers that provide access to artistic, cultural, and media content. These servers enable AI models to interact with entertainment databases, museum collections, creative production tools, and cultural heritage resources. The category spans from consumer media platforms (movies, books, music) to professional creative tools (video editing, 3D modeling, audio production) and specialized cultural content (religious texts, historical archives, astrology).

For general media processing capabilities, see [Multimedia Process](#3.7). For browser-based content retrieval, see [Browser Automation](#3.3.1). For general search and data extraction from the web, see [Search & Data Extraction](#3.5.2).

## Overview

Art, Culture & Media servers provide interfaces to diverse content sources and creation tools across five primary domains:

1. **Entertainment Media Databases**: APIs for movies, TV, books, anime, and manga
2. **Museum & Cultural Institutions**: Digital collections and historical archives
3. **Creative Production Tools**: Software for 3D modeling, animation, video editing, and pixel art
4. **Music & Audio Production**: DAWs, music databases, and audio processing tools
5. **AI-Powered Media Generation**: Services for creating images, videos, and music

**Category Taxonomy**

```mermaid
graph TB
    ArtCulture["Art, Culture & Media Servers"]
    
    subgraph "Entertainment Media"
        Movies["Movie/TV Databases<br/>TMDB API"]
        Books["Book Information<br/>Open Library API"]
        Anime["Anime/Manga<br/>AniList API"]
        Music["Music Databases<br/>Discogs API"]
    end
    
    subgraph "Museums & Cultural"
        MetMuseum["Metropolitan Museum<br/>Collection API"]
        Smithsonian["Smithsonian Open Access<br/>Collections"]
        Rijksmuseum["Rijksmuseum<br/>Artwork API"]
        Historical["Historical Archives<br/>War Sources API"]
    end
    
    subgraph "Creative Production"
        Blender["3D Modeling<br/>Blender API"]
        Maya["3D Animation<br/>Maya API"]
        Manim["Mathematical Animation<br/>Manim Library"]
        Aseprite["Pixel Art<br/>Aseprite API"]
        SVG["Vector Graphics<br/>SVG Generation"]
    end
    
    subgraph "Video & Audio"
        DaVinci["Video Editing<br/>DaVinci Resolve API"]
        VideoEdit["Video Management<br/>Custom Processing"]
        REAPER["Audio Production<br/>REAPER DAW"]
    end
    
    subgraph "AI Generation"
        FalAI["Multi-Modal Generation<br/>FLUX, Stable Diffusion<br/>MusicGen"]
    end
    
    subgraph "Specialized"
        Quran["Religious Text<br/>Quran.com API"]
        Bazi["Cultural Analysis<br/>Chinese Astrology"]
        Travel["Experience Planning<br/>Travel API"]
        Printing["3D Printing<br/>OctoPrint Integration"]
        Robotics["Robotics Simulation<br/>Isaac Sim"]
    end
    
    ArtCulture --> Movies
    ArtCulture --> Books
    ArtCulture --> Anime
    ArtCulture --> Music
    ArtCulture --> MetMuseum
    ArtCulture --> Smithsonian
    ArtCulture --> Rijksmuseum
    ArtCulture --> Historical
    ArtCulture --> Blender
    ArtCulture --> Maya
    ArtCulture --> Manim
    ArtCulture --> Aseprite
    ArtCulture --> SVG
    ArtCulture --> DaVinci
    ArtCulture --> VideoEdit
    ArtCulture --> REAPER
    ArtCulture --> FalAI
    ArtCulture --> Quran
    ArtCulture --> Bazi
    ArtCulture --> Travel
    ArtCulture --> Printing
    ArtCulture --> Robotics
```

Sources: [README.md:159-185]()

## Entertainment Media Databases

Entertainment media database servers provide search and retrieval capabilities for movies, TV shows, books, anime, manga, and music. These servers integrate with public APIs and enable AI assistants to access comprehensive metadata about entertainment content.

### Movie and TV Content

**TMDB Integration** ([wizzy-mcp-tmdb](https://github.com/drakonkat/wizzy-mcp-tmdb))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **API**: The Movie Database (TMDB)
- **Capabilities**: Search movies, TV shows, and people; retrieve detailed information including cast, crew, ratings, and release data

### Book Information

**Open Library Integration** ([mcp-open-library](https://github.com/8enSmith/mcp-open-library))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **API**: Open Library API
- **Capabilities**: Search book information, access metadata including authors, publication dates, editions, and cover images

### Anime and Manga

**AniList Integration** ([anilist-mcp](https://github.com/yuna0x0/anilist-mcp))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **API**: AniList GraphQL API
- **Capabilities**: Query anime and manga information, access user lists, ratings, and recommendations

### Music Databases

**Discogs Integration** ([discogs-mcp-server](https://github.com/cswkim/discogs-mcp-server))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **API**: Discogs API
- **Capabilities**: Search music releases, artists, and labels; access detailed discography and release information

**Integration Pattern**

```mermaid
graph LR
    AIClient["AI Client<br/>Claude, Cursor, etc."]
    
    subgraph "MCP Layer"
        TMDB["wizzy-mcp-tmdb<br/>TypeScript Server"]
        OpenLib["mcp-open-library<br/>TypeScript Server"]
        AniList["anilist-mcp<br/>TypeScript Server"]
        Discogs["discogs-mcp-server<br/>TypeScript Server"]
    end
    
    subgraph "External APIs"
        TMDBAPI["TMDB API<br/>themoviedb.org"]
        OpenLibAPI["Open Library API<br/>openlibrary.org"]
        AniListAPI["AniList API<br/>GraphQL Endpoint"]
        DiscogsAPI["Discogs API<br/>discogs.com"]
    end
    
    AIClient -->|"MCP Protocol"| TMDB
    AIClient -->|"MCP Protocol"| OpenLib
    AIClient -->|"MCP Protocol"| AniList
    AIClient -->|"MCP Protocol"| Discogs
    
    TMDB -->|"HTTP/REST"| TMDBAPI
    OpenLib -->|"HTTP/REST"| OpenLibAPI
    AniList -->|"GraphQL"| AniListAPI
    Discogs -->|"HTTP/REST"| DiscogsAPI
```

Sources: [README.md:163-169,184]()

## Museum and Cultural Institution APIs

Museum and cultural institution servers provide programmatic access to digital art collections, historical archives, and cultural heritage databases. These integrations enable AI models to search, retrieve, and analyze artworks, historical documents, and cultural artifacts.

### Art Museum Collections

**Metropolitan Museum of Art** ([metmuseum-mcp](https://github.com/mikechao/metmuseum-mcp))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **API**: Met Museum Collection API
- **Collection Size**: 500,000+ objects
- **Capabilities**: Search artworks, retrieve high-resolution images, access metadata including artist, date, medium, and provenance

**Rijksmuseum** ([rijksmuseum-mcp](https://github.com/r-huijts/rijksmuseum-mcp))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **API**: Rijksmuseum API
- **Focus**: Dutch Golden Age and European art
- **Capabilities**: Artwork search with filters, collection browsing, detailed artwork information

**Smithsonian Institution** ([smithsonian-mcp](https://github.com/molanojustin/smithsonian-mcp))

- **Technology**: Python
- **Scope**: Cloud service (☁️)
- **API**: Smithsonian Open Access API
- **Collection Scope**: 19 museums and galleries, 21 libraries
- **Capabilities**: Search across all Smithsonian collections, access 3D models, high-resolution images, and comprehensive metadata

### Historical Archives

**War Sources (Oorlogsbronnen)** ([oorlogsbronnen-mcp](https://github.com/r-huijts/oorlogsbronnen-mcp))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **Content**: WWII records from the Netherlands (1940-1945)
- **Data Types**: Photographs, documents, personal records, military records
- **Capabilities**: Historical research, genealogical queries, photograph retrieval

**Museum API Architecture**

```mermaid
graph TB
    Query["AI Query:<br/>Find paintings by Rembrandt<br/>from 1650-1660"]
    
    subgraph "MCP Servers"
        Met["metmuseum-mcp<br/>Met Museum API Client"]
        Rijks["rijksmuseum-mcp<br/>Rijksmuseum API Client"]
        Smith["smithsonian-mcp<br/>Smithsonian API Client"]
    end
    
    subgraph "Museum APIs"
        MetAPI["Met Collection API<br/>collectionapi.metmuseum.org"]
        RijksAPI["Rijksmuseum API<br/>rijksmuseum.nl/api"]
        SmithAPI["Smithsonian Open Access<br/>edan.si.edu"]
    end
    
    subgraph "Response Data"
        MetaData["Artwork Metadata:<br/>Title, Artist, Date<br/>Medium, Dimensions<br/>Accession Number"]
        Images["Image URLs:<br/>Thumbnails<br/>High-Resolution<br/>3D Models"]
        Context["Contextual Info:<br/>Provenance<br/>Exhibition History<br/>Related Works"]
    end
    
    Query --> Met
    Query --> Rijks
    Query --> Smith
    
    Met --> MetAPI
    Rijks --> RijksAPI
    Smith --> SmithAPI
    
    MetAPI --> MetaData
    MetAPI --> Images
    MetAPI --> Context
    
    RijksAPI --> MetaData
    RijksAPI --> Images
    
    SmithAPI --> MetaData
    SmithAPI --> Images
    SmithAPI --> Context
```

Sources: [README.md:174-181]()

## Creative Production Tools

Creative production tool servers provide AI-powered interfaces to professional software applications for 3D modeling, animation, pixel art, and vector graphics. These servers enable AI assistants to control creative applications through their native APIs.

### 3D Modeling and Animation

**Blender Integration** ([blender-mcp](https://github.com/ahujasid/blender-mcp))

- **Technology**: Python
- **Scope**: Local service (🏠)
- **API**: Blender Python API (bpy)
- **Capabilities**: 
  - Scene manipulation (object creation, transformation, deletion)
  - Material and texture management
  - Rendering control
  - Animation keyframe manipulation

**Autodesk Maya Integration** ([MayaMCP](https://github.com/PatrickPalmer/MayaMCP))

- **Technology**: Python
- **Scope**: Local service (🏠)
- **API**: Maya Python API (maya.cmds)
- **Capabilities**:
  - Node graph manipulation
  - Rigging and deformation
  - Animation curve editing
  - Rendering pipeline control

**NVIDIA Isaac Sim Integration** ([isaac-sim-mcp](https://github.com/omni-mcp/isaac-sim-mcp))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **Platform**: NVIDIA Isaac Sim, Lab, OpenUSD
- **Capabilities**:
  - Natural language control of robotics simulations
  - OpenUSD scene manipulation
  - Physics simulation parameters
  - Sensor data access

### Animation and Visual Effects

**Manim Integration** ([manim-mcp-server](https://github.com/abhiemj/manim-mcp-server))

- **Technology**: Python
- **Scope**: Local service (🏠), Windows & Linux
- **Library**: Manim (Mathematical Animation Engine)
- **Use Case**: Generate educational animations, mathematical visualizations
- **Output Formats**: Video files, animated GIFs

### Pixel Art and Vector Graphics

**Aseprite Integration** ([aseprite-mcp](https://github.com/diivi/aseprite-mcp))

- **Technology**: Python
- **Scope**: Local service (🏠)
- **API**: Aseprite API
- **Capabilities**:
  - Sprite creation and editing
  - Frame-by-frame animation
  - Layer management
  - Palette manipulation

**SVG Generation** ([svgmaker-mcp](https://github.com/GenWaveLLC/svgmaker-mcp))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **Approach**: AI-driven generation via natural language
- **Features**:
  - Real-time SVG updates
  - Natural language editing commands
  - Secure file handling
  - Export capabilities

**3D Application Control Flow**

```mermaid
sequenceDiagram
    participant AI as AI Assistant
    participant MCP as MCP Server<br/>blender-mcp or MayaMCP
    participant App as Creative Application<br/>Blender or Maya
    participant Scene as Scene Graph
    
    AI->>MCP: Create sphere at origin
    MCP->>App: bpy.ops.mesh.primitive_sphere_add()<br/>or cmds.polySphere()
    App->>Scene: Add object node
    Scene-->>MCP: Object reference
    MCP-->>AI: Object created: sphere_001
    
    AI->>MCP: Set material color to red
    MCP->>App: bpy.data.materials.new()<br/>or cmds.shadingNode()
    App->>Scene: Create material node
    App->>Scene: Link material to object
    Scene-->>MCP: Material applied
    MCP-->>AI: Material set successfully
    
    AI->>MCP: Render scene
    MCP->>App: bpy.ops.render.render()<br/>or cmds.render()
    App-->>MCP: Render complete
    MCP-->>AI: Image saved to output path
```

Sources: [README.md:165-167,176-178,183]()

## Video and Audio Production

Video and audio production servers provide AI interfaces to professional Digital Audio Workstations (DAWs) and video editing software, enabling automated content creation workflows and intelligent editing assistance.

### Video Editing

**DaVinci Resolve Integration** ([davinci-resolve-mcp](https://github.com/samuelgursky/davinci-resolve-mcp))

- **Technology**: Python
- **Scope**: Local service (🏠)
- **API**: DaVinci Resolve Python API
- **Feature Areas**:
  - **Video Editing**: Timeline manipulation, clip editing, transitions
  - **Color Grading**: Color correction tools, LUT management
  - **Media Management**: Project organization, media import/export
  - **Project Control**: Timeline creation, resolution settings

**Video Management and Editing** ([video-editing-mcp](https://github.com/burningion/video-editing-mcp))

- **Technology**: Python
- **Scope**: Local service (🏠)
- **Operations**:
  - Video collection management
  - Content analysis and tagging
  - Search and retrieval
  - Edit generation and automation

### Digital Audio Workstation

**REAPER DAW Integration** ([reaper-mcp](https://github.com/TwelveTake-Studios/reaper-mcp))

- **Technology**: Python
- **Scope**: Local service (🏠)
- **Platforms**: macOS, Windows, Linux
- **Tool Count**: 129 tools
- **Capabilities**:
  - **Mixing**: Track level control, panning, automation
  - **Mastering**: Master chain processing, export settings
  - **MIDI Composition**: Note editing, velocity control, quantization
  - **Project Management**: Session control, marker management
  - **Plugin Control**: VST/AU parameter automation

**Audio Production Workflow**

```mermaid
graph LR
    subgraph "AI Request"
        Request["Create orchestral arrangement<br/>with strings and brass"]
    end
    
    subgraph "REAPER MCP Server"
        Parser["Request Parser"]
        TrackMgr["Track Manager<br/>CreateTrack()"]
        MIDIMgr["MIDI Manager<br/>InsertNote()"]
        PluginMgr["Plugin Manager<br/>LoadVST()"]
        MixMgr["Mix Manager<br/>SetVolume(), SetPan()"]
    end
    
    subgraph "REAPER DAW"
        Project["Project State"]
        Tracks["Track List:<br/>Strings, Brass"]
        MIDI["MIDI Items"]
        Effects["FX Chain"]
    end
    
    Request --> Parser
    Parser --> TrackMgr
    Parser --> MIDIMgr
    
    TrackMgr --> Tracks
    MIDIMgr --> MIDI
    PluginMgr --> Effects
    MixMgr --> Tracks
    
    Tracks --> Project
    MIDI --> Project
    Effects --> Project
```

Sources: [README.md:168,182-183]()

## AI-Powered Media Generation

AI-powered media generation servers provide access to generative AI models for creating images, videos, and music. These services integrate with cloud-based model hosting platforms to enable content generation directly from AI assistants.

### Fal.ai Integration

**Multi-Modal AI Generation** ([fal-mcp-server](https://github.com/raveenb/fal-mcp-server))

- **Technology**: Python
- **Scope**: Cloud service (☁️)
- **Platform**: Fal.ai model hosting
- **Target Environment**: Claude Desktop integration

**Supported Models**:

| Model Type | Models | Use Cases |
|------------|--------|-----------|
| **Image Generation** | FLUX, Stable Diffusion | Text-to-image, style transfer, upscaling |
| **Video Generation** | Video models | Text-to-video, animation |
| **Music Generation** | MusicGen | Text-to-music, audio generation |

**Generation Workflow**

```mermaid
sequenceDiagram
    participant User as AI Assistant
    participant MCP as fal-mcp-server
    participant Fal as Fal.ai API
    participant Model as Generation Model<br/>FLUX/SD/MusicGen
    
    User->>MCP: Generate image: "sunset over mountains"
    MCP->>Fal: POST /fal-ai/flux-pro
    Note over MCP,Fal: Request includes:<br/>prompt, resolution,<br/>guidance scale
    
    Fal->>Model: Initiate generation
    Model-->>Fal: Generation in progress
    Fal-->>MCP: Job ID & status
    
    loop Poll for completion
        MCP->>Fal: GET /status/{job_id}
        Fal-->>MCP: Status update
    end
    
    Model-->>Fal: Generation complete
    Fal-->>MCP: Image URL
    MCP-->>User: Return image data or URL
```

**Configuration Requirements**:
- Fal.ai API key
- Model selection (FLUX, Stable Diffusion, MusicGen)
- Generation parameters (resolution, steps, guidance)

Sources: [README.md:172]()

## Specialized Content and Cultural Services

Specialized content servers provide access to domain-specific cultural, religious, and technical content that doesn't fit into mainstream entertainment or museum categories.

### Religious and Spiritual Content

**Quran.com Integration** ([quran-mcp-server](https://github.com/djalal/quran-mcp-server))

- **Technology**: TypeScript
- **Scope**: Cloud service (☁️)
- **API**: Quran.com REST API v4
- **Content**: Complete Quranic text with translations
- **Features**:
  - Verse lookup by Surah and Ayah number
  - Multiple language translations
  - Recitation audio references
  - Tafsir (exegesis) integration

### Cultural Analysis Systems

**Chinese Astrology (Bazi)** ([bazi-mcp](https://github.com/cantian-ai/bazi-mcp))

- **Technology**: TypeScript
- **Scope**: Local & Cloud service (🏠 ☁️)
- **Platforms**: macOS, Windows
- **Functionality**:
  - Birth chart (命盤) generation
  - Eight Characters (八字) calculation
  - Five Elements (五行) analysis
  - Destiny reading interpretation

### Experience and Travel Planning

**Travel Experience Discovery** ([mcp-intro](https://github.com/peek-travel/mcp-intro))

- **Technology**: Not specified
- **Scope**: Cloud service (☁️)
- **Platforms**: macOS, Windows, Linux
- **Services**:
  - Local experience discovery
  - Vacation planning assistance
  - Activity recommendations

### Manufacturing and 3D Printing

**OctoPrint Integration** ([mcp](https://github.com/OctoEverywhere/mcp))

- **Technology**: C#
- **Scope**: Cloud service (☁️)
- **Platform**: OctoPrint 3D printer management
- **Capabilities**:
  - Live printer state monitoring
  - Webcam snapshot capture
  - Printer control commands
  - Job status tracking

**Specialized Content Categories**

```mermaid
graph TB
    Specialized["Specialized Content<br/>& Cultural Services"]
    
    Religious["Religious Content<br/>quran-mcp-server<br/>Quran.com API"]
    Cultural["Cultural Analysis<br/>bazi-mcp<br/>Chinese Astrology"]
    Travel["Travel & Experiences<br/>mcp-intro<br/>Peek Travel API"]
    Manufacturing["3D Printing<br/>OctoEverywhere MCP<br/>OctoPrint Integration"]
    
    subgraph "Religious Content Features"
        Verses["Verse Lookup"]
        Translations["Multi-Language<br/>Translations"]
        Audio["Recitation Audio"]
        Tafsir["Exegesis"]
    end
    
    subgraph "Cultural Analysis Features"
        BirthChart["Birth Chart<br/>Generation"]
        EightChar["Eight Characters<br/>Calculation"]
        FiveElements["Five Elements<br/>Analysis"]
        Reading["Destiny Reading"]
    end
    
    subgraph "3D Printing Features"
        Status["Printer Status"]
        Webcam["Live Webcam"]
        Control["Printer Control"]
        Jobs["Job Monitoring"]
    end
    
    Specialized --> Religious
    Specialized --> Cultural
    Specialized --> Travel
    Specialized --> Manufacturing
    
    Religious --> Verses
    Religious --> Translations
    Religious --> Audio
    Religious --> Tafsir
    
    Cultural --> BirthChart
    Cultural --> EightChar
    Cultural --> FiveElements
    Cultural --> Reading
    
    Manufacturing --> Status
    Manufacturing --> Webcam
    Manufacturing --> Control
    Manufacturing --> Jobs
```

Sources: [README.md:168,171,176,179]()

## Integration Patterns and Architecture

Art, Culture & Media servers follow common integration patterns based on their deployment scope and API requirements.

### Cloud Service Integration Pattern

Most entertainment media and museum servers use the cloud service pattern:

```mermaid
graph TB
    subgraph "Client Layer"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        CustomClient["Custom MCP Client"]
    end
    
    subgraph "MCP Server Layer"
        TypeScriptServers["TypeScript Servers:<br/>wizzy-mcp-tmdb<br/>mcp-open-library<br/>anilist-mcp<br/>discogs-mcp-server<br/>metmuseum-mcp<br/>rijksmuseum-mcp"]
        
        PythonServers["Python Servers:<br/>smithsonian-mcp<br/>fal-mcp-server"]
    end
    
    subgraph "External Services"
        MediaAPIs["Media APIs:<br/>TMDB, Open Library<br/>AniList, Discogs"]
        
        MuseumAPIs["Museum APIs:<br/>Met Museum<br/>Rijksmuseum<br/>Smithsonian"]
        
        AIGeneration["AI Generation:<br/>Fal.ai Platform"]
    end
    
    Claude -->|"stdio Transport"| TypeScriptServers
    Claude -->|"stdio Transport"| PythonServers
    Cursor -->|"stdio Transport"| TypeScriptServers
    CustomClient -->|"HTTP/SSE"| TypeScriptServers
    
    TypeScriptServers -->|"REST/GraphQL"| MediaAPIs
    TypeScriptServers -->|"REST"| MuseumAPIs
    PythonServers -->|"REST"| MuseumAPIs
    PythonServers -->|"REST"| AIGeneration
```

### Local Application Integration Pattern

Creative production tools use the local service pattern:

```mermaid
graph TB
    subgraph "MCP Client"
        AIAssistant["AI Assistant<br/>Claude/Cursor"]
    end
    
    subgraph "MCP Servers (Local)"
        BlenderMCP["blender-mcp<br/>Python"]
        MayaMCP["MayaMCP<br/>Python"]
        AnimMCP["manim-mcp-server<br/>Python"]
        AsepriteMCP["aseprite-mcp<br/>Python"]
        DaVinciMCP["davinci-resolve-mcp<br/>Python"]
        REAPERMCP["reaper-mcp<br/>Python"]
    end
    
    subgraph "Creative Applications"
        Blender["Blender<br/>bpy API"]
        Maya["Maya<br/>maya.cmds API"]
        Manim["Manim Library"]
        Aseprite["Aseprite<br/>Aseprite API"]
        Resolve["DaVinci Resolve<br/>Python API"]
        REAPER["REAPER DAW<br/>ReaScript API"]
    end
    
    AIAssistant -->|"stdio<br/>IPC"| BlenderMCP
    AIAssistant -->|"stdio<br/>IPC"| MayaMCP
    AIAssistant -->|"stdio<br/>IPC"| AnimMCP
    AIAssistant -->|"stdio<br/>IPC"| AsepriteMCP
    AIAssistant -->|"stdio<br/>IPC"| DaVinciMCP
    AIAssistant -->|"stdio<br/>IPC"| REAPERMCP
    
    BlenderMCP -->|"Python API"| Blender
    MayaMCP -->|"Python API"| Maya
    AnimMCP -->|"Library Import"| Manim
    AsepriteMCP -->|"Native API"| Aseprite
    DaVinciMCP -->|"Python API"| Resolve
    REAPERMCP -->|"ReaScript"| REAPER
```

### Technology Stack Distribution

| Technology | Server Count | Use Cases |
|------------|-------------|-----------|
| **TypeScript** | 11 servers | Entertainment media, museums, SVG generation |
| **Python** | 11 servers | Creative tools, AI generation, museums, specialized content |
| **C#** | 1 server | 3D printing control |

**Platform Distribution**:
- **Cloud Service (☁️)**: 15 servers (API integrations)
- **Local Service (🏠)**: 10 servers (Application control)
- **Hybrid**: 2 servers (bazi-mcp, mcp-intro)

### Common API Integration Patterns

**RESTful API Pattern** (TMDB, Open Library, Museums):
```
MCP Server → HTTP Client → REST API → JSON Response
```

**GraphQL API Pattern** (AniList):
```
MCP Server → GraphQL Client → GraphQL Endpoint → Structured Response
```

**Native Application API Pattern** (Blender, Maya, REAPER):
```
MCP Server → Python API Bridge → Application Internal API → Scene Graph
```

**AI Generation Pattern** (Fal.ai):
```
MCP Server → REST API → Job Queue → Model Execution → Result Polling
```

Sources: [README.md:159-185]()

## Implementation Technologies and Standards

### Programming Languages

**TypeScript/JavaScript Implementation**:
- All entertainment media database servers (TMDB, Open Library, AniList, Discogs)
- Museum APIs (Met Museum, Rijksmuseum, War Sources)
- SVG generation and Isaac Sim control
- Typically use `@modelcontextprotocol/sdk` for TypeScript implementations

**Python Implementation**:
- Creative application control (Blender, Maya, Aseprite, DaVinci Resolve, REAPER, Manim)
- Smithsonian Open Access integration
- Fal.ai AI generation service
- Typically use official MCP Python SDK

**C# Implementation**:
- OctoPrint 3D printer control
- .NET-based tooling for hardware integration

### Transport Mechanisms

| Transport | Usage Pattern |
|-----------|---------------|
| **stdio** | Local application control, desktop client integration |
| **HTTP/SSE** | Cloud API services, remote access scenarios |

### API Authentication Patterns

**API Key Authentication** (Most cloud services):
- TMDB: API key in headers
- Fal.ai: Bearer token authentication
- Museum APIs: Often API key or public access

**OAuth 2.0** (Limited usage):
- Not common in this category due to read-only or service-to-service nature

**No Authentication** (Public APIs):
- Open Library
- Some museum collection APIs

### Data Formats

**JSON**: Universal format for API responses
**GraphQL**: AniList anime/manga data
**Binary/Media**: Image files, video files, audio files (returned as URLs or base64)
**SVG**: Vector graphics (XML format)

Sources: [README.md:159-185]()

---

