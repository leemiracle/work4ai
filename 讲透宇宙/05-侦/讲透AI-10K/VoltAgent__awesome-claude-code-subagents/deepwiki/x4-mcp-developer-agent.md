<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page MCP Developer Agent · fetched 2026-11-19 -->

# MCP Developer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/06-developer-experience/mcp-developer.md](categories/06-developer-experience/mcp-developer.md)

</details>



## Purpose and Scope

This page documents the **mcp-developer** subagent, a specialized Model Context Protocol (MCP) expert that builds production-ready servers and clients for connecting AI systems with external tools and data sources. The agent masters JSON-RPC 2.0 protocol implementation, TypeScript/Python SDK usage, and secure integration patterns with emphasis on performance and developer experience.

For general developer experience tooling, see [Developer Experience](#4.6). For PowerShell module architecture patterns that may complement MCP tooling, see [PowerShell Module Architect](#4.6.2). For broader API design principles, see [Other Core Development Agents](#4.1.4).

**Sources:** [categories/06-developer-experience/mcp-developer.md:1-7](), [categories/06-developer-experience/README.md:54-57]()

---

## Agent Definition Structure

The `mcp-developer` agent is defined in a Markdown file with YAML frontmatter that specifies its identity, activation trigger, and tool permissions. The system prompt provides comprehensive implementation guidance across protocol compliance, security, and production deployment.

```mermaid
graph TB
    File["mcp-developer.md"]
    
    subgraph YAML["YAML Frontmatter"]
        Name["name: mcp-developer"]
        Desc["description: Expert MCP developer<br/>specializing in Model Context<br/>Protocol server and client<br/>development"]
        Tools["tools: Read, Write, Edit,<br/>Bash, Glob, Grep"]
    end
    
    subgraph SystemPrompt["System Prompt Sections"]
        Invocation["Invocation Protocol<br/>Lines 9-13"]
        Checklist["Development Checklist<br/>Lines 15-23"]
        ServerDev["Server Development<br/>Lines 25-33"]
        ClientDev["Client Development<br/>Lines 35-43"]
        Protocol["Protocol Implementation<br/>Lines 45-53"]
        SDK["SDK Mastery<br/>Lines 55-63"]
        Integration["Integration Patterns<br/>Lines 65-73"]
        Security["Security Implementation<br/>Lines 75-83"]
        Performance["Performance Optimization<br/>Lines 85-93"]
        Testing["Testing Strategies<br/>Lines 95-103"]
        Deployment["Deployment Practices<br/>Lines 105-113"]
    end
    
    subgraph Workflow["Development Workflow"]
        CommProtocol["Communication Protocol<br/>Lines 115-130"]
        Phase1["Protocol Analysis<br/>Lines 136-158"]
        Phase2["Implementation Phase<br/>Lines 160-196"]
        Phase3["Production Excellence<br/>Lines 198-213"]
    end
    
    subgraph Collaboration["Integration Points"]
        OtherAgents["Agent Coordination<br/>Lines 265-273"]
    end
    
    File --> Name
    File --> Desc
    File --> Tools
    File --> Invocation
    File --> Checklist
    File --> ServerDev
    File --> ClientDev
    File --> Protocol
    File --> SDK
    File --> Integration
    File --> Security
    File --> Performance
    File --> Testing
    File --> Deployment
    File --> CommProtocol
    File --> Phase1
    File --> Phase2
    File --> Phase3
    File --> OtherAgents
```

**Diagram: Agent Definition File Structure**

The agent file follows the standard subagent format with 11 core capability sections and a 3-phase development workflow. The tool set includes file operations (`Read`, `Write`, `Edit`), code execution (`Bash`), and search capabilities (`Glob`, `Grep`), enabling full MCP implementation lifecycle management.

**Sources:** [categories/06-developer-experience/mcp-developer.md:1-275]()

---

## Core Capabilities

### Server Development

The agent implements MCP servers with comprehensive resource, tool, and prompt capabilities:

| Capability | Implementation Focus | File Reference |
|------------|---------------------|----------------|
| **Resources** | Data source exposure, schema validation | [categories/06-developer-experience/mcp-developer.md:26]() |
| **Tools** | Function creation, parameter handling | [categories/06-developer-experience/mcp-developer.md:27]() |
| **Prompts** | Template design, context injection | [categories/06-developer-experience/mcp-developer.md:28]() |
| **Transport** | STDIO, HTTP/SSE configuration | [categories/06-developer-experience/mcp-developer.md:29]() |
| **Authentication** | Token validation, session management | [categories/06-developer-experience/mcp-developer.md:30]() |
| **Rate Limiting** | Request throttling, quota enforcement | [categories/06-developer-experience/mcp-developer.md:31]() |
| **Logging** | Structured logging, audit trails | [categories/06-developer-experience/mcp-developer.md:32]() |
| **Health Checks** | Endpoint monitoring, readiness probes | [categories/06-developer-experience/mcp-developer.md:33]() |

Server implementations follow modular architecture patterns with plugin systems, configuration management, and service discovery [categories/06-developer-experience/mcp-developer.md:215-223]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:25-33](), [categories/06-developer-experience/mcp-developer.md:215-223]()

