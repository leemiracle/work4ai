# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/about/index.md](content/about/index.md)
- [content/blog/qwen1.5/index.md](content/blog/qwen1.5/index.md)
- [content/blog/qwen1.5/index.zh.md](content/blog/qwen1.5/index.zh.md)
- [content/blog/qwen2.5-coder/index.md](content/blog/qwen2.5-coder/index.md)
- [content/blog/qwen2.5-coder/index.zh.md](content/blog/qwen2.5-coder/index.zh.md)
- [content/blog/qwen2.5-llm/cases/1_1.json](content/blog/qwen2.5-llm/cases/1_1.json)
- [content/blog/qwen2.5-llm/cases/1_2.json](content/blog/qwen2.5-llm/cases/1_2.json)
- [content/blog/qwen2.5-llm/cases/1_3.json](content/blog/qwen2.5-llm/cases/1_3.json)
- [content/blog/qwen2.5-llm/index.md](content/blog/qwen2.5-llm/index.md)
- [content/blog/qwen2.5-llm/index.zh.md](content/blog/qwen2.5-llm/index.zh.md)
- [content/blog/qwen2.5-math/index.md](content/blog/qwen2.5-math/index.md)
- [content/blog/qwen2.5-math/index.zh.md](content/blog/qwen2.5-math/index.zh.md)
- [content/blog/qwen2.5/index.md](content/blog/qwen2.5/index.md)
- [content/blog/qwen2.5/index.zh.md](content/blog/qwen2.5/index.zh.md)
- [content/blog/qwen3/index.md](content/blog/qwen3/index.md)
- [content/blog/qwen3/index.zh.md](content/blog/qwen3/index.zh.md)
- [content/resources/index.md](content/resources/index.md)
- [static/favicon.png](static/favicon.png)
- [static/favicon/android-chrome-192x192.png](static/favicon/android-chrome-192x192.png)
- [static/favicon/android-chrome-512x512.png](static/favicon/android-chrome-512x512.png)
- [static/favicon/apple-touch-icon.png](static/favicon/apple-touch-icon.png)
- [static/favicon/favicon-16x16.png](static/favicon/favicon-16x16.png)
- [static/favicon/favicon-32x32.png](static/favicon/favicon-32x32.png)
- [static/favicon/favicon.ico](static/favicon/favicon.ico)

</details>



This document provides a high-level introduction to the Qwen model ecosystem documentation repository, covering the website structure, model taxonomy, and content organization. The repository serves as both technical documentation and a showcase platform for the Qwen family of large language models developed by Alibaba Cloud.

For detailed coverage of specific model families, see [Core Model Families](#2). For technical implementation details of the documentation system, see [Documentation System](#6). For deployment and integration guidance, see [Deployment and Integration](#5).

## System Purpose and Architecture

The Qwen documentation repository is a Hugo-based static website that serves multiple purposes:

- **Model Showcase**: Comprehensive announcements and technical details for each Qwen model release
- **Documentation Hub**: Centralized resource for developers and researchers using Qwen models  
- **Community Portal**: Links to repositories, APIs, and community resources
- **Performance Repository**: Benchmark results and comparative analysis across model families

### Overall System Architecture

```mermaid
graph TB
    subgraph "Content Management"
        BlogPosts["content/blog/"]
        Resources["content/resources/"]
        About["content/about/"]
    end
    
    subgraph "Static Site Generation"
        Hugo["Hugo Engine"]
        PaperMod["PaperMod Theme"]
        Config["config.yml"]
    end
    
    subgraph "Deployment Pipeline"
        GitHub["GitHub Repository"]
        Actions["GitHub Actions"]
        Pages["GitHub Pages"]
    end
    
    subgraph "External Integrations"
        HuggingFace["Hugging Face Hub"]
        ModelScope["ModelScope Platform"]
        DashScope["DashScope API"]
    end
    
    BlogPosts --> Hugo
    Resources --> Hugo
    About --> Hugo
    Config --> Hugo
    PaperMod --> Hugo
    
    Hugo --> Actions
    Actions --> Pages
    
    BlogPosts --> HuggingFace
    BlogPosts --> ModelScope
    BlogPosts --> DashScope
```

Sources: [content/blog/](content/blog/), [content/resources/index.md:1-43](), [content/about/index.md:1-36]()

## Model Taxonomy and Evolution

The Qwen ecosystem comprises multiple model families, each targeting different capabilities and use cases. The documentation organizes these models chronologically and by specialization.

### Model Family Hierarchy

```mermaid
graph TB
    subgraph "Generation Timeline"
        Qwen1_5["Qwen1.5 Series"]
        Qwen2_5["Qwen2.5 Series"] 
        Qwen3["Qwen3 Series"]
    end
    
    subgraph "Qwen2.5 Variants"
        Qwen2_5_LLM["Qwen2.5-LLM"]
        Qwen2_5_Coder["Qwen2.5-Coder"]
        Qwen2_5_Math["Qwen2.5-Math"]
    end
    
    subgraph "Model Sizes"
        Small["0.5B-3B Models"]
        Medium["7B-32B Models"]
        Large["72B+ Models"]
        MoE["MoE Models"]
    end
    
    subgraph "Content Organization"
        BlogContent["content/blog/qwen*/"]
        IndexPages["index.md files"]
        ZhPages["index.zh.md files"]
    end
    
    Qwen1_5 --> Qwen2_5
    Qwen2_5 --> Qwen3
    
    Qwen2_5 --> Qwen2_5_LLM
    Qwen2_5 --> Qwen2_5_Coder
    Qwen2_5 --> Qwen2_5_Math
    
    Qwen2_5_LLM --> Small
    Qwen2_5_LLM --> Medium
    Qwen2_5_LLM --> Large
    
    Qwen3 --> MoE
    
    Qwen1_5 --> BlogContent
    Qwen2_5_LLM --> BlogContent
    Qwen2_5_Coder --> BlogContent
    Qwen2_5_Math --> BlogContent
    Qwen3 --> BlogContent
    
    BlogContent --> IndexPages
    BlogContent --> ZhPages
```

Sources: [content/blog/qwen1.5/index.md:1-762](), [content/blog/qwen2.5-llm/index.md:1-626](), [content/blog/qwen2.5-coder/index.md:1-118](), [content/blog/qwen3/index.md:1-375]()

## Content Structure and Organization

The documentation follows a consistent structure across all model releases, with bilingual support (English and Chinese) and standardized sections for technical details, performance metrics, and usage examples.

### Blog Post Structure Pattern

| Section | Purpose | Content Types |
|---------|---------|---------------|
| Introduction | Model announcement and key features | Text, images, buttons |
| Technical Details | Architecture, training methodology | Tables, diagrams, specifications |
| Performance | Benchmark results and comparisons | Tables, charts, metrics |
| Usage Examples | Code samples and integration guides | Code blocks, API calls |
| Resources | Links to repositories and demos | Buttons, external links |

### Hugo Configuration and Theme Integration

The website uses the PaperMod theme with custom configurations for:

- **Multilingual Support**: Automatic language detection and switching
- **Interactive Elements**: Custom shortcodes for buttons and examples
- **Code Highlighting**: Syntax highlighting for multiple programming languages
- **Responsive Design**: Mobile-optimized layouts and navigation

```mermaid
graph LR
    subgraph "Content Types"
        EnglishContent["index.md"]
        ChineseContent["index.zh.md"]
        Assets["static/ resources"]
    end
    
    subgraph "Hugo Processing"
        FrontMatter["YAML Front Matter"]
        Shortcodes["Custom Shortcodes"]
        Templates["Theme Templates"]
    end
    
    subgraph "Output Formats"
        StaticHTML["Static HTML"]
        RSS["RSS Feeds"]
        Sitemap["XML Sitemap"]
    end
    
    EnglishContent --> FrontMatter
    ChineseContent --> FrontMatter
    Assets --> Templates
    
    FrontMatter --> Shortcodes
    Shortcodes --> Templates
    
    Templates --> StaticHTML
    Templates --> RSS
    Templates --> Sitemap
```

Sources: [content/blog/qwen1.5/index.md:1-38](), [content/blog/qwen2.5-llm/index.zh.md:1-38](), [static/favicon.png:1-1]()

## Integration Ecosystem

The documentation serves as a central hub connecting various deployment platforms, development tools, and community resources.

### Platform Distribution Matrix

| Platform | Purpose | Model Access | Integration Level |
|----------|---------|-------------|------------------|
| **Hugging Face** | Model hosting and demos | Direct download | Native transformers support |
| **ModelScope** | China-specific platform | Regional access | Local deployment tools |
| **DashScope** | API services | Cloud endpoints | Commercial integration |
| **GitHub** | Source code and documentation | Repository access | Development workflow |

### Quick Start Integration Pattern

The documentation provides standardized code examples across all model families, following this pattern:

1. **Model Loading**: Using `AutoModelForCausalLM` and `AutoTokenizer`
2. **Input Processing**: Chat template application and tokenization
3. **Generation**: Model inference with configurable parameters
4. **Output Processing**: Response decoding and formatting

This pattern is consistently implemented across all model documentation, as seen in [content/resources/index.md:27-43]() and throughout the blog posts.

Sources: [content/resources/index.md:11-43](), [content/about/index.md:14-36](), [content/blog/qwen2.5-coder/index.md:42-46]()

---

# Page: Core Model Families

# Core Model Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qwen1.5/index.md](content/blog/qwen1.5/index.md)
- [content/blog/qwen1.5/index.zh.md](content/blog/qwen1.5/index.zh.md)
- [content/blog/qwen2.5-coder/index.md](content/blog/qwen2.5-coder/index.md)
- [content/blog/qwen2.5-coder/index.zh.md](content/blog/qwen2.5-coder/index.zh.md)
- [content/blog/qwen2.5-llm/cases/1_1.json](content/blog/qwen2.5-llm/cases/1_1.json)
- [content/blog/qwen2.5-llm/cases/1_2.json](content/blog/qwen2.5-llm/cases/1_2.json)
- [content/blog/qwen2.5-llm/cases/1_3.json](content/blog/qwen2.5-llm/cases/1_3.json)
- [content/blog/qwen2.5-llm/index.md](content/blog/qwen2.5-llm/index.md)
- [content/blog/qwen2.5-llm/index.zh.md](content/blog/qwen2.5-llm/index.zh.md)
- [content/blog/qwen2.5-math/index.md](content/blog/qwen2.5-math/index.md)
- [content/blog/qwen2.5-math/index.zh.md](content/blog/qwen2.5-math/index.zh.md)
- [content/blog/qwen2.5/index.md](content/blog/qwen2.5/index.md)
- [content/blog/qwen2.5/index.zh.md](content/blog/qwen2.5/index.zh.md)

</details>



This document provides a comprehensive overview of the main Qwen model series and their evolution, covering technical specifications, capabilities, and architectural relationships between different model families. It focuses on the three primary generations: Qwen1.5, Qwen2.5, and Qwen3, along with their specialized variants.

For information about specialized domain models (vision, audio, code, math), see [Specialized Model Variants](#3). For technical implementation details and training methodologies, see [Technical Architecture](#4). For deployment and integration guidance, see [Deployment and Integration](#5).

## Model Family Evolution

The Qwen model families represent a progressive evolution in large language model capabilities, with each generation introducing significant architectural and performance improvements.

```mermaid
graph TB
    subgraph "Qwen1.5 Series"
        Qwen15Base["Qwen1.5-Base<br/>0.5B - 110B"]
        Qwen15Chat["Qwen1.5-Chat<br/>Instruction Tuned"]
        Qwen15MoE["Qwen1.5-MoE<br/>A2.7B"]
    end
    
    subgraph "Qwen2.5 Family"
        Qwen25Base["Qwen2.5-Base<br/>0.5B - 72B"]
        Qwen25Chat["Qwen2.5-Instruct<br/>Chat Models"]
        Qwen25Coder["Qwen2.5-Coder<br/>1.5B, 7B, 32B"]
        Qwen25Math["Qwen2.5-Math<br/>1.5B, 7B, 72B"]
    end
    
    subgraph "Qwen3 Generation"
        Qwen3Base["Qwen3-Base<br/>Next Generation"]
        Qwen3Thinking["Qwen3-Thinking<br/>Hybrid Reasoning"]
        Qwen3Advanced["Advanced Variants<br/>Future Models"]
    end
    
    subgraph "API Services"
        QwenPlus["qwen-plus-latest<br/>Flagship Model"]
        QwenTurbo["qwen-turbo-latest<br/>Balanced Performance"]
    end
    
    Qwen15Base --> Qwen25Base
    Qwen15Chat --> Qwen25Chat
    Qwen15MoE --> Qwen25Base
    
    Qwen25Base --> Qwen3Base
    Qwen25Chat --> Qwen3Thinking
    Qwen25Coder --> Qwen3Advanced
    Qwen25Math --> Qwen3Advanced
    
    Qwen25Chat --> QwenPlus
    Qwen25Chat --> QwenTurbo
    
    style Qwen3Base fill:#e1f5fe
    style Qwen3Thinking fill:#f3e5f5
    style QwenPlus fill:#fff3e0
```

**Sources:** [content/blog/qwen1.5/index.md:47-51](), [content/blog/qwen2.5/index.md:60-65](), [content/blog/qwen2.5-llm/index.md:49-54]()

## Qwen1.5 Series Architecture

The Qwen1.5 series marked the transition to native HuggingFace integration and established the foundation for subsequent model families. It introduced standardized model configurations and deployment patterns that became core to the Qwen ecosystem.

```mermaid
graph LR
    subgraph "Model Sizes"
        Q15_05B["Qwen1.5-0.5B<br/>0.49B params"]
        Q15_18B["Qwen1.5-1.8B<br/>1.54B params"]
        Q15_4B["Qwen1.5-4B<br/>3.09B params"]
        Q15_7B["Qwen1.5-7B<br/>7.61B params"]
        Q15_14B["Qwen1.5-14B<br/>14.7B params"]
        Q15_32B["Qwen1.5-32B<br/>32.5B params"]
        Q15_72B["Qwen1.5-72B<br/>72.7B params"]
        Q15_110B["Qwen1.5-110B<br/>110B params"]
        Q15_MoE["Qwen1.5-MoE<br/>A2.7B activated"]
    end
    
    subgraph "Integration Points"
        AutoModel["AutoModelForCausalLM<br/>from_pretrained()"]
        Tokenizer["AutoTokenizer<br/>apply_chat_template()"]
        ConfigJSON["config.json<br/>max_position_embedding"]
        ChatTemplate["tokenizer_config.json<br/>chat_template"]
    end
    
    subgraph "Quantization Formats"
        GPTQ["GPTQ<br/>Int4/Int8"]
        AWQ["AWQ<br/>AutoAWQ"]
        GGUF["GGUF<br/>llama.cpp"]
    end
    
    Q15_7B --> AutoModel
    Q15_72B --> AutoModel
    AutoModel --> Tokenizer
    Tokenizer --> ChatTemplate
    AutoModel --> ConfigJSON
    
    Q15_7B --> GPTQ
    Q15_14B --> AWQ
    Q15_32B --> GGUF
```

**Technical Specifications:**

| Model | Parameters | Context Length | Architecture | License |
|-------|------------|----------------|--------------|---------|
| Qwen1.5-0.5B | 0.49B | 32K | Dense Transformer | Apache 2.0 |
| Qwen1.5-7B | 7.61B | 32K | Dense Transformer | Apache 2.0 |
| Qwen1.5-72B | 72.7B | 32K | Dense Transformer | Apache 2.0 |
| Qwen1.5-MoE | 14.3B total, 2.7B active | 32K | Mixture of Experts | Apache 2.0 |

**Key Features:**
- Native `transformers>=4.37.0` support without `trust_remote_code`
- Unified 32K token context length across all sizes
- Multiple quantization formats for deployment optimization
- Standardized chat template system via `tokenizer.apply_chat_template()`

**Sources:** [content/blog/qwen1.5/index.md:51-57](), [content/blog/qwen1.5/index.md:658-705]()

## Qwen2.5 Family Architecture

The Qwen2.5 family represents a significant advancement with expanded model sizes, enhanced capabilities, and specialized domain variants. It introduces new model scales and architectural improvements while maintaining backward compatibility.

```mermaid
graph TB
    subgraph "Core Language Models"
        Q25_05B["Qwen2.5-0.5B<br/>0.49B params<br/>32K context"]
        Q25_15B["Qwen2.5-1.5B<br/>1.54B params<br/>32K context"]
        Q25_3B["Qwen2.5-3B<br/>3.09B params<br/>32K context"]
        Q25_7B["Qwen2.5-7B<br/>7.61B params<br/>128K context"]
        Q25_14B["Qwen2.5-14B<br/>14.7B params<br/>128K context"]
        Q25_32B["Qwen2.5-32B<br/>32.5B params<br/>128K context"]
        Q25_72B["Qwen2.5-72B<br/>72.7B params<br/>128K context"]
    end
    
    subgraph "Specialized Variants"
        CoderBase["Qwen2.5-Coder-Base<br/>1.5B, 7B, 32B"]
        CoderInstruct["Qwen2.5-Coder-Instruct<br/>5.5T code tokens"]
        MathBase["Qwen2.5-Math-Base<br/>1.5B, 7B, 72B"]
        MathInstruct["Qwen2.5-Math-Instruct<br/>CoT + TIR support"]
        MathRM["Qwen2.5-Math-RM-72B<br/>Reward Model"]
    end
    
    subgraph "API Models"
        QwenPlusAPI["qwen-plus-latest<br/>Flagship Performance"]
        QwenTurboAPI["qwen-turbo-latest<br/>Balanced Speed/Quality"]
    end
    
    Q25_72B --> CoderBase
    Q25_72B --> MathBase
    CoderBase --> CoderInstruct
    MathBase --> MathInstruct
    MathBase --> MathRM
    
    Q25_72B --> QwenPlusAPI
    Q25_32B --> QwenTurboAPI
    
    style CoderInstruct fill:#e8f5e8
    style MathInstruct fill:#fff0f0
    style QwenPlusAPI fill:#f0f8ff
```

**Enhanced Capabilities Matrix:**

| Feature | Qwen1.5 | Qwen2.5 | Improvement |
|---------|---------|---------|-------------|
| Training Data | 7T tokens | 18T tokens | 2.6x increase |
| Context Length | 32K | 32K-128K | Variable by size |
| MMLU Score (72B) | 77.5 | 86.1 | +8.6 points |
| Math Score (72B) | 34.1 | 83.1 | +49 points |
| Code Score (72B) | 41.5 | 86.6 | +45.1 points |
| JSON Generation | Basic | Structured | Enhanced reliability |
| Long Text | 1K tokens | 8K tokens | 8x generation length |

**Architectural Improvements:**
- Variable context lengths optimized per model size
- Enhanced structured data understanding
- Improved multilingual support (29+ languages)
- Better system prompt resilience
- Advanced role-play capabilities

**Sources:** [content/blog/qwen2.5-llm/index.md:69-82](), [content/blog/qwen2.5-llm/index.md:51-67](), [content/blog/qwen2.5-coder/index.md:48-57]()

## Model Access and Distribution

The Qwen model families are distributed through multiple channels, each optimized for different use cases and deployment scenarios.

```mermaid
graph LR
    subgraph "Code Repositories"
        GitHubQwen["QwenLM/Qwen1.5<br/>github.com"]
        GitHubQwen25["QwenLM/Qwen2.5<br/>github.com"]
        GitHubCoder["QwenLM/Qwen2.5-Coder<br/>github.com"]
    end
    
    subgraph "Model Hubs"
        HuggingFace["Qwen/*<br/>huggingface.co"]
        ModelScope["qwen/*<br/>modelscope.cn"]
    end
    
    subgraph "API Services"
        DashScope["DashScope<br/>dashscope.aliyuncs.com"]
        ModelStudio["Model Studio<br/>Alibaba Cloud"]
        TogetherAI["together.ai<br/>Global Access"]
    end
    
    subgraph "Deployment Frameworks"
        vLLM["vLLM>=0.3.0<br/>openai.api_server"]
        SGLang["SGLang>=0.1.11<br/>sglang.launch_server"]
        Ollama["ollama run qwen<br/>Local Deployment"]
        LlamaCpp["llama.cpp<br/>main -m qwen*.gguf"]
    end
    
    GitHubQwen --> HuggingFace
    GitHubQwen25 --> ModelScope
    HuggingFace --> vLLM
    ModelScope --> SGLang
    
    DashScope --> ModelStudio
    HuggingFace --> TogetherAI
    
    vLLM --> Ollama
    SGLang --> LlamaCpp
    
    style DashScope fill:#e8f5e8
    style vLLM fill:#fff0f0
    style Ollama fill:#f0f8ff
```

**API Model Specifications:**

| Model | Endpoint | Context | Input Price | Output Price | Use Case |
|-------|----------|---------|-------------|--------------|----------|
| qwen-plus-latest | dashscope.aliyuncs.com | 128K | ¥0.0008/1K | ¥0.002/1K | Complex reasoning |
| qwen-turbo-latest | dashscope.aliyuncs.com | 128K | ¥0.0003/1K | ¥0.0006/1K | Real-time applications |
| qwen-vl-max-latest | dashscope.aliyuncs.com | 128K | ¥0.02/1K | ¥0.02/1K | Multimodal tasks |

**Integration Code Patterns:**

```python
# Native HuggingFace Integration (Qwen1.5+)
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen2.5-7B-Instruct", 
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct")

# Chat Template Usage
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Tell me about large language models."}
]
text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
```

**Sources:** [content/blog/qwen1.5/index.md:53-56](), [content/blog/qwen2.5/index.md:99-135](), [content/blog/qwen1.5/index.md:707-743]()

## Performance Benchmarks and Capabilities

The evolution from Qwen1.5 to Qwen2.5 demonstrates substantial improvements across multiple domains, with specialized variants achieving state-of-the-art performance in their respective areas.

**Benchmark Progression:**

| Benchmark | Qwen1.5-72B | Qwen2.5-72B | Improvement |
|-----------|-------------|-------------|-------------|
| MMLU | 77.5 | 86.1 | +8.6 |
| BBH | 65.5 | 86.3 | +20.8 |
| MATH | 34.1 | 83.1 | +49.0 |
| HumanEval | 41.5 | 86.6 | +45.1 |
| MBPP | 53.4 | 88.2 | +34.8 |
| Arena-Hard | 48.1 | 81.2 | +33.1 |

**Specialized Model Performance:**

```mermaid
graph TB
    subgraph "Code Generation (Qwen2.5-Coder)"
        HumanEval["HumanEval: 86.6<br/>7B Instruct"]
        MBPP["MBPP: 88.2<br/>7B Instruct"]
        MultiPL["MultiPL-E: 75.1<br/>40+ languages"]
        LiveCode["LiveCodeBench: 55.5<br/>Real-world tasks"]
    end
    
    subgraph "Mathematical Reasoning (Qwen2.5-Math)"
        MathBench["MATH: 87.8<br/>72B TIR mode"]
        GSM8K["GSM8K: 95.8<br/>72B Instruct"]
        AIME["AIME 2024: 20/30<br/>72B TIR RM@256"]
        CollegeMath["CollegeMath: 83.1<br/>72B performance"]
    end
    
    subgraph "Multilingual Capabilities"
        Multi29["29+ Languages<br/>Native support"]
        ChineseEval["Chinese benchmarks<br/>CMMLU, C-Eval"]
        Translation["Translation tasks<br/>Flores-101"]
        MultiModal["Cross-modal understanding<br/>Text + structured data"]
    end
    
    HumanEval --> MultiPL
    MBPP --> LiveCode
    MathBench --> GSM8K
    AIME --> CollegeMath
    Multi29 --> ChineseEval
    Translation --> MultiModal
```

**Sources:** [content/blog/qwen2.5-llm/index.md:285-305](), [content/blog/qwen2.5-coder/index.md:70-93](), [content/blog/qwen2.5-math/index.md:99-116]()

---

# Page: Qwen1.5 Series

# Qwen1.5 Series

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/codeqwen1.5/index.md](content/blog/codeqwen1.5/index.md)
- [content/blog/codeqwen1.5/index.zh.md](content/blog/codeqwen1.5/index.zh.md)
- [content/blog/qwen-max-0428/index.md](content/blog/qwen-max-0428/index.md)
- [content/blog/qwen-max-0428/index.zh.md](content/blog/qwen-max-0428/index.zh.md)
- [content/blog/qwen-moe/index.md](content/blog/qwen-moe/index.md)
- [content/blog/qwen-moe/index.zh.md](content/blog/qwen-moe/index.zh.md)
- [content/blog/qwen1.5-110b/index.md](content/blog/qwen1.5-110b/index.md)
- [content/blog/qwen1.5-110b/index.zh.md](content/blog/qwen1.5-110b/index.zh.md)
- [content/blog/qwen1.5-32b/index.md](content/blog/qwen1.5-32b/index.md)
- [content/blog/qwen1.5-32b/index.zh.md](content/blog/qwen1.5-32b/index.zh.md)
- [content/blog/qwen1.5/index.md](content/blog/qwen1.5/index.md)
- [content/blog/qwen1.5/index.zh.md](content/blog/qwen1.5/index.zh.md)

</details>



This document covers the Qwen1.5 series of foundation language models, including their architecture, model variants, HuggingFace transformers integration, deployment options, and performance benchmarks. For specialized variants like vision-language and audio models, see [Vision and Multimodal Models](#3.1). For code-specific models, see [Code Generation Models](#3.3). For architectural details on the MoE variants, see [Mixture of Experts Architecture](#4.1).

## Architecture and Technical Specifications

Qwen1.5 models are built using the standard Transformer decoder architecture with several key technical innovations:

```mermaid
graph TB
    subgraph "Model Architecture"
        TransformerDecoder["Transformer Decoder"]
        GQA["Grouped Query Attention (GQA)"]
        ContextLength["32K Context Length"]
        MultiLang["Multilingual Support"]
    end
    
    subgraph "HuggingFace Integration"
        AutoModelForCausalLM["AutoModelForCausalLM"]
        AutoTokenizer["AutoTokenizer"]
        ApplyChatTemplate["apply_chat_template()"]
        NoTrustRemoteCode["No trust_remote_code Required"]
    end
    
    subgraph "Model Variants"
        BaseModels["Base Models"]
        ChatModels["Chat Models"]
        MoEVariant["MoE-A2.7B"]
        CodeQwen["CodeQwen1.5"]
    end
    
    TransformerDecoder --> GQA
    TransformerDecoder --> ContextLength
    TransformerDecoder --> MultiLang
    
    AutoModelForCausalLM --> BaseModels
    AutoModelForCausalLM --> ChatModels
    AutoTokenizer --> ApplyChatTemplate
    
    BaseModels --> MoEVariant
    BaseModels --> CodeQwen
```

The key architectural features include:
- **Grouped Query Attention (GQA)**: Enables more efficient inference while maintaining performance
- **32K Context Length**: Uniform support across all model sizes for long-context understanding
- **Multilingual Training**: Support for 12+ languages including Arabic, Spanish, French, German, Russian, Japanese, Korean, and others

Sources: [content/blog/qwen1.5/index.md:51-57](), [content/blog/qwen1.5-32b/index.md:58]()

## Model Size Variants

Qwen1.5 provides a comprehensive range of model sizes to accommodate different computational and performance requirements:

| Model Size | Parameters | Non-Embedding Params | Key Features |
|------------|------------|----------------------|--------------|
| Qwen1.5-0.5B | 0.5B | 0.3B | Smallest variant for resource-constrained environments |
| Qwen1.5-1.8B | 1.8B | 1.2B | Compact model with competitive small-model performance |
| Qwen1.5-4B | 4B | 3.1B | Balanced size for efficiency and capability |
| Qwen1.5-7B | 7B | 6.4B | Popular choice for most applications |
| Qwen1.5-14B | 14B | - | Enhanced reasoning and understanding |
| Qwen1.5-32B | 32B | - | Sweet spot for performance-efficiency balance |
| Qwen1.5-72B | 72B | - | High-performance variant |
| Qwen1.5-110B | 110B | - | Largest standard model in the series |
| Qwen1.5-MoE-A2.7B | 14.3B total, 2.7B active | 2.0B active | Mixture of Experts with 1/3 activation |

```mermaid
graph LR
    subgraph "Model Size Progression"
        Qwen05B["Qwen1.5-0.5B<br/>0.5B params"]
        Qwen18B["Qwen1.5-1.8B<br/>1.8B params"]
        Qwen4B["Qwen1.5-4B<br/>4B params"]
        Qwen7B["Qwen1.5-7B<br/>7B params"]
        Qwen14B["Qwen1.5-14B<br/>14B params"]
        Qwen32B["Qwen1.5-32B<br/>32B params"]
        Qwen72B["Qwen1.5-72B<br/>72B params"]
        Qwen110B["Qwen1.5-110B<br/>110B params"]
    end
    
    subgraph "Specialized Variants"
        QwenMoE["Qwen1.5-MoE-A2.7B<br/>14.3B total, 2.7B active"]
        CodeQwen["CodeQwen1.5-7B<br/>Code specialist"]
    end
    
    Qwen05B --> Qwen18B --> Qwen4B --> Qwen7B --> Qwen14B --> Qwen32B --> Qwen72B --> Qwen110B
    Qwen7B -.-> QwenMoE
    Qwen7B -.-> CodeQwen
```

Sources: [content/blog/qwen1.5/index.md:50](), [content/blog/qwen-moe/index.md:47-49](), [content/blog/qwen1.5-110b/index.md:48]()

## HuggingFace Transformers Integration

A major advancement in Qwen1.5 is its native integration with HuggingFace transformers, eliminating the need for `trust_remote_code`:

```mermaid
graph TB
    subgraph "Legacy Qwen Usage"
        OldCode["AutoModelForCausalLM.from_pretrained()<br/>trust_remote_code=True"]
        CustomCode["Custom Code Required"]
    end
    
    subgraph "Qwen1.5 Native Integration"
        NewCode["AutoModelForCausalLM.from_pretrained()<br/>No trust_remote_code needed"]
        TransformersCore["transformers>=4.37.0"]
        ChatTemplate["tokenizer.apply_chat_template()"]
        StandardGenerate["model.generate()"]
    end
    
    subgraph "Usage Pattern"
        LoadModel["Load Model"]
        PrepareInput["Prepare Messages"]
        ApplyTemplate["Apply Chat Template"]
        Tokenize["Tokenize"]
        Generate["Generate Response"]
        Decode["Decode Output"]
    end
    
    TransformersCore --> NewCode
    NewCode --> LoadModel
    LoadModel --> PrepareInput
    PrepareInput --> ApplyTemplate
    ChatTemplate --> ApplyTemplate
    ApplyTemplate --> Tokenize
    Tokenize --> Generate
    StandardGenerate --> Generate
    Generate --> Decode
```

The integration enables standard usage patterns without custom code:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Direct loading without trust_remote_code
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen1.5-7B-Chat", device_map="auto")
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen1.5-7B-Chat")

# Standard chat template usage
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": prompt}
]
text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
```

Sources: [content/blog/qwen1.5/index.md:658-701](), [content/blog/qwen1.5/index.zh.md:657-701]()

## Deployment and Inference Frameworks

Qwen1.5 integrates with major deployment and inference frameworks:

```mermaid
graph TB
    subgraph "Inference Frameworks"
        vLLM["vLLM<br/>High-performance serving"]
        SGLang["SGLang<br/>Structured generation"]
        llamacpp["llama.cpp<br/>Local inference"]
        Ollama["Ollama<br/>Easy deployment"]
    end
    
    subgraph "Quantization Support"
        AutoAWQ["AutoAWQ<br/>AWQ quantization"]
        AutoGPTQ["AutoGPTQ<br/>GPTQ quantization"]
        GGUF["GGUF<br/>llama.cpp format"]
        Int4["Int4 Models"]
        Int8["Int8 Models"]
    end
    
    subgraph "Training Frameworks"
        Axolotl["Axolotl<br/>Fine-tuning"]
        LLaMAFactory["LLaMA-Factory<br/>Training pipeline"]
        HFTrainer["HuggingFace Trainer"]
        PEFT["PEFT<br/>Parameter-efficient training"]
    end
    
    subgraph "API Services"
        DashScope["DashScope API"]
        TogetherAI["together.ai"]
        OpenAICompat["OpenAI-compatible endpoints"]
    end
    
    vLLM --> OpenAICompat
    SGLang --> OpenAICompat
    AutoAWQ --> Int4
    AutoGPTQ --> Int4
    AutoGPTQ --> Int8
    llamacpp --> GGUF
```

### vLLM Integration

```bash
# Start OpenAI-compatible API server
python -m vllm.entrypoints.openai.api_server --model Qwen/Qwen1.5-7B-Chat

# Usage with curl
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{"model": "Qwen/Qwen1.5-7B-Chat", "messages": [...]}'
```

### Ollama Integration

```bash
# Direct usage
ollama run qwen
```

Sources: [content/blog/qwen1.5/index.md:53-56](), [content/blog/qwen1.5/index.md:707-737]()

## Performance Benchmarks

### Base Model Capabilities

Qwen1.5 demonstrates strong performance across fundamental language model benchmarks:

| Model | MMLU | C-Eval | GSM8K | MATH | HumanEval | MBPP | BBH | CMMLU |
|-------|------|---------|-------|------|-----------|------|-----|--------|
| Qwen1.5-7B | 61.0 | 74.1 | 62.5 | 20.3 | 36.0 | 37.4 | 40.2 | 73.1 |
| Qwen1.5-14B | 67.6 | 78.7 | 70.1 | 29.2 | 37.8 | 44.0 | 53.7 | 77.6 |
| Qwen1.5-32B | 73.4 | 83.5 | 77.4 | 36.1 | 37.2 | 49.4 | 66.8 | 82.3 |
| Qwen1.5-72B | 77.5 | 84.1 | 79.5 | 34.1 | 41.5 | 53.4 | 65.5 | 83.5 |
| Qwen1.5-110B | 80.4 | - | 85.4 | 49.6 | 52.4 | 58.1 | 74.8 | - |

### Chat Model Alignment

Chat models demonstrate strong human preference alignment:

| Model | MT-Bench | AlpacaEval 2.0 Win Rate | Average Length |
|-------|----------|-------------------------|----------------|
| Qwen1.5-7B-Chat | 7.60 | 13.20 | 1606 |
| Qwen1.5-14B-Chat | 7.91 | 19.7 | 1608 |
| Qwen1.5-32B-Chat | 8.30 | 27.49 | - |
| Qwen1.5-72B-Chat | 8.61 | 27.18 | 1600 |
| Qwen1.5-110B-Chat | 8.88 | 43.90 | - |

### Multilingual Performance

Performance across 12 languages in exams, understanding, translation, and math:

| Model | Exams | Understanding | Math | Translation | Average |
|-------|-------|---------------|------|-------------|---------|
| Qwen1.5-7B | 47.70 | 67.63 | 37.27 | 28.36 | 45.2 |
| Qwen1.5-14B | 55.72 | 74.10 | 49.93 | 31.69 | 52.9 |
| Qwen1.5-32B | 61.57 | 76.48 | 56.13 | 33.46 | 56.9 |
| Qwen1.5-72B | 66.35 | 78.16 | 61.67 | 35.57 | 60.4 |

Sources: [content/blog/qwen1.5/index.md:67-84](), [content/blog/qwen1.5/index.md:112-143](), [content/blog/qwen1.5/index.md:170-185]()

## Long Context Capabilities

All Qwen1.5 models support 32K token context length with strong performance on the L-Eval benchmark:

```mermaid
graph LR
    subgraph "Long Context Evaluation"
        LEval["L-Eval Benchmark"]
        Coursera["Coursera Tasks"]
        GSM["GSM Math"]
        QuALITY["QuALITY Reading"]
        TOEFL["TOEFL Comprehension"]
        SFiction["Science Fiction"]
    end
    
    subgraph "Context Configuration"
        MaxPosEmb["max_position_embedding"]
        SlidingWindow["sliding_window"]
        ConfigJSON["config.json"]
    end
    
    subgraph "Performance Results"
        Qwen7B["Qwen1.5-7B-Chat: 65.16"]
        Qwen14B["Qwen1.5-14B-Chat: 76.44"]
        Qwen72B["Qwen1.5-72B-Chat: 78.12"]
        GPT35["GPT-3.5-turbo-16k: 70.43"]
        GPT4["GPT4-32k: 82.62"]
    end
    
    LEval --> Coursera
    LEval --> GSM
    LEval --> QuALITY
    LEval --> TOEFL
    LEval --> SFiction
    
    ConfigJSON --> MaxPosEmb
    ConfigJSON --> SlidingWindow
```

Sources: [content/blog/qwen1.5/index.md:196-211]()

## External System Integration

Qwen1.5 demonstrates strong capabilities for connecting with external systems through RAG, tool use, and code interpretation:

### RAG Performance
- RGB English benchmark: Qwen1.5-72B achieves 81.67 on Noise tasks, 48.67 on Rejection
- RGB Chinese benchmark: Strong performance with 76.00 on Noise, 51.00 on Rejection

### Tool Usage
- Tool Selection accuracy: 95.14% (Qwen1.5-72B)
- Tool Input quality (Rouge-L): 91.14%
- False Positive handling: 98.51% accuracy

### Code Interpreter
- Math tasks: 73.1% accuracy (Qwen1.5-72B)
- Visualization tasks: 52.3% hard, 50.6% easy
- General executable rate: 87.9%

Sources: [content/blog/qwen1.5/index.md:217-654]()

## Development Usage Patterns

### Standard Loading Pattern

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model without trust_remote_code
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen1.5-14B-Chat",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen1.5-14B-Chat")
```

### Chat Interface Pattern

```python
# Prepare conversation
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": prompt}
]

# Apply chat template
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

# Generate response
model_inputs = tokenizer([text], return_tensors="pt").to(device)
generated_ids = model.generate(model_inputs.input_ids, max_new_tokens=512)
response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

### Quantized Model Usage

Available quantization formats:
- **GPTQ**: `Qwen/Qwen1.5-7B-Chat-GPTQ-Int4`, `Qwen/Qwen1.5-7B-Chat-GPTQ-Int8`
- **AWQ**: `Qwen/Qwen1.5-7B-Chat-AWQ`
- **GGUF**: For llama.cpp integration

Sources: [content/blog/qwen1.5/index.md:670-705]()

---

# Page: Qwen2.5 Family

# Qwen2.5 Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qwen2.5-1m/index.md](content/blog/qwen2.5-1m/index.md)
- [content/blog/qwen2.5-1m/index.zh.md](content/blog/qwen2.5-1m/index.zh.md)
- [content/blog/qwen2.5-coder/index.md](content/blog/qwen2.5-coder/index.md)
- [content/blog/qwen2.5-coder/index.zh.md](content/blog/qwen2.5-coder/index.zh.md)
- [content/blog/qwen2.5-llm/cases/1_1.json](content/blog/qwen2.5-llm/cases/1_1.json)
- [content/blog/qwen2.5-llm/cases/1_2.json](content/blog/qwen2.5-llm/cases/1_2.json)
- [content/blog/qwen2.5-llm/cases/1_3.json](content/blog/qwen2.5-llm/cases/1_3.json)
- [content/blog/qwen2.5-llm/index.md](content/blog/qwen2.5-llm/index.md)
- [content/blog/qwen2.5-llm/index.zh.md](content/blog/qwen2.5-llm/index.zh.md)
- [content/blog/qwen2.5-math/index.md](content/blog/qwen2.5-math/index.md)
- [content/blog/qwen2.5-math/index.zh.md](content/blog/qwen2.5-math/index.zh.md)
- [content/blog/qwen2.5-max/index.md](content/blog/qwen2.5-max/index.md)
- [content/blog/qwen2.5-max/index.zh.md](content/blog/qwen2.5-max/index.zh.md)
- [content/blog/qwen2.5/index.md](content/blog/qwen2.5/index.md)
- [content/blog/qwen2.5/index.zh.md](content/blog/qwen2.5/index.zh.md)

</details>



The Qwen2.5 Family represents the second major iteration of the Qwen language model series, comprising specialized variants optimized for different domains and use cases. This document covers the technical architecture, model specifications, capabilities, and deployment patterns for the complete Qwen2.5 ecosystem including base language models, domain-specific variants (Coder, Math), and extended context models.

For information about earlier model generations, see [Qwen1.5 Series](#2.1). For the latest generation with advanced reasoning capabilities, see [Qwen3 and Advanced Models](#2.3).

## Model Architecture Overview

The Qwen2.5 Family follows a unified transformer architecture with decoder-only design across all variants, while incorporating specialized training regimens and data compositions for different domains.

```mermaid
graph TB
    subgraph "Qwen2.5 Base Models"
        Q25_05B["Qwen2.5-0.5B<br/>0.49B params"]
        Q25_15B["Qwen2.5-1.5B<br/>1.54B params"]
        Q25_3B["Qwen2.5-3B<br/>3.09B params"]
        Q25_7B["Qwen2.5-7B<br/>7.61B params"]
        Q25_14B["Qwen2.5-14B<br/>14.7B params"]
        Q25_32B["Qwen2.5-32B<br/>32.5B params"]
        Q25_72B["Qwen2.5-72B<br/>72.7B params"]
    end
    
    subgraph "Specialized Variants"
        Coder15B["Qwen2.5-Coder-1.5B<br/>5.5T code tokens"]
        Coder7B["Qwen2.5-Coder-7B<br/>5.5T code tokens"]
        Coder32B["Qwen2.5-Coder-32B<br/>In Development"]
        Math15B["Qwen2.5-Math-1.5B<br/>CoT + TIR"]
        Math7B["Qwen2.5-Math-7B<br/>CoT + TIR"]
        Math72B["Qwen2.5-Math-72B<br/>CoT + TIR"]
    end
    
    subgraph "Extended Models"
        Q25_Max["Qwen2.5-Max<br/>MoE Architecture<br/>20T+ tokens"]
        Q25_1M_7B["Qwen2.5-7B-1M<br/>1M context length"]
        Q25_1M_14B["Qwen2.5-14B-1M<br/>1M context length"]
    end
    
    Q25_7B --> Coder7B
    Q25_15B --> Coder15B
    Q25_7B --> Math7B
    Q25_15B --> Math15B
    Q25_72B --> Math72B
    Q25_7B --> Q25_1M_7B
    Q25_14B --> Q25_1M_14B
```

Sources: [content/blog/qwen2.5-llm/index.md:70-82](), [content/blog/qwen2.5-coder/index.md:48-56](), [content/blog/qwen2.5-math/index.md:57-59]()

## Model Specifications

The Qwen2.5 Family spans multiple parameter scales with consistent architectural principles while varying context lengths and specialized capabilities.

| Model | Parameters | Non-Emb Params | Layers | Heads (KV) | Context Length | License |
|-------|------------|----------------|--------|------------|----------------|---------|
| `Qwen2.5-0.5B` | 0.49B | 0.36B | 24 | 14/2 | 32K | Apache 2.0 |
| `Qwen2.5-1.5B` | 1.54B | 1.31B | 28 | 12/2 | 32K | Apache 2.0 |
| `Qwen2.5-3B` | 3.09B | 2.77B | 36 | 16/2 | 32K | Qwen Research |
| `Qwen2.5-7B` | 7.61B | 6.53B | 28 | 28/4 | 128K | Apache 2.0 |
| `Qwen2.5-14B` | 14.7B | 13.1B | 48 | 40/8 | 128K | Apache 2.0 |
| `Qwen2.5-32B` | 32.5B | 31.0B | 64 | 40/8 | 128K | Apache 2.0 |
| `Qwen2.5-72B` | 72.7B | 70.0B | 80 | 64/8 | 128K | Qwen License |

All models support generation lengths up to 8K tokens and maintain multilingual capabilities across 29+ languages.

Sources: [content/blog/qwen2.5-llm/index.zh.md:73-81](), [content/blog/qwen2.5-llm/index.md:73-81]()

## Training Data and Methodology

```mermaid
graph LR
    subgraph "Pre-training Data"
        BaseData["18T tokens<br/>General corpus"]
        CodeData["5.5T tokens<br/>Code-specific<br/>(Coder variants)"]
        MathData["1T+ tokens<br/>Math Corpus v2<br/>(Math variants)"]
    end
    
    subgraph "Training Stages"
        PreTrain["Pre-training<br/>Qwen2.5 base"]
        SFT["Supervised Fine-tuning<br/>Instruction following"]
        RLHF["RLHF/DPO<br/>Human alignment"]
        Specialized["Domain Specialization<br/>Coder/Math variants"]
    end
    
    subgraph "Model Outputs"
        BaseModels["Qwen2.5-{size}"]
        InstructModels["Qwen2.5-{size}-Instruct"]
        CoderModels["Qwen2.5-Coder-{size}"]
        MathModels["Qwen2.5-Math-{size}"]
    end
    
    BaseData --> PreTrain
    CodeData --> Specialized
    MathData --> Specialized
    PreTrain --> SFT
    SFT --> RLHF
    PreTrain --> BaseModels
    RLHF --> InstructModels
    Specialized --> CoderModels
    Specialized --> MathModels
```

The Qwen2.5 Family utilizes significantly expanded training data compared to Qwen2, scaling from 7T to 18T tokens for base models. Specialized variants incorporate domain-specific corpora with targeted training methodologies.

Sources: [content/blog/qwen2.5-llm/index.md:51-66](), [content/blog/qwen2.5-coder/index.md:54-56](), [content/blog/qwen2.5-math/index.md:70-79]()

## Specialized Model Variants

### Qwen2.5-Coder Series

The `Qwen2.5-Coder` models are specialized for programming tasks, trained on 5.5 trillion tokens of code-related data including source code, text-code grounding, and synthetic data.

**Key Capabilities:**
- Support for 92 programming languages
- Code generation, completion, and repair
- Multi-programming language expertise
- Enhanced code reasoning abilities

**Available Sizes:**
- `Qwen2.5-Coder-1.5B` / `Qwen2.5-Coder-1.5B-Instruct`
- `Qwen2.5-Coder-7B` / `Qwen2.5-Coder-7B-Instruct`
- `Qwen2.5-Coder-32B` (in development)

Sources: [content/blog/qwen2.5-coder/index.md:48-61]()

### Qwen2.5-Math Series

The `Qwen2.5-Math` models incorporate specialized mathematical reasoning capabilities supporting both Chain-of-Thought (CoT) and Tool-Integrated Reasoning (TIR) approaches.

**Technical Features:**
- Bilingual support (Chinese and English)
- CoT reasoning for step-by-step solutions
- TIR capabilities with Python interpreter integration
- Enhanced computational accuracy for complex mathematical operations

**Training Components:**
- Math Corpus v2 with 1T+ tokens
- Reward model `Qwen2.5-Math-RM-72B` for training optimization
- Iterative data synthesis using base model outputs

**Model Variants:**
- `Qwen2.5-Math-1.5B` / `Qwen2.5-Math-1.5B-Instruct`
- `Qwen2.5-Math-7B` / `Qwen2.5-Math-7B-Instruct`  
- `Qwen2.5-Math-72B` / `Qwen2.5-Math-72B-Instruct`

Sources: [content/blog/qwen2.5-math/index.md:57-79](), [content/blog/qwen2.5-math/index.zh.md:57-79]()

## Extended Context Models

### Qwen2.5-1M Series

The `Qwen2.5-1M` models extend context processing capabilities to 1 million tokens through progressive training and length extrapolation techniques.

```mermaid
graph TB
    subgraph "Training Pipeline"
        Start["Qwen2.5 Base<br/>4K context"]
        PreTrain["Progressive Pre-training<br/>4K → 256K"]
        SFT1["SFT Stage 1<br/>Short instructions (32K)"]
        SFT2["SFT Stage 2<br/>Mixed short/long (256K)"]
        RL["Reinforcement Learning<br/>Short texts (8K)"]
    end
    
    subgraph "Length Extrapolation"
        DCA["Dual Chunk Attention<br/>Position remapping"]
        Sparse["Sparse Attention<br/>MInference optimization"]
        Chunked["Chunked Prefill<br/>Memory optimization"]
    end
    
    subgraph "Inference Framework"
        vLLM["vLLM Integration<br/>Custom branch"]
        Optimization["3x-7x Speed<br/>Improvement"]
    end
    
    Start --> PreTrain
    PreTrain --> SFT1
    SFT1 --> SFT2
    SFT2 --> RL
    RL --> DCA
    DCA --> Sparse
    Sparse --> Chunked
    Chunked --> vLLM
    vLLM --> Optimization
```

**Technical Innovations:**
- Dual Chunk Attention (DCA) for position extrapolation
- Sparse attention mechanisms with MInference optimization
- Chunked prefill for memory efficiency
- Custom vLLM integration for deployment

Sources: [content/blog/qwen2.5-1m/index.md:99-147]()

### Qwen2.5-Max

The `Qwen2.5-Max` represents a large-scale Mixture-of-Experts (MoE) architecture trained on 20+ trillion tokens, positioned as a flagship model competing with proprietary systems.

**Architecture Characteristics:**
- MoE design for efficient scaling
- Extensive pre-training corpus (20T+ tokens)
- Advanced post-training with SFT and RLHF
- API-only availability through Alibaba Cloud

Sources: [content/blog/qwen2.5-max/index.md:50-67]()

## Performance Characteristics

```mermaid
graph TB
    subgraph "Capability Matrix"
        General["General Language<br/>MMLU: 86.1 (72B)<br/>BBH: 86.3 (72B)"]
        Coding["Programming<br/>HumanEval: 84.8 (7B-Instruct)<br/>MBPP: 88.2 (72B-Instruct)"]
        Math["Mathematics<br/>MATH: 83.1 (72B-Instruct)<br/>GSM8K: 95.8 (72B-Instruct)"]
        LongContext["Long Context<br/>1M tokens (1M variants)<br/>128K tokens (standard)"]
    end
    
    subgraph "Model Scale Performance"
        Small["Small Models<br/>0.5B-3B<br/>Edge deployment"]
        Medium["Medium Models<br/>7B-14B<br/>Balanced performance"]
        Large["Large Models<br/>32B-72B<br/>Maximum capability"]
        Specialized["Specialized Models<br/>Domain expertise<br/>Targeted optimization"]
    end
    
    General --> Medium
    Coding --> Specialized
    Math --> Specialized
    LongContext --> Large
    Medium --> Large
    Small --> Medium
```

Sources: [content/blog/qwen2.5-llm/index.md:104-298](), [content/blog/qwen2.5-coder/index.md:66-92](), [content/blog/qwen2.5-math/index.md:95-121]()

## API and Deployment Access

### Cloud API Services

The Qwen2.5 Family is available through Alibaba Cloud Model Studio with OpenAI-compatible APIs:

- `qwen-plus-latest` / `qwen-plus-0919`: Flagship model with top-tier performance
- `qwen-turbo-latest` / `qwen-turbo-0919`: Balanced model for real-time applications  
- `qwen-max-2025-01-25`: Latest MoE model with enhanced capabilities

**API Integration Example:**
```python
from openai import OpenAI
client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)
```

Sources: [content/blog/qwen2.5-llm/index.zh.md:98-135](), [content/blog/qwen2.5-max/index.md:80-100]()

### Local Deployment Options

**Hugging Face Transformers:**
```python
from transformers import AutoModelForCausalLM, AutoTokenizer
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-7B-Instruct")
```

**vLLM Serving:**
```bash
vllm serve Qwen/Qwen2.5-7B-Instruct --enable-auto-tool-choice
```

**Extended Context Deployment (1M models):**
```bash
vllm serve Qwen/Qwen2.5-7B-Instruct-1M \
  --tensor-parallel-size 4 \
  --max-model-len 1010000 \
  --enable-chunked-prefill
