<!-- source: DeepWiki mcp.deepwiki.com · repo enescingoz/awesome-n8n-templates · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [img/n8n.png](img/n8n.png)
- [llms.txt](llms.txt)

</details>



This document provides an overview of the **awesome-n8n-templates** repository, a curated collection of n8n workflow automation templates with extensive AI integrations. The repository serves as a centralized hub for discovering and implementing ready-made automation workflows across multiple platforms and services, covering 280+ templates across 18 categories with 400+ integrations.

For details on importing and using these templates, see [Getting Started](#1.1). For information on how the repository is organized and maintained, see [Repository Structure](#1.2).

## Repository Purpose and Scope

The awesome-n8n-templates repository contains over 280 JSON workflow files organized into platform-specific categories. A significant majority of these templates feature AI integrations through services like OpenAI, Google Gemini, and Anthropic Claude. The repository focuses on providing production-ready automation templates that would otherwise require significant technical expertise to develop from scratch.

**Key Characteristics:**
- **AI-First Approach**: Extensive support for OpenAI GPT-4, Anthropic Claude, Google Gemini, DeepSeek R1, Mistral AI, and LangChain [README.md:97-98]().
- **Platform Diversity**: Spans Gmail, Telegram, Google Drive, WordPress, Discord, Slack, Notion, Airtable, and dozens more [README.md:96-97]().
- **Production-Ready**: Includes sophisticated patterns like RAG pipelines, memory management, and multi-modal AI processing [README.md:98-99]().
- **Open-Source and Self-hostable**: Built for the n8n platform, allowing full control over data and infrastructure [README.md:80-86]().

Sources: [README.md:1-13](), [README.md:92-101](), [docs/index.md:7-30]()

## Repository Architecture Overview

The repository is structured to facilitate easy navigation through categories and multi-language support.

```mermaid
graph TB
    subgraph "Repository_Root"
        README["README.md"]
        README_ZH["README-zh.md"] 
        LLMS["llms.txt"]
        DOCS["docs/ (Jekyll Site)"]
    end
    
    subgraph "Template_Categories"
        GMAIL["Gmail_and_Email_Automation/"]
        TELEGRAM["Telegram/"]
        GDRIVE["Google_Drive_and_Google_Sheets/"]
        WORDPRESS["WordPress/"]
        PDF["PDF_and_Document_Processing/"]
        DATABASE["Database_and_Storage/"]
        DEVOPS["devops/"]
        AIRTABLE["Airtable/"]
        NOTION["Notion/"]
        OPENAI_LLM["OpenAI_and_LLMs/"]
        AI_RESEARCH["AI_Research_RAG_and_Data_Analysis/"]
    end
    
    subgraph "Workflow_Entities"
        JSON_FILE["*.json workflow files"]
        CREDENTIALS["Credential Configurations"]
    end
    
    README --> GMAIL
    README --> TELEGRAM
    README --> OPENAI_LLM
    
    GMAIL --> JSON_FILE
    TELEGRAM --> JSON_FILE
    OPENAI_LLM --> JSON_FILE
    
    JSON_FILE -.-> CREDENTIALS
```

**Directory Structure Mapping**

| Category | Directory Path | Template Count |
|----------|---------------|----------------|
| Email Automation | `Gmail_and_Email_Automation/` | 9 templates [llms.txt:11-11]() |
| Telegram Bots | `Telegram/` | 17 templates [llms.txt:12-12]() |
| AI Research & RAG | `AI_Research_RAG_and_Data_Analysis/` | 35+ templates [llms.txt:27-27]() |
| Google Workspace | `Google_Drive_and_Google_Sheets/` | 13 templates [llms.txt:13-13]() |
| OpenAI & LLMs | `OpenAI_and_LLMs/` | 17+ templates [llms.txt:22-22]() |
| DevOps | `devops/` | 2 templates [llms.txt:18-18]() |

Sources: [README.md:41-59](), [llms.txt:9-27](), [docs/index.md:58-160]()

## AI Integration Ecosystem

The repository bridges high-level automation needs with specific AI models and n8n nodes.

```mermaid
graph LR
    subgraph "AI_Providers_and_Nodes"
        OPENAI_NODE["OpenAI Chat Model"]
        GEMINI_NODE["Google Gemini Node"]
        LANGCHAIN_NODE["LangChain Agent"]
        OLLAMA_NODE["Ollama (Local LLM)"]
    end
    
    subgraph "Workflow_Entities"
        EMAIL_AI["Auto-label incoming Gmail messages.json"]
        TELEGRAM_AI["Agentic Telegram AI bot with LangChain.json"]
        BLOG_WRITER["AI Blog Writer Pipeline with Ollama.json"]
        RAG_GDRIVE["RAG Chatbot for Company Documents.json"]
    end
    
    subgraph "Integration_Patterns"
        CLASSIFY["Classification"]
        AGENTIC["Agentic Workflows"]
        RAG["Retrieval Augmented Generation"]
        LOCAL_AI["Local Inference"]
    end
    
    OPENAI_NODE --> EMAIL_AI
    LANGCHAIN_NODE --> TELEGRAM_AI
    OLLAMA_NODE --> BLOG_WRITER
    GEMINI_NODE --> RAG_GDRIVE
    
    EMAIL_AI --> CLASSIFY
    TELEGRAM_AI --> AGENTIC
    BLOG_WRITER --> LOCAL_AI
    RAG_GDRIVE --> RAG
```

**AI Integration Statistics**

| AI Service | Integration Type | Key Capabilities |
|------------|------------------|------------------|
| OpenAI | Cloud API | GPT-4, Fine-tuning, Assistants [README.md:97-98]() |
| Google Gemini | Cloud API | Multimodal Vision, RAG [README.md:97-98]() |
| LangChain | n8n Nodes | Memory, Agents, Vector Stores [README.md:85-85]() |
| Ollama | Local LLM | Private, local blog/content generation [README.md:97-97]() |
| DeepSeek | Cloud API | R1 reasoning models for content [README.md:97-97]() |

Sources: [README.md:80-101](), [llms.txt:3-27]()

## Template Distribution and Categories

The repository categorizes workflows to serve different organizational departments and technical use cases.

```mermaid
sankey-beta
    "Total_Templates,280"
    "Communication,48"
    "Data_Productivity,33"
    "Content_Management,27"
    "AI_Research_RAG,39"
    "Other_Integrations,133"
    
    "Communication" --> "Gmail_Email,9"
    "Communication" --> "Telegram,18" 
    "Communication" --> "Slack,9"
    "Communication" --> "WhatsApp,4"
    "Communication" --> "Discord,3"
    
    "Data_Productivity" --> "Google_Workspace,13"
    "Data_Productivity" --> "Airtable,5"
    "Data_Productivity" --> "Notion,10"
    "Data_Productivity" --> "Database,5"
    
    "Content_Management" --> "WordPress,6"
    "Content_Management" --> "PDF_Processing,11"
    "Content_Management" --> "Social_Media,10"
```

**Template Categorization Patterns**

Each template follows a standardized documentation format in the `README.md` and multilingual variants:

- **Title**: Descriptive name (e.g., "Auto-label incoming Gmail messages with AI nodes") [README-zh.md:117-117]().
- **Description**: Summary of functionality and nodes used [README-zh.md:117-117]().
- **Department**: Target function (e.g., Operations, Executive, Security, Support) [README-zh.md:117-122]().
- **Link**: Direct path to the `.json` file for import [README-zh.md:117-117]().

Sources: [README.md:41-59](), [llms.txt:9-27](), [docs/index.md:58-160]()

## Quality Assurance and Community Infrastructure

The repository is more than just a collection of files; it includes infrastructure for maintenance and community growth.

- **Multilingual Support**: READMEs provided in 10+ languages including Chinese, German, French, Spanish, and more [README.md:18-18]().
- **Jekyll Website**: A documentation site hosted at `docs/` for easier browsing [docs/index.md:1-5]() using GitHub Pages.
- **LLM-Friendly**: Includes `llms.txt` to help AI assistants understand and navigate the repository [llms.txt:1-3]().
- **Community Standards**: Includes a `CONTRIBUTING.md` for submissions, `LICENSE` (CC-BY-4.0), and `CITATION.cff` for academic use [README.md:12-12](), [llms.txt:47-51]().

For details on how these components are organized, see [Repository Structure](#1.2).

Sources: [README.md:12-18](), [llms.txt:37-51](), [docs/index.md:1-5]()

---

