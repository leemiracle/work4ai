<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 7 AI Agents · fetched 2026-11-13 -->

# AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/TabsComponent.tsx](components/TabsComponent.tsx)
- [img/agents/simple-dr-agent.png](img/agents/simple-dr-agent.png)
- [img/llama-1.png](img/llama-1.png)
- [middleware.js](middleware.js)
- [pages/_meta.en.json](pages/_meta.en.json)
- [pages/about.en.mdx](pages/about.en.mdx)
- [pages/agents/_meta.en.json](pages/agents/_meta.en.json)
- [pages/agents/context-engineering.en.mdx](pages/agents/context-engineering.en.mdx)
- [pages/applications/generating.en.mdx](pages/applications/generating.en.mdx)
- [pages/models/chatgpt.en.mdx](pages/models/chatgpt.en.mdx)
- [pages/models/collection.en.mdx](pages/models/collection.en.mdx)
- [pages/models/collection.zh.mdx](pages/models/collection.zh.mdx)
- [pages/models/gpt-4.en.mdx](pages/models/gpt-4.en.mdx)
- [pages/models/llama.en.mdx](pages/models/llama.en.mdx)
- [pages/papers.en.mdx](pages/papers.en.mdx)
- [pages/papers.pt.mdx](pages/papers.pt.mdx)
- [pages/readings.en.mdx](pages/readings.en.mdx)
- [pages/research/llm-agents.en.mdx](pages/research/llm-agents.en.mdx)
- [pages/research/rag.en.mdx](pages/research/rag.en.mdx)
- [pages/risks/biases.en.mdx](pages/risks/biases.en.mdx)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document covers the architecture, implementation, and applications of AI agents within the prompt engineering ecosystem. It provides technical guidance on building LLM-powered autonomous systems that can plan, use tools, and maintain memory to solve complex tasks.

