<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/awesome-deepseek-coder · page 2 Official DeepSeek Resources · fetched 2026-11-22 -->

# Official DeepSeek Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the official DeepSeek Coder models, platforms, and services that form the foundational layer of the DeepSeek Coder ecosystem. This includes the core model variants released by DeepSeek AI, their distribution channels, and the primary access methods for developers. For community-derived models and third-party integrations, see [Community Ecosystem](#3). For performance metrics and validation data, see [Performance and Validation](#4).

## Core Model Architecture and Distribution

The official DeepSeek Coder ecosystem is structured around a systematic release pattern with multiple model sizes and two primary variants for each size.

### Model Size Hierarchy

```mermaid
graph TD
    subgraph "Official DeepSeek Coder Models"
        HF_ORG[deepseek-ai] --> SIZE_1B["1.3B Models"]
        HF_ORG --> SIZE_5B["5.7B Models"]
        HF_ORG --> SIZE_6B["6.7B Models"] 
        HF_ORG --> SIZE_33B["33B Models"]
        
        SIZE_1B --> BASE_1B["deepseek-coder-1.3b-base"]
        SIZE_1B --> INSTRUCT_1B["deepseek-coder-1.3b-instruct"]
        
        SIZE_5B --> BASE_5B["deepseek-coder-5.7bmqa-base"]
        SIZE_5B --> INSTRUCT_5B["deepseek-coder-5.7bmqa-instruct"]
        
        SIZE_6B --> BASE_6B["deepseek-coder-6.7B-base"]
        SIZE_6B --> INSTRUCT_6B["deepseek-coder-6.7B-instruct"]
        
        SIZE_33B --> BASE_33B["deepseek-coder-33B-base"]
        SIZE_33B --> INSTRUCT_33B["deepseek-coder-33B-instruct"]
    end
    
    subgraph "Model Types"
        BASE_TYPE["Base Models<br/>Pre-trained on code"]
        INSTRUCT_TYPE["Instruct Models<br/>Fine-tuned for instructions"]
    end
    
    BASE_1B -.-> BASE_TYPE
    BASE_5B -.-> BASE_TYPE
    BASE_6B -.-> BASE_TYPE
    BASE_33B -.-> BASE_TYPE
    
    INSTRUCT_1B -.-> INSTRUCT_TYPE
    INSTRUCT_5B -.-> INSTRUCT_TYPE
    INSTRUCT_6B -.-> INSTRUCT_TYPE
    INSTRUCT_33B -.-> INSTRUCT_TYPE
```

Sources: [README.md:16-23]()

### Official Model Variants Table

The following table presents the complete matrix of official DeepSeek Coder models as distributed through the `huggingface.co/deepseek-ai` organization:

| Model Size | Base | Instruct |
|------------|------|----------|
| **1.3B** | `deepseek-coder-1.3b-base` | `deepseek-coder-1.3b-instruct` |
| **5.7B** | `deepseek-coder-5.7bmqa-base` | `deepseek-coder-5.7bmqa-instruct` |
| **6.7B** | `deepseek-coder-6.7B-base` | `deepseek-coder-6.7B-instruct` |
| **33B** | `deepseek-coder-33B-base` | `deepseek-coder-33B-instruct` |

Sources: [README.md:18-23]()

## Official Platform Infrastructure

The official DeepSeek ecosystem provides multiple access points for different use cases, from interactive chat to programmatic API access.

### Platform Architecture

```mermaid
graph LR
    subgraph "Official DeepSeek Platforms"
        CHAT_PLATFORM["coder.deepseek.com"]
        HF_PLATFORM["huggingface.co/deepseek-ai"]
        API_PLATFORM["platform.deepseek.com"]
    end
    
    subgraph "Access Methods"
        INTERACTIVE["Interactive Chat Interface"]
        MODEL_DOWNLOAD["Model Download & Hosting"]
        PROGRAMMATIC["API Integration"]
    end
    
    subgraph "User Types"
        CASUAL_USERS["Casual Users & Evaluation"]
        RESEARCHERS["Researchers & Developers"]
        ENTERPRISE["Enterprise Integration"]
    end
    
    CHAT_PLATFORM --> INTERACTIVE
    HF_PLATFORM --> MODEL_DOWNLOAD
    API_PLATFORM --> PROGRAMMATIC
    
    INTERACTIVE --> CASUAL_USERS
    MODEL_DOWNLOAD --> RESEARCHERS
    PROGRAMMATIC --> ENTERPRISE
```

Sources: [README.md:12-13](), [README.md:17]()

### Distribution Channel Specifications

The official distribution follows a multi-channel approach designed to serve different technical requirements:

| Platform | URL | Primary Function | Target Users |
|----------|-----|------------------|--------------|
| **Chat Interface** | `coder.deepseek.com` | Interactive code assistance | Casual users, evaluation |
| **Model Repository** | `huggingface.co/deepseek-ai` | Model hosting and download | Researchers, self-hosting |
| **API Platform** | `platform.deepseek.com` | Programmatic access | Enterprise integration |

Sources: [README.md:12-13](), [README.md:17]()

### Model Naming Convention

The official models follow a consistent naming pattern that encodes size and variant information:

```mermaid
graph TD
    subgraph "Naming Convention Structure"
        PREFIX["deepseek-coder"] --> SIZE["Model Size<br/>1.3b | 5.7bmqa | 6.7B | 33B"]
        SIZE --> VARIANT["Variant Type<br/>base | instruct"]
    end
    
    subgraph "Examples"
        EX1["deepseek-coder-1.3b-base"]
        EX2["deepseek-coder-6.7B-instruct"] 
        EX3["deepseek-coder-33B-base"]
    end
    
    PREFIX -.-> EX1
    PREFIX -.-> EX2
    PREFIX -.-> EX3
```

Sources: [README.md:20-23]()

## Model Availability Status

The release status of official models shows variations in availability, particularly for instruct variants:

### Current Availability Matrix

| Model Size | Base Status | Instruct Status |
|------------|-------------|-----------------|
| **1.3B** | ✅ Available | ✅ Available |
| **5.7B** | ✅ Available | ⏳ Coming Soon |
| **6.7B** | ✅ Available | ✅ Available |
| **33B** | ✅ Available | ✅ Available |

Sources: [README.md:21-23]()

The `deepseek-coder-5.7bmqa-instruct` model is specifically marked as "coming soon" in the official documentation, indicating ongoing development of instruction-tuned variants for the 5.7B parameter size.

Sources: [README.md:21]()

---