```

Sources: [content/blog/qwen2.5-llm/index.zh.md:240-276](), [content/blog/qwen2.5-1m/index.md:173-196]()

## Integration Ecosystem

The Qwen2.5 Family supports extensive integration with development frameworks and deployment platforms:

**Fine-tuning Frameworks:** ChatLearn, LLaMA-Factory, Axolotl, Swift, XTuner
**Quantization Tools:** AutoGPTQ, AutoAWQ, Neural Compressor  
**Deployment Platforms:** vLLM, SGLang, Ollama
**Development Tools:** Qwen-Agent, tool calling support, JSON output generation

The models maintain compatibility with standard transformer architectures while providing enhanced capabilities through specialized training and architectural optimizations.

Sources: [content/blog/qwen2.5/index.zh.md:284-293]()

---

# Page: Qwen3 and Advanced Models

# Qwen3 and Advanced Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qwen3-coder/cases/demo1.json](content/blog/qwen3-coder/cases/demo1.json)
- [content/blog/qwen3-coder/cases/demo2.json](content/blog/qwen3-coder/cases/demo2.json)
- [content/blog/qwen3-coder/cases/demo3.json](content/blog/qwen3-coder/cases/demo3.json)
- [content/blog/qwen3-coder/cases/demo4.json](content/blog/qwen3-coder/cases/demo4.json)
- [content/blog/qwen3-coder/cases/demo5.json](content/blog/qwen3-coder/cases/demo5.json)
- [content/blog/qwen3-coder/cases/demo6.json](content/blog/qwen3-coder/cases/demo6.json)
- [content/blog/qwen3-coder/cases/demo7.json](content/blog/qwen3-coder/cases/demo7.json)
- [content/blog/qwen3-coder/index.md](content/blog/qwen3-coder/index.md)
- [content/blog/qwen3-coder/index.zh.md](content/blog/qwen3-coder/index.zh.md)
- [content/blog/qwen3/index.md](content/blog/qwen3/index.md)
- [content/blog/qwen3/index.zh.md](content/blog/qwen3/index.zh.md)
- [content/blog/qwq-max-preview/index.md](content/blog/qwq-max-preview/index.md)
- [content/blog/qwq-max-preview/index.zh.md](content/blog/qwq-max-preview/index.zh.md)

</details>



This document covers the latest generation Qwen3 model family, featuring hybrid thinking capabilities, advanced reasoning architectures, and specialized variants including Qwen3-Coder and QwQ reasoning models. For information about earlier Qwen model generations, see [Qwen1.5 Series](#2.1) and [Qwen2.5 Family](#2.2). For deployment and integration details, see [Platform Distribution and APIs](#5.1).

## Model Architecture Overview

Qwen3 represents a significant advancement in the Qwen family, introducing hybrid thinking capabilities and advanced mixture-of-experts (MoE) architectures. The family includes dense models ranging from 0.6B to 32B parameters, MoE models up to 235B total parameters, and specialized variants for coding and reasoning tasks.

### Qwen3 Model Variants

```mermaid
graph TB
    subgraph "Dense Models"
        Qwen3_0_6B["Qwen3-0.6B<br/>28 layers, 16/8 heads<br/>32K context"]
        Qwen3_1_7B["Qwen3-1.7B<br/>28 layers, 16/8 heads<br/>32K context"]
        Qwen3_4B["Qwen3-4B<br/>36 layers, 32/8 heads<br/>32K context"]
        Qwen3_8B["Qwen3-8B<br/>36 layers, 32/8 heads<br/>128K context"]
        Qwen3_14B["Qwen3-14B<br/>40 layers, 40/8 heads<br/>128K context"]
        Qwen3_32B["Qwen3-32B<br/>64 layers, 64/8 heads<br/>128K context"]
    end
    
    subgraph "MoE Models"
        Qwen3_30B_A3B["Qwen3-30B-A3B<br/>48 layers, 32/4 heads<br/>128/8 experts, 128K context"]
        Qwen3_235B_A22B["Qwen3-235B-A22B<br/>94 layers, 64/4 heads<br/>128/8 experts, 128K context"]
    end
    
    subgraph "Specialized Variants"
        Qwen3_Coder["Qwen3-Coder-480B-A35B<br/>MoE, 256K native context<br/>1M with YaRN"]
        QwQ_Max["QwQ-Max-Preview<br/>Built on Qwen2.5-Max<br/>Deep reasoning focus"]
    end
    
    Qwen3_0_6B --> Qwen3_1_7B --> Qwen3_4B --> Qwen3_8B --> Qwen3_14B --> Qwen3_32B
    Qwen3_30B_A3B --> Qwen3_235B_A22B
    Qwen3_32B -.-> Qwen3_Coder
    Qwen3_235B_A22B -.-> QwQ_Max
```

**Sources:** [content/blog/qwen3/index.zh.md:66-80](), [content/blog/qwen3-coder/index.md:47-49]()

## Hybrid Thinking Capabilities

Qwen3 introduces a novel hybrid approach with two distinct operational modes controlled through the `enable_thinking` parameter in the tokenizer's `apply_chat_template` method.

### Thinking Mode Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        UserPrompt["User Prompt"]
        ChatTemplate["tokenizer.apply_chat_template"]
        EnableThinking["enable_thinking=True/False"]
    end
    
    subgraph "Model Processing"
        ThinkingMode["Thinking Mode<br/>Step-by-step reasoning"]
        NonThinkingMode["Non-Thinking Mode<br/>Direct response"]
        SoftSwitch["/think, /no_think<br/>Dynamic switching"]
    end
    
    subgraph "Output Processing"
        ThinkingContent["thinking_content<br/>tokenizer.decode(output_ids[:index])"]
        FinalContent["final_content<br/>tokenizer.decode(output_ids[index:])"]
        ThinkTokens["</think> tokens (151668)"]
    end
    
    UserPrompt --> ChatTemplate
    EnableThinking --> ChatTemplate
    ChatTemplate --> ThinkingMode
    ChatTemplate --> NonThinkingMode
    SoftSwitch --> ThinkingMode
    SoftSwitch --> NonThinkingMode
    
    ThinkingMode --> ThinkTokens
    ThinkTokens --> ThinkingContent
    ThinkTokens --> FinalContent
    NonThinkingMode --> FinalContent
```

**Sources:** [content/blog/qwen3/index.zh.md:187-208](), [content/blog/qwen3/index.md:242-245]()

The thinking budget control mechanism allows scalable performance improvements correlated with computational reasoning allocation, enabling cost-effective task-specific optimization.

## Technical Implementation

### Core Model Classes and Methods

The Qwen3 implementation leverages standard Hugging Face transformers with specialized tokenizer enhancements:

| Component | Class/Method | Purpose |
|-----------|--------------|---------|
| Model Loading | `AutoModelForCausalLM.from_pretrained()` | Load model with auto dtype and device mapping |
| Tokenization | `AutoTokenizer.from_pretrained()` | Handle chat templates and special tokens |
| Chat Template | `tokenizer.apply_chat_template()` | Process conversations with thinking mode control |
| Generation | `model.generate()` | Text generation with configurable parameters |
| Parsing | `tokenizer.decode()` | Extract thinking content and final responses |

**Sources:** [content/blog/qwen3/index.zh.md:164-174](), [content/blog/qwen3/index.md:169-181]()

### Deployment Framework Integration

```mermaid
graph TB
    subgraph "Model Distribution"
        HuggingFace["Hugging Face<br/>transformers library"]
        ModelScope["ModelScope<br/>China platform"]
        Kaggle["Kaggle Models<br/>Public access"]
    end
    
    subgraph "Deployment Frameworks"
        SGLang["SGLang<br/>sglang.launch_server<br/>--reasoning-parser qwen3"]
        vLLM["vLLM<br/>vllm serve<br/>--enable-reasoning"]
        Ollama["Ollama<br/>ollama run qwen3:30b-a3b"]
        LMStudio["LMStudio<br/>Local deployment"]
        LlamaCpp["llama.cpp<br/>C++ inference"]
        KTransformers["KTransformers<br/>Optimized inference"]
    end
    
    subgraph "API Compatibility"
        OpenAIAPI["OpenAI Compatible API<br/>chat.completions.create"]
        DashScope["DashScope API<br/>Alibaba Cloud endpoint"]
    end
    
    HuggingFace --> SGLang
    HuggingFace --> vLLM
    ModelScope --> Ollama
    
    SGLang --> OpenAIAPI
    vLLM --> OpenAIAPI
    DashScope --> OpenAIAPI
```

**Sources:** [content/blog/qwen3/index.zh.md:223-237](), [content/blog/qwen3/index.md:228-240]()

## Qwen3-Coder: Agentic Programming

Qwen3-Coder represents a specialized variant optimized for software engineering tasks with enhanced agentic capabilities.

