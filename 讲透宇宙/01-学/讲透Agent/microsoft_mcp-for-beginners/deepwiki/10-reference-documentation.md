<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · page 10 Reference Documentation · fetched 2026-11-13 -->

# Reference Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-Introduction/README.md](00-Introduction/README.md)
- [01-CoreConcepts/README.md](01-CoreConcepts/README.md)
- [02-Security/README.md](02-Security/README.md)
- [02-Security/azure-content-safety-implementation.md](02-Security/azure-content-safety-implementation.md)
- [02-Security/azure-content-safety.md](02-Security/azure-content-safety.md)
- [02-Security/mcp-best-practices.md](02-Security/mcp-best-practices.md)
- [02-Security/mcp-security-best-practices-2025.md](02-Security/mcp-security-best-practices-2025.md)
- [02-Security/mcp-security-controls-2025.md](02-Security/mcp-security-controls-2025.md)
- [03-GettingStarted/README.md](03-GettingStarted/README.md)
- [05-AdvancedTopics/mcp-contextengineering/README.md](05-AdvancedTopics/mcp-contextengineering/README.md)
- [05-AdvancedTopics/mcp-transport/README.md](05-AdvancedTopics/mcp-transport/README.md)
- [README.md](README.md)
- [changelog.md](changelog.md)
- [study_guide.md](study_guide.md)

</details>



## Purpose and Scope

This page serves as a centralized reference guide to official Model Context Protocol (MCP) specifications, SDK documentation, and version history tracking. It provides authoritative links to external MCP resources and documents the current state of the protocol specification and supported SDKs.

