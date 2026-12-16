<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 6 LLM Models Documentation · fetched 2026-11-19 -->

# LLM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/introduction/sky.png](img/introduction/sky.png)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pages/introduction.en.mdx](pages/introduction.en.mdx)
- [pages/models/chatgpt.en.mdx](pages/models/chatgpt.en.mdx)
- [pages/models/collection.en.mdx](pages/models/collection.en.mdx)
- [pages/models/collection.kr.mdx](pages/models/collection.kr.mdx)
- [pages/models/collection.zh.mdx](pages/models/collection.zh.mdx)
- [pages/models/flan.kr.mdx](pages/models/flan.kr.mdx)
- [pages/models/gpt-4.en.mdx](pages/models/gpt-4.en.mdx)
- [pages/models/gpt-4.kr.mdx](pages/models/gpt-4.kr.mdx)
- [pages/models/llama.en.mdx](pages/models/llama.en.mdx)
- [pages/models/llama.kr.mdx](pages/models/llama.kr.mdx)
- [pages/papers.en.mdx](pages/papers.en.mdx)
- [pages/papers.pt.mdx](pages/papers.pt.mdx)
- [pages/readings.en.mdx](pages/readings.en.mdx)
- [pages/research/llm-agents.en.mdx](pages/research/llm-agents.en.mdx)
- [pages/research/rag.en.mdx](pages/research/rag.en.mdx)
- [pages/risks/biases.en.mdx](pages/risks/biases.en.mdx)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This section provides a comprehensive overview of the Large Language Model (LLM) ecosystem represented in the Prompt Engineering Guide repository. It documents the evolution, capabilities, and technical specifications of foundation models and modern LLMs, serving as a reference for understanding model selection and capabilities across different prompting techniques.

