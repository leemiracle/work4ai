<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 6 Building Trustworthy Agents · fetched 2026-11-13 -->

# Building Trustworthy Agents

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
- [06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [translations/hi/.co-op-translator.json](translations/hi/.co-op-translator.json)
- [translations/hi/06-building-trustworthy-agents/README.md](translations/hi/06-building-trustworthy-agents/README.md)
- [translations/hi/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/hi/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/hi/13-agent-memory/README.md](translations/hi/13-agent-memory/README.md)
- [translations/hi/README.md](translations/hi/README.md)
- [translations/ja/.co-op-translator.json](translations/ja/.co-op-translator.json)
- [translations/ja/06-building-trustworthy-agents/README.md](translations/ja/06-building-trustworthy-agents/README.md)
- [translations/ja/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/ja/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/ja/13-agent-memory/README.md](translations/ja/13-agent-memory/README.md)
- [translations/ja/README.md](translations/ja/README.md)
- [translations/ko/.co-op-translator.json](translations/ko/.co-op-translator.json)
- [translations/ko/06-building-trustworthy-agents/README.md](translations/ko/06-building-trustworthy-agents/README.md)
- [translations/ko/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/ko/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/ko/13-agent-memory/README.md](translations/ko/13-agent-memory/README.md)
- [translations/ko/README.md](translations/ko/README.md)

</details>



## Purpose and Scope

This document covers security, safety, and trust mechanisms for AI agent systems. It details the threat model, defense-in-depth strategies, and implementation patterns for building agents that are safe, secure, and reliable in production environments.

For information about deployment monitoring and cost management, see [Production Deployment](#7). For multi-agent coordination patterns that include safety termination, see [Multi-Agent Patterns](#4.4). For tool access control, see [Tool Use Pattern](#4.1).

---

## System Message Framework

A robust system message (also called system prompt) is the foundational security control for AI agents. Unlike simple applications, agents require highly specific instructions that constrain behavior while enabling task completion.

### Meta-Prompting Architecture

The System Message Framework uses a meta-prompt approach where an LLM generates optimized system prompts for target agents. This provides scalability and consistency across multiple agents.

```mermaid
graph TB
    Developer["Developer Input<br/>(role, responsibilities, constraints)"]
    MetaPrompt["Meta System Message<br/>Expert at creating AI agent instructions"]
    LLM["LLM (gpt-4o)"]
    BasicPrompt["Basic Agent Description"]
    OptimizedPrompt["Optimized System Prompt<br/>(structured, detailed)"]
    Agent["Target Agent<br/>(e.g., Travel Agent)"]
    
    Developer --> BasicPrompt
    Developer --> MetaPrompt
    MetaPrompt --> LLM
    BasicPrompt --> LLM
    LLM --> OptimizedPrompt
    OptimizedPrompt --> Agent
```

**System Message Framework Process**

Sources: [06-building-trustworthy-agents/README.md:28-118]()

### Implementation Pattern

The framework follows four steps:

1. **Create Meta System Message**: Define an LLM as an expert prompt engineer.
2. **Create Basic Prompt**: Describe the agent's role and responsibilities.
3. **Generate Optimized Prompt**: Pass both through the LLM.
4. **Iterate and Improve**: Refine based on testing.

Example implementation:

[06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb:164-182]() demonstrates the pattern using `AssistantAgent` with structured instructions generated via this framework.

The meta prompt instructs: *"You are an expert at creating AI agent assistants. You will be provided a company name, role, responsibilities and other information that you will use to provide a system prompt for."* [06-building-trustworthy-agents/README.md:43-48]()

The generated output includes:
- Objective and role definition
- Key responsibilities breakdown
- Tone and style guidelines
- User interaction instructions
- Additional notes on policies and updates

Sources: [06-building-trustworthy-agents/README.md:28-118](), [06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb:1-154]()

---

## Threat Model and Defense-in-Depth

AI agents face unique security challenges because they autonomously interact with tools, data sources, and external systems. The threat model identifies five primary attack vectors.

### Threat Categories

```mermaid
graph LR
    subgraph Threats
        T1["T1: Prompt Injection<br/>Task Manipulation"]
        T2["T2: Unauthorized Access<br/>Critical Systems"]
        T3["T3: Resource Exhaustion<br/>Service Overload"]
        T4["T4: Data Poisoning<br/>Knowledge Base Corruption"]
        T5["T5: Cascading Errors<br/>Multi-Agent Failures"]
    end
    
    subgraph Attack_Vectors
        T1 --> V1["Malicious prompts<br/>override instructions"]
        T2 --> V2["Agents access<br/>sensitive APIs"]
        T3 --> V3["Infinite loops,<br/>excessive LLM calls"]
        T4 --> V4["Corrupted RAG data<br/>leads to bad outputs"]
        T5 --> V5["Error propagation<br/>across agent network"]
    end
```

**Five Primary Threat Categories for AI Agents**

Sources: [06-building-trustworthy-agents/README.md:120-154]()

### Threat Descriptions and Mitigations

| Threat | Description | Primary Mitigations |
|--------|-------------|---------------------|
| **Task and Instruction Manipulation** | Attackers change agent goals through prompt injection | Input validation, turn limiting, system message constraints |
| **Access to Critical Systems** | Compromise of agent-to-service communication | Need-only access, authentication, human approval gates |
| **Resource and Service Overloading** | High-volume requests cause system failures or costs | Rate limiting, turn limiting, request throttling |
| **Knowledge Base Poisoning** | Corrupted data in RAG systems leads to biased outputs | Data verification, source validation, regular audits |
| **Cascading Errors** | Failures propagate through multi-agent systems | Sandboxing, retry logic, fallback mechanisms |

Sources: [06-building-trustworthy-agents/README.md:126-154]()

---

## Defense-in-Depth Architecture

Security controls are organized into five layers, ensuring no single point of failure.

```mermaid
graph TB
    subgraph Design_Phase
        SystemMsg["System Message Framework<br/>Meta-prompt generation"]
        Metaprompt["Metaprompting<br/>LLM-optimized instructions"]
    end
    
    subgraph Runtime_Controls
        InputVal["Input Validation<br/>Content filtering"]
        TurnLimit["Turn Limiting<br/>Max iterations"]
        RateLimit["Rate Limiting<br/>Request throttling"]
        Auth["Authentication<br/>Access control"]
    end
    
    subgraph Data_Controls
        NeedOnly["Need-Only Access<br/>Least privilege"]
        DataVerify["Data Verification<br/>Source validation"]
        Sandboxing["Sandboxed Execution<br/>Isolated containers"]
    end
    
    subgraph Human_Oversight
        HITL["Human-in-the-Loop<br/>Approval gates"]
        Feedback["User Feedback<br/>Thumbs up/down"]
        Termination["TextMentionTermination<br/>Manual stop conditions"]
    end
    
    subgraph Observability
        Logging["Structured Logging<br/>Audit trails"]
        Monitoring["Real-time Monitoring<br/>Anomaly detection"]
        Eval["Automated Evaluation<br/>LLM-as-Judge"]
    end
    
    Design_Phase --> Runtime_Controls
    Runtime_Controls --> Data_Controls
    Data_Controls --> Human_Oversight
    Human_Oversight --> Observability
```

**Five-Layer Defense-in-Depth Security Architecture**

Sources: [06-building-trustworthy-agents/README.md:120-186]()

### Layer 1: Design Phase Controls

**System Message Framework**: Proactive security through well-designed instructions that embed constraints before deployment. [06-building-trustworthy-agents/README.md:27-35]()

**Metaprompting**: Uses LLMs to optimize prompts for clarity and constraint adherence, reducing attack surface. [06-building-trustworthy-agents/README.md:37-49]()

Sources: [06-building-trustworthy-agents/README.md:28-118]()

### Layer 2: Runtime Controls

**Input Validation**: Filters malicious prompts before they reach the LLM. Content safety services detect prompt injection attempts. [06-building-trustworthy-agents/README.md:130-131]()

**Turn Limiting**: Prevents infinite loops by setting maximum conversation turns. Example from the framework:
[06-building-trustworthy-agents/README.md:130-131]()

**Rate Limiting**: Throttles requests to prevent resource exhaustion attacks. [06-building-trustworthy-agents/README.md:144-145]()

**Authentication**: Controls which agents can access which tools and services. The codebase uses `AzureCliCredential` and `AzureAIProjectAgentProvider` for secure access. [02-explore-agentic-frameworks/README.md:87-92]()

Sources: [06-building-trustworthy-agents/README.md:126-154](), [06-building-trustworthy-agents/README.md:164-182]()

### Layer 3: Data Controls

**Need-Only Access**: Implements least privilege for tool invocation. Agents only get credentials for required services. [06-building-trustworthy-agents/README.md:138-139]()

**Data Verification**: Validates retrieved information before ingestion. Particularly important for RAG systems to prevent poisoning. [06-building-trustworthy-agents/README.md:150-151]()

**Sandboxed Execution**: Isolates agent execution to prevent direct system attacks. [06-building-trustworthy-agents/README.md:154-155]()

Example from tool use security considerations: Database connections should be read-only. For SQLite or Azure SQL, the app should be assigned a `SELECT`-only role to prevent SQL injection damage. [04-tool-use/README.md:35-36]()

Sources: [06-building-trustworthy-agents/README.md:126-154](), [04-tool-use/README.md:31-40]()

### Layer 4: Human Oversight

**Human-in-the-Loop (HITL)**: Critical safety layer where agents pause for human approval before executing sensitive operations. [06-building-trustworthy-agents/README.md:157-162]()

**Feedback Mechanisms**: Thumbs-up/down ratings flag problematic responses for review. [10-ai-agents-production/README.md:53-54]()

**Termination Conditions**: Manual circuit breakers allow humans to stop agent execution. [06-building-trustworthy-agents/README.md:168-172]()

Sources: [06-building-trustworthy-agents/README.md:156-182](), [08-multi-agent/README.md:63-64]()

### Layer 5: Observability

**Structured Logging**: All security controls feed into audit trails for forensic analysis. [10-ai-agents-production/README.md:38-39]()

**Real-time Monitoring**: Detects anomalies like sudden cost spikes or error rate increases. [10-ai-agents-production/README.md:47-52]()

**Automated Evaluation**: LLM-as-Judge provides quality gates to catch harmful outputs. [10-ai-agents-production/README.md:59-60]()

Sources: [06-building-trustworthy-agents/README.md:120-186](), [10-ai-agents-production/README.md:40-60]()

---

## Human-in-the-Loop Pattern

HITL creates a flow where users provide feedback, approval, or termination during agent execution. Users act as agents in a multi-agent system.

### Architecture

```mermaid
sequenceDiagram
    participant User
    participant UserProxyAgent
    participant AssistantAgent
    participant LLM["LLM<br/>(gpt-4o-mini)"]
    participant TerminationCondition["TextMentionTermination"]
    
    User->>UserProxyAgent: input() from console
    UserProxyAgent->>AssistantAgent: Task message
    AssistantAgent->>LLM: Generate response
    LLM-->>AssistantAgent: Response content
    AssistantAgent->>UserProxyAgent: Deliver response
    UserProxyAgent->>User: Display output
    User->>UserProxyAgent: Review and input
    
    alt User approves
        UserProxyAgent->>TerminationCondition: Check for "APPROVE"
        TerminationCondition-->>UserProxyAgent: Termination met
        UserProxyAgent->>AssistantAgent: End conversation
    else User continues
        UserProxyAgent->>AssistantAgent: Continue task
    end
```

**Human-in-the-Loop Execution Flow with TextMentionTermination**

Sources: [06-building-trustworthy-agents/README.md:156-182]()

### Implementation with Microsoft Agent Framework

The HITL pattern uses `UserProxyAgent` with `input_func=input` to capture human feedback and `TextMentionTermination` to detect approval keywords:

```python
# Create the agents
model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
assistant = AssistantAgent("assistant", model_client=model_client)
user_proxy = UserProxyAgent("user_proxy", input_func=input)

# Create termination condition
termination = TextMentionTermination("APPROVE")

# Create the team
team = RoundRobinGroupChat([assistant, user_proxy], termination_condition=termination)

# Run with streaming output
stream = team.run_stream(task="Write a 4-line poem about the ocean.")
await Console(stream)
```

Key components:
- `UserProxyAgent`: Represents the human in the agent network. [06-building-trustworthy-agents/README.md:167-168]()
- `input_func=input`: Captures console input from human. [06-building-trustworthy-agents/README.md:167-168]()
- `TextMentionTermination("APPROVE")`: Stops execution when human types "APPROVE". [06-building-trustworthy-agents/README.md:170-171]()
- `RoundRobinGroupChat`: Alternates between assistant and human. [06-building-trustworthy-agents/README.md:174-175]()

Sources: [06-building-trustworthy-agents/README.md:164-182]()

---

## Cryptographic Receipts for Agent Auditability

For high-stakes environments, agents can generate tamper-evident audit trails using cryptographic signatures. This ensures that every action taken by an agent can be verified for integrity and attribution.

For details, see [Cryptographic Receipts for Agent Auditability](#6.1).

---

## Security Controls by Threat

Each threat maps to multiple mitigations, ensuring defense-in-depth:

```mermaid
graph TB
    T1["Prompt Injection"]
    T2["Unauthorized Access"]
    T3["Resource Exhaustion"]
    T4["Data Poisoning"]
    T5["Cascading Errors"]
    
    SystemMsg["System Message<br/>Framework"]
    InputVal["Input Validation"]
    HITL["Human-in-the-Loop"]
    NeedOnly["Need-Only Access"]
    Auth["Authentication"]
    TurnLimit["Turn Limiting"]
    RateLimit["Rate Limiting"]
    Monitoring["Monitoring"]
    DataVerify["Data Verification"]
    Eval["Automated Evaluation"]
    Sandboxing["Sandboxing"]
    Logging["Logging"]
    
    T1 --> SystemMsg
    T1 --> InputVal
    T1 --> HITL
    
    T2 --> NeedOnly
    T2 --> Auth
    T2 --> HITL
    
    T3 --> TurnLimit
    T3 --> RateLimit
    T3 --> Monitoring
    
    T4 --> DataVerify
    T4 --> Eval
    
    T5 --> Sandboxing
    T5 --> HITL
    T5 --> Monitoring
    
    SystemMsg --> Logging
    InputVal --> Logging
    HITL --> Logging
    
    Monitoring --> Feedback["User Feedback"]
    Eval --> Feedback
```

**Threat-to-Mitigation Mapping Showing Multiple Defenses per Threat**

Sources: [06-building-trustworthy-agents/README.md:120-186]()

---

## Security Best Practices

### Environment Setup

**Authentication Methods**:
- Azure AI Foundry (enterprise): `AzureCliCredential` for keyless authentication. [00-course-setup/README.md:168-175]()
- Avoid hardcoded API keys.

**Credential Management**:
```python
from azure.identity import AzureCliCredential
```

Sources: [00-course-setup/README.md:125-182]()

### Tool Access Control

Implement least privilege:

| Tool Type | Access Control |
|-----------|---------------|
| Database queries | Read-only role (`SELECT` only) |
| External APIs | Rate-limited tokens |
| Code execution | Containerized runtime |

Sources: [04-tool-use/README.md:31-40]()

### Monitoring and Evaluation

Observability tools track security metrics:

**Key Metrics**:
- Request errors (failed API calls, rejected prompts). [10-ai-agents-production/README.md:51-52]()
- User feedback (explicit thumbs-up/down ratings). [10-ai-agents-production/README.md:53-54]()
- Automated evaluation scores (LLM-as-Judge for harmful content). [10-ai-agents-production/README.md:59-60]()
- Cost anomalies (sudden spikes indicate abuse). [10-ai-agents-production/README.md:49-50]()

**Implementation**: Use `OpenTelemetry` instrumentation to capture traces and spans. [10-ai-agents-production/README.md:67-69]()

Sources: [10-ai-agents-production/README.md:40-78]()

### Continuous Improvement Loop

```mermaid
graph LR
    Offline["Offline Evaluation<br/>Test datasets"]
    Deploy["Deploy to Production"]
    Online["Online Monitoring<br/>Real user traffic"]
    Collect["Collect Failure Cases"]
    Refine["Refine System Message<br/>& Tool Access"]
    
    Offline --> Deploy
    Deploy --> Online
    Online --> Collect
    Collect --> Refine
    Refine --> Offline
```

**Security Improvement Cycle Using Production Insights**

The loop ensures that production security incidents inform offline testing and system message refinement. [10-ai-agents-production/README.md:39-40]()

Sources: [10-ai-agents-production/README.md:32-40]()

---

