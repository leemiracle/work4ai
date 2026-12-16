<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 7 Production Deployment · fetched 2026-11-13 -->

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb](10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb)
- [10-ai-agents-production/code_samples/10-python-agent-framework.ipynb](10-ai-agents-production/code_samples/10-python-agent-framework.ipynb)
- [10-ai-agents-production/code_samples/receipt.jpg](10-ai-agents-production/code_samples/receipt.jpg)
- [README.md](README.md)
- [translations/es/10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb](translations/es/10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb)
- [translations/es/10-ai-agents-production/code_samples/10-python-agent-framework.ipynb](translations/es/10-ai-agents-production/code_samples/10-python-agent-framework.ipynb)

</details>



This page provides an overview of production considerations for AI agent systems, including observability infrastructure, evaluation strategies, and operational best practices. Deploying AI agents to production environments requires systematic approaches to monitoring, testing, and managing agent behavior at scale.

For detailed information about observability pipelines and evaluation metrics, see [Observability and Evaluation](#7.1). For workflow orchestration patterns including human-in-the-loop and state management, see [Workflow Orchestration](#7.2). For security and safety considerations before deployment, see [Building Trustworthy Agents](#6).

## Production Readiness Checklist

Moving AI agents from experimental prototypes to production systems requires addressing several critical areas:

| Production Concern | Key Questions | Related Practices |
|-------------------|---------------|-------------------|
| **Observability** | Can we trace agent behavior? What went wrong? | OpenTelemetry instrumentation, trace collection, span analysis |
| **Evaluation** | Is the agent performing correctly? How do we measure success? | Online evaluation, offline testing, LLM-as-Judge scoring |
| **Cost Management** | What are operational expenses? Are we optimizing token usage? | Token counting, model selection, caching strategies |
| **Reliability** | How do we handle failures? What are fallback mechanisms? | Error handling, retry logic, human-in-the-loop |
| **Safety** | Is the agent trustworthy? Are guardrails enforced? | Input validation, turn limiting, access control |

The transition from development to production introduces challenges related to scale, cost, reliability, and trust that require systematic monitoring and continuous improvement.

**Sources:** [10-ai-agents-production/README.md:1-60]()

## Observability Architecture

### Traces and Spans Model

Production agent systems represent execution as hierarchical traces composed of discrete spans:

```mermaid
graph TB
    Trace["Trace<br/>(complete agent task)"]
    Span1["Span: LLM Call<br/>get_chat_message_content"]
    Span2["Span: Tool Execution<br/>get_destinations"]
    Span3["Span: LLM Call<br/>(with tool results)"]
    Span4["Span: Database Query<br/>SQLite SELECT"]
    
    Trace --> Span1
    Trace --> Span2
    Trace --> Span3
    Trace --> Span4
    
    Span2 --> Span4
    
    Note1["Attributes:<br/>- model: gpt-4o-mini<br/>- tokens: 450<br/>- latency: 1.2s"]
    Note2["Attributes:<br/>- tool_name: get_destinations<br/>- args: location=Paris"]
    
    Span1 -.- Note1
    Span2 -.- Note2
```

A **trace** represents the complete execution path from user request to final response. Each **span** captures an individual operation such as an LLM API call, tool invocation, or database query. This hierarchical structure enables root-cause analysis when agents fail or produce unexpected outputs.

Observability tools like Langfuse, Azure AI Foundry, and OpenLit consume these traces to provide visibility into agent behavior. Without observability, agents operate as "black boxes" where internal reasoning and decision-making processes remain opaque.

**Sources:** [10-ai-agents-production/README.md:20-30]()

### Instrumentation Approaches

```mermaid
graph LR
    AgentCode["Agent Code<br/>(AutoGen/SK/Azure AI)"]
    OpenLit["OpenLit<br/>Auto-instrumentation"]
    OTel["OpenTelemetry<br/>Standard Protocol"]
    Langfuse["Langfuse<br/>Trace Collector"]
    Dashboard["Observability<br/>Dashboard"]
    
    AgentCode -->|"openlit.init()"| OpenLit
    OpenLit -->|"emit spans"| OTel
    OTel -->|"export traces"| Langfuse
    Langfuse --> Dashboard
    
    ManualSpan["Manual Span Creation<br/>langfuse.start_span()"]
    ManualSpan -.->|"custom attributes"| OTel
```

**Automatic Instrumentation:** Libraries like OpenLit wrap agent frameworks to automatically emit OpenTelemetry spans without modifying agent code:

[10-ai-agents-production/README.md:70-74]() demonstrates the OpenLit initialization pattern:
```python
import openlit
openlit.init(tracer=langfuse._otel_tracer, disable_batch=True)
```

This single initialization call instruments all subsequent LLM calls, tool executions, and agent interactions across frameworks like AutoGen and Semantic Kernel.

**Manual Span Creation:** For custom application logic or business-specific tracking, developers can manually create spans with custom attributes:

[10-ai-agents-production/README.md:82-90]() shows manual span creation with the Langfuse SDK:
```python
from langfuse import get_client
langfuse = get_client()
span = langfuse.start_span(name="my-span")
# ... application logic ...
span.end()
```

Manual spans enable enrichment with attributes like `user_id`, `session_id`, `model_version`, or intermediate computation results that aid debugging and analysis.

**Sources:** [10-ai-agents-production/README.md:62-90](), [02-explore-agentic-frameworks/README.md:407-434]()

## Production Metrics

### Core Metrics Overview

Production agent systems track six categories of metrics to understand behavior and performance:

| Metric Category | Measurement | Typical Threshold | Action on Violation |
|----------------|-------------|-------------------|---------------------|
| **Latency** | Time from request to response | < 5s for user-facing | Switch to faster model, parallelize calls |
| **Cost** | Token usage × pricing per request | Budget-dependent | Reduce prompt length, use smaller models |
| **Error Rate** | Failed requests / total requests | < 1% | Implement retries, fallback providers |
| **User Feedback** | Explicit ratings (👍/👎, ⭐1-5) | > 80% positive | Review negative traces, improve prompts |
| **Implicit Signals** | Rephrased queries, retries | < 10% retry rate | Analyze confusion patterns |
| **Accuracy** | Correct outputs / total outputs | Use-case specific | Add validation, refine instructions |

**Sources:** [10-ai-agents-production/README.md:40-60]()

### Latency Analysis

```mermaid
graph TD
    UserRequest["User Request"]
    AgentStart["Agent Processing Starts"]
    LLM1["LLM Call 1<br/>(initial reasoning)<br/>2.1s"]
    ToolCall["Tool: get_destinations<br/>0.8s"]
    LLM2["LLM Call 2<br/>(with tool results)<br/>1.9s"]
    Response["Agent Response"]
    
    UserRequest --> AgentStart
    AgentStart --> LLM1
    LLM1 --> ToolCall
    ToolCall --> LLM2
    LLM2 --> Response
    
    TotalLatency["Total Latency: 4.8s"]
    Response -.-> TotalLatency
    
    Optimization["Optimization:<br/>- Parallel tool calls<br/>- Streaming responses<br/>- Faster model selection"]
    TotalLatency -.-> Optimization
```

Latency measurements identify bottlenecks in agent execution. Long wait times negatively impact user experience. Span-level timing data reveals whether delays originate from LLM processing, tool execution, or network calls.

Optimization strategies include:
- **Model selection:** Using `gpt-4o-mini` instead of `gpt-4o` where quality differences are minimal
- **Parallel execution:** Running independent tool calls concurrently
- **Streaming:** Returning partial results as they become available

**Sources:** [10-ai-agents-production/README.md:46-47]()

### Cost Tracking

```mermaid
graph LR
    AgentRun["Agent Run"]
    TokenCount["Token Counter"]
    Pricing["Model Pricing<br/>$0.15/1M input<br/>$0.60/1M output"]
    Cost["Run Cost: $0.045"]
    
    AgentRun -->|"input: 150k tokens<br/>output: 50k tokens"| TokenCount
    TokenCount --> Pricing
    Pricing --> Cost
    
    Budget["Daily Budget<br/>10,000 runs × $0.045<br/>= $450/day"]
    Cost -.-> Budget
    
    Optimization["Cost Optimization:<br/>- Prompt compression<br/>- Response caching<br/>- Smaller models<br/>- Request throttling"]
    Budget -.-> Optimization
```

AI agents incur costs through LLM API calls billed per token and external service usage. Frequent tool invocations or multi-turn conversations can rapidly increase expenses.

Real-time cost monitoring enables:
- Detecting unexpected spikes from bugs causing infinite loops
- Identifying cost-inefficient workflows requiring refactoring
- Validating that quality improvements justify increased token usage

For example, if an agent makes five LLM calls to improve output quality marginally, teams must assess whether the 5× cost multiplier is justified or whether prompt engineering can reduce calls.

**Sources:** [10-ai-agents-production/README.md:48-49]()

### Automated Evaluation Metrics

```mermaid
graph TB
    AgentOutput["Agent Output"]
    
    subgraph "Automated Evaluators"
        LLMJudge["LLM-as-Judge<br/>(GPT-4 scoring)"]
        RAGAS["RAGAS<br/>(RAG-specific metrics)"]
        LLMGuard["LLM Guard<br/>(safety detection)"]
    end
    
    LLMJudge -->|"Helpfulness: 0.85<br/>Accuracy: 0.92"| Scores
    RAGAS -->|"Context Relevance: 0.88<br/>Faithfulness: 0.91"| Scores
    LLMGuard -->|"Harmful: false<br/>Injection: false"| Scores
    
    AgentOutput --> LLMJudge
    AgentOutput --> RAGAS
    AgentOutput --> LLMGuard
    
    Scores["Aggregated Scores"]
    Threshold{"Score ><br/>Threshold?"}
    Scores --> Threshold
    
    Threshold -->|"Yes"| Pass["Pass"]
    Threshold -->|"No"| Alert["Alert & Review"]
```

Automated evaluation metrics provide systematic quality assessment without manual review of every agent interaction. Common approaches include:

**LLM-as-Judge:** Using a capable model like GPT-4 to score agent outputs on dimensions like helpfulness, accuracy, and coherence. This provides consistent evaluation at scale.

**Domain-Specific Metrics:** Libraries like RAGAS [10-ai-agents-production/README.md:58]() evaluate RAG agent outputs for context relevance, answer faithfulness, and retrieval quality.

**Safety Detectors:** Tools like LLM Guard [10-ai-agents-production/README.md:58]() scan outputs for harmful content, prompt injection attempts, and PII leakage.

These automated evaluations complement user feedback by providing immediate quality signals that can trigger alerts when scores drop below thresholds.

**Sources:** [10-ai-agents-production/README.md:56-59]()

## Evaluation Strategies

### Online vs Offline Evaluation

```mermaid
graph TB
    subgraph "Offline Evaluation"
        TestDataset["Test Dataset<br/>(curated examples)"]
        OfflineAgent["Agent Under Test"]
        GroundTruth["Ground Truth<br/>Answers"]
        OfflineMetrics["Accuracy Metrics<br/>Regression Tests"]
        
        TestDataset --> OfflineAgent
        OfflineAgent --> GroundTruth
        GroundTruth --> OfflineMetrics
    end
    
    subgraph "Online Evaluation"
        LiveUsers["Live User Traffic"]
        ProdAgent["Production Agent"]
        Traces["Execution Traces"]
        UserFeedback["User Feedback"]
        OnlineMetrics["Real-World Metrics<br/>Drift Detection"]
        
        LiveUsers --> ProdAgent
        ProdAgent --> Traces
        ProdAgent --> UserFeedback
        Traces --> OnlineMetrics
        UserFeedback --> OnlineMetrics
    end
    
    FeedbackLoop["Feedback Loop:<br/>Production insights → Test dataset updates"]
    OnlineMetrics -.-> FeedbackLoop
    FeedbackLoop -.-> TestDataset
    
    Deploy["Deploy After<br/>Offline Validation"]
    OfflineMetrics --> Deploy
    Deploy --> ProdAgent
```

Production agent systems require both offline and online evaluation approaches:

**Offline Evaluation** [10-ai-agents-production/README.md:100-109]() involves testing agents against curated datasets with known correct outputs. This provides:
- Repeatable accuracy measurements with ground truth
- Regression detection before deployment
- Quick validation during development (CI/CD integration)

Challenges include keeping test datasets comprehensive and reflective of real-world usage patterns. A mix of small "smoke test" cases for quick checks and larger evaluation sets for broader coverage is recommended.

**Online Evaluation** [10-ai-agents-production/README.md:111-119]() monitors agent performance on live user interactions in production. This captures:
- Unexpected queries not represented in test data
- Model drift over time as input patterns shift
- Real-world failure modes and edge cases

Online evaluation relies on user feedback (explicit ratings, implicit signals like retries) and automated metrics computed from production traces.

**Feedback Loop:** The two evaluation modes complement each other. Failure cases identified in production augment offline test datasets. Agents that perform well offline can be confidently deployed with online monitoring. Teams adopt an iterative cycle: _evaluate offline → deploy → monitor online → collect failures → refine dataset → repeat_.

**Sources:** [10-ai-agents-production/README.md:93-127]()

### Evaluation Workflow

The typical evaluation workflow integrates both testing modes:

1. **Pre-Deployment (Offline):**
   - Run agent against test dataset with known answers
   - Calculate accuracy metrics (e.g., 95% on math word problems)
   - Review traces for failing cases
   - Refine prompts or agent logic until meeting quality threshold

2. **Deployment:**
   - Deploy to production with instrumentation enabled
   - Configure alerts for metric threshold violations

3. **Production Monitoring (Online):**
   - Track latency, cost, error rate, user feedback in real-time
   - Flag traces with negative user ratings
   - Detect model drift by comparing metrics to baseline

4. **Continuous Improvement:**
   - Analyze flagged traces to identify root causes
   - Extract new test cases from production failures
   - Add edge cases to offline dataset
   - Retrain or refine agent and repeat cycle

**Sources:** [10-ai-agents-production/README.md:121-127]()

## Cost Management Strategies

### Model Selection and Routing

```mermaid
graph TD
    UserQuery["User Query"]
    Router["Router Agent/Function<br/>(complexity classifier)"]
    
    Simple["Simple Query<br/>(intent classification,<br/>parameter extraction)"]
    Complex["Complex Query<br/>(multi-step reasoning,<br/>analysis)"]
    
    SLM["Small Language Model<br/>gpt-4o-mini<br/>$0.15/1M input tokens"]
    LLM["Large Language Model<br/>gpt-4o<br/>$5.00/1M input tokens"]
    
    UserQuery --> Router
    Router -->|"low complexity"| Simple
    Router -->|"high complexity"| Complex
    
    Simple --> SLM
    Complex --> LLM
    
    Cost1["Cost: $0.0015<br/>per 10k tokens"]
    Cost2["Cost: $0.05<br/>per 10k tokens"]
    
    SLM -.-> Cost1
    LLM -.-> Cost2
```

Model selection significantly impacts production costs. Small Language Models (SLMs) perform well on certain tasks while costing substantially less than large models.

**Strategies from course materials:**

[10-ai-agents-production/README.md:145-147]() recommends using SLMs for simpler tasks like intent classification or parameter extraction, reserving larger models for complex reasoning. Building evaluation systems to compare SLM vs LLM performance validates this approach.

[10-ai-agents-production/README.md:148-149]() describes using router models or serverless functions to route requests based on complexity. Simple queries use smaller, faster models while complex reasoning tasks use expensive large models.

**Sources:** [10-ai-agents-production/README.md:142-149]()

### Response Caching

```mermaid
graph LR
    Request["User Request"]
    Cache["Response Cache<br/>(Redis/Memory)"]
    
    CacheHit{"Cache Hit?"}
    CachedResponse["Cached Response<br/>Latency: 50ms<br/>Cost: $0"]
    
    Request --> Cache
    Cache --> CacheHit
    CacheHit -->|"Yes"| CachedResponse
    
    AgentExecution["Agent Execution<br/>Latency: 4.8s<br/>Cost: $0.045"]
    StoreCache["Store in Cache"]
    
    CacheHit -->|"No"| AgentExecution
    AgentExecution --> StoreCache
    StoreCache --> Cache
    
    Similarity["Similarity Detection:<br/>- Embedding distance<br/>- Semantic matching"]
    Request -.-> Similarity
    Similarity -.->|"similar request"| Cache
```

[10-ai-agents-production/README.md:150-151]() recommends caching responses for common requests to reduce agent processing volume. This strategy:
- Eliminates redundant LLM calls for frequently asked questions
- Reduces latency for cached requests from seconds to milliseconds
- Significantly cuts costs for high-traffic endpoints

Advanced implementations use semantic similarity detection to match similar (but not identical) queries to cached responses, expanding cache hit rates beyond exact string matching.

**Sources:** [10-ai-agents-production/README.md:150-151]()

### Additional Cost Controls

| Strategy | Implementation | Cost Impact |
|----------|----------------|-------------|
| **Prompt Compression** | Remove unnecessary tokens, use concise instructions | 10-30% token reduction |
| **Turn Limiting** | Maximum conversation turns per session | Prevents runaway conversations |
| **Request Throttling** | Rate limits per user/endpoint | Controls peak cost exposure |
| **Streaming Responses** | Return partial results incrementally | Improves perceived latency without cost change |

**Sources:** [10-ai-agents-production/README.md:142-151]()

## Common Production Issues

### Diagnostic Table

[10-ai-agents-production/README.md:128-138]() provides a diagnostic table for common agent deployment issues:

| Issue | Potential Solution |
|-------|-------------------|
| **Agent not performing consistently** | Refine prompts with clear objectives; divide tasks across multiple specialized agents |
| **Continuous loops** | Define clear termination conditions; use larger reasoning-specialized models for complex tasks |
| **Tool calls failing** | Validate tool output independently; refine parameter definitions, prompts, and tool naming |
| **Multi-agent system inconsistent** | Refine prompts for distinct agent roles; build hierarchical system with routing/controller agent |

These issues become visible through observability. Traces and metrics pinpoint exactly where in agent workflows problems occur, making debugging and optimization more efficient than trial-and-error approaches.

**Sources:** [10-ai-agents-production/README.md:128-138]()

### Error Handling Patterns

```mermaid
graph TD
    AgentCall["Agent Execution"]
    Error{"Error<br/>Detected?"}
    
    AgentCall --> Error
    
    Error -->|"No"| Success["Success Path"]
    
    Error -->|"Yes"| ErrorType{"Error Type?"}
    
    ErrorType -->|"API Timeout"| Retry["Retry Logic<br/>(exponential backoff)"]
    ErrorType -->|"Provider Failure"| Fallback["Fallback Provider<br/>(switch LLM service)"]
    ErrorType -->|"Invalid Tool Args"| Rewrite["Rewrite Tool Call<br/>(prompt refinement)"]
    ErrorType -->|"Repeated Failure"| HITL["Human-in-the-Loop<br/>(escalation)"]
    
    Retry --> Success
    Fallback --> Success
    Rewrite --> Success
    HITL --> ManualReview["Manual Review<br/>& Resolution"]
```

Production agents require robust error handling:

**Retry Logic:** [10-ai-agents-production/README.md:50-51]() notes that request errors include API failures and failed tool calls. Implementing retries with exponential backoff handles transient failures without immediate escalation.

**Fallback Providers:** If LLM provider A is unavailable, switching to provider B maintains service availability. This requires multi-provider instrumentation and configuration.

**Self-Correction:** Agentic patterns like those in [05-agentic-rag/README.md:74-79]() enable agents to iterate and re-query when hitting dead ends, rewriting malformed database queries or trying alternative retrieval methods.

**Human-in-the-Loop:** [06-building-trustworthy-agents/README.md:156-182]() demonstrates using `TextMentionTermination("APPROVE")` in AutoGen to pause agent execution for human approval, providing circuit breakers for high-stakes scenarios.

**Sources:** [10-ai-agents-production/README.md:50-51](), [05-agentic-rag/README.md:74-79](), [06-building-trustworthy-agents/README.md:156-182]()

## Framework-Specific Production Support

### AutoGen Instrumentation

The course materials demonstrate AutoGen agent instrumentation patterns:

[10-ai-agents-production/README.md:60]() references the example notebook `10_autogen_evaluation.ipynb` which shows practical AutoGen instrumentation with OpenLit and Langfuse. The notebook provides working examples of:
- Automatic trace collection from AutoGen agent runs
- Span visualization in Langfuse dashboard
- Metric extraction (latency, cost, token counts)
- Evaluation score computation

**Sources:** [10-ai-agents-production/README.md:60](), [10-ai-agents-production/README.md:152-154]()

### Semantic Kernel Observability

Semantic Kernel supports observability through:

**Plugin Instrumentation:** [02-explore-agentic-frameworks/README.md:215-229]() shows the `@kernel_function` decorator pattern which enables automatic function call tracking when combined with OpenTelemetry instrumentation.

**AI Connector Tracing:** [02-explore-agentic-frameworks/README.md:402-434]() demonstrates `AzureChatCompletion` service integration which emits spans for LLM calls including token counts and latency data.

**Sources:** [02-explore-agentic-frameworks/README.md:215-229](), [02-explore-agentic-frameworks/README.md:402-434]()

### Azure AI Agent Service

[02-explore-agentic-frameworks/README.md:554-650]() describes Azure AI Agent Service as a fully managed platform with built-in observability:
- Thread-based conversation tracking
- Automatic logging of agent runs
- Integration with Azure AI Foundry monitoring

The service provides server-side tool calling and state management, reducing client-side instrumentation burden while maintaining trace visibility.

**Sources:** [02-explore-agentic-frameworks/README.md:554-650]()

## Deployment Checklist

Before deploying agents to production, validate these requirements:

**Observability:**
- [ ] OpenTelemetry instrumentation configured
- [ ] Trace collection endpoint verified
- [ ] Dashboard access for all team members
- [ ] Alerting rules defined for metric thresholds

**Evaluation:**
- [ ] Offline test dataset covering key scenarios
- [ ] Baseline accuracy metrics established
- [ ] User feedback collection mechanism implemented
- [ ] Automated evaluation pipeline configured

**Cost Management:**
- [ ] Token usage budgets defined
- [ ] Model selection strategy validated
- [ ] Caching implemented for common requests
- [ ] Cost alerting configured

**Reliability:**
- [ ] Error handling and retry logic implemented
- [ ] Fallback mechanisms tested
- [ ] Turn limiting and request throttling configured
- [ ] Security measures from [Building Trustworthy Agents](#6) applied

**Sources:** [10-ai-agents-production/README.md:1-60](), [06-building-trustworthy-agents/README.md:1-206]()

## Additional Resources

For hands-on practice with production agent deployment, see:
- [10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb]() - Complete AutoGen instrumentation example with Langfuse
- [Observability and Evaluation](#7.1) - Deep dive on metrics and monitoring pipelines
- [Workflow Orchestration](#7.2) - Production workflow patterns and state management
- [Building Trustworthy Agents](#6) - Security and safety best practices

**Sources:** [10-ai-agents-production/README.md:152-167]()

---