### Architecture Specifications

| Model | Parameters | Context | Training Focus |
|-------|------------|---------|----------------|
| Qwen3-Coder-480B-A35B-Instruct | 480B total, 35B active | 256K native, 1M with YaRN | Agentic coding, SWE-Bench |

The model employs scaled Code RL training on diverse real-world coding tasks, implementing execution-driven reinforcement learning with automatic test case scaling.

### Development Tool Integration

```mermaid
graph LR
    subgraph "CLI Tools"
        QwenCode["@qwen-code/qwen-code<br/>npm package<br/>Enhanced parser"]
        ClaudeCode["@anthropic-ai/claude-code<br/>Compatible integration"]
        CCRDashScope["ccr-dashscope<br/>Configuration utility"]
    end
    
    subgraph "IDE Extensions"
        Cline["Cline VS Code<br/>OpenAI Compatible mode"]
        ClaudeCodeRouter["claude-code-router<br/>Backend switching"]
    end
    
    subgraph "API Endpoints"
        DashScopeAPI["dashscope.aliyuncs.com<br/>qwen3-coder-plus model"]
        OpenAISDK["OpenAI SDK<br/>client.chat.completions.create"]
    end
    
    QwenCode --> DashScopeAPI
    ClaudeCode --> CCRDashScope
    CCRDashScope --> ClaudeCodeRouter
    Cline --> DashScopeAPI
    DashScopeAPI --> OpenAISDK
```

**Sources:** [content/blog/qwen3-coder/index.md:84-154](), [content/blog/qwen3-coder/index.zh.md:85-156]()

## QwQ Reasoning Models

The QwQ (Question with Questions) series focuses on advanced reasoning capabilities with deep thinking mechanisms.

### QwQ-Max-Preview Architecture

QwQ-Max-Preview builds on the Qwen2.5-Max foundation, implementing enhanced reasoning pipelines for mathematical and logical problem-solving tasks. The model demonstrates scalable reasoning performance with controlled thinking budget allocation.

**Sources:** [content/blog/qwq-max-preview/index.md:64-65](), [content/blog/qwq-max-preview/index.zh.md:64]()

## Training Pipeline

Qwen3 employs a sophisticated four-stage post-training methodology:

```mermaid
graph TB
    subgraph "Stage 1: CoT Cold Start"
        LongCoT["Long Chain-of-Thought<br/>Mathematics, coding, logic<br/>STEM problems"]
    end
    
    subgraph "Stage 2: Reasoning RL"
        ReasoningRL["Rule-based rewards<br/>Exploration enhancement<br/>Exploitation optimization"]
    end
    
    subgraph "Stage 3: Mode Fusion"
        ModeFusion["Thinking + Non-thinking<br/>Instruction tuning data<br/>Seamless integration"]
    end
    
    subgraph "Stage 4: General RL"
        GeneralRL["20+ domain tasks<br/>Instruction following<br/>Format compliance<br/>Agent capabilities"]
    end
    
    LongCoT --> ReasoningRL
    ReasoningRL --> ModeFusion
    ModeFusion --> GeneralRL
```

**Sources:** [content/blog/qwen3/index.zh.md:147-154](), [content/blog/qwen3/index.md:153-159]()

## Agent Integration Framework

Qwen3 integrates with the Qwen-Agent framework for enhanced tool calling and multi-modal interactions:

### Qwen-Agent Integration

The `Assistant` class from `qwen_agent.agents` provides comprehensive tool integration capabilities:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `llm_cfg` | Model endpoint and API settings | LLM backend configuration |
| `function_list` | MCP servers and built-in tools | Available tool definitions |
| `mcpServers` | Command and argument specifications | MCP protocol integration |
| `bot.run()` | Message processing with streaming | Agent execution pipeline |

**Sources:** [content/blog/qwen3/index.zh.md:307-355](), [content/blog/qwen3/index.md:309-356]()

The framework supports MCP (Model Control Protocol) integration for enhanced environmental interaction and tool usage in agentic workflows.

---

# Page: Specialized Model Variants

# Specialized Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qwen-tts/index.md](content/blog/qwen-tts/index.md)
- [content/blog/qwen-tts/index.zh.md](content/blog/qwen-tts/index.zh.md)
- [content/blog/qwen2-vl/index.md](content/blog/qwen2-vl/index.md)
- [content/blog/qwen2-vl/index.zh.md](content/blog/qwen2-vl/index.zh.md)
- [content/blog/qwen3-coder/cases/demo1.json](content/blog/qwen3-coder/cases/demo1.json)
- [content/blog/qwen3-coder/cases/demo2.json](content/blog/qwen3-coder/cases/demo2.json)
- [content/blog/qwen3-coder/cases/demo3.json](content/blog/qwen3-coder/cases/demo3.json)
- [content/blog/qwen3-coder/cases/demo4.json](content/blog/qwen3-coder/cases/demo4.json)
- [content/blog/qwen3-coder/cases/demo5.json](content/blog/qwen3-coder/cases/demo5.json)
- [content/blog/qwen3-coder/cases/demo6.json](content/blog/qwen3-coder/cases/demo6.json)
- [content/blog/qwen3-coder/cases/demo7.json](content/blog/qwen3-coder/cases/demo7.json)
- [content/blog/qwen3-coder/index.md](content/blog/qwen3-coder/index.md)
- [content/blog/qwen3-coder/index.zh.md](content/blog/qwen3-coder/index.zh.md)

</details>



This document covers the domain-specific model variants in the Qwen ecosystem that extend beyond general-purpose language models. These specialized variants are optimized for specific modalities and tasks including vision-language understanding, audio processing, code generation, and mathematical reasoning.

For information about the core model families and their evolution, see [Core Model Families](#2). For technical architecture details shared across models, see [Technical Architecture](#4). For deployment and integration guidance, see [Deployment and Integration](#5).

## Model Variant Architecture Overview

The Qwen specialized variants build upon the foundation model architecture while incorporating domain-specific components and training methodologies:

```mermaid
graph TB
    subgraph "Foundation Models"
        Qwen2["Qwen2 Base Models"]
        Qwen25["Qwen2.5 Base Models"] 
        Qwen3["Qwen3 Base Models"]
    end
    
    subgraph "Vision Variants"
        QwenVL["Qwen-VL"]
        Qwen2VL["Qwen2-VL"]
        QVQMax["QVQ-Max"]
    end
    
    subgraph "Audio Variants"
        QwenTTS["Qwen-TTS"]
        QwenAudio["Qwen-Audio"]
        Qwen25Omni["Qwen2.5-Omni"]
    end
    
    subgraph "Code Variants"
        Qwen25Coder["Qwen2.5-Coder"]
        Qwen3Coder["Qwen3-Coder"]
    end
    
    subgraph "Reasoning Variants"
        QwenMath["Qwen-Math"]
        QwQ["QwQ Models"]
    end
    
    Qwen2 --> QwenVL
    Qwen2 --> Qwen2VL
    Qwen25 --> Qwen25Coder
    Qwen25 --> Qwen25Omni
    Qwen3 --> Qwen3Coder
    Qwen3 --> QVQMax
    
    QwenTTS --> Qwen25Omni
    QwenAudio --> Qwen25Omni
```

**Specialized Training Pipeline Integration**

```mermaid
graph LR
    subgraph "Training Components"
        PreTrain["Pre-training Data"]
        SyntheticData["Synthetic Data Generation"]
        CodeRL["Code RL Training"]
        AgentRL["Agent RL Training"]
        MultimodalData["Multimodal Datasets"]
    end
    
    subgraph "Model Outputs"
        CodeModels["Qwen3Coder-480B-A35B"]
        VisionModels["Qwen2VLForConditionalGeneration"]
        TTSModels["qwen-tts-latest"]
        MathModels["QwQ-32B-Preview"]
    end
    
    PreTrain --> CodeModels
    SyntheticData --> CodeModels
    CodeRL --> CodeModels
    AgentRL --> CodeModels
    
    MultimodalData --> VisionModels
    PreTrain --> VisionModels
    
    MultimodalData --> TTSModels
    
    PreTrain --> MathModels
    SyntheticData --> MathModels
```

Sources: [content/blog/qwen3-coder/index.md:58-79](), [content/blog/qwen2-vl/index.md:151-163](), [content/blog/qwen-tts/index.md:47-51]()

## Vision and Multimodal Models

### Qwen2-VL Architecture

The Qwen2-VL series implements vision-language understanding through a Vision Transformer coupled with Qwen2 language models:

```mermaid
graph TB
    subgraph "Vision Processing"
        ViT["Vision Transformer (~600M params)"]
        DynamicRes["Naive Dynamic Resolution"]
        MROPE["Multimodal Rotary Position Embedding"]
    end
    
    subgraph "Language Models"
        Qwen2VL2B["Qwen2VL-2B"]
        Qwen2VL7B["Qwen2VL-7B"] 
        Qwen2VL72B["Qwen2VL-72B"]
    end
    
    subgraph "Integration Layer"
        AutoProcessor["AutoProcessor"]
        QwenVLUtils["qwen_vl_utils.process_vision_info"]
        ChatTemplate["processor.apply_chat_template"]
    end
    
    ViT --> DynamicRes
    DynamicRes --> MROPE
    MROPE --> Qwen2VL2B
    MROPE --> Qwen2VL7B
    MROPE --> Qwen2VL72B
    
    AutoProcessor --> QwenVLUtils
    QwenVLUtils --> ChatTemplate
```

**Key Technical Components:**

- **Dynamic Resolution Support**: Handles arbitrary image resolutions by mapping them to dynamic token counts (4-16384 tokens per image)
- **M-ROPE Implementation**: Decomposes rotary embeddings into temporal, height, and width dimensions for 3D video understanding
- **Model Classes**: `Qwen2VLForConditionalGeneration` as the primary inference interface

**API Integration Pattern:**

```mermaid
graph LR
    subgraph "Model Access"
        HuggingFace["Hugging Face Models"]
        DashScope["DashScope API"]
        ModelScope["ModelScope"]
    end
    
    subgraph "Model Identifiers"
        Qwen2VL7B["Qwen/Qwen2-VL-7B-Instruct"]
        QwenVLMax["qwen-vl-max-0809"]
        QwenVL72B["Qwen2-VL-72B"]
    end
    
    subgraph "Processing Pipeline"
        ProcessVision["process_vision_info()"]
        ApplyTemplate["apply_chat_template()"]
        Generate["model.generate()"]
    end
    
    HuggingFace --> Qwen2VL7B
    DashScope --> QwenVLMax
    ModelScope --> QwenVL72B
    
    Qwen2VL7B --> ProcessVision
    ProcessVision --> ApplyTemplate
    ApplyTemplate --> Generate
```

Sources: [content/blog/qwen2-vl/index.md:151-163](), [content/blog/qwen2-vl/index.md:240-299](), [content/blog/qwen2-vl/index.md:166-221]()

## Audio and Speech Models

### Qwen-TTS Architecture

The Qwen-TTS system provides text-to-speech capabilities with multi-dialect support:

```mermaid
graph TB
    subgraph "TTS Pipeline"
        TextInput["Text Input"]
        QwenTTSTokenizer["Qwen-TTS-Tokenizer"]
        DualTrackTransformer["Dual-Track Transformer"]
        AudioOutput["Audio Output"]
    end
    
    subgraph "Voice Models"
        Cherry["Cherry (Standard)"]
        Ethan["Ethan (Standard)"]
        Chelsie["Chelsie (Standard)"]
        Serena["Serena (Standard)"]
        Dylan["Dylan (Beijing Dialect)"]
        Jada["Jada (Shanghai Dialect)"]
        Sunny["Sunny (Sichuan Dialect)"]
    end
    
    subgraph "API Interface"
        DashScopeSDK["dashscope.audio.qwen_tts"]
        SpeechSynthesizer["SpeechSynthesizer.call()"]
        ModelName["qwen-tts-latest"]
    end
    
    TextInput --> QwenTTSTokenizer
    QwenTTSTokenizer --> DualTrackTransformer
    DualTrackTransformer --> AudioOutput
    
    DashScopeSDK --> SpeechSynthesizer
    SpeechSynthesizer --> ModelName
    
    Cherry --> AudioOutput
    Dylan --> AudioOutput
    Jada --> AudioOutput
```

**Technical Implementation:**

The TTS system uses a low-bitrate speech representation tokenizer that encodes both semantic and acoustic information:

```mermaid
graph LR
    subgraph "Training Data"
        SpeechCorpus["3M+ Hours Speech Data"]
        MultilingualText["Chinese-English Bilingual"]
        DialectData["Beijing/Shanghai/Sichuan Dialects"]
    end
    
    subgraph "Model Components"
        TokenizerTraining["Qwen-Audio Training"]
        SemanticEncoding["Semantic Information"]
        AcousticEncoding["Acoustic Information"]
    end
    
    subgraph "Runtime API"
        synthesize_speech["synthesize_speech()"]
        get_api_key["get_api_key()"]
        download_audio["download_audio()"]
    end
    
    SpeechCorpus --> TokenizerTraining
    MultilingualText --> TokenizerTraining
    DialectData --> TokenizerTraining
    
    TokenizerTraining --> SemanticEncoding
    TokenizerTraining --> AcousticEncoding
    
    SemanticEncoding --> synthesize_speech
    AcousticEncoding --> synthesize_speech
```

Sources: [content/blog/qwen-tts/index.md:47-51](), [content/blog/qwen-tts/index.md:254-279](), [content/blog/qwen-tts/index.md:241-307]()

## Code Generation Models

### Qwen3-Coder Architecture

Qwen3-Coder represents the most advanced agentic coding model with MoE architecture:

```mermaid
graph TB
    subgraph "Model Architecture"
        MoECore["480B Total Parameters"]
        ActiveParams["35B Active Parameters"]
        ContextLength["256K Native Context"]
        YaRNExtension["1M Context via YaRN"]
    end
    
    subgraph "Training Pipeline"
        PreTraining["7.5T Tokens (70% Code)"]
        CodeRL["Code RL: Execution-Driven"]
        LongHorizonRL["Agent RL: 20k Environments"]
        SyntheticData["Qwen2.5-Coder Data Cleaning"]
    end
    
    subgraph "Developer Tools"
        QwenCode["@qwen-code/qwen-code"]
        ClaudeCode["@anthropic-ai/claude-code"]
        Cline["VS Code Extension"]
        CCRRouter["@musistudio/claude-code-router"]
    end
    
    subgraph "API Endpoints"
        DashScope["DASHSCOPE_API_KEY"]
        BaseURL["dashscope.aliyuncs.com/compatible-mode/v1"]
        ModelID["qwen3-coder-plus"]
    end
    
    MoECore --> ActiveParams
    ActiveParams --> ContextLength
    ContextLength --> YaRNExtension
    
    PreTraining --> CodeRL
    CodeRL --> LongHorizonRL
    SyntheticData --> CodeRL
    
    QwenCode --> DashScope
    ClaudeCode --> DashScope
    Cline --> DashScope
    
    DashScope --> BaseURL
    BaseURL --> ModelID
```

**Specialized Training Methodologies:**

```mermaid
graph LR
    subgraph "Code RL Training"
        CodeTasks["Real-World Code Tasks"]
        TestCaseGeneration["Automatic Test Case Scaling"]
        ExecutionFeedback["Execution Success Metrics"]
        QualityInstances["High-Quality Training Instances"]
    end
    
    subgraph "Agent RL Training"
        SWEBench["SWE-Bench Environment"]
        MultiTurnInteraction["Multi-Turn Tool Usage"]
        EnvironmentScaling["20k Parallel Environments"]
        AlibabaCloud["Alibaba Cloud Infrastructure"]
    end
    
    subgraph "Performance Outcomes"
        AgenticCoding["SOTA Agentic Coding"]
        BrowserUse["SOTA Browser-Use"]
        ToolUse["SOTA Tool-Use"]
        SWEVerified["SWE-Bench Verified SOTA"]
    end
    
    CodeTasks --> TestCaseGeneration
    TestCaseGeneration --> ExecutionFeedback
    ExecutionFeedback --> QualityInstances
    
    SWEBench --> MultiTurnInteraction
    MultiTurnInteraction --> EnvironmentScaling
    EnvironmentScaling --> AlibabaCloud
    
    QualityInstances --> AgenticCoding
    AlibabaCloud --> SWEVerified
```

**Developer Tool Integration:**

The model integrates with multiple development environments through standardized interfaces:

- **Qwen Code CLI**: `npm i -g @qwen-code/qwen-code` with OpenAI SDK compatibility
- **Claude Code Integration**: Uses `ANTHROPIC_BASE_URL` proxy or `claude-code-router` configuration
- **VS Code Cline**: OpenAI Compatible API provider configuration

Sources: [content/blog/qwen3-coder/index.md:58-79](), [content/blog/qwen3-coder/index.md:84-110](), [content/blog/qwen3-coder/index.md:111-144]()

## Mathematical and Reasoning Models

### QwQ and Mathematical Reasoning

While not extensively detailed in the provided files, the mathematical reasoning capabilities are integrated into the specialized model variants through:

```mermaid
graph TB
    subgraph "Reasoning Architectures"
        ThinkingModels["Qwen3 Thinking Models"]
        HybridReasoning["Hybrid Reasoning Capabilities"]
        StepByStepAnalysis["Step-by-step Analysis"]
    end
    
    subgraph "Mathematical Applications"
        MathVista["Mathematical Problem Solving"]
        ChartAnalysis["Chart and Graph Analysis"]
        LogicalReasoning["Complex Logical Reasoning"]
    end
    
    subgraph "Integration Points"
        Qwen25Math["Qwen2.5-Math"]
        QVQModels["QVQ Variants"]
        MultistepProblems["Multi-step Problem Solving"]
    end
    
    ThinkingModels --> HybridReasoning
    HybridReasoning --> StepByStepAnalysis
    
    StepByStepAnalysis --> MathVista
    StepByStepAnalysis --> ChartAnalysis
    StepByStepAnalysis --> LogicalReasoning
    
    MathVista --> Qwen25Math
    LogicalReasoning --> QVQModels
```

Sources: [content/blog/qwen2-vl/index.md:67-78](), [content/blog/qwen3-coder/index.md:47-49]()

## Cross-Modal Integration Patterns

The specialized variants share common integration patterns for multimodal processing:

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        DashScopeAPI["DashScope API Platform"]
        OpenAICompatible["OpenAI Compatible Endpoints"]
        HuggingFaceIntegration["Hugging Face Transformers"]
        ModelScopeDistribution["ModelScope Distribution"]
    end
    
    subgraph "Processing Frameworks"
        vLLMSupport["vLLM Deployment"]
        SGLangIntegration["SGLang Integration"]
        LlamaFactory["Llama-Factory Fine-tuning"]
        AutoGPTQQuantization["AutoGPTQ/AutoAWQ"]
    end
    
    subgraph "Model Endpoints"
        qwen3_coder_plus["qwen3-coder-plus"]
        qwen_vl_max["qwen-vl-max-0809"]
        qwen_tts_latest["qwen-tts-latest"]
    end
    
    DashScopeAPI --> OpenAICompatible
    OpenAICompatible --> qwen3_coder_plus
    OpenAICompatible --> qwen_vl_max
    OpenAICompatible --> qwen_tts_latest
    
    HuggingFaceIntegration --> vLLMSupport
    HuggingFaceIntegration --> LlamaFactory
    vLLMSupport --> AutoGPTQQuantization
```

Sources: [content/blog/qwen3-coder/index.md:169-197](), [content/blog/qwen2-vl/index.md:301-302](), [content/blog/qwen-tts/index.md:239-307]()

---

# Page: Vision and Multimodal Models

# Vision and Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qvq-max-preview/cases/Palm_reading.json](content/blog/qvq-max-preview/cases/Palm_reading.json)
- [content/blog/qvq-max-preview/cases/math.json](content/blog/qvq-max-preview/cases/math.json)
- [content/blog/qvq-max-preview/cases/recognition.json](content/blog/qvq-max-preview/cases/recognition.json)
- [content/blog/qvq-max-preview/cases/video.json](content/blog/qvq-max-preview/cases/video.json)
- [content/blog/qvq-max-preview/cases/video_and_game.json](content/blog/qvq-max-preview/cases/video_and_game.json)
- [content/blog/qvq-max-preview/index.md](content/blog/qvq-max-preview/index.md)
- [content/blog/qvq-max-preview/index.zh.md](content/blog/qvq-max-preview/index.zh.md)
- [content/blog/qwen-vlo/index.md](content/blog/qwen-vlo/index.md)
- [content/blog/qwen-vlo/index.zh.md](content/blog/qwen-vlo/index.zh.md)
- [content/blog/qwen2-vl/index.md](content/blog/qwen2-vl/index.md)
- [content/blog/qwen2-vl/index.zh.md](content/blog/qwen2-vl/index.zh.md)
- [content/blog/qwen2.5-omni/index.md](content/blog/qwen2.5-omni/index.md)
- [content/blog/qwen2.5-omni/index.zh.md](content/blog/qwen2.5-omni/index.zh.md)
- [content/blog/qwen2.5-vl-32b/cases/image_understanding.json](content/blog/qwen2.5-vl-32b/cases/image_understanding.json)
- [content/blog/qwen2.5-vl-32b/cases/math1.json](content/blog/qwen2.5-vl-32b/cases/math1.json)
- [content/blog/qwen2.5-vl-32b/cases/math2.json](content/blog/qwen2.5-vl-32b/cases/math2.json)
- [content/blog/qwen2.5-vl-32b/cases/math3.json](content/blog/qwen2.5-vl-32b/cases/math3.json)
- [content/blog/qwen2.5-vl-32b/cases/reasoning.json](content/blog/qwen2.5-vl-32b/cases/reasoning.json)
- [content/blog/qwen2.5-vl-32b/index.md](content/blog/qwen2.5-vl-32b/index.md)
- [content/blog/qwen2.5-vl-32b/index.zh.md](content/blog/qwen2.5-vl-32b/index.zh.md)

</details>



This document covers the vision and multimodal models in the Qwen ecosystem, including vision-language understanding, visual reasoning, and multimodal generation capabilities. These models extend Qwen's language capabilities to process images, videos, and audio inputs while maintaining strong text generation abilities.

For information about core language models, see [Core Model Families](#2). For audio-specific capabilities, see [Audio and Speech Models](#3.2).

## Model Overview

The Qwen vision and multimodal family consists of several specialized model lines, each targeting different multimodal use cases:

```mermaid
graph TB
    subgraph "Vision-Language Models"
        Qwen2VL["Qwen2-VL<br/>Image & Video Understanding"]
        Qwen25VL["Qwen2.5-VL<br/>Enhanced Vision Models"]
        QVQMax["QVQ-Max<br/>Visual Reasoning"]
    end
    
    subgraph "Multimodal Generation"
        QwenVLo["Qwen VLo<br/>Vision Understanding & Generation"]
        Qwen25Omni["Qwen2.5-Omni<br/>End-to-End Multimodal"]
    end
    
    subgraph "Core Components"
        ViT["Vision Transformer<br/>~600M parameters"]
        LLM["Language Model<br/>Qwen2/2.5 base"]
        AudioEncoder["Audio Encoder<br/>Speech processing"]
    end
    
    Qwen2VL --> ViT
    Qwen2VL --> LLM
    Qwen25VL --> ViT  
    Qwen25VL --> LLM
    QVQMax --> Qwen25VL
    
    QwenVLo --> ViT
    QwenVLo --> LLM
    
    Qwen25Omni --> ViT
    Qwen25Omni --> LLM
    Qwen25Omni --> AudioEncoder
```

Sources: [content/blog/qwen2-vl/index.md:152-153](), [content/blog/qwen2.5-omni/index.md:83](), [content/blog/qwen-vlo/index.md:47-48]()

## Architecture Innovations

### Dynamic Resolution Support

The Qwen2-VL series introduced **Naive Dynamic Resolution support**, allowing models to handle arbitrary image resolutions by mapping them into dynamic numbers of visual tokens.

```mermaid
graph LR
    subgraph "Image Processing Pipeline"
        ImageInput["Image Input<br/>Any Resolution"]
        ViTProcessor["ViT Processor<br/>~600M params"]
        DynamicTokens["Dynamic Visual Tokens<br/>4-16384 range"]
        LLMInput["Language Model Input<br/>Combined tokens"]
    end
    
    ImageInput --> ViTProcessor
    ViTProcessor --> DynamicTokens
    DynamicTokens --> LLMInput
    
    subgraph "Token Configuration"
        MinPixels["min_pixels<br/>256*28*28"]
        MaxPixels["max_pixels<br/>1280*28*28"]
    end
    
    MinPixels -.-> ViTProcessor
    MaxPixels -.-> ViTProcessor
```

Sources: [content/blog/qwen2-vl/index.md:154-155](), [content/blog/qwen2-vl/index.md:259-262]()

### Multimodal Position Embedding

**M-ROPE (Multimodal Rotary Position Embedding)** enables language models to capture 1D textual, 2D visual, and 3D video positional information simultaneously by decomposing rotary embeddings into temporal, height, and width components.

```mermaid
graph TB
    subgraph "M-ROPE Architecture"
        OriginalRoPE["Original RoPE<br/>1D sequence position"]
        MROPE["M-ROPE Decomposition"]
        
        Temporal["Temporal Component<br/>Time dimension"]
        Height["Height Component<br/>Spatial Y-axis"]
        Width["Width Component<br/>Spatial X-axis"]
    end
    
    OriginalRoPE --> MROPE
    MROPE --> Temporal
    MROPE --> Height
    MROPE --> Width
    
    subgraph "Application"
        TextSeq["Text Sequences<br/>1D positioning"]
        Images["Image Understanding<br/>2D positioning"]
        Videos["Video Processing<br/>3D positioning"]
    end
    
    Temporal --> Videos
    Height --> Images
    Height --> Videos
    Width --> Images
    Width --> Videos
    Temporal -.-> TextSeq
```

Sources: [content/blog/qwen2-vl/index.md:159-160]()

### Thinker-Talker Architecture

Qwen2.5-Omni employs a novel **Thinker-Talker architecture** for end-to-end multimodal processing with simultaneous text and speech generation.

```mermaid
graph TB
    subgraph "Thinker Module"
        MultimodalInput["Multimodal Inputs<br/>Text, Audio, Video"]
        ThinkerDecoder["Transformer Decoder<br/>Brain-like processing"]
        HighLevelRep["High-level Representations<br/>Semantic understanding"]
    end
    
    subgraph "Talker Module"
        TalkerDecoder["Dual-track Autoregressive<br/>Transformer Decoder"]
        SpeechTokens["Discrete Speech Tokens<br/>Streaming output"]
        TextOutput["Text Output<br/>Parallel generation"]
    end
    
    subgraph "TMRoPE"
        TimeAlign["Time-aligned Multimodal RoPE<br/>Video-Audio synchronization"]
    end
    
    MultimodalInput --> ThinkerDecoder
    ThinkerDecoder --> HighLevelRep
    HighLevelRep --> TalkerDecoder
    TalkerDecoder --> SpeechTokens
    TalkerDecoder --> TextOutput
    
    TimeAlign --> ThinkerDecoder
```

Sources: [content/blog/qwen2.5-omni/index.md:83](), [content/blog/qwen2.5-omni/index.md:56-57]()

## Model Variants and Capabilities

### Qwen2-VL Series

The foundational vision-language models available in multiple scales:

| Model | Parameters | Key Features | Use Cases |
|-------|------------|--------------|-----------|
| `Qwen2VLForConditionalGeneration` 2B | 2B | Mobile deployment, video understanding | Edge applications, lightweight vision tasks |
| `Qwen2VLForConditionalGeneration` 7B | 7B | Balanced performance, multi-image support | General vision-language applications |
| `qwen-vl-max-0809` 72B | 72B | State-of-the-art performance | Complex reasoning, document understanding |

### Qwen2.5-VL Enhancements

Enhanced versions with improved mathematical reasoning and human preference alignment:

```mermaid
graph LR
    subgraph "Qwen2.5-VL-32B Features"
        BaseModel["Qwen2.5-VL-32B-Instruct"]
        
        AlignedResponse["Human-aligned Responses<br/>Better formatting"]
        MathReasoning["Mathematical Reasoning<br/>Complex problem solving"]
        FineGrained["Fine-grained Understanding<br/>Detailed image analysis"]
    end
    
    BaseModel --> AlignedResponse
    BaseModel --> MathReasoning
    BaseModel --> FineGrained
    
    subgraph "Performance Benchmarks"
        MMMU["MMMU<br/>College-level problems"]
        MathVista["MathVista<br/>Mathematical reasoning"]
        MMBench["MM-MT-Bench<br/>Subjective evaluation"]
    end
    
    MathReasoning --> MMMU
    MathReasoning --> MathVista
    AlignedResponse --> MMBench
```

Sources: [content/blog/qwen2.5-vl-32b/index.md:51-54](), [content/blog/qwen2.5-vl-32b/index.md:59]()

### QVQ-Max Visual Reasoning

Specialized model for complex visual reasoning with thinking capabilities:

```mermaid
graph TB
    subgraph "QVQ-Max Capabilities"
        DetailedObs["Detailed Observation<br/>Content identification"]
        DeepReasoning["Deep Reasoning<br/>Logical analysis"]
        FlexibleApp["Flexible Application<br/>Problem solving to creation"]
    end
    
    subgraph "Reasoning Process"
        ThinkingLength["Thinking Process Length<br/>Adjustable reasoning depth"]
        TestTime["Test-time Computation<br/>Extended reasoning"]
        Accuracy["Performance Improvement<br/>MathVision benchmark"]
    end
    
    DetailedObs --> DeepReasoning
    DeepReasoning --> FlexibleApp
    
    ThinkingLength --> TestTime
    TestTime --> Accuracy
```

Sources: [content/blog/qvq-max-preview/index.md:74-80](), [content/blog/qvq-max-preview/index.md:52-53]()

## Integration and Usage

### Hugging Face Transformers Integration

```python
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from qwen_vl_utils import process_vision_info

# Model initialization
model = Qwen2VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2-VL-7B-Instruct", 
    device_map="auto"
)

