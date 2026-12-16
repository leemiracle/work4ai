<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 5 API Platform · fetched 2026-12-14 -->

# API Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the MiniMax API Platform (platform.minimax.io), which provides programmatic access to MiniMax-M2.5 models via HTTP API. This page documents pricing, model variants, recommended inference parameters, and API access patterns.

For web-based agentic workflows, see [MiniMax Agent Platform](#4). For self-hosted deployments, see [Local Deployment](#6). For tool calling functionality across all platforms, see [Tool Calling](#7).

**Sources:** [README.md:1-250]()

---

## Platform Overview

The MiniMax API Platform provides cloud-hosted inference for both M2.5 model variants with OpenAI SDK compatibility. The platform handles infrastructure, scaling, and model serving, allowing developers to integrate M2.5 capabilities into applications via HTTP requests.

```mermaid
graph TB
    subgraph "Client Applications"
        App1["Application Code"]
        App2["OpenAI SDK"]
    end
    
    subgraph "API Platform"
        Endpoint["platform.minimax.io"]
        Auth["Authentication Layer"]
        Router["Model Router"]
    end
    
    subgraph "Model Instances"
        M25["M2.5<br/>50 TPS<br/>$0.15/$1.2 per M tokens"]
        M25L["M2.5-Lightning<br/>100 TPS<br/>$0.3/$2.4 per M tokens"]
    end
    
    App1 -->|"HTTP POST"| Endpoint
    App2 -->|"Compatible API"| Endpoint
    Endpoint --> Auth
    Auth --> Router
    Router -->|"Select based on model param"| M25
    Router -->|"Select based on model param"| M25L
    
    M25 -->|"Response with tool_calls"| Router
    M25L -->|"Response with tool_calls"| Router
    Router --> Endpoint
    Endpoint -->|"JSON Response"| App1
    Endpoint -->|"JSON Response"| App2
```

**Diagram: API Platform Request Flow**

The platform exposes models through an OpenAI-compatible endpoint, allowing direct HTTP requests or usage through the OpenAI SDK. The authentication layer validates API keys, and the router selects the appropriate model instance based on request parameters.

**Sources:** [README.md:24-26](), [README.md:129-133](), [README.md:183]()

---

## Model Variants

The API Platform serves two model variants with identical capabilities but different throughput characteristics:

| Model | Throughput | Input Price | Output Price | Use Case |
|-------|-----------|-------------|--------------|----------|
| **M2.5** | 50 TPS | $0.15/M tokens | $1.2/M tokens | Cost-optimized applications, background processing |
| **M2.5-Lightning** | 100 TPS | $0.3/M tokens | $2.4/M tokens | Real-time applications, interactive agents |

Both variants support prompt caching to reduce costs for repeated context.

### Throughput and Cost Analysis

```mermaid
graph LR
    subgraph "M2.5 (50 TPS)"
        Cost50["Continuous Operation Cost"]
        Cost50Hour["$0.30/hour"]
        Cost50Year["$2,500/year"]
    end
    
    subgraph "M2.5-Lightning (100 TPS)"
        Cost100["Continuous Operation Cost"]
        Cost100Hour["$1.00/hour"]
        Cost100Year["$10,000/year"]
    end
    
    subgraph "Cost Efficiency"
        Comparison["vs Claude Opus 4.6:<br/>10% of cost per task"]
        Runtime["SWE-Bench runtime:<br/>22.8 min (M2.5)<br/>22.9 min (Opus 4.6)"]
    end
    
    Cost50 --> Cost50Hour
    Cost50Hour --> Cost50Year
    Cost100 --> Cost100Hour
    Cost100Hour --> Cost100Year
    
    Cost50Year --> Comparison
    Cost100Year --> Comparison
    Comparison --> Runtime
```

**Diagram: Model Variant Cost Structure**

At continuous 50 TPS output, M2.5 costs $0.30/hour. At 100 TPS, M2.5-Lightning costs $1.00/hour. On SWE-Bench Verified tasks, M2.5 averaged 3.52M tokens per task with 22.8-minute runtime, achieving 10% of Claude Opus 4.6's cost while matching its speed.

**Sources:** [README.md:129-133](), [README.md:125-128]()

---

## Pricing Structure

### Standard Pricing

- **M2.5**: $0.15 per million input tokens, $1.2 per million output tokens
- **M2.5-Lightning**: $0.3 per million input tokens, $2.4 per million output tokens
- **Caching**: Both models support prompt caching (pricing details via platform documentation)

### Coding Plan

The platform offers a specialized Coding Plan for development workflows at [platform.minimax.io/subscribe/coding-plan](). This plan provides optimized pricing for coding-intensive applications.

```mermaid
graph TD
    Developer["Developer"]
    
    Developer --> Decision{"Workload Type?"}
    
    Decision -->|"Coding-heavy<br/>(>80% coding tasks)"| CodingPlan["Coding Plan<br/>platform.minimax.io/subscribe/coding-plan"]
    Decision -->|"Mixed workload"| StandardPlan["Standard API<br/>Token-based pricing"]
    Decision -->|"Real-time required"| LightningModel["M2.5-Lightning<br/>$0.3/$2.4 per M tokens"]
    Decision -->|"Cost-optimized"| StandardModel["M2.5<br/>$0.15/$1.2 per M tokens"]
    
    CodingPlan --> Benefits["Optimized for:<br/>- SWE-Bench workflows<br/>- Multi-turn coding<br/>- Repository operations"]
    
    StandardPlan --> LightningModel
    StandardPlan --> StandardModel
    
    LightningModel --> Caching["Prompt Caching<br/>reduces repeated context cost"]
    StandardModel --> Caching
```

**Diagram: Pricing Plan Selection**

**Sources:** [README.md:185](), [README.md:129-133]()

---

## Recommended Inference Parameters

The platform supports standard LLM generation parameters. The following configuration achieves optimal performance across benchmarks:

### Default Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | `1.0` | Balanced creativity and coherence |
| `top_p` | `0.95` | Nucleus sampling threshold |
| `top_k` | `40` | Top-k sampling limit |

### System Prompt

Default system prompt for M2.5 models:

```
You are a helpful assistant. Your name is MiniMax-M2.5 and is built by MiniMax.
```

This prompt can be overridden in API requests to customize model behavior for specific applications.

**Sources:** [README.md:210-215]()

---

## API Access Patterns

### OpenAI SDK Compatibility

The platform provides OpenAI SDK-compatible endpoints, allowing drop-in replacement of OpenAI API calls:

```mermaid
graph TB
    subgraph "Request Structure"
        Request["HTTP POST Request"]
        Headers["Headers:<br/>Authorization: Bearer API_KEY<br/>Content-Type: application/json"]
        Body["Request Body:<br/>model: string<br/>messages: array<br/>temperature: float<br/>top_p: float<br/>top_k: int<br/>tools: array (optional)"]
    end
    
    subgraph "Platform Processing"
        Validate["Validate API Key"]
        Parse["Parse Request Params"]
        SelectModel["Select Model Variant"]
        Inference["Run Inference"]
    end
    
    subgraph "Response Structure"
        Response["HTTP Response"]
        RespBody["Response Body:<br/>id: string<br/>model: string<br/>choices: array<br/>usage: object<br/>tool_calls: array (if tools used)"]
    end
    
    Request --> Headers
    Request --> Body
    Headers --> Validate
    Body --> Parse
    Validate --> Parse
    Parse --> SelectModel
    SelectModel --> Inference
    Inference --> Response
    Response --> RespBody
```

**Diagram: API Request/Response Structure**

The `model` parameter in the request body selects between M2.5 and M2.5-Lightning variants. The `messages` array follows the OpenAI chat completion format with `role` and `content` fields.

**Sources:** [README.md:24-26]()

---

## Tool Calling Integration

The API Platform supports tool calling with automatic parsing in responses. When tools are provided in the request, the model generates tool calls using internal `<minimax:tool_call>` tags, which the platform automatically parses into structured `tool_calls` arrays in the response.

```mermaid
graph LR
    subgraph "Request with Tools"
        ReqTools["tools: [<br/>  {name, description, parameters}<br/>]"]
        ReqMessages["messages: [<br/>  {role: user, content: query}<br/>]"]
    end
    
    subgraph "Platform Processing"
        Convert["Convert JSON tools<br/>to XML format"]
        ModelGen["M2.5 generates<br/><minimax:tool_call> tags"]
        AutoParse["Built-in Parser<br/>extracts tool_calls"]
    end
    
    subgraph "Response with Tool Calls"
        RespChoice["choices[0].message:<br/>  role: assistant<br/>  content: null<br/>  tool_calls: [...]"]
        RespTool["tool_calls[0]:<br/>  id: string<br/>  type: function<br/>  function:<br/>    name: string<br/>    arguments: string (JSON)"]
    end
    
    ReqTools --> Convert
    ReqMessages --> Convert
    Convert --> ModelGen
    ModelGen --> AutoParse
    AutoParse --> RespChoice
    RespChoice --> RespTool
```

**Diagram: Tool Calling Request/Response Flow**

For detailed tool definition format, execution patterns, and multi-turn workflows, see [Tool Calling](#7). The API Platform handles tool call parsing automatically, unlike local Transformers deployments which require manual parsing.

**Sources:** [README.md:218-219]()

---

## Access Pattern Decision Tree

```mermaid
graph TD
    Start["Developer/Application"]
    
    Start --> Need{"Requirements?"}
    
    Need -->|"Programmatic integration<br/>Custom application logic"| API["Use API Platform"]
    Need -->|"Web-based workflows<br/>Office file manipulation"| Agent["Use Agent Platform<br/>See page 4"]
    Need -->|"Self-hosting required<br/>Data privacy needs"| Local["Use Local Deployment<br/>See page 6"]
    
    API --> ModelChoice{"Latency needs?"}
    
    ModelChoice -->|"Real-time responses<br/>Interactive UX"| Lightning["M2.5-Lightning<br/>100 TPS, $0.3/$2.4"]
    ModelChoice -->|"Background processing<br/>Cost-optimized"| Standard["M2.5<br/>50 TPS, $0.15/$1.2"]
    
    Lightning --> ToolChoice{"Need tools?"}
    Standard --> ToolChoice
    
    ToolChoice -->|"Yes"| ToolDoc["Define tools array<br/>See Tool Calling page 7"]
    ToolChoice -->|"No"| DirectCall["Direct completion API"]
    
    ToolDoc --> Implement["Implement tool execution<br/>Return results as tool messages"]
    DirectCall --> Implement
    Implement --> Complete["Multi-turn conversation"]
```

**Diagram: API Access Pattern Selection**

The API Platform is optimal for programmatic integration where applications need to invoke M2.5 capabilities via code. For interactive web-based work with Office files, the Agent Platform provides a pre-built interface. For self-hosting requirements, local deployment options are available.

**Sources:** [README.md:181-185]()

---

## Performance Characteristics

### Token Efficiency

M2.5 demonstrates improved token efficiency compared to previous generations:

- **SWE-Bench Verified**: Average 3.52M tokens per task (vs 3.72M for M2.1)
- **Task Completion Time**: 22.8 minutes average (37% faster than M2.1's 31.3 minutes)
- **Cost per Task**: 10% of Claude Opus 4.6's cost with equivalent runtime

### Throughput Guarantees

- **M2.5**: Steady 50 tokens per second output
- **M2.5-Lightning**: Steady 100 tokens per second output (2x faster than comparable frontier models)

These throughput rates enable predictable latency and cost estimation for production deployments.

**Sources:** [README.md:125-128]()

---

## Summary

The MiniMax API Platform provides cloud-hosted access to M2.5 models with OpenAI SDK compatibility. Two model variants offer throughput/cost trade-offs: M2.5 at 50 TPS ($0.15/$1.2 per M tokens) and M2.5-Lightning at 100 TPS ($0.3/$2.4 per M tokens). The platform includes automatic tool call parsing, prompt caching support, and a specialized Coding Plan for development workflows. Recommended parameters are `temperature=1.0`, `top_p=0.95`, `top_k=40`.

For tool calling implementation details, see [Tool Calling](#7). For alternative deployment options, see [MiniMax Agent Platform](#4) or [Local Deployment](#6).

**Sources:** [README.md:1-250]()

---

