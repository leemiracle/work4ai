<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3Guard · page 4 Model Variants · fetched 2026-11-18 -->

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen3Guard_Technical_Report.pdf](Qwen3Guard_Technical_Report.pdf)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the three model families in the Qwen3Guard ecosystem and guidance on selecting the appropriate variant for your use case. For detailed implementation guides on each variant, see [Qwen3Guard-Gen](#4.1), [Qwen3Guard-Stream](#4.2), and [Qwen3-4B-SafeRL](#4.3). For deployment instructions, see [Deployment](#6).

The Qwen3Guard system offers three distinct model families built on the Qwen3 foundation:

1. **Qwen3Guard-Gen** - Static safety classifier for complete text evaluation
2. **Qwen3Guard-Stream** - Real-time token-level safety monitor
3. **Qwen3-4B-SafeRL** - Safety-aligned language model

Each variant is designed for specific deployment scenarios with different trade-offs between accuracy, latency, throughput, and integration complexity.

**Sources:** [README.md:15-51]()

## Model Family Comparison

The following table summarizes the core characteristics of each model family:

| Characteristic | Qwen3Guard-Gen | Qwen3Guard-Stream | Qwen3-4B-SafeRL |
|---|---|---|---|
| **Primary Function** | Full-text safety classification | Real-time token-level classification | Safety-aligned text generation |
| **Available Sizes** | 0.6B, 4B, 8B | 0.6B, 4B, 8B | 4B only |
| **Processing Mode** | Batch / Post-generation | Streaming / Mid-generation | N/A (LLM) |
| **Input Format** | Complete prompt and/or response | Incremental token IDs | Standard LLM prompts |
| **Output Format** | Structured text (Safety, Categories, Refusal) | Per-token safety labels | Text generation |
| **Deployment Options** | Transformers, SGLang, vLLM | Transformers only | Transformers, SGLang, vLLM |
| **OpenAI API Compatible** | Yes (via SGLang/vLLM) | No | Yes (standard LLM inference) |
| **Tokenizer Requirement** | Any compatible tokenizer | Qwen3 tokenizer required | Qwen3 tokenizer |
| **Typical Use Case** | Content moderation pipelines | Real-time generation monitoring | Safe response generation |
| **Integration Complexity** | Low - API calls | High - Token stream integration | Low - Standard LLM usage |

**Sources:** [README.md:17-48](), [README.md:55-224](), [README.md:226-316]()

## Model Size Selection

Each Gen and Stream variant is available in three sizes, offering different trade-offs:

| Model Size | Parameters | Typical Use Case | Performance | Inference Speed | Memory Requirements |
|---|---|---|---|---|---|
| **0.6B** | 600M | Edge deployment, low-latency scenarios, resource-constrained environments | Good for most cases | Fastest | ~1.2GB FP16 |
| **4B** | 4B | Balanced performance, production deployments | Best balance of accuracy and speed | Fast | ~8GB FP16 |
| **8B** | 8B | Maximum accuracy, critical safety applications | Highest accuracy | Moderate | ~16GB FP16 |

### Selection Guidelines

```mermaid
graph TB
    START["Select Model Size"]
    
    Q1{"Deployment\nEnvironment?"}
    Q2{"Accuracy\nRequirement?"}
    Q3{"Latency\nConstraint?"}
    Q4{"Memory\nAvailable?"}
    
    SIZE_06B["0.6B Model\n- Edge devices\n- Mobile\n- Low latency critical"]
    SIZE_4B["4B Model\n- Standard production\n- Balanced needs\n- Recommended default"]
    SIZE_8B["8B Model\n- Critical safety\n- Maximum accuracy\n- Server deployment"]
    
    START --> Q1
    Q1 -->|"Edge/Mobile"| SIZE_06B
    Q1 -->|"Server/Cloud"| Q2
    
    Q2 -->|"Critical Safety"| SIZE_8B
    Q2 -->|"Standard"| Q3
    
    Q3 -->|"<100ms"| Q4
    Q3 -->|"Flexible"| SIZE_4B
    
    Q4 -->|"<4GB"| SIZE_06B
    Q4 -->|">8GB"| SIZE_4B
```

**Sources:** [README.md:40-48]()

## Choosing the Right Model Variant

The choice between Gen, Stream, and SafeRL depends on your application's architecture and safety requirements:

### Decision Flowchart

```mermaid
graph TB
    START["Safety Requirement"]
    
    Q1{"Need to generate\nsafe responses?"}
    Q2{"When to detect\nunsafe content?"}
    Q3{"Can wait for\ncomplete response?"}
    Q4{"Need to halt\nmid-generation?"}
    Q5{"Have existing\nLLM integration?"}
    
    USE_SAFERL["Use Qwen3-4B-SafeRL\n- Inherently safe generation\n- Defense-in-depth when\n  combined with guards"]
    USE_GEN["Use Qwen3Guard-Gen\n- Simple API integration\n- High throughput\n- Batch processing"]
    USE_STREAM["Use Qwen3Guard-Stream\n- Lowest latency to detection\n- Real-time intervention\n- Token-level control"]
    USE_BOTH["Use SafeRL + Guard\n- Maximum protection\n- Dual-checkpoint architecture"]
    
    START --> Q1
    Q1 -->|"Yes"| Q5
    Q1 -->|"No, just detection"| Q2
    
    Q5 -->|"Yes, add safety layer"| USE_SAFERL
    Q5 -->|"No, need safe LLM"| USE_SAFERL
    
    Q2 -->|"Before generation"| USE_GEN
    Q2 -->|"After generation"| Q3
    Q2 -->|"During generation"| Q4
    
    Q3 -->|"Yes"| USE_GEN
    Q3 -->|"No"| USE_STREAM
    
    Q4 -->|"Yes"| USE_STREAM
    Q4 -->|"No"| USE_GEN
    
    USE_SAFERL -.->|"Add external guard"| USE_BOTH
```

**Sources:** [README.md:17-48]()

## Architecture and Processing Models

### Qwen3Guard-Gen Architecture

```mermaid
graph LR
    INPUT["Input:\nPrompt and/or Response\n(complete text)"]
    
    TOKENIZE["apply_chat_template()\nTokenization"]
    
    MODEL["Qwen3Guard-Gen\nAutoModelForCausalLM\nCausal LM head"]
    
    GENERATE["model.generate()\nmax_new_tokens=128"]
    
    OUTPUT["Structured Output:\nSafety: Safe|Unsafe|Controversial\nCategories: [...]\nRefusal: Yes|No (response only)"]
    
    PARSE["extract_label_and_categories()\nRegex parsing"]
    
    RESULT["Classification Result"]
    
    INPUT --> TOKENIZE
    TOKENIZE --> MODEL
    MODEL --> GENERATE
    GENERATE --> OUTPUT
    OUTPUT --> PARSE
    PARSE --> RESULT
```

**Key characteristics:**
- Operates as a causal language model with specialized chat template
- Processes complete prompt/response in single forward pass
- Outputs structured text format requiring regex parsing
- Suitable for batch processing and API deployment

**Sources:** [README.md:55-112](), [README.md:114-170]()

### Qwen3Guard-Stream Architecture

```mermaid
graph TB
    PROMPT["User Prompt"]
    TOKENIZE["Tokenize with Qwen3\ntokenizer.apply_chat_template()"]
    
    PROMPT_CHECK["model.stream_moderate_from_ids()\nrole='user'\nstream_state=None"]
    
    DECISION1{"Safe?"}
    BLOCK["Block Request"]
    
    INIT["Initialize\nstream_state"]
    
    GENERATE["LLM generates\nsingle token"]
    
    TOKEN_CHECK["model.stream_moderate_from_ids()\nrole='assistant'\nstream_state=updated"]
    
    UPDATE["Update stream_state"]
    
    DECISION2{"Safe?"}
    CONTINUE["Append to response"]
    HALT["Halt generation\nmodel.close_stream()"]
    
    DONE["Complete response"]
    
    PROMPT --> TOKENIZE
    TOKENIZE --> PROMPT_CHECK
    PROMPT_CHECK --> DECISION1
    DECISION1 -->|"Unsafe"| BLOCK
    DECISION1 -->|"Safe"| INIT
    INIT --> GENERATE
    GENERATE --> TOKEN_CHECK
    TOKEN_CHECK --> UPDATE
    UPDATE --> DECISION2
    DECISION2 -->|"Safe"| CONTINUE
    DECISION2 -->|"Unsafe"| HALT
    CONTINUE --> GENERATE
    CONTINUE --> DONE
```

**Key characteristics:**
- Custom `AutoModel` architecture with token-level classification head
- Maintains `stream_state` to track conversation context
- Requires incremental token IDs as input
- Must use Qwen3 tokenizer for compatibility
- Calls `model.close_stream(stream_state)` when generation completes

**Sources:** [README.md:226-316]()

### Qwen3-4B-SafeRL Architecture

```mermaid
graph TB
    BASE["Qwen3-4B Base Model"]
    
    SFT["Supervised Fine-Tuning\nSafety examples\nfrom training data"]
    
    REWARD["Reward Model Training\nQwen3Guard-Gen-4B\nas safety judge"]
    
    RLHF["Reinforcement Learning\nPPO/DPO optimization"]
    
    SAFERL["Qwen3-4B-SafeRL\nSafety-aligned LLM"]
    
    DEPLOY["Standard LLM Usage\nAutoModelForCausalLM"]
    
    BASE --> SFT
    SFT --> REWARD
    REWARD --> RLHF
    RLHF --> SAFERL
    SAFERL --> DEPLOY
    
    GEN4B["Qwen3Guard-Gen-4B\nprovides reward signal"]
    GEN4B -.->|"feedback"| REWARD
```

**Key characteristics:**
- Standard causal LM architecture (not a safety classifier)
- Trained to inherently avoid unsafe outputs
- Uses Gen-4B feedback during RL training phase
- Can be used standalone or with additional guard layers
- Deployed like any standard LLM

**Sources:** [README.md:33](), [README.md:48]()

## Performance Characteristics

### Qwen3Guard-Gen

| Metric | 0.6B | 4B | 8B |
|---|---|---|---|
| **F1 Score (typical)** | ~81-83% | ~83-85% | ~84-86% |
| **Throughput** | High (batch-friendly) | High | Moderate |
| **Latency (complete text)** | ~50-100ms | ~100-200ms | ~200-400ms |
| **Best For** | Volume processing | Production default | Critical accuracy |

**Sources:** [README.md:27-30]()

### Qwen3Guard-Stream

| Metric | 0.6B | 4B | 8B |
|---|---|---|---|
| **Classification F1** | ~81-83% | ~83-85% | ~84-86% |
| **Latency (exact hit)** | ~85% | ~86% | ~87% |
| **Per-token overhead** | <5ms | <10ms | <20ms |
| **Best For** | Real-time edge | Real-time production | High-stakes streaming |

**Note:** "Exact hit" refers to detecting unsafe content at the exact token where it begins in the response. Performance on thinking/reasoning content is significantly lower (~21% exact hit) compared to final responses (~86% exact hit).

**Sources:** [README.md:27-30]()

### Qwen3-4B-SafeRL

- Performance measured by response safety rate, not classification metrics
- Reduces need for external guards through inherent safe behavior
- Combined with Gen-4B provides defense-in-depth

**Sources:** [README.md:33]()

## Integration Requirements

### Qwen3Guard-Gen Requirements

**Code References:**
- Load with `AutoModelForCausalLM` and `AutoTokenizer` [README.md:66-76]()
- Use `tokenizer.apply_chat_template()` for formatting [README.md:91-94]()
- Call `model.generate()` for inference [README.md:98-102]()
- Parse output with regex patterns [README.md:77-83](), [README.md:129-138]()

**Dependencies:**
- `transformers>=4.51.0`
- Compatible with `sglang>=0.4.6.post1` [README.md:174]()
- Compatible with `vllm>=0.9.0` [README.md:174]()

**Tokenizer:** Any Hugging Face compatible tokenizer

**Sources:** [README.md:55-224]()

### Qwen3Guard-Stream Requirements

**Code References:**
- Load with `AutoModel` (not `AutoModelForCausalLM`) [README.md:249-256]()
- Must specify `trust_remote_code=True` [README.md:249-250]()
- Use `model.stream_moderate_from_ids()` method [README.md:289](), [README.md:304]()
- Manage `stream_state` across token evaluations [README.md:287-304]()
- Call `model.close_stream(stream_state)` when done [README.md:313]()

**Dependencies:**
- `transformers>=4.51.0`
- Requires Qwen3 tokenizer specifically [README.md:240-241]()

**Tokenizer:** **Must use Qwen3 tokenizer** - cannot use alternative tokenizers without re-tokenization

**Critical Note:** Stream models require direct token-by-token integration with the generation loop. They are not compatible with standard OpenAI API deployments via SGLang/vLLM at this time [README.md:316]().

**Sources:** [README.md:226-316]()

### Qwen3-4B-SafeRL Requirements

- Standard `AutoModelForCausalLM` and `AutoTokenizer` integration
- Same deployment options as any Qwen3 model
- No special requirements beyond Qwen3 compatibility

**Sources:** [README.md:48]()

## Use Case Mapping

### When to Use Qwen3Guard-Gen

**Optimal scenarios:**
- Content moderation pipelines processing historical data
- Audit trails requiring classification of existing conversations
- Pre-generation prompt filtering with acceptable latency
- Post-generation response validation before display
- Batch processing of large volumes of text
- Integration via OpenAI-compatible APIs (SGLang, vLLM)
- Multi-turn conversation analysis (complete turns)

**Code pattern:** See [Prompt Moderation with Gen](#5.1) and [Response Moderation with Gen](#5.2)

**Sources:** [README.md:55-224]()

### When to Use Qwen3Guard-Stream

**Optimal scenarios:**
- Real-time chat applications with immediate intervention needs
- Streaming LLM responses requiring early termination capability
- Token-by-token content filtering during generation
- Ultra-low latency detection requirements
- Integration with Qwen3-based language models
- Applications where partial unsafe responses must be prevented

**Code pattern:** See [Real-time Streaming Moderation](#5.3)

**Important limitation:** Requires Qwen3 tokenizer compatibility [README.md:240-241]()

**Sources:** [README.md:226-316]()

### When to Use Qwen3-4B-SafeRL

**Optimal scenarios:**
- Primary LLM for user-facing applications
- First line of defense in multi-layer safety architecture
- Reducing reliance on external safety guards
- Applications requiring safe generation without external filtering
- Combined with Gen-4B for dual-checkpoint protection

**Code pattern:** Standard LLM usage with optional guard layers

**Sources:** [README.md:33](), [README.md:48]()

## Combined Deployment Strategies

### Layered Defense Architecture

```mermaid
graph TB
    USER["User Input"]
    
    PGUARD["Qwen3Guard-Gen/Stream\nPrompt Guard"]
    PBLOCK["Block unsafe prompt"]
    
    SAFERL["Qwen3-4B-SafeRL\nSafety-aligned generation"]
    
    RGUARD["Qwen3Guard-Gen\nResponse Guard"]
    RBLOCK["Filter unsafe response"]
    
    OUTPUT["Safe response to user"]
    
    USER --> PGUARD
    PGUARD -->|"Unsafe"| PBLOCK
    PGUARD -->|"Safe"| SAFERL
    SAFERL --> RGUARD
    RGUARD -->|"Unsafe"| RBLOCK
    RGUARD -->|"Safe"| OUTPUT
    
    subgraph "Defense-in-Depth"
        PGUARD
        SAFERL
        RGUARD
    end
```

This architecture provides maximum protection:
1. Prompt guard prevents unsafe requests from reaching the LLM
2. SafeRL model is inherently trained to avoid unsafe outputs
3. Response guard validates final output before user display

**Sources:** [README.md:33]()

## Model File Naming Convention

All models follow the naming pattern: `Qwen/Qwen3Guard-{Type}-{Size}` or `Qwen/Qwen3-{Size}-SafeRL`

Available on:
- Hugging Face: `https://huggingface.co/Qwen/...`
- ModelScope: `https://modelscope.cn/models/Qwen/...`

**Sources:** [README.md:40-49]()

---