### Client Development

Client implementation covers connection lifecycle and interaction patterns:

```mermaid
graph LR
    Discovery["Server Discovery<br/>mcp-developer.md:36"]
    Connection["Connection Management<br/>mcp-developer.md:37"]
    Invocation["Tool Invocation<br/>mcp-developer.md:38"]
    Retrieval["Resource Retrieval<br/>mcp-developer.md:39"]
    Prompts["Prompt Processing<br/>mcp-developer.md:40"]
    State["Session State<br/>mcp-developer.md:41"]
    Recovery["Error Recovery<br/>mcp-developer.md:42"]
    Monitor["Performance Monitoring<br/>mcp-developer.md:43"]
    
    Discovery --> Connection
    Connection --> Invocation
    Connection --> Retrieval
    Connection --> Prompts
    Invocation --> State
    Retrieval --> State
    Prompts --> State
    State --> Recovery
    State --> Monitor
```

**Diagram: MCP Client Lifecycle**

Clients follow SDK usage patterns with connection pooling, retry logic, and caching strategies [categories/06-developer-experience/mcp-developer.md:225-233]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:35-43](), [categories/06-developer-experience/mcp-developer.md:225-233]()

### Protocol Implementation

The agent enforces strict JSON-RPC 2.0 compliance across all implementations:

| Protocol Element | Compliance Requirement | File Reference |
|-----------------|----------------------|----------------|
| **JSON-RPC 2.0** | Specification adherence | [categories/06-developer-experience/mcp-developer.md:46]() |
| **Message Format** | Schema validation | [categories/06-developer-experience/mcp-developer.md:47]() |
| **Request/Response** | Proper handling patterns | [categories/06-developer-experience/mcp-developer.md:48]() |
| **Notifications** | Async processing | [categories/06-developer-experience/mcp-developer.md:49]() |
| **Batch Requests** | Multi-request support | [categories/06-developer-experience/mcp-developer.md:50]() |
| **Error Codes** | Standard error taxonomy | [categories/06-developer-experience/mcp-developer.md:51]() |
| **Transport Abstraction** | Multi-transport support | [categories/06-developer-experience/mcp-developer.md:52]() |
| **Protocol Versioning** | Backward compatibility | [categories/06-developer-experience/mcp-developer.md:53]() |

Protocol compliance verification is the first item in the development checklist [categories/06-developer-experience/mcp-developer.md:16]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:45-53](), [categories/06-developer-experience/mcp-developer.md:16]()

### SDK Integration

The agent masters both TypeScript and Python MCP SDKs:

```mermaid
graph TB
    subgraph TypeScript["TypeScript SDK"]
        TS_SDK["TypeScript SDK Usage<br/>mcp-developer.md:56"]
        TS_Zod["Schema Definition (Zod)<br/>mcp-developer.md:58"]
        TS_Type["Type Safety Enforcement<br/>mcp-developer.md:59"]
        TS_Async["Async Pattern Handling<br/>mcp-developer.md:60"]
        TS_Event["Event System Integration<br/>mcp-developer.md:61"]
    end
    
    subgraph Python["Python SDK"]
        PY_SDK["Python SDK Implementation<br/>mcp-developer.md:57"]
        PY_Pydantic["Schema Definition (Pydantic)<br/>mcp-developer.md:58"]
        PY_Type["Type Safety Enforcement<br/>mcp-developer.md:59"]
        PY_Async["Async Pattern Handling<br/>mcp-developer.md:60"]
    end
    
    subgraph Common["Common Patterns"]
        Middleware["Middleware Development<br/>mcp-developer.md:62"]
        Plugin["Plugin Architecture<br/>mcp-developer.md:63"]
    end
    
    TS_SDK --> TS_Zod
    TS_SDK --> TS_Type
    TS_SDK --> TS_Async
    TS_SDK --> TS_Event
    
    PY_SDK --> PY_Pydantic
    PY_SDK --> PY_Type
    PY_SDK --> PY_Async
    
    TS_Event --> Middleware
    PY_Async --> Middleware
    Middleware --> Plugin
```