For implementation guides and practical examples, see [Getting Started Guide](#3). For security standards and requirements, see [Security Architecture](#5). For advanced implementation patterns, see [Advanced Topics](#6).

## MCP Protocol Specification

The Model Context Protocol uses **date-based versioning** in YYYY-MM-DD format to track specification evolution. The current protocol version referenced throughout this curriculum is **2025-11-25**, released on November 25, 2025.

### Official Specification Resources

| Resource | Purpose | URL |
|----------|---------|-----|
| **MCP Documentation** | Primary documentation with tutorials and user guides | https://modelcontextprotocol.io/ |
| **MCP Specification** | Complete technical specification | https://modelcontextprotocol.io/docs/ |
| **Original Specification** | Additional technical details for advanced implementations | https://modelcontextprotocol.io/specification/versioning |
| **MCP GitHub Organization** | Official repository containing SDKs, tools, and samples | https://github.com/modelcontextprotocol |
| **MCP Community** | Developer discussions and support | https://github.com/orgs/modelcontextprotocol/discussions |

### Specification Version Format

The MCP protocol uses date-based versioning to track specification changes:

```mermaid
graph LR
    subgraph "Version Format"
        V["YYYY-MM-DD"]
        Y["Year"]
        M["Month"]
        D["Day"]
        V --> Y
        V --> M
        V --> D
    end
    
    subgraph "Current Version"
        CV["2025-11-25"]
        CVY["2025"]
        CVM["November"]
        CVD["25th"]
        CV --> CVY
        CV --> CVM
        CV --> CVD
    end
    
    V -.->|"Example"| CV
```

**Sources:** [01-CoreConcepts/README.md:69]()

### Protocol Architecture Components

The MCP specification defines a two-layer architecture consisting of the Data Layer and Transport Layer:

```mermaid
graph TB
    subgraph "MCP Specification 2025-11-25"
        DL["Data Layer"]
        TL["Transport Layer"]
    end
    
    subgraph "Data Layer Components"
        JSONRPC["JSON-RPC 2.0"]
        LM["Lifecycle Management"]
        SP["Server Primitives"]
        CP["Client Primitives"]
        RN["Real-time Notifications"]
    end
    
    subgraph "Transport Layer Mechanisms"
        STDIO["stdio Transport"]
        HTTP["HTTP Streaming (SSE)"]
    end
    
    DL --> JSONRPC
    DL --> LM
    DL --> SP
    DL --> CP
    DL --> RN
    
    TL --> STDIO
    TL --> HTTP
    
    SP --> Resources["Resources"]
    SP --> Prompts["Prompts"]
    SP --> Tools["Tools"]
    
    CP --> Sampling["Sampling"]
    CP --> Elicitation["Elicitation"]
    CP --> Logging["Logging"]
```

**Sources:** [01-CoreConcepts/README.md:246-289](), [README.md:69]()

## Official SDK Repositories

The MCP ecosystem provides official SDKs across multiple programming languages, each maintained by the MCP community or in collaboration with language-specific organizations.

### SDK Landscape

```mermaid
graph TB
    subgraph "Official MCP SDKs"
        MCP["Model Context Protocol"]
    end
    
    subgraph "Primary SDKs"
        CSDK["C# SDK"]
        JSDK["Java SDK"]
        TSSDK["TypeScript SDK"]
        PYSDK["Python SDK"]
    end
    
    subgraph "Additional SDKs"
        JSSDK["JavaScript SDK"]
        KSDK["Kotlin SDK"]
        SSDK["Swift SDK"]
        RSDK["Rust SDK"]
    end
    
    subgraph "Maintainers"
        MS["Microsoft"]
        SA["Spring AI"]
        LA["Loopwork AI"]
        COM["MCP Community"]
    end
    
    MCP --> CSDK
    MCP --> JSDK
    MCP --> TSSDK
    MCP --> PYSDK
    MCP --> JSSDK
    MCP --> KSDK
    MCP --> SSDK
    MCP --> RSDK
    
    CSDK -.->|"Collaboration"| MS
    JSDK -.->|"Collaboration"| SA
    SSDK -.->|"Collaboration"| LA
    TSSDK -.->|"Official"| COM
    PYSDK -.->|"Official"| COM
    RSDK -.->|"Official"| COM
```

**Sources:** [03-GettingStarted/README.md:62-69](), [README.md:148-156]()

### SDK Reference Table

| Language | Repository | Maintainer | Sample Path |
|----------|-----------|------------|-------------|
| **C#** | https://github.com/modelcontextprotocol/csharp-sdk | Microsoft | [03-GettingStarted/samples/csharp/]() |
| **Java** | https://github.com/modelcontextprotocol/java-sdk | Spring AI | [03-GettingStarted/samples/java/calculator/]() |
| **TypeScript** | https://github.com/modelcontextprotocol/typescript-sdk | MCP Community | [03-GettingStarted/samples/typescript/]() |
| **Python** | https://github.com/modelcontextprotocol/python-sdk | MCP Community | [03-GettingStarted/samples/python/]() |
| **JavaScript** | - | MCP Community | [03-GettingStarted/samples/javascript/]() |
| **Kotlin** | https://github.com/modelcontextprotocol/kotlin-sdk | MCP Community | - |
| **Swift** | https://github.com/modelcontextprotocol/swift-sdk | Loopwork AI | - |
| **Rust** | https://github.com/modelcontextprotocol/rust-sdk | MCP Community | [03-GettingStarted/samples/rust/]() |

**Sources:** [03-GettingStarted/README.md:62-69](), [README.md:190-207]()

### SDK Component Mapping

Each SDK implements the core MCP components with language-idiomatic patterns:

```mermaid
graph TB
    subgraph "SDK Components"
        Server["MCP Server"]
        Client["MCP Client"]
        Transport["Transport Layer"]
        Tools["Tool Registration"]
        Resources["Resource Management"]
        Prompts["Prompt Templates"]
    end
    
    subgraph "C# Implementation"
        CS_Server["McpServer"]
        CS_Transport["StdioServerTransport"]
        CS_Tool["AddTool<TInput, TOutput>"]
    end
    
    subgraph "Python Implementation"
        PY_Server["FastMCP"]
        PY_Transport["serve_stdio"]
        PY_Tool["@mcp.tool()"]
    end
    
    subgraph "TypeScript Implementation"
        TS_Server["McpServer"]
        TS_Transport["StdioServerTransport"]
        TS_Tool["server.tool()"]
    end
    
    subgraph "Java Implementation"
        J_Server["McpServer.builder()"]
        J_Transport["StdioServerTransport"]
        J_Tool["@Tool annotation"]
    end
    
    Server --> CS_Server
    Server --> PY_Server
    Server --> TS_Server
    Server --> J_Server
    
    Transport --> CS_Transport
    Transport --> PY_Transport
    Transport --> TS_Transport
    Transport --> J_Transport
    
    Tools --> CS_Tool
    Tools --> PY_Tool
    Tools --> TS_Tool
    Tools --> J_Tool
```

**Sources:** [01-CoreConcepts/README.md:305-445]()

## Version History and Changelog

The curriculum maintains a comprehensive changelog tracking specification updates, security pattern evolution, and content additions.

### Major Version Milestones

```mermaid
graph LR
    subgraph "MCP Specification Evolution"
        V1["Original Approach<br/>Custom OAuth Servers"]
        V2["2025-06-18<br/>External Identity Providers"]
        V3["2025-11-25<br/>Current Standard"]
    end
    
    subgraph "Security Evolution"
        S1["Custom Authentication"]
        S2["Entra ID Integration"]
        S3["Enhanced Token Validation"]
    end
    
    subgraph "Transport Evolution"
        T1["stdio Only"]
        T2["HTTP Streaming Added"]
        T3["Custom Transports"]
    end
    
    V1 --> V2
    V2 --> V3
    
    V1 -.->|"Required"| S1
    V2 -.->|"Allowed"| S2
    V3 -.->|"Mandatory Controls"| S3
    
    V1 -.-> T1
    V2 -.-> T2
    V3 -.-> T3
```

**Sources:** [changelog.md:1-398](), [02-Security/README.md:33-39]()

### Changelog Structure

The curriculum changelog is organized in reverse chronological order with the following categories:

| Date | Category | Description |
|------|----------|-------------|
| **December 18, 2025** | Security Update | MCP Specification 2025-11-25 alignment |
| **October 6, 2025** | Getting Started | Advanced server usage and simple auth chapters |
| **September 29, 2025** | Database Labs | Complete 13-lab database integration curriculum |
| **September 26, 2025** | Case Studies | GitHub MCP Registry integration |
| **September 15, 2025** | Advanced Topics | Custom transports and context engineering |
| **August 18, 2025** | Security | Comprehensive security documentation modernization |
| **July 16, 2025** | Navigation | README and study guide improvements |

**Sources:** [changelog.md:1-398]()

### Security Standard Evolution

The security documentation tracks the evolution from deprecated patterns to current best practices:

```mermaid
graph TB
    subgraph "Deprecated Patterns"
        DP1["MCP Server as OAuth Provider"]
        DP2["Token Passthrough"]
        DP3["Session-based Authentication"]
    end
    
    subgraph "Current Standards 2025-11-25"
        CS1["External Identity Providers"]
        CS2["Token Audience Validation"]
        CS3["Request-level Authorization"]
    end
    
    subgraph "Mandatory Requirements"
        MR1["MUST NOT accept non-issued tokens"]
        MR2["MUST verify ALL requests"]
        MR3["MUST NOT use sessions for auth"]
    end
    
    DP1 -.->|"Replaced by"| CS1
    DP2 -.->|"Prohibited"| CS2
    DP3 -.->|"Prohibited"| CS3
    
    CS1 --> MR1
    CS2 --> MR2
    CS3 --> MR3
```

**Sources:** [changelog.md:236-284](), [02-Security/README.md:33-50](), [02-Security/mcp-best-practices.md:1-172]()

## Additional Reference Materials

### Microsoft Security Ecosystem Integration

The curriculum integrates comprehensive Microsoft security solutions:

| Solution | Purpose | Documentation |
|----------|---------|---------------|
| **Microsoft Prompt Shields** | Prompt injection protection | https://learn.microsoft.com/azure/ai-services/content-safety/concepts/jailbreak-detection |
| **Azure Content Safety** | AI content filtering | https://learn.microsoft.com/azure/ai-services/content-safety/ |
| **Microsoft Entra ID** | Enterprise identity management | https://learn.microsoft.com/entra/identity-platform/v2-oauth2-auth-code-flow |
| **Azure Key Vault** | Secure credential storage | https://learn.microsoft.com/azure/key-vault/general/basic-concepts |
| **GitHub Advanced Security** | Supply chain security | https://github.com/security/advanced-security |

**Sources:** [02-Security/mcp-best-practices.md:116-122](), [02-Security/README.md:163-195]()

### Security Standards and Frameworks

```mermaid
graph TB
    subgraph "MCP Security References"
        MCP_SEC["MCP Security Best Practices"]
    end
    
    subgraph "Industry Standards"
        OAUTH["OAuth 2.1 Security"]
        OWASP["OWASP Top 10"]
        OWASP_LLM["OWASP Top 10 for LLMs"]
        NIST["NIST AI Risk Framework"]
        ISO["ISO 27001:2022"]
    end
    
    subgraph "Implementation Guides"
        APIM["Azure API Management"]
        ENTRA["Entra ID Integration"]
        TOKEN["Token Storage"]
        E2E["End-to-End Encryption"]
    end
    
    MCP_SEC --> OAUTH
    MCP_SEC --> OWASP
    MCP_SEC --> OWASP_LLM
    MCP_SEC --> NIST
    MCP_SEC --> ISO
    
    MCP_SEC --> APIM
    MCP_SEC --> ENTRA
    MCP_SEC --> TOKEN
    MCP_SEC --> E2E
```

**Sources:** [02-Security/mcp-best-practices.md:123-135]()

### On-Demand Learning Resources

The curriculum references comprehensive video content for hands-on learning:

| Resource | Topics Covered | Link |
|----------|----------------|------|
| **MCP Dev Days July 2025** | Productivity, DevTools, Community, Server Building | https://developer.microsoft.com/en-us/reactor/series/S-1563/ |
| **MCP Boot Camp August 2025** | Intensive video sessions in English, Portuguese, Spanish | Multiple regional links |
| **Let's Learn MCP Series** | Language-specific tutorials | C#, Java, JavaScript, Python tracks |

**Sources:** [README.md:253-293]()

### Repository Structure Reference

The complete curriculum structure spans 11 main modules with specialized sub-topics:

```mermaid
graph TB
    subgraph "Curriculum Structure"
        M00["00-Introduction"]
        M01["01-CoreConcepts"]
        M02["02-Security"]
        M03["03-GettingStarted"]
        M04["04-PracticalImplementation"]
        M05["05-AdvancedTopics"]
        M06["06-Community"]
        M07["07-EarlyAdoption"]
        M08["08-BestPractices"]
        M09["09-CaseStudy"]
        M10["10-Workshop"]
        M11["11-DatabaseLabs"]
    end
    
    subgraph "Supporting Resources"
        SG["study_guide.md"]
        CL["changelog.md"]
        TRANS["translations/"]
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
    
    M00 -.->|"Documented in"| SG
    M00 -.->|"Tracked in"| CL
    M00 -.->|"Translated to"| TRANS
```

**Sources:** [README.md:124-183](), [study_guide.md:117-245]()

## Standard Compliance and Interoperability

### MCP Compliance Requirements

All implementations in this curriculum adhere to the MCP Specification 2025-11-25 compliance requirements:

| Requirement | Status | Implementation Location |
|-------------|--------|------------------------|
| **JSON-RPC 2.0** | Mandatory | All SDK implementations |
| **Protocol Version Negotiation** | Mandatory | Initialization phase |
| **stdio Transport** | Recommended | [03-GettingStarted/05-stdio-server/]() |
| **HTTP Streaming** | Optional | [03-GettingStarted/06-http-streaming/]() |
| **Security Controls** | Mandatory | [02-Security/]() |
| **Token Validation** | Mandatory | Security implementations |

**Sources:** [01-CoreConcepts/README.md:246-289](), [02-Security/mcp-security-controls-2025.md:1-391]()

### Version Compatibility Matrix

The curriculum samples target the following MCP specification versions:

```mermaid
graph LR
    subgraph "Curriculum Versions"
        V_CURR["2025-11-25<br/>Current Specification"]
        V_PREV["2025-06-18<br/>Previous Version"]
    end
    
    subgraph "Updated Components"
        SEC["Security Documentation"]
        CORE["Core Concepts"]
        ADV["Advanced Topics"]
    end
    
    subgraph "Legacy References"
        LEG1["Authentication Evolution"]
        LEG2["Transport Additions"]
    end
    
    V_CURR --> SEC
    V_CURR --> CORE
    V_CURR --> ADV
    
    V_PREV -.->|"Documented"| LEG1
    V_PREV -.->|"Documented"| LEG2
```

**Sources:** [changelog.md:9-28](), [02-Security/README.md:29-39]()

---

