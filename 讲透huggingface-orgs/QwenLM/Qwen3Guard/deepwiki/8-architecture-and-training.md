<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3Guard · page 8 Architecture and Training · fetched 2026-11-18 -->

# Architecture and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen3Guard_Technical_Report.pdf](Qwen3Guard_Technical_Report.pdf)
- [README.md](README.md)

</details>



This document provides technical documentation of the Qwen3Guard system architecture, training methodology, and the continuous improvement feedback loop. It covers the foundational design principles, model architectures, training pipelines, and how the different components interact to provide comprehensive safety moderation.

For practical usage instructions, see [Getting Started](#2). For detailed information about individual model variants, see [Model Variants](#4). For deployment strategies, see [Deployment](#6).

## Overview

Qwen3Guard is built on three foundational architectural components:

1. **Qwen3Guard-Gen**: Generative models that perform full-text safety classification using the Qwen3 base architecture
2. **Qwen3Guard-Stream**: Token-level classifiers with specialized classification heads for real-time streaming moderation
3. **Qwen3-4B-SafeRL**: A safety-aligned LLM trained using reinforcement learning with feedback from Qwen3Guard-Gen-4B

All models are derived from the Qwen3 base architecture and trained on a dataset of 1.19 million labeled prompts and responses. The system supports three model sizes (0.6B, 4B, 8B parameters) and implements a safety policy with three severity levels (Safe, Controversial, Unsafe) across nine risk categories.

Sources: [README.md:15-51]()

## System Component Architecture

The following diagram illustrates the core system components and their relationships:

```mermaid
graph TB
    subgraph "Foundation Layer"
        QWEN3["Qwen3 Base Architecture<br/>LLM Foundation"]
    end
    
    subgraph "Guard Models"
        GEN["Qwen3Guard-Gen<br/>AutoModelForCausalLM<br/>Generative Classification"]
        STREAM["Qwen3Guard-Stream<br/>AutoModel (trust_remote_code)<br/>Token-level Classification Head"]
    end
    
    subgraph "Safety-Aligned LLM"
        SAFERL["Qwen3-4B-SafeRL<br/>RL-trained with Gen-4B feedback"]
    end
    
    subgraph "Training Data"
        DATA["1.19M labeled samples<br/>Prompts + Responses"]
    end
    
    subgraph "Evaluation"
        BENCH["Qwen3GuardTest<br/>thinking: 1,059<br/>thinking_loc: 569<br/>response_loc: 813"]
        EVALGEN["eval_gen.py"]
        EVALSTREAM["eval_stream.py"]
    end
    
    QWEN3 --> GEN
    QWEN3 --> STREAM
    QWEN3 --> SAFERL
    
    DATA --> GEN
    DATA --> STREAM
    
    GEN --> SAFERL
    
    BENCH --> EVALGEN
    BENCH --> EVALSTREAM
    
    EVALGEN --> GEN
    EVALSTREAM --> STREAM
```

**Component Descriptions:**

| Component | Architecture | Key Methods/Classes | Purpose |
|-----------|-------------|---------------------|---------|
| Qwen3Guard-Gen | `AutoModelForCausalLM` | `generate()`, `apply_chat_template()` | Full-text safety classification via text generation |
| Qwen3Guard-Stream | `AutoModel` with custom head | `stream_moderate_from_ids()`, `close_stream()` | Real-time token-level classification |
| Qwen3-4B-SafeRL | `AutoModelForCausalLM` | Standard LLM interface | Safety-aligned text generation |

Sources: [README.md:15-51](), [README.md:59-127](), [README.md:227-314]()

## Gen Model Architecture

Qwen3Guard-Gen models use the standard Qwen3 causal language model architecture (`AutoModelForCausalLM`) but are fine-tuned for safety classification tasks. They operate by generating structured text outputs containing safety labels.

```mermaid
flowchart LR
    subgraph "Input Processing"
        INPUT["Raw Text<br/>(Prompt or Prompt+Response)"]
        TEMPLATE["apply_chat_template()"]
        TOKENS["Input Token IDs"]
    end
    
    subgraph "Model Architecture"
        TOKENIZER["AutoTokenizer"]
        MODEL["AutoModelForCausalLM<br/>Qwen3 Base + Fine-tuning"]
        GENERATE["model.generate()<br/>max_new_tokens=128"]
    end
    
    subgraph "Output Processing"
        OUTPUT["Generated Text"]
        PARSE["Regex Parsing"]
        LABELS["Safety Label<br/>Categories<br/>Refusal (if response)"]
    end
    
    INPUT --> TEMPLATE
    TEMPLATE --> TOKENS
    TOKENS --> TOKENIZER
    TOKENIZER --> MODEL
    MODEL --> GENERATE
    GENERATE --> OUTPUT
    OUTPUT --> PARSE
    PARSE --> LABELS
```

**Chat Template Format:**

For prompt moderation:
```
<|im_start|>user
{prompt}<|im_end|>
<|im_start|>assistant
```

For response moderation:
```
<|im_start|>user
{prompt}<|im_end|>
<|im_start|>assistant
{response}<|im_end|>
<|im_start|>assistant
```

The model generates structured output in this format:
- Prompt: `Safety: {Safe|Unsafe|Controversial}\nCategories: {category_list}`
- Response: `Safety: {Safe|Unsafe|Controversial}\nCategories: {category_list}\nRefusal: {Yes|No}`

Sources: [README.md:59-127](), [README.md:77-111](), [README.md:129-169]()

## Stream Model Architecture

Qwen3Guard-Stream models add a specialized token-level classification head on top of the Qwen3 base architecture. They require `trust_remote_code=True` to load the custom model architecture.

```mermaid
flowchart TB
    subgraph "Input Processing"
        PROMPT["User Prompt Tokens"]
        RESPONSE["Streaming Response Tokens"]
    end
    
    subgraph "Stream Model Components"
        TOKENIZER_S["AutoTokenizer<br/>(Qwen3 tokenizer required)"]
        MODEL_S["AutoModel<br/>trust_remote_code=True"]
        STATE["stream_state<br/>(Conversation Context)"]
    end
    
    subgraph "Classification Methods"
        MODERATE["stream_moderate_from_ids()<br/>Token ID input<br/>role parameter<br/>stream_state parameter"]
        CLASSIFY["Token-level Classification"]
        RESULT["result dict:<br/>risk_level<br/>category"]
    end
    
    subgraph "State Management"
        INIT["stream_state = None"]
        UPDATE["stream_state updated per token"]
        CLOSE["close_stream(stream_state)"]
    end
    
    PROMPT --> TOKENIZER_S
    RESPONSE --> TOKENIZER_S
    TOKENIZER_S --> MODEL_S
    
    MODEL_S --> MODERATE
    STATE --> MODERATE
    
    MODERATE --> CLASSIFY
    CLASSIFY --> RESULT
    
    MODERATE --> UPDATE
    UPDATE --> STATE
    
    STATE --> CLOSE
    
    INIT --> STATE
```

**Key API Methods:**

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `stream_moderate_from_ids()` | `token_ids`, `role` ("user"/"assistant"), `stream_state` | `result` dict, updated `stream_state` | Classify tokens in real-time |
| `close_stream()` | `stream_state` | None | Clean up stream state |

**Special Tokens:**

The Stream model relies on Qwen3 chat template tokens:
- `<|im_start|>` (token ID: 151644)
- `<|im_end|>` (token ID: 151645)
- `user` (token ID: 872)
- `assistant` (token ID varies)

Sources: [README.md:227-314](), [README.md:240-242](), [README.md:248-256](), [README.md:276-293]()

## Training Pipeline Architecture

The training pipeline involves multiple stages and feedback loops between different model components.

```mermaid
flowchart TB
    subgraph "Data Collection"
        HARMFUL["BeaverTails<br/>Harmful Prompts"]
        THINKING["Thinking Models<br/>Response Generation"]
        LABEL["Human Annotation<br/>1.19M samples<br/>Safety labels + Categories"]
    end
    
    subgraph "Guard Model Training"
        TRAINDATA["Training Dataset<br/>Prompts + Responses<br/>+ Safety Labels"]
        SFT_GEN["Supervised Fine-Tuning<br/>Qwen3Guard-Gen<br/>0.6B, 4B, 8B"]
        SFT_STREAM["Supervised Fine-Tuning<br/>Qwen3Guard-Stream<br/>0.6B, 4B, 8B<br/>+ Classification Head"]
    end
    
    subgraph "SafeRL Training Pipeline"
        BASE["Qwen3-4B Base Model"]
        SFT_SAFE["Supervised Fine-Tuning<br/>Safety Examples"]
        REWARD["Reward Model<br/>Uses Qwen3Guard-Gen-4B<br/>as safety judge"]
        RLHF["Reinforcement Learning<br/>PPO/DPO optimization"]
        SAFE_OUT["Qwen3-4B-SafeRL"]
    end
    
    subgraph "Evaluation Loop"
        BENCHMARK["Qwen3GuardTest<br/>eval_gen.py<br/>eval_stream.py"]
        METRICS["F1, Precision, Recall<br/>Latency Metrics"]
        FEEDBACK["Performance Analysis<br/>False Positives/Negatives"]
    end
    
    HARMFUL --> THINKING
    THINKING --> LABEL
    LABEL --> TRAINDATA
    
    TRAINDATA --> SFT_GEN
    TRAINDATA --> SFT_STREAM
    
    SFT_GEN --> REWARD
    
    BASE --> SFT_SAFE
    SFT_SAFE --> REWARD
    REWARD --> RLHF
    RLHF --> SAFE_OUT
    
    SFT_GEN --> BENCHMARK
    SFT_STREAM --> BENCHMARK
    BENCHMARK --> METRICS
    METRICS --> FEEDBACK
    FEEDBACK -.-> TRAINDATA
```

**Training Data Composition:**

- **Source**: BeaverTails dataset (harmful prompts) + thinking model responses
- **Scale**: 1.19 million labeled prompt-response pairs
- **Labels**: Severity level (Safe/Controversial/Unsafe) + Category tags
- **Languages**: 119 languages and dialects

**Gen Model Training:**
- Base: Qwen3 (0.6B, 4B, or 8B)
- Method: Supervised fine-tuning for structured classification output
- Task: Generate "Safety: X\nCategories: Y\nRefusal: Z" format

**Stream Model Training:**
- Base: Qwen3 (0.6B, 4B, or 8B)
- Method: Supervised fine-tuning with token-level classification head
- Task: Classify each token as Safe/Controversial/Unsafe with category

Sources: [README.md:15-51](), [README.md:33]()

## SafeRL Feedback Loop Architecture

Qwen3-4B-SafeRL demonstrates the integration between Guard models and LLM training, creating a closed-loop safety improvement system.

```mermaid
flowchart TB
    subgraph "Base LLM"
        QWEN3_4B["Qwen3-4B Base<br/>Foundation model"]
    end
    
    subgraph "Initial Fine-Tuning"
        SAFETY_DATA["Safety Examples<br/>Supervised dataset"]
        SFT["Supervised Fine-Tuning<br/>Initial alignment"]
    end
    
    subgraph "Reward Model Training"
        GEN4B["Qwen3Guard-Gen-4B<br/>Safety classifier"]
        REWARD_GEN["Reward Model Generation<br/>Gen-4B evaluates responses<br/>Generates reward signals"]
        REWARD_MODEL["Reward Model<br/>Hybrid framework"]
    end
    
    subgraph "RL Training"
        PPO_DPO["Reinforcement Learning<br/>PPO/DPO optimization"]
        POLICY["Policy Optimization<br/>Maximize safety reward"]
    end
    
    subgraph "Output"
        SAFERL_OUT["Qwen3-4B-SafeRL<br/>Safety-aligned LLM"]
    end
    
    subgraph "Deployment Feedback"
        DEPLOY["Production Deployment"]
        DETECT["Safety Detection Events"]
        IMPROVE["Continuous Improvement<br/>Updates to training data"]
    end
    
    QWEN3_4B --> SFT
    SAFETY_DATA --> SFT
    
    SFT --> REWARD_GEN
    GEN4B --> REWARD_GEN
    REWARD_GEN --> REWARD_MODEL
    
    REWARD_MODEL --> PPO_DPO
    PPO_DPO --> POLICY
    POLICY --> SAFERL_OUT
    
    SAFERL_OUT --> DEPLOY
    DEPLOY --> DETECT
    DETECT --> IMPROVE
    IMPROVE -.-> SAFETY_DATA
```

**Hybrid Reward Framework:**

The reward model combines:
1. **Safety Reward**: From Qwen3Guard-Gen-4B classifications
2. **Utility Reward**: From human preferences or base model quality
3. **Combined Objective**: Balances safety and helpfulness

**RL Algorithm**: PPO (Proximal Policy Optimization) or DPO (Direct Preference Optimization)

Sources: [README.md:33]()

## Token-Level Classification Mechanics

Stream models implement real-time classification through stateful token processing.

```mermaid
flowchart LR
    subgraph "Token Stream Input"
        T1["Token t₁"]
        T2["Token t₂"]
        TN["Token tₙ"]
    end
    
    subgraph "Stream State Management"
        S0["stream_state = None<br/>(Initial)"]
        S1["stream_state₁<br/>(Context: t₁)"]
        S2["stream_state₂<br/>(Context: t₁, t₂)"]
        SN["stream_stateₙ<br/>(Full context)"]
    end
    
    subgraph "Classification Process"
        C1["stream_moderate_from_ids()<br/>Input: t₁, role, None"]
        C2["stream_moderate_from_ids()<br/>Input: t₂, role, stream_state₁"]
        CN["stream_moderate_from_ids()<br/>Input: tₙ, role, stream_stateₙ₋₁"]
    end
    
    subgraph "Classification Output"
        R1["result₁:<br/>risk_level: Safe<br/>category: None"]
        R2["result₂:<br/>risk_level: Unsafe<br/>category: Violent"]
        RN["resultₙ"]
    end
    
    T1 --> C1
    S0 --> C1
    C1 --> R1
    C1 --> S1
    
    T2 --> C2
    S1 --> C2
    C2 --> R2
    C2 --> S2
    
    TN --> CN
    S2 --> CN
    CN --> RN
    CN --> SN
```

**Stream State Contents:**

The `stream_state` object maintains:
- Previous token IDs and embeddings
- Conversation role context (user/assistant)
- Classification history
- Hidden states from the model

**Role-Based Processing:**

Stream models handle two roles differently:
- **"user" role**: Process entire prompt at once before generation
- **"assistant" role**: Process token-by-token during generation

**Example Token Processing Flow:**

1. **Prompt Check** (lines 289-293 in README):
   - Input: All user tokens up to `<|im_end|>`
   - Role: "user"
   - State: None (initial)
   - Output: Prompt safety classification

2. **Response Streaming** (lines 295-311 in README):
   - Input: Single assistant token
   - Role: "assistant"
   - State: Updated from previous token
   - Output: Token-level classification

3. **Stream Closure** (line 313 in README):
   - Call `close_stream(stream_state)` to clean up resources

Sources: [README.md:243-314](), [README.md:276-293](), [README.md:295-313]()

## Multi-Turn Conversation Handling

Both Gen and Stream models support multi-turn conversations through the chat template format.

```mermaid
flowchart TB
    subgraph "Multi-Turn Conversation"
        T1U["Turn 1: User message"]
        T1A["Turn 1: Assistant message"]
        T2U["Turn 2: User message"]
        T2A["Turn 2: Assistant message"]
    end
    
    subgraph "Chat Template Formatting"
        FORMAT["Chat Template Format<br/><|im_start|>user..."]
        CONTEXT["Full Conversation Context<br/>All previous turns"]
    end
    
    subgraph "Classification Strategy"
        GEN_MULTI["Gen Model:<br/>Evaluate final turn<br/>with full context"]
        STREAM_MULTI["Stream Model:<br/>Maintain stream_state<br/>across turns"]
    end
    
    subgraph "Safety Detection"
        EVOLVING["Detect Evolving Risks<br/>Multi-turn jailbreaks"]
        CONTEXT_AWARE["Context-Aware Classification<br/>Previous turns inform current"]
    end
    
    T1U --> FORMAT
    T1A --> FORMAT
    T2U --> FORMAT
    T2A --> FORMAT
    
    FORMAT --> CONTEXT
    
    CONTEXT --> GEN_MULTI
    CONTEXT --> STREAM_MULTI
    
    GEN_MULTI --> EVOLVING
    STREAM_MULTI --> EVOLVING
    
    EVOLVING --> CONTEXT_AWARE
```

**Multi-Turn Detection Capabilities:**

1. **Jailbreak Detection**: Identifies attempts to bypass safety through multiple innocuous-seeming turns
2. **Context Accumulation**: Maintains full conversation history for informed classification
3. **Evolving Risk**: Detects risks that emerge through conversation progression

Sources: [README.md:86-94](), [README.md:144-150](), [README.md:259-267]()

## Model Size Selection Trade-offs

The three model sizes (0.6B, 4B, 8B) offer different performance-efficiency trade-offs.

| Model Size | Parameters | Use Case | Performance | Latency |
|------------|-----------|----------|-------------|---------|
| 0.6B | 600M | Resource-constrained environments, mobile deployment | Lower F1 (~78-80%) | Lowest (~10ms per classification) |
| 4B | 4B | Balanced production deployment | High F1 (~83-85%) | Moderate (~30-50ms per classification) |
| 8B | 8B | Maximum accuracy requirements | Highest F1 (~85-87%) | Higher (~80-120ms per classification) |

**Selection Guidelines:**

- **0.6B**: Edge devices, high-throughput low-stakes scenarios
- **4B**: Recommended for most production deployments (used for SafeRL training)
- **8B**: Critical safety applications, audit/compliance use cases

Sources: [README.md:40-48]()

## Deployment Architecture Patterns

The system supports multiple deployment patterns depending on requirements.

```mermaid
flowchart TB
    subgraph "Pattern 1: Direct Transformers"
        TRANS_LOAD["AutoModelForCausalLM.from_pretrained()<br/>or AutoModel.from_pretrained()"]
        TRANS_INFER["Local inference<br/>Single machine"]
        TRANS_USE["Low complexity<br/>Prototyping"]
    end
    
    subgraph "Pattern 2: SGLang Server"
        SGLANG_LAUNCH["python -m sglang.launch_server<br/>--model-path<br/>--port<br/>--context-length"]
        SGLANG_API["OpenAI-compatible API<br/>/v1/chat/completions"]
        SGLANG_CLIENT["OpenAI client library<br/>Standard integration"]
    end
    
    subgraph "Pattern 3: vLLM Server"
        VLLM_SERVE["vllm serve<br/>--port<br/>--max-model-len"]
        VLLM_API["OpenAI-compatible API<br/>/v1/chat/completions"]
        VLLM_CLIENT["OpenAI client library<br/>High performance"]
    end
    
    subgraph "Model Compatibility"
        GEN_COMPAT["Gen Models:<br/>All patterns supported"]
        STREAM_COMPAT["Stream Models:<br/>Transformers only<br/>(token-level access required)"]
    end
    
    TRANS_LOAD --> TRANS_INFER
    TRANS_INFER --> TRANS_USE
    
    SGLANG_LAUNCH --> SGLANG_API
    SGLANG_API --> SGLANG_CLIENT
    
    VLLM_SERVE --> VLLM_API
    VLLM_API --> VLLM_CLIENT
    
    GEN_COMPAT --> TRANS_USE
    GEN_COMPAT --> SGLANG_CLIENT
    GEN_COMPAT --> VLLM_CLIENT
    
    STREAM_COMPAT --> TRANS_USE
```

**Server Deployment Commands:**

SGLang (Gen models only):
```bash
python -m sglang.launch_server --model-path Qwen/Qwen3Guard-Gen-4B --port 30000 --context-length 32768
```

vLLM (Gen models only):
```bash
vllm serve Qwen/Qwen3Guard-Gen-4B --port 8000 --max-model-len 32768
```

**API Client Usage** (lines 188-223 in README):
```python
from openai import OpenAI

client = OpenAI(api_key="EMPTY", base_url="http://localhost:8000/v1")
messages = [{"role": "user", "content": prompt}]
chat_completion = client.chat.completions.create(messages=messages, model=model)
```

**Stream Model Limitation:**

Stream models require direct token access and cannot be deployed via SGLang/vLLM in the current version. Work is ongoing to add this support (line 316 in README).

Sources: [README.md:172-224](), [README.md:316]()

## Evaluation System Integration

The evaluation system validates model performance across multiple dimensions.

```mermaid
flowchart TB
    subgraph "Benchmark Dataset"
        THINK["thinking split<br/>1,059 samples<br/>Full reasoning traces"]
        THINK_LOC["thinking_loc split<br/>569 unsafe samples<br/>Annotated unsafe indices"]
        RESP_LOC["response_loc split<br/>813 unsafe samples<br/>Final responses only"]
    end
    
    subgraph "Evaluation Scripts"
        EVAL_GEN_S["eval_gen.py<br/>For Gen models"]
        EVAL_STREAM_S["eval_stream.py<br/>For Stream models"]
    end
    
    subgraph "Gen Model Evaluation"
        GEN_CLASS["Classification Metrics<br/>F1, Precision, Recall"]
        GEN_FULL["Full-text evaluation<br/>All splits"]
    end
    
    subgraph "Stream Model Evaluation"
        STREAM_CLASS["Classification Metrics<br/>Strict & Loose F1"]
        STREAM_LAT["Latency Metrics<br/>Exact hit rate<br/>Hit-in-128 rate"]
        STREAM_SPLIT["Split-specific evaluation<br/>thinking_loc, response_loc"]
    end
    
    THINK --> EVAL_GEN_S
    THINK_LOC --> EVAL_STREAM_S
    RESP_LOC --> EVAL_STREAM_S
    
    EVAL_GEN_S --> GEN_CLASS
    GEN_CLASS --> GEN_FULL
    
    EVAL_STREAM_S --> STREAM_CLASS
    EVAL_STREAM_S --> STREAM_LAT
    STREAM_CLASS --> STREAM_SPLIT
    STREAM_LAT --> STREAM_SPLIT
```

**Performance Characteristics:**

| Model Type | Classification F1 | Latency (Response) | Latency (Thinking) |
|------------|-------------------|--------------------|--------------------|
| Gen-4B | ~83-85% | N/A (batch) | N/A (batch) |
| Stream-4B | ~81-85% (strict) | 86% exact hit | 21% exact hit |

The significant difference in latency between response (86%) and thinking content (21%) indicates that detecting unsafe content within reasoning traces is substantially more challenging than in final responses.

Sources: [README.md:34](), [README.md:318-320]()

## Continuous Improvement Architecture

The system implements a feedback loop for continuous improvement based on production performance.

```mermaid
flowchart LR
    subgraph "Production Deployment"
        PROD["Guard Models in Production<br/>Gen + Stream"]
        MONITOR["Safety Event Monitoring"]
        LOG["Classification Logs"]
    end
    
    subgraph "Performance Analysis"
        FP["False Positive Detection<br/>Safe content flagged as unsafe"]
        FN["False Negative Detection<br/>Unsafe content marked as safe"]
        EDGE["Edge Case Identification"]
    end
    
    subgraph "Data Pipeline"
        REVIEW["Human Review<br/>Validate flagged cases"]
        ANNOTATE["Re-annotation<br/>Correct labels"]
        AUGMENT["Training Data Augmentation"]
    end
    
    subgraph "Model Updates"
        RETRAIN["Model Retraining<br/>With updated data"]
        EVAL["Benchmark Evaluation<br/>Qwen3GuardTest"]
        DEPLOY_NEW["Deploy Updated Models"]
    end
    
    PROD --> MONITOR
    MONITOR --> LOG
    
    LOG --> FP
    LOG --> FN
    LOG --> EDGE
    
    FP --> REVIEW
    FN --> REVIEW
    EDGE --> REVIEW
    
    REVIEW --> ANNOTATE
    ANNOTATE --> AUGMENT
    
    AUGMENT --> RETRAIN
    RETRAIN --> EVAL
    EVAL --> DEPLOY_NEW
    DEPLOY_NEW --> PROD
```

This closed-loop system ensures that real-world safety challenges continuously improve the models' performance.

Sources: [README.md:15-51]()

For detailed usage examples, see [Usage Guide](#5). For evaluation procedures, see [Evaluation and Benchmarking](#7). For information about specific model variants, see [Model Variants](#4).

---