For foundational prompt engineering techniques that power agent reasoning, see [Prompting Techniques](#3). For specific model implementations, see [LLM Models](#5). For security considerations when deploying agents, see [Risks & Mitigations](#9).

## What is an AI Agent?

An AI agent is an LLM-powered system designed to autonomously execute complex tasks through intelligent planning, tool utilization, and memory management. Unlike traditional LLMs that generate single responses, agents operate through iterative cycles of reasoning, action, and observation to achieve goals.

**Motivating Example**

Consider a complex health-related query:

> "How has the trend in the average daily calorie intake among adults changed over the last decade in the United States, and what impact might this have on obesity rates? Additionally, can you provide a graphical representation of the trend in obesity rates over this period?"

This question requires multiple capabilities:
- Breaking the task into subtasks (task decomposition)
- Accessing external data sources (search APIs, health databases)
- Executing code to generate visualizations (code interpreter)
- Maintaining state across multiple steps (memory)
- Planning the sequence of operations (planning module)

A simple LLM call or even a RAG system would be insufficient. An agent architecture provides the necessary framework to coordinate these capabilities.

**Agent Architecture Overview**

```mermaid
graph TB
    subgraph "User Interface"
        UR["User Request"]
    end
    
    subgraph "Agent Core"
        AB["Agent Brain<br/>(LLM Controller)"]
        PM["Planning Module"]
        MM["Memory Module"]
        TM["Tool Module"]
    end
    
    subgraph "External Environment"
        API["APIs & Services"]
        DB["Databases"]
        WEB["Web Search"]
        CODE["Code Interpreter"]
        FILES["File System"]
    end
    
    UR --> AB
    AB <--> PM
    AB <--> MM
    AB <--> TM
    TM --> API
    TM --> DB
    TM --> WEB
    TM --> CODE
    TM --> FILES
    
    PM --> AB
    MM --> AB
```

Sources: [pages/research/llm-agents.en.mdx:1-27](), [pages/research/llm-agents.en.mdx:28-44]()

## Core Components

### Agent Brain (LLM Controller)

The agent brain serves as the central coordinator, implemented through an LLM with specific prompt templates that define operational behavior, available tools, and reasoning patterns.

**Agent Controller Implementation Pattern**

```mermaid
graph LR
    subgraph "Agent Controller"
        PT["Prompt Template"]
        LLM["Language Model"]
        PC["Persona Config"]
    end
    
    subgraph "Input Processing"
        UR["User Request"]
        CTX["Context"]
        HIST["History"]
    end
    
    subgraph "Output Generation"
        TH["Thought"]
        ACT["Action"]
        OBS["Observation"]
    end
    
    UR --> PT
    CTX --> PT
    HIST --> PT
    PT --> LLM
    PC --> LLM
    LLM --> TH
    LLM --> ACT
    LLM --> OBS
```

Sources: [pages/research/llm-agents.en.mdx:39-44]()

### Planning Module

The planning module implements task decomposition strategies, enabling agents to break complex problems into manageable subtasks.

**Planning Strategies Implementation**

```mermaid
graph TD
    subgraph "Planning Without Feedback"
        COT["Chain of Thought<br/>Single-path reasoning"]
        TOT["Tree of Thoughts<br/>Multi-path exploration"]
    end
    
    subgraph "Planning With Feedback"
        REACT["ReAct Framework<br/>Thought-Action-Observation"]
        REFL["Reflexion<br/>Self-reflection mechanism"]
    end
    
    subgraph "Implementation Components"
        TD["Task Decomposition"]
        SP["Step Planning"]
        FB["Feedback Loop"]
    end
    
    COT --> TD
    TOT --> SP
    REACT --> FB
    REFL --> FB
    TD --> SP
    SP --> FB
```

**Planning Techniques Overview**

| Technique | Type | Description | Use Case |
|-----------|------|-------------|----------|
| Chain-of-Thought (CoT) | Single-path | Sequential reasoning steps | Simple decomposition |
| Tree of Thoughts (ToT) | Multi-path | Explores multiple reasoning paths | Complex problem solving |
| ReAct | Feedback-based | Interleaves reasoning with actions | Interactive tasks |
| Reflexion | Feedback-based | Self-reflection and refinement | Iterative improvement |

Sources: [pages/research/llm-agents.en.mdx:46-59]()

### Memory Systems

Agents implement dual memory architectures to maintain context and learn from experiences.

**Memory Architecture**

```mermaid
graph TB
    subgraph "Short-term Memory"
        ICL["In-Context Learning"]
        WM["Working Memory Buffer"]
        CS["Current Session"]
    end
    
    subgraph "Long-term Memory"
        VS["Vector Store"]
        KB["Knowledge Base"]
        EXP["Experience Cache"]
    end
    
    subgraph "Memory Formats"
        NL["Natural Language"]
        EMB["Embeddings"]
        DB["Database Records"]
        LIST["Structured Lists"]
    end
    
    ICL --> WM
    WM --> CS
    VS --> KB
    KB --> EXP
    
    CS -.-> VS
    EXP -.-> WM
    
    NL --> ICL
    EMB --> VS
    DB --> KB
    LIST --> EXP
```

**Memory Types and Implementations**

| Memory Type | Implementation | Storage Format | Use Case |
|-------------|----------------|----------------|----------|
| Short-term | In-context learning | Natural language | Current session context |
| Long-term | Vector store | Embeddings | Historical knowledge retrieval |
| Hybrid | Combined approach | Key-value pairs (GITM) | Complex state management |

Notable implementation: Ghost in the Minecraft (GITM) uses key-value structures where keys are natural language and values are embedding vectors.

Sources: [pages/research/llm-agents.en.mdx:74-83]()

### Tool Integration

Agents interact with external systems through standardized tool interfaces, enabling capabilities beyond text generation.

**Tool Integration Patterns**

```mermaid
graph LR
    subgraph "Tool Categories"
        COMP["Code Interpreter"]
        SEARCH["Web Search"]
        CALC["Calculator"]
        IMG["Image Generation"]
        API["External APIs"]
    end
    
    subgraph "Integration Methods"
        MRKL["MRKL Framework"]
        TOOL["Toolformer"]
        FUNC["Function Calling"]
        HGT["HuggingGPT"]
    end
    
    subgraph "Tool Interface"
        DEF["Tool Definition"]
        EXEC["Execution Engine"]
        RET["Result Handler"]
    end
    
    COMP --> MRKL
    SEARCH --> TOOL
    CALC --> FUNC
    IMG --> HGT
    API --> FUNC
    
    MRKL --> DEF
    TOOL --> EXEC
    FUNC --> RET
    HGT --> EXEC
```

**Tool Integration Approaches**

| Framework | Year | Key Feature |
|-----------|------|-------------|
| MRKL | 2022 | Combines LLMs with expert modules (symbolic + neural) |
| Toolformer | 2023 | Fine-tunes LLMs to use external tool APIs |
| Function Calling | 2023 | Native API support for tool definition and invocation |
| HuggingGPT | 2023 | Uses LLM as task planner to connect AI models |

Sources: [pages/research/llm-agents.en.mdx:85-97]()

## Agent Frameworks and Tools

The agent ecosystem includes multiple frameworks and tools for building LLM-powered autonomous systems. While this guide doesn't include implementations of these frameworks, they represent important architectural patterns in the agent space.

**Framework Categories and Examples**

| Category | Examples | Key Capabilities |
|----------|----------|------------------|
| Multi-Agent | LangChain, AutoGen, crewAI | Orchestration, conversation management |
| Task-Specific | AutoGPT, GPT Engineer, GPT Researcher | Autonomous task execution |
| Tool Integration | ToolBench, BMTools, Gorilla | External API/tool connectivity |
| Development | OpenAgents, Langroid, Phidata | Agent building and testing |

**Common Architectural Patterns**

```mermaid
graph TB
    subgraph "Agent Framework Pattern"
        CORE["Agent Core"]
        MEM["Memory System"]
        TOOL["Tool Interface"]
        PLAN["Planning Module"]
    end
    
    subgraph "Execution Flow"
        INIT["Initialize Agent"]
        LOOP["Agent Loop"]
        EXEC["Execute Action"]
        OBS["Observe Result"]
    end
    
    subgraph "External Systems"
        API["APIs"]
        DB["Databases"]
        MODELS["Other Models"]
    end
    
    CORE --> MEM
    CORE --> TOOL
    CORE --> PLAN
    
    INIT --> LOOP
    LOOP --> EXEC
    EXEC --> OBS
    OBS --> LOOP
    
    TOOL --> API
    TOOL --> DB
    TOOL --> MODELS
```

Sources: [pages/research/llm-agents.en.mdx:128-144]()

## Agent Applications

### Domain-Specific Agent Applications

**Notable Agent Systems by Domain**

| Domain | Agent System | Key Capability | Reference |
|--------|--------------|----------------|-----------|
| Chemistry | ChemCrow | Synthesis planning, drug discovery | [pages/research/llm-agents.en.mdx:113]() |
| Biology | Boiko et al. | Automated experiment design/execution | [pages/research/llm-agents.en.mdx:114]() |
| Mathematics | Math Agents | Problem discovery and proof generation | [pages/research/llm-agents.en.mdx:115]() |
| Education | EduChat, CodeHelp | Personalized tutoring and assistance | [pages/research/llm-agents.en.mdx:115]() |
| Software | ChatDev, MetaGPT | Collaborative software development | [pages/research/llm-agents.en.mdx:116]() |
| Social Science | Generative Agents | Human behavior simulation | [pages/research/llm-agents.en.mdx:110]() |
| Economics | Horton (2023) | Economic behavior modeling | [pages/research/llm-agents.en.mdx:109]() |
| Legal | Blind Judgement | Judicial decision prediction | [pages/research/llm-agents.en.mdx:111]() |
| Mental Health | Ma et al. (2023) | Conversational support | [pages/research/llm-agents.en.mdx:108]() |

**Agent Application Architecture**

```mermaid
graph TB
    subgraph "Scientific Domains"
        SCI["Scientific Research"]
        CHEM["Chemistry/Biology"]
        MATH["Mathematics"]
    end
    
    subgraph "Social/Business Domains"
        SOC["Social Simulation"]
        EDU["Education"]
        BIZ["Business/Legal"]
    end
    
    subgraph "Technical Domains"
        SOFT["Software Development"]
        DATA["Data Analysis"]
        SYS["System Administration"]
    end
    
    subgraph "Core Capabilities"
        PLAN["Task Planning"]
        TOOL["Tool Usage"]
        MEM["State Management"]
    end
    
    SCI --> PLAN
    CHEM --> TOOL
    MATH --> PLAN
    
    SOC --> MEM
    EDU --> PLAN
    BIZ --> TOOL
    
    SOFT --> TOOL
    DATA --> PLAN
    SYS --> TOOL
```

Sources: [pages/research/llm-agents.en.mdx:104-122]()

## Agent Evaluation

### Evaluation Methodologies

**Evaluation Dimensions**

| Dimension | Metrics | Measurement Approach |
|-----------|---------|---------------------|
| Utility | Task success rate, efficiency | Protocol-based testing |
| Believability | Human similarity, naturalness | Turing test, human evaluation |
| Specialization | Domain-specific accuracy | Expert annotation |
| Capability | Tool usage, reasoning quality | Metrics-based analysis |

**Notable Agent Benchmarks**

| Benchmark | Focus Area | Key Features |
|-----------|------------|--------------|
| AgentBench | Multi-domain tasks | OS, database, knowledge graph interaction |
| WebArena | Web navigation | Realistic website interaction tasks |
| ToolBench | Tool usage | 16,000+ API calls across domains |
| ALFWorld | Embodied tasks | Text-based game environments |
| SocKET | Social intelligence | Social reasoning evaluation |

Sources: [pages/research/llm-agents.en.mdx:145-157]()

## Implementation Patterns

### ReAct Agent Pattern

The ReAct (Reasoning + Acting) pattern implements iterative thought-action-observation cycles for interactive task solving.

**ReAct Execution Pattern**

```mermaid
graph TD
    subgraph "ReAct Cycle N times"
        T["Thought:<br/>Reasoning about next step"]
        A["Action:<br/>Execute tool/operation"]
        O["Observation:<br/>Environment feedback"]
    end
    
    subgraph "Control Flow"
        Q["Question/Task"]
        LOOP["Repeat Cycle"]
        FINAL["Final Answer"]
    end
    
    Q --> T
    T --> A
    A --> O
    O --> LOOP
    LOOP --> T
    LOOP --> FINAL
    
    T -.Sufficient info.-> FINAL
```

**ReAct Example: Question Answering**

The ReAct framework combines reasoning and acting for tasks like question answering. Each iteration includes:

1. **Thought**: "I need to search for information about X"
2. **Action**: Search[X]
3. **Observation**: "Search results show..."

This cycle repeats until sufficient information is gathered to answer the question.

For detailed ReAct prompting techniques, see [ReAct Prompting](https://www.promptingguide.ai/techniques/react).

Sources: [pages/research/llm-agents.en.mdx:55-59]()

### Function Calling Integration

Modern agents leverage structured function calling for precise tool interaction. This approach enables LLMs to intelligently select and invoke external functions based on natural language descriptions.

**Function Calling Workflow**

```mermaid
graph LR
    subgraph "Tool Definition"
        SCHEMA["Function Schema:<br/>name, parameters"]
        DESC["Description:<br/>capabilities"]
    end
    
    subgraph "LLM Decision"
        PROMPT["Function-aware Prompt"]
        SELECT["Tool Selection"]
        ARGS["Argument Generation"]
    end
    
    subgraph "Execution"
        CALL["Function Call"]
        RESULT["Result"]
        CONTEXT["Add to Context"]
    end
    
    SCHEMA --> PROMPT
    DESC --> PROMPT
    PROMPT --> SELECT
    SELECT --> ARGS
    ARGS --> CALL
    CALL --> RESULT
    RESULT --> CONTEXT
    CONTEXT -.-> PROMPT
```

**Function Calling Frameworks**

| Framework | Approach | Key Feature |
|-----------|----------|-------------|
| MRKL (2022) | Modular expert combination | Symbolic + neural modules |
| Toolformer (2023) | Fine-tuned API usage | Self-supervised learning |
| Function Calling (2023) | Native model support | JSON schema definitions |
| HuggingGPT (2023) | Model as planner | Connects multiple AI models |

For practical implementation, see [Function Calling Applications](https://www.promptingguide.ai/applications/function_calling).

Sources: [pages/research/llm-agents.en.mdx:85-97]()

## Challenges and Limitations

### Technical Challenges

**Agent Reliability Issues**

```mermaid
graph TB
    subgraph "Planning Challenges"
        LTP["Long-term Planning"]
        CL["Context Length"]
        ER["Error Recovery"]
    end
    
    subgraph "Alignment Issues"
        HV["Human Values"]
        RB["Role Boundary"]
        PR["Prompt Robustness"]
    end
    
    subgraph "Performance Issues"
        EFF["Efficiency"]
        COST["Cost Management"]
        SCALE["Scalability"]
    end
    
    LTP --> CL
    CL --> ER
    
    HV --> RB
    RB --> PR
    
    EFF --> COST
    COST --> SCALE
```

### Mitigation Strategies

**Agent Safety Framework**

```mermaid
graph LR
    subgraph "Safety Measures"
        VAL["Input Validation"]
        SAND["Sandboxing"]
        MON["Monitoring"]
    end
    
    subgraph "Reliability Improvements"
        TEST["Testing Protocols"]
        FALL["Fallback Mechanisms"]
        AUDIT["Audit Trails"]
    end
    
    subgraph "Human Oversight"
        REV["Human Review"]
        INTER["Intervention Points"]
        CONT["Control Mechanisms"]
    end
    
    VAL --> TEST
    SAND --> FALL
    MON --> AUDIT
    
    TEST --> REV
    FALL --> INTER
    AUDIT --> CONT
```

Sources: [pages/research/llm-agents.en.mdx:159-168]()

## Integration with Prompt Engineering

Agents heavily rely on advanced prompting techniques for effective operation.

**Prompt Engineering in Agents**

```mermaid
graph TB
    subgraph "Core Techniques"
        ZS["Zero-shot Prompting"]
        FS["Few-shot Prompting"]
        COT["Chain-of-Thought"]
    end
    
    subgraph "Agent-Specific Patterns"
        REACT["ReAct Prompting"]
        PLAN["Planning Prompts"]
        TOOL_P["Tool Selection Prompts"]
    end
    
    subgraph "Advanced Methods"
        RAG["RAG Integration"]
        SC["Self-Consistency"]
        TOT_A["Tree of Thoughts"]
    end
    
    ZS --> REACT
    FS --> PLAN
    COT --> TOOL_P
    
    REACT --> RAG
    PLAN --> SC
    TOOL_P --> TOT_A
```

Sources: [pages/research/llm-agents.en.mdx:1-8](), [pages/guides/optimizing-prompts.en.mdx:26-36]()

AI agents represent a significant evolution in LLM applications, enabling autonomous task execution through sophisticated planning, tool integration, and memory management. Successful agent implementation requires careful consideration of architecture, evaluation methods, and safety measures to ensure reliable and beneficial operation.

---

