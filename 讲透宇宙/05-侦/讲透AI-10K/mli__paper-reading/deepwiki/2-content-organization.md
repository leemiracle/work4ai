<!-- source: DeepWiki mcp.deepwiki.com · repo mli/paper-reading · page 2 Content Organization · fetched 2026-11-19 -->

# Content Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how deep learning papers are organized, categorized, and selected within the Paper Reading project. It covers the categorization system, selection criteria, and how papers are managed throughout their lifecycle from selection to publication. For information about the video creation process, see [Video Lecture System](#3).

The content organization system provides a structured approach to cataloging papers across different deep learning domains, ensuring comprehensive coverage while maintaining accessibility for viewers with varying levels of expertise.

Sources: [README.md:71-77]()

## Paper Categories Taxonomy

The Paper Reading project organizes content into five primary categories, each containing multiple subcategories. This taxonomy allows for systematic coverage of the deep learning field while making content easily discoverable.

```mermaid
flowchart TD
    A["Paper Categories"] --> B["Computer Vision"]
    A --> C["Generative Models"]
    A --> D["Natural Language Processing"]
    A --> E["Systems"]
    A --> F["New Applications"]
    
    %% Computer Vision subcategories
    B --> B1["CNN Architectures"]
    B --> B2["Transformer-based Vision"]
    B --> B3["Object Detection"]
    B --> B4["Contrastive Learning"]
    B --> B5["Video Understanding"]
    
    %% CNN details
    B1 --> B1a["Foundational Models<br/>(AlexNet, ResNet)"]
    B1 --> B1b["Efficient Models<br/>(MobileNet, EfficientNet)"]
    
    %% Transformer details
    B2 --> B2a["Vision Transformer (ViT)"]
    B2 --> B2b["Swin Transformer"]
    B2 --> B2c["Masked Autoencoders (MAE)"]
    
    %% Object Detection details
    B3 --> B3a["Two-stage (R-CNN, Faster R-CNN)"]
    B3 --> B3b["Single-stage (YOLO, SSD)"]
    B3 --> B3c["Transformer-based (DETR)"]
    
    %% Contrastive Learning details
    B4 --> B4a["MoCo, SimCLR"]
    B4 --> B4b["BYOL, SimSiam"]
    
    %% Video Understanding details
    B5 --> B5a["Two-Stream Networks"]
    B5 --> B5b["3D CNN (I3D)"]
    B5 --> B5c["Transformer-based"]
    
    %% Generative Models subcategories
    C --> C1["GANs"]
    C --> C2["Diffusion Models"]
    
    %% GAN details
    C1 --> C1a["Original GAN"]
    C1 --> C1b["StyleGAN Series"]
    
    %% Diffusion details
    C2 --> C2a["DDPM, Improved DDPM"]
    C2 --> C2b["DALL-E 2"]
    C2 --> C2c["Sora, Movie Gen"]
    
    %% NLP subcategories
    D --> D1["Transformer Architecture"]
    D --> D2["Large Language Models"]
    
    %% Transformer details
    D1 --> D1a["Original Transformer"]
    D1 --> D1b["BERT"]
    
    %% LLM details
    D2 --> D2a["GPT Series"]
    D2 --> D2b["Llama 3.1"]
    D2 --> D2c["Anthropic Models"]
    
    %% Systems subcategories
    E --> E1["Distributed Training"]
    E --> E2["Model Parallelism"]
    
    %% Distributed details
    E1 --> E1a["Parameter Server"]
    E1 --> E1b["Zero"]
    
    %% Parallelism details
    E2 --> E2a["GPipe (Pipeline Parallelism)"]
    E2 --> E2b["Megatron-LM (Tensor Parallelism)"]
    E2 --> E2c["Pathways"]
    
    %% New Applications subcategories
    F --> F1["Biology (AlphaFold)"]
    F --> F2["Code Generation (Codex, AlphaCode)"]
    F --> F3["Mathematics (Guided Intuition)"]
```

The taxonomy diagram shows the hierarchical organization of paper categories in the system, with major domains and their subdivisions. This structure guides both paper selection and audience navigation.

Sources: [README.md:79-242]()

## Paper Selection Criteria

Papers are selected based on several key criteria to ensure quality and relevance:

| Criterion | Description |
|-----------|-------------|
| Impact | Papers with significant citation counts or influence on the field |
| Novelty | Innovative approaches or breakthrough results |
| Recency | Recent papers (generally within 10 years) with relevance to current research |
| Foundational Value | Classic papers that established important concepts or techniques |
| Educational Value | Papers that clearly explain concepts important to understanding deep learning |
| User Interest | Topics requested by the community in the discussions section |

