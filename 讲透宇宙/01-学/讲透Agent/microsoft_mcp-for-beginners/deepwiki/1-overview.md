<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-Introduction/README.md](00-Introduction/README.md)
- [01-CoreConcepts/README.md](01-CoreConcepts/README.md)
- [03-GettingStarted/README.md](03-GettingStarted/README.md)
- [README.md](README.md)
- [study_guide.md](study_guide.md)

</details>



## Purpose and Scope

The MCP for Beginners repository is a comprehensive educational curriculum designed to teach the Model Context Protocol (MCP) through hands-on implementation examples in six programming languages: C#, Java, JavaScript, Python, TypeScript, and Rust. This repository provides a structured learning path from foundational concepts through production-ready implementations, organized across 11 modules that progressively build developer expertise.

This page provides an architectural overview of the repository structure, learning phases, and organizational principles. For specific protocol details, see [MCP Protocol Fundamentals](#2). For implementation guides, see [Getting Started Guide](#3). For security considerations, see [Security Architecture](#5).

Sources: [README.md:33-41](), [study_guide.md:1-10]()

## Repository Architecture

The repository follows a four-phase curriculum structure that maps directly to numbered module directories. Each module contains README documentation, code samples, and supporting materials organized by programming language.

### Curriculum Phase Structure

```mermaid
graph TB
    subgraph Phase1["🌱 Foundation Phase"]
        M00["00-Introduction/<br/>What is MCP?"]
        M01["01-CoreConcepts/<br/>Protocol Architecture"]
        M02["02-Security/<br/>Security Threats & Best Practices"]
    end
    
    subgraph Phase2["🔨 Building Phase"]
        M03["03-GettingStarted/<br/>11 Sequential Implementation Guides"]
        M03_Samples["samples/<br/>csharp/ java/ javascript/<br/>python/ typescript/ rust/"]
    end
    
    subgraph Phase3["🚀 Growth Phase"]
        M04["04-PracticalImplementation/<br/>SDKs & Debugging"]
        M05["05-AdvancedTopics/<br/>15 Specialized Topics"]
    end
    
    subgraph Phase4["🌟 Mastery Phase"]
        M06["06-CommunityContributions/"]
        M07["07-LessonsFromEarlyAdoption/"]
        M08["08-BestPractices/"]
        M09["09-CaseStudy/<br/>7 Real-World Examples"]
        M10["10-StreamliningAIWorkflows.../"]
        M11["11-MCPServerHandsOnLabs/<br/>13-Lab Database Series"]
    end
    
    M00 --> M01
    M01 --> M02
    M02 --> M03
    M03 --> M03_Samples
    M03 --> M04
    M04 --> M05
    M05 --> M06
    M06 --> M07
    M07 --> M08
    M08 --> M09
    M09 --> M10
    M10 --> M11
```

**Directory Structure to Learning Phases**

The repository uses numbered directory prefixes to enforce sequential learning while maintaining flexibility for non-linear exploration.

Sources: [README.md:89-183](), [study_guide.md:119-245]()

### Module Directory Organization

The following table maps each curriculum module to its directory location and primary educational purpose:

| Phase | Module | Directory | Purpose |
|-------|--------|-----------|---------|
| Foundation | 00 | `00-Introduction/` | Protocol overview and use cases |
| Foundation | 01 | `01-CoreConcepts/` | Architecture, components, primitives |
| Foundation | 02 | `02-Security/` | AI-specific threats, authentication |
| Building | 03 | `03-GettingStarted/` | 11 implementation guides (3.1-3.11) |
| Building | - | `03-GettingStarted/samples/` | Multi-language code examples |
| Growth | 04 | `04-PracticalImplementation/` | SDK usage, testing, debugging |
| Growth | 05 | `05-AdvancedTopics/` | 15 specialized topics (5.1-5.15) |
| Mastery | 06 | `06-CommunityContributions/` | Contributing guidelines |
| Mastery | 07 | `07-LessonsFromEarlyAdoption/` | Production deployments, Microsoft servers |
| Mastery | 08 | `08-BestPractices/` | Performance, fault tolerance |
| Mastery | 09 | `09-CaseStudy/` | 7 case studies with implementations |
| Mastery | 10 | `10-StreamliningAIWorkflows.../` | 4-lab AI Toolkit workshop |
| Mastery | 11 | `11-MCPServerHandsOnLabs/` | 13-lab PostgreSQL integration |

Sources: [README.md:124-183](), [study_guide.md:119-245]()

## Multi-Language SDK Implementation Architecture

The repository provides parallel learning tracks across six programming languages, each following the same pedagogical structure but using language-idiomatic patterns.

### SDK to Sample Code Mapping

```mermaid
graph LR
    subgraph Official_SDKs["Official MCP SDKs"]
        CSharp_SDK["@modelcontextprotocol/sdk-csharp<br/>McpServer class"]
        Java_SDK["io.modelcontextprotocol<br/>McpServer, @Tool"]
        Python_SDK["mcp / fastmcp<br/>FastMCP, @mcp.tool()"]
        TS_SDK["@modelcontextprotocol/sdk<br/>McpServer, z.schema"]
        JS_SDK["@modelcontextprotocol/sdk<br/>McpServer"]
        Rust_SDK["rmcp<br/>#[tool] macro"]
    end
    
    subgraph Basic_Samples["03-GettingStarted/samples/"]
        CS_Basic["csharp/<br/>Calculator Server"]
        Java_Basic["java/calculator/<br/>Calculator Server"]
        Py_Basic["python/<br/>mcp_calculator_server.py"]
        TS_Basic["typescript/<br/>Calculator Server"]
        JS_Basic["javascript/<br/>Calculator Server"]
        Rust_Basic["rust/<br/>Calculator Server"]
    end
    
    subgraph Advanced_Samples["04-PracticalImplementation/samples/"]
        CS_Adv["csharp/<br/>Advanced Patterns"]
        Java_Adv["java/containerapp/<br/>Spring Boot + SSE"]
        Py_Adv["python/<br/>Complex Implementation"]
        TS_Adv["typescript/<br/>Container Sample"]
        JS_Adv["javascript/<br/>Advanced Sample"]
    end
    
    CSharp_SDK --> CS_Basic
    Java_SDK --> Java_Basic
    Python_SDK --> Py_Basic
    TS_SDK --> TS_Basic
    JS_SDK --> JS_Basic
    Rust_SDK --> Rust_Basic
    
    CS_Basic --> CS_Adv
    Java_Basic --> Java_Adv
    Py_Basic --> Py_Adv
    TS_Basic --> TS_Adv
    JS_Basic --> JS_Adv
```

**Language-Specific Implementation Patterns**

Each language track demonstrates:
- Basic server creation with tool registration (Module 3)
- Client development and LLM integration (Module 3)
- Advanced patterns like HTTP streaming and authentication (Module 4)
- Production deployment strategies (Module 9)

Sources: [README.md:184-207](), [03-GettingStarted/README.md:60-69]()

### Core SDK Components

The following code constructs appear across all language implementations:

| Component | C# | Java | Python | TypeScript |
|-----------|----|----- |--------|------------|
| Server Class | `McpServer` | `McpServer` | `FastMCP` | `McpServer` |
| Tool Registration | `.AddTool<T,R>()` | `@Tool` annotation | `@mcp.tool()` decorator | `.tool()` method |
| Transport | `StdioServerTransport` | `StdioServerTransport` | `serve_stdio()` | `StdioServerTransport` |
| Schema Validation | Attribute-based | Spring validation | Type hints | `z` (Zod) schema |

Sources: [01-CoreConcepts/README.md:305-365](), [01-CoreConcepts/README.md:367-444](), [01-CoreConcepts/README.md:447-496](), [01-CoreConcepts/README.md:498-583]()

## Module 3 Deep Dive: Getting Started Structure

Module 3 (`03-GettingStarted/`) is the largest hands-on component, containing 11 sequential implementation guides:

### Getting Started Sub-Modules

```mermaid
graph TD
    M03["03-GettingStarted/"]
    
    M03 --> G01["01-first-server/<br/>Basic server creation<br/>MCP Inspector usage"]
    M03 --> G02["02-client/<br/>Client implementation<br/>Server connection"]
    M03 --> G03["03-llm-client/<br/>OpenAI/Azure OpenAI<br/>integration"]
    M03 --> G04["04-vscode/<br/>mcp.json config<br/>GitHub Copilot integration"]
    M03 --> G05["05-stdio-server/<br/>StdioServerTransport<br/>subprocess communication"]
    M03 --> G06["06-http-streaming/<br/>Server-Sent Events<br/>Progressive updates"]
    M03 --> G07["07-aitk/<br/>AI Toolkit<br/>testing & consumption"]
    M03 --> G08["08-testing/<br/>Testing strategies<br/>MCP Inspector"]
    M03 --> G09["09-deployment/<br/>Containerization<br/>Azure Container Apps"]
    M03 --> G10["10-advanced/<br/>Advanced server patterns<br/>improved architecture"]
    M03 --> G11["11-simple-auth/<br/>Basic Auth, JWT<br/>RBAC patterns"]
    
    M03 --> Samples["samples/<br/>Multi-language implementations"]
```

**Implementation Progression**

Each guide builds upon previous concepts:
1. Guides 01-02: Basic server/client creation
2. Guide 03: LLM integration layer
3. Guide 04: IDE integration (VS Code)
4. Guides 05-06: Transport mechanisms (stdio, HTTP+SSE)
5. Guide 07: Testing tools (AI Toolkit)
6. Guide 08: Testing strategies
7. Guide 09: Production deployment
8. Guide 10: Advanced patterns
9. Guide 11: Authentication (leads to Advanced Topics)

Sources: [03-GettingStarted/README.md:1-30](), [README.md:132-143]()

## Advanced Topics Module Architecture

Module 5 (`05-AdvancedTopics/`) branches into 15 specialized topics organized by functional domain:

### Advanced Topics Organization

```mermaid
graph TB
    M05["05-AdvancedTopics/"]
    
    subgraph Cloud["Cloud Platform Integration"]
        A01["mcp-integration/<br/>Azure OpenAI, AI Search"]
        A13["mcp-foundry-agent-integration/<br/>AIProjectClient, PersistentAgent"]
    end
    
    subgraph AI["AI Capabilities"]
        A02["mcp-multi-modality/<br/>ComputerVisionService"]
        A06["mcp-sampling/<br/>Fine-grained control"]
        A14["mcp-contextengineering/<br/>Progressive loading"]
        A09["web-search-mcp/<br/>SerpAPI integration"]
    end
    
    subgraph Architecture["Architecture Patterns"]
        A07["mcp-scaling/<br/>Load balancing, Redis"]
        A05["mcp-routing/<br/>Content-aware routing"]
        A04["mcp-root-contexts/<br/>Session state management"]
        A15["mcp-transport/<br/>Azure Event Grid/Hubs"]
    end
    
    subgraph Security["Security"]
        A03["mcp-oauth2-demo/<br/>Authorization Code Flow"]
        A08["mcp-security/<br/>Row-Level Security"]
        A12["mcp-security-entra/<br/>Entra ID, MFA"]
    end
    
    subgraph Realtime["Real-time Features"]
        A10["mcp-realtimestreaming/<br/>Progressive updates"]
        A11["mcp-realtimesearch/<br/>Streaming results"]
    end
    
    M05 --> Cloud
    M05 --> AI
    M05 --> Architecture
    M05 --> Security
    M05 --> Realtime
```

**Topic Dependencies**

Several topics build on Module 3 foundations:
- Security topics (5.3, 5.8, 5.12) extend authentication from 3.11
- Scaling (5.7) applies to deployment patterns from 3.9
- Azure integration (5.1, 5.13) uses deployment infrastructure from 3.9

Sources: [README.md:144-161](), [study_guide.md:170-183]()

## Case Study and Lab Modules

### Module 9: Case Study Structure

The `09-CaseStudy/` directory contains seven real-world implementation examples:

| Case Study | Primary Technologies | Key MCP Patterns |
|------------|---------------------|------------------|
| Microsoft Learn Docs | Python, Semantic Kernel, Chainlit | `microsoft_docs_search` tool, streaming HTTP |
| Azure AI Travel Agents | Azure OpenAI, AI Search, Container Apps | Multi-agent orchestration via MCP coordinator |
| GitHub MCP Registry | Registry infrastructure | Discovery, one-click install, trust scoring |
| Azure DevOps Integration | Azure DevOps API, YouTube API | Workflow automation via MCP tools |
| Azure API Management | APIM, MCP server creation | Enterprise API integration patterns |

Sources: [README.md:166](), [study_guide.md:213-222]()

### Module 11: Database Integration Labs

The `11-MCPServerHandsOnLabs/` directory provides a 13-lab capstone project:

```mermaid
graph TD
    L00["00-Introduction/<br/>Zava Retail use case<br/>Analytics requirements"]
    L01["01-Architecture/<br/>MCP server architecture<br/>Database layers"]
    L02["02-Security/<br/>Row Level Security (RLS)<br/>Multi-tenant patterns"]
    L03["03-Setup/<br/>Docker, Azure resources<br/>Environment config"]
    L04["04-Database/<br/>PostgreSQL schema<br/>Sample retail data"]
    L05["05-MCP-Server/<br/>FastMCP server<br/>Database integration"]
    L06["06-Tools/<br/>Query tools<br/>Schema introspection"]
    L07["07-Semantic-Search/<br/>pgvector<br/>Azure OpenAI embeddings"]
    L08["08-Testing/<br/>Testing strategies<br/>Debugging tools"]
    L09["09-VS-Code/<br/>mcp.json config<br/>AI Chat integration"]
    L10["10-Deployment/<br/>Docker deployment<br/>Azure Container Apps"]
    L11["11-Monitoring/<br/>Application Insights<br/>Performance monitoring"]
    L12["12-Best-Practices/<br/>Optimization<br/>Security hardening"]
    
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

**Lab Technologies**

- Framework: `fastmcp` (Python)
- Database: PostgreSQL with `pgvector` extension
- Embedding: Azure OpenAI embeddings API
- Deployment: Azure Container Apps
- Monitoring: Application Insights

Sources: [README.md:169-182](), [study_guide.md:235-245]()

## Supporting Infrastructure

### Translation System

The repository includes automated multi-language translation via GitHub Actions:

- Directory: `translations/`
- Supported languages: 52+ languages (Arabic, Chinese, Spanish, etc.)
- Primary file: Each language has `/README.md` translated
- Automation: CO-OP TRANSLATOR system maintains translations

Sources: [README.md:21-27]()

### Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Main curriculum overview and entry point |
| `study_guide.md` | Visual curriculum map and navigation guide |
| `changelog.md` | Version history and curriculum updates |
| `.github/` | Issue templates, PR templates, contribution workflows |

Sources: [README.md:236-242](), [study_guide.md:1-10]()

## Learning Path Flow

### Recommended Learning Sequence

```mermaid
graph TB
    Entry["Developer Enters Repository"]
    
    Entry --> Path1["Conceptual Path"]
    Entry --> Path2["Hands-On Path"]
    Entry --> Path3["Case Study Path"]
    
    Path1 --> F00["00-Introduction/<br/>Read README.md"]
    F00 --> F01["01-CoreConcepts/<br/>Architecture overview"]
    F01 --> F02["02-Security/<br/>Security principles"]
    
    Path2 --> B01["03-GettingStarted/<br/>Choose language"]
    B01 --> B02["samples/{language}/<br/>Calculator example"]
    B02 --> B03["01-first-server/<br/>Build & inspect"]
    B03 --> B04["02-client/<br/>Client connection"]
    B04 --> B05["03-llm-client/<br/>LLM integration"]
    
    Path3 --> C01["09-CaseStudy/<br/>Choose scenario"]
    C01 --> C02["Microsoft Learn Docs<br/>or Travel Agents"]
    
    F02 --> Growth["04-PracticalImplementation/"]
    B05 --> Growth
    C02 --> Growth
    
    Growth --> Adv["05-AdvancedTopics/<br/>15 specialized topics"]
    Adv --> Master["06-11 Mastery Modules"]
    Master --> Capstone["11-MCPServerHandsOnLabs/<br/>13-lab series"]
```

**Path Characteristics**

- **Conceptual Path**: No code required, focuses on understanding (Modules 0-2)
- **Hands-On Path**: Immediate coding practice (Module 3)
- **Case Study Path**: Learn from production examples (Module 9)

All paths converge at the Growth Phase (Modules 4-5) and proceed through Mastery Phase (Modules 6-11).

Sources: [README.md:89-122](), [study_guide.md:259-264]()

## Repository Metrics and Scope

### Content Distribution

| Category | Count | Examples |
|----------|-------|----------|
| Core Modules | 11 | `00-Introduction/` through `11-MCPServerHandsOnLabs/` |
| Getting Started Guides | 11 | `03-GettingStarted/01-first-server/` through `.../11-simple-auth/` |
| Advanced Topics | 15 | `05-AdvancedTopics/mcp-integration/` through `.../mcp-transport/` |
| Case Studies | 7 | Microsoft Learn Docs, Azure AI Travel Agents, GitHub Registry, etc. |
| Lab Exercises (Module 10) | 4 | AI Toolkit workshop labs |
| Lab Exercises (Module 11) | 13 | Database integration labs |
| Programming Languages | 6 | C#, Java, JavaScript, Python, TypeScript, Rust |
| Translation Languages | 52+ | Arabic, Chinese, Spanish, French, German, etc. |

Sources: [README.md:21-27](), [README.md:124-183]()

### Key External Resources

The curriculum integrates with official MCP resources:

- Official documentation: `modelcontextprotocol.io`
- Specification: `spec.modelcontextprotocol.io`
- GitHub organization: `github.com/modelcontextprotocol`
- SDK repositories: `modelcontextprotocol/{language}-sdk`

Sources: [README.md:42-49](), [03-GettingStarted/README.md:60-69]()

## Usage Patterns

### For Beginners

1. Start with `README.md` to understand scope and objectives
2. Review `study_guide.md` for visual curriculum map
3. Read `00-Introduction/README.md` for protocol overview
4. Choose language and follow `03-GettingStarted/samples/{language}/`
5. Complete guides 3.1 through 3.11 sequentially

### For Experienced Developers

1. Skim `01-CoreConcepts/README.md` for architecture details
2. Jump to `05-AdvancedTopics/` for specialized patterns
3. Review `09-CaseStudy/` for production examples
4. Explore `11-MCPServerHandsOnLabs/` for comprehensive integration

### For Contributors

1. Review `06-CommunityContributions/` for guidelines
2. Check `.github/` for issue and PR templates
3. Consult `changelog.md` for recent updates
4. Join Microsoft Foundry Discord community

Sources: [README.md:244-253](), [study_guide.md:259-264]()

---