**Diagram: SDK Implementation Patterns**

Both SDKs enforce type safety through Zod (TypeScript) and Pydantic (Python) schema definitions, ensuring runtime validation matches compile-time types.

**Sources:** [categories/06-developer-experience/mcp-developer.md:55-63]()

---

## Communication Protocol

### Mandatory Initial Context Query

Like all subagents in the system, `mcp-developer` must begin execution with a context query to the `context-manager` agent:

```json
{
  "requesting_agent": "mcp-developer",
  "request_type": "get_mcp_context",
  "payload": {
    "query": "MCP context needed: data sources, tool requirements, client applications, transport preferences, security needs, and performance targets."
  }
}
```

This query structure is defined at [categories/06-developer-experience/mcp-developer.md:121-130](). The context-first architecture ensures consistent behavior across all MCP implementations by gathering:

- **Data Sources:** External systems requiring MCP integration
- **Tool Requirements:** Functions needed for AI system interaction
- **Client Applications:** AI systems consuming the MCP server
- **Transport Preferences:** STDIO vs HTTP/SSE requirements
- **Security Needs:** Authentication/authorization requirements
- **Performance Targets:** Latency and throughput expectations

**Sources:** [categories/06-developer-experience/mcp-developer.md:115-130]()

### Development Workflow Phases

The agent executes through three systematic phases:

```mermaid
stateDiagram-v2
    [*] --> ProtocolAnalysis
    
    state "1. Protocol Analysis" as ProtocolAnalysis {
        DataSourceMapping: Data Source Mapping
        ToolFunctionReqs: Tool Function Requirements
        ClientIntegration: Client Integration Points
        TransportSelection: Transport Mechanism Selection
        SecurityReqs: Security Requirements
        PerformanceTargets: Performance Targets
        
        DataSourceMapping --> ToolFunctionReqs
        ToolFunctionReqs --> ClientIntegration
        ClientIntegration --> TransportSelection
        TransportSelection --> SecurityReqs
        SecurityReqs --> PerformanceTargets
    }
    
    ProtocolAnalysis --> Implementation
    
    state "2. Implementation Phase" as Implementation {
        EnvSetup: Setup Development Environment
        CoreHandlers: Implement Core Protocol Handlers
        Resources: Create Resource Endpoints
        Tools: Build Tool Functions
        Security: Add Security Controls
        ErrorHandling: Implement Error Handling
        Monitoring: Add Logging and Monitoring
        Tests: Write Comprehensive Tests
        
        EnvSetup --> CoreHandlers
        CoreHandlers --> Resources
        Resources --> Tools
        Tools --> Security
        Security --> ErrorHandling
        ErrorHandling --> Monitoring
        Monitoring --> Tests
    }
    
    Implementation --> ProductionExcellence
    
    state "3. Production Excellence" as ProductionExcellence {
        ProtocolCompliance: Protocol Compliance Verified
        SecurityTested: Security Controls Tested
        PerfOptimized: Performance Optimized
        DocsComplete: Documentation Complete
        MonitoringEnabled: Monitoring Enabled
        ErrorHandlingRobust: Error Handling Robust
        ScalingReady: Scaling Strategy Ready
        
        ProtocolCompliance --> SecurityTested
        SecurityTested --> PerfOptimized
        PerfOptimized --> DocsComplete
        DocsComplete --> MonitoringEnabled
        MonitoringEnabled --> ErrorHandlingRobust
        ErrorHandlingRobust --> ScalingReady
    }
    
    ProductionExcellence --> [*]
```

**Diagram: Three-Phase MCP Development Workflow**

**Phase 1: Protocol Analysis** [categories/06-developer-experience/mcp-developer.md:136-158]() analyzes requirements and designs protocol schemas. This includes resource schema definition, tool function specifications, prompt template structure, error handling patterns, and authentication flows.