The selection process aims to balance coverage of foundational works with cutting-edge research, while giving priority to papers not previously covered in the [direct streaming courses](https://c.d2l.ai/zh-v2/).

Sources: [README.md:73-77]()

## Paper Organization Workflow

The following diagram illustrates how papers move through the organization system, from selection as candidates to being recorded and published:

```mermaid
flowchart LR
    A["Paper Selection Pool"] --> B{"Selection Criteria<br/>Evaluation"}
    B -->|"Meets criteria"| C["Paper Candidate List"]
    B -->|"Doesn't meet criteria"| D["Rejected Papers"]
    
    C --> E["Priority Queue"]
    E --> F["Scheduled for Recording"]
    
    F --> G["Recording Process"]
    G --> H["Recorded Papers List"]
    
    H --> I["README Update"]
    I --> J["View Count Tracking"]
    
    I --> K["Categorization"]
    K --> L["Computer Vision"]
    K --> M["Generative Models"]
    K --> N["NLP"]
    K --> O["Systems"]
    K --> P["New Applications"]
```

This workflow shows how papers are organized from initial consideration through recording and final categorization in the repository.

Sources: [README.md:3-66](), [README.md:79-242]()

## Repository Organization Structure

The paper reading content is primarily organized within the README.md file using two main structures:

1. **Chronological List of Recorded Papers**: 
   - Organized by date (newest first)
   - Contains metadata including title, cover image, duration, and video links
   - Tracks view counts on different platforms

2. **Categorical Lists of All Papers**:
   - Organized by subject domain and subcategory
   - Includes both recorded and planned papers
   - Contains metadata like year, title, brief description, and citation count
   - Uses visual indicators (checkmarks) to identify completed recordings

```mermaid
graph TD
    A["README.md<br/>Content Organization"] --> B["Chronological<br/>Section"]
    A --> C["Categorical<br/>Section"]
    
    B --> B1["Recorded Papers Table"]
    B1 --> B1a["Date"]
    B1 --> B1b["Title with Link"]
    B1 --> B1c["Cover Image"]
    B1 --> B1d["Duration"]
    B1 --> B1e["Video Links<br/>with View Counts"]
    
    C --> C1["Computer Vision - CNN"]
    C --> C2["Computer Vision - Transformer"]
    C --> C3["Computer Vision - Object Detection"]
    C --> C4["Computer Vision - Contrastive Learning"]
    C --> C5["Computer Vision - Video Understanding"]
    C --> C6["Generative Models"]
    C --> C7["Multimodal Learning"]
    C --> C8["NLP - Transformer"]
    C --> C9["Systems"]
    C --> C10["Graph Neural Networks"]
    C --> C11["Optimization Algorithms"]
    C --> C12["New Applications"]
    
    C1 --> D1["Paper Entry"]
    D1 --> D1a["Recorded Status"]
    D1 --> D1b["Year"]
    D1 --> D1c["Title with Link"]
    D1 --> D1d["Brief Description"]
    D1 --> D1e["Citation Count Badge"]
```

This structure provides multiple ways to access content - chronologically for those following new releases, and categorically for those interested in specific domains.

Sources: [README.md:3-66](), [README.md:79-242]()

## Metadata Tracking

Each paper in the system is tracked with consistent metadata to facilitate organization and discovery:

| Metadata Field | Purpose | Example |
|----------------|---------|---------|
| Title | Paper identification | "GPT-4" |
| Link | Access to original paper | Links to openai.com or arxiv.org |
| Cover Image | Visual representation | Thumbnail stored in imgs/ directory |
| Recording Date | Chronological tracking | "3/30/23" |
| Duration | Video length information | "1:20:38" |
| Platform Links | Access to video content | Bilibili and YouTube links |
| View Counts | Engagement metrics | Dynamically updated badges |
| Year | Original publication date | "2022" |
| Brief Description | Content summary | "文本生成图像新高度" |
| Citation Count | Impact metric | Dynamic badge from Semantic Scholar |
| Recorded Status | Completion indicator | Checkmark for recorded papers |

This comprehensive metadata system allows for efficient content management and helps viewers find relevant content based on various criteria.

Sources: [README.md:3-66](), [README.md:79-242]()

## Integration with Content Creation and Delivery

The content organization system directly feeds into both the content creation and delivery systems:

```mermaid
flowchart TB
    subgraph "Content Organization"
        A1["Paper Categories"]
        A2["Paper Selection"]
        A3["Metadata Management"]
        A4["Status Tracking"]
    end
    
    subgraph "Content Creation"
        B1["Paper Reading"]
        B2["Video Recording"]
        B3["Cover Image Creation"]
    end
    
    subgraph "Content Delivery"
        C1["README Updates"]
        C2["Bilibili Upload"]
        C3["YouTube Upload"]
        C4["View Count Tracking"]
    end
    
    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    
    B2 --> C1
    B2 --> C2
    B2 --> C3
    
    A3 --> C1
    A4 <--> C1
    
    C2 --> C4
    C3 --> C4
    C4 --> A4
```

This integration ensures that content flows smoothly from selection through creation to delivery, with appropriate metadata maintained throughout the process.

Sources: [README.md:3-66](), [README.md:71-77]()

## Dynamic View Count Tracking

A notable feature of the content organization system is the dynamic tracking of view counts across platforms:

```mermaid
sequenceDiagram
    participant RM as "README.md"
    participant API as "Platform APIs"
    participant Badge as "Shield.io Badges"
    participant User as "Viewer"
    
    User->>RM: Visit repository
    RM->>API: Query Bilibili API
    API-->>RM: Return view count
    RM->>Badge: Request dynamic badge with count
    Badge-->>RM: Return SVG badge
    RM-->>User: Display formatted view count
    
    Note over RM,Badge: Same process for YouTube views
```

This dynamic badge system provides real-time engagement metrics for each paper, helping viewers identify popular content while maintaining a clean repository structure.

Sources: [README.md:5-66]()

---