processor = AutoProcessor.from_pretrained("Qwen/Qwen2-VL-7B-Instruct")
```

### API Access Patterns

```mermaid
graph LR
    subgraph "Access Methods"
        HuggingFace["huggingface.co<br/>Open source models"]
        ModelScope["modelscope.cn<br/>China platform"]
        DashScope["DashScope API<br/>Commercial service"]
        QwenChat["chat.qwenlm.ai<br/>Web interface"]
    end
    
    subgraph "Model Classes"
        OpenSource["Qwen2VLForConditionalGeneration<br/>2B, 7B variants"]
        APIOnly["qwen-vl-max-0809<br/>72B via API"]
        Preview["QVQ-Max-Preview<br/>Chat interface"]
    end
    
    HuggingFace --> OpenSource
    ModelScope --> OpenSource
    DashScope --> APIOnly
    QwenChat --> Preview
```

Sources: [content/blog/qwen2-vl/index.md:244-246](), [content/blog/qwen2-vl/index.md:188-190]()

### Processing Pipeline Configuration

Vision input processing supports multiple formats and configurations:

| Parameter | Default Range | Purpose |
|-----------|---------------|---------|
| `min_pixels` | 256*28*28 | Minimum visual tokens per image |
| `max_pixels` | 1280*28*28 | Maximum visual tokens per image |
| `device_map` | "auto" | Automatic device placement |
| `attn_implementation` | "flash_attention_2" | Memory optimization |

The `process_vision_info` function handles diverse input types including base64, URLs, and interleaved image-video content.

Sources: [content/blog/qwen2-vl/index.md:259-262](), [content/blog/qwen2-vl/index.md:231-235]()

## Multimodal Generation Capabilities

### Qwen VLo Unified Generation

Qwen VLo represents a unified approach to multimodal understanding and generation:

```mermaid
graph TB
    subgraph "Generation Process"
        Progressive["Progressive Generation<br/>Left-to-right, top-to-bottom"]
        DynamicRes["Dynamic Resolution<br/>Arbitrary aspect ratios"]
        Instructions["Open-ended Instructions<br/>Natural language editing"]
    end
    
    subgraph "Capabilities"
        TextToImage["Text-to-Image<br/>Direct generation"]
        ImageEdit["Image Editing<br/>Style transfer, modifications"]
        CVTasks["Computer Vision<br/>Detection, segmentation"]
        MultiLang["Multilingual Support<br/>Chinese and English"]
    end
    
    Progressive --> TextToImage
    Progressive --> ImageEdit
    DynamicRes --> TextToImage
    Instructions --> ImageEdit
    Instructions --> CVTasks
```

Sources: [content/blog/qwen-vlo/index.md:64-74](), [content/blog/qwen-vlo/index.md:163-164]()

This unified architecture enables both understanding and generation tasks through a single model, supporting complex instructions like "change this painting to a Van Gogh style" or "add a sunny sky to this image."

Sources: [content/blog/qwen-vlo/index.md:68-70]()

---

# Page: Audio and Speech Models

# Audio and Speech Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qwen-tts/index.md](content/blog/qwen-tts/index.md)
- [content/blog/qwen-tts/index.zh.md](content/blog/qwen-tts/index.zh.md)
- [content/blog/qwen2.5-omni/index.md](content/blog/qwen2.5-omni/index.md)
- [content/blog/qwen2.5-omni/index.zh.md](content/blog/qwen2.5-omni/index.zh.md)

</details>



This document covers the audio and speech processing capabilities within the Qwen model ecosystem, including dedicated text-to-speech synthesis and multimodal audio understanding. The focus is on Qwen-TTS for speech generation and the audio components of Qwen2.5-Omni for comprehensive multimodal processing.

For vision and multimodal capabilities beyond audio, see [Vision and Multimodal Models](#3.1). For general multimodal end-to-end processing including audio, see the Qwen2.5-Omni coverage in [Vision and Multimodal Models](#3.1).

## Model Overview

The Qwen ecosystem includes two primary approaches to audio and speech processing:

| Model | Primary Function | Architecture | Key Features |
|-------|------------------|--------------|--------------|
| `Qwen-TTS` | Text-to-Speech Synthesis | Tokenizer + Dual-track Transformer | Chinese dialects, 7 voices, API-based |
| `Qwen2.5-Omni` | End-to-end Multimodal | Thinker-Talker Architecture | Real-time audio-visual processing, streaming speech |

Both models leverage transformer-based architectures but serve different use cases in the audio processing pipeline.

**Audio Processing Architecture Overview**

```mermaid
graph TB
    subgraph "Qwen Audio Ecosystem"
        TextInput["Text Input"]
        AudioInput["Audio Input"] 
        VideoInput["Video + Audio Input"]
        
        subgraph "Qwen-TTS Pipeline"
            TTSTokenizer["Qwen-TTS-Tokenizer<br/>Low bit-rate speech representation"]
            DualTrack["Dual-track Transformer<br/>Streaming generation"]
            SpeechOutput["Speech Output<br/>7 voices, 3 dialects"]
        end
        
        subgraph "Qwen2.5-Omni Pipeline" 
            Thinker["Thinker Module<br/>Transformer decoder + encoders"]
            Talker["Talker Module<br/>Dual-track autoregressive decoder"]
            TMRoPE["TMRoPE<br/>Time-aligned Multimodal RoPE"]
        end
        
        subgraph "API Access"
            DashScope["dashscope.audio.qwen_tts.SpeechSynthesizer"]
            QwenChat["Qwen Chat Interface"]
        end
    end
    
    TextInput --> TTSTokenizer
    TTSTokenizer --> DualTrack
    DualTrack --> SpeechOutput
    
    AudioInput --> Thinker
    VideoInput --> TMRoPE
    TMRoPE --> Thinker
    Thinker --> Talker
    Talker --> SpeechOutput
    
    DualTrack --> DashScope
    Talker --> QwenChat
```

Sources: [content/blog/qwen-tts/index.md:45-47](), [content/blog/qwen2.5-omni/index.md:74-75]()

## Qwen-TTS Architecture

Qwen-TTS implements a specialized text-to-speech system trained on over 3 million hours of speech data. The model uses `Qwen-TTS-Tokenizer` for low bit-rate speech representation that encodes both semantic and acoustic information.

**Qwen-TTS System Components**

```mermaid
graph TB
    subgraph "TTS Processing Pipeline"
        InputText["Input Text<br/>Chinese/English + Dialects"]
        
        subgraph "Core Components"
            Tokenizer["Qwen-TTS-Tokenizer<br/>Semantic + Acoustic encoding"]
            DTTransformer["Dual-track Transformer<br/>From Qwen2.5-Omni tech"]
            ProsodyEngine["Automatic Prosody<br/>Rhythm + Emotion adjustment"]
        end
        
        subgraph "Voice Selection"
            StandardVoices["Standard Voices<br/>Cherry, Ethan, Chelsie, Serena"]
            DialectVoices["Dialect Voices<br/>Dylan (Beijing), Jada (Shanghai), Sunny (Sichuan)"]
        end
        
        subgraph "API Interface"
            SynthesizerCall["dashscope.audio.qwen_tts.SpeechSynthesizer.call"]
            ModelVersion["qwen-tts-latest<br/>qwen-tts-2025-05-22"]
            ResponseOutput["response.output.audio[url]"]
        end
    end
    
    InputText --> Tokenizer
    Tokenizer --> DTTransformer  
    DTTransformer --> ProsodyEngine
    ProsodyEngine --> StandardVoices
    ProsodyEngine --> DialectVoices
    
    StandardVoices --> SynthesizerCall
    DialectVoices --> SynthesizerCall
    SynthesizerCall --> ModelVersion
    ModelVersion --> ResponseOutput
```

Sources: [content/blog/qwen-tts/index.md:48](), [content/blog/qwen-tts/index.md:254-262]()

### Voice Capabilities and Performance

Qwen-TTS supports bilingual Chinese-English synthesis with specialized dialect capabilities:

| Voice | Type | Dialect | WER (zh) | WER (en) | SIM (zh) | SIM (en) |
|-------|------|---------|----------|----------|----------|----------|
| Cherry | Standard | - | 1.209 | 1.967 | 0.799 | 0.664 |
| Ethan | Standard | - | 1.489 | 1.969 | 0.777 | 0.558 |
| Chelsie | Standard | - | 1.256 | 2.004 | 0.658 | 0.473 |
| Serena | Standard | - | 1.495 | 2.206 | 0.804 | 0.508 |
| Dylan | Dialect | Beijing (北京话) | - | - | - | - |
| Jada | Dialect | Shanghai (上海话) | - | - | - | - |
| Sunny | Dialect | Sichuan (四川话) | - | - | - | - |

The model automatically adjusts prosody, pacing, and emotional inflections based on input text context, achieving human-level naturalness in speech synthesis.

Sources: [content/blog/qwen-tts/index.md:51](), [content/blog/qwen-tts/index.md:115-177]()

## Qwen2.5-Omni Audio Components

Qwen2.5-Omni implements a `Thinker-Talker` architecture for end-to-end multimodal processing with real-time audio capabilities. The system processes diverse inputs including audio, video, and text while generating streaming speech responses.

**Thinker-Talker Audio Architecture**

```mermaid
graph TB
    subgraph "Qwen2.5-Omni Audio Processing"
        subgraph "Input Processing"
            AudioEncoder["Audio Encoder<br/>Feature extraction"]
            VideoAudio["Video + Audio<br/>Synchronized input"]
            TextInput["Text Input"]
        end
        
        subgraph "Thinker Module"
            TransformerDecoder["Transformer Decoder<br/>Multimodal understanding"]
            TMRoPE["TMRoPE<br/>Time-aligned Multimodal RoPE<br/>Video-audio synchronization"]
            HighLevelRep["High-level Representations<br/>Semantic features"]
            TextGeneration["Text Generation<br/>Content output"]
        end
        
        subgraph "Talker Module"  
            DualTrackDecoder["Dual-track Autoregressive<br/>Transformer Decoder"]
            StreamingOutput["Streaming Speech Tokens<br/>Discrete speech units"]
            SharedContext["Shared Historical Context<br/>From Thinker"]
        end
        
        subgraph "Real-time Capabilities"
            ChunkedInput["Chunked Input<br/>Real-time processing"]
            ImmediateOutput["Immediate Output<br/>Low latency response"]
        end
    end
    
    AudioEncoder --> TMRoPE
    VideoAudio --> TMRoPE
    TextInput --> TransformerDecoder
    TMRoPE --> TransformerDecoder
    
    TransformerDecoder --> HighLevelRep
    TransformerDecoder --> TextGeneration
    
    HighLevelRep --> DualTrackDecoder
    TextGeneration --> DualTrackDecoder
    SharedContext --> DualTrackDecoder
    
    DualTrackDecoder --> StreamingOutput
    
    ChunkedInput --> AudioEncoder
    StreamingOutput --> ImmediateOutput
```

Sources: [content/blog/qwen2.5-omni/index.md:74-75](), [content/blog/qwen2.5-omni/index.md:56-58]()

### TMRoPE Synchronization

The `TMRoPE (Time-aligned Multimodal RoPE)` position encoding enables precise synchronization between video and audio inputs by aligning timestamps across modalities. This is critical for maintaining temporal coherence in audio-visual processing.

Sources: [content/blog/qwen2.5-omni/index.md:57-58]()

## API Usage and Integration

### Qwen-TTS API Implementation

The primary interface for Qwen-TTS is through the DashScope API using the `dashscope.audio.qwen_tts.SpeechSynthesizer` class:

```python
# Core synthesis function structure
def synthesize_speech(text, voice="Dylan", model="qwen-tts-latest"):
    response = dashscope.audio.qwen_tts.SpeechSynthesizer.call(
        model=model,
        api_key=api_key,
        text=text,
        voice=voice,
    )
    audio_url = response.output.audio["url"]
    return audio_url
```

**API Integration Flow**

```mermaid
graph LR
    subgraph "TTS API Integration"
        EnvKey["DASHSCOPE_API_KEY<br/>Environment variable"]
        ApiCall["SpeechSynthesizer.call<br/>model, text, voice params"]
        
        subgraph "Response Processing"
            ResponseCheck["response.output validation"]
            AudioExtract["response.output.audio[url]"]
            Download["requests.get(audio_url)<br/>WAV file download"]
        end
        
        subgraph "Error Handling"
            NoneCheck["None response check"]
            OutputCheck["response.output validation"]
            AudioCheck["response.output.audio validation"]
        end
    end
    
    EnvKey --> ApiCall
    ApiCall --> ResponseCheck
    ResponseCheck --> NoneCheck
    NoneCheck --> OutputCheck  
    OutputCheck --> AudioCheck
    AudioCheck --> AudioExtract
    AudioExtract --> Download
```

Sources: [content/blog/qwen-tts/index.md:247-273]()

### Model Versions and Voice Parameters

Available model versions:
- `qwen-tts-latest`: Current production model
- `qwen-tts-2025-05-22`: Specific version identifier

Voice parameter options:
- Standard voices: `Cherry`, `Ethan`, `Chelsie`, `Serena`  
- Dialect voices: `Dylan` (Beijing), `Jada` (Shanghai), `Sunny` (Sichuan)

Sources: [content/blog/qwen-tts/index.md:48](), [content/blog/qwen-tts/index.md:254]()

### Qwen2.5-Omni Access

Qwen2.5-Omni audio capabilities are accessible through multiple platforms:

| Platform | Access Method | Model ID |
|----------|---------------|----------|
| Qwen Chat | Web interface | `Qwen2.5-Omni-7B` |
| Hugging Face | Model hub | `Qwen/Qwen2.5-Omni-7B` |
| ModelScope | Model platform | `Qwen/Qwen2.5-Omni-7B` |
| DashScope | API service | Via user guide |

Sources: [content/blog/qwen2.5-omni/index.md:42-47]()

## Performance Benchmarks

### Speech Quality Metrics

Qwen-TTS demonstrates human-level performance on the SeedTTS-Eval benchmark, with Word Error Rate (WER) and Speaker Similarity (SIM) measurements across Chinese, English, and challenging contexts.

### Multimodal Audio Performance

Qwen2.5-Omni achieves state-of-the-art results on OmniBench for multimodal tasks and demonstrates strong single-modality performance in:
- Speech recognition: Common Voice benchmark
- Audio translation: CoVoST2 benchmark  
- Audio understanding: MMAU benchmark
- Speech generation: Seed-tts-eval and subjective naturalness evaluation

The model outperforms similarly sized single-modality models like `Qwen2-Audio` in audio capabilities while maintaining performance parity with `Qwen2.5-VL-7B` for visual tasks.

Sources: [content/blog/qwen-tts/index.md:115](), [content/blog/qwen2.5-omni/index.md:88-89]()

---

# Page: Code Generation Models

# Code Generation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/codeqwen1.5/index.md](content/blog/codeqwen1.5/index.md)
- [content/blog/codeqwen1.5/index.zh.md](content/blog/codeqwen1.5/index.zh.md)
- [content/blog/qwen-moe/index.md](content/blog/qwen-moe/index.md)
- [content/blog/qwen-moe/index.zh.md](content/blog/qwen-moe/index.zh.md)
- [content/blog/qwen1.5-110b/index.md](content/blog/qwen1.5-110b/index.md)
- [content/blog/qwen1.5-110b/index.zh.md](content/blog/qwen1.5-110b/index.zh.md)
- [content/blog/qwen2.5-coder/index.md](content/blog/qwen2.5-coder/index.md)
- [content/blog/qwen2.5-coder/index.zh.md](content/blog/qwen2.5-coder/index.zh.md)
- [content/blog/qwen2.5-llm/cases/1_1.json](content/blog/qwen2.5-llm/cases/1_1.json)
- [content/blog/qwen2.5-llm/cases/1_2.json](content/blog/qwen2.5-llm/cases/1_2.json)
- [content/blog/qwen2.5-llm/cases/1_3.json](content/blog/qwen2.5-llm/cases/1_3.json)
- [content/blog/qwen2.5-llm/index.md](content/blog/qwen2.5-llm/index.md)
- [content/blog/qwen2.5-llm/index.zh.md](content/blog/qwen2.5-llm/index.zh.md)
- [content/blog/qwen2.5-math/index.md](content/blog/qwen2.5-math/index.md)
- [content/blog/qwen2.5-math/index.zh.md](content/blog/qwen2.5-math/index.zh.md)
- [content/blog/qwen2.5/index.md](content/blog/qwen2.5/index.md)
- [content/blog/qwen2.5/index.zh.md](content/blog/qwen2.5/index.zh.md)
- [content/blog/qwen3-coder/cases/demo1.json](content/blog/qwen3-coder/cases/demo1.json)
- [content/blog/qwen3-coder/cases/demo2.json](content/blog/qwen3-coder/cases/demo2.json)
- [content/blog/qwen3-coder/cases/demo3.json](content/blog/qwen3-coder/cases/demo3.json)
- [content/blog/qwen3-coder/cases/demo4.json](content/blog/qwen3-coder/cases/demo4.json)
- [content/blog/qwen3-coder/cases/demo5.json](content/blog/qwen3-coder/cases/demo5.json)
- [content/blog/qwen3-coder/cases/demo6.json](content/blog/qwen3-coder/cases/demo6.json)
- [content/blog/qwen3-coder/cases/demo7.json](content/blog/qwen3-coder/cases/demo7.json)
- [content/blog/qwen3-coder/index.md](content/blog/qwen3-coder/index.md)
- [content/blog/qwen3-coder/index.zh.md](content/blog/qwen3-coder/index.zh.md)

</details>



This document covers the specialized code generation models in the Qwen family, focusing on their architecture, capabilities, and integration with development tools. The models discussed include CodeQwen1.5, Qwen2.5-Coder, and Qwen3-Coder, which represent the evolution of dedicated coding language models with increasingly sophisticated agentic capabilities.

For general language model capabilities, see [Core Model Families](#2). For mathematical reasoning models, see [Mathematical and Reasoning Models](#3.4).

## Model Evolution and Architecture

The Qwen code generation models have evolved through three major iterations, each introducing significant architectural and capability improvements.

```mermaid
graph TD
    subgraph "CodeQwen1.5"
        CQ15["CodeQwen1.5-7B"]
        CQ15_Features["7B parameters<br/>92 languages<br/>64K context<br/>3T tokens"]
    end
    
    subgraph "Qwen2.5-Coder"
        Q25C_1["Qwen2.5-Coder-1.5B"]
        Q25C_7["Qwen2.5-Coder-7B"] 
        Q25C_32["Qwen2.5-Coder-32B"]
        Q25C_Features["5.5T tokens<br/>128K context<br/>Enhanced multi-lang"]
    end
    
    subgraph "Qwen3-Coder"
        Q3C["Qwen3-Coder-480B-A35B"]
        Q3C_Features["MoE Architecture<br/>256K/1M context<br/>Agentic capabilities<br/>7.5T tokens"]
    end
    
    CQ15 --> Q25C_7
    Q25C_7 --> Q3C
    
    CQ15 -.-> CQ15_Features
    Q25C_7 -.-> Q25C_Features  
    Q3C -.-> Q3C_Features
```

**Model Architecture Evolution**

The progression from CodeQwen1.5 to Qwen3-Coder represents significant scaling in both data and architectural complexity:

- **CodeQwen1.5**: Dense 7B parameter model with GQA architecture
- **Qwen2.5-Coder**: Multi-size family (1.5B, 7B, 32B) with enhanced training data
- **Qwen3-Coder**: Mixture-of-Experts (MoE) with 480B total parameters and 35B active parameters

Sources: [content/blog/codeqwen1.5/index.md:54-55](), [content/blog/qwen2.5-coder/index.md:50-55](), [content/blog/qwen3-coder/index.md:47-49]()

## Training Methodologies and Data Scaling

```mermaid
graph LR
    subgraph "Training Data Evolution"
        T1["CodeQwen1.5<br/>~3T tokens<br/>Code-focused"]
        T2["Qwen2.5-Coder<br/>5.5T tokens<br/>Source + Synthetic"]
        T3["Qwen3-Coder<br/>7.5T tokens<br/>70% code ratio<br/>Repo-scale data"]
    end
    
    subgraph "Training Techniques"
        SFT["Supervised Fine-tuning"]
        CodeRL["Code RL<br/>Execution-driven"]
        AgentRL["Agent RL<br/>Long-horizon tasks"]
    end
    
    T1 --> T2
    T2 --> T3
    
    T2 -.-> SFT
    T3 -.-> CodeRL
    T3 -.-> AgentRL
```

**Code Reinforcement Learning**

Qwen3-Coder introduces two novel RL training approaches:

1. **Scaling Code RL**: Execution-driven training on diverse coding tasks with automatic test case generation
2. **Scaling Long-Horizon RL**: Agent RL for multi-turn interaction tasks like SWE-Bench, utilizing 20,000 parallel environments

The training infrastructure leverages Alibaba Cloud to run massive parallel environments for RL feedback and evaluation.

Sources: [content/blog/qwen3-coder/index.md:68-72](), [content/blog/qwen3-coder/index.md:74-79]()

## Agentic Capabilities and Tool Integration

```mermaid
graph TB
    subgraph "Qwen3-Coder Agentic System"
        Model["Qwen3-Coder-480B-A35B"]
        
        subgraph "CLI Tools"
            QwenCode["qwen-code<br/>@qwen-code/qwen-code"]
            ClaudeCode["claude-code<br/>@anthropic-ai/claude-code"]
            Cline["Cline<br/>VS Code Extension"]
        end
        
        subgraph "API Integration"
            DashScope["DashScope API<br/>qwen3-coder-plus"]
            OpenAICompat["OpenAI Compatible<br/>compatible-mode/v1"]
        end
        
        subgraph "Capabilities"
            MultiTurn["Multi-turn Interaction"]
            ToolUse["Tool Integration"]
            Planning["Autonomous Planning"]
            Feedback["Environment Feedback"]
        end
    end
    
    Model --> QwenCode
    Model --> ClaudeCode  
    Model --> Cline
    
    QwenCode --> DashScope
    ClaudeCode --> DashScope
    Cline --> OpenAICompat
    
    Model --> MultiTurn
    Model --> ToolUse
    Model --> Planning
    Model --> Feedback
```

**Developer Tool Ecosystem**

The Qwen3-Coder ecosystem includes several CLI tools and integrations:

- **Qwen Code**: Fork of Gemini CLI with enhanced parser and tool support
- **Claude Code Integration**: Two integration methods via DashScope proxy API
- **Cline Integration**: VS Code extension for agentic coding workflows

Installation patterns follow standard npm package management:
```bash
npm i -g @qwen-code/qwen-code
npm install -g @anthropic-ai/claude-code
```

Sources: [content/blog/qwen3-coder/index.md:84-109](), [content/blog/qwen3-coder/index.md:111-144]()

## Performance Characteristics and Benchmarks

### Code Generation Benchmarks

The models demonstrate progressive improvements across standard coding benchmarks:

| Model | HumanEval | MBPP | MultiPL-E | LiveCodeBench |
|-------|-----------|------|-----------|---------------|
| CodeQwen1.5-7B | 51.8 | 72.2 | - | Competitive |
| Qwen2.5-Coder-7B | 57.9 | 74.9 | 50.3 | 28.7 |
| Qwen3-Coder (via API) | 86.6 | 88.2 | 75.1 | 55.5 |

### Multi-Language Support

```mermaid
graph LR
    subgraph "Programming Language Support"
        Core["92 Languages Supported"]
        
        subgraph "Primary Languages"
            Python["Python"]
            CPP["C++"] 
            Java["Java"]
            JS["JavaScript"]
            TS["TypeScript"]
            CS["C#"]
            PHP["PHP"]
            Bash["Bash"]
        end
        
        subgraph "Evaluation Frameworks"
            HumanEval["HumanEval"]
            MBPP["MBPP"] 
            MultiPLE["MultiPL-E"]
            McEval["McEval<br/>40+ languages"]
        end
    end
    
    Core --> Python
    Core --> CPP
    Core --> Java
    Core --> JS
    
    Python --> HumanEval
    MultiPLE --> McEval
```

**Advanced Evaluation Results**

Qwen2.5-Coder demonstrates exceptional multi-language capabilities, particularly excelling in niche programming languages as evaluated by McEval across 40+ languages.

Sources: [content/blog/qwen2.5-coder/index.md:70-75](), [content/blog/codeqwen1.5/index.md:176-182]()

## Context Length and Long-Sequence Modeling

### Context Length Evolution

- **CodeQwen1.5**: 64K tokens maximum
- **Qwen2.5-Coder**: 128K tokens maximum  
- **Qwen3-Coder**: 256K tokens native, 1M tokens with YaRN extrapolation

### Repository-Scale Understanding

```mermaid
graph TD
    subgraph "Long Context Capabilities"
        Repo["Repository-Scale<br/>Code Understanding"]
        
        subgraph "Evaluation Methods"
            PPL["Perplexity Analysis<br/>Trending Repos"]
            Needle["Needle in Code<br/>Function Retrieval"]
            SWE["SWE-Bench<br/>Real Issues"]
        end
        
        subgraph "Technical Implementation"
            YaRN["YaRN Extension<br/>1M tokens"]
            Native["Native 256K<br/>Qwen3-Coder"]
            Dynamic["Dynamic Data<br/>Pull Requests"]
        end
    end
    
    Repo --> PPL
    Repo --> Needle
    Repo --> SWE
    
    PPL --> YaRN
    Needle --> Native
    SWE --> Dynamic
```

The long-context capabilities enable understanding of entire codebases and dynamic data like pull requests, essential for agentic coding tasks.

Sources: [content/blog/codeqwen1.5/index.md:186-202](), [content/blog/qwen3-coder/index.md:62-64]()

## Deployment and Integration Patterns

### API Access and Configuration

```mermaid
graph LR
    subgraph "Deployment Options"
        API["DashScope API"]
        Local["Local Deployment"]
        
        subgraph "API Configuration"
            EnvVars["Environment Variables<br/>OPENAI_API_KEY<br/>OPENAI_BASE_URL<br/>OPENAI_MODEL"]
            Models["Model Names<br/>qwen3-coder-plus<br/>qwen2.5-coder-*"]
        end
        
        subgraph "Integration Frameworks"
            OpenAI["OpenAI SDK"]
            HuggingFace["transformers"]
            vLLM["vLLM"]
        end
    end
    
    API --> EnvVars
    API --> Models
    
    EnvVars --> OpenAI
    Local --> HuggingFace
    Local --> vLLM
```

**Standard Integration Pattern**

```python
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen3-coder-plus",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Help me create a web page for an online bookstore."}
    ],
)
```

### Development Workflow Integration

The models integrate into development workflows through multiple pathways:

1. **Command Line Interface**: Direct terminal interaction via `qwen` command
2. **IDE Integration**: VS Code extensions like Cline
3. **API Services**: RESTful endpoints compatible with OpenAI specification

Sources: [content/blog/qwen3-coder/index.md:174-199](), [content/blog/qwen3-coder/index.md:145-156]()

---

# Page: Mathematical and Reasoning Models

# Mathematical and Reasoning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qwen2.5-coder/index.md](content/blog/qwen2.5-coder/index.md)
- [content/blog/qwen2.5-coder/index.zh.md](content/blog/qwen2.5-coder/index.zh.md)
- [content/blog/qwen2.5-llm/cases/1_1.json](content/blog/qwen2.5-llm/cases/1_1.json)
- [content/blog/qwen2.5-llm/cases/1_2.json](content/blog/qwen2.5-llm/cases/1_2.json)
- [content/blog/qwen2.5-llm/cases/1_3.json](content/blog/qwen2.5-llm/cases/1_3.json)
- [content/blog/qwen2.5-llm/index.md](content/blog/qwen2.5-llm/index.md)
- [content/blog/qwen2.5-llm/index.zh.md](content/blog/qwen2.5-llm/index.zh.md)
- [content/blog/qwen2.5-math/index.md](content/blog/qwen2.5-math/index.md)
- [content/blog/qwen2.5-math/index.zh.md](content/blog/qwen2.5-math/index.zh.md)
- [content/blog/qwen2.5/index.md](content/blog/qwen2.5/index.md)
- [content/blog/qwen2.5/index.zh.md](content/blog/qwen2.5/index.zh.md)
- [content/blog/qwq-32b-preview/.gitkeep](content/blog/qwq-32b-preview/.gitkeep)
- [content/blog/qwq-32b-preview/cases/.gitkeep](content/blog/qwq-32b-preview/cases/.gitkeep)
- [content/blog/qwq-32b-preview/cases/logic.en.json](content/blog/qwq-32b-preview/cases/logic.en.json)
- [content/blog/qwq-32b-preview/cases/logic.zh.json](content/blog/qwq-32b-preview/cases/logic.zh.json)
- [content/blog/qwq-32b-preview/cases/math.en.json](content/blog/qwq-32b-preview/cases/math.en.json)
- [content/blog/qwq-32b-preview/cases/math.zh.json](content/blog/qwq-32b-preview/cases/math.zh.json)
- [content/blog/qwq-32b-preview/index.md](content/blog/qwq-32b-preview/index.md)
- [content/blog/qwq-32b-preview/index.zh.md](content/blog/qwq-32b-preview/index.zh.md)
- [content/blog/qwq-max-preview/cases/agent.json](content/blog/qwq-max-preview/cases/agent.json)
- [content/blog/qwq-max-preview/cases/agent_zh.json](content/blog/qwq-max-preview/cases/agent_zh.json)
- [content/blog/qwq-max-preview/cases/coder.json](content/blog/qwq-max-preview/cases/coder.json)
- [content/blog/qwq-max-preview/cases/creative_writing.json](content/blog/qwq-max-preview/cases/creative_writing.json)
- [content/blog/qwq-max-preview/cases/game.json](content/blog/qwq-max-preview/cases/game.json)
- [content/blog/qwq-max-preview/cases/game2.json](content/blog/qwq-max-preview/cases/game2.json)
- [content/blog/qwq-max-preview/cases/math.json](content/blog/qwq-max-preview/cases/math.json)
- [content/blog/qwq-max-preview/cases/search.json](content/blog/qwq-max-preview/cases/search.json)
- [content/blog/qwq-max-preview/index.md](content/blog/qwq-max-preview/index.md)
- [content/blog/qwq-max-preview/index.zh.md](content/blog/qwq-max-preview/index.zh.md)

</details>



This document covers the specialized mathematical and reasoning model variants within the Qwen ecosystem, including mathematical problem-solving models, reasoning-focused architectures, and their training methodologies. These models are designed specifically for mathematical computation, logical reasoning, and complex problem-solving tasks.

For general language model capabilities, see [Core Model Families](#2). For code generation capabilities that overlap with mathematical reasoning, see [Code Generation Models](#3.3).

## Model Architecture Overview

The mathematical and reasoning models in the Qwen family are built around two primary specializations: dedicated mathematical models (`Qwen2.5-Math` series) and reasoning-focused models (`QwQ` series). Both leverage enhanced training methodologies and specialized datasets to achieve superior performance in analytical tasks.

```mermaid
graph TB
    subgraph "Mathematical Models"
        QwenMathBase["Qwen2.5-Math-1.5B/7B/72B"]
        QwenMathInstruct["Qwen2.5-Math-1.5B/7B/72B-Instruct"]
        QwenMathRM["Qwen2.5-Math-RM-72B"]
    end
    
    subgraph "Reasoning Models"
        QwQ32B["QwQ-32B-Preview"]
        QwQMax["QwQ-Max-Preview"]
    end
    
    subgraph "Training Components"
        MathCorpusV2["Qwen Math Corpus v2"]
        ReasoningData["Reasoning Training Data"]
        CoTData["Chain-of-Thought Data"]
        TIRData["Tool-Integrated Reasoning Data"]
    end
    
    subgraph "Reasoning Methods"
        CoT["Chain-of-Thought (CoT)"]
        TIR["Tool-Integrated Reasoning (TIR)"]
        PoT["Program-of-Thought (PoT)"]
    end
    
    MathCorpusV2 --> QwenMathBase
    QwenMathBase --> QwenMathInstruct
    QwenMathBase --> QwenMathRM
    
    ReasoningData --> QwQ32B
    ReasoningData --> QwQMax
    
    CoTData --> CoT
    TIRData --> TIR
    CoT --> QwenMathInstruct
    TIR --> QwenMathInstruct
    PoT --> QwenMathInstruct