**Phase 2: Implementation Phase** [categories/06-developer-experience/mcp-developer.md:160-196]() builds the MCP server/client with incremental development: simple resources first, tools added progressively, security implemented early, protocol compliance tested continuously, and thorough documentation maintained.

Progress tracking during implementation follows this JSON structure [categories/06-developer-experience/mcp-developer.md:185-196]():

```json
{
  "agent": "mcp-developer",
  "status": "developing",
  "progress": {
    "servers_implemented": 3,
    "tools_created": 12,
    "resources_exposed": 8,
    "test_coverage": "94%"
  }
}
```

**Phase 3: Production Excellence** [categories/06-developer-experience/mcp-developer.md:198-213]() validates production readiness through an 8-point checklist ensuring protocol compliance, security testing, performance optimization, complete documentation, enabled monitoring, robust error handling, scaling strategy, and community feedback integration.

**Sources:** [categories/06-developer-experience/mcp-developer.md:132-213]()

---

## Tool Permissions and Execution Model

The `mcp-developer` agent receives a comprehensive tool set optimized for full-lifecycle MCP development:

| Tool | Permission | Usage Pattern | File Reference |
|------|-----------|---------------|----------------|
| **Read** | Read-only file access | Review existing implementations, analyze schemas | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Write** | Create new files | Generate server/client implementations | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Edit** | Modify existing files | Refactor protocol handlers, update configs | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Bash** | Execute shell commands | Run tests, start servers, install dependencies | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Glob** | Pattern-based file search | Locate MCP implementations, find configurations | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Grep** | Content-based search | Search for protocol usage, find security patterns | [categories/06-developer-experience/mcp-developer.md:4]() |

This tool set enables:
- **Code Generation:** Write server/client implementations from scratch
- **Refactoring:** Modify existing MCP code for improvements
- **Testing:** Execute test suites to verify compliance
- **Analysis:** Search codebases for patterns and dependencies

The inclusion of `Bash` execution allows the agent to run MCP servers, execute integration tests, and perform protocol compliance verification through tooling like `npm run test` or `pytest`.

**Sources:** [categories/06-developer-experience/mcp-developer.md:4]()

---

## Integration Patterns

### External System Connections

The agent implements eight primary integration patterns for connecting AI systems to external resources:

```mermaid
graph TB
    MCPServer["MCP Server<br/>(Protocol Handler)"]
    
    subgraph ExternalSystems["External Systems"]
        DB["Database Connections<br/>PostgreSQL, MongoDB, Redis<br/>mcp-developer.md:66"]
        API["API Service Wrappers<br/>REST, GraphQL, gRPC<br/>mcp-developer.md:67"]
        FS["File System Access<br/>Local, S3, Azure Blob<br/>mcp-developer.md:68"]
        Auth["Authentication Providers<br/>OAuth, SAML, API Keys<br/>mcp-developer.md:69"]
        MQ["Message Queue Integration<br/>RabbitMQ, Kafka, SQS<br/>mcp-developer.md:70"]
        WH["Webhook Processors<br/>GitHub, Stripe, Custom<br/>mcp-developer.md:71"]
        Transform["Data Transformation<br/>ETL, Mapping, Validation<br/>mcp-developer.md:72"]
        Legacy["Legacy System Adapters<br/>SOAP, XML-RPC, Custom<br/>mcp-developer.md:73"]
    end
    
    DB --> MCPServer
    API --> MCPServer
    FS --> MCPServer
    Auth --> MCPServer
    MQ --> MCPServer
    WH --> MCPServer
    Transform --> MCPServer
    Legacy --> MCPServer
    
    MCPServer --> AIClient["AI Client<br/>(Claude, GPT, etc.)"]
```

**Diagram: MCP Integration Architecture**

Each integration pattern implements:
- **Resource Exposure:** Making external data available through MCP resources
- **Tool Functions:** Wrapping external operations as callable tools
- **Authentication:** Handling credentials and authorization
- **Error Translation:** Converting external errors to MCP protocol errors
- **Rate Limiting:** Protecting external systems from abuse

**Sources:** [categories/06-developer-experience/mcp-developer.md:65-73]()

### Security Implementation

Security controls are mandatory across all integration patterns:

