<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2 · page 2 Model Architecture · fetched 2026-12-14 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the architectural design of MiniMax-M2, a Mixture-of-Experts (MoE) language model with 230 billion total parameters and 10 billion active parameters per forward pass. It covers the parameter distribution strategy, the "Mini for Max" design philosophy, and the core architectural features that enable efficient inference for coding and agentic workflows.

For detailed explanations of specific components, see:
- [Mixture-of-Experts Design](#2.1) for technical details on the MoE architecture and parameter routing
- [Interleaved Thinking System](#2.2) for the `
[External response visible to user]
```

**Critical Architectural Requirement:**

The interleaved thinking system requires preservation of `<think>` tags in message history. Removing these tags degrades model performance because:
- The model was trained with thinking content in context
- Routing decisions and expert selection depend on the full reasoning chain
- The model uses thinking content to maintain coherent long-horizon reasoning

This requirement is enforced at the infrastructure level through:
- **Parser configuration**: `reasoning-parser: minimax-append-think` or `minimax_m2_append_think`
- **Message format validation**: Thinking content must be preserved in assistant turns
- **Deployment configuration**: Both SGLang and vLLM require reasoning parser setup

For detailed implementation requirements, see [Interleaved Thinking System](#2.2) and [Message Format Requirements](#8.2).

### 2. Tool Calling Architecture

The model includes native XML-based tool calling capabilities with structured output generation.

**Tool Call Format:**
```xml
<minimax:tool_call>
<invoke name="function_name">
<parameter name="param1">value1</parameter>
<parameter name="param2">value2</parameter>
</invoke>
</minimax:tool_call>
```

This architecture requires:
- **Parser configuration**: `tool-call-parser: minimax-m2` or `minimax_m2`
- **Schema definition**: Tools defined using JSON Schema in prompts
- **Structured parsing**: Built-in or manual parsing of XML output

For complete tool calling specifications, see [Tool Calling System](#7).

```mermaid
graph TB
    subgraph InferenceEngine["Inference Engine Configuration"]
        SGLang["SGLang Server"]
        vLLM["vLLM Server"]
    end
    
    subgraph ParserConfigs["Parser Configurations"]
        TCParser["tool-call-parser:<br/>minimax-m2 or minimax_m2"]
        RParser["reasoning-parser:<br/>minimax-append-think or<br/>minimax_m2_append_think"]
    end
    
    subgraph ModelOutput["Model Output Processing"]
        ThinkTags["&lt;think&gt;...&lt;/think&gt;<br/>Reasoning content"]
        ToolTags["&lt;minimax:tool_call&gt;<br/>Tool invocations"]
        Response["User-visible response"]
    end
    
    subgraph HistoryManagement["Message History"]
        Preserve["MUST preserve thinking tags"]
        Format["Original format required"]
    end
    
    SGLang --> TCParser
    SGLang --> RParser
    vLLM --> TCParser
    vLLM --> RParser
    
    RParser --> ThinkTags
    TCParser --> ToolTags
    
    ThinkTags --> Response
    ToolTags -.->|"Optional"| Response
    
    ThinkTags --> Preserve
    Preserve --> Format
```

**Diagram: Architectural Feature Processing Pipeline**

Sources: [README.md:162](), [README.md:164-166]()

---

## Deployment and Hardware Mapping

The MoE architecture enables flexible deployment configurations based on available hardware:

| Configuration | GPU Requirement | Context Window | Parallelism Strategy | Model Identifier |
|---------------|-----------------|----------------|----------------------|------------------|
| 4-GPU Setup | 4x 96GB | 400K tokens | `tp-size=4` (SGLang)<br/>`tensor-parallel-size=4` (vLLM) | `MiniMaxAI/MiniMax-M2` |
| 8-GPU Setup | 8x 144GB | 3M tokens | `tp-size=8, ep-size=8` (SGLang)<br/>`tensor-parallel-size=8` + expert-parallel (vLLM) | `MiniMaxAI/MiniMax-M2` |

The expert parallelism (`ep-size` in SGLang, expert-parallel in vLLM) distributes expert parameters across GPUs, enabling extended context windows without loading all 230B parameters on each device.

**Model Storage Requirements:**
- **HuggingFace weights**: ~220GB
- **Runtime cache** (for 1M tokens): ~240GB

```mermaid
graph TB
    subgraph ModelWeights["Model: MiniMaxAI/MiniMax-M2"]
        Total["230B Parameters<br/>~220GB on disk"]
    end
    
    subgraph Config4GPU["4-GPU Configuration"]
        GPU1["GPU 0<br/>Tensor parallel rank 0"]
        GPU2["GPU 1<br/>Tensor parallel rank 1"]
        GPU3["GPU 2<br/>Tensor parallel rank 2"]
        GPU4["GPU 3<br/>Tensor parallel rank 3"]
        
        TP4["Tensor Parallelism<br/>tp-size=4"]
    end
    
    subgraph Config8GPU["8-GPU Configuration"]
        GPU5["GPU 0-7<br/>Tensor + Expert Parallel"]
        EP8["Expert Parallelism<br/>ep-size=8"]
        TP8["Tensor Parallelism<br/>tp-size=8"]
    end
    
    Total --> TP4
    TP4 --> GPU1
    TP4 --> GPU2
    TP4 --> GPU3
    TP4 --> GPU4
    
    Total --> EP8
    Total --> TP8
    EP8 --> GPU5
    TP8 --> GPU5
    
    GPU1 -.->|"400K context"| Context4["Context Window: 400K"]
    GPU5 -.->|"3M context"| Context8["Context Window: 3M"]
```

**Diagram: Hardware Deployment Configurations**

Sources: [README.md:149-157]()

---

## Recommended Inference Parameters

The architecture is optimized for the following sampling parameters:

| Parameter | Recommended Value | Purpose |
|-----------|------------------|---------|
| `temperature` | 1.0 | Balanced exploration for coding and reasoning |
| `top_p` | 0.95 | Nucleus sampling threshold |
| `top_k` | 40 | Top-k filtering for candidate tokens |

These parameters are architecture-specific recommendations based on the model's training configuration and are referenced in deployment guides for both SGLang and vLLM.

Sources: [README.md:160]()

---

## Design Trade-offs Summary

The MiniMax-M2 architecture makes specific trade-offs to optimize for interactive, agentic workflows:

**Optimized For:**
- Fast inference latency (10B active parameters)
- High throughput (efficient batch processing)
- Lower cost per request (reduced compute)
- Responsive feedback loops (compile-test, browse-retrieve cycles)
- Long context handling (up to 3M tokens with 8-GPU setup)

**Trade-offs Made:**
- Fixed activation pattern (10B per token, no dynamic scaling)
- Requires expert parallelism for maximum context (8-GPU minimum)
- Mandatory thinking tag preservation (architectural constraint)
- Specific parser configurations (deployment complexity)

**Target Workloads:**
- Multi-file code editing (SWE-bench, Terminal-Bench)
- Interactive agents (BrowseComp, GAIA, HLE)
- Tool-augmented reasoning (τ²-Bench, AgentCompany)

The architecture achieves **#1 composite intelligence score among open-source models** while maintaining the inference efficiency of a 10B dense model.

Sources: [README.md:56](), [README.md:121-131](), [README.md:58-62]()

---

## Related Pages

- [Mixture-of-Experts Design](#2.1) - Technical details on expert routing and parameter distribution
- [Interleaved Thinking System](#2.2) - Deep dive into `<think>` tag requirements and format
- [Hardware Requirements](#4.2) - GPU specifications and memory requirements
- [SGLang Configuration Parameters](#5.4) - Parser and parallelism settings for SGLang
- [vLLM Configuration Parameters](#6.4) - Parser and parallelism settings for vLLM
- [API Reference](#8) - Inference parameters and message format specifications

---

