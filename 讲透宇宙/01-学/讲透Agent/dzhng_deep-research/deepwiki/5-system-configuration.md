<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 5 System Configuration · fetched 2026-11-13 -->

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.nvmrc](.nvmrc)

</details>



This document explains how to configure the Deep Research system through environment variables and other settings. It covers configuration for API keys, model selection, concurrency settings, and deployment-specific options. For information about deployment options, see [Deployment Options](#6).

## Environment Variable Setup

Deep Research uses environment variables for configuration. These variables control API connections, model selection, and performance parameters.

### Basic Configuration Process

```mermaid
flowchart LR
    A["Create .env.local file"] --> B["Set required API keys"]
    B --> C["Configure optional settings"]
    C --> D["Start application"]
    D --> E["System loads configuration"]
```

Sources: [README.md:94-103](), [.env.example:1-14]()

### Required Environment Variables

At minimum, you need to configure the following:

| Variable | Description | Example |
|----------|-------------|---------|
| `FIRECRAWL_KEY` | API key for Firecrawl (web search and content extraction) | `"your_firecrawl_key"` |
| `OPENAI_KEY` | API key for OpenAI (if using OpenAI models) | `"your_openai_key"` |

Sources: [README.md:96-103](), [.env.example:1-6]()

## AI Provider Configuration

Deep Research supports multiple AI providers, which can be configured through environment variables.

### Provider Selection Logic

```mermaid
flowchart TD
    Start["System Startup"] --> CheckFireworks{"FIREWORKS_KEY set?"}
    CheckFireworks -->|Yes| UseFireworks["Use DeepSeek R1 via Fireworks"]
    CheckFireworks -->|No| CheckCustom{"CUSTOM_MODEL set?"}
    
    CheckCustom -->|Yes| UseCustom["Use custom model"]
    CheckCustom -->|No| CheckOpenAI{"OPENAI_KEY set?"}
    
    CheckOpenAI -->|Yes| UseOpenAI["Use OpenAI model\n(default: o3-mini)"]
    CheckOpenAI -->|No| Error["Configuration Error:\nNo AI provider configured"]
```

Sources: [README.md:159-176](), [.env.example:6-14]()

### OpenAI Configuration

For standard OpenAI integration:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENAI_KEY` | OpenAI API key | - | Yes |
| `CONTEXT_SIZE` | Maximum context window size in tokens | `128000` | No |

Sources: [README.md:102-109](), [.env.example:6-7]()

### DeepSeek R1 Configuration

To use DeepSeek R1 model via Fireworks:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `FIREWORKS_KEY` | Fireworks API key | - | Yes |

When `FIREWORKS_KEY` is detected, the system automatically switches from using OpenAI's `o3-mini` to DeepSeek R1.

Sources: [README.md:159-168](), [.env.example:13-14]()

### Custom Model Configuration

For using custom models or alternative OpenAI-compatible endpoints:

| Variable | Description | Example | Required for Custom Models |
|----------|-------------|---------|----------------------------|
| `OPENAI_ENDPOINT` | URL for a custom OpenAI-compatible API | `"http://localhost:11434/v1"` | Yes |
| `CUSTOM_MODEL` | Name of the custom model to use | `"llama3.1"` | Yes |

Sources: [README.md:104-109](), [README.md:169-176](), [.env.example:9-11]()

## Performance Configuration

### Concurrency Management

The system supports parallel processing of searches and result analysis. You can control this with:

| Variable | Description | Default | Notes |
|----------|-------------|---------|-------|
| `CONCURRENCY_LIMIT` | Maximum number of concurrent operations | Varies by Firecrawl plan | Increase for faster processing if you have a paid/local Firecrawl |
| `FIRECRAWL_CONCURRENCY` | Specific concurrency limit for Firecrawl | `2` | Only needed when using self-hosted Firecrawl |

```mermaid
flowchart TD
    UserQuery["User Query"] --> ResearchProcess["Deep Research Process"]
    
    subgraph "Breadth Processing (Parallel)"
        ResearchProcess -->|"Breadth=N"| C["Concurrency Controller\n(CONCURRENCY_LIMIT)"]
        C --> Q1["Query 1"]
        C --> Q2["Query 2"]
        C --> QN["Query N"]
    end
    
    Q1 & Q2 & QN -->|"Results"| Aggregation["Result Aggregation"]
```

Sources: [README.md:153-158](), [.env.example:4]()

### Context Size Management

The context size determines how much text can be processed in a single AI request:

| Variable | Description | Default |
|----------|-------------|---------|
| `CONTEXT_SIZE` | Maximum context window size in tokens | `128000` |

Sources: [.env.example:7]()

## Deployment-Specific Configuration

### Local Development Setup

For local development, create a `.env.local` file in the project root:

```
FIRECRAWL_KEY="your_firecrawl_key"
OPENAI_KEY="your_openai_key"
CONTEXT_SIZE="128000"
```

The application loads this file automatically when started with:

```bash
npm start
```

Sources: [README.md:94-95](), [package.json:8]()

### Docker Deployment Configuration

When deploying with Docker:

1. Rename `.env.example` to `.env.local` and set your API keys
2. The Docker container will use these environment variables

```mermaid
flowchart LR
    EnvFile[".env.local file"] -->|"Loaded by"| DockerCompose["Docker Compose"]
    DockerCompose -->|"Runs"| Container["Deep Research Container"]
    Container -->|"Executes"| Application["npm run docker"]
```

Sources: [README.md:110-127](), [package.json:10]()

## Configuration Relationships to System Components

The following diagram shows how various configuration settings connect to system components:

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvLocal[".env.local file"]
        DockerEnv["Docker environment"]
    end
    
    subgraph "Core Components"
        DR["DeepResearch"]
        QG["Query Generator"]
        RP["Result Processor"]
        RG["Report Generator"]
    end
    
    subgraph "External Services"
        FC["Firecrawl API"]
        OAI["OpenAI API"]
        FW["Fireworks API"]
        Custom["Custom LLM API"]
    end
    
    %% Configuration variables connecting to components
    EnvLocal & DockerEnv -->|"FIRECRAWL_KEY"| FC
    EnvLocal & DockerEnv -->|"FIRECRAWL_BASE_URL"| FC
    EnvLocal & DockerEnv -->|"OPENAI_KEY"| OAI
    EnvLocal & DockerEnv -->|"FIREWORKS_KEY"| FW
    EnvLocal & DockerEnv -->|"OPENAI_ENDPOINT\nCUSTOM_MODEL"| Custom
    
    %% Configuration to core components
    EnvLocal & DockerEnv -->|"CONTEXT_SIZE"| QG & RP & RG
    EnvLocal & DockerEnv -->|"CONCURRENCY_LIMIT"| DR
    
    %% External services to core components
    FC -->|"Web search\ndata"| DR
    OAI & FW & Custom -->|"AI processing"| QG & RP & RG
```

Sources: [README.md:77-83](), [.env.example:1-14]()

## Provider Selection Code Mapping

This diagram maps the environment variables to the specific code components that handle provider selection:

```mermaid
graph TD
    EnvVars["Environment Variables"] -->|"Initialization"| ProviderTS["src/ai/providers.ts"]
    
    subgraph "Provider Selection"
        ProviderTS -->|"FIREWORKS_KEY ?"| FireworksProvider["Fireworks Provider\n(DeepSeek R1)"]
        ProviderTS -->|"CUSTOM_MODEL ?"| CustomProvider["Custom Provider"]
        ProviderTS -->|"OPENAI_KEY ?"| OpenAIProvider["OpenAI Provider\n(o3-mini)"]
    end
    
    subgraph "Deep Research Components"
        DeepResearchTS["src/deep-research.ts"]
        RunTS["src/run.ts"]
    end
    
    ProviderTS -->|"getModel()"| DeepResearchTS
    DeepResearchTS -->|"AI completion"| RunTS
```

Sources: [README.md:159-176](), [.env.example:6-14]()

---