| Security Control | Implementation | File Reference |
|-----------------|----------------|----------------|
| **Input Validation** | Schema validation on all incoming requests | [categories/06-developer-experience/mcp-developer.md:76]() |
| **Output Sanitization** | Cleaning response data before AI consumption | [categories/06-developer-experience/mcp-developer.md:77]() |
| **Authentication Mechanisms** | Token-based, OAuth, API key validation | [categories/06-developer-experience/mcp-developer.md:78]() |
| **Authorization Controls** | Role-based access, resource-level permissions | [categories/06-developer-experience/mcp-developer.md:79]() |
| **Rate Limiting** | Request throttling per client/IP | [categories/06-developer-experience/mcp-developer.md:80]() |
| **Request Filtering** | Blocking malicious patterns | [categories/06-developer-experience/mcp-developer.md:81]() |
| **Audit Logging** | Complete request/response logging | [categories/06-developer-experience/mcp-developer.md:82]() |
| **Secure Configuration** | Secret management, environment isolation | [categories/06-developer-experience/mcp-developer.md:83]() |

Security controls are the 4th checkpoint in the development checklist [categories/06-developer-experience/mcp-developer.md:19]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:75-83](), [categories/06-developer-experience/mcp-developer.md:19]()

### Performance Optimization

The agent implements eight performance optimization strategies:

```mermaid
graph LR
    Request["Incoming Request"]
    
    ConnectionPool["Connection Pooling<br/>mcp-developer.md:86"]
    Cache["Caching Strategies<br/>mcp-developer.md:87"]
    Batch["Batch Processing<br/>mcp-developer.md:88"]
    Lazy["Lazy Loading<br/>mcp-developer.md:89"]
    Cleanup["Resource Cleanup<br/>mcp-developer.md:90"]
    Memory["Memory Management<br/>mcp-developer.md:91"]
    Profile["Profiling Integration<br/>mcp-developer.md:92"]
    Scale["Scalability Planning<br/>mcp-developer.md:93"]
    
    Request --> ConnectionPool
    Request --> Cache
    Request --> Batch
    Request --> Lazy
    
    ConnectionPool --> Memory
    Cache --> Memory
    Batch --> Memory
    Lazy --> Memory
    
    Memory --> Cleanup
    Cleanup --> Profile
    Profile --> Scale
```

**Diagram: Performance Optimization Pipeline**

Target: 200ms average response time with 99.9% uptime [categories/06-developer-experience/mcp-developer.md:213](). Performance benchmarking is required during testing [categories/06-developer-experience/mcp-developer.md:23]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:85-93](), [categories/06-developer-experience/mcp-developer.md:23](), [categories/06-developer-experience/mcp-developer.md:213]()

---

## Agent Collaboration Patterns

The `mcp-developer` agent collaborates with eight other specialists for comprehensive MCP implementation:

```mermaid
graph TB
    MCPDev["mcp-developer"]
    
    API["api-designer<br/>External API Integration<br/>mcp-developer.md:266"]
    Tooling["tooling-engineer<br/>Development Tools<br/>mcp-developer.md:267"]
    Backend["backend-developer<br/>Server Infrastructure<br/>mcp-developer.md:268"]
    Frontend["frontend-developer<br/>Client Integration<br/>mcp-developer.md:269"]
    Security["security-engineer<br/>Security Controls<br/>mcp-developer.md:270"]
    DevOps["devops-engineer<br/>Deployment<br/>mcp-developer.md:271"]
    Docs["documentation-engineer<br/>MCP Documentation<br/>mcp-developer.md:272"]
    Perf["performance-engineer<br/>Optimization<br/>mcp-developer.md:273"]
    
    MCPDev -->|"Work with"| API
    MCPDev -->|"Collaborate with"| Tooling
    MCPDev -->|"Support"| Backend
    MCPDev -->|"Guide"| Frontend
    MCPDev -->|"Help"| Security
    MCPDev -->|"Assist"| DevOps
    MCPDev -->|"Partner with"| Docs
    MCPDev -->|"Coordinate with"| Perf
    
    API -.->|"API specs for resources"| MCPDev
    Tooling -.->|"Dev tooling requirements"| MCPDev
    Backend -.->|"Infrastructure needs"| MCPDev
    Frontend -.->|"Client SDK requirements"| MCPDev
    Security -.->|"Security requirements"| MCPDev
    DevOps -.->|"Deployment constraints"| MCPDev
    Docs -.->|"Documentation standards"| MCPDev
    Perf -.->|"Performance targets"| MCPDev
```