```

Sources: [content/blog/qwen2.5-math/index.md:55-90](), [content/blog/qwq-32b-preview/index.md:49-66](), [content/blog/qwq-max-preview/index.md:50-65]()

## Qwen2.5-Math Series

The `Qwen2.5-Math` series represents the dedicated mathematical reasoning models, trained specifically for solving mathematical problems in both Chinese and English. The series includes base models, instruction-tuned variants, and a specialized reward model.

### Model Variants

| Model | Parameters | Context Length | Specialization |
|-------|------------|----------------|----------------|
| `Qwen2.5-Math-1.5B` | 1.5B | 4K | Base mathematical model |
| `Qwen2.5-Math-7B` | 7B | 4K | Base mathematical model |
| `Qwen2.5-Math-72B` | 72B | 4K | Base mathematical model |
| `Qwen2.5-Math-1.5B-Instruct` | 1.5B | 4K | Instruction-tuned |
| `Qwen2.5-Math-7B-Instruct` | 7B | 4K | Instruction-tuned |
| `Qwen2.5-Math-72B-Instruct` | 72B | 4K | Instruction-tuned |
| `Qwen2.5-Math-RM-72B` | 72B | 4K | Reward model |

### Training Data and Methodology

The `Qwen2.5-Math` models are trained on the `Qwen Math Corpus v2`, which expands from 700B tokens in v1 to over 1T tokens. The training process involves three key improvements over the previous `Qwen2-Math` series:

```mermaid
graph LR
    subgraph "Training Pipeline"
        QwenMath72BInstruct["Qwen2-Math-72B-Instruct"]
        WebData["Web Resources"]
        Books["Mathematical Books"]
        CodeData["Mathematical Code"]
        Qwen25Base["Qwen2.5 Base Models"]
    end
    
    subgraph "Data Processing"
        SyntheticData["Synthetic Math Data"]
        ChineseData["Chinese Math Data"]
        CorpusV2["Qwen Math Corpus v2"]
    end
    
    subgraph "Training Stages"
        PreTrain["Pre-training"]
        SFT["Supervised Fine-tuning"]
        GRPO["GRPO Reinforcement Learning"]
    end
    
    QwenMath72BInstruct --> SyntheticData
    WebData --> ChineseData
    Books --> ChineseData
    CodeData --> ChineseData
    
    SyntheticData --> CorpusV2
    ChineseData --> CorpusV2
    
    Qwen25Base --> PreTrain
    CorpusV2 --> PreTrain
    PreTrain --> SFT
    SFT --> GRPO
```

Sources: [content/blog/qwen2.5-math/index.md:70-85](), [content/blog/qwen2.5-math/index.md:88-95]()

### Reasoning Capabilities

The `Qwen2.5-Math-Instruct` models support multiple reasoning methodologies:

- **Chain-of-Thought (CoT)**: Step-by-step logical reasoning
- **Tool-Integrated Reasoning (TIR)**: Integration with Python interpreters for precise computation
- **Program-of-Thought (PoT)**: Code-based problem solving

Performance with TIR on the MATH benchmark:
- `Qwen2.5-Math-1.5B-Instruct`: 79.7
- `Qwen2.5-Math-7B-Instruct`: 85.3  
- `Qwen2.5-Math-72B-Instruct`: 87.8

Sources: [content/blog/qwen2.5-math/index.md:59-66](), [content/blog/qwen2.5-math/index.md:98-106]()

## QwQ Reasoning Models

The `QwQ` (Qwen with Questions) series focuses on deep reasoning and self-reflective problem-solving. These models demonstrate advanced analytical capabilities through questioning their own assumptions and exploring multiple reasoning paths.

### QwQ-32B-Preview

The `QwQ-32B-Preview` is an experimental research model with 32B parameters, designed to showcase advanced reasoning capabilities:

```mermaid
graph TB
    subgraph "QwQ-32B-Preview Architecture"
        InputLayer["Input Processing"]
        ReasoningEngine["Reasoning Engine"]
        SelfQuestion["Self-Questioning Module"]
        ReflectionLayer["Reflection Layer"]
        OutputLayer["Output Generation"]
    end
    
    subgraph "Reasoning Process"
        InitialAnalysis["Initial Analysis"]
        QuestionGeneration["Question Generation"]
        HypothesisTest["Hypothesis Testing"]
        SelfCorrection["Self-Correction"]
        FinalAnswer["Final Answer"]
    end
    
    InputLayer --> ReasoningEngine
    ReasoningEngine --> SelfQuestion
    SelfQuestion --> ReflectionLayer
    ReflectionLayer --> OutputLayer
    
    ReasoningEngine --> InitialAnalysis
    InitialAnalysis --> QuestionGeneration
    QuestionGeneration --> HypothesisTest
    HypothesisTest --> SelfCorrection
    SelfCorrection --> FinalAnswer
```

**Performance Benchmarks:**
- GPQA: 65.2% (graduate-level scientific reasoning)
- AIME: 50.0% (mathematical problem-solving)  
- MATH-500: 90.6% (comprehensive mathematical understanding)
- LiveCodeBench: 50.0% (programming scenarios)

Sources: [content/blog/qwq-32b-preview/index.md:66-78]()

### QwQ-Max-Preview

The `QwQ-Max-Preview` builds on `Qwen2.5-Max` and represents the latest advancement in reasoning capabilities, demonstrating enhanced performance in mathematics, coding, and agent-related tasks.

Sources: [content/blog/qwq-max-preview/index.md:52-65]()

## Training Methodologies

### Mathematical Model Training

The mathematical models use a multi-stage training approach:

1. **Pre-training**: On `Qwen Math Corpus v2` with 1T+ tokens
2. **Reward Model Training**: `Qwen2.5-Math-RM-72B` for quality assessment
3. **Supervised Fine-tuning**: Using rejection sampling guided by the reward model
4. **Reinforcement Learning**: GRPO (Group Relative Policy Optimization)

### Reasoning Model Training

The QwQ models employ specialized training for reasoning capabilities:

```mermaid
graph LR
    subgraph "Reasoning Training Components"
        ProcessReward["Process Reward Model"]
        LLMCritique["LLM Critique"]
        MultiStepReasoning["Multi-step Reasoning"]
        ReinforcementLearning["Reinforcement Learning"]
    end
    
    subgraph "Training Objectives"
        DeepReasoning["Deep Reasoning"]
        SelfReflection["Self-Reflection"]
        QuestionGeneration["Question Generation"]
        TruthSeeking["Truth Seeking"]
    end
    
    ProcessReward --> DeepReasoning
    LLMCritique --> SelfReflection
    MultiStepReasoning --> QuestionGeneration
    ReinforcementLearning --> TruthSeeking
```

Sources: [content/blog/qwq-32b-preview/index.md:101-103]()

## Performance Analysis

### Mathematical Benchmarks

The mathematical models show significant improvements across English and Chinese benchmarks:

| Model | MATH | GSM8K | CMATH | GaoKao Math QA |
|-------|------|--------|--------|----------------|
| `Qwen2.5-Math-1.5B` | +5.4 | - | - | +3.4 |
| `Qwen2.5-Math-7B` | +5.0 | - | - | +12.2 |
| `Qwen2.5-Math-72B` | +6.3 | - | - | +19.8 |

### Reasoning Benchmarks

The QwQ models demonstrate exceptional performance on complex reasoning tasks, particularly excelling in scenarios requiring deep analytical thinking and multi-step problem solving.

Sources: [content/blog/qwen2.5-math/index.md:83-86](), [content/blog/qwq-32b-preview/index.md:77-79]()

## Implementation and Integration

### Model Access

Mathematical and reasoning models are available through multiple channels:

- **Open Source**: Base and instruction-tuned models on Hugging Face and ModelScope
- **API Access**: Through DashScope and compatible endpoints
- **Local Deployment**: Via vLLM, Ollama, and other inference frameworks

### Tool Integration

The TIR (Tool-Integrated Reasoning) capability in `Qwen2.5-Math` models allows integration with:

- Python interpreters for numerical computation
- Symbolic computation engines
- Mathematical libraries and frameworks

Sources: [content/blog/qwen2.5-math/index.md:143-149]()

### Quality Assurance

Test set decontamination procedures are implemented using:
- 13-gram matching for potential contamination detection
- Text normalization and punctuation removal
- Longest common subsequence ratio thresholds (>0.6)
- Comprehensive filtering across evaluation datasets

Sources: [content/blog/qwen2.5-math/index.md:125-141]()

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/codeqwen1.5/index.md](content/blog/codeqwen1.5/index.md)
- [content/blog/codeqwen1.5/index.zh.md](content/blog/codeqwen1.5/index.zh.md)
- [content/blog/global-load-balance/index.md](content/blog/global-load-balance/index.md)
- [content/blog/global-load-balance/index.zh.md](content/blog/global-load-balance/index.zh.md)
- [content/blog/qwen-moe/index.md](content/blog/qwen-moe/index.md)
- [content/blog/qwen-moe/index.zh.md](content/blog/qwen-moe/index.zh.md)
- [content/blog/qwen/index.md](content/blog/qwen/index.md)
- [content/blog/qwen/index.zh.md](content/blog/qwen/index.zh.md)
- [content/blog/qwen1.5-110b/index.md](content/blog/qwen1.5-110b/index.md)
- [content/blog/qwen1.5-110b/index.zh.md](content/blog/qwen1.5-110b/index.zh.md)
- [content/blog/qwen2/index.md](content/blog/qwen2/index.md)
- [content/blog/qwen2/index.zh.md](content/blog/qwen2/index.zh.md)
- [content/publication/index.md](content/publication/index.md)

</details>



This document covers the core technical innovations and architectural decisions underlying the Qwen model family. It focuses on the transformer architecture improvements, Mixture of Experts (MoE) implementations, training methodologies, and optimization techniques that enable the Qwen models' performance and efficiency characteristics.

For information about specific model variants and their capabilities, see [Core Model Families](#2). For deployment and integration details, see [Deployment and Integration](#5).

## Core Transformer Architecture

The Qwen model family is built on a Transformer decoder architecture with several key innovations that improve performance and efficiency. The base architecture has evolved significantly from the original Qwen to Qwen2, incorporating modern techniques for better scaling and inference efficiency.

### Architecture Components

```mermaid
graph TB
    subgraph "Transformer Block"
        A["Input Embeddings"] --> B["Positional Encoding (RoPE)"]
        B --> C["Multi-Head Attention / GQA"]
        C --> D["LayerNorm + Residual"]
        D --> E["Feed Forward Network / MoE Layer"]
        E --> F["LayerNorm + Residual"]
        F --> G["Output"]
    end
    
    subgraph "Attention Mechanism"
        C --> H["Query Projection"]
        C --> I["Key Projection"]  
        C --> J["Value Projection"]
        H --> K["Attention Computation"]
        I --> K
        J --> K
        K --> L["Output Projection"]
    end
    
    subgraph "Feed Forward Options"
        E --> M["Dense FFN"]
        E --> N["MoE Layer"]
        N --> O["Router Network"]
        N --> P["Expert Networks"]
        O --> P
    end
```

**Key Architectural Features:**

- **Group Query Attention (GQA)**: Adopted across all Qwen2 model sizes for improved inference efficiency
- **RoPE Positional Encoding**: Enables context length scaling and extrapolation capabilities  
- **Tie Embedding**: Used in smaller models to increase non-embedding parameter ratio
- **Context Length Scaling**: Base models trained on 32K tokens with extrapolation to 128K

Sources: [content/blog/qwen2/index.md:61-78](), [content/blog/qwen2/index.zh.md:65-76]()

### Model Size Configurations

The Qwen family spans multiple parameter scales with different architectural choices optimized for each size:

| Model | Total Params | Non-Emb Params | GQA | Tie Embedding | Context Length |
|-------|-------------|----------------|-----|---------------|----------------|
| Qwen2-0.5B | 0.49B | 0.35B | True | True | 32K |
| Qwen2-1.5B | 1.54B | 1.31B | True | True | 32K |
| Qwen2-7B | 7.07B | 5.98B | True | False | 128K |
| Qwen2-57B-A14B | 57.41B | 56.32B | True | False | 64K |
| Qwen2-72B | 72.71B | 70.21B | True | False | 128K |

Sources: [content/blog/qwen2/index.md:62-72]()

## Mixture of Experts Innovations

The Qwen1.5-MoE models introduce several architectural innovations that improve upon traditional MoE designs, achieving 7B-level performance with only 2.7B activated parameters.

### MoE Architecture Design

```mermaid
graph LR
    subgraph "Input Processing"
        A["Input Tokens"] --> B["Router Network"]
    end
    
    subgraph "Expert Selection"
        B --> C["Shared Experts (4)"]
        B --> D["Routing Experts (60)"]
        D --> E["Top-K Selection (K=4)"]
    end
    
    subgraph "Expert Networks"
        C --> F["Always Activated"]
        E --> G["Expert_1"]
        E --> H["Expert_2"] 
        E --> I["Expert_3"]
        E --> J["Expert_4"]
        F --> K["Output Aggregation"]
        G --> K
        H --> K
        I --> K
        J --> K
    end
    
    subgraph "Fine-grained Design"
        L["Traditional FFN"] --> M["Split into Segments"]
        M --> N["64 Total Experts"]
        N --> O["More Experts, Same Params"]
    end
```

**Key MoE Innovations:**

1. **Fine-grained Experts**: 64 experts total instead of traditional 8, achieved by splitting FFN layers into segments
2. **Shared + Routing Expert Design**: 4 always-activated shared experts + 60 routing experts with top-4 selection
3. **Upcycling Initialization**: Converting pre-trained dense models (Qwen-1.8B) to MoE architecture
4. **Global Load Balancing**: Training-time load balancing across global batch instead of micro-batch level

Sources: [content/blog/qwen-moe/index.md:54-66](), [content/blog/qwen-moe/index.zh.md:51-62]()

### Load Balancing Architecture

The load balancing system addresses a critical limitation in MoE training where micro-batch level balancing prevents expert specialization:

```mermaid
graph TB
    subgraph "Traditional Micro-batch Balance"
        A["Micro-batch 1"] --> B["Local Expert Frequency f_i"]
        C["Micro-batch 2"] --> D["Local Expert Frequency f_i"]
        E["Micro-batch N"] --> F["Local Expert Frequency f_i"]
        B --> G["Local Balance Loss"]
        D --> G
        F --> G
        G --> H["Forces Uniform Distribution"]
    end
    
    subgraph "Global Balance Innovation"
        I["All Micro-batches"] --> J["Global Expert Frequency f_i_global"]
        J --> K["Sync Across Nodes"]
        K --> L["Global Balance Loss"]
        L --> M["Enables Expert Specialization"]
    end
    
    subgraph "Load Balance Formula"
        N["L_balance = N_E * Σ(f_i * p_i)"]
        O["f_i: Expert activation frequency"]
        P["p_i: Average gating score"]
        Q["N_E: Number of experts"]
    end
```

**Load Balance Loss Calculation:**
- **Micro-batch**: `L_balance = N_E * Σ(f_i * p_i)` computed per micro-batch
- **Global**: `L_global = N_E * Σ(f_i_global * p_i_global)` computed across entire global batch
- **Expert frequency vector**: Only requires syncing a single vector of size `N_E`, minimal communication overhead

Sources: [content/blog/global-load-balance/index.md:74-84](), [content/blog/global-load-balance/index.zh.md:56-61]()

## Training and Optimization Techniques

### Multi-stage Training Pipeline

The Qwen models use a sophisticated training pipeline that progresses from pre-training through specialized post-training stages:

```mermaid
graph LR
    subgraph "Pre-training Stage"
        A["Raw Data Collection"] --> B["Data Processing & Filtering"]
        B --> C["Tokenization"]
        C --> D["Next Token Prediction Training"]
        D --> E["Base Language Model"]
    end
    
    subgraph "Post-training Stage"
        E --> F["Supervised Fine-tuning (SFT)"]
        F --> G["Reward Model Training"]
        G --> H["Reinforcement Learning (RLHF/DPO)"]
        H --> I["Instruction-tuned Model"]
    end
    
    subgraph "Specialized Training"
        I --> J["Domain-specific SFT"]
        J --> K["Code Models"]
        J --> L["Math Models"]
        J --> M["Multimodal Models"]
    end
    
    subgraph "MoE Specific"
        N["Dense Model Checkpoint"] --> O["MoE Conversion (Upcycling)"]
        O --> P["MoE Pre-training"]
        P --> Q["Global Load Balancing"]
    end
```

**Training Innovations:**

1. **Scalable Alignment**: Minimal human annotation with automated alignment strategies
2. **Rejection Sampling**: For mathematical reasoning improvement
3. **Execution Feedback**: For code generation and instruction following
4. **Online Merging Optimizer**: Reduces alignment tax during post-training
5. **MoE Upcycling**: Efficient conversion from dense to sparse models

Sources: [content/blog/qwen2/index.md:104](), [content/blog/qwen-moe/index.md:62-63]()

### Context Length Scaling

The models implement advanced techniques for extending context length beyond training limits:

```mermaid
graph TB
    subgraph "Context Length Techniques"
        A["Base Training (32K)"] --> B["RoPE Base Scaling"]
        B --> C["YARN Extension"]
        C --> D["Dual Chunk Attention"]
        D --> E["128K Context Support"]
    end
    
    subgraph "Evaluation Methods"
        F["Perplexity Evaluation"] --> G["128K Extrapolation"]
        H["Needle in Haystack"] --> I["Information Retrieval"]
        J["Long Context Tasks"] --> K["Practical Applications"]
    end
    
    subgraph "Model Capabilities"
        L["Qwen2-7B-Instruct: 128K"]
        M["Qwen2-72B-Instruct: 128K"]
        N["Qwen2-57B-A14B-Instruct: 64K"]
        O["Smaller Models: 32K"]
    end
```

Sources: [content/blog/qwen2/index.md:75-77](), [content/blog/qwen2/index.md:132-137]()

## Model Architecture Evolution

### Qwen Family Progression

The architectural improvements across generations demonstrate clear scaling and efficiency gains:

```mermaid
graph LR
    subgraph "Qwen (Original)"
        A["Standard Transformer"]
        B["Limited Context (8K/32K)"]
        C["Dense Architecture Only"]
    end
    
    subgraph "Qwen1.5"
        D["Hugging Face Native"]
        E["Extended Context (32K)"]
        F["MoE Introduction"]
        G["GQA (32B/110B only)"]
    end
    
    subgraph "Qwen2"
        H["Universal GQA Adoption"]
        I["Extended Context (128K)"]
        J["Improved MoE (57B-A14B)"]
        K["Enhanced Multilingual"]
        L["Apache 2.0 License"]
    end
    
    A --> D
    D --> H
    F --> J
    E --> I
```

**Key Evolution Points:**

1. **GQA Adoption**: From select models (Qwen1.5-32B/110B) to universal implementation (all Qwen2)
2. **Context Scaling**: Progressive increase from 8K → 32K → 128K tokens
3. **MoE Refinement**: From experimental (Qwen1.5-MoE) to production-ready (Qwen2-57B-A14B)
4. **Efficiency Improvements**: Better parameter utilization and inference speed

Sources: [content/blog/qwen2/index.md:73](), [content/blog/qwen1.5-110b/index.md:51-52]()

### Performance Scaling Characteristics

```mermaid
graph LR
    subgraph "Parameter Efficiency"
        A["Qwen1.5-MoE-A2.7B"] --> B["2.7B Activated"]
        B --> C["7B Performance"]
        D["Qwen2-57B-A14B"] --> E["14B Activated"] 
        E --> F["34B+ Performance"]
    end
    
    subgraph "Training Efficiency"
        G["75% Cost Reduction"] --> H["MoE vs Dense"]
        I["1.74x Inference Speed"] --> J["Sparse Activation"]
        K["Global Load Balance"] --> L["Expert Specialization"]
    end
    
    subgraph "Quality Scaling"
        M["Dense Model Baseline"] --> N["Parameter Scaling"]
        N --> O["MoE Efficiency Gains"]
        O --> P["Specialized Performance"]
    end
```

Sources: [content/blog/qwen-moe/index.md:94-95](), [content/blog/global-load-balance/index.md:88-91]()

## Specialized Architectures

### Multimodal Extensions

The Qwen architecture serves as a foundation for multimodal capabilities through modality alignment techniques:

```mermaid
graph TB
    subgraph "Base LLM"
        A["Qwen Language Model"] --> B["Text Understanding"]
    end
    
    subgraph "Vision Extension"
        C["Image Encoder"] --> D["Vision-Language Alignment"]
        D --> E["Qwen-VL"]
        A --> D
    end
    
    subgraph "Audio Extension"  
        F["Audio Encoder"] --> G["Audio-Language Alignment"]
        G --> H["Qwen-Audio"]
        A --> G
    end
    
    subgraph "Multimodal Fusion"
        I["Vision + Audio + Text"] --> J["Qwen2.5-Omni"]
        E --> I
        H --> I
    end
    
    subgraph "Specialized Models"
        K["Code Training Data"] --> L["CodeQwen"]
        M["Math Training Data"] --> N["Qwen-Math"]
        O["TTS Training Data"] --> P["Qwen-TTS"]
        A --> L
        A --> N  
        A --> P
    end
```

**Architecture Adaptations:**

1. **Modality Alignment**: Cross-modal attention mechanisms for vision and audio integration
2. **Domain Specialization**: Targeted training data and architectural modifications for specific tasks
3. **Unified Framework**: Consistent transformer backbone across all modalities

Sources: [content/blog/qwen/index.md:60-64](), [content/blog/codeqwen1.5/index.md:53]()

### Code-Specific Optimizations

CodeQwen models incorporate several architectural optimizations for programming tasks:

```mermaid
graph LR
    subgraph "Code Architecture"
        A["Base Qwen Model"] --> B["Code-specific Tokenizer"]
        B --> C["Programming Language Support (92)"]
        C --> D["Long Context Code (64K)"]
        D --> E["Repository-level Understanding"]
    end
    
    subgraph "Training Adaptations"
        F["Code Data Preprocessing"] --> G["Syntax-aware Training"]
        G --> H["Execution Feedback"]
        H --> I["Code Generation + Debugging"]
    end
    
    subgraph "Evaluation Framework"
        J["HumanEval/MBPP"] --> K["Multi-language Support"]
        L["LiveCodeBench"] --> M["Dynamic Evaluation"]
        N["SWE-Bench"] --> O["Real-world Tasks"]
    end
```

Sources: [content/blog/codeqwen1.5/index.md:185-187](), [content/blog/codeqwen1.5/index.zh.md:185-187]()

---

# Page: Mixture of Experts Architecture

# Mixture of Experts Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/codeqwen1.5/index.md](content/blog/codeqwen1.5/index.md)
- [content/blog/codeqwen1.5/index.zh.md](content/blog/codeqwen1.5/index.zh.md)
- [content/blog/global-load-balance/index.md](content/blog/global-load-balance/index.md)
- [content/blog/global-load-balance/index.zh.md](content/blog/global-load-balance/index.zh.md)
- [content/blog/qwen-moe/index.md](content/blog/qwen-moe/index.md)
- [content/blog/qwen-moe/index.zh.md](content/blog/qwen-moe/index.zh.md)
- [content/blog/qwen1.5-110b/index.md](content/blog/qwen1.5-110b/index.md)
- [content/blog/qwen1.5-110b/index.zh.md](content/blog/qwen1.5-110b/index.zh.md)

</details>



This document provides a detailed technical explanation of the Mixture of Experts (MoE) architecture as implemented in the Qwen model family, with specific focus on the `Qwen1.5-MoE-A2.7B` model and advanced load balancing techniques. For information about other Qwen model architectures, see [Core Model Families](#2). For deployment specifics, see [Platform Distribution and APIs](#5.1).

## Architecture Overview

The Qwen1.5-MoE models implement a specialized MoE architecture that extends the standard transformer decoder with several key innovations: fine-grained experts, shared expert routing, and improved initialization strategies.

### Core MoE Components

```mermaid
graph TB
    subgraph "Transformer Block with MoE"
        Input["Input Tokens"] --> SelfAttn["Self-Attention Layer"]
        SelfAttn --> Router["Router Network<br/>(Linear Layer)"]
        
        subgraph "Expert Pool"
            SE1["Shared Expert 1"]
            SE2["Shared Expert 2"] 
            SE3["Shared Expert 3"]
            SE4["Shared Expert 4"]
            RE1["Routing Expert 1"]
            RE2["Routing Expert 2"]
            REDots["..."]
            RE60["Routing Expert 60"]
        end
        
        Router --> SE1
        Router --> SE2
        Router --> SE3
        Router --> SE4
        Router -.-> RE1
        Router -.-> RE2
        Router -.-> REDots
        Router -.-> RE60
        
        SE1 --> Aggregator["Output Aggregation"]
        SE2 --> Aggregator
        SE3 --> Aggregator
        SE4 --> Aggregator
        RE1 -.-> Aggregator
        RE2 -.-> Aggregator
        REDots -.-> Aggregator
        RE60 -.-> Aggregator
        
        Aggregator --> Output["Layer Output"]
    end
```

**MoE Layer Mathematical Formulation**

The MoE layer output is computed as:
```
y = Σ(i∈N_E, g_i∈topK) g_i(x) * E_i(x)
```

Where `N_E` is the total number of experts, `g_i(x)` is the gating score from the router, and `E_i(x)` is the output of expert `i`.

**Sources:** [content/blog/qwen-moe/index.md:54-65]()

### Fine-Grained Expert Architecture

```mermaid
graph LR
    subgraph "Traditional MoE (8 Experts)"
        FFN1["FFN Expert 1<br/>(Full Size)"]
        FFN2["FFN Expert 2<br/>(Full Size)"]
        FFNDots1["..."]
        FFN8["FFN Expert 8<br/>(Full Size)"]
    end
    
    subgraph "Fine-Grained MoE (64 Experts)"
        subgraph "Partitioned FFN 1"
            P1_1["Expert 1"]
            P1_2["Expert 2"]
            P1_Dots["..."]
            P1_8["Expert 8"]
        end
        subgraph "Partitioned FFN 2"
            P2_1["Expert 9"]
            P2_2["Expert 10"]
            P2_Dots["..."]
            P2_8["Expert 16"]
        end
        MoreParts["..."]
        subgraph "Partitioned FFN 8"
            P8_1["Expert 57"]
            P8_2["Expert 58"]
            P8_Dots["..."]
            P8_8["Expert 64"]
        end
    end
```

The `Qwen1.5-MoE-A2.7B` implements 64 fine-grained experts by partitioning each FFN layer into multiple smaller expert components, providing 8x more experts than conventional MoE setups without increasing parameter count.

**Sources:** [content/blog/qwen-moe/index.md:61]()

## Load Balancing Mechanisms

### Traditional vs Global Load Balancing

```mermaid
graph TB
    subgraph "Micro-batch Load Balancing (Traditional)"
        MB1["Micro-batch 1<br/>(Code Data)"] --> LB1["Local Balance Loss<br/>L_balance = N_E Σf_i*p_i"]
        MB2["Micro-batch 2<br/>(Math Data)"] --> LB2["Local Balance Loss<br/>L_balance = N_E Σf_i*p_i"]
        MB3["Micro-batch 3<br/>(Text Data)"] --> LB3["Local Balance Loss<br/>L_balance = N_E Σf_i*p_i"]
        
        LB1 --> AVG["Average Loss<br/>Across Batches"]
        LB2 --> AVG
        LB3 --> AVG
        
        AVG --> Problem["Problem: Forces uniform<br/>distribution within<br/>domain-specific batches"]
    end
    
    subgraph "Global Load Balancing (Improved)"
        GB1["All Micro-batches"] --> Sync["Synchronize f_i<br/>Across Parallel Groups"]
        Sync --> GLB["Global Balance Loss<br/>L_global = N_E Σf_i^global*p_i^global"]
        GLB --> Benefit["Benefit: Enables expert<br/>specialization by domain"]
    end
