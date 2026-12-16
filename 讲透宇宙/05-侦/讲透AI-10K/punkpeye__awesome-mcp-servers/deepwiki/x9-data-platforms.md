<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Data Platforms · fetched 2026-11-19 -->

# Data Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers MCP servers that provide access to data platforms for data integration, transformation, and pipeline orchestration. Data platforms enable AI models to interact with ETL tools, analytics engines, stream processing systems, and data warehouses through standardized interfaces.

**Related documentation:**
- For direct database access (SQL/NoSQL/vector databases), see [Databases](#3.2.1)
- For cloud storage and file systems, see [File Systems](#3.2.2)
- For monitoring and observability tools, see [Monitoring](#3.5.3)

Sources: [README.md:512-527]()

## Platform Categories

Data platform servers fall into five primary categories based on their data processing capabilities:

| Category | Purpose | Key Servers | Deployment |
|----------|---------|-------------|------------|
| **ETL/Pipeline** | Data transformation and workflow orchestration | dbt, Flowcore, Keboola | Cloud/Local |
| **Analytics** | Business intelligence and data warehousing | Databricks, Qlik, Snowflake, BigQuery | Cloud |
| **Stream Processing** | Real-time event streaming and schema management | Kafka Schema Registry | Cloud/Local |
| **Data Integration** | Multi-source data aggregation and querying | Alkemi.ai | Cloud |
| **Business Systems** | CRM and operational data platforms | Method CRM, POS systems | Cloud/Local |

Sources: [README.md:512-527]()

## ETL and Pipeline Orchestration

### dbt Integration

The `dbt-mcp` server provides official integration with dbt (data build tool), enabling AI models to manage data transformation workflows.

**dbt MCP Server Architecture**

```mermaid
graph TB
    subgraph "AI Client Layer"
        Claude["AI Model<br/>(Claude/GPT)"]
    end
    
    subgraph "MCP Server Layer"
        DBTServer["dbt-mcp server<br/>Python"]
        DBTDocsServer["dbt-docs-mcp<br/>OSS alternative"]
    end
    
    subgraph "dbt Layer"
        DBTCore["dbt Core CLI"]
        DBTCloud["dbt Cloud API"]
        Metadata["Project Metadata"]
        SemanticLayer["Semantic Layer"]
    end
    
    subgraph "Data Warehouse Layer"
        Snowflake["Snowflake"]
        BigQuery["BigQuery"]
        Redshift["Redshift"]
        Postgres["PostgreSQL"]
    end
    
    Claude -->|MCP Protocol| DBTServer
    Claude -->|MCP Protocol| DBTDocsServer
    
    DBTServer -->|dbt CLI commands| DBTCore
    DBTServer -->|API calls| DBTCloud
    DBTServer -->|Read metadata| Metadata
    DBTServer -->|Query| SemanticLayer
    
    DBTDocsServer -->|Parse manifest.json| Metadata
    DBTDocsServer -->|Lineage analysis| Metadata
    
    DBTCore -->|Transform SQL| Snowflake
    DBTCore -->|Transform SQL| BigQuery
    DBTCore -->|Transform SQL| Redshift
    DBTCore -->|Transform SQL| Postgres
```

**Key Capabilities:**
- **Project Discovery**: Read `dbt_project.yml`, manifest files, and catalog metadata
- **Model Information**: Access model definitions, columns, tests, and documentation
- **Lineage Tracking**: Column-level and model-level dependency graphs
- **Semantic Queries**: Query dbt semantic layer for metrics and dimensions
- **Job Execution**: Run dbt commands (`run`, `test`, `build`) via CLI or Cloud API

Sources: [README.md:517-522]()

### Flowcore Platform

The `mcp-flowcore-platform` server enables interaction with Flowcore's event-driven data architecture through natural language.

**Flowcore Data Core Architecture**

```mermaid
graph LR
    subgraph "MCP Interface"
        MCPServer["mcp-flowcore-platform<br/>TypeScript"]
    end
    
    subgraph "Flowcore Platform"
        DataCore["Data Cores"]
        EventStream["Event Streams"]
        Transformers["Transformers"]
        Analytics["Analytics Engine"]
    end
    
    subgraph "Data Sources"
        Private["Private Data"]
        Public["Public Data Cores"]
    end
    
    subgraph "Operations"
        Ingest["Data Ingestion"]
        CrossRef["Cross-Reference"]
        Analysis["Analysis"]
    end
    
    MCPServer -->|NL commands| DataCore
    MCPServer -->|Stream events| EventStream
    MCPServer -->|Transform data| Transformers
    MCPServer -->|Query| Analytics
    
    Private --> DataCore
    Public --> DataCore
    
    DataCore --> Ingest
    DataCore --> CrossRef
    DataCore --> Analysis
```

**Flowcore Operations:**
- Perform actions on data cores
- Ingest data from multiple sources
- Cross-reference data across cores
- Analyze patterns and relationships
- Access both private and public data cores

Sources: [README.md:518]()

### Keboola Connection

The `keboola-mcp-server` provides access to Keboola's data integration platform, focusing on storage API operations.

**Available Tools:**
- `list_buckets`: Enumerate storage buckets
- `list_tables`: List tables within buckets
- `get_table_data`: Retrieve table contents
- `access_storage_api`: Direct Storage API access

Sources: [README.md:521]()

## Analytics and Business Intelligence Platforms

### Databricks Integration

Multiple MCP servers enable Databricks interaction with different capabilities:

**Databricks MCP Server Comparison**

| Server | Primary Focus | Key Features | API Used |
|--------|---------------|--------------|----------|
| `mcp-databricks-server` | SQL execution and job management | Run queries, list jobs, get status | Databricks REST API |
| `databricks-genie-MCP` | Natural language queries | Ask questions, conversational agents | Genie API |

**Databricks Query Flow**

```mermaid
sequenceDiagram
    participant AI as AI Model
    participant MCP as MCP Server
    participant GeniAPI as Genie API
    participant DBAPI as Databricks API
    participant Warehouse as SQL Warehouse
    
    AI->>MCP: Natural language query
    
    alt Genie-based interaction
        MCP->>GeniAPI: Convert NL to SQL
        GeniAPI->>GeniAPI: Parse intent
        GeniAPI->>Warehouse: Execute query
        Warehouse->>GeniAPI: Results
        GeniAPI->>MCP: Structured response
    else Direct API interaction
        MCP->>DBAPI: SQL query
        DBAPI->>Warehouse: Execute
        Warehouse->>DBAPI: Results
        DBAPI->>MCP: Response
    end
    
    MCP->>AI: Formatted results
```

Sources: [README.md:519-523]()

### Qlik Cloud Integration

The `qlik-mcp` server enables querying Qlik applications and visualizations.

**Qlik MCP Capabilities:**
- Query Qlik applications
- Access sheet definitions
- Extract visualization data
- Comprehensive authentication (OAuth, API keys)
- Rate limiting support

Sources: [README.md:520]()

### Multi-Platform Data Querying

The `alkemi-mcp` server provides unified natural language querying across multiple data warehouses.

**Alkemi Architecture**

```mermaid
graph TB
    subgraph "AI Interface"
        NLQuery["Natural Language Query"]
    end
    
    subgraph "Alkemi MCP Server"
        Parser["Query Parser"]
        Router["Platform Router"]
        Translator["SQL Translator"]
    end
    
    subgraph "Data Warehouses"
        Snowflake["Snowflake<br/>Data Products"]
        BigQuery["Google BigQuery<br/>Data Products"]
        Databricks["Databricks<br/>Data Products"]
    end
    
    NLQuery --> Parser
    Parser --> Router
    Router --> Translator
    
    Translator -->|Snowflake SQL| Snowflake
    Translator -->|BigQuery SQL| BigQuery
    Translator -->|Databricks SQL| Databricks
    
    Snowflake --> Results["Unified Results"]
    BigQuery --> Results
    Databricks --> Results
```

Sources: [README.md:524]()

## Stream Processing

### Kafka Schema Registry

The `kafka-schema-reg-mcp` server provides comprehensive Kafka Schema Registry management with 48 tools.

**Kafka Schema Registry Operations**

```mermaid
graph TB
    subgraph "MCP Tools - 48 Available"
        SchemaOps["Schema Operations"]
        RegistryOps["Registry Management"]
        Migration["Schema Migration"]
        Validation["Schema Validation"]
    end
    
    subgraph "Schema Registry Layer"
        MultiReg["Multi-Registry<br/>Management"]
        Versions["Version Control"]
        Compatibility["Compatibility<br/>Checks"]
    end
    
    subgraph "Kafka Ecosystem"
        Producers["Kafka Producers"]
        Topics["Kafka Topics"]
        Consumers["Kafka Consumers"]
    end
    
    SchemaOps --> MultiReg
    RegistryOps --> MultiReg
    Migration --> Versions
    Validation --> Compatibility
    
    MultiReg --> Producers
    MultiReg --> Consumers
    Versions --> Topics
    Compatibility --> Topics
```

**Enterprise Features:**
- Multi-registry management
- Schema migration capabilities
- Version control and compatibility checking
- Cross-platform support (macOS, Windows, Linux)
- Both cloud and local deployment

Sources: [README.md:516]()

## Business Systems Integration

### Method CRM

The `method-crm-mcp` server provides production-ready CRM integration with comprehensive tooling.

**Method CRM MCP Tools (20 available)**

```mermaid
graph LR
    subgraph "API Integration Layer"
        MCPServer["method-crm-mcp<br/>Python<br/>20 Tools"]
    end
    
    subgraph "Method CRM Resources"
        Tables["Tables API"]
        Files["Files API"]
        Users["Users API"]
        Events["Events API"]
        APIKeys["API Key Mgmt"]
    end
    
    subgraph "Production Features"
        RateLimit["Rate Limiting"]
        Retry["Retry Logic"]
        Transport["Dual Transport<br/>stdio/HTTP"]
    end
    
    MCPServer --> Tables
    MCPServer --> Files
    MCPServer --> Users
    MCPServer --> Events
    MCPServer --> APIKeys
    
    MCPServer --> RateLimit
    MCPServer --> Retry
    MCPServer --> Transport
```

**Key Features:**
- 20 comprehensive tools for CRM operations
- Table management and data access
- File handling and storage
- User and event management
- API key administration
- Built-in rate limiting
- Automatic retry logic
- Dual transport support (stdio and HTTP)

Sources: [README.md:525]()

### Point-of-Sale Systems

The `caisse-enregistreuse-mcp-server` enables automation and monitoring of business operations including sales recording and POS software.

Sources: [README.md:526]()

## Common Integration Patterns

### Authentication Methods

Data platform servers implement various authentication strategies:

| Authentication Type | Servers Using It | Implementation |
|-------------------|------------------|----------------|
| **API Keys** | Databricks, Qlik, Method CRM, Kafka Schema Registry | Environment variables or config files |
| **OAuth 2.0** | Qlik, Method CRM | Token-based with refresh |
| **CLI Authentication** | dbt Core | Local credential management |
| **Cloud Authentication** | dbt Cloud, Databricks | Platform-specific tokens |

### Transport Mechanisms

```mermaid
graph TB
    subgraph "Transport Options"
        STDIO["stdio<br/>(Local Process)"]
        HTTP["HTTP/SSE<br/>(Remote Access)"]
    end
    
    subgraph "Server Support"
        Both["Dual Support<br/>dbt, Method CRM,<br/>Flowcore"]
        CloudOnly["Cloud Only<br/>Databricks,<br/>Qlik, Alkemi"]
        LocalPrimary["Local Primary<br/>dbt-docs,<br/>Keboola"]
    end
    
    STDIO --> Both
    STDIO --> LocalPrimary
    HTTP --> Both
    HTTP --> CloudOnly
```

Sources: [README.md:516-527]()

### Query Patterns

Data platform servers support three primary query patterns:

**1. SQL-Based Querying**
- Direct SQL execution (Databricks, Snowflake, BigQuery via Alkemi)
- SQL generation from natural language (Genie API)
- dbt model compilation and execution

**2. API-Based Access**
- REST API calls (Method CRM, Kafka Schema Registry)
- GraphQL queries (where supported)
- Platform-specific SDKs (dbt CLI, Databricks SDK)

**3. Metadata Discovery**
- Schema inspection (Kafka Schema Registry)
- Lineage tracking (dbt lineage graphs)
- Catalog exploration (dbt manifest parsing)

Sources: [README.md:516-527]()

## Implementation Technologies

### Programming Languages

```mermaid
graph LR
    subgraph "Python Implementations"
        PythonServers["dbt-mcp<br/>mcp-databricks-server<br/>databricks-genie-MCP<br/>keboola-mcp-server<br/>dbt-docs-mcp<br/>method-crm-mcp<br/>kafka-schema-reg-mcp"]
    end
    
    subgraph "TypeScript/JavaScript"
        TSServers["mcp-flowcore-platform<br/>qlik-mcp<br/>alkemi-mcp"]
    end
    
    subgraph "Characteristics"
        PythonChar["Data science ecosystem<br/>CLI integration<br/>ML/AI libraries"]
        TSChar["Web APIs<br/>Async operations<br/>Node.js runtime"]
    end
    
    PythonServers --> PythonChar
    TSServers --> TSChar
```

### Deployment Scopes

**Cloud Deployments (☁️):**
- Primary: Databricks, Qlik, Alkemi, Genie API
- Reason: Managed services, no local installation required
- Authentication: API keys, OAuth tokens

**Local Deployments (🏠):**
- Primary: dbt Core, dbt-docs, Keboola
- Reason: Access to local project files and CLI tools
- Authentication: Local credentials, config files

**Dual Support:**
- Method CRM: stdio for local, HTTP for remote
- Flowcore: Flexible deployment based on data core location
- Kafka Schema Registry: Multi-registry including local instances

Sources: [README.md:516-527]()

## Security Considerations

### Access Control Patterns

Data platform servers implement multiple security layers:

**1. Connection Security**
- Encrypted API communications (HTTPS/TLS)
- Token-based authentication
- API key rotation support

**2. Data Access Control**
- Read-only modes (where applicable)
- Role-based access control (RBAC) integration
- Workspace/project isolation

**3. Rate Limiting**
- Built-in rate limiting (Method CRM, Qlik)
- Retry logic with exponential backoff
- Request throttling

### Configuration Security

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>API_KEY, DB_TOKEN"]
        ConfigFiles["Config Files<br/>dbt_project.yml,<br/>credentials.json"]
        KeyMgmt["Key Management<br/>Method CRM API keys"]
    end
    
    subgraph "Security Practices"
        NoHardcode["No hardcoded credentials"]
        Rotation["Key rotation support"]
        Encryption["Encrypted storage"]
    end
    
    EnvVars --> NoHardcode
    ConfigFiles --> NoHardcode
    KeyMgmt --> Rotation
    ConfigFiles --> Encryption
```

Sources: [README.md:516-527]()

## Use Cases and Workflows

### ETL Pipeline Management

**Typical dbt Workflow via MCP:**

```mermaid
sequenceDiagram
    participant AI as AI Model
    participant MCP as dbt-mcp
    participant DBT as dbt Core
    participant DW as Data Warehouse
    
    AI->>MCP: "Show me project models"
    MCP->>DBT: Parse manifest.json
    DBT->>MCP: Model metadata
    MCP->>AI: Model list + descriptions
    
    AI->>MCP: "Run model customer_summary"
    MCP->>DBT: dbt run --select customer_summary
    DBT->>DW: Execute transformed SQL
    DW->>DBT: Success
    DBT->>MCP: Run results
    MCP->>AI: "Model executed successfully"
    
    AI->>MCP: "Show lineage for customer_summary"
    MCP->>DBT: Parse lineage graph
    DBT->>MCP: Upstream/downstream models
    MCP->>AI: Dependency tree
```

### Natural Language Analytics

**Databricks Genie Interaction Pattern:**

```mermaid
sequenceDiagram
    participant User as User via AI
    participant MCP as MCP Server
    participant Genie as Genie API
    participant Agent as Conversational Agent
    participant SQL as SQL Warehouse
    
    User->>MCP: "What were sales last quarter?"
    MCP->>Genie: Natural language query
    Genie->>Agent: Activate agent
    Agent->>Agent: Parse intent
    Agent->>SQL: Generate + execute SQL
    SQL->>Agent: Query results
    Agent->>Genie: Structured response
    Genie->>MCP: Results + explanation
    MCP->>User: "Q4 sales: $2.3M (+12% YoY)"
```

### Multi-Platform Data Integration

**Alkemi Cross-Platform Query:**

```mermaid
sequenceDiagram
    participant AI as AI Model
    participant Alkemi as alkemi-mcp
    participant Router as Platform Router
    participant SF as Snowflake
    participant BQ as BigQuery
    participant DB as Databricks
    
    AI->>Alkemi: "Compare user growth across warehouses"
    Alkemi->>Router: Route to all platforms
    
    par Parallel Queries
        Router->>SF: Query Snowflake product
        Router->>BQ: Query BigQuery product
        Router->>DB: Query Databricks product
    end
    
    SF-->>Router: Snowflake results
    BQ-->>Router: BigQuery results
    DB-->>Router: Databricks results
    
    Router->>Alkemi: Aggregated results
    Alkemi->>AI: Unified analysis
```

Sources: [README.md:516-527]()

## Extension and Customization

### Adding New Platform Support

Data platform servers follow consistent patterns that can be extended:

**Required Components:**
1. **Authentication handler**: API key or OAuth integration
2. **Query translator**: Convert requests to platform-specific format
3. **Response normalizer**: Standardize results for MCP protocol
4. **Error handler**: Platform-specific error mapping

**Example Server Structure:**
```
platform-mcp-server/
├── authentication/
│   ├── api_key_auth.py
│   └── oauth_handler.py
├── operations/
│   ├── query_executor.py
│   ├── metadata_fetcher.py
│   └── job_manager.py
├── transformers/
│   ├── request_builder.py
│   └── response_parser.py
└── mcp_server.py
```

### Tool Development Patterns

Common tool patterns across data platform servers:

| Tool Category | Examples | Purpose |
|---------------|----------|---------|
| **Discovery** | `list_tables`, `get_schema`, `list_buckets` | Explore available resources |
| **Execution** | `run_query`, `execute_job`, `run_dbt_model` | Execute operations |
| **Monitoring** | `get_job_status`, `check_health`, `get_metrics` | Track execution state |
| **Management** | `create_table`, `update_schema`, `migrate_version` | Modify platform state |

Sources: [README.md:516-527]()

---