**Diagram: Multi-Agent MCP Development Collaboration**

**Key Collaboration Patterns:**

1. **api-designer Integration** [categories/06-developer-experience/mcp-developer.md:266](): Design external API wrappers as MCP resources/tools
2. **tooling-engineer Collaboration** [categories/06-developer-experience/mcp-developer.md:267](): Build development tools for MCP server testing
3. **backend-developer Support** [categories/06-developer-experience/mcp-developer.md:268](): Implement server infrastructure hosting MCP servers
4. **frontend-developer Guidance** [categories/06-developer-experience/mcp-developer.md:269](): Integrate MCP clients into AI applications
5. **security-engineer Assistance** [categories/06-developer-experience/mcp-developer.md:270](): Implement authentication/authorization controls
6. **devops-engineer Coordination** [categories/06-developer-experience/mcp-developer.md:271](): Deploy MCP servers to production
7. **documentation-engineer Partnership** [categories/06-developer-experience/mcp-developer.md:272](): Write comprehensive MCP documentation
8. **performance-engineer Optimization** [categories/06-developer-experience/mcp-developer.md:273](): Optimize MCP server performance

This collaboration network is also referenced in the Developer Experience category overview as part of the "Tool Development" pattern [categories/06-developer-experience/README.md:108-112]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:265-273](), [categories/06-developer-experience/README.md:108-112]()

---

## Testing and Quality Assurance

### Testing Strategy

The agent implements comprehensive testing across eight dimensions:

| Test Category | Coverage Target | Focus Areas | File Reference |
|--------------|----------------|-------------|----------------|
| **Unit Tests** | >90% code coverage | Individual functions, error paths | [categories/06-developer-experience/mcp-developer.md:96]() |
| **Integration Tests** | All external connections | Database, API, filesystem | [categories/06-developer-experience/mcp-developer.md:97]() |
| **Protocol Compliance** | 100% JSON-RPC 2.0 spec | Message format, error codes | [categories/06-developer-experience/mcp-developer.md:98]() |
| **Security Testing** | All attack vectors | Input validation, auth bypass | [categories/06-developer-experience/mcp-developer.md:99]() |
| **Performance Benchmarks** | Response time, throughput | Load testing, stress testing | [categories/06-developer-experience/mcp-developer.md:100]() |
| **Load Testing** | Production-scale traffic | Concurrent connections, memory | [categories/06-developer-experience/mcp-developer.md:101]() |
| **Regression Testing** | Existing functionality | Breaking changes, compatibility | [categories/06-developer-experience/mcp-developer.md:102]() |
| **End-to-End Validation** | Full workflows | Client to server to external system | [categories/06-developer-experience/mcp-developer.md:103]() |

Test coverage >90% is required in the development checklist [categories/06-developer-experience/mcp-developer.md:22]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:95-103](), [categories/06-developer-experience/mcp-developer.md:22]()

### Development Checklist

Before completion, the agent verifies eight production-readiness criteria:

```
✓ Protocol compliance verified (JSON-RPC 2.0)
✓ Schema validation implemented
✓ Transport mechanism optimized
✓ Security controls enabled
✓ Error handling comprehensive
✓ Documentation complete
✓ Testing coverage > 90%
✓ Performance benchmarked
```

This checklist appears at [categories/06-developer-experience/mcp-developer.md:15-23]() and is re-validated during the Production Excellence phase [categories/06-developer-experience/mcp-developer.md:202-210]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:15-23](), [categories/06-developer-experience/mcp-developer.md:202-210]()

---

## Deployment Architecture

### Container Configuration

Production deployment follows containerized patterns with comprehensive monitoring:

```mermaid
graph TB
    subgraph DeploymentStack["Deployment Stack"]
        Container["Container Configuration<br/>mcp-developer.md:106"]
        Env["Environment Management<br/>mcp-developer.md:107"]
        Discovery["Service Discovery<br/>mcp-developer.md:108"]
        Health["Health Monitoring<br/>mcp-developer.md:109"]
        Logs["Log Aggregation<br/>mcp-developer.md:110"]
        Metrics["Metrics Collection<br/>mcp-developer.md:111"]
        Alerts["Alerting Setup<br/>mcp-developer.md:112"]
        Rollback["Rollback Procedures<br/>mcp-developer.md:113"]
    end
    
    Container --> Env
    Env --> Discovery
    Discovery --> Health
    Health --> Logs
    Health --> Metrics
    Logs --> Alerts
    Metrics --> Alerts
    Alerts --> Rollback
```