```

**Load Balance Loss Formula:**
```
L_balance = N_E * Σ(i=1 to N_E) f_i * p_i
```

Where:
- `N_E`: Number of experts
- `f_i`: Activation frequency of expert `i`
- `p_i`: Average gating score for expert `i`

**Global Balance Implementation:**
```
L_global = (1/N_P) * Σ(j=1 to N_P)(N_E * Σ(i=1 to N_E) f̄_i * P^j_i)
```

**Sources:** [content/blog/global-load-balance/index.md:57-84]()

## Model Specifications

### Parameter Distribution

| Component | Count | Notes |
|-----------|-------|-------|
| Total Parameters | 14.3B | Full model size |
| Activated Parameters | 2.7B | Per forward pass |
| Non-embedding Activated | 2.0B | Excludes embedding layers |
| Shared Experts | 4 | Always activated |
| Routing Experts | 60 | 4 activated per token |
| Total Experts | 64 | Fine-grained partitioning |

**Sources:** [content/blog/qwen-moe/index.md:87-94]()

### Performance Characteristics

```mermaid
graph LR
    subgraph "Training Efficiency"
        TC["Training Cost<br/>-75% vs Qwen1.5-7B"]
        TP["Training Tokens<br/>Reduced via Upcycling"]
    end
    
    subgraph "Inference Performance"
        Speed["Inference Speed<br/>1.74x faster"]
        Memory["Memory Usage<br/>Higher but manageable"]
        Throughput["Throughput<br/>2.01 req/sec vs 1.15"]
    end
    
    subgraph "Model Quality"
        MMLU["MMLU: 62.5"]
        GSM8K["GSM8K: 61.5"] 
        HumanEval["HumanEval: 34.2"]
        MTBench["MT-Bench: 7.17"]
    end
```

**Sources:** [content/blog/qwen-moe/index.md:95-104]()

## Implementation Details

### Model Integration

The `Qwen1.5-MoE` models use the `qwen2_moe` implementation in Hugging Face transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen1.5-MoE-A2.7B-Chat-GPTQ-Int4",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen1.5-MoE-A2.7B-Chat")
```

**Sources:** [content/blog/qwen-moe/index.md:117-124]()

### Initialization Strategy (Upcycling)

```mermaid
graph LR
    Base["Qwen-1.8B<br/>Base Model"] --> Transform["Transform to MoE<br/>(Upcycling Process)"]
    Transform --> Random["Add Randomness<br/>During Initialization"]
    Random --> MoE["Qwen1.5-MoE-A2.7B<br/>Final Model"]
    
    Transform --> Benefits["Benefits:<br/>• Faster convergence<br/>• Better performance<br/>• Reduced training tokens"]
```

The initialization process avoids training from scratch by repurposing the existing `Qwen-1.8B` model and introducing strategic randomness to accelerate convergence.

**Sources:** [content/blog/qwen-moe/index.md:63]()

### Quantization Support

Available model variants:
- `Qwen/Qwen1.5-MoE-A2.7B-Chat` (Base model)
- `Qwen/Qwen1.5-MoE-A2.7B-Chat-GPTQ-Int4` (4-bit quantization)

**Note:** AWQ quantization is not currently supported for MoE models.

**Sources:** [content/blog/qwen-moe/index.md:111]()

## Deployment Architecture

### Framework Integration

```mermaid
graph TB
    subgraph "Development Requirements"
        HF["Hugging Face Transformers<br/>(Source Installation Required)"]
        vLLM["vLLM<br/>(Source Installation Required)"]
    end
    
    subgraph "Model Loading"
        AutoModel["AutoModelForCausalLM.from_pretrained()"]
        DeviceMap["device_map='auto'"]
        ModelName["Model Name:<br/>Qwen/Qwen1.5-MoE-A2.7B-Chat"]
    end
    
    subgraph "API Deployment"
        OpenAI["OpenAI-Compatible API<br/>via vLLM"]
        Server["python -m vllm.entrypoints.openai.api_server"]
        Endpoint["http://localhost:8000/v1/chat/completions"]
    end
    
    HF --> AutoModel
    vLLM --> Server
    AutoModel --> DeviceMap
    DeviceMap --> ModelName
    Server --> OpenAI
    OpenAI --> Endpoint
```

**Installation Requirements:**
```bash
# Transformers from source
git clone https://github.com/huggingface/transformers
cd transformers
pip install -e .

# vLLM from source  
git clone https://github.com/vllm-project/vllm.git
cd vllm
pip install -e .
```

**Sources:** [content/blog/qwen-moe/index.md:105-157]()

## Expert Specialization Analysis

Global load balancing enables domain-specific expert specialization:

| Balance Method | Expert Activation Pattern | Domain Specialization |
|----------------|---------------------------|----------------------|
| Micro-batch | Uniform across all experts | Minimal |
| Global-batch | Domain-specific clustering | Significant |

The global balancing approach allows experts to develop specialization for specific data domains (code, mathematics, text) rather than forcing uniform activation across all content types.

**Sources:** [content/blog/global-load-balance/index.md:88-91]()

---

# Page: Training and Optimization

# Training and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qwen/index.md](content/blog/qwen/index.md)
- [content/blog/qwen/index.zh.md](content/blog/qwen/index.zh.md)
- [content/blog/qwen2.5-coder/index.md](content/blog/qwen2.5-coder/index.md)
- [content/blog/qwen2.5-coder/index.zh.md](content/blog/qwen2.5-coder/index.zh.md)
- [content/blog/qwen2.5-llm/cases/1_1.json](content/blog/qwen2.5-llm/cases/1_1.json)
- [content/blog/qwen2.5-llm/cases/1_2.json](content/blog/qwen2.5-llm/cases/1_2.json)
- [content/blog/qwen2.5-llm/cases/1_3.json](content/blog/qwen2.5-llm/cases/1_3.json)
- [content/blog/qwen2.5-llm/index.md](content/blog/qwen2.5-llm/index.md)
- [content/blog/qwen2.5-llm/index.zh.md](content/blog/qwen2.5-llm/index.zh.md)
- [content/blog/qwen2.5-math/index.md](content/blog/qwen2.5-math/index.md)
- [content/blog/qwen2.5-math/index.zh.md](content/blog/qwen2.5-math/index.zh.md)
- [content/blog/qwen2.5/index.md](content/blog/qwen2.5/index.md)
- [content/blog/qwen2.5/index.zh.md](content/blog/qwen2.5/index.zh.md)
- [content/blog/qwen2/index.md](content/blog/qwen2/index.md)
- [content/blog/qwen2/index.zh.md](content/blog/qwen2/index.zh.md)
- [content/blog/qwen3/index.md](content/blog/qwen3/index.md)
- [content/blog/qwen3/index.zh.md](content/blog/qwen3/index.zh.md)
- [content/publication/index.md](content/publication/index.md)

</details>



This document covers the training methodologies, optimization strategies, and alignment techniques used across the Qwen model family. It focuses on the technical aspects of pre-training, post-training, and specialized domain adaptation approaches that enable the models' capabilities.

For information about the MoE architecture and load balancing techniques, see [4.1](#4.1). For deployment and performance optimization in production environments, see [5.1](#5.1).

## Pre-training Methodologies

The Qwen family employs a systematic approach to pre-training that has evolved significantly across model generations. The core methodology follows the standard transformer-based language modeling approach using next token prediction, but with sophisticated data scaling and multi-stage training strategies.

### Data Scaling Evolution

```mermaid
graph LR
    Qwen1["Qwen (Original)"] --> |"2-3T tokens"| Qwen2["Qwen2"]
    Qwen2 --> |"7T tokens"| Qwen25["Qwen2.5"]
    Qwen25 --> |"18T tokens"| Qwen3["Qwen3"]
    Qwen3 --> |"36T tokens"| Future["Future Models"]
    
    Qwen1 --> Data1["Multilingual Data<br/>Basic Coverage"]
    Qwen2 --> Data2["Enhanced Multilingual<br/>27 Languages"]
    Qwen25 --> Data3["Large-scale Dataset<br/>Quality Focus"]
    Qwen3 --> Data4["PDF Documents<br/>Synthetic Data<br/>119 Languages"]
```

**Multi-Stage Pre-training Pipeline (Qwen3)**

The most advanced pre-training approach is demonstrated in Qwen3, which uses a three-stage process:

```mermaid
graph TD
    S1["Stage 1 (S1)<br/>Basic Language Skills"] --> |"30T+ tokens<br/>4K context"| S2["Stage 2 (S2)<br/>Knowledge Enhancement"] 
    S2 --> |"5T tokens<br/>STEM/Coding focus"| S3["Stage 3<br/>Context Extension"]
    S3 --> |"High-quality data<br/>32K context"| Final["Final Base Model"]
    
    S1 --> Skills1["General Knowledge<br/>Language Understanding"]
    S2 --> Skills2["STEM Capabilities<br/>Coding Proficiency<br/>Reasoning Tasks"]
    S3 --> Skills3["Long Context<br/>Extended Input Handling"]
```

### Specialized Pre-training Approaches

Different model variants employ domain-specific pre-training strategies:

**Qwen2.5-Coder Training**
- **Data Volume**: 5.5 trillion tokens of code-related data
- **Data Types**: Source code, text-code grounding data, synthetic data
- **Balance**: Maintains math and general capabilities while enhancing coding

**Qwen2.5-Math Training**
- **Corpus**: Qwen Math Corpus v2 (1T+ tokens, expanded from 700B)
- **Data Sources**: Web resources, books, code, synthetic data from Qwen2.5-Math and Qwen2.5-Coder
- **Context**: 4K tokens maintained for mathematical reasoning tasks

Sources: [content/blog/qwen3/index.zh.md:130-140](), [content/blog/qwen2.5-coder/index.md:54-56](), [content/blog/qwen2.5-math/index.md:70-80]()

## Post-training and Alignment

Post-training encompasses both Supervised Fine-Tuning (SFT) and Reinforcement Learning from Human Feedback (RLHF), referred to collectively as "alignment" in the Qwen methodology.

### Standard Post-training Pipeline

```mermaid
graph LR
    Base["Base Model"] --> SFT["Supervised Fine-Tuning"]
    SFT --> RLHF["RLHF/GRPO"]
    RLHF --> Aligned["Aligned Chat Model"]
    
    SFT --> SFTData["Diverse SFT Data<br/>Quality Control<br/>Manual + Auto Eval"]
    RLHF --> RLHFData["Reward Model<br/>PPO Training<br/>Comparison Data"]
    
    subgraph "Quality Control"
        Manual["Manual Checking"]
        Auto["Automatic Evaluation"]
    end
```

### Advanced Hybrid Training (Qwen3)

The most sophisticated post-training approach is implemented in Qwen3, featuring a four-stage pipeline that enables both thinking and non-thinking modes:

```mermaid
graph TD
    Stage1["Stage 1: Long CoT Cold Start"] --> Stage2["Stage 2: Reasoning-based RL"]
    Stage2 --> Stage3["Stage 3: Thinking Mode Fusion"] 
    Stage3 --> Stage4["Stage 4: General RL"]
    
    Stage1 --> Data1["Long Chain-of-Thought Data<br/>Math, Code, Logic, STEM"]
    Stage2 --> Data2["Rule-based Rewards<br/>Exploration Enhancement<br/>Large-scale RL"]
    Stage3 --> Data3["Combined Data:<br/>Long CoT + Standard SFT<br/>Mode Integration"]
    Stage4 --> Data4["20+ General Domains<br/>Instruction Following<br/>Agent Capabilities"]
    
    Stage4 --> Output["Hybrid Model<br/>Thinking + Non-thinking"]
```

### Reward Model Development

Critical to RLHF success is the development of high-quality reward models:

**Reward Model Training Process**
1. **Pre-training**: Large-scale comparison data
2. **Fine-tuning**: Carefully labeled high-quality comparison data
3. **Iterative Improvement**: Using previous generation models for data synthesis

```mermaid
graph LR
    CompData["Large-scale<br/>Comparison Data"] --> RMPretrain["Reward Model<br/>Pre-training"]
    RMPretrain --> LabeledData["High-quality<br/>Labeled Data"]
    LabeledData --> RMFinetune["Reward Model<br/>Fine-tuning"]
    RMFinetune --> PPO["PPO Training"]
    PPO --> ChatModel["Final Chat Model"]
    
    RMFinetune --> Feedback["Human Preference<br/>Evaluation"]
    Feedback --> Iteration["Iterative<br/>Improvement"]
```

Sources: [content/blog/qwen3/index.zh.md:149-159](), [content/blog/qwen/index.md:96-101](), [content/blog/qwen2.5-math/index.md:89-95]()

## Specialized Domain Training

### Mathematical Reasoning Training

Qwen2.5-Math employs a sophisticated approach combining multiple reasoning methods:

```mermaid
graph TD
    BaseModel["Qwen2.5 Base"] --> MathPretrain["Math Corpus v2<br/>1T+ tokens"]
    MathPretrain --> MathBase["Qwen2.5-Math Base"]
    
    MathBase --> SFT["SFT with CoT + TIR"]
    RewardModel["Qwen2.5-Math-RM-72B"] --> RejectionSampling["Rejection Sampling"]
    RejectionSampling --> SFT
    SFT --> GRPO["GRPO Reinforcement Learning"]
    RewardModel --> GRPO
    GRPO --> MathInstruct["Qwen2.5-Math-Instruct"]
    
    SFT --> Methods["CoT: Chain-of-Thought<br/>TIR: Tool-Integrated Reasoning<br/>Bilingual: Chinese + English"]
```

### Code Generation Training

The Qwen2.5-Coder training focuses on maintaining general capabilities while dramatically improving coding performance:

```mermaid
graph LR
    Qwen25Base["Qwen2.5 Base"] --> CodeContinual["Continual Training"]
    CodeContinual --> CoderBase["Qwen2.5-Coder Base"]
    
    CodeData["5.5T Code Tokens<br/>Source Code<br/>Text-Code Grounding<br/>Synthetic Data"] --> CodeContinual
    MathData["Math Capability Data"] --> CodeContinual
    GeneralData["General Ability Data"] --> CodeContinual
    
    CoderBase --> CoderSFT["Instruction Tuning"]
    CoderSFT --> CoderInstruct["Qwen2.5-Coder-Instruct"]
```

Sources: [content/blog/qwen2.5-math/index.zh.md:70-93](), [content/blog/qwen2.5-coder/index.md:50-66]()

## Optimization Strategies

### Context Length Extension

Context length extension is achieved through continual pre-training with specific architectural modifications:

**RoPE (Rotary Position Embedding) Enhancement**
- Larger base values for extended context
- Effective for both interpolation and extrapolation
- Graduated extension: 4K → 32K → 128K tokens

```mermaid
graph LR
    BaseModel["Base Model<br/>4K Context"] --> Continual["Continual Pre-training"]
    Continual --> Extended["Extended Context Model"]
    
    RoPE["RoPE Modifications<br/>Larger Base Values"] --> Continual
    LongData["High-quality<br/>Long Context Data"] --> Continual
    
    Extended --> Eval1["L-Eval Assessment"]
    Extended --> Eval2["Needle in Haystack<br/>Testing"]
```

### Performance Scaling Strategies

**Model Size Optimization**
The Qwen family demonstrates efficient parameter utilization, where newer models achieve superior performance with fewer parameters:

- Qwen3-1.7B ≈ Qwen2.5-3B performance
- Qwen3-4B ≈ Qwen2.5-7B performance  
- Qwen3-MoE achieves similar performance to dense models with 10% active parameters

**Training Efficiency Improvements**
1. **Architecture Enhancements**: Improved model architectures reduce parameter requirements
2. **Data Quality**: Higher quality training data improves efficiency
3. **Training Methods**: More effective training procedures enhance parameter utilization

### Thinking Budget Control

Qwen3 introduces sophisticated thinking budget control for optimal cost-performance balance:

```mermaid
graph TD
    UserInput["User Input"] --> BudgetDecision["Thinking Budget<br/>Decision"]
    BudgetDecision --> ThinkingMode["Thinking Mode<br/>Deep Reasoning"]
    BudgetDecision --> FastMode["Non-Thinking Mode<br/>Quick Response"]
    
    ThinkingMode --> Complex["Complex Problems<br/>Extended Reasoning"]
    FastMode --> Simple["Simple Questions<br/>Immediate Answers"]
    
    Budget["Computational Budget"] --> BudgetDecision
    TaskComplexity["Task Complexity"] --> BudgetDecision
```

This system enables scalable and smooth performance improvements directly correlated with allocated computational reasoning budget, allowing users to configure task-specific budgets for optimal cost-efficiency balance.

Sources: [content/blog/qwen/index.md:81-88](), [content/blog/qwen3/index.md:102-104](), [content/blog/qwen3/index.zh.md:140-145]()

---

# Page: Deployment and Integration

# Deployment and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/about/index.md](content/about/index.md)
- [content/blog/qwen1.5/index.md](content/blog/qwen1.5/index.md)
- [content/blog/qwen1.5/index.zh.md](content/blog/qwen1.5/index.zh.md)
- [content/blog/qwen3-coder/cases/demo1.json](content/blog/qwen3-coder/cases/demo1.json)
- [content/blog/qwen3-coder/cases/demo2.json](content/blog/qwen3-coder/cases/demo2.json)
- [content/blog/qwen3-coder/cases/demo3.json](content/blog/qwen3-coder/cases/demo3.json)
- [content/blog/qwen3-coder/cases/demo4.json](content/blog/qwen3-coder/cases/demo4.json)
- [content/blog/qwen3-coder/cases/demo5.json](content/blog/qwen3-coder/cases/demo5.json)
- [content/blog/qwen3-coder/cases/demo6.json](content/blog/qwen3-coder/cases/demo6.json)
- [content/blog/qwen3-coder/cases/demo7.json](content/blog/qwen3-coder/cases/demo7.json)
- [content/blog/qwen3-coder/index.md](content/blog/qwen3-coder/index.md)
- [content/blog/qwen3-coder/index.zh.md](content/blog/qwen3-coder/index.zh.md)
- [content/resources/index.md](content/resources/index.md)
- [static/favicon.png](static/favicon.png)
- [static/favicon/android-chrome-192x192.png](static/favicon/android-chrome-192x192.png)
- [static/favicon/android-chrome-512x512.png](static/favicon/android-chrome-512x512.png)
- [static/favicon/apple-touch-icon.png](static/favicon/apple-touch-icon.png)
- [static/favicon/favicon-16x16.png](static/favicon/favicon-16x16.png)
- [static/favicon/favicon-32x32.png](static/favicon/favicon-32x32.png)
- [static/favicon/favicon.ico](static/favicon/favicon.ico)

</details>



This document covers the deployment infrastructure and integration pathways for the Qwen model family. It details the available distribution platforms, API access methods, deployment frameworks, and developer tools that enable integration of Qwen models into applications and workflows. 

For information about the core model architectures and training methodologies, see [Technical Architecture](#4). For details about specific model variants and their capabilities, see [Core Model Families](#2) and [Specialized Model Variants](#3).

## Platform Distribution

The Qwen model ecosystem provides multiple distribution channels to ensure broad accessibility across different developer communities and geographic regions.

### Distribution Architecture

```mermaid
graph TB
    subgraph "Source Repositories"
        GH["GitHub<br/>QwenLM Organization"]
        MS["ModelScope<br/>qwen Organization"] 
        HF["Hugging Face<br/>Qwen Organization"]
    end
    
    subgraph "Model Access Patterns"
        Direct["Direct Download<br/>git clone, wget"]
        Transform["transformers.AutoModelForCausalLM<br/>from_pretrained()"]
        MSScope["modelscope.AutoModelForCausalLM<br/>from_pretrained()"]
    end
    
    subgraph "Quantized Variants"
        GPTQ["GPTQ Models<br/>Int4/Int8"]
        AWQ["AWQ Models<br/>AutoAWQ Compatible"]
        GGUF["GGUF Models<br/>llama.cpp Compatible"]
    end
    
    GH --> Direct
    HF --> Transform
    MS --> MSScope
    
    HF --> GPTQ
    HF --> AWQ
    HF --> GGUF
    
    Transform --> LoadModel["model = AutoModelForCausalLM<br/>.from_pretrained()"]
    GPTQ --> LoadQuant["Quantized Loading<br/>device_map='auto'"]
    AWQ --> LoadQuant
```

The primary distribution platforms each serve specific developer communities:

- **GitHub** (`QwenLM` organization): Source code, documentation, and issue tracking
- **Hugging Face** (`Qwen` organization): Model weights with native `transformers` integration  
- **ModelScope** (`qwen` organization): Primary platform for users in mainland China

Since Qwen1.5, models integrate natively with Hugging Face `transformers>=4.37.0`, eliminating the need for `trust_remote_code=True` parameter.

**Sources:** [content/blog/qwen1.5/index.md:51-56](), [content/resources/index.md:18-22]()

### Model Loading Patterns

```mermaid
graph LR
    subgraph "Loading Methods"
        STD["Standard Loading<br/>transformers.AutoModelForCausalLM"]
        QUANT["Quantized Loading<br/>GPTQ/AWQ variants"]
        LOCAL["Local Loading<br/>GGUF with llama.cpp"]
    end
    
    subgraph "Configuration Options"
        DEVICE["device_map='auto'"]
        TORCH["torch_dtype=torch.float16"]
        TRUST["trust_remote_code=False<br/>(Qwen1.5+)"]
    end
    
    subgraph "Model Identifiers"
        Q25["Qwen/Qwen2.5-7B-Instruct"]
        Q15["Qwen/Qwen1.5-72B-Chat"]
        Q3C["qwen3-coder-plus"]
    end
    
    STD --> DEVICE
    STD --> TORCH
    STD --> TRUST
    QUANT --> DEVICE
    LOCAL --> GGUF["qwen1.5-7b-chat-q2_k.gguf"]
```

**Sources:** [content/blog/qwen1.5/index.md:658-666](), [content/resources/index.md:27-42]()

## API Access and Services

### Cloud API Architecture

```mermaid
graph TB
    subgraph "API Providers"
        DS["DashScope<br/>dashscope.aliyuncs.com"]
        DSINTL["DashScope International<br/>dashscope-intl.aliyuncs.com"]
        TOGETHER["Together AI<br/>api.together.ai"]
    end
    
    subgraph "API Protocols"
        OPENAI["OpenAI Compatible<br/>/v1/chat/completions"]
        NATIVE["Native SDK<br/>dashscope.Generation"]
        STREAM["Streaming Support<br/>Server-Sent Events"]
    end
    
    subgraph "Model Endpoints"
        Q3CODER["qwen3-coder-plus"]
        Q25MODELS["qwen2.5-* series"]
        Q15MODELS["qwen1.5-* series"]
    end
    
    DS --> OPENAI
    DSINTL --> OPENAI
    TOGETHER --> OPENAI
    
    DS --> NATIVE
    
    OPENAI --> Q3CODER
    OPENAI --> Q25MODELS
    NATIVE --> Q25MODELS
```

The primary API access methods include:

**DashScope (Alibaba Cloud):**
- Endpoint: `https://dashscope.aliyuncs.com/compatible-mode/v1`
- International: `https://dashscope-intl.aliyuncs.com/compatible-mode/v1`
- Authentication: API key via `DASHSCOPE_API_KEY`
- OpenAI-compatible chat completions endpoint

**Together AI:**
- Endpoint: `https://api.together.ai/`
- Global accessibility with OpenAI-compatible interface
- Supports Qwen1.5-72B-Chat and other variants

**Sources:** [content/blog/qwen1.5/index.md:53-56](), [content/blog/qwen3-coder/index.md:169-197]()

### Self-Hosted API Deployment

```mermaid
graph LR
    subgraph "Inference Frameworks"
        VLLM["vLLM<br/>>=0.3.0"]
        SGLANG["SGLang<br/>>=0.1.11"] 
        LLMCPP["llama.cpp<br/>GGUF Support"]
    end
    
    subgraph "API Servers"
        VLLMAPI["vllm.entrypoints.openai<br/>.api_server"]
        SGLAPI["sglang.launch_server"]
        LLAMAAPI["llama-server"]
    end
    
    subgraph "Client Interfaces"
        CURL["curl HTTP client"]
        OPENAISDK["OpenAI SDK"]
        REQUESTS["requests library"]
    end
    
    VLLM --> VLLMAPI
    SGLANG --> SGLAPI
    LLMCPP --> LLAMAAPI
    
    VLLMAPI --> CURL
    VLLMAPI --> OPENAISDK
    SGLAPI --> REQUESTS
```

**vLLM Deployment Example:**
```bash
python -m vllm.entrypoints.openai.api_server --model Qwen/Qwen1.5-7B-Chat
```

This creates an OpenAI-compatible server at `http://localhost:8000/v1/chat/completions`.

**Sources:** [content/blog/qwen1.5/index.md:707-723]()

## Local Deployment Solutions

### Lightweight Deployment Options

```mermaid
graph TB
    subgraph "Local Runtime Platforms"
        OLLAMA["Ollama<br/>ollama.ai"]
        LMSTUDIO["LM Studio<br/>lmstudio.ai"]
        LLAMAFILE["llamafile<br/>Mozilla Single Binary"]
    end
    
    subgraph "Model Formats"
        GGUFMODELS["GGUF Quantized<br/>q2_k, q4_0, q8_0"]
        SAFETENSORS["SafeTensors<br/>Hugging Face Native"]
    end
    
    subgraph "Usage Commands"
        OLLAMARUN["ollama run qwen"]
        LLAMACPP["./main -m model.gguf"]
        WEBUI["text-generation-webui"]
    end
    
    OLLAMA --> GGUFMODELS
    LMSTUDIO --> GGUFMODELS
    LLAMAFILE --> GGUFMODELS
    
    OLLAMA --> OLLAMARUN
    LLAMACPP --> GGUFMODELS
    WEBUI --> SAFETENSORS
```

**Ollama Integration:**
Models are available through simple commands:
```bash
ollama run qwen
```

**llama.cpp Integration:**
```bash
./main -m qwen1.5-7b-chat-q2_k.gguf -n 512 --color -i -cml -f prompts/chat-with-qwen.txt
```

**Sources:** [content/blog/qwen1.5/index.md:725-739]()

## Developer Tools and CLI Interfaces

### Qwen Code CLI Architecture

```mermaid
graph TB
    subgraph "Qwen Code Components"
        CLI["@qwen-code/qwen-code<br/>npm package"]
        PARSER["Enhanced Parser<br/>Qwen-specific"]
        TOOLS["Tool Support<br/>Function Calling"]
    end
    
    subgraph "Configuration"
        ENVFILE[".env Configuration"]
        APIKEY["OPENAI_API_KEY"]
        BASEURL["OPENAI_BASE_URL"] 
        MODEL["OPENAI_MODEL"]
    end
    
    subgraph "Backend Integration"
        DASHSCOPE["DashScope API<br/>qwen3-coder-plus"]
        OPENAICOMPAT["OpenAI Compatible<br/>Endpoint"]
    end
    
    CLI --> PARSER
    CLI --> TOOLS
    ENVFILE --> APIKEY
    ENVFILE --> BASEURL  
    ENVFILE --> MODEL
    
    CLI --> DASHSCOPE
    DASHSCOPE --> OPENAICOMPAT
```

**Installation and Configuration:**
```bash
npm i -g @qwen-code/qwen-code
export OPENAI_API_KEY="your_api_key_here"
export OPENAI_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
export OPENAI_MODEL="qwen3-coder-plus"
```

**Sources:** [content/blog/qwen3-coder/index.md:84-109]()

### IDE and Editor Integrations

```mermaid
graph LR
    subgraph "Editor Extensions"
        CLAUDECODE["Claude Code<br/>@anthropic-ai/claude-code"]
        CLINE["Cline<br/>VS Code Extension"]
        CUSTOM["Custom Extensions<br/>OpenAI SDK Compatible"]
    end
    
    subgraph "Routing Solutions"
        CCRROUTER["claude-code-router<br/>@musistudio/claude-code-router"]
        CCRCONFIG["claude-code-config<br/>@dashscope-js/claude-code-config"]
        PROXY["DashScope Proxy<br/>claude-code-proxy endpoint"]
    end
    
    subgraph "Configuration Files"
        ROUTERCONFIG["~/.claude-code-router/<br/>config.json"]
        PLUGINS["~/.claude-code-router/<br/>plugins/"]
        VSCODE["VS Code settings.json"]
    end
    
    CLAUDECODE --> CCRROUTER
    CLAUDECODE --> PROXY
    CLINE --> VSCODE
    
    CCRROUTER --> ROUTERCONFIG
    CCRROUTER --> PLUGINS
    CCRCONFIG --> ROUTERCONFIG
```

**Claude Code Integration:**
Two integration approaches are supported:

1. **Direct Proxy:** 
```bash
export ANTHROPIC_BASE_URL=https://dashscope.aliyuncs.com/api/v2/apps/claude-code-proxy
export ANTHROPIC_AUTH_TOKEN=your-dashscope-apikey
```

2. **Router Configuration:**
```bash
npm install -g @musistudio/claude-code-router @dashscope-js/claude-code-config
ccr-dashscope
ccr code
```

**Cline VS Code Configuration:**
- API Provider: "OpenAI Compatible"  
- Base URL: `https://dashscope.aliyuncs.com/compatible-mode/v1`
- Model: `qwen3-coder-plus`

**Sources:** [content/blog/qwen3-coder/index.md:111-156]()

## Training and Fine-tuning Integration

### Fine-tuning Framework Support

```mermaid
graph TB
    subgraph "Training Frameworks"
        LLAMAFACTORY["LLaMA-Factory<br/>hiyouga/LLaMA-Factory"]
        AXOLOTL["Axolotl<br/>OpenAccess-AI-Collective/axolotl"]
        HFTRAINER["Hugging Face Trainer<br/>transformers.Trainer"]
        PEFT["PEFT Integration<br/>Parameter Efficient Fine-tuning"]
    end
    
    subgraph "Training Types"
        SFT["Supervised Fine-tuning<br/>Instruction Following"]
        DPO["Direct Preference Optimization<br/>Human Alignment"] 
        PPO["Proximal Policy Optimization<br/>RLHF Pipeline"]
        LORA["LoRA Adaptation<br/>Low-Rank Adaptation"]
    end
    
    subgraph "Model Support"
        Q15SUPPORT["Qwen1.5 Native Support"]
        Q25SUPPORT["Qwen2.5 Integration"]
        AUTODETECT["Auto Model Detection"]
    end
    
    LLAMAFACTORY --> SFT
    LLAMAFACTORY --> DPO
    AXOLOTL --> SFT
    AXOLOTL --> PPO
    HFTRAINER --> LORA
    PEFT --> LORA
    
    LLAMAFACTORY --> Q15SUPPORT
    AXOLOTL --> Q15SUPPORT
    HFTRAINER --> AUTODETECT
```

The Qwen models integrate with established fine-tuning frameworks:

- **LLaMA-Factory:** Native Qwen1.5 support with GUI and CLI interfaces
- **Axolotl:** Configuration-driven training with YAML configs
- **Hugging Face Trainer:** Direct integration via `transformers` library
- **PEFT:** Parameter-efficient fine-tuning with LoRA and other methods

**Sources:** [content/blog/qwen1.5/index.md:741-742]()

## Application Integration Patterns

### RAG and Agent Frameworks

```mermaid
graph TB
    subgraph "Application Frameworks"
        LLAMAINDEX["LlamaIndex<br/>llamaindex.ai"]
        LANGCHAIN["LangChain<br/>langchain.com"]
        CREWAI["CrewAI<br/>crewai.io"]
    end
    
    subgraph "Integration Methods"
        OPENAIAPI["OpenAI-Compatible API<br/>Drop-in Replacement"]
        LOCALMODEL["Local Model Loading<br/>transformers Integration"]
        CUSTOMWRAPPER["Custom Wrapper<br/>Model-specific Logic"]
    end
    
    subgraph "Use Cases"
        RAG["Retrieval Augmented Generation<br/>Knowledge Integration"]
        AGENTS["Multi-Agent Systems<br/>Tool Integration"]
        CHAT["Conversational AI<br/>Memory Management"]
    end
    
    LLAMAINDEX --> OPENAIAPI
    LANGCHAIN --> OPENAIAPI
    CREWAI --> OPENAIAPI
    
    LLAMAINDEX --> LOCALMODEL
    LANGCHAIN --> LOCALMODEL
    
    OPENAIAPI --> RAG
    OPENAIAPI --> AGENTS
    LOCALMODEL --> CHAT
```

### Model Integration Code Patterns

The standard integration pattern uses the `transformers` library with chat templates:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen2.5-7B-Instruct", 
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct")

messages = [{"role": "user", "content": "Your prompt here"}]
text = tokenizer.apply_chat_template(
    messages, 
    tokenize=False, 
    add_generation_prompt=True
)
```

For quantized models, the loading pattern remains identical:
```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen1.5-14B-Chat-AWQ",
    device_map="auto"  # No trust_remote_code needed for Qwen1.5+
)
```

**Sources:** [content/blog/qwen1.5/index.md:670-701](), [content/resources/index.md:27-42](), [content/blog/qwen1.5/index.md:743-744]()

---

# Page: Platform Distribution and APIs

# Platform Distribution and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/about/index.md](content/about/index.md)
- [content/blog/qwen1.5/index.md](content/blog/qwen1.5/index.md)
- [content/blog/qwen1.5/index.zh.md](content/blog/qwen1.5/index.zh.md)
- [content/blog/qwen2.5-max/index.md](content/blog/qwen2.5-max/index.md)
- [content/blog/qwen2.5-max/index.zh.md](content/blog/qwen2.5-max/index.zh.md)
- [content/resources/index.md](content/resources/index.md)
- [static/favicon.png](static/favicon.png)
- [static/favicon/android-chrome-192x192.png](static/favicon/android-chrome-192x192.png)
- [static/favicon/android-chrome-512x512.png](static/favicon/android-chrome-512x512.png)
- [static/favicon/apple-touch-icon.png](static/favicon/apple-touch-icon.png)
- [static/favicon/favicon-16x16.png](static/favicon/favicon-16x16.png)
- [static/favicon/favicon-32x32.png](static/favicon/favicon-32x32.png)
- [static/favicon/favicon.ico](static/favicon/favicon.ico)

</details>



This document covers the distribution channels and API access methods for Qwen models across different platforms and services. It details how models are made available through various hosting platforms, API endpoints, and integration frameworks, along with the technical implementation patterns for accessing these resources.

For information about developer tools and command-line interfaces, see [Developer Tools and CLI](#5.2). For details about model deployment and optimization techniques, see [Training and Optimization](#4.2).

## Distribution Platform Architecture

The Qwen model ecosystem employs a multi-platform distribution strategy that ensures global accessibility while supporting both open-source and commercial use cases.

### Platform Distribution Overview

```mermaid
graph TB
    subgraph "Source Repositories"
        GH["GitHub<br/>QwenLM/Qwen"]
        GH15["GitHub<br/>QwenLM/Qwen1.5"]
    end
    
    subgraph "Model Hosting Platforms"
        HF["Hugging Face<br/>Qwen Organization"]
        MS["ModelScope<br/>qwen Organization"]
        KG["Kaggle<br/>qwen-lm Models"]
    end
    
    subgraph "Local Deployment Platforms"
        OL["Ollama<br/>qwen Models"]
        LMS["LMStudio<br/>Compatible Models"]
        LC["llama.cpp<br/>GGUF Models"]
    end
    
    subgraph "Commercial API Services"
        DS["DashScope<br/>Alibaba Cloud"]
        TG["together.ai<br/>Global API"]
    end
    
    GH --> HF
    GH15 --> HF
    HF --> MS
    HF --> KG
    HF --> OL
    HF --> LMS
    HF --> LC
    DS --> HF
    TG --> HF
```

**Sources:** [content/blog/qwen1.5/index.md:40-43](), [content/about/index.md:19-34](), [content/resources/index.md:18-21]()

### Platform-Specific Model Variants

Different platforms host various model formats optimized for their respective use cases:

| Platform | Model Formats | Integration Method | Access Pattern |
|----------|---------------|-------------------|----------------|
| Hugging Face | Base, Chat, Quantized (GPTQ, AWQ) | `transformers` library | Direct model loading |
| ModelScope | Base, Chat, Quantized | ModelScope SDK | China-optimized access |
| Ollama | GGUF quantized | `ollama run` command | Local deployment |
| LMStudio | GGUF quantized | GUI interface | Local deployment |
| DashScope | Chat models | OpenAI-compatible API | Cloud API calls |
| together.ai | Base, Chat | OpenAI-compatible API | Global API access |

**Sources:** [content/blog/qwen1.5/index.md:51-56](), [content/blog/qwen1.5/index.zh.md:54-56]()

## API Services and Endpoints

### DashScope API Integration

DashScope provides the primary commercial API access for Qwen models through Alibaba Cloud's infrastructure:

```mermaid
graph LR
    subgraph "Client Applications"
        PY["Python Client"]
        JS["JavaScript Client"]
        CURL["cURL Requests"]
    end
    
    subgraph "DashScope API Gateway"
        INTL["dashscope-intl.aliyuncs.com"]
        CN["dashscope.aliyuncs.com"]
    end
    
    subgraph "API Endpoints"
        COMPAT["/compatible-mode/v1"]
        CHAT["/chat/completions"]
    end
    
    subgraph "Model Services"
        MAX["qwen-max-2025-01-25"]
        SERIES["Qwen2.5 Series"]
    end
    
    PY --> INTL
    JS --> INTL
    CURL --> CN
    INTL --> COMPAT
    CN --> COMPAT
    COMPAT --> CHAT
    CHAT --> MAX
    CHAT --> SERIES
```

The API implements OpenAI-compatible endpoints as shown in the Qwen2.5-Max usage example:

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-max-2025-01-25",
    messages=[
      {'role': 'system', 'content': 'You are a helpful assistant.'},
      {'role': 'user', 'content': 'Which number is larger, 9.11 or 9.8?'}
    ]
)
```

**Sources:** [content/blog/qwen2.5-max/index.md:82-100](), [content/blog/qwen2.5-max/index.zh.md:85-103]()

### Third-Party API Services

Together.ai provides global API access as an alternative to DashScope:

```mermaid
graph TB
    subgraph "together.ai Infrastructure"
        API["api.together.ai"]
        PG["Playground Interface"]
        EP["API Endpoints"]
    end
    
    subgraph "Qwen Models"
        Q172["Qwen1.5-72B-Chat"]
        QSERIES["Other Qwen Models"]
    end
    
    subgraph "Access Methods"
        WEB["Web Playground"]
        SDK["Python SDK"]
        REST["REST API"]
    end
    
    WEB --> PG
    SDK --> API
    REST --> API
    API --> EP
    EP --> Q172
    EP --> QSERIES
```

**Sources:** [content/blog/qwen1.5/index.md:53](), [content/blog/qwen1.5/index.zh.md:56]()

## Integration Framework Support

### Deployment Framework Architecture

```mermaid
graph TB
    subgraph "High-Performance Inference"
        VLLM["vLLM<br/>>=0.3.0"]
        SGL["SGLang<br/>>=0.1.11"]
    end
    
    subgraph "Quantization Frameworks"
        AGPTQ["AutoGPTQ<br/>GPTQ Models"]
        AAWQ["AutoAWQ<br/>AWQ Models"]
    end
    
    subgraph "Fine-tuning Frameworks"
        LF["LLaMA-Factory<br/>SFT/RLHF"]
        AX["Axolotl<br/>Training Pipeline"]
    end
    
    subgraph "Local Inference"
        LLC["llama.cpp<br/>GGUF Support"]
        OLL["Ollama<br/>Local Deployment"]
        TGUI["Text Generation WebUI<br/>Web Interface"]
    end
    
    subgraph "Qwen Model Support"
        Q15["Qwen1.5 Series"]
        Q25["Qwen2.5 Series"]
        QMAX["Qwen2.5-Max"]
    end
    
    VLLM --> Q15
    SGL --> Q15
    AGPTQ --> Q15
    AAWQ --> Q15
    LF --> Q15
    AX --> Q15
    LLC --> Q15
    OLL --> Q15
    TGUI --> Q15
    
    VLLM --> Q25
    SGL --> Q25
    LLC --> Q25
    OLL --> Q25
```

**Sources:** [content/blog/qwen1.5/index.md:53](), [content/blog/qwen1.5/index.zh.md:56](), [content/blog/qwen1.5/index.md:707-741]()

### Transformers Integration

The integration with Hugging Face Transformers represents a significant shift from custom code to native support:

```python
# Previous approach (pre-Qwen1.5)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat", 
    device_map="auto", 
    trust_remote_code=True
)

# Current approach (Qwen1.5+)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen1.5-7B-Chat", 
    device_map="auto"
)
```

**Sources:** [content/blog/qwen1.5/index.md:658-666](), [content/blog/qwen1.5/index.zh.md:660-666]()

## Platform-Specific Access Patterns

### Local Deployment Patterns

Different local deployment frameworks follow distinct patterns:

#### Ollama Integration
```bash
ollama run qwen
```

#### llama.cpp with GGUF Models
```bash
./main -m qwen1.5-7b-chat-q2_k.gguf -n 512 --color -i -cml -f prompts/chat-with-qwen.txt
```

#### vLLM OpenAI-Compatible Server
```bash
python -m vllm.entrypoints.openai.api_server --model Qwen/Qwen1.5-7B-Chat
```

```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
    "model": "Qwen/Qwen1.5-7B-Chat",
    "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Tell me something about large language models."}
    ]
    }'
```

**Sources:** [content/blog/qwen1.5/index.md:725-737](), [content/blog/qwen1.5/index.zh.md:728-723]()

### Chat Template Implementation

Modern Qwen models use the `tokenizer.apply_chat_template()` method instead of custom chat methods:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen1.5-14B-Chat-AWQ",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen1.5-14B-Chat-AWQ")

