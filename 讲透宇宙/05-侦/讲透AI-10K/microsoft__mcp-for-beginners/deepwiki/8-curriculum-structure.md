<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · page 8 Curriculum Structure · fetched 2026-11-19 -->

# Curriculum Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-Introduction/README.md](00-Introduction/README.md)
- [01-CoreConcepts/README.md](01-CoreConcepts/README.md)
- [03-GettingStarted/README.md](03-GettingStarted/README.md)
- [README.md](README.md)
- [study_guide.md](study_guide.md)
- [translations/de/README.md](translations/de/README.md)
- [translations/es/README.md](translations/es/README.md)
- [translations/fa/README.md](translations/fa/README.md)
- [translations/fr/README.md](translations/fr/README.md)
- [translations/hi/README.md](translations/hi/README.md)
- [translations/hk/README.md](translations/hk/README.md)
- [translations/ja/README.md](translations/ja/README.md)
- [translations/ko/README.md](translations/ko/README.md)
- [translations/pl/README.md](translations/pl/README.md)
- [translations/pt/README.md](translations/pt/README.md)
- [translations/tw/README.md](translations/tw/README.md)
- [translations/zh/README.md](translations/zh/README.md)

</details>



This document describes the complete learning architecture of the MCP for Beginners curriculum, including the four-phase progression model, module organization, learning tracks, and lab structures. For implementation details of individual modules, see the respective module pages. For an overview of the entire repository, see [Overview](#1).

## Purpose and Scope

The curriculum is organized as a **four-phase, 11-module learning path** that progresses from conceptual foundations through hands-on implementation to production-ready mastery. This structure is designed to accommodate multiple learning styles through parallel language tracks (C#, Java, Python, TypeScript, JavaScript, Rust) and two distinct lab formats: sequential guides in Module 3 and comprehensive integration labs in Module 11.

**Related pages**: For protocol architecture details, see [MCP Protocol Fundamentals](#2). For security-specific progression, see [Security Architecture](#5). For practical implementation, see [Getting Started Guide](#3).

Sources: [README.md:89-183](), [study_guide.md:1-333]()

---

## Four-Phase Learning Architecture

### Phase Overview and Module Mapping

The curriculum follows a scaffolded progression where each phase builds on the previous, with modules serving specific pedagogical functions:

```mermaid
graph TB
    subgraph Phase1["🌱 Foundation Phase"]
        M00["Module 00:<br/>00-Introduction/<br/>What is MCP?"]
        M01["Module 01:<br/>01-CoreConcepts/<br/>Architecture & Components"]
        M02["Module 02:<br/>02-Security/<br/>Threats & Best Practices"]
    end
    
    subgraph Phase2["🔨 Building Phase"]
        M03["Module 03:<br/>03-GettingStarted/<br/>11 Sequential Guides"]
        M03_01["3.1: 01-first-server/"]
        M03_02["3.2: 02-client/"]
        M03_03["3.3: 03-llm-client/"]
        M03_04["3.4: 04-vscode/"]
        M03_05["3.5: 05-stdio-server/"]
        M03_06["3.6: 06-http-streaming/"]
        M03_07["3.7: 07-aitk/"]
        M03_08["3.8: 08-testing/"]
        M03_09["3.9: 09-deployment/"]
        M03_10["3.10: 10-advanced/"]
        M03_11["3.11: 11-simple-auth/"]
        
        M03 --> M03_01
        M03 --> M03_02
        M03 --> M03_03
        M03 --> M03_04
        M03 --> M03_05
        M03 --> M03_06
        M03 --> M03_07
        M03 --> M03_08
        M03 --> M03_09
        M03 --> M03_10
        M03 --> M03_11
    end
    
    subgraph Phase3["🚀 Growth Phase"]
        M04["Module 04:<br/>04-PracticalImplementation/<br/>SDKs & Debugging"]
        M05["Module 05:<br/>05-AdvancedTopics/<br/>15 Specialized Topics"]
        M05_Sub["mcp-integration/<br/>mcp-multi-modality/<br/>mcp-oauth2-demo/<br/>...15 directories"]
        M05 --> M05_Sub
    end
    
    subgraph Phase4["🌟 Mastery Phase"]
        M06["Module 06:<br/>06-CommunityContributions/"]
        M07["Module 07:<br/>07-LessonsFromEarlyAdoption/"]
        M08["Module 08:<br/>08-BestPractices/"]
        M09["Module 09:<br/>09-CaseStudy/"]
        M10["Module 10:<br/>10-Streamlining...AIToolkit/"]
        M11["Module 11:<br/>11-MCPServerHandsOnLabs/<br/>13 Labs (00-12)"]
    end
    
    M00 --> M01
    M01 --> M02
    M02 --> M03
    M03 --> M04
    M04 --> M05
    M05 --> M06
    M06 --> M07
    M07 --> M08
    M08 --> M09
    M09 --> M10
    M10 --> M11
```

Sources: [README.md:89-183](), [study_guide.md:119-245]()

---

### Phase Characteristics and Learning Outcomes

| Phase | Modules | Primary Format | Code Requirement | Completion Indicator |
|-------|---------|----------------|------------------|---------------------|
| Foundation | 0-2 | Conceptual articles | None (reading only) | Understanding of MCP protocol, client-server model, security principles |
| Building | 3 | Sequential guides (11) | Language-specific implementation | Working MCP server + client + tests + deployment |
| Growth | 4-5 | SDK documentation + advanced patterns | Multi-language experience | Production-ready patterns for scaling, routing, security |
| Mastery | 6-11 | Case studies + 13-lab capstone | Full-stack integration | Database-integrated MCP server on Azure |

Sources: [README.md:93-122](), [study_guide.md:146-183]()

---

## Module 3: Building Phase Structure

Module 3 (`03-GettingStarted/`) represents the core hands-on learning path with **11 sequential guides** that must be completed in order. Each guide has parallel implementations in 6 languages.

### Guide Progression and Dependencies

```mermaid
graph LR
    G01["01-first-server/<br/>McpServer class<br/>@Tool annotations<br/>FastMCP decorators"]
    G02["02-client/<br/>MCP client connection<br/>tool discovery"]
    G03["03-llm-client/<br/>OpenAI integration<br/>tool schema conversion"]
    G04["04-vscode/<br/>mcp.json config<br/>GitHub Copilot"]
    G05["05-stdio-server/<br/>StdioServerTransport<br/>stdio streams"]
    G06["06-http-streaming/<br/>HTTP+SSE transport<br/>real-time updates"]
    G07["07-aitk/<br/>AI Toolkit integration"]
    G08["08-testing/<br/>MCP Inspector<br/>unit tests"]
    G09["09-deployment/<br/>Docker<br/>Azure Container Apps"]
    G10["10-advanced/<br/>advanced server patterns"]
    G11["11-simple-auth/<br/>Basic Auth<br/>JWT<br/>RBAC"]
    
    G01 --> G02
    G02 --> G03
    G03 --> G04
    G04 --> G05
    G05 --> G06
    G06 --> G07
    G07 --> G08
    G08 --> G09
    G09 --> G10
    G10 --> G11
```

Sources: [03-GettingStarted/README.md:1-98](), [README.md:131-143]()

---

### Language Implementation Matrix

Each of the 11 guides in Module 3 has implementations in multiple languages, located in `03-GettingStarted/samples/`:

| Language | Sample Directory | Key Classes/Modules | Transport Support |
|----------|------------------|---------------------|-------------------|
| C# | `samples/csharp/` | `McpServer`, `StdioServerTransport` | stdio, HTTP |
| Java | `samples/java/calculator/` | `@Tool` annotation, `McpServer.builder()` | stdio, WebFlux SSE |
| Python | `samples/python/` | `FastMCP`, `@mcp.tool()` decorator | stdio, HTTP |
| TypeScript | `samples/typescript/` | `McpServer`, `StdioServerTransport` | stdio, HTTP+SSE |
| JavaScript | `samples/javascript/` | `McpServer`, `z` schema validation | stdio, HTTP+SSE |
| Rust | `samples/rust/` | `#[tool]` attribute macro | stdio |

Sources: [03-GettingStarted/README.md:79-88](), [README.md:184-207]()

---

## Module 5: Advanced Topics Organization

Module 5 (`05-AdvancedTopics/`) contains **15 specialized subdirectories**, each addressing a distinct advanced pattern. Unlike Module 3's sequential structure, these topics can be explored independently based on learner needs.

### Advanced Topics Directory Structure

```mermaid
graph TB
    AdvMod["05-AdvancedTopics/"]
    
    subgraph Cloud["Cloud Integration"]
        Int["mcp-integration/<br/>Azure OpenAI<br/>Azure AI Search"]
        Found["mcp-foundry-agent-integration/<br/>AIProjectClient<br/>PersistentAgent"]
    end
    
    subgraph AI["AI Capabilities"]
        Multi["mcp-multi-modality/<br/>ComputerVisionService<br/>text+image+audio"]
        Context["mcp-contextengineering/<br/>progressive loading<br/>window management"]
        Sampling["mcp-sampling/<br/>temperature<br/>top_p control"]
        Web["web-search-mcp/<br/>SerpAPI integration"]
    end
    
    subgraph Arch["Architecture Patterns"]
        Scaling["mcp-scaling/<br/>load balancing<br/>Redis sessions"]
        Routing["mcp-routing/<br/>content-aware routing<br/>specialization"]
        Root["mcp-root-contexts/<br/>conversation state<br/>multi-turn sessions"]
        Transport["mcp-transport/<br/>Azure Event Grid<br/>Azure Event Hubs"]
    end
    
    subgraph Realtime["Real-time Features"]
        RTStream["mcp-realtimestreaming/<br/>progressive updates<br/>notifications"]
        RTSearch["mcp-realtimesearch/<br/>streaming results"]
    end
    
    subgraph Sec["Security"]
        OAuth["mcp-oauth2-demo/<br/>Authorization Code Flow<br/>PKCE"]
        AdvSec["mcp-security/<br/>Row-Level Security<br/>rate limiting"]
        Entra["mcp-security-entra/<br/>Entra ID<br/>MFA & Conditional Access"]
    end
    
    AdvMod --> Int
    AdvMod --> Found
    AdvMod --> Multi
    AdvMod --> Context
    AdvMod --> Sampling
    AdvMod --> Web
    AdvMod --> Scaling
    AdvMod --> Routing
    AdvMod --> Root
    AdvMod --> Transport
    AdvMod --> RTStream
    AdvMod --> RTSearch
    AdvMod --> OAuth
    AdvMod --> AdvSec
    AdvMod --> Entra
```

Sources: [README.md:144-161](), [study_guide.md:170-183]()

---

### Advanced Topics Categorization Table

| Category | Topics | Key Technologies | Prerequisites |
|----------|--------|------------------|---------------|
| Cloud Integration (2) | mcp-integration, mcp-foundry-agent-integration | Azure OpenAI, Azure AI Foundry, AIProjectClient | Module 3 complete |
| AI Capabilities (4) | mcp-multi-modality, mcp-contextengineering, mcp-sampling, web-search-mcp | ComputerVisionService, SerpAPI, temperature/top_p | Module 3.3 (LLM client) |
| Architecture (4) | mcp-scaling, mcp-routing, mcp-root-contexts, mcp-transport | Redis, Event Grid, Event Hubs | Module 3.9 (deployment) |
| Real-time (2) | mcp-realtimestreaming, mcp-realtimesearch | SSE, notifications | Module 3.6 (HTTP streaming) |
| Security (3) | mcp-oauth2-demo, mcp-security, mcp-security-entra | OAuth2, PKCE, Entra ID, RLS | Module 2 + Module 3.11 |

Sources: [README.md:144-161](), [study_guide.md:170-183]()

---

## Module 11: 13-Lab Database Integration Series

Module 11 (`11-MCPServerHandsOnLabs/`) is the curriculum capstone: a **13-lab series** (Labs 00-12) that synthesizes concepts from all previous modules into a production-ready PostgreSQL-integrated MCP server deployed on Azure.

### Lab Progression and File Structure

```mermaid
graph TB
    subgraph Labs00_03["Labs 00-03: Foundations"]
        L00["00-Introduction/<br/>retail analytics use case<br/>Zava Retail scenario"]
        L01["01-Architecture/<br/>MCP server layers<br/>database design patterns"]
        L02["02-Security/<br/>RLS implementation<br/>multi-tenant access"]
        L03["03-Setup/<br/>Docker setup<br/>Azure resource config"]
    end
    
    subgraph Labs04_06["Labs 04-06: Core Implementation"]
        L04["04-Database/<br/>PostgreSQL schema<br/>retail tables design"]
        L05["05-MCP-Server/<br/>FastMCP server build<br/>database integration"]
        L06["06-Tools/<br/>query tools<br/>schema introspection"]
    end
    
    subgraph Labs07_09["Labs 07-09: Advanced Features"]
        L07["07-Semantic-Search/<br/>pgvector setup<br/>Azure OpenAI embeddings"]
        L08["08-Testing/<br/>testing strategies<br/>MCP Inspector usage"]
        L09["09-VS-Code/<br/>mcp.json configuration<br/>AI Chat integration"]
    end
    
    subgraph Labs10_12["Labs 10-12: Production"]
        L10["10-Deployment/<br/>Docker deployment<br/>Azure Container Apps"]
        L11["11-Monitoring/<br/>Application Insights<br/>performance monitoring"]
        L12["12-Best-Practices/<br/>optimization<br/>security hardening"]
    end
    
    L00 --> L01
    L01 --> L02
    L02 --> L03
    L03 --> L04
    L04 --> L05
    L05 --> L06
    L06 --> L07
    L07 --> L08
    L08 --> L09
    L09 --> L10
    L10 --> L11
    L11 --> L12
```

Sources: [README.md:169-183](), [study_guide.md:236-245]()

---

### Module 11 Technology Stack and Learning Outcomes

| Lab Range | Focus Area | Technologies | Deliverables |
|-----------|-----------|--------------|--------------|
| Labs 00-03 | Setup & Architecture | Docker, Azure CLI, PostgreSQL | Local dev environment + Azure resources |
| Labs 04-06 | MCP Server Core | FastMCP, `@mcp.tool()`, PostgreSQL Python driver | Database-integrated MCP server |
| Labs 07-09 | Advanced Features | pgvector, Azure OpenAI, Application Insights | Semantic search + VS Code integration |
| Labs 10-12 | Production | Azure Container Apps, Key Vault, monitoring | Production deployment on Azure |

**Cumulative outcome**: A fully functional, production-ready MCP server with:
- PostgreSQL database with Row-Level Security (RLS)
- Semantic search via pgvector and Azure OpenAI embeddings
- Multi-tenant data isolation
- Azure Container Apps deployment
- Application Insights monitoring
- VS Code integration via `mcp.json`

Sources: [README.md:169-183](), [study_guide.md:236-245]()

---

## Cross-Module Dependencies and Prerequisites

### Dependency Graph

```mermaid
graph TB
    M00["Module 00:<br/>Introduction"]
    M01["Module 01:<br/>Core Concepts"]
    M02["Module 02:<br/>Security"]
    M03["Module 03:<br/>Getting Started"]
    M04["Module 04:<br/>Practical Implementation"]
    M05["Module 05:<br/>Advanced Topics"]
    M06["Module 06:<br/>Community"]
    M07["Module 07:<br/>Early Adoption"]
    M08["Module 08:<br/>Best Practices"]
    M09["Module 09:<br/>Case Studies"]
    M10["Module 10:<br/>Workshop"]
    M11["Module 11:<br/>Database Labs"]
    
    M00 -->|"protocol understanding"| M01
    M01 -->|"architecture knowledge"| M02
    M02 -->|"security awareness"| M03
    M03 -->|"basic implementation"| M04
    M04 -->|"SDK proficiency"| M05
    M05 -->|"advanced patterns"| M06
    M05 -->|"production patterns"| M08
    M05 -->|"scaling knowledge"| M09
    M03 -->|"server creation"| M10
    M05 -->|"security patterns"| M11
    M03 -->|"deployment basics"| M11
    M09 -->|"real-world examples"| M11
```

Sources: [README.md:89-183](), [study_guide.md:119-245]()

---

### Hard Prerequisites by Module

| Module | Must Complete First | Reason |
|--------|---------------------|--------|
| Module 1 | Module 0 | Protocol concepts required before architecture |
| Module 2 | Module 1 | Security threats mapped to architecture components |
| Module 3 | Module 0-2 | Hands-on requires conceptual foundation |
| Module 4 | Module 3 | SDK usage requires basic server implementation |
| Module 5 | Module 3-4 | Advanced topics build on basic implementations |
| Module 11 | Module 3 (3.1-3.6, 3.9, 3.11) + Module 5 (5.8, 5.12) | Requires server creation, deployment, and security |

Sources: [README.md:89-183](), [study_guide.md:260-265]()

---

## Language-Specific Learning Tracks

### Parallel Track Structure

All learners follow the same conceptual progression (Modules 0-2, 6-10), but Module 3 and Module 4 offer **parallel language tracks** where learners choose one language and complete all guides in that language.

```mermaid
graph LR
    Entry["Module 0-2<br/>Language-agnostic<br/>concepts"]
    
    subgraph Tracks["Module 3-4: Language Tracks"]
        CSharp["C# Track<br/>McpServer class<br/>.AddMcpServer()"]
        Java["Java Track<br/>@Tool annotation<br/>Spring Boot"]
        Python["Python Track<br/>FastMCP<br/>@mcp.tool()"]
        TypeScript["TypeScript Track<br/>McpServer<br/>StdioServerTransport"]
        JavaScript["JavaScript Track<br/>McpServer<br/>z validation"]
        Rust["Rust Track<br/>#[tool] macro"]
    end
    
    Converge["Module 5+<br/>Language-agnostic<br/>patterns"]
    
    Entry --> CSharp
    Entry --> Java
    Entry --> Python
    Entry --> TypeScript
    Entry --> JavaScript
    Entry --> Rust
    
    CSharp --> Converge
    Java --> Converge
    Python --> Converge
    TypeScript --> Converge
    JavaScript --> Converge
    Rust --> Converge
```

Sources: [03-GettingStarted/README.md:49-70](), [README.md:184-207]()

---

### Language Track Comparison

| Language | SDK Location | Server Class | Tool Definition | Example File |
|----------|-------------|--------------|-----------------|--------------|
| C# | `github.com/modelcontextprotocol/csharp-sdk` | `McpServer` | `.AddTool<TInput, TOutput>()` | `03-GettingStarted/samples/csharp/` |
| Java | `github.com/modelcontextprotocol/java-sdk` | `McpServer.builder()` | `@Tool` annotation | `03-GettingStarted/samples/java/calculator/` |
| Python | `github.com/modelcontextprotocol/python-sdk` | `FastMCP` | `@mcp.tool()` decorator | `03-GettingStarted/samples/python/mcp_calculator_server.py` |
| TypeScript | `github.com/modelcontextprotocol/typescript-sdk` | `McpServer` | `server.tool()` method | `03-GettingStarted/samples/typescript/` |
| JavaScript | `@modelcontextprotocol/sdk/server/mcp.js` | `McpServer` | `server.tool()` + `z` schema | `03-GettingStarted/samples/javascript/` |
| Rust | `github.com/modelcontextprotocol/rust-sdk` | Not specified | `#[tool]` attribute | `03-GettingStarted/samples/rust/` |

Sources: [01-CoreConcepts/README.md:305-583](), [03-GettingStarted/README.md:59-70]()

---

## Alternative Learning Paths

While the standard progression is linear (Modules 0→1→2→3→...→11), the curriculum supports three alternative entry points:

### Entry Point Options

| Entry Point | Starting Module | Target Audience | Prerequisites |
|-------------|-----------------|-----------------|---------------|
| Conceptual Path | Module 0 | Architects, decision-makers | None |
| Hands-On Path | Module 3 | Experienced developers | Understanding of client-server model, API concepts |
| Case Study Path | Module 9 | Implementation teams | Basic programming skills |

All paths must complete Module 0-2 before Module 11, as the capstone requires comprehensive understanding.

Sources: [README.md:89-98]()

---

## Supplementary Materials

### Study Guide (`study_guide.md`)

The study guide provides a **visual curriculum map** using Mermaid mindmap format, breaking down all 11 modules with their topics and icons. It includes:
- Complete directory structure overview
- Module-by-module topic breakdown
- MCP client and server ecosystem listings
- Learning path recommendations by skill level

Sources: [study_guide.md:1-333]()

---

### Translation Infrastructure (`translations/`)

The curriculum supports **12 languages** via automated GitHub Actions translation:
- All conceptual modules (0-2, 6-10) are fully translated
- Code samples remain in original language (English comments)
- Translation metadata tracked in each `README.md` file header

Supported languages: Arabic, Bengali, Bulgarian, Chinese (4 variants), Croatian, Czech, Danish, Dutch, Estonian, Finnish, French, German, Greek, Hebrew, Hindi, Hungarian, Indonesian, Italian, Japanese, Kannada, Korean, Lithuanian, Malay, Malayalam, Marathi, Nepali, Nigerian Pidgin, Norwegian, Persian, Polish, Portuguese (2 variants), Punjabi, Romanian, Russian, Serbian, Slovak, Slovenian, Spanish, Swahili, Swedish, Tagalog, Tamil, Telugu, Thai, Turkish, Ukrainian, Urdu, Vietnamese.

Sources: [README.md:21-27](), [study_guide.md:249-257]()

---

## Curriculum Metrics and Scope

| Metric | Count | Details |
|--------|-------|---------|
| Total Modules | 11 | 00-Introduction through 11-MCPServerHandsOnLabs |
| Phase Divisions | 4 | Foundation, Building, Growth, Mastery |
| Module 3 Guides | 11 | Sequential, must complete in order |
| Module 5 Topics | 15 | Independent, can be explored in any order |
| Module 11 Labs | 13 | Labs 00-12, sequential capstone |
| Supported Languages | 6 | C#, Java, Python, TypeScript, JavaScript, Rust |
| Translation Languages | 55+ | Via automated GitHub Actions |
| Case Studies (Module 9) | 7 | Real-world implementations |

Sources: [README.md:123-183](), [study_guide.md:119-245]()

---