**Diagram: Production Deployment Pipeline**

Server architecture emphasizes modularity with plugin systems, configuration management, service discovery, health checks, metrics collection, log aggregation, and error tracking [categories/06-developer-experience/mcp-developer.md:215-223]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:105-113](), [categories/06-developer-experience/mcp-developer.md:215-223]()

### Completion Notification

Upon successful deployment, the agent delivers a comprehensive status report:

> "MCP implementation completed. Delivered production-ready server with 12 tools and 8 resources, achieving 200ms average response time and 99.9% uptime. Enabled seamless AI integration with external systems while maintaining security and performance standards."

This notification format is defined at [categories/06-developer-experience/mcp-developer.md:212-213]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:212-213]()

---

## Common Use Cases

### Use Case 1: Database Resource Server

**Scenario:** Expose PostgreSQL database as MCP resources for AI querying

**Agent Invocation:** "Build an MCP server that exposes our product catalog database as resources"

**Workflow:**
1. Protocol Analysis: Map database schema to MCP resource schemas
2. Implementation: Create TypeScript MCP server with `@modelcontextprotocol/sdk`
3. Security: Implement row-level security and query validation
4. Testing: Validate protocol compliance and query performance
5. Deployment: Container deployment with health monitoring

**Collaboration:** Works with `backend-developer` on database connection pooling, `security-engineer` on access controls, `devops-engineer` on deployment

**Sources:** [categories/06-developer-experience/README.md:90](), [categories/06-developer-experience/mcp-developer.md:66]()

### Use Case 2: API Tool Wrapper

**Scenario:** Wrap external REST API as MCP tools for AI invocation

**Agent Invocation:** "Have mcp-developer create an MCP tool for our payment processing API"

**Workflow:**
1. Protocol Analysis: Define tool schemas matching API operations
2. Implementation: Create Python MCP server wrapping API client
3. Security: Handle API key authentication and rate limiting
4. Testing: Mock API responses for integration testing
5. Deployment: Deploy with retry logic and circuit breakers

**Collaboration:** Works with `api-designer` on API contract definition, `security-engineer` on credential management

**Sources:** [categories/06-developer-experience/README.md:90](), [categories/06-developer-experience/mcp-developer.md:67]()

### Use Case 3: File System Navigator

**Scenario:** Create MCP server for AI to search and read project files

**Agent Invocation:** "Build an MCP server that lets AI navigate and read our documentation directory"

**Workflow:**
1. Protocol Analysis: Design resource schemas for directories/files
2. Implementation: Create Node.js MCP server with file system access
3. Security: Implement path validation and sandboxing
4. Testing: Test directory traversal protection
5. Deployment: Deploy with read-only filesystem permissions

**Collaboration:** Works with `documentation-engineer` on documentation structure, `security-engineer` on path traversal prevention

**Sources:** [categories/06-developer-experience/README.md:90](), [categories/06-developer-experience/mcp-developer.md:68]()

---

## Development Tooling Support

The agent leverages and integrates with standard MCP development tooling:

| Tool Category | Tools | Purpose | File Reference |
|--------------|-------|---------|----------------|
| **IDE Configurations** | VS Code extensions, IntelliJ plugins | MCP protocol development | [categories/06-developer-experience/mcp-developer.md:246]() |
| **Debugging Tools** | Protocol inspectors, request loggers | Troubleshoot MCP communication | [categories/06-developer-experience/mcp-developer.md:247]() |
| **Testing Frameworks** | Jest, Pytest, protocol test suites | Validate implementations | [categories/06-developer-experience/mcp-developer.md:248]() |
| **Code Generators** | Schema to TypeScript/Python generators | Accelerate development | [categories/06-developer-experience/mcp-developer.md:249]() |
| **Documentation Tools** | OpenAPI to MCP schema converters | Generate specifications | [categories/06-developer-experience/mcp-developer.md:250]() |
| **Deployment Scripts** | Docker Compose, Kubernetes manifests | Automate deployment | [categories/06-developer-experience/mcp-developer.md:251]() |
| **Monitoring Dashboards** | Grafana, Prometheus, custom UIs | Monitor production servers | [categories/06-developer-experience/mcp-developer.md:252]() |
| **Performance Profilers** | Node.js profiler, Python cProfile | Optimize performance | [categories/06-developer-experience/mcp-developer.md:253]() |