prompt = "Give me a short introduction to large language model."
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": prompt}
]

text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
model_inputs = tokenizer([text], return_tensors="pt").to(device)

generated_ids = model.generate(
    model_inputs.input_ids,
    max_new_tokens=512
)
```

**Sources:** [content/blog/qwen1.5/index.md:671-701](), [content/resources/index.md:27-42]()

## Model Quantization and Optimization

### Quantization Format Support

Different platforms support various quantization formats optimized for their deployment scenarios:

```mermaid
graph LR
    subgraph "Quantization Methods"
        GPTQ["GPTQ<br/>Int4/Int8"]
        AWQ["AWQ<br/>Int4"]
        GGUF["GGUF<br/>Various Precisions"]
    end
    
    subgraph "Target Platforms"
        HF_GPU["Hugging Face<br/>GPU Deployment"]
        LOCAL["Local Inference<br/>CPU/GPU"]
        MOBILE["Mobile/Edge<br/>Resource Constrained"]
    end
    
    subgraph "Framework Support"
        AGPTQ_LIB["AutoGPTQ Library"]
        AAWQ_LIB["AutoAWQ Library"]
        LLAMA_CPP["llama.cpp"]
    end
    
    GPTQ --> HF_GPU
    AWQ --> HF_GPU
    GGUF --> LOCAL
    GGUF --> MOBILE
    
    GPTQ --> AGPTQ_LIB
    AWQ --> AAWQ_LIB
    GGUF --> LLAMA_CPP
```

**Sources:** [content/blog/qwen1.5/index.md:51](), [content/blog/qwen1.5/index.zh.md:54]()

### Framework Compatibility Matrix

| Framework | GPTQ Support | AWQ Support | GGUF Support | Native Transformers |
|-----------|--------------|-------------|--------------|-------------------|
| vLLM | ✓ | ✓ | ✗ | ✓ |
| SGLang | ✓ | ✓ | ✗ | ✓ |
| llama.cpp | ✗ | ✗ | ✓ | ✗ |
| Ollama | ✗ | ✗ | ✓ | ✗ |
| AutoGPTQ | ✓ | ✗ | ✗ | ✓ |
| AutoAWQ | ✗ | ✓ | ✗ | ✓ |

**Sources:** [content/blog/qwen1.5/index.md:705-706](), [content/blog/qwen1.5/index.zh.md:705-706]()

---

# Page: Developer Tools and CLI

# Developer Tools and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qwen3-coder/cases/demo1.json](content/blog/qwen3-coder/cases/demo1.json)
- [content/blog/qwen3-coder/cases/demo2.json](content/blog/qwen3-coder/cases/demo2.json)
- [content/blog/qwen3-coder/cases/demo3.json](content/blog/qwen3-coder/cases/demo3.json)
- [content/blog/qwen3-coder/cases/demo4.json](content/blog/qwen3-coder/cases/demo4.json)
- [content/blog/qwen3-coder/cases/demo5.json](content/blog/qwen3-coder/cases/demo5.json)
- [content/blog/qwen3-coder/cases/demo6.json](content/blog/qwen3-coder/cases/demo6.json)
- [content/blog/qwen3-coder/cases/demo7.json](content/blog/qwen3-coder/cases/demo7.json)
- [content/blog/qwen3-coder/index.md](content/blog/qwen3-coder/index.md)
- [content/blog/qwen3-coder/index.zh.md](content/blog/qwen3-coder/index.zh.md)
- [content/blog/qwq-max-preview/cases/agent.json](content/blog/qwq-max-preview/cases/agent.json)
- [content/blog/qwq-max-preview/cases/agent_zh.json](content/blog/qwq-max-preview/cases/agent_zh.json)
- [content/blog/qwq-max-preview/cases/coder.json](content/blog/qwq-max-preview/cases/coder.json)
- [content/blog/qwq-max-preview/cases/creative_writing.json](content/blog/qwq-max-preview/cases/creative_writing.json)
- [content/blog/qwq-max-preview/cases/game.json](content/blog/qwq-max-preview/cases/game.json)
- [content/blog/qwq-max-preview/cases/game2.json](content/blog/qwq-max-preview/cases/game2.json)
- [content/blog/qwq-max-preview/cases/math.json](content/blog/qwq-max-preview/cases/math.json)
- [content/blog/qwq-max-preview/cases/search.json](content/blog/qwq-max-preview/cases/search.json)

</details>



This document covers the command-line interfaces, developer tools, and IDE integrations available for working with Qwen models, particularly focused on code generation and agentic development workflows. The tools enable developers to integrate Qwen's capabilities directly into their coding environments and development workflows.

For information about platform distribution and API access, see [Platform Distribution and APIs](#5.1). For details about code generation model capabilities, see [Code Generation Models](#3.3).

## Developer Tools Ecosystem

The Qwen developer tools ecosystem provides multiple pathways for integrating Qwen models into development workflows, ranging from dedicated CLI tools to IDE extensions and third-party integrations.

```mermaid
graph TB
    subgraph "CLI Tools"
        QwenCode["qwen-code<br/>@qwen-code/qwen-code"]
        ClaudeCode["claude-code<br/>@anthropic-ai/claude-code"]
        Router["claude-code-router<br/>@musistudio/claude-code-router"]
    end
    
    subgraph "IDE Extensions"
        Cline["Cline<br/>VS Code Extension"]
        VSCode["VS Code<br/>Direct Integration"]
    end
    
    subgraph "API Endpoints"
        DashScope["DashScope API<br/>dashscope.aliyuncs.com"]
        DashScopeIntl["DashScope International<br/>dashscope-intl.aliyuncs.com"]
        ProxyAPI["Claude Code Proxy<br/>/api/v2/apps/claude-code-proxy"]
    end
    
    subgraph "Configuration"
        EnvVars["Environment Variables<br/>OPENAI_API_KEY, OPENAI_BASE_URL"]
        ConfigFiles["Config Files<br/>~/.claude-code-router/config.json"]
        NPMPackages["NPM Dependencies<br/>@dashscope-js/claude-code-config"]
    end
    
    QwenCode --> DashScope
    QwenCode --> DashScopeIntl
    ClaudeCode --> ProxyAPI
    ClaudeCode --> Router
    Router --> DashScope
    Cline --> DashScopeIntl
    
    QwenCode --> EnvVars
    ClaudeCode --> EnvVars
    Router --> ConfigFiles
    Router --> NPMPackages
    
    style QwenCode fill:#f9f9f9
    style ClaudeCode fill:#f9f9f9
    style Cline fill:#f9f9f9
```

Sources: [content/blog/qwen3-coder/index.md:84-143](), [content/blog/qwen3-coder/index.zh.md:85-144]()

## Qwen Code CLI

Qwen Code is a command-line interface tool specifically designed for agentic coding with Qwen models. It is forked from Gemini CLI and enhanced with custom parsers and tool support optimized for Qwen3-Coder series models.

### Installation and Setup

The tool requires Node.js 20+ and can be installed globally via npm:

```bash
npm i -g @qwen-code/qwen-code
```

Alternative installation from source:
```bash
git clone https://github.com/QwenLM/qwen-code.git
cd qwen-code && npm install && npm install -g
```

### Configuration

Qwen Code uses OpenAI SDK compatibility for API calls. Configuration is managed through environment variables:

```bash
export OPENAI_API_KEY="your_api_key_here"
export OPENAI_BASE_URL="https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
export OPENAI_MODEL="qwen3-coder-plus"
```

For users in mainland China, the base URL should be:
```bash
export OPENAI_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
```

### Usage

Once configured, the tool can be invoked simply:
```bash
qwen
```

Sources: [content/blog/qwen3-coder/index.md:84-109](), [content/blog/qwen3-coder/index.zh.md:85-109]()

## IDE and Editor Integrations

### Claude Code Integration

Claude Code integration provides two distinct approaches for using Qwen models through the Claude Code interface.

```mermaid
graph LR
    subgraph "Integration Methods"
        ProxyMethod["Proxy API Method<br/>Direct Endpoint"]
        RouterMethod["Router Method<br/>Configuration-based"]
    end
    
    subgraph "Proxy Method Components"
        ProxyAPI["claude-code-proxy<br/>/api/v2/apps/claude-code-proxy"]
        AuthToken["ANTHROPIC_AUTH_TOKEN<br/>dashscope-apikey"]
    end
    
    subgraph "Router Method Components"
        CCR["claude-code-router<br/>@musistudio/claude-code-router"]
        CCConfig["claude-code-config<br/>@dashscope-js/claude-code-config"]
        ConfigJSON["config.json<br/>~/.claude-code-router/"]
    end
    
    subgraph "Target Models"
        Qwen3Coder["qwen3-coder-plus<br/>Qwen3-Coder-480B-A35B-Instruct"]
    end
    
    ProxyMethod --> ProxyAPI
    ProxyMethod --> AuthToken
    RouterMethod --> CCR
    RouterMethod --> CCConfig
    RouterMethod --> ConfigJSON
    
    ProxyAPI --> Qwen3Coder
    CCR --> Qwen3Coder
    
    style ProxyMethod fill:#f0f8ff
    style RouterMethod fill:#fff0f0
```

#### Method 1: Proxy API

The proxy method uses a direct endpoint mapping:

```bash
export ANTHROPIC_BASE_URL=https://dashscope-intl.aliyuncs.com/api/v2/apps/claude-code-proxy
export ANTHROPIC_AUTH_TOKEN=your-dashscope-apikey
```

#### Method 2: Router Configuration

The router method provides more flexibility through configuration:

```bash
npm install -g @musistudio/claude-code-router
npm install -g @dashscope-js/claude-code-config
```

Configuration generation:
```bash
ccr-dashscope
```

Launch via router:
```bash
ccr code
```

### Cline VS Code Extension

Cline integration requires configuration through the VS Code extension settings:

1. **API Provider**: Select "OpenAI Compatible"
2. **API Key**: DashScope API key
3. **Base URL**: `https://dashscope-intl.aliyuncs.com/compatible-mode/v1`
4. **Model**: `qwen3-coder-plus`

Sources: [content/blog/qwen3-coder/index.md:112-154](), [content/blog/qwen3-coder/index.zh.md:112-156]()

## API Integration Patterns

### Authentication Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer Tool"
    participant DashScope as "DashScope API"
    participant Model as "Qwen3-Coder"
    
    Dev->>DashScope: POST /compatible-mode/v1/chat/completions
    Note over Dev,DashScope: Headers: Authorization: Bearer {API_KEY}
    DashScope->>Model: Route to qwen3-coder-plus
    Model->>DashScope: Generate response
    DashScope->>Dev: Return completion
    
    Note over Dev,Model: OpenAI Compatible Interface
```

### Environment Configuration Matrix

| Tool | API Key Variable | Base URL Variable | Model Variable |
|------|------------------|-------------------|----------------|
| Qwen Code | `OPENAI_API_KEY` | `OPENAI_BASE_URL` | `OPENAI_MODEL` |
| Claude Code (Proxy) | `ANTHROPIC_AUTH_TOKEN` | `ANTHROPIC_BASE_URL` | N/A |
| Cline | Manual Configuration | Manual Configuration | Manual Configuration |

### Regional Endpoints

| Region | Endpoint |
|--------|----------|
| International | `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` |
| Mainland China | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| Proxy (International) | `https://dashscope-intl.aliyuncs.com/api/v2/apps/claude-code-proxy` |
| Proxy (China) | `https://dashscope.aliyuncs.com/api/v2/apps/claude-code-proxy` |

Sources: [content/blog/qwen3-coder/index.md:102-150](), [content/blog/qwen3-coder/index.zh.md:102-152]()

## Example API Usage

Direct API integration example using the OpenAI compatible interface:

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen3-coder-plus",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Help me create a web page for an online bookstore."}
    ],
)

print(completion.choices[0].message.content.strip())
```

Sources: [content/blog/qwen3-coder/index.md:171-196]()

## Configuration Management

### Environment Variables

Core environment variables for tool configuration:

- `OPENAI_API_KEY` / `DASHSCOPE_API_KEY`: Authentication token
- `OPENAI_BASE_URL`: API endpoint URL
- `OPENAI_MODEL`: Target model identifier
- `ANTHROPIC_BASE_URL`: Claude Code proxy endpoint
- `ANTHROPIC_AUTH_TOKEN`: Claude Code authentication

### Configuration Files

Router-based tools use JSON configuration files:

- `~/.claude-code-router/config.json`: Router configuration
- `~/.claude-code-router/plugins/`: Plugin directory
- `.envfile`: Local environment variable storage

Sources: [content/blog/qwen3-coder/index.md:102-108](), [content/blog/qwen3-coder/index.zh.md:134-138]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/js/custom.js](assets/js/custom.js)
- [config.yml](config.yml)
- [content/_index.md](content/_index.md)
- [layouts/shortcodes/example.html](layouts/shortcodes/example.html)
- [themes/PaperMod/assets/css/common/404.css](themes/PaperMod/assets/css/common/404.css)
- [themes/PaperMod/assets/css/common/header.css](themes/PaperMod/assets/css/common/header.css)
- [themes/PaperMod/assets/css/common/post-single.css](themes/PaperMod/assets/css/common/post-single.css)
- [themes/PaperMod/layouts/404.html](themes/PaperMod/layouts/404.html)
- [themes/PaperMod/layouts/partials/footer.html](themes/PaperMod/layouts/partials/footer.html)
- [themes/PaperMod/layouts/partials/head.html](themes/PaperMod/layouts/partials/head.html)
- [themes/PaperMod/layouts/partials/hero.html](themes/PaperMod/layouts/partials/hero.html)

</details>



This document covers the technical architecture and implementation of the Hugo-based documentation website that serves as the primary information hub for the Qwen model family. The system combines static site generation with interactive components to provide comprehensive model documentation, examples, and resources.

For information about the actual content structure and model documentation, see [Core Model Families](#2) and [Specialized Model Variants](#3).

## Site Architecture Overview

The documentation system is built on Hugo static site generator with the PaperMod theme as its foundation, enhanced with custom styling and interactive components.

### Core Technology Stack

```mermaid
graph TB
    subgraph "Content Sources"
        ContentMD["content/*.md files"]
        ConfigYML["config.yml"]
        ExampleJSON["JSON Example Data"]
    end
    
    subgraph "Hugo Processing"
        HugoEngine["Hugo Static Site Generator"]
        PaperModTheme["PaperMod Theme"]
        CustomShortcodes["Custom Shortcodes"]
    end
    
    subgraph "Asset Pipeline"
        CustomCSS["Custom CSS Extensions"]
        CustomJS["Interactive JavaScript"]
        StaticAssets["Images and Resources"]
    end
    
    subgraph "Output"
        StaticSite["Generated Static Site"]
        GitHubPages["GitHub Pages Deployment"]
    end
    
    ContentMD --> HugoEngine
    ConfigYML --> HugoEngine
    ExampleJSON --> CustomShortcodes
    
    HugoEngine --> PaperModTheme
    CustomShortcodes --> HugoEngine
    
    CustomCSS --> HugoEngine
    CustomJS --> HugoEngine
    StaticAssets --> HugoEngine
    
    HugoEngine --> StaticSite
    StaticSite --> GitHubPages
```

Sources: [config.yml:1-207](), [layouts/shortcodes/example.html:1-44](), [assets/js/custom.js:1-46]()

## Configuration System

The site configuration is centralized in the Hugo configuration file, which defines site metadata, navigation structure, and theme parameters.

### Site Configuration Structure

| Configuration Category | Purpose | Key Parameters |
|------------------------|---------|----------------|
| Site Metadata | Basic site information | `baseURL`, `title`, `description` |
| Multilingual Support | Language-specific settings | `defaultContentLanguage`, `languages` |
| Navigation | Menu structure and links | `menu.main` |
| Theme Parameters | PaperMod customization | `params.*` |
| Build Settings | Hugo build configuration | `minify`, `markup`, `outputs` |

The configuration enables bilingual support with English as the primary language and simplified Chinese as secondary:

```yaml
languages:
  en:
    languageName: English
    weight: 1
  zh:
    languageName: 简体中文
    weight: 2
```

Sources: [config.yml:16-28]()

### Navigation Menu Configuration

The main navigation is defined in the configuration file with weighted menu items:

```yaml
menu:
  main:
    - identifier: blog
      name: Blog
      url: /blog/
      weight: 20
    - identifier: publication
      name: Publication
      url: /publication
      weight: 30
```

Sources: [config.yml:153-186]()

## Theme System and Customization

The documentation system extends the PaperMod theme with custom styling and layout modifications to create a unique visual identity for the Qwen project.

### Theme Extension Architecture

```mermaid
graph TB
    subgraph "Base Theme"
        PaperModCore["PaperMod Core Theme"]
        PaperModLayouts["PaperMod Layouts"]
        PaperModCSS["PaperMod Base CSS"]
    end
    
    subgraph "Custom Extensions"
        CustomLayouts["Custom Layout Overrides"]
        PostSingleCSS["themes/PaperMod/assets/css/common/post-single.css"]
        HeaderCSS["themes/PaperMod/assets/css/common/header.css"]
        NotFoundCSS["themes/PaperMod/assets/css/common/404.css"]
    end
    
    subgraph "Interactive Components"
        ExampleShortcode["layouts/shortcodes/example.html"]
        CustomJS["assets/js/custom.js"]
        HeroPartial["themes/PaperMod/layouts/partials/hero.html"]
    end
    
    PaperModCore --> CustomLayouts
    PaperModCSS --> PostSingleCSS
    PaperModCSS --> HeaderCSS
    PaperModCSS --> NotFoundCSS
    
    CustomLayouts --> ExampleShortcode
    ExampleShortcode --> CustomJS
    PaperModLayouts --> HeroPartial
```

Sources: [themes/PaperMod/assets/css/common/post-single.css:1-598](), [themes/PaperMod/assets/css/common/header.css:1-304](), [themes/PaperMod/layouts/partials/hero.html:1-90]()

### Post Content Styling

The post styling system provides extensive customization for content presentation, including special handling for wide content, code blocks, and interactive elements.

Key styling features include:
- **Wide Content Support**: Special `.wide` class for full-width content sections
- **Example Containers**: Custom styling for interactive example galleries
- **Button Components**: Styled action buttons with external link indicators
- **Typography Hierarchy**: Custom font families and sizing for headers

```css
.post-content .wide {
    position: relative;
    max-width: var(--wide-width);
    width: 93.3333333333vw;
    margin-left: calc(50% - 46.6666666667vw);
}
```

Sources: [themes/PaperMod/assets/css/common/post-single.css:41-52]()

### Hero Section Customization

The hero section provides dynamic background support and responsive design for landing pages:

```mermaid
graph LR
    subgraph "Hero Components"
        HeroContainer["hero-container"]
        HeroBackground["hero-background"]
        HeroContent["hero-content"]
    end
    
    subgraph "Background Options"
        GradientBG["Gradient Background"]
        ImageBG["Background Image"]
        BlurEffect["Backdrop Blur"]
    end
    
    subgraph "Content Types"
        HomeContent["Home Page Title/Description"]
        PageContent["Single Page Headers"]
        SectionContent["Section/Taxonomy Headers"]
    end
    
    HeroContainer --> HeroBackground
    HeroContainer --> HeroContent
    
    HeroBackground --> GradientBG
    HeroBackground --> ImageBG
    HeroBackground --> BlurEffect
    
    HeroContent --> HomeContent
    HeroContent --> PageContent
    HeroContent --> SectionContent