For information about specific prompting techniques to use with these models, see [Prompting Techniques](#3). For information about building agents with these models, see [AI Agents](#6). For research findings and papers about LLMs, see [Research Findings](#7).

## LLM Landscape and Evolution

The repository documents over 100 LLMs spanning from 2018 to 2024, tracking the evolution from early transformer-based models to modern multimodal systems. The landscape is organized in [pages/models/collection.en.mdx:1-108]() as a comprehensive catalog.

### Model Evolution Timeline

```mermaid
graph TD
    subgraph "Foundation Era (2018-2019)"
        BERT["BERT<br/>Oct 2018<br/>Bidirectional Encoder"]
        GPT1["GPT<br/>Jun 2018<br/>Generative Pre-training"]
        GPT2["GPT-2<br/>Nov 2019<br/>1.5B params"]
        T5["T5<br/>Oct 2019<br/>Text-to-Text"]
        RoBERTa["RoBERTa<br/>Jul 2019<br/>Optimized BERT"]
    end
    
    subgraph "Scale Era (2020-2021)"
        GPT3["GPT-3<br/>May 2020<br/>175B params"]
        PaLM["PaLM<br/>Apr 2022<br/>540B params"]
        Chinchilla["Chinchilla<br/>Mar 2022<br/>70B params"]
        LaMDA["LaMDA<br/>Jan 2022<br/>137B params"]
    end
    
    subgraph "Instruction Era (2022-2023)"
        InstructGPT["InstructGPT<br/>Mar 2022<br/>RLHF training"]
        Flan["Flan-T5<br/>Oct 2022<br/>Instruction tuning"]
        ChatGPT["ChatGPT<br/>Nov 2022<br/>Conversational"]
        LLaMA["LLaMA<br/>Feb 2023<br/>7-65B params"]
    end
    
    subgraph "Modern Era (2023-2024)"
        GPT4["GPT-4<br/>Mar 2023<br/>Multimodal"]
        Claude2["Claude-2<br/>Jul 2023<br/>130B params"]
        LLaMA2["LLaMA-2<br/>Jul 2023<br/>7-70B params"]
        Mistral["Mistral-7B<br/>Sep 2023<br/>GQA, SWA"]
        GPT4Turbo["GPT-4 Turbo<br/>Nov 2023<br/>128K context"]
    end
    
    GPT1 --> GPT2
    GPT2 --> GPT3
    GPT3 --> InstructGPT
    InstructGPT --> ChatGPT
    ChatGPT --> GPT4
    GPT4 --> GPT4Turbo
    
    T5 --> Flan
    GPT3 --> LaMDA
    
    Chinchilla --> LLaMA
    LLaMA --> LLaMA2
```

Sources: [pages/models/collection.en.mdx:1-108]()

### Model Architecture Families

The repository documents several distinct architectural families:

```mermaid
graph LR
    subgraph "Encoder-Only"
        BERT_arch["BERT family<br/>github.com/google-research/bert"]
        RoBERTa_arch["RoBERTa<br/>facebook/fairseq"]
        ALBERT_arch["ALBERT<br/>google-research/ALBERT"]
    end
    
    subgraph "Decoder-Only"
        GPT_arch["GPT family<br/>openai/gpt-2, gpt-3"]
        LLaMA_arch["LLaMA family<br/>facebookresearch/llama"]
        PaLM_arch["PaLM family<br/>Closed source"]
        Mistral_arch["Mistral family<br/>mistralai/Mistral-7B-v0.1"]
    end
    
    subgraph "Encoder-Decoder"
        T5_arch["T5 family<br/>google-research/t5x"]
        BART_arch["BART<br/>facebook/fairseq"]
        UL2_arch["UL2<br/>google-research/ul2"]
    end
    
    subgraph "Specialized"
        CodeGen_arch["CodeGen<br/>salesforce/codegen"]
        Codex_arch["Codex<br/>code-davinci-002"]
        StarCoder_arch["StarCoder<br/>bigcode/starcoder"]
    end
```

Sources: [pages/models/collection.en.mdx:8-101]()

## Model Specifications and Capabilities

### Comprehensive Model Catalog

The [pages/models/collection.en.mdx:9-101]() file maintains a table with the following structure:

| Key Attributes | Description |
|----------------|-------------|
| Model Name | Official model name with research paper link |
| Release Date | Month and year of public release |
| Size (B) | Parameter count in billions |
| Checkpoints | HuggingFace or GitHub repository links |
| Description | Brief capability summary |

**Notable Model Families:**

**GPT Series** (OpenAI):
- GPT (2018): Foundation for generative pre-training
- GPT-2 (2019): 1.5B parameters, unsupervised multitask learning
- GPT-3 (2020): 175B parameters, few-shot learning capabilities
- GPT-3.5-turbo (2023): 175B, optimized for chat, 10x cheaper than GPT-3
- GPT-4 (2023): Multimodal inputs, human-level performance on benchmarks
- GPT-4-turbo (2023): 128K context window, JSON mode, function calling

**LLaMA Series** (Meta):
- LLaMA (2023): 7-65B parameters, open foundation models
- LLaMA-2 (2023): 7-70B parameters, 40% more training data
- CodeLlama (2023): 7-34B parameters, specialized for code generation

**Claude Series** (Anthropic):
- Claude-1 (2023): 137B parameters, constitutional AI training
- Claude-2 (2023): 130B parameters, improved safety and steerability

**Other Major Models:**
- PaLM/PaLM-2: Google's 540B parameter models
- Falcon-180B: Open 180B model trained on 3.5T tokens
- Mistral-7B: 7B with Grouped-Query Attention and Sliding-Window Attention
- Flan-T5: Instruction-tuned T5 variants (0.06-11B)

Sources: [pages/models/collection.en.mdx:9-101]()

### Model Size and Performance Trade-offs

```mermaid
graph TD
    subgraph "Small Models (< 10B)"
        Small["Flan-T5 (3B)<br/>GPT-NeoX (6B)<br/>LLaMA (7B)<br/>Mistral (7B)"]
        SmallUse["Use Cases:<br/>- Single GPU deployment<br/>- Low latency applications<br/>- Fine-tuning feasible<br/>- Cost-effective"]
    end
    
    subgraph "Medium Models (10-100B)"
        Medium["LLaMA (13-65B)<br/>Falcon (40B)<br/>Claude-2 (130B)<br/>GPT-3 (175B)"]
        MediumUse["Use Cases:<br/>- Balanced performance/cost<br/>- Multi-GPU deployment<br/>- Complex reasoning tasks<br/>- Production applications"]
    end
    
    subgraph "Large Models (> 100B)"
        Large["GPT-4 (undisclosed)<br/>PaLM (540B)<br/>Falcon (180B)"]
        LargeUse["Use Cases:<br/>- State-of-art performance<br/>- Research applications<br/>- High-value use cases<br/>- Benchmark leaders"]
    end
    
    Small --> SmallUse
    Medium --> MediumUse
    Large --> LargeUse
```

Sources: [pages/models/collection.en.mdx:9-101](), [pages/models/llama.en.mdx:19-28]()

## OpenAI Models: GPT-4 and ChatGPT

### GPT-4 Architecture and Capabilities

GPT-4 represents OpenAI's multimodal LLM documented in [pages/models/gpt-4.en.mdx:1-282](). Key technical features:

**Core Capabilities:**

```mermaid
graph TB
    subgraph "GPT-4 System Architecture"
        API["OpenAI API<br/>gpt-4-1106-preview"]
        
        subgraph "Input Processing"
            TextIn["Text Input<br/>messages array"]
            ImgIn["Image Input<br/>(vision capability)"]
            SystemMsg["System Message<br/>Role/behavior setting"]
        end
        
        subgraph "Model Variants"
            GPT4Base["GPT-4 Base<br/>Multimodal capable"]
            GPT4Turbo["GPT-4 Turbo<br/>128K context<br/>gpt-4-1106-preview"]
            GPT4Vision["GPT-4 Vision<br/>Image understanding"]
        end
        
        subgraph "Output Generation"
            TextOut["Text Output<br/>max 4096 tokens"]
            JSONOut["JSON Mode<br/>Structured output"]
            FunctionOut["Function Calls<br/>Tool integration"]
        end
        
        subgraph "Control Features"
            Seed["Seed Parameter<br/>Deterministic output"]
            Temp["Temperature<br/>Creativity control"]
            SysFingerprint["system_fingerprint<br/>Version tracking"]
        end
    end
    
    TextIn --> API
    ImgIn --> API
    SystemMsg --> API
    
    API --> GPT4Base
    API --> GPT4Turbo
    API --> GPT4Vision
    
    GPT4Base --> TextOut
    GPT4Turbo --> JSONOut
    GPT4Vision --> FunctionOut
    
    Seed --> API
    Temp --> API
    SysFingerprint --> API
```

Sources: [pages/models/gpt-4.en.mdx:14-240]()

**API Implementation Pattern:**

The [pages/models/gpt-4.en.mdx:154-167]() demonstrates the Chat Completions API structure:

```python
from openai import OpenAI
client = OpenAI()

response = client.chat.completions.create(
  model="gpt-4-1106-preview",
  messages=[
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Who won the world series in 2020?"},
    {"role": "assistant", "content": "The Los Angeles Dodgers won..."},
    {"role": "user", "content": "Where was it played?"}
  ]
)
```

**Advanced Features:**

1. **JSON Mode** [pages/models/gpt-4.en.mdx:169-174](): Set `response_format` to `{"type": "json_object"}` to constrain output to valid JSON. The word "JSON" must appear in the system message.

2. **Reproducible Outputs** [pages/models/gpt-4.en.mdx:175-186](): Use `seed` parameter with consistent other parameters to achieve deterministic outputs. Track changes via `system_fingerprint` field.

3. **Function Calling** [pages/models/gpt-4.en.mdx:188-213](): Define functions in API calls for the model to intelligently invoke. Supports parallel function calls for efficiency.

Sources: [pages/models/gpt-4.en.mdx:169-213]()

### ChatGPT Conversational Model

ChatGPT is documented in [pages/models/chatgpt.en.mdx:1-215]() as a specialized conversational interface:

**Message Role System:**

```mermaid
graph LR
    subgraph "Message Roles"
        System["SYSTEM<br/>Defines behavior/tone<br/>Optional but recommended"]
        User["USER<br/>User queries/requests<br/>Required"]
        Assistant["ASSISTANT<br/>Model responses<br/>History context"]
    end
    
    subgraph "API Structure"
        Messages["messages: []<br/>Array of role/content"]
        Model["model: gpt-3.5-turbo<br/>Or gpt-4"]
        Params["temperature, top_p<br/>Generation parameters"]
    end
    
    subgraph "Use Cases"
        MultiTurn["Multi-turn<br/>Conversations<br/>Context preservation"]
        SingleTurn["Single-turn<br/>Task completion<br/>Q&A, classification"]
    end
    
    System --> Messages
    User --> Messages
    Assistant --> Messages
    
    Messages --> Model
    Model --> Params
    
    Model --> MultiTurn
    Model --> SingleTurn
```

Sources: [pages/models/chatgpt.en.mdx:52-135]()

**Key Implementation Details:**

- Models accessed via `gpt-3.5-turbo` (default) or `gpt-4` identifiers
- System message sets persistent behavior: [pages/models/chatgpt.en.mdx:86-93]()
- Conversation history must be included in each request (stateless)
- ChatML (Chat Markup Language) format for future interactions: [pages/models/chatgpt.en.mdx:90]()

Sources: [pages/models/chatgpt.en.mdx:18-158]()

## Open Source Models

### LLaMA Model Family

The LLaMA series represents Meta's open foundation models, documented in [pages/models/llama.en.mdx:1-43]():

**LLaMA-1 Characteristics:**
- Parameter sizes: 7B, 13B, 33B, 65B
- Training: Trained on trillions of publicly available tokens
- Key finding: 7B model performance continues improving beyond 1T tokens
- Performance: LLaMA-13B outperforms GPT-3 (175B) while being 10x smaller
- Efficiency: Can run on single GPU hardware

**Repository:** `facebookresearch/llama` [pages/models/llama.en.mdx:32]()

**LLaMA-2 Improvements:**
- Parameter sizes: 7B, 13B, 70B
- 40% more training data than LLaMA-1
- Dialog-tuned variants: LLaMA-2-Chat
- Commercial use permitted with some restrictions
- Better performance on reasoning and safety benchmarks

Sources: [pages/models/llama.en.mdx:1-43](), [pages/models/collection.en.mdx:14]()

### Instruction-Tuned Models

**Flan-T5** [pages/models/flan.kr.mdx:1-83]() demonstrates instruction tuning at scale:

- Base: T5 encoder-decoder architecture
- Training: 1,800 instruction tasks with and without examples
- Variants: Flan-T5-xxl (11B parameters)
- Key capability: Strong few-shot and zero-shot performance
- Available: `google/flan-t5-xxl` on HuggingFace

**Other Notable Open Models:**

1. **Mistral-7B** [pages/models/collection.en.mdx:12]():
   - Innovations: Grouped-Query Attention, Sliding-Window Attention
   - Size: 7B parameters
   - Checkpoint: `mistralai/Mistral-7B-v0.1`

2. **Falcon-180B** [pages/models/collection.en.mdx:11]():
   - Size: 180B parameters
   - Training: 3.5 trillion tokens
   - Checkpoints: Multiple sizes (7B, 40B, 180B)

3. **Code-Specialized Models**:
   - StarCoder: 15B, state-of-art code model `bigcode/starcoder`
   - CodeGen: 0.35-16B, multi-turn synthesis `salesforce/codegen`
   - CodeLlama: 7-34B, LLaMA fine-tuned for code

Sources: [pages/models/collection.en.mdx:11-31]()

## Model Selection and Usage Patterns

### Selection Criteria

```mermaid
graph TD
    Requirements["Application Requirements"]
    
    Requirements --> Latency{"Low Latency<br/>Required?"}
    Requirements --> Cost{"Budget<br/>Constraints?"}
    Requirements --> Task{"Task<br/>Complexity?"}
    Requirements --> Deploy{"Deployment<br/>Environment?"}
    
    Latency -->|Yes| SmallModel["Small Models<br/>7-13B params<br/>Mistral, LLaMA-7B<br/>GPT-3.5-turbo"]
    Latency -->|No| ConsiderSize["Consider<br/>larger models"]
    
    Cost -->|Limited| OpenSource["Open Source<br/>LLaMA-2, Falcon<br/>Self-hosted"]
    Cost -->|Flexible| Commercial["Commercial APIs<br/>GPT-4, Claude-2<br/>Pay-per-token"]
    
    Task -->|Simple| Efficient["Efficient Models<br/>Flan-T5, Small LLMs"]
    Task -->|Complex| PowerfulModel["Powerful Models<br/>GPT-4, Claude-2<br/>PaLM-2"]
    
    Deploy -->|Cloud| APIModels["API-based<br/>OpenAI, Anthropic<br/>Google PaLM"]
    Deploy -->|On-Prem| LocalModels["Local Deployment<br/>LLaMA-2, Mistral<br/>Falcon"]
```

Sources: [pages/models/collection.en.mdx:1-108](), [pages/models/llama.en.mdx:26-28]()

### Integration Patterns

The repository demonstrates integration across multiple contexts:

**1. RAG Systems** [pages/research/rag.en.mdx:19]():
```
LLM + External Knowledge → Enhanced Responses
- Combines retrieval with generation
- Mitigates hallucination
- Enables knowledge updates without retraining
```

**2. Agent Systems** [pages/research/llm-agents.en.mdx:8-20]():
```
LLM as Brain → Agent Actions
- Planning module
- Memory systems
- Tool integration
- Multi-step reasoning
```

**3. Prompt Engineering Applications**:
- Zero-shot: Direct task completion
- Few-shot: Example-based learning
- Chain-of-Thought: Step-by-step reasoning
- ReAct: Reasoning + Acting patterns

Sources: [pages/research/rag.en.mdx:1-190](), [pages/research/llm-agents.en.mdx:1-166]()

## Model Limitations and Considerations

### Common Limitations Across Models

Based on [pages/models/gpt-4.en.mdx:215-237]() and [pages/risks/biases.en.mdx:1-98]():

**Factuality Issues:**
- Hallucination: Models generate plausible but incorrect information
- Knowledge cutoff: Training data has temporal limits
- Context constraints: Limited by context window size

**Bias Concerns:**
- Distribution bias: Example selection affects outputs
- Order bias: Example ordering influences predictions
- Label bias: Skewed label distributions create biases

**Performance Limitations:**
- Reasoning errors on complex logic
- Mathematical computation accuracy
- Consistency across similar prompts
- High-stakes use cases require validation

**Mitigation Strategies:**
1. Use techniques like Chain-of-Thought for complex reasoning
2. Combine with external tools (calculators, search APIs)
3. Implement validation and fact-checking systems
4. Apply temperature and seed controls for consistency
5. Use RAG for factual grounding

Sources: [pages/models/gpt-4.en.mdx:215-237](), [pages/risks/biases.en.mdx:1-98]()

## File Organization

The model documentation is structured as follows:

```
pages/models/
├── collection.en.mdx      # Comprehensive model catalog
├── collection.kr.mdx      # Korean translation
├── collection.zh.mdx      # Chinese translation
├── gpt-4.en.mdx          # GPT-4 detailed documentation
├── gpt-4.kr.mdx          # Korean translation
├── chatgpt.en.mdx        # ChatGPT documentation
├── llama.en.mdx          # LLaMA documentation
├── llama.kr.mdx          # Korean translation
├── flan.kr.mdx           # Flan-T5 documentation
└── *.mdx                 # Other model-specific docs

img/
├── gpt4-*.png            # GPT-4 screenshots and diagrams
├── chatgpt-*.png         # ChatGPT examples
├── llama-*.png           # LLaMA performance charts
└── flan-*.png            # Flan-T5 visualizations
```

**Content Update Pattern:**
- Model catalog updated as new models release
- Specifications include checkpoints and paper links
- Performance benchmarks included where available
- Translations maintained for major languages (EN, KR, ZH, PT)

Sources: [pages/models/collection.en.mdx:1-108](), [pages/models/gpt-4.en.mdx:1-282](), [pages/models/chatgpt.en.mdx:1-215]()

---

