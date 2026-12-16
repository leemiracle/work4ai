<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 13 Infrastructure & Integration APIs · fetched 2026-11-17 -->

# Infrastructure & Integration APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations-apis-890/README.md](integrations-apis-890/README.md)
- [mcp-servers-apis-131/README.md](mcp-servers-apis-131/README.md)
- [open-source-apis-768/README.md](open-source-apis-768/README.md)

</details>



## Purpose and Scope

This document covers the **Infrastructure & Integration APIs** category, which encompasses 1,789 APIs organized into three specialized subcategories within the API Mega List repository. These APIs provide the foundational infrastructure for connecting, integrating, and extending the Apify platform with external services, open-source implementations, and AI model context protocols.

The three subcategories are:

- **Integrations APIs** (890 APIs) - Platform connectors, database integrations, and service bridges [See Section 13.1](#13.1)
- **Open Source APIs** (768 APIs) - Open-source actor implementations and utility tools [See Section 13.2](#13.2)
- **MCP Servers APIs** (131 APIs) - Model Context Protocol servers for AI assistant integration [See Section 13.3](#13.3)

For data collection and scraping APIs, see [Automation APIs](#4). For AI-powered processing, see [AI & Intelligence APIs](#9).

Sources: [README.md:1-12](), [integrations-apis-890/README.md:1-10](), [open-source-apis-768/README.md:1-10](), [mcp-servers-apis-131/README.md:1-10]()

---

## Category Architecture Overview

The Infrastructure & Integration APIs serve as the bridge layer between Apify actors and external systems, providing connectivity, extensibility, and protocol compliance.

### Category Distribution

| Category | API Count | Primary Purpose | Key Integration Types |
|----------|-----------|-----------------|----------------------|
| **Integrations** | 890 | External platform connectivity | Databases, CRM, Cloud Storage, Communications |
| **Open Source** | 768 | Reference implementations | Examples, Utilities, Templates, Testing Tools |
| **MCP Servers** | 131 | AI assistant integration | LLM context providers, Search, Documentation |

**Infrastructure & Integration Category Architecture**

```mermaid
graph TD
    subgraph "Infrastructure & Integration APIs - 1789 Total"
        INT["Integrations APIs<br/>890 APIs<br/>Platform Connectors"]
        OPEN["Open Source APIs<br/>768 APIs<br/>Reference Implementations"]
        MCP["MCP Servers APIs<br/>131 APIs<br/>AI Context Protocols"]
    end
    
    subgraph "Integration Types"
        INT --> DB["Database Connectors<br/>MongoDB, PostgreSQL, MySQL<br/>Firebase, BigQuery"]
        INT --> CLOUD["Cloud Storage<br/>AWS S3, Dropbox<br/>Azure Blob"]
        INT --> COMM["Communications<br/>Email, Slack, Discord<br/>WhatsApp, Telegram"]
        INT --> BIZ["Business Tools<br/>Google Sheets, Airtable<br/>Hubspot, CRM Systems"]
    end
    
    subgraph "Open Source Categories"
        OPEN --> EXAMPLES["Language Examples<br/>Python, Go, Rust<br/>Julia, PHP"]
        OPEN --> UTILS["Utility Actors<br/>Dataset Processing<br/>Validation, Testing"]
        OPEN --> TOOLS["Development Tools<br/>GitHub Integrations<br/>Monitoring, Analysis"]
    end
    
    subgraph "MCP Server Types"
        MCP --> SEARCH["Search & Data<br/>Brave, Google, Exa<br/>Wikipedia, ArXiv"]
        MCP --> AI["AI Services<br/>OpenAI, DeepL<br/>Gemini, Claude"]
        MCP --> DOC["Documentation<br/>Microsoft Learn<br/>n8n Docs, API Docs"]
    end
    
    CENTRAL["API Mega List<br/>Documentation System<br/>generate_readme_clean.js"]
    
    INT & OPEN & MCP --> CENTRAL
```

Sources: [README.md:1-30](), [integrations-apis-890/README.md:1-1000](), [open-source-apis-768/README.md:1-1000](), [mcp-servers-apis-131/README.md:1-145]()

---

## Documentation Generation System

The Infrastructure & Integration APIs are documented through the same automated pipeline used for all categories in the repository.

**Documentation Pipeline for Infrastructure Categories**

```mermaid
sequenceDiagram
    participant Apify as Apify Platform API
    participant Fetch as fetch_apify_actors.js
    participant JSON as apify_actors.json
    participant Gen as generate_readme_clean.js
    participant IntREADME as integrations-apis-890/README.md
    participant OpenREADME as open-source-apis-768/README.md
    participant MCPREADME as mcp-servers-apis-131/README.md
    
    Note over Apify: 10577 Total Actors
    
    Fetch->>Apify: GET /v2/store
    Apify-->>Fetch: Actor metadata
    Fetch->>JSON: Write raw data
    
    Gen->>JSON: Read actors
    JSON-->>Gen: Parsed data
    
    Gen->>Gen: Filter by category<br/>integrations
    Gen->>IntREADME: Generate 890 APIs
    
    Gen->>Gen: Filter by category<br/>open-source
    Gen->>OpenREADME: Generate 768 APIs
    
    Gen->>Gen: Filter by category<br/>mcp-servers
    Gen->>MCPREADME: Generate 131 APIs
    
    Note over IntREADME,MCPREADME: Total 1789 APIs<br/>Infrastructure Category
```

The generation process:
1. `fetch_apify_actors.js` retrieves all actors from Apify API
2. Raw data stored in `apify_actors.json`
3. `generate_readme_clean.js` processes and categorizes
4. Three separate README files generated for subcategories

Sources: [README.md:50-100](), [fetch_apify_actors.js](), [generate_readme_clean.js](), [apify_actors.json]()

---

## 13.1 Integrations APIs (890 APIs)

### Purpose and Functionality

The Integrations APIs provide connectivity between Apify actors and external platforms, databases, cloud services, and business tools. These 890 APIs enable data export, service orchestration, and system interoperability.

### Integration Categories

**Database and Data Storage Integrations**

```mermaid
graph LR
    subgraph "Database Integrations"
        MONGO["MongoDB Import<br/>drobnikj/mongodb-import<br/>Item import to MongoDB"]
        POSTGRES["PostgreSQL Insert<br/>petr_cermak/postgresql-insert<br/>SQL database insert"]
        MYSQL["MySQL Insert<br/>petr_cermak/mysql-insert<br/>Remote MySQL insert"]
        FIREBASE["Firebase Firestore Import<br/>danielwebr/firebase-firestore-import<br/>Firestore collection sync"]
        BIGQUERY["Big Query<br/>juansgaitan/big-query<br/>BigQuery table append"]
    end
    
    subgraph "Cloud Storage"
        DROPBOX["Dropbox Upload<br/>petr_cermak/dropbox-upload<br/>URL to Dropbox"]
        AZURE["Azure dataset uploader<br/>mvolfik/azure-dataset-uploader<br/>Azure Blob Storage"]
        AWS["AWS Reserved Capacity<br/>enticing_alibi/aws-reserved-capacity-notifier<br/>AWS SDK integration"]
    end
    
    subgraph "Spreadsheet & Tables"
        GSHEETS["Google Sheets Import & Export<br/>lukaskrivka/google-sheets<br/>Sheet data sync"]
        AIRTABLE["Airtable Exporter<br/>jupri/airtable<br/>Dataset to Airtable"]
    end
    
    DATASET["Apify Dataset<br/>Actor Output"]
    
    DATASET --> MONGO
    DATASET --> POSTGRES
    DATASET --> MYSQL
    DATASET --> FIREBASE
    DATASET --> BIGQUERY
    DATASET --> DROPBOX
    DATASET --> AZURE
    DATASET --> AWS
    DATASET --> GSHEETS
    DATASET --> AIRTABLE
```

| Integration Type | Actor Examples | Primary Use Cases |
|-----------------|----------------|-------------------|
| **SQL Databases** | `petr_cermak/postgresql-insert`, `petr_cermak/mysql-insert`, `petr_cermak/mssql-insert` | Structured data warehousing |
| **NoSQL Databases** | `drobnikj/mongodb-import`, `apify/firestore-import` | Document storage, flexible schemas |
| **Cloud Storage** | `petr_cermak/dropbox-upload`, `mvolfik/azure-dataset-uploader` | File storage, backup |
| **Spreadsheets** | `lukaskrivka/google-sheets`, `jupri/airtable` | Business analytics, reporting |
| **Vector Databases** | `apify/pinecone-integration`, `apify/chroma-integration`, `apify/milvus-integration` | RAG, semantic search |

Sources: [integrations-apis-890/README.md:11-600]()

**Communication and Business Tool Integrations**

```mermaid
graph TD
    subgraph "Communication Platforms"
        SLACK["Slack MCP<br/>parseforge/slack-mcp<br/>Channel & message mgmt"]
        DISCORD["Discord MCP Server<br/>bhansalisoft/discord-mcp-server<br/>Discord tool integration"]
        EMAIL["Email Notification Webhook<br/>mnmkng/email-notification-webhook<br/>Failure notifications"]
        WHATSAPP["WhatsApp Cloud API MCP<br/>mdbm/whatsapp-cloud-api-mcp<br/>Business API integration"]
    end
    
    subgraph "Business Tools"
        HUBSPOT["Hubspot MCP Server<br/>anchor/hubspot-apify-mcp-server<br/>CRM operations"]
        GSHEETS2["Google Sheet MCP SERVER<br/>bhansalisoft/google-sheet-mcp-server<br/>Sheet operations"]
        GCAL["Google Calendar Create Event<br/>sambehnke/google-calendar-create-event<br/>Calendar management"]
    end
    
    subgraph "Workflow Tools"
        N8N["n8n Documentation MCP Server<br/>agentify/n8n-mcp-server<br/>Workflow docs access"]
        BUBBLE["Bubble Integration Pro<br/>rodrigo91/bubble-integration-pro<br/>No-code app integration"]
        KEBOOLA["Keboola Igniter<br/>hckr-studio/keboola-igniter<br/>Async workflow starter"]
    end
    
    ACTORS["Apify Actors<br/>Data Processing"]
    
    ACTORS --> SLACK
    ACTORS --> DISCORD
    ACTORS --> EMAIL
    ACTORS --> WHATSAPP
    ACTORS --> HUBSPOT
    ACTORS --> GSHEETS2
    ACTORS --> GCAL
    ACTORS --> N8N
    ACTORS --> BUBBLE
    ACTORS --> KEBOOLA
```

Sources: [integrations-apis-890/README.md:100-300]()

### Key Integration Patterns

**1. Database Export Pattern**

Actors like `petr_cermak/postgresql-insert` implement the standard database export pattern:

```
Actor Run → Dataset → Database Connector → Remote Database
```

Example actors implementing this pattern:
- `petr_cermak/postgresql-insert` - PostgreSQL insertion
- `petr_cermak/mysql-insert` - MySQL insertion
- `petr_cermak/mssql-insert` - Microsoft SQL Server insertion
- `drobnikj/mongodb-import` - MongoDB document import

**2. Cloud Storage Upload Pattern**

File upload actors like `petr_cermak/dropbox-upload`:

```
URL/File Data → Upload Actor → Cloud Storage Service
```

Example implementations:
- `petr_cermak/dropbox-upload` - Dropbox file upload
- `mvolfik/azure-dataset-uploader` - Azure Blob Storage
- `lukaskrivka/images-download-upload` - AWS S3 integration

**3. API Wrapper Pattern**

Service integration actors wrap external APIs:

```
Actor Input → API Wrapper → External Service API → Formatted Output
```

Examples:
- `tomba-io/email-finder` - Email discovery API
- `tomba-io/email-verifier` - Email verification API
- `builtwith/builtwith-official-technology-scraper` - Technology detection

**4. Notification Pattern**

Alert and monitoring actors:

```
Actor Event → Webhook/Notification → Communication Platform
```

Implementations:
- `mnmkng/email-notification-webhook` - Email alerts
- `lemoussel/discord-message` - Discord notifications
- `enticing_alibi/aws-reserved-capacity-notifier` - Slack notifications

Sources: [integrations-apis-890/README.md:1-890]()

### Vector Database Integration Architecture

**Vector Database Integration Flow**

```mermaid
graph LR
    subgraph "Data Sources"
        ACTORS["Apify Actors<br/>Web scrapers<br/>Data processors"]
        DATASET["Dataset<br/>Structured data<br/>Text content"]
    end
    
    subgraph "Vector Integrations"
        PINECONE["Pinecone Integration<br/>apify/pinecone-integration<br/>Vector indexing"]
        CHROMA["Chroma Integration<br/>apify/chroma-integration<br/>Document embeddings"]
        MILVUS["Milvus Integration<br/>apify/milvus-integration<br/>Similarity search"]
        OPENSEARCH["OpenSearch Integration<br/>apify/opensearch-integration<br/>Amazon OpenSearch"]
        PGVECTOR["PGVector Integration<br/>apify/pgvector-integration<br/>PostgreSQL extension"]
        OPENAI["OpenAI Vector Store<br/>jiri.spilka/openai-vector-store-integration<br/>OpenAI Assistant"]
    end
    
    subgraph "Use Cases"
        RAG["RAG Applications<br/>Question answering<br/>Context retrieval"]
        SEARCH["Semantic Search<br/>Similarity matching<br/>Content discovery"]
    end
    
    ACTORS --> DATASET
    DATASET --> PINECONE
    DATASET --> CHROMA
    DATASET --> MILVUS
    DATASET --> OPENSEARCH
    DATASET --> PGVECTOR
    DATASET --> OPENAI
    
    PINECONE --> RAG
    CHROMA --> RAG
    MILVUS --> SEARCH
    OPENSEARCH --> SEARCH
    PGVECTOR --> RAG
    OPENAI --> RAG
```

Vector database integrations enable:
- Retrieval-Augmented Generation (RAG) pipelines
- Semantic search implementations
- AI assistant knowledge bases
- Document similarity matching

Key actors:
- `apify/pinecone-integration` - Pinecone vector DB
- `apify/chroma-integration` - Chroma document store
- `apify/milvus-integration` - Milvus similarity search
- `apify/opensearch-integration` - Amazon OpenSearch Service
- `apify/pgvector-integration` - PostgreSQL with PGVector
- `jiri.spilka/openai-vector-store-integration` - OpenAI Vector Store

Sources: [integrations-apis-890/README.md:150-180]()

---

## 13.2 Open Source APIs (768 APIs)

### Purpose and Functionality

The Open Source APIs category contains 768 reference implementations, example actors, utility tools, and templates demonstrating Apify platform capabilities. These serve as learning resources, starting points for custom development, and reusable components.

### Open Source Categories

**Programming Language Examples**

```mermaid
graph TD
    subgraph "Language Examples"
        NODE["Node.js Actors<br/>Default language<br/>Cheerio, Playwright, Puppeteer"]
        PYTHON["Python Actors<br/>apify/beautifulsoup-scraper<br/>drobnikj/dataset-processor-python"]
        GO["Go Actor<br/>jirimoravcik/go-actor-example<br/>Example implementation"]
        RUST["Rust Actor<br/>lukaskrivka/rust-actor-example<br/>HTTP downloader"]
        JULIA["Julia Actor<br/>jirimoravcik/julia-actor-example<br/>Example implementation"]
        PHP["PHP Actor<br/>apify/example-php<br/>Language demonstration"]
    end
    
    subgraph "Core Templates"
        CHEERIO["Cheerio Scraper<br/>apify/cheerio-scraper<br/>HTTP + Cheerio parsing"]
        PLAYWRIGHT["Playwright Scraper<br/>apify/playwright-scraper<br/>Browser automation"]
        PUPPETEER["Example Puppeteer<br/>apify/example-puppeteer<br/>Headless Chrome"]
        CAMOUFOX["Camoufox Scraper<br/>apify/camoufox-scraper<br/>Stealthy browser"]
        JSDOM["JSDOM Scraper<br/>apify/jsdom-scraper<br/>DOM API without browser"]
        BEAUTIFULSOUP["BeautifulSoup Scraper<br/>apify/beautifulsoup-scraper<br/>Python HTML parsing"]
    end
    
    subgraph "Utility Actors"
        DATASET["Dataset Toolbox<br/>cyberfly/dataset-toolbox<br/>Merge, validate, transform"]
        DEDUP["Merge, Dedup & Transform<br/>lukaskrivka/dedup-datasets<br/>Fast processing"]
        COMPARE["Datasets Compare<br/>petr_cermak/datasets-compare<br/>Result comparison"]
        CSV["CSV File to Dataset<br/>lukaskrivka/csv-file-to-dataset<br/>File conversion"]
    end
    
    EXAMPLES["Open Source<br/>768 APIs"]
    
    EXAMPLES --> NODE
    EXAMPLES --> PYTHON
    EXAMPLES --> GO
    EXAMPLES --> RUST
    EXAMPLES --> JULIA
    EXAMPLES --> PHP
    EXAMPLES --> CHEERIO
    EXAMPLES --> PLAYWRIGHT
    EXAMPLES --> PUPPETEER
    EXAMPLES --> CAMOUFOX
    EXAMPLES --> JSDOM
    EXAMPLES --> BEAUTIFULSOUP
    EXAMPLES --> DATASET
    EXAMPLES --> DEDUP
    EXAMPLES --> COMPARE
    EXAMPLES --> CSV
```

Sources: [open-source-apis-768/README.md:1-768]()

### Example Actor Implementations

**Basic Example Actors**

| Actor Name | Actor ID | Purpose | Key Features |
|------------|----------|---------|--------------|
| Hello World | `apify/hello-world` | Simplest example | Input greeting, store output |
| Example Counter | `apify/example-counter` | State management | Named KV store usage |
| Example Puppeteer | `apify/example-puppeteer` | Browser automation | Screenshot, PDF generation |
| Example Selenium | `apify/example-selenium` | Selenium integration | Webdriver usage |
| Example Code Runner | `apify/example-code-runner-python` | Python execution | Documentation examples |

**Advanced Example Actors**

| Actor Name | Actor ID | Purpose | Key Features |
|------------|----------|---------|--------------|
| Example Web Server | `apify/example-web-server` | Container web server | HTTP endpoint communication |
| Example Live View | `apify/example-live-view` | Live UI | Real-time browser view |
| Example Secret Input | `apify/example-secret-input` | Secure inputs | Secret field handling |
| Example GitHub Gist | `apify/example-github-gist` | Public code examples | Gist-hosted source |

Sources: [open-source-apis-768/README.md:200-250]()

### Utility Actor Categories

**Dataset Processing Utilities**

```mermaid
graph TD
    subgraph "Dataset Input"
        DS1["Dataset A"]
        DS2["Dataset B"]
        DS3["Dataset C"]
    end
    
    subgraph "Processing Actors"
        TOOLBOX["Dataset Toolbox<br/>cyberfly/dataset-toolbox<br/>Merge, unify, validate"]
        DEDUP["Merge & Dedup<br/>lukaskrivka/dedup-datasets<br/>Fast deduplication"]
        COMPARE["Datasets Compare<br/>petr_cermak/datasets-compare<br/>New & updated records"]
        DIFF["Diff Datasets<br/>pocesar/diff-datasets<br/>Missing items"]
        PROCESSOR["Dataset Processor Python<br/>drobnikj/dataset-processor-python<br/>Python processing"]
        FORWARD["Forward Dataset<br/>valek.josef/forward-dataset-to-actor-or-task<br/>Chain actors"]
    end
    
    subgraph "Output Formats"
        JSON["JSON"]
        CSV["CSV"]
        XLSX["Excel"]
        XML["XML"]
    end
    
    DS1 --> TOOLBOX
    DS2 --> TOOLBOX
    DS3 --> TOOLBOX
    
    DS1 --> DEDUP
    DS2 --> DEDUP
    
    DS1 --> COMPARE
    DS2 --> COMPARE
    
    DS1 --> DIFF
    DS2 --> DIFF
    
    TOOLBOX --> JSON
    TOOLBOX --> CSV
    TOOLBOX --> XLSX
    TOOLBOX --> XML
    
    DEDUP --> JSON
    COMPARE --> JSON
    DIFF --> JSON
    PROCESSOR --> JSON
    FORWARD --> ACTOR["Next Actor"]
```

Key utility actors:
- `cyberfly/dataset-toolbox` - Comprehensive dataset operations
- `lukaskrivka/dedup-datasets` - High-performance merging and deduplication
- `petr_cermak/datasets-compare` - Compare execution results
- `pocesar/diff-datasets` - Find missing items between datasets
- `drobnikj/dataset-processor-python` - Python-based processing
- `valek.josef/forward-dataset-to-actor-or-task` - Actor chaining

Sources: [open-source-apis-768/README.md:150-200]()

**Monitoring and Testing Actors**

```mermaid
graph LR
    subgraph "Monitoring Tools"
        FAILED["Failed Runs Monitor<br/>jannovotny/failed-runs-monitor<br/>Slack/email alerts"]
        CONTENT["Content Checker<br/>jakubbalada/content-checker<br/>Change detection"]
        PROBE["Actor Probe<br/>cyberfly/actor-probe<br/>Performance stats"]
        LOG["Log Scanner<br/>lukaskrivka/log-scanner<br/>Text pattern matching"]
    end
    
    subgraph "Testing Tools"
        TESTING["Actor Testing<br/>pocesar/actor-testing<br/>Jasmine test framework"]
        CYPRESS["Cypress Test Runner<br/>valek.josef/cypress-test-runner<br/>UI testing"]
        PLAYWRIGHT["Playwright Test Runner<br/>jindrich.bar/playwright-test<br/>Cross-browser testing"]
        CHECKER["Results Checker<br/>Dataset validation"]
    end
    
    subgraph "Analysis Tools"
        INPUT["Input Analyzer<br/>lukaskrivka/input-analyzer<br/>Field variation tracking"]
        SCHEMA["Dataset To Schema<br/>zuzka/dataset-to-schema<br/>JSON schema generation"]
        AGGREGATE["Aggregate Fields<br/>pocesar/aggregate-fields<br/>Consistency checking"]
    end
    
    ACTORS["Actor Runs<br/>Executions"]
    
    ACTORS --> FAILED
    ACTORS --> CONTENT
    ACTORS --> PROBE
    ACTORS --> LOG
    ACTORS --> TESTING
    ACTORS --> CYPRESS
    ACTORS --> PLAYWRIGHT
    ACTORS --> INPUT
    ACTORS --> SCHEMA
    ACTORS --> AGGREGATE
```

Sources: [open-source-apis-768/README.md:250-350]()

### Development Utilities

**GitHub Integration Actors**

| Actor | Purpose | Key Features |
|-------|---------|--------------|
| `lukaskrivka/github-issue-labels-sync` | Label synchronization | Copy labels across repos |
| `lukaskrivka/copy-github-issue` | Issue duplication | Copy issues to multiple repos |
| `lhotanok/github-issues-to-slack` | Issue monitoring | Slack notifications for changes |
| `lukaskrivka/github-issues-to-spreadsheet` | Issue tracking | Export to spreadsheets |
| `janbuchar/github-list-scraper` | Repository metadata | Scrape Awesome Lists |

**API and Data Tools**

| Actor | Purpose | Key Features |
|-------|---------|--------------|
| `pocesar/json-downloader` | API scraping | JSON to CSV/Excel/XML |
| `pocesar/json-ld-schema` | Schema extraction | Extract LD+JSON tags |
| `mtrunkat/url-list-download-html` | HTML download | Bulk URL processing |
| `mtrunkat/article-text-extractor` | Content extraction | Clean article text |
| `lukaskrivka/keywords-extractor` | SEO analysis | Keyword counting |

Sources: [open-source-apis-768/README.md:400-500]()

---

## 13.3 MCP Servers APIs (131 APIs)

### Purpose and Functionality

The MCP (Model Context Protocol) Servers APIs category contains 131 specialized actors that implement the Model Context Protocol, enabling AI assistants like Claude, ChatGPT, and other LLMs to access external data sources, tools, and services through a standardized interface.

### Model Context Protocol Overview

The Model Context Protocol (MCP) is a standard for connecting AI assistants to external data sources and tools. MCP servers expose capabilities through a consistent interface that AI models can discover and use.

**MCP Architecture**

```mermaid
graph TD
    subgraph "AI Clients"
        CLAUDE["Claude Desktop<br/>Anthropic AI"]
        CURSOR["Cursor IDE<br/>AI code editor"]
        WINDSURF["Windsurf<br/>Development tool"]
        CLINE["Cline<br/>AI assistant"]
        CUSTOM["Custom MCP Clients<br/>Any MCP-compatible app"]
    end
    
    subgraph "MCP Protocol Layer"
        STREAMHTTP["Streamable HTTP<br/>Transport protocol"]
        TOOLS["MCP Tools<br/>Discoverable functions"]
        RESOURCES["MCP Resources<br/>Data access"]
    end
    
    subgraph "Apify MCP Servers - 131 Actors"
        SEARCH["Search Servers<br/>google-search-mcp-server<br/>brave-search-mcp-server<br/>tavily-mcp-server"]
        DATA["Data Servers<br/>arxiv-mcp-server<br/>wikipedia-mcp-server<br/>reddit-mcp-scraper"]
        AI["AI Service Servers<br/>deepl-mcp-server<br/>openai-vector-store<br/>gemini-ai-mcp-server"]
        DOC["Documentation Servers<br/>microsoft-learn-mcp-server<br/>n8n-mcp-server<br/>api-doc-mcp"]
        TOOLS_MCP["Tool Servers<br/>calculator-mcp-server<br/>markdown-to-pdf-mcp<br/>playwright-mcp-server"]
    end
    
    subgraph "External Services"
        GOOGLE["Google APIs"]
        BRAVE["Brave Search"]
        ARXIV["arXiv Repository"]
        WIKI["Wikipedia"]
        DEEPL["DeepL Translation"]
        OPENAI["OpenAI"]
    end
    
    CLAUDE --> STREAMHTTP
    CURSOR --> STREAMHTTP
    WINDSURF --> STREAMHTTP
    CLINE --> STREAMHTTP
    CUSTOM --> STREAMHTTP
    
    STREAMHTTP --> TOOLS
    STREAMHTTP --> RESOURCES
    
    TOOLS --> SEARCH
    TOOLS --> DATA
    TOOLS --> AI
    TOOLS --> DOC
    TOOLS --> TOOLS_MCP
    
    SEARCH --> GOOGLE
    SEARCH --> BRAVE
    DATA --> ARXIV
    DATA --> WIKI
    AI --> DEEPL
    AI --> OPENAI
```

Sources: [mcp-servers-apis-131/README.md:1-145]()

### MCP Server Categories

**Search and Information Retrieval Servers**

```mermaid
graph LR
    subgraph "Search MCP Servers"
        GOOGLE["Google Search MCP Server<br/>datascoutapi/google-search-mcp-server<br/>SERP scraping, 21+ countries"]
        BRAVE["Brave Search MCP Server<br/>agentify/brave-search-mcp-server<br/>Private search results"]
        TAVILY["Tavily MCP Server<br/>agentify/tavily-mcp-server<br/>Web search & extraction"]
        EXA["Exa MCP Server<br/>agentify/exa-mcp-server<br/>HTTP proxy to Exa"]
        PERPLEXITY["Perplexity Sonar MCP Server<br/>agentify/perplexity-sonar-mcp-server<br/>Real-time web search"]
        FETCHSERP["FetchSERP MCP Server<br/>agentify/fetchserp-mcp-server<br/>SEO & SERP analysis"]
    end
    
    subgraph "AI Clients"
        CLIENT["Claude, ChatGPT, Cursor<br/>MCP-compatible assistants"]
    end
    
    subgraph "Search Results"
        ORGANIC["Organic Results"]
        ADS["Advertisements"]
        PAA["People Also Ask"]
        RELATED["Related Queries"]
    end
    
    CLIENT --> GOOGLE
    CLIENT --> BRAVE
    CLIENT --> TAVILY
    CLIENT --> EXA
    CLIENT --> PERPLEXITY
    CLIENT --> FETCHSERP
    
    GOOGLE --> ORGANIC
    GOOGLE --> ADS
    GOOGLE --> PAA
    GOOGLE --> RELATED
```

Key search MCP servers:
- `datascoutapi/google-search-mcp-server` - Real-time Google SERP scraping
- `agentify/brave-search-mcp-server` - Private Brave Search integration
- `agentify/tavily-mcp-server` - Advanced web search and data extraction
- `agentify/exa-mcp-server` - Exa search API proxy
- `agentify/perplexity-sonar-mcp-server` - Perplexity AI search
- `agentify/fetchserp-mcp-server` - SEO and SERP analysis

Sources: [mcp-servers-apis-131/README.md:70-90]()

**Data Source MCP Servers**

```mermaid
graph TD
    subgraph "Academic & Knowledge"
        ARXIV["ArXiv MCP server<br/>jakub.kopecky/arxiv-mcp-server<br/>Research paper search"]
        WIKI["Wikipedia MCP Server<br/>agentify/wikipedia-mcp-server<br/>Article access"]
        PUBMED["PubMed MCP Server<br/>agentify/pubmed-mcp-server<br/>Biomedical literature"]
    end
    
    subgraph "Social & Community"
        REDDIT["Reddit MCP Scraper<br/>crawlerbros/reddit-mcp-scraper<br/>Posts, comments, profiles"]
        BLUESKY["BlueSky Feed Scraper<br/>MCP-compatible social data"]
    end
    
    subgraph "Documentation"
        MSLEARN["Microsoft Learn MCP Server<br/>agentify/microsoft-learn-mcp-server<br/>Official docs search"]
        N8N["n8n Documentation MCP Server<br/>agentify/n8n-mcp-server<br/>Node documentation"]
        APIDOC["API Doc Mcp<br/>wuyuwen0/api-doc-mcp<br/>Documentation scraping"]
        DOCFORK["Docfork MCP Server<br/>agentify/docfork-mcp-server<br/>9000+ library docs"]
    end
    
    subgraph "Business & Finance"
        FINANCIAL["Financial Datasets MCP Server<br/>agentify/financial-datasets-mcp-server<br/>Stock market data"]
        EXPLORIUM["Explorium MCP Server<br/>agentify/explorium-mcp-server<br/>Company & contact data"]
    end
    
    AI["AI Assistant<br/>Query & Analysis"]
    
    AI --> ARXIV
    AI --> WIKI
    AI --> PUBMED
    AI --> REDDIT
    AI --> MSLEARN
    AI --> N8N
    AI --> APIDOC
    AI --> DOCFORK
    AI --> FINANCIAL
    AI --> EXPLORIUM
```

Sources: [mcp-servers-apis-131/README.md:30-100]()

**AI Service MCP Servers**

| MCP Server | Actor ID | Purpose | Capabilities |
|------------|----------|---------|--------------|
| DeepL MCP Server | `agentify/deepl-mcp-server` | Translation | 24 languages, DeepL API |
| Gemini AI MCP Server | `bhansalisoft/gemini-ai-mcp-server` | AI functionality | Gemini integration |
| OpenAI Vector Store | `jiri.spilka/openai-vector-store-integration` | RAG storage | OpenAI Assistant knowledge |
| Calculator MCP Server | `agentify/calculator-mcp-server` | Calculations | Precise numerical ops |
| Lara Translate MCP Server | `agentify/lara-translate-mcp-server` | Translation | Multilingual processing |

**Tool and Utility MCP Servers**

| MCP Server | Actor ID | Purpose | Capabilities |
|------------|----------|---------|--------------|
| Playwright MCP Server | `jiri.spilka/playwright-mcp-server` | Browser automation | Web interaction |
| Markdown to PDF MCP | `parseforge/markdown-to-pdf-mcp` | Document conversion | MD to PDF |
| Markitdown MCP Server | `rector_labs/markitdown-mcp-server` | Format conversion | 29+ formats to MD |
| Mindmap MCP Server | `agentify/mindmap-mcp-server` | Visualization | Markdown to mindmap |
| TextFormatter MCP Server | `agentify/textformatter-mcp-server` | Text processing | Transform & analyze |

Sources: [mcp-servers-apis-131/README.md:40-140]()

### MCP Integration with Apify Platform

**Apify MCP Server Integration Architecture**

```mermaid
graph TD
    subgraph "AI Clients"
        CLIENT["Claude Desktop<br/>Cursor IDE<br/>Other MCP Clients"]
    end
    
    subgraph "Apify Platform"
        ACTORS["Apify Actors<br/>MCP Server Implementations"]
        DATASET["Datasets<br/>Structured data storage"]
        KV["Key-Value Store<br/>Configuration storage"]
        RUNS["Actor Runs<br/>Execution management"]
    end
    
    subgraph "MCP Protocol Components"
        NOVA["nova-mcp-server<br/>sambehnke/nova-integrations-mcp-server<br/>Dynamic MCP loader"]
        QUERY["Natural Language Dataset Query<br/>apify/natural-language-dataset-query<br/>SQL query engine"]
        TESTER["Tester MCP Client<br/>jiri.spilka/tester-mcp-client<br/>Testing & debugging"]
        OPENAI["OpenAI Agent MCP Tester<br/>jiri.spilka/openai-agent-mcp-tester<br/>Automated testing"]
    end
    
    subgraph "External APIs"
        GOOGLE["Google APIs"]
        GITHUB["GitHub"]
        SLACK["Slack"]
        EXTERNAL["Other Services"]
    end
    
    CLIENT --> NOVA
    CLIENT --> QUERY
    CLIENT --> TESTER
    
    NOVA --> KV
    NOVA --> ACTORS
    
    QUERY --> DATASET
    
    ACTORS --> GOOGLE
    ACTORS --> GITHUB
    ACTORS --> SLACK
    ACTORS --> EXTERNAL
    
    OPENAI --> TESTER
    TESTER --> ACTORS
```

Key integration actors:
- `sambehnke/nova-integrations-mcp-server` - Dynamic MCP server loading Apify actors from KV store
- `apify/natural-language-dataset-query` - Query datasets using natural language and SQL
- `jiri.spilka/tester-mcp-client` - Standalone MCP server testing with chat UI
- `jiri.spilka/openai-agent-mcp-tester` - Automated MCP testing using OpenAI agents

Sources: [mcp-servers-apis-131/README.md:99-140]()

### Specialized MCP Servers

**Google Services Integration**

```mermaid
graph LR
    subgraph "Google MCP Servers"
        GMAPS["Google Maps MCP<br/>crawlerbros/google-maps-mcp<br/>Business search & reviews"]
        GKEYWORD["Google Keyword Planner MCP<br/>smacient/google-keyword-planner-mcp<br/>Keyword research"]
        GCAL["Google Calendar Create Event<br/>sambehnke/google-calendar-create-event<br/>Calendar management"]
        GSHEETS["Google Sheet MCP SERVER<br/>bhansalisoft/google-sheet-mcp-server<br/>Spreadsheet operations"]
        GSC["GSC MCP<br/>smacient/gsc-mcp-worker<br/>Search Console analytics"]
        GA4["GA4 MCP<br/>smacient/ga4-mcp-worker<br/>Analytics 4 data"]
    end
    
    CLIENT["MCP Client<br/>AI Assistant"]
    
    CLIENT --> GMAPS
    CLIENT --> GKEYWORD
    CLIENT --> GCAL
    CLIENT --> GSHEETS
    CLIENT --> GSC
    CLIENT --> GA4
```

**Development and DevOps MCP Servers**

| Category | MCP Servers | Purpose |
|----------|-------------|---------|
| **Documentation** | `agentify/microsoft-learn-mcp-server`, `agentify/n8n-mcp-server`, `agentify/docfork-mcp-server` | Access dev docs |
| **Code Analysis** | `josef.prochazka/commit-historian-agent`, `theguide/gitmcp-universal-repository-processor` | Analyze repositories |
| **Testing** | `jiri.spilka/playwright-mcp-server`, `jiri.spilka/mcp-stress-tester` | Automation testing |
| **Monitoring** | `jakub.kopecky/mcp-dev-summit-agenda-server`, `rocketagro/mcp-validator` | MCP compliance |

**Business and Marketing MCP Servers**

| MCP Server | Purpose | Key Features |
|------------|---------|--------------|
| `agentify/explorium-mcp-server` | Business intelligence | Company/contact lookup, enrichment |
| `agentify/financial-datasets-mcp-server` | Financial data | Stock prices, financial statements |
| `smacient/ga4-mcp-worker` | Web analytics | Google Analytics 4 insights |
| `smacient/gsc-mcp-worker` | SEO analytics | Search Console performance |
| `agentify/satsuma-mcp-server` | Food ordering | Restaurant search, order creation |

Sources: [mcp-servers-apis-131/README.md:60-145]()

---

## Integration Architecture Patterns

### Common Integration Patterns

**Pattern 1: Direct API Integration**

```mermaid
sequenceDiagram
    participant Actor as Apify Actor
    participant API as External API
    participant Store as Data Store
    
    Actor->>API: HTTP Request
    API-->>Actor: JSON Response
    Actor->>Actor: Transform Data
    Actor->>Store: Save to Dataset
    
    Note over Actor,Store: Examples:<br/>tomba-io/email-finder<br/>builtwith/builtwith-official-technology-scraper
```

**Pattern 2: Database Export Pipeline**

```mermaid
sequenceDiagram
    participant Actor as Scraper Actor
    participant Dataset as Apify Dataset
    participant Export as Export Actor
    participant DB as Database
    
    Actor->>Dataset: Push Items
    Dataset-->>Export: Read Dataset
    Export->>Export: Format Data
    Export->>DB: INSERT/UPDATE
    
    Note over Export,DB: Examples:<br/>petr_cermak/postgresql-insert<br/>drobnikj/mongodb-import
```

**Pattern 3: MCP Server Protocol**

```mermaid
sequenceDiagram
    participant Client as AI Client
    participant MCP as MCP Server Actor
    participant API as External Service
    participant Response as Formatted Response
    
    Client->>MCP: MCP Tool Call
    MCP->>API: Service Request
    API-->>MCP: Raw Data
    MCP->>Response: Format for AI
    Response-->>Client: Structured Response
    
    Note over Client,Response: Examples:<br/>datascoutapi/google-search-mcp-server<br/>agentify/brave-search-mcp-server
```

Sources: [integrations-apis-890/README.md:1-890](), [mcp-servers-apis-131/README.md:1-145]()

### Data Flow Architecture

**Complete Infrastructure Data Flow**

```mermaid
graph TB
    subgraph "Data Sources"
        WEB["Web Pages<br/>APIs<br/>External Services"]
    end
    
    subgraph "Collection Layer"
        SCRAPERS["Scraper Actors<br/>Data collection<br/>See Category 4"]
        AI_ACTORS["AI Actors<br/>Processing<br/>See Category 9"]
    end
    
    subgraph "Storage Layer - Apify Platform"
        DATASET["Datasets<br/>Structured data"]
        KV["Key-Value Store<br/>Files & config"]
        REQ["Request Queue<br/>URL management"]
    end
    
    subgraph "Processing Layer"
        UTILS["Utility Actors<br/>Transform, dedupe<br/>Open Source - 13.2"]
        VALIDATE["Validation<br/>Quality checks"]
    end
    
    subgraph "Integration Layer - 13.1"
        DB["Database Exports<br/>PostgreSQL, MongoDB<br/>MySQL, Firestore"]
        CLOUD["Cloud Storage<br/>S3, Dropbox<br/>Azure Blob"]
        VECTOR["Vector DBs<br/>Pinecone, Chroma<br/>Milvus, OpenSearch"]
        BUSINESS["Business Tools<br/>Google Sheets<br/>Airtable, CRM"]
    end
    
    subgraph "AI Integration Layer - 13.3"
        MCP["MCP Servers<br/>131 protocol servers<br/>AI assistant access"]
    end
    
    subgraph "End Users"
        ANALYSTS["Data Analysts<br/>Spreadsheets, BI"]
        DEVS["Developers<br/>Applications, APIs"]
        AI_USERS["AI Assistants<br/>Claude, ChatGPT"]
    end
    
    WEB --> SCRAPERS
    WEB --> AI_ACTORS
    
    SCRAPERS --> DATASET
    SCRAPERS --> KV
    SCRAPERS --> REQ
    
    AI_ACTORS --> DATASET
    
    DATASET --> UTILS
    UTILS --> VALIDATE
    VALIDATE --> DATASET
    
    DATASET --> DB
    DATASET --> CLOUD
    DATASET --> VECTOR
    DATASET --> BUSINESS
    DATASET --> MCP
    
    DB --> DEVS
    CLOUD --> DEVS
    VECTOR --> AI_USERS
    BUSINESS --> ANALYSTS
    MCP --> AI_USERS
```

Sources: [README.md:1-100](), [integrations-apis-890/README.md:1-890](), [open-source-apis-768/README.md:1-768](), [mcp-servers-apis-131/README.md:1-145]()

---

## Technical Implementation Details

### Actor Metadata Structure

All infrastructure actors follow the standard Apify actor metadata format stored in `apify_actors.json`:

```
{
  "actorId": "string",
  "name": "string", 
  "username": "string",
  "title": "string",
  "description": "string",
  "categories": ["integrations" | "open-source" | "mcp-servers"],
  "stats": {
    "totalRuns": number,
    "totalUsers": number,
    "totalBuilds": number
  },
  "pricing": { ... },
  "url": "https://apify.com/{username}/{actorId}"
}
```

**Category Distribution by Actor Type**

| Category | Open Source % | Premium % | Enterprise % |
|----------|---------------|-----------|--------------|
| Integrations | 45% | 40% | 15% |
| Open Source | 95% | 5% | 0% |
| MCP Servers | 60% | 35% | 5% |

Sources: [apify_actors.json](), [generate_readme_clean.js]()

### README Generation Process

The `generate_readme_clean.js` script processes actors for infrastructure categories:

```
1. Load apify_actors.json
2. Filter actors by category: "integrations", "open-source", "mcp-servers"
3. Sort alphabetically by title
4. Generate markdown table with:
   - Actor name (linked to Apify store)
   - Description (truncated)
5. Write to category-specific README.md files:
   - integrations-apis-890/README.md
   - open-source-apis-768/README.md
   - mcp-servers-apis-131/README.md
```

Sources: [generate_readme_clean.js](), [integrations-apis-890/README.md:1-10](), [open-source-apis-768/README.md:1-10](), [mcp-servers-apis-131/README.md:1-10]()

### API Count Distribution

**Infrastructure Category Size Analysis**

```mermaid
pie
    title Infrastructure & Integration APIs Distribution (1789 Total)
    "Integrations APIs" : 890
    "Open Source APIs" : 768
    "MCP Servers APIs" : 131
```

Relative category sizes:
- **Integrations APIs**: 49.7% of infrastructure category (890/1789)
- **Open Source APIs**: 42.9% of infrastructure category (768/1789)
- **MCP Servers APIs**: 7.3% of infrastructure category (131/1789)

Within the full API catalog:
- Infrastructure & Integration represents 17.0% of total APIs (1789/10498)

Sources: [README.md:1-50](), [integrations-apis-890/README.md:1-10](), [open-source-apis-768/README.md:1-10](), [mcp-servers-apis-131/README.md:1-10]()

---

## Integration Use Cases

### Use Case 1: Web Scraping to Database Pipeline

**Complete Scraping to Database Flow**

```mermaid
graph LR
    START["Start<br/>URLs to scrape"]
    
    subgraph "Collection"
        SCRAPER["Web Scraper<br/>Category 4 or 6"]
    end
    
    subgraph "Storage"
        DATASET["Apify Dataset<br/>Raw scraped data"]
    end
    
    subgraph "Processing"
        DEDUP["Deduplication<br/>lukaskrivka/dedup-datasets"]
        VALIDATE["Validation<br/>Quality checks"]
    end
    
    subgraph "Export"
        EXPORT["Database Export<br/>petr_cermak/postgresql-insert"]
    end
    
    subgraph "External"
        DB["PostgreSQL<br/>Production database"]
        APP["Application<br/>Uses data"]
    end
    
    START --> SCRAPER
    SCRAPER --> DATASET
    DATASET --> DEDUP
    DEDUP --> VALIDATE
    VALIDATE --> EXPORT
    EXPORT --> DB
    DB --> APP
```

### Use Case 2: RAG Pipeline with Vector Database

**Retrieval-Augmented Generation Setup**

```mermaid
graph TD
    subgraph "Content Collection"
        WEB["Website Content<br/>Documentation, Articles"]
        CRAWLER["Content Crawler<br/>Website scraping"]
    end
    
    subgraph "Processing"
        DATASET["Apify Dataset<br/>Text chunks"]
        TRANSFORM["Text Processing<br/>Clean & format"]
    end
    
    subgraph "Vector Storage"
        PINECONE["Pinecone Integration<br/>apify/pinecone-integration"]
        VECTORDB["Pinecone DB<br/>Vector embeddings"]
    end
    
    subgraph "AI Integration"
        MCP["OpenAI Vector Store<br/>jiri.spilka/openai-vector-store-integration"]
        ASSISTANT["OpenAI Assistant<br/>RAG queries"]
    end
    
    subgraph "User Interface"
        USER["End User<br/>Questions"]
        ANSWERS["AI Responses<br/>Context-aware"]
    end
    
    WEB --> CRAWLER
    CRAWLER --> DATASET
    DATASET --> TRANSFORM
    TRANSFORM --> PINECONE
    PINECONE --> VECTORDB
    VECTORDB --> MCP
    MCP --> ASSISTANT
    USER --> ASSISTANT
    ASSISTANT --> ANSWERS
```

### Use Case 3: MCP-Powered AI Research Assistant

**AI Assistant with Multiple Data Sources**

```mermaid
graph TB
    subgraph "AI Client"
        CLAUDE["Claude Desktop<br/>User queries"]
    end
    
    subgraph "MCP Servers - Research Tools"
        ARXIV["ArXiv MCP<br/>jakub.kopecky/arxiv-mcp-server<br/>Academic papers"]
        WIKI["Wikipedia MCP<br/>agentify/wikipedia-mcp-server<br/>General knowledge"]
        GOOGLE["Google Search MCP<br/>datascoutapi/google-search-mcp-server<br/>Web search"]
        PUBMED["PubMed MCP<br/>agentify/pubmed-mcp-server<br/>Medical research"]
    end
    
    subgraph "MCP Servers - Tools"
        CALC["Calculator MCP<br/>agentify/calculator-mcp-server<br/>Calculations"]
        PDF["Markdown to PDF<br/>parseforge/markdown-to-pdf-mcp<br/>Document export"]
        DEEPL["DeepL MCP<br/>agentify/deepl-mcp-server<br/>Translation"]
    end
    
    subgraph "Output"
        REPORT["Research Report<br/>Compiled findings<br/>Citations & analysis"]
    end
    
    CLAUDE --> ARXIV
    CLAUDE --> WIKI
    CLAUDE --> GOOGLE
    CLAUDE --> PUBMED
    CLAUDE --> CALC
    CLAUDE --> PDF
    CLAUDE --> DEEPL
    
    ARXIV --> REPORT
    WIKI --> REPORT
    GOOGLE --> REPORT
    PUBMED --> REPORT
    PDF --> REPORT
```

Sources: [integrations-apis-890/README.md:1-890](), [mcp-servers-apis-131/README.md:1-145]()

---

## Summary

The Infrastructure & Integration APIs category provides essential connectivity and extensibility for the Apify platform:

**Key Statistics:**
- **1,789 total APIs** across three subcategories
- **890 Integration APIs** for platform connectivity
- **768 Open Source APIs** for examples and utilities
- **131 MCP Server APIs** for AI assistant integration

**Primary Capabilities:**
1. **Data Export**: Database connectors (SQL, NoSQL, Vector DBs)
2. **Cloud Integration**: Storage services (AWS, Azure, Dropbox)
3. **Business Tools**: Spreadsheets, CRM, communication platforms
4. **Development Resources**: Examples, templates, testing tools
5. **AI Integration**: MCP servers for Claude, ChatGPT, and other assistants

**Architecture Patterns:**
- Direct API integration for real-time access
- Database export pipelines for data warehousing
- MCP protocol for standardized AI assistant connectivity
- Utility actors for data processing and validation

The infrastructure category enables seamless integration between Apify's scraping and automation capabilities and external systems, supporting workflows from data collection through storage, processing, and consumption by end-user applications and AI assistants.

Sources: [README.md:1-100](), [integrations-apis-890/README.md:1-890](), [open-source-apis-768/README.md:1-768](), [mcp-servers-apis-131/README.md:1-145]()

---