```

Sources: [themes/PaperMod/layouts/partials/hero.html:1-90](), [content/_index.md:1-19]()

## Interactive Components System

The documentation system includes custom interactive components for enhanced user experience, particularly for showcasing model examples and capabilities.

### Example Gallery Component

The example shortcode system enables dynamic content presentation with navigation controls:

```html
{{< example data="example-data.json" next="true" scroll="true" >}}
```

The shortcode processes JSON data files to create interactive example galleries with the following features:

| Parameter | Purpose | Behavior |
|-----------|---------|----------|
| `data` | JSON data file path | Loads example content from page resources |
| `next` | Navigation controls | Adds next/previous buttons for multi-example sets |
| `scroll` | Scrollable content | Enables vertical scrolling for long examples |
| `hide` | Initial visibility | Controls whether examples are initially hidden |

Sources: [layouts/shortcodes/example.html:1-44]()

### Interactive JavaScript Features

The custom JavaScript system provides enhanced navigation and example gallery functionality:

```mermaid
graph TB
    subgraph "Navigation Effects"
        ScrollDetection["Scroll Detection"]
        NavbarStyling["Dynamic Navbar Styling"]
        ShadowEffect["Shadow Application"]
    end
    
    subgraph "Example Gallery System"
        ExampleDetection["Example Container Detection"]
        NavigationSetup["Next/Previous Button Setup"]
        ContentSwitching["Dynamic Content Switching"]
    end
    
    subgraph "User Interactions"
        ScrollEvents["document.addEventListener('scroll')"]
        ClickEvents["button.addEventListener('click')"]
        DOMReady["DOMContentLoaded events"]
    end
    
    ScrollEvents --> ScrollDetection
    ScrollDetection --> NavbarStyling
    NavbarStyling --> ShadowEffect
    
    DOMReady --> ExampleDetection
    ExampleDetection --> NavigationSetup
    ClickEvents --> ContentSwitching
```

Sources: [assets/js/custom.js:1-46]()

The gallery system automatically detects multiple example containers and sets up navigation:

```javascript
const examples = document.querySelectorAll(".example-container");
examples.forEach((example) => {
    const elements = example.querySelectorAll(".example-content");
    // Setup navigation for multi-example sets
});
```

Sources: [assets/js/custom.js:20-30]()

## Content Processing Pipeline

The system processes various content types through Hugo's pipeline, with special handling for multilingual content and interactive examples.

### Content Type Processing

```mermaid
graph LR
    subgraph "Content Sources"
        MarkdownPages["Markdown Content Pages"]
        JSONExamples["JSON Example Data"]
        StaticResources["Static Assets"]
    end
    
    subgraph "Hugo Processing"
        FrontmatterParsing["Frontmatter Parsing"]
        MarkdownRendering["Markdown Rendering"]
        ShortcodeProcessing["Shortcode Processing"]
        AssetPipeline["Asset Pipeline"]
    end
    
    subgraph "Output Generation"
        HTMLPages["Generated HTML Pages"]
        ProcessedAssets["Processed Assets"]
        JSONIndex["Search Index"]
    end
    
    MarkdownPages --> FrontmatterParsing
    MarkdownPages --> MarkdownRendering
    JSONExamples --> ShortcodeProcessing
    StaticResources --> AssetPipeline
    
    FrontmatterParsing --> HTMLPages
    MarkdownRendering --> HTMLPages
    ShortcodeProcessing --> HTMLPages
    AssetPipeline --> ProcessedAssets
    
    HTMLPages --> JSONIndex
```

Sources: [config.yml:189-207](), [themes/PaperMod/layouts/partials/head.html:1-172]()

### Asset Pipeline Configuration

The Hugo asset pipeline is configured to optimize CSS and JavaScript delivery:

```yaml
minify:
  disableXML: true
  minifyOutput: true

assets:
  disable_hljs: true
  disable_fingerprinting: false
  disable_scroll_bar_style: false
```

Sources: [config.yml:30-76]()

## Deployment Architecture

The system uses GitHub Actions for continuous deployment to GitHub Pages, with automatic building and publishing when content changes are pushed to the repository.

### Build and Deployment Flow

```mermaid
graph TB
    subgraph "Source Control"
        GitHubRepo["GitHub Repository"]
        ContentChanges["Content Updates"]
        ConfigChanges["Configuration Changes"]
    end
    
    subgraph "CI/CD Pipeline"
        GitHubActions["GitHub Actions Workflow"]
        HugoBuild["Hugo Site Build"]
        AssetProcessing["Asset Optimization"]
    end
    
    subgraph "Hosting"
        GitHubPages["GitHub Pages"]
        CDNDelivery["Content Delivery"]
        DomainServing["qwenlm.github.io"]
    end
    
    ContentChanges --> GitHubActions
    ConfigChanges --> GitHubActions
    
    GitHubActions --> HugoBuild
    HugoBuild --> AssetProcessing
    
    AssetProcessing --> GitHubPages
    GitHubPages --> CDNDelivery
    CDNDelivery --> DomainServing
```

Sources: [config.yml:1](), [themes/PaperMod/layouts/partials/footer.html:1-151]()

The site configuration specifies the base URL and production settings:

```yaml
baseURL: "https://qwenlm.github.io/"
env: production
googleAnalytics: G-NMEMBZ8R90
```

Sources: [config.yml:1](), [config.yml:35](), [config.yml:14]()

---

# Page: Site Configuration and Structure

# Site Configuration and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gh-pages.yml](.github/workflows/gh-pages.yml)
- [config.yml](config.yml)
- [themes/PaperMod/assets/css/common/404.css](themes/PaperMod/assets/css/common/404.css)
- [themes/PaperMod/layouts/404.html](themes/PaperMod/layouts/404.html)
- [themes/PaperMod/layouts/partials/head.html](themes/PaperMod/layouts/partials/head.html)

</details>



This document covers the Hugo-based static site generator configuration, content organization, and automated deployment pipeline for the Qwen documentation website. It details the site build process, theme integration, and structural components that enable the documentation system to function as both a showcase and technical reference.

For information about theme customization and user interface components, see [Theme and User Interface](#6.2).

## Hugo Configuration Architecture

The site is built using Hugo static site generator with the PaperMod theme. The primary configuration is defined in `config.yml`, which establishes the site's fundamental structure and behavior.

```mermaid
graph TB
    subgraph "config.yml Structure"
        BaseConfig["baseURL: qwenlm.github.io<br/>title: Qwen<br/>theme: PaperMod"]
        Languages["languages:<br/>- en (weight: 1)<br/>- zh (weight: 2)"]
        Params["params:<br/>- env: production<br/>- author: Qwen Team<br/>- date_format"]
        Menu["menu.main:<br/>- blog (/blog/)<br/>- publication (/publication)<br/>- about (/about)<br/>- qwen-chat (external)"]
    end
    
    subgraph "Theme Integration"
        PaperMod["PaperMod Theme"]
        ThemeVars["theme-vars.css"]
        ExtendedCSS["extended/*.css"]
        CoreCSS["core.css"]
    end
    
    subgraph "Feature Configuration"
        Analytics["googleAnalytics:<br/>G-NMEMBZ8R90"]
        Search["fuseOpts:<br/>- keys: title, summary<br/>- threshold: 0.1"]
        Assets["assets:<br/>- favicon: /favicon.png<br/>- theme_color: #615CED"]
        Markup["markup.goldmark:<br/>- unsafe: true<br/>- footnote: true"]
    end
    
    BaseConfig --> PaperMod
    Languages --> Params
    Params --> Menu
    Analytics --> Search
    Search --> Assets
    Assets --> Markup
    
    PaperMod --> ThemeVars
    ThemeVars --> CoreCSS
    CoreCSS --> ExtendedCSS
```

**Sources:** [config.yml:1-44]()

The configuration establishes several key architectural decisions:

| Configuration Area | Purpose | Key Settings |
|-------------------|---------|--------------|
| Base Settings | Site identity and URL structure | `baseURL`, `title`, `theme: PaperMod` |
| Language Support | Multi-language documentation | English (primary), Chinese (secondary) |
| Content Processing | Markdown rendering and syntax highlighting | `markup.goldmark.renderer.unsafe: true` |
| Analytics | User tracking and site metrics | Google Analytics with ID `G-NMEMBZ8R90` |
| Search | Content discovery functionality | Fuse.js integration with title/summary indexing |

**Sources:** [config.yml:1-207]()

## Build and Deployment Pipeline

The site uses GitHub Actions for continuous integration and deployment to GitHub Pages. The workflow is triggered on pushes to the main branch and pull requests.

```mermaid
graph LR
    subgraph "GitHub Repository"
        MainBranch["main branch"]
        PRs["pull_request events"]
        ConfigFiles["config.yml<br/>content/<br/>themes/"]
    end
    
    subgraph "GitHub Actions Workflow"
        CheckoutStep["actions/checkout@v3<br/>submodules: false<br/>fetch-depth: 0"]
        HugoSetup["peaceiris/actions-hugo@v2<br/>hugo-version: 0.106.0<br/>extended: true"]
        BuildStep["hugo --minify"]
        DeployStep["peaceiris/actions-gh-pages@v3<br/>publish_dir: ./public"]
    end
    
    subgraph "GitHub Pages"
        PublicDir["./public/<br/>Generated HTML/CSS/JS"]
        LiveSite["https://qwenlm.github.io/"]
    end
    
    MainBranch --> CheckoutStep
    PRs --> CheckoutStep
    ConfigFiles --> CheckoutStep
    CheckoutStep --> HugoSetup
    HugoSetup --> BuildStep
    BuildStep --> DeployStep
    DeployStep --> PublicDir
    PublicDir --> LiveSite
```

**Sources:** [.github/workflows/gh-pages.yml:1-34]()

The deployment pipeline implements the following workflow:

1. **Trigger Conditions**: Activated on pushes to `main` branch and all pull requests
2. **Environment Setup**: Uses Ubuntu 22.04 with Hugo 0.106.0 extended version
3. **Build Process**: Executes `hugo --minify` to generate optimized static files
4. **Deployment**: Publishes the `./public` directory to GitHub Pages using dedicated action

**Sources:** [.github/workflows/gh-pages.yml:4-34]()

## Content Organization Structure

The site content is organized through Hugo's content management system with specific routing and page types defined in the main menu configuration.

```mermaid
graph TB
    subgraph "Menu Structure (menu.main)"
        BlogMenu["blog<br/>url: /blog/<br/>weight: 20"]
        PublicationMenu["publication<br/>url: /publication<br/>weight: 30"]
        AboutMenu["about<br/>url: /about<br/>weight: 40"]
        QwenChatMenu["qwen-chat<br/>url: https://chat.qwen.ai<br/>weight: 50"]
    end
    
    subgraph "Content Types"
        BlogPosts["Blog Posts<br/>Model announcements<br/>Technical updates"]
        Publications["Publication<br/>Research papers<br/>Technical documentation"]
        AboutPage["About<br/>Team information<br/>Project overview"]
        ExternalChat["External Link<br/>Live chat interface"]
    end
    
    subgraph "Page Parameters"
        ShowShare["show_share_buttons: true"]
        ShowBreadcrumbs["show_bread_crumbs: true"]
        ShowTOC["show_toc: false<br/>toc_open: false"]
        ShowWordCount["show_word_count: true"]
        ShowReadingTime["show_reading_time: true"]
    end
    
    BlogMenu --> BlogPosts
    PublicationMenu --> Publications
    AboutMenu --> AboutPage
    QwenChatMenu --> ExternalChat
    
    BlogPosts --> ShowShare
    Publications --> ShowBreadcrumbs
    AboutPage --> ShowTOC
    ExternalChat --> ShowWordCount
```

**Sources:** [config.yml:153-186](), [config.yml:52-71]()

The navigation structure prioritizes key content areas:

- **Blog** (`/blog/`): Primary content area for model announcements and updates
- **Publication** (`/publication`): Research papers and technical documentation
- **About** (`/about`): Team and project information
- **Try Qwen Chat**: External link to live chat interface at `https://chat.qwen.ai`

**Sources:** [config.yml:159-174]()

## Theme Integration and Asset Management

The PaperMod theme integration involves sophisticated asset bundling and optimization processes managed through Hugo's asset pipeline.

```mermaid
graph TB
    subgraph "Asset Pipeline (head.html)"
        Includes["includes<br/>scroll-bar.css<br/>includes-blank.css"]
        CoreAssets["core assets<br/>theme-vars.css<br/>reset.css<br/>zmedia.css"]
        CommonCSS["common/*.css<br/>Concatenated to common.css"]
        ExtendedCSS["extended/*.css<br/>Concatenated to extended.css"]
    end
    
    subgraph "Bundle Process"
        ConcatCore["Concat to core.css"]
        ConcatExtended["Concat to extended.css"]
        FinalBundle["Bundle to stylesheet.css"]
        Fingerprint["Fingerprinting<br/>(if enabled)"]
    end
    
    subgraph "Output"
        StylesheetCSS["stylesheet.css<br/>Minified & Optimized"]
        IntegrityHash["integrity hash<br/>for security"]
    end
    
    Includes --> ConcatCore
    CoreAssets --> ConcatCore
    CommonCSS --> ConcatCore
    ExtendedCSS --> ConcatExtended
    
    ConcatCore --> FinalBundle
    ConcatExtended --> FinalBundle
    FinalBundle --> Fingerprint
    Fingerprint --> StylesheetCSS
    StylesheetCSS --> IntegrityHash
```

**Sources:** [themes/PaperMod/layouts/partials/head.html:42-79]()

Key asset management features:

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| CSS Bundling | Resources.Concat to `stylesheet.css` | Single optimized stylesheet |
| Minification | `minifyOutput: true` | Reduced file sizes |
| Fingerprinting | `disable_fingerprinting: false` | Cache busting and security |
| Scroll Bar Styling | `disable_scroll_bar_style: false` | Custom scrollbar appearance |

**Sources:** [config.yml:30-32](), [config.yml:72-75](), [themes/PaperMod/layouts/partials/head.html:65-79]()

## Multi-language Support System

The site implements Hugo's built-in internationalization features with English as the primary language and Chinese as a secondary option.

```mermaid
graph LR
    subgraph "Language Configuration"
        DefaultLang["defaultContentLanguage: en"]
        EnglishConfig["en:<br/>languageName: English<br/>weight: 1"]
        ChineseConfig["zh:<br/>languageName: 简体中文<br/>weight: 2<br/>date_format: 2006年1月2日"]
    end
    
    subgraph "Content Routing"
        EnglishContent["English Content<br/>Primary navigation<br/>Full site features"]
        ChineseContent["Chinese Content<br/>disableKinds: home<br/>Limited features"]
    end
    
    subgraph "UI Controls"
        LangSwitch["disable_language_switch: true"]
        FullLangName["displayFullLangName: true"]
        AlternateLinks["hreflang attributes<br/>SEO optimization"]
    end
    
    DefaultLang --> EnglishConfig
    EnglishConfig --> EnglishContent
    ChineseConfig --> ChineseContent
    
    EnglishContent --> LangSwitch
    ChineseContent --> FullLangName
    LangSwitch --> AlternateLinks
```

**Sources:** [config.yml:16-28](), [config.yml:49-50](), [themes/PaperMod/layouts/partials/head.html:119-121]()

The multi-language system includes:

- **Default Language**: English (`en`) serves as the primary language with full functionality
- **Secondary Language**: Chinese (`zh`) with custom date formatting and disabled home page
- **SEO Optimization**: Automatic `hreflang` attribute generation for search engine optimization
- **UI Configuration**: Language switching is disabled but full language names are displayed

**Sources:** [config.yml:16-28](), [themes/PaperMod/layouts/partials/head.html:119-121]()

## Search and Analytics Integration

The site incorporates Fuse.js for client-side search functionality and Google Analytics for user behavior tracking.

```mermaid
graph TB
    subgraph "Search Configuration (fuseOpts)"
        SearchKeys["keys: [title, summary]"]
        SearchThreshold["threshold: 0.1"]
        SearchOptions["isCaseSensitive: false<br/>shouldSort: true<br/>minMatchCharLength: 2"]
    end
    
    subgraph "Search Implementation"
        IndexJSON["index.json output"]
        FuseJS["fuse.basic.min.js"]
        FastSearch["fastsearch.js"]
        SearchBundle["search.js bundle"]
    end
    
    subgraph "Analytics"
        GoogleAnalytics["googleAnalytics:<br/>G-NMEMBZ8R90"]
        ProductionEnv["env: production"]
        AnalyticsTemplate["_internal/google_analytics.html"]
    end
    
    SearchKeys --> IndexJSON
    SearchThreshold --> FuseJS
    SearchOptions --> FastSearch
    IndexJSON --> SearchBundle
    FuseJS --> SearchBundle
    FastSearch --> SearchBundle
    
    GoogleAnalytics --> ProductionEnv
    ProductionEnv --> AnalyticsTemplate
```

**Sources:** [config.yml:141-152](), [config.yml:13-14](), [config.yml:34-35](), [themes/PaperMod/layouts/partials/head.html:81-94](), [themes/PaperMod/layouts/partials/head.html:166-167]()

Search and analytics features:

- **Search Index**: Generated as JSON output for client-side searching
- **Search Algorithm**: Fuse.js with 0.1 threshold for fuzzy matching
- **Analytics Tracking**: Google Analytics integration in production environment only
- **Performance**: Search assets are minified and fingerprinted for optimal loading

**Sources:** [config.yml:141-152](), [themes/PaperMod/layouts/partials/head.html:81-94]()

---

# Page: Theme and User Interface

# Theme and User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/js/custom.js](assets/js/custom.js)
- [content/_index.md](content/_index.md)
- [layouts/shortcodes/example.html](layouts/shortcodes/example.html)
- [themes/PaperMod/assets/css/common/footer.css](themes/PaperMod/assets/css/common/footer.css)
- [themes/PaperMod/assets/css/common/header.css](themes/PaperMod/assets/css/common/header.css)
- [themes/PaperMod/assets/css/common/post-single.css](themes/PaperMod/assets/css/common/post-single.css)
- [themes/PaperMod/assets/css/core/reset.css](themes/PaperMod/assets/css/core/reset.css)
- [themes/PaperMod/assets/css/includes/scroll-bar.css](themes/PaperMod/assets/css/includes/scroll-bar.css)
- [themes/PaperMod/layouts/partials/footer.html](themes/PaperMod/layouts/partials/footer.html)
- [themes/PaperMod/layouts/partials/hero.html](themes/PaperMod/layouts/partials/hero.html)
- [themes/PaperMod/layouts/partials/mouse_wheel.html](themes/PaperMod/layouts/partials/mouse_wheel.html)

</details>



This document covers the technical implementation of the PaperMod theme customization, CSS styling system, interactive components, and user interface features of the Qwen documentation website. For information about site configuration and content structure, see [Site Configuration and Structure](#6.1).

## Theme Architecture

The documentation site is built on Hugo's PaperMod theme with extensive customizations for the Qwen brand and user experience requirements. The theme follows a modular CSS architecture with component-specific stylesheets and custom JavaScript enhancements.

```mermaid
graph TB
    subgraph "PaperMod Theme Base"
        PaperModCore["PaperMod Core Theme"]
        ResetCSS["reset.css"]
        HeaderCSS["header.css"] 
        PostCSS["post-single.css"]
        FooterCSS["footer.css"]
        ScrollCSS["scroll-bar.css"]
    end
    
    subgraph "Custom Layouts"
        HeroPartial["hero.html"]
        FooterPartial["footer.html"]
        ExampleShortcode["example.html"]
    end
    
    subgraph "Custom JavaScript"
        CustomJS["custom.js"]
        NavigationJS["Navigation Effects"]
        ExampleGallery["Example Gallery"]
    end
    
    PaperModCore --> ResetCSS
    PaperModCore --> HeaderCSS
    PaperModCore --> PostCSS
    PaperModCore --> FooterCSS
    PaperModCore --> ScrollCSS
    
    HeroPartial --> HeaderCSS
    FooterPartial --> FooterCSS
    ExampleShortcode --> PostCSS
    
    CustomJS --> NavigationJS
    CustomJS --> ExampleGallery
    
    HeaderCSS --> NavigationJS
    PostCSS --> ExampleGallery
```

Sources: [themes/PaperMod/assets/css/core/reset.css:1-143](), [themes/PaperMod/assets/css/common/header.css:1-304](), [themes/PaperMod/assets/css/common/post-single.css:1-598](), [assets/js/custom.js:1-46]()

## CSS Component System

### Typography and Layout Foundation

The theme establishes a comprehensive typography system with custom font stacks and responsive sizing. The base reset provides consistent cross-browser behavior while establishing CSS custom properties for theming.

| Component | Font Family | Usage |
|-----------|-------------|-------|
| Body Text | `Roboto, -apple-system, BlinkMacSystemFont` | General content |
| Hero Titles | `futura, Prata, serif` | Homepage hero section |
| Post Titles | `Prata, serif` | Article and page titles |
| Hero Content | `Palatino, serif` | Homepage description text |

The layout system uses CSS Grid and Flexbox with responsive breakpoints at `496px`, `720px`, and `948px`. Content width is controlled through CSS custom properties including `--main-width`, `--wide-width`, and `--min-width`.

Sources: [themes/PaperMod/assets/css/core/reset.css:36-41](), [themes/PaperMod/assets/css/common/header.css:183-210](), [themes/PaperMod/assets/css/common/post-single.css:6-11]()

### Post Content Styling

The post content system provides extensive styling for markdown-rendered content with custom enhancements for code blocks, tables, and interactive elements.

```mermaid
graph LR
    subgraph "Content Elements"
        Headings["h1-h6 Headings"]
        Paragraphs["p Paragraphs"] 
        Lists["ul/ol Lists"]
        Tables["table Tables"]
        CodeBlocks["pre code Blocks"]
        Images["img Images"]
        Buttons["a.btn Buttons"]
    end
    
    subgraph "Styling Classes"
        PostContent[".post-content"]
        WideContent[".wide"]
        Gallery[".gallery"]
        FullWidth[".full-width-container"]
    end
    
    PostContent --> Headings
    PostContent --> Paragraphs
    PostContent --> Lists
    PostContent --> Tables
    PostContent --> CodeBlocks
    PostContent --> Images
    PostContent --> Buttons
    
    WideContent --> Images
    Gallery --> Images
    FullWidth --> PostContent
```

Key styling features include:
- **Wide Content**: Images and media can break out of content constraints using `.wide` class [themes/PaperMod/assets/css/common/post-single.css:41-76]()
- **Button Components**: Custom styled buttons with hover effects and external link indicators [themes/PaperMod/assets/css/common/post-single.css:305-344]()
- **Code Highlighting**: Syntax highlighting with custom scrollbar styling and copy buttons [themes/PaperMod/assets/css/common/post-single.css:240-258]()
- **Responsive Tables**: Auto-sizing tables with horizontal scroll on mobile [themes/PaperMod/assets/css/core/reset.css:103-113]()

Sources: [themes/PaperMod/assets/css/common/post-single.css:37-598](), [themes/PaperMod/assets/css/core/reset.css:103-143]()

## Navigation and Header System

### Fixed Navigation with Scroll Effects

The navigation system implements a fixed header with dynamic styling based on scroll position and page context. The `nav-container` uses `position: fixed` with z-index layering for consistent visibility.

```mermaid
graph TB
    subgraph "Navigation States"
        Default["nav-container"]
        WithShadow["nav-container shadow"]
        WithBackground["nav-container nav-background"]
    end
    
    subgraph "JavaScript Controls"
        ScrollListener["scroll event listener"]
        ScrollTop["scrollTop > navHeight"]
        HasHeaderBg["hasHeaderBg flag"]
    end
    
    subgraph "Visual Effects"
        BoxShadow["box-shadow: 0 .5rem 1rem"]
        BackgroundNone["background: none"]
        TextLight["color: var(--text-light)"]
    end
    
    ScrollListener --> ScrollTop
    ScrollTop --> WithShadow
    HasHeaderBg --> WithBackground
    
    WithShadow --> BoxShadow
    WithBackground --> BackgroundNone
    WithBackground --> TextLight
```

The navigation transitions are controlled by `custom.js` which monitors scroll position and applies appropriate classes based on `navHeight` constant set to 60px.

Sources: [themes/PaperMod/assets/css/common/header.css:1-17](), [assets/js/custom.js:1-17]()

### Hero Section Implementation

The hero section supports multiple display modes with background images, gradients, and blur effects. The implementation uses layered divs for compositing visual effects.

Hero configuration options:
- **Background Images**: Applied via `.hero-background` with cover sizing and fixed attachment
- **Gradient Overlays**: `.hero-gradient` provides bottom-fade effect for text readability
- **Blur Effects**: `.hero-blur` applies backdrop-filter for depth
- **Text Shadows**: Custom text-shadow effects for title visibility over backgrounds

The homepage hero uses viewport height sizing (`min-height: 100vh`) with flexbox centering and fade-in animations controlled by `.text-fade-in` class.

Sources: [themes/PaperMod/layouts/partials/hero.html:1-90](), [themes/PaperMod/assets/css/common/header.css:84-219](), [content/_index.md:4-11]()

## Interactive Components

### Example Gallery System

The documentation includes a custom shortcode system for displaying interactive examples with navigation controls. The `example` shortcode renders JSON data into structured message layouts.

```mermaid
graph LR
    subgraph "Example Shortcode"
        ExampleHTML["example.html"]
        JSONData["*.json data files"]
        GridLayout[".grid-layout"]
    end
    
    subgraph "JavaScript Gallery"
        CustomJS["custom.js"]
        DOMContentLoaded["DOMContentLoaded listener"]
        NextButton[".next-button click handlers"]
    end
    
    subgraph "CSS Styling"
        ExampleContent[".example-content"]
        FullWidthContainer[".full-width-container"]
        ScrollClass[".scroll"]
    end
    
    JSONData --> ExampleHTML
    ExampleHTML --> GridLayout
    GridLayout --> ExampleContent
    
    CustomJS --> DOMContentLoaded
    DOMContentLoaded --> NextButton
    
    ExampleContent --> FullWidthContainer
    GridLayout --> ScrollClass
```

The gallery system supports:
- **Multi-step Examples**: Navigation between multiple example states using "Next" buttons
- **Responsive Layout**: Grid-based layout with role/content columns
- **Scroll Management**: Controlled height scrolling for long examples
- **Progressive Display**: Show/hide functionality for managing content density

Implementation details:
- Examples are defined in JSON format with `title`, `messages` arrays containing `role` and `content` fields
- JavaScript automatically numbers examples and creates navigation chains
- CSS provides full-width display breaking out of content constraints
- Scroll areas limited to `76vh` for viewport management

Sources: [layouts/shortcodes/example.html:1-44](), [assets/js/custom.js:19-46](), [themes/PaperMod/assets/css/common/post-single.css:529-598]()

### Footer Enhancements

The footer includes several JavaScript-enhanced features beyond basic Hugo functionality:

**Scroll-to-Top Button**: Fixed position button with visibility control based on scroll position
- Appears after scrolling 800px down the page
- Includes smooth scroll behavior with reduced motion preference support
- Right-click context menu reveals all examples simultaneously

**Menu Position Persistence**: Navigation menu scroll position is stored in localStorage to maintain user context across page loads

**Theme Toggle**: Dark/light mode switching with localStorage preference persistence

**Code Copy Buttons**: Automatic copy-to-clipboard functionality for code blocks with visual feedback

Sources: [themes/PaperMod/layouts/partials/footer.html:31-151](), [themes/PaperMod/assets/css/common/footer.css:33-64]()

## Responsive Design Patterns

### Breakpoint System

The theme implements a three-tier responsive system with specific breakpoints and adaptive layouts:

| Breakpoint | Width | Adaptations |
|------------|-------|-------------|
| Mobile | `max-width: 496px` | Single column, reduced font sizes, simplified navigation |
| Tablet | `496px - 948px` | Constrained content width, maintained grid layouts |
| Desktop | `min-width: 948px` | Full layout with wide content support |

### Content Width Management

Content width is controlled through a cascading system of CSS custom properties:
- `--min-width`: Minimum content width for mobile devices
- `--main-width`: Standard content width for articles
- `--wide-width`: Extended width for media and special content
- `--gap`: Consistent spacing unit used throughout layouts

The `.wide` class allows content to break out of standard constraints using viewport-based calculations and CSS transforms for centering.

Sources: [themes/PaperMod/assets/css/common/post-single.css:41-76](), [themes/PaperMod/assets/css/common/header.css:140-157]()

### Scroll Behavior Customization

Custom scrollbar styling provides brand-consistent visual treatment across different browsers and content types:

```mermaid
graph TB
    subgraph "Scrollbar Components"
        Track["::-webkit-scrollbar-track"]
        Thumb["::-webkit-scrollbar-thumb"] 
        Base["::-webkit-scrollbar"]
    end
    
    subgraph "Context-Specific Styling"
        ListScrollbar[".list scrollbar"]
        PostContentScrollbar[".post-content scrollbar"]
        TableScrollbar["table scrollbar"]
        GistScrollbar[".gist scrollbar"]
    end
    
    subgraph "Visual Properties"
        Background["background: var(--tertiary)"]
        Border["border: 5px solid var(--theme)"]
        BorderRadius["border-radius: var(--radius)"]
        HoverState["hover: var(--secondary)"]
    end
    
    Track --> Background
    Thumb --> Border
    Thumb --> BorderRadius
    Thumb --> HoverState
    
    ListScrollbar --> Track
    PostContentScrollbar --> Thumb
    TableScrollbar --> Thumb
    GistScrollbar --> Thumb
```

The scrollbar system adapts to different content contexts with varying border widths and color schemes while maintaining consistent theming through CSS custom properties.

Sources: [themes/PaperMod/assets/css/includes/scroll-bar.css:1-63]()