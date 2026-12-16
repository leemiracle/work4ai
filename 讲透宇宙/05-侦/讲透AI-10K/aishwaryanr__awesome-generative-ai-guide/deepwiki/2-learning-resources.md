<!-- source: DeepWiki mcp.deepwiki.com · repo aishwaryanr/awesome-generative-ai-guide · page 2 Learning Resources · fetched 2026-11-19 -->

# Learning Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the structured learning paths and educational resources available in the awesome-generative-ai-guide repository. The learning resources are designed to support learners at all levels, from complete beginners to advanced practitioners seeking to master specific aspects of Generative AI and Large Language Models (LLMs).

The resources are organized into structured courses, roadmaps, project catalogs, and curated external course lists. For specific implementation details of individual courses, see [Applied LLMs Mastery 2024](#2.1) and [Generative AI Genius 2024](#2.2). For hands-on practice opportunities, see [AI Projects Catalog](#2.6).

## Learning Resource Architecture

The repository implements a multi-tiered learning ecosystem designed to accommodate different learning preferences and time commitments:

```mermaid
graph TB
    subgraph "Primary Learning Paths"
        A["Applied_LLMs_Mastery_2024/"]
        B["generative_ai_genius/"]
    end
    
    subgraph "Quick Start Roadmaps"
        C["genai_roadmap.md"]
        D["agents_roadmap.md"] 
        E["RAG_roadmap.md"]
    end
    
    subgraph "External Resources"
        F["README.md:123-259"]
        G["our_favourite_ai_tools.md"]
    end
    
    subgraph "Practical Application"
        H["projects/"]
        I["interview_prep/"]
    end
    
    A --> |"10 weeks"| A1["week1_part1_foundations.md"]
    A --> A2["week2_prompting.md"]
    A --> A3["week3_finetuning_llms.md"]
    
    B --> |"20 days"| B1["Day 1-5: Foundations"]
    B --> B2["Day 6-15: Applications"]
    B --> B3["Day 16-20: Advanced"]
    
    C --> |"5 days"| C1["LLM Basics → Applications"]
    D --> |"5 days"| D1["Agents Concepts → Implementation"]
    E --> |"3 days"| E1["RAG Fundamentals → Advanced"]
    
    F --> |"90+ courses"| F1["LLM Basics and Foundations"]
    F --> F2["Building LLM Applications"]
    F --> F3["Prompt Engineering, RAG and Fine-Tuning"]
    
    style A fill:#e8f5e8
    style B fill:#f3e5f5
    style C fill:#e1f5fe
    style D fill:#fff3e0
    style E fill:#fce4ec
```

Sources: [README.md:1-342]()

## Structured Learning Paths

The repository offers two primary comprehensive courses and multiple focused roadmaps:

### Primary Courses

| Course | Duration | Target Audience | Content Type | File Path |
|--------|----------|-----------------|--------------|-----------|
| Applied LLMs Mastery 2024 | 10 weeks | Intermediate developers | Technical implementation | `free_courses/Applied_LLMs_Mastery_2024/` |
| Generative AI Genius 2024 | 20 days | Beginners | Conceptual + practical | `free_courses/generative_ai_genius/` |

### Focused Roadmaps

| Roadmap | Duration | Focus Area | File Reference |
|---------|----------|------------|----------------|
| LLM Foundations | 5 days | Core concepts | `resources/genai_roadmap.md` |
| LLM Agents | 5 days | Agent systems | `resources/agents_roadmap.md` |
| RAG Systems | 3 days | Retrieval-augmented generation | `resources/RAG_roadmap.md` |

Sources: [README.md:45-120](), [README.md:30-40]()

## Applied LLMs Mastery 2024 Structure

The Applied LLMs Mastery course follows a progressive 10-week curriculum:

```mermaid
graph LR
    subgraph "Weeks 1-3: Foundations"
        W1["week1_part1_foundations.md<br/>Applied LLM Foundations"]
        W2["week2_prompting.md<br/>Prompting & Prompt Engineering"]
        W3["week3_finetuning_llms.md<br/>LLM Fine-tuning"]
    end
    
    subgraph "Weeks 4-6: Core Techniques"
        W4["week4_RAG.md<br/>Retrieval-Augmented Generation"]
        W5["week5_tools_for_LLM_apps.md<br/>Tools for LLM Apps"]
        W6["week6_llm_evaluation.md<br/>Evaluation Techniques"]
    end
    
    subgraph "Weeks 7-9: Production"
        W7["week7_build_llm_app.md<br/>Building LLM Applications"]
        W8["week8_advanced_features.md<br/>Advanced Features & Deployment"]
        W9["week9_challenges_with_llms.md<br/>LLM Challenges"]
    end
    
    subgraph "Weeks 10-11: Advanced Topics"
        W10["week10_research_trends.md<br/>Emerging Research Trends"]
        W11["week11_foundations.md<br/>Technical Foundations"]
    end
    
    W1 --> W2 --> W3
    W3 --> W4 --> W5 --> W6
    W6 --> W7 --> W8 --> W9
    W9 --> W10 --> W11
```

Sources: [README.md:55-120]()

## External Course Catalog

The repository maintains a curated list of 90+ external courses organized by specialization:

### Course Categories

```mermaid
graph TB
    subgraph "Course Categories in README.md:123-259"
        A["LLM Basics and Foundations<br/>Lines 125-160"]
        B["Building LLM Applications<br/>Lines 161-191"]
        C["Prompt Engineering, RAG and Fine-Tuning<br/>Lines 193-220"]
        D["Evaluation<br/>Lines 221-227"]
        E["Multimodal<br/>Lines 228-235"]
        F["Agents<br/>Lines 236-250"]
    end
    
    A --> A1["ETH Zurich Large Language Models"]
    A --> A2["Stanford CS324"]
    A --> A3["Huggingface Transformers course"]
    
    B --> B1["Udacity LLMOps"]
    B --> B2["Full Stack LLM Bootcamp"]
    B --> B3["DeepLearning.AI courses"]
    
    C --> C1["LangChain & Vector Databases"]
    C --> C2["Finetuning Large Language Models"]
    C --> C3["ChatGPT Prompt Engineering"]
    
    F --> F1["Building RAG Agents with LLMs"]
    F --> F2["AI Agents in LangGraph"]
    F --> F3["Multi AI Agent Systems"]
```

Sources: [README.md:123-259]()

## Learning Progression Flow

The repository provides multiple entry points and progression paths based on learner needs and time availability:

```mermaid
flowchart TD
    START["Repository Entry Point<br/>README.md"] --> ASSESS{Learning Goals Assessment}
    
    ASSESS --> |"Complete beginner"| GENIUS["Generative AI Genius 2024<br/>free_courses/generative_ai_genius/"]
    ASSESS --> |"Technical implementation"| MASTERY["Applied LLMs Mastery 2024<br/>free_courses/Applied_LLMs_Mastery_2024/"]
    ASSESS --> |"Quick foundations"| ROADMAP["5-day LLM Foundations<br/>resources/genai_roadmap.md"]
    ASSESS --> |"Specific skills"| FOCUSED["Focused Roadmaps"]
    ASSESS --> |"Hands-on practice"| PROJECTS["60+ AI Projects<br/>projects/"]
    ASSESS --> |"External courses"| EXTERNAL["90+ Course Catalog<br/>README.md:123-259"]
    
    FOCUSED --> AGENTS["Agents Roadmap<br/>resources/agents_roadmap.md"]
    FOCUSED --> RAG["RAG Roadmap<br/>resources/RAG_roadmap.md"]
    
    GENIUS --> |"After completion"| MASTERY
    ROADMAP --> |"Deep dive"| MASTERY
    MASTERY --> |"Specialization"| FOCUSED
    
    PROJECTS --> INTERVIEW["Interview Preparation<br/>interview_prep/"]
    MASTERY --> INTERVIEW
    
    subgraph "Supporting Resources"
        TOOLS["AI Tools List<br/>resources/our_favourite_ai_tools.md"]
        PAPERS["Research Papers<br/>Monthly updates"]
        GUIDES["Specialized Guides<br/>agents_101_guide.md, mm_llms_guide.md"]
    end
    
    MASTERY -.-> TOOLS
    FOCUSED -.-> GUIDES
    EXTERNAL -.-> PAPERS
```

Sources: [README.md:1-342](), [README.md:27-41]()

## Resource Integration Points

The learning resources are interconnected through several integration mechanisms:

### Cross-Reference System

| Resource Type | Integration Method | File References |
|---------------|-------------------|-----------------|
| Roadmaps | Link to detailed courses | `genai_roadmap.md` → Applied LLMs Mastery |
| Projects | Reference course concepts | Project descriptions → course modules |
| Tools | Support course exercises | `our_favourite_ai_tools.md` |
| Research | Update course content | Monthly paper lists → course updates |

### Announcement System

The repository uses a centralized announcement system to highlight new resources and updates:

```mermaid
graph LR
    ANNOUNCE["README.md:27-41<br/>Announcements Section"] --> ROADMAPS["New Roadmaps"]
    ANNOUNCE --> COURSES["Course Updates"]
    ANNOUNCE --> PROJECTS["Project Additions"]
    ANNOUNCE --> RESEARCH["Research Updates"]
    
    ROADMAPS --> R1["5-day LLM foundations roadmap"]
    ROADMAPS --> R2["5-day LLM agents roadmap"] 
    ROADMAPS --> R3["3-day RAG roadmap"]
    
    COURSES --> C1["Applied LLMs Mastery full content release"]
    COURSES --> C2["Generative AI Genius 2024"]
    
    PROJECTS --> P1["60+ AI Projects"]
    PROJECTS --> P2["Interview Questions"]
```

Sources: [README.md:27-41]()

This learning resource ecosystem provides a comprehensive foundation for mastering Generative AI, with clear progression paths from beginner concepts to advanced implementation and production deployment.

---

