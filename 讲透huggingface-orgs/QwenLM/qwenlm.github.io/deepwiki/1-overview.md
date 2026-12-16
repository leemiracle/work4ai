<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwenlm.github.io · page 1 Overview · fetched 2026-11-18 -->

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