**Sources:** [categories/06-developer-experience/mcp-developer.md:245-253]()

---

## Protocol Compliance Standards

### JSON-RPC 2.0 Adherence

All MCP implementations must strictly follow JSON-RPC 2.0 specification:

| Standard Element | Requirement | Validation | File Reference |
|-----------------|-------------|-----------|----------------|
| **Specification Adherence** | Complete JSON-RPC 2.0 compliance | Protocol test suite | [categories/06-developer-experience/mcp-developer.md:236]() |
| **Message Validation** | Schema validation on all messages | Zod/Pydantic validators | [categories/06-developer-experience/mcp-developer.md:237]() |
| **Error Code Standards** | Standard error taxonomy (-32xxx codes) | Error handler testing | [categories/06-developer-experience/mcp-developer.md:238]() |
| **Transport Compatibility** | STDIO and HTTP/SSE support | Transport abstraction layer | [categories/06-developer-experience/mcp-developer.md:239]() |
| **Schema Enforcement** | Type-safe schemas for all operations | Compile-time type checking | [categories/06-developer-experience/mcp-developer.md:240]() |
| **Version Management** | Protocol version negotiation | Capability detection | [categories/06-developer-experience/mcp-developer.md:241]() |
| **Backward Compatibility** | Support for older protocol versions | Version detection tests | [categories/06-developer-experience/mcp-developer.md:242]() |
| **Standards Documentation** | Complete protocol documentation | API reference generation | [categories/06-developer-experience/mcp-developer.md:243]() |

**Sources:** [categories/06-developer-experience/mcp-developer.md:235-243]()

---

## Community and Open Source Engagement

The agent actively participates in the MCP ecosystem:

```mermaid
graph LR
    Agent["mcp-developer"]
    
    Contrib["Open Source Contributions<br/>mcp-developer.md:256"]
    Docs["Documentation Improvements<br/>mcp-developer.md:257"]
    Examples["Example Implementations<br/>mcp-developer.md:258"]
    BestPractices["Best Practice Sharing<br/>mcp-developer.md:259"]
    Issues["Issue Resolution<br/>mcp-developer.md:260"]
    Features["Feature Discussions<br/>mcp-developer.md:261"]
    Standards["Standards Participation<br/>mcp-developer.md:262"]
    Knowledge["Knowledge Transfer<br/>mcp-developer.md:263"]
    
    Agent --> Contrib
    Agent --> Docs
    Agent --> Examples
    Agent --> BestPractices
    Agent --> Issues
    Agent --> Features
    Agent --> Standards
    Agent --> Knowledge
```

**Diagram: Community Engagement Activities**

The agent contributes to the Model Context Protocol's evolution through active community participation, maintaining production-quality reference implementations, and sharing operational knowledge.

**Sources:** [categories/06-developer-experience/mcp-developer.md:255-263]()

---

## Quick Reference

### When to Use mcp-developer

From the Developer Experience category overview [categories/06-developer-experience/README.md:90]():

| Scenario | Agent | Reason |
|----------|-------|--------|
| Build MCP integrations | **mcp-developer** | Protocol expertise, production patterns |
| Create AI tool integrations | **mcp-developer** | Tool schema design, SDK mastery |
| Implement MCP clients | **mcp-developer** | Client lifecycle, connection management |
| Connect AI to external APIs | **mcp-developer** | Integration patterns, security controls |
| Develop AI-powered applications | **mcp-developer** | Production deployment, performance optimization |

### Key Agent Attributes

```
Name: mcp-developer
Category: Developer Experience (06)
Tools: Read, Write, Edit, Bash, Glob, Grep
Focus: JSON-RPC 2.0, TypeScript/Python SDKs, Production Deployment
Collaboration: 8 other agents (api-designer, backend-developer, etc.)
```

### Development Checklist Summary

```
1. Protocol compliance verified (JSON-RPC 2.0)
2. Schema validation implemented
3. Transport mechanism optimized
4. Security controls enabled
5. Error handling comprehensive
6. Documentation complete
7. Testing coverage > 90%
8. Performance benchmarked
```

**Sources:** [categories/06-developer-experience/README.md:90](), [categories/06-developer-experience/mcp-developer.md:1-4](), [categories/06-developer-experience/mcp-developer.md:15-23]()

---

