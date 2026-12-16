# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-de.md](README-de.md)
- [README-es.md](README-es.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)

</details>



This document provides a practical guide for importing and using n8n workflow automation templates from the `awesome-n8n-templates` repository. It covers the basic workflow import process, template structure, and essential setup requirements for getting started with these ready-made automation solutions.

The repository contains over 280 templates [README.md:94]() across 18 categories [README.md:94](), integrating with 400+ platforms [docs/index.md:27-29]().

## Prerequisites and Setup

Before using any workflow templates from this repository, you need a running n8n instance. The templates are designed for [n8n](https://n8n.partnerlinks.io/h1pwwf5m4toe), an open-source workflow automation platform that connects different services and APIs [README.md:70]().

### Required Setup
- **n8n Installation**: Either a self-hosted n8n instance or an n8n Cloud account [README.md:86]().
- **API Credentials**: Most templates require API keys for external services such as OpenAI, Google, or Telegram [README.md:73]().
- **Node Modules**: Ensure your n8n instance has the required nodes installed; modern n8n versions include 400+ built-in integrations [README.md:83]().

### Template Import Process

The following diagram illustrates the flow from discovering a template in the repository to activating it within an n8n instance.

**Workflow Import Data Flow**

```mermaid
flowchart TD
    A["Repository Browser (GitHub/Docs)"] --> B["Select .json Template File"]
    B --> C["Download/Copy JSON Content"]
    C --> D["n8n Instance: Workflows > Import from File"]
    D --> E["Configure Node Credentials"]
    E --> F["Manual Test Execution"]
    F --> G["Activate Workflow (Toggle ON)"]
    
    subgraph "Source Categories"
      H["Gmail_and_Email_Automation/"]
      I["Telegram/"]
      J["OpenAI_and_LLMs/"]
      K["AI_Research_RAG/"]
    end
    
    H --> B
    I --> B
    J --> B
    K --> B
```

Sources: [README.md:68-74](), [docs/index.md:34-40]()

## Template Structure and Format

All workflow templates in this repository are stored as JSON files containing n8n workflow definitions [README.md:71](). Each template includes node configurations, connection mappings (edges), and metadata required for workflow execution.

### File Organization Pattern

The repository organizes templates into directories based on the primary service or functional use case.

**Repository Directory Structure**

```mermaid
graph TD
    ROOT["awesome-n8n-templates/"] --> GMAIL["Gmail_and_Email_Automation/"]
    ROOT --> TG["Telegram/"]
    ROOT --> GD["Google_Drive_and_Google_Sheets/"]
    ROOT --> AI["OpenAI_and_LLMs/"]
    ROOT --> RAG["AI_Research_RAG_and_Data_Analysis/"]
    ROOT --> DEV["DevOps_Server_Automation/"]
    
    GMAIL --> G1["Auto-label incoming Gmail messages.json"]
    TG --> T1["Agentic Telegram AI bot with LangChain.json"]
    GD --> D1["RAG Chatbot for Company Documents.json"]
    DEV --> DV1["linux-update-via-webhook.json"]
```

Sources: [README.md:41-59](), [docs/index.md:58-160]()

### Template Import Technical Workflow

The standard process for importing and configuring templates involves several key steps that bridge the static JSON file to an executable n8n process.

**JSON to Execution Sequence**

```mermaid
sequenceDiagram
    participant U as "User"
    participant R as "GitHub Repository"
    participant N as "n8n Workflow Editor"
    participant E as "n8n Execution Engine"
    participant S as "External API (e.g., OpenAI/Gmail)"
    
    U->>R: Download [filename].json
    U->>N: Workflows -> Import from File
    N->>N: Parse JSON Nodes & Connections
    N->>U: Highlight 'Missing Credentials' (Orange Icons)
    U->>N: Select/Create Credential Object
    N->>E: Save Workflow State
    U->>E: Click 'Execute Workflow'
    E->>S: API Request with Auth Headers
    S-->>E: Data Response
    E-->>N: Visual UI Update (Success/Error)
```

Sources: [README.md:70-74](), [docs/index.md:36-40]()

## Basic Template Usage

### Step 1: Template Selection

Choosing the right template depends on your target platform and complexity requirements. Templates range from simple one-node triggers to complex agentic RAG (Retrieval-Augmented Generation) pipelines.

| Use Case | Example Template | Key Nodes Involved |
| :--- | :--- | :--- |
| **Email AI** | `Auto-label incoming Gmail messages with AI nodes` | `Gmail Trigger`, `OpenAI`, `Gmail Node` |
| **Telegram Bot** | `Agentic Telegram AI bot with LangChain nodes` | `Telegram Trigger`, `AI Agent`, `LangChain` |
| **Server Ops** | `linux-update-via-webhook.json` | `Webhook`, `SSH` |
| **RAG/Search** | `Open Deep Research` | `HTTP Request`, `AI Agent`, `Vector Store` |

Sources: [README.md:117-124](), [README.md:142-150](), [README.md:331-332](), [docs/index.md:157-160]()

### Step 2: Credential Configuration

Once imported, nodes that interact with external services will show a warning until credentials are provided [README.md:73]().
- **AI Models**: Requires API keys for `OpenAI`, `Anthropic (Claude)`, `Google (Gemini)`, or `DeepSeek` [README.md:97]().
- **Google Workspace**: Requires OAuth2 credentials or Service Account JSON for `Google Drive` and `Google Sheets` [README.md:96]().
- **Messaging**: Requires `Telegram Bot Token`, `Slack OAuth`, or `Discord Bot Token` [README.md:96]().

### Step 3: Activation and Monitoring

1. **Test Execution**: Use the "Execute Workflow" button to run a single pass and verify data flow.
2. **Trigger Setup**: Ensure the Trigger node (e.g., `Webhook`, `Schedule`, or `On Message`) is correctly configured.
3. **Activation**: Toggle the workflow to **Active** to allow it to run automatically in the background [README.md:74]().

## Template Categories Overview

The repository is divided into 18 functional categories [README.md:94]():

1.  **AI & LLMs**: OpenAI, Claude, Gemini, and LangChain agents [README.md:53]().
2.  **Communication**: Gmail, Telegram, WhatsApp, Slack, and Discord [README.md:42-52]().
3.  **Data & Productivity**: Google Sheets, Airtable, Notion, and SQL Databases [README.md:44-51]().
4.  **Content & Marketing**: WordPress, Social Media (Instagram/Twitter), and PDF Processing [README.md:45-55]().
5.  **Infrastructure**: DevOps, Server Automation, and Webhooks [README.md:49]().
6.  **Advanced AI**: RAG Pipelines, Deep Research, and Data Analysis [README.md:58]().

Sources: [README.md:41-59](), [docs/index.md:58-160]()

## Next Steps

After successfully importing your first template:

- **Customization**: Modify the prompts in AI nodes or change the filters in data nodes to suit your specific business logic.
- **Scaling**: Use the `DevOps` templates to manage n8n or server updates [README.md:49]().
- **Contributing**: If you improve a template, consider contributing back via a Pull Request [README.md:61]().

Sources: [README.md:61-63](), [README.md:74]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README-ar.md](README-ar.md)
- [README-fr.md](README-fr.md)
- [README-hi.md](README-hi.md)
- [README-id.md](README-id.md)
- [README-it.md](README-it.md)
- [README-ja.md](README-ja.md)
- [README-ko.md](README-ko.md)
- [README-pt.md](README-pt.md)
- [README-ru.md](README-ru.md)
- [README-tr.md](README-tr.md)
- [docs/404.md](docs/404.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_includes/head-custom.html](docs/_includes/head-custom.html)
- [docs/_layouts/default.html](docs/_layouts/default.html)
- [docs/robots.txt](docs/robots.txt)

</details>



This document describes the organizational structure of the awesome-n8n-templates repository, including the directory layout, the multilingual README system, the docs/ Jekyll infrastructure, and the quality assurance systems.

## Purpose and Directory Organization

The repository employs a hierarchical directory structure that organizes 280+ workflow templates by platform and use case, supported by a specialized infrastructure for documentation and automated validation.

### Repository Layout Overview

```mermaid
graph TD
    ROOT["/"]
    DOCS["docs/"]
    IMG["img/"]
    LIB["lib/"]
    GITHUB[".github/"]
    README_EN["README.md"]
    README_MULTI["README-[lang].md"]
    LICENSE["LICENSE"]
    CITATION["CITATION.cff"]
    CONTRIBUTING["CONTRIBUTING.md"]

    ROOT --> DOCS
    ROOT --> IMG
    ROOT --> LIB
    ROOT --> GITHUB
    ROOT --> README_EN
    ROOT --> README_MULTI
    ROOT --> LICENSE
    ROOT --> CITATION
    ROOT --> CONTRIBUTING

    DOCS --> CONFIG["_config.yml"]
    DOCS --> LAYOUTS["_layouts/default.html"]
    DOCS --> INCLUDES["_includes/head-custom.html"]

    GITHUB --> GH_WORKFLOWS[".github/workflows/"]
    GH_WORKFLOWS --> VALIDATE["validate-workflows.yml"]

    subgraph "Workflow Categories"
        GMAIL["Gmail_and_Email_Automation/"]
        TELEGRAM["Telegram/"]
        GDRIVE["Google_Drive_and_Google_Sheets/"]
        WORDPRESS["WordPress/"]
        PDF["PDF_and_Document_Processing/"]
        AI_RESEARCH["AI_Research_RAG_and_Data_Analysis/"]
    end

    ROOT --> GMAIL
    ROOT --> TELEGRAM
    ROOT --> GDRIVE
    ROOT --> WORDPRESS
    ROOT --> PDF
    ROOT --> AI_RESEARCH
```

Sources: [README.md:1-340](), [CITATION.cff:1-26](), [LICENSE:1-35]()

### Multilingual README System

The repository features a robust multilingual system covering 10+ languages. Each language has a dedicated `README-[lang].md` file that translates the template catalog, quick start guides, and repository statistics.

| Language | File Path | Scope |
|----------|-----------|-------|
| English | `README.md` | Primary documentation and main entry point. |
| French | `README-fr.md` | Full translation including 18 categories. [README-fr.md:1-98]() |
| Japanese | `README-ja.md` | Full translation including department classification. [README-ja.md:1-122]() |
| Korean | `README-ko.md` | Full translation with Korean-specific links. [README-ko.md:1-123]() |
| Portuguese | `README-pt.md` | Full translation for the Lusophone community. [README-pt.md:1-105]() |
| Turkish | `README-tr.md` | Full translation for the Turkish community. [README-tr.md:1-105]() |
| Arabic | `README-ar.md` | RTL support and full translation. [README-ar.md:1-115]() |
| Hindi | `README-hi.md` | Full translation for the Hindi-speaking community. [README-hi.md:1-105]() |
| Russian | `README-ru.md` | Full translation for the Russian community. [README-ru.md:1-102]() |
| Indonesian| `README-id.md` | Full translation for the Indonesian community. [README-id.md:1-105]() |
| Italian | `README-it.md` | Full translation for the Italian community. [README-it.md:1-105]() |

Sources: [README-fr.md:18-19](), [README-ja.md:18-19](), [README-ko.md:18-19](), [README-pt.md:18-19]()

## Documentation Infrastructure (docs/)

The `docs/` directory contains the Jekyll-based website infrastructure used for GitHub Pages. This system automates the presentation of the awesome-list in a web-friendly format.

### Jekyll Components
- **Configuration**: `_config.yml` manages site-wide variables, sitemap generation via `jekyll-sitemap`, and SEO optimization via `jekyll-seo-tag`.
- **Layouts**: `_layouts/default.html` defines the master template for all generated pages.
- **Customization**: `_includes/head-custom.html` allows for injecting custom CSS or scripts into the `<head>` of the site.
- **Search Engine Optimization**: `robots.txt` and `404.md` provide standard web infrastructure for crawling and error handling.

Sources: [docs/_config.yml:1-50](), [docs/_layouts/default.html:1-30](), [docs/robots.txt:1-5]()

## Quality Assurance & Metadata

### Legal and Academic Infrastructure
- **LICENSE**: The repository is licensed under **Creative Commons Attribution 4.0 International (CC-BY-4.0)**, allowing for sharing and adaptation with proper credit. [LICENSE:1-35]()
- **CITATION.cff**: Provides a machine-readable `cff-version: 1.2.0` file to facilitate academic and technical citations of the dataset. [CITATION.cff:1-26]()
- **CONTRIBUTING.md**: Defines the standards for submitting new templates, including JSON validation and naming conventions.

### Automated Validation Pipeline

The repository implements a CI/CD pipeline using GitHub Actions to ensure workflow integrity.

```mermaid
graph LR
    TRIGGER["GitHub Event Trigger"]
    CHECKOUT["actions/checkout@v4"]
    PYTHON["actions/setup-python@v5"]
    DEPS["Install Dependencies"]
    VALIDATE["n8n-validate"]
    VISUALIZE["n8n-visualize"]
    ARTIFACTS["Upload Artifacts"]
    COMMENT["PR Comment"]
    
    TRIGGER --> CHECKOUT
    CHECKOUT --> PYTHON
    PYTHON --> DEPS
    DEPS --> VALIDATE
    VALIDATE --> VISUALIZE
    VISUALIZE --> ARTIFACTS
    VALIDATE --> COMMENT
    
    LIB_DIR["lib/requirements.txt"]
    VALIDATOR["n8n-validate command"]
    VIS_GEN["n8n-visualize command"]
    
    DEPS --> LIB_DIR
    VALIDATE --> VALIDATOR
    VISUALIZE --> VIS_GEN
```

Sources: [.github/workflows/validate-workflows.yml:1-134]()

### Validation Components
- **Discovery**: The pipeline uses `find .. -type f -name '*.json'` to locate templates, excluding `node_modules` and `.git`. [.github/workflows/validate-workflows.yml:52-54]()
- **Execution**: The `lib/` directory contains the Python tools required for validation. Dependencies are installed via `pip install -e .` from the `lib` folder. [.github/workflows/validate-workflows.yml:29]()
- **Visualization**: Valid workflows are automatically converted to PNG images using the `n8n-visualize` command. [.github/workflows/validate-workflows.yml:57-61]()
- **Reporting**: For Pull Requests, a `github-script@v7` summarizes the results, including the number of valid/invalid files and links to visualizations. [.github/workflows/validate-workflows.yml:81-133]()

Sources: [.github/workflows/validate-workflows.yml:1-134]()

---

# Page: Communication Automation Templates

# Communication Automation Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/discord.md](docs/categories/discord.md)
- [docs/categories/gmail-email-automation.md](docs/categories/gmail-email-automation.md)
- [docs/categories/telegram-bots.md](docs/categories/telegram-bots.md)
- [docs/categories/whatsapp.md](docs/categories/whatsapp.md)

</details>



This document covers the communication automation workflows within the n8n templates repository, focusing on messaging platforms, email systems, and AI-powered communication tools. These templates enable automated interactions across various communication channels including email, instant messaging, social platforms, and team collaboration tools.

For AI integration patterns across all template categories, see [AI Integration Patterns](#5). For data platform integrations that support communication workflows, see [Data & Productivity Platforms](#3).

## Communication Platform Architecture

The communication automation templates are organized around major platform categories, each supporting AI-enhanced workflows for automated message processing, content generation, and intelligent routing.

**Communication Flow and Integration Map**
```mermaid
graph TB
    subgraph "Email Systems"
        Gmail["Gmail API Integration"]
        Outlook["Microsoft Outlook"]
        IMAP["IMAP Protocols"]
    end
    
    subgraph "Instant Messaging"
        Telegram["Telegram Bot API"]
        WhatsApp["WhatsApp Business API"]
        Discord["Discord Bot Framework"]
    end
    
    subgraph "Team Collaboration"
        Slack["Slack Bot API"]
        Teams["Microsoft Teams"]
        Mattermost["Mattermost Integration"]
    end
    
    subgraph "AI Processing Layer"
        OpenAI["OpenAI GPT Models"]
        Gemini["Google Gemini"]
        LangChain["LangChain Agents"]
        MistralAI["MistralAI Models"]
    end
    
    subgraph "n8n Workflow Engine"
        Webhooks["Webhook Triggers"]
        Polling["Polling Triggers"]
        EventProcessing["Event Processing"]
        ResponseGeneration["Response Generation"]
    end
    
    Gmail --> Webhooks
    Outlook --> Polling
    IMAP --> Polling
    
    Telegram --> Webhooks
    WhatsApp --> Webhooks
    Discord --> Webhooks
    
    Slack --> Webhooks
    Teams --> Polling
    Mattermost --> Webhooks
    
    Webhooks --> EventProcessing
    Polling --> EventProcessing
    EventProcessing --> OpenAI
    EventProcessing --> Gemini
    EventProcessing --> LangChain
    EventProcessing --> MistralAI
    
    OpenAI --> ResponseGeneration
    Gemini --> ResponseGeneration
    LangChain --> ResponseGeneration
    MistralAI --> ResponseGeneration
```
Sources: [README.md:42-59](), [README.md:96-97]()

## AI-Enhanced Communication Workflow Patterns

Communication templates implement consistent AI integration patterns for message analysis, content generation, and automated responses across different platforms.

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Input Processing"
        MessageTrigger["'n8n-nodes-base.gmailTrigger'"]
        ContentExtraction["'n8n-nodes-base.htmlExtract'"]
        ContextAnalysis["'n8n-nodes-base.set'"]
    end
    
    subgraph "AI Processing Nodes"
        OpenAI_Chat["'n8n-nodes-base.openAi'"]
        OpenAI_Assistant["'n8n-nodes-base.openAi' (Assistant Mode)"]
        Gemini_Pro["'n8n-nodes-base.googleGemini'"]
        LangChain_Agent["'n8n-nodes-langchain.agent'"]
    end
    
    subgraph "Response Generation"
        TextGeneration["'n8n-nodes-base.httpRequest'"]
        ImageGeneration["'n8n-nodes-base.dallE'"]
    end
    
    subgraph "Output Delivery"
        PlatformAPI["'n8n-nodes-base.telegram'"]
        DraftCreation["'n8n-nodes-base.gmail' (Create Draft)"]
    end
    
    MessageTrigger --> ContentExtraction
    ContentExtraction --> ContextAnalysis
    ContextAnalysis --> OpenAI_Chat
    ContextAnalysis --> OpenAI_Assistant
    ContextAnalysis --> Gemini_Pro
    ContextAnalysis --> LangChain_Agent
    
    OpenAI_Chat --> TextGeneration
    OpenAI_Assistant --> TextGeneration
    Gemini_Pro --> TextGeneration
    LangChain_Agent --> TextGeneration
    
    TextGeneration --> PlatformAPI
    TextGeneration --> DraftCreation
```
Sources: [docs/categories/gmail-email-automation.md:19-21](), [docs/categories/telegram-bots.md:19-27]()

## Email Automation Systems

Email automation templates provide AI-powered message processing, categorization, and response generation across Gmail and Microsoft Outlook platforms. These systems handle tasks ranging from simple labeling to complex phishing detection using ChatGPT Vision.

For details, see [Email Automation Systems](#2.1).

### Gmail Integration Templates
| Template | AI Features |
|----------|-------------|
| Auto-label incoming Gmail messages | Content analysis, label suggestion |
| Basic Automatic Gmail Email Labelling | OpenAI content classification |
| Compose reply draft with OpenAI Assistant | Draft generation, context awareness |
| Analyze Suspicious Email Contents | Security analysis, threat detection |

Sources: [docs/categories/gmail-email-automation.md:17-27]()

## Telegram Bot Templates

Telegram templates implement sophisticated AI agents with memory management, tool integration, and multi-modal processing capabilities (voice-to-text, PDF chat, image analysis).

For details, see [Telegram Bot Templates](#2.2).

**Telegram Agent Entity Mapping**
```mermaid
graph TB
    subgraph "Telegram_Interface"
        Webhook["'n8n-nodes-base.telegramTrigger'"]
        Sender["'n8n-nodes-base.telegram'"]
    end
    
    subgraph "AI_Logic_Entities"
        Agent["'n8n-nodes-langchain.agent'"]
        Memory["'n8n-nodes-langchain.memorySupabase'"]
        Tool["'n8n-nodes-langchain.toolCalculator'"]
    end
    
    Webhook --> Agent
    Agent --> Memory
    Agent --> Tool
    Agent --> Sender
```
Sources: [docs/categories/telegram-bots.md:19-29]()

## Discord Integration

Discord automation focuses on community management and content sharing with AI-powered moderation and content enhancement, such as YouTube summaries and automated comic translations.

For details, see [Discord Integration](#2.3).

Sources: [docs/categories/discord.md:17-21]()

## Other Messaging Platforms

This section covers automation for WhatsApp and Slack, including RAG (Retrieval-Augmented Generation) chatbots for customer service and AI-powered ticketing systems.

For details, see [Other Messaging Platforms](#2.4).

### WhatsApp Business Integration
WhatsApp templates provide enterprise-grade conversational AI with RAG capabilities for business applications, including sales meeting preparation.
Sources: [docs/categories/whatsapp.md:17-22]()

### Slack Team Collaboration
Slack integrations focus on enterprise workflow automation with AI-powered analysis and notification systems, including Google Gemini integration.
Sources: [README.md:181-188]()

## Advanced Communication Features

### Memory and Context Management
Several templates implement persistent memory systems for maintaining conversation context across sessions, primarily using Supabase or Redis integrations.
Sources: [docs/categories/telegram-bots.md:29-36]()

### Multi-Language Support
Communication templates support international deployments with comprehensive language processing, such as 55-language audio translation and Arabic storytelling.
Sources: [docs/categories/telegram-bots.md:20-35]()

### Security and Moderation
AI-powered security features include phishing detection via ChatGPT Vision and toxic language moderation in Telegram chats.
Sources: [docs/categories/gmail-email-automation.md:22-23](), [docs/categories/telegram-bots.md:34]()

---

# Page: Email Automation Systems

# Email Automation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json](Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json)
- [Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json](Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json)
- [Gmail_and_Email_Automation/LeadPilot Lite - AI Cold Email Writer.json](Gmail_and_Email_Automation/LeadPilot Lite - AI Cold Email Writer.json)
- [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json](Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json)
- [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json](OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json)
- [docs/categories/gmail-email-automation.md](docs/categories/gmail-email-automation.md)

</details>



## Purpose and Scope

This document covers the email automation workflow templates in the repository that enable intelligent processing, classification, and response generation for email systems. These workflows primarily focus on Gmail, Outlook, and IMAP integration with AI-powered capabilities including automated labeling, content analysis, phishing detection with vision models, and cold email generation.

For broader AI integration patterns, see [AI Model Integration](). For local LLM implementations, see [AI Model Integration]().

## System Architecture Overview

The email automation ecosystem bridges communication platforms with Large Language Models (LLMs) and local inference engines like Ollama.

**Email Automation System Architecture**
```mermaid
graph TB
    subgraph "Email_Sources" 
        GmailTrigger["n8n-nodes-base.gmailTrigger"]
        IMAPRead["n8n-nodes-base.emailReadImap"]
        WebhookLead["n8n-nodes-base.webhook"]
    end
    
    subgraph "Processing_Logic"
        Classifier["InboxZero Lite / AI Email Classifier"]
        AutoResponder["AI Email Auto-Responder (Ollama)"]
        LeadPilot["LeadPilot Lite - AI Cold Email Writer"]
        PhishingScanner["Analyze Suspicious Email Contents with ChatGPT Vision"]
    end
    
    subgraph "AI_Engines"
        OpenAI["n8n-nodes-base.openAi (GPT-4o-mini)"]
        Ollama["n8n-nodes-base.httpRequest (Ollama API)"]
    end
    
    subgraph "Storage_and_Action"
        GoogleSheets["n8n-nodes-base.googleSheets"]
        GmailAction["n8n-nodes-base.gmail"]
        ReviewNode["n8n-nodes-base.set (Prepare for Review)"]
    end
    
    GmailTrigger --> Classifier
    IMAPRead --> AutoResponder
    WebhookLead --> LeadPilot
    
    Classifier --> OpenAI
    AutoResponder --> Ollama
    LeadPilot --> OpenAI
    
    Classifier --> GoogleSheets
    LeadPilot --> GoogleSheets
    AutoResponder --> ReviewNode
```

Sources: [Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json:10-14](), [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:25-36](), [Gmail_and_Email_Automation/LeadPilot Lite - AI Cold Email Writer.json:11-17]()

## Core Email Processing Patterns

### AI-Powered Inbox Classification (InboxZero Lite)

The `InboxZero Lite` workflow provides a streamlined pattern for classifying incoming mail into categories like `urgent`, `important`, `informational`, or `spam`. It utilizes a specific data flow to ensure content is truncated for LLM token limits before processing.

1.  **Trigger**: `Gmail: New Email` polls for unread messages [Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json:10-15]().
2.  **Normalization**: A `Code` node `Parse Email` extracts `from`, `subject`, and `snippet` (limited to 500 characters) [Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json:17-25]().
3.  **Inference**: `AI: Classify` uses `gpt-4o-mini` with a system prompt requiring JSON output containing `category` and `summary` [Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json:26-51]().
4.  **Persistence**: Results are appended to a Google Sheet defined by the environment variable `INBOXZERO_SHEET_ID` [Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json:62-86]().

Sources: [Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json:1-111]()

### Local LLM Auto-Responder (Ollama)

For privacy-conscious environments, the `AI Email Auto-Responder (Ollama)` workflow executes classification and drafting locally.

**Ollama Email Pipeline**
```mermaid
flowchart TD
    subgraph "Ingestion"
        IMAP["Get Unread Emails (IMAP)"]
    end
    
    subgraph "Local_Inference_Ollama"
        Classify["1. Classify Email (Ollama)"]
        Filter["Filter Spam"]
        Draft["2. Draft Reply (Ollama)"]
    end
    
    subgraph "Output"
        Review["Prepare Draft for Review"]
    end
    
    IMAP --> Classify
    Classify --> Filter
    Filter -- "Not Spam" --> Draft
    Draft --> Review
```

The workflow interacts with the Ollama API at `http://localhost:11434/api/generate` [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:39-45](). It utilizes `llama3:8b` for both classification [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:42]() and draft generation [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:76]().

Sources: [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:1-143]()

## Sales and Outreach Automation

### LeadPilot Lite: Cold Email Generation

`LeadPilot Lite` is a specialized workflow for generating personalized outreach. Unlike standard auto-responders, it accepts lead data via webhook and generates a multi-step sequence.

*   **Input Schema**: Expects a JSON object with `leads` array containing `name`, `email`, `title`, and `company` [Gmail_and_Email_Automation/LeadPilot Lite - AI Cold Email Writer.json:20]().
*   **Context Injection**: Injects sender details (`senderName`, `senderValue`, `calendarLink`) from environment variables like `LEADPILOT_VALUE_PROP` [Gmail_and_Email_Automation/LeadPilot Lite - AI Cold Email Writer.json:20]().
*   **Sequence Generation**: The AI generates both a primary email (50-80 words) and a follow-up (30-50 words) to be sent 3 days later [Gmail_and_Email_Automation/LeadPilot Lite - AI Cold Email Writer.json:35]().
*   **Human-in-the-Loop**: Instead of auto-sending, it saves to a "Lite Pipeline" Google Sheet for manual review [Gmail_and_Email_Automation/LeadPilot Lite - AI Cold Email Writer.json:70-104]().

Sources: [Gmail_and_Email_Automation/LeadPilot Lite - AI Cold Email Writer.json:1-157]()

## Security and Content Moderation

### Suspicious Email Analysis

The system includes advanced security workflows that utilize multimodal AI for threat detection:

| Workflow | Method | Description |
|----------|--------|-------------|
| `Analyze & Sort Suspicious Email Contents with ChatGPT` | Textual Analysis | Classifies suspicious emails and generates summaries for security teams. |
| `Analyze Suspicious Email Contents with ChatGPT Vision` | Multimodal Vision | Analyzes screenshots of emails to detect visual phishing cues and header anomalies. |

Sources: [docs/categories/gmail-email-automation.md:22-23]()

## Implementation Considerations

### AI Node vs. HTTP Request

The repository demonstrates two primary patterns for AI integration:
1.  **Native AI Nodes**: Used for OpenAI integrations (e.g., `n8n-nodes-base.openAi`) which provide structured configuration for models like `gpt-4o-mini` [Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json:45-46]().
2.  **HTTP Request Nodes**: Used for local Ollama instances, calling the `/api/generate` endpoint with custom JSON bodies [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:39-50]().

### Data Flow and Parsing

A common pattern across these templates is the use of `Code` nodes to sanitize input and parse AI responses. For example, when Ollama returns a string, the `Parse Content JSON` node uses regex `/\s[\s\S]*\}/` to extract valid JSON from the LLM's conversational output [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:58-66]().

Sources: [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:59](), [Gmail_and_Email_Automation/InboxZero Lite - AI Email Classifier.json:18-24]()

---

# Page: Telegram Bot Templates

# Telegram Bot Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Telegram/Detect toxic language in Telegram messages.json](Telegram/Detect toxic language in Telegram messages.json)
- [Telegram/TeleBot_KnowledgeHub.json](Telegram/TeleBot_KnowledgeHub.json)
- [docs/categories/telegram-bots.md](docs/categories/telegram-bots.md)

</details>



This document covers the comprehensive collection of Telegram bot automation workflows available in the awesome-n8n-templates repository. These templates enable automated interactions, AI-powered responses, content moderation, and multi-modal communication through the Telegram platform using n8n workflow automation.

For broader communication automation across multiple platforms, see [Communication Automation Templates](#2). For AI integration patterns used across these templates, see [AI Integration Patterns](#5).

## Overview

The repository contains 18+ specialized Telegram bot templates that leverage n8n's workflow automation capabilities to create sophisticated chatbots and automation systems. These templates demonstrate integration patterns with various AI services, database systems, and external platforms while handling text, voice, image, and document interactions through Telegram's Bot API.

**Sources:** [docs/categories/telegram-bots.md:9-13](), [README.md:61-83]()

## Telegram Bot Architecture

### Core Workflow Components

```mermaid
graph TD
    TT["n8n-nodes-base.telegramTrigger"] --> MP["Message Processing"]
    MP --> AI["AI Service Integration"]
    AI --> TR["n8n-nodes-base.telegram"]
    
    subgraph "Input Handlers"
        TM["Text Messages"]
        VM["Voice Messages"] 
        IM["Image Messages"]
        DM["Document Messages"]
        CM["Command Messages"]
    end
    
    subgraph "AI Services"
        OAI["OpenAI/ChatGPT"]
        LC["@n8n/n8n-nodes-langchain.agent"]
        GP["n8n-nodes-base.googlePerspective"]
        GEM["Google Gemini"]
        GROQ["@n8n/n8n-nodes-langchain.lmChatGroq"]
    end
    
    subgraph "Storage & Memory"
        SB["Supabase"]
        PDF["@n8n/n8n-nodes-langchain.documentDefaultDataLoader"]
        VEC["@n8n/n8n-nodes-langchain.vectorStoreInMemory"]
    end
    
    TT --> TM
    TT --> VM
    TT --> IM
    TT --> DM
    TT --> CM
    
    AI --> OAI
    AI --> LC
    AI --> GP
    AI --> GEM
    AI --> GROQ
    
    MP --> SB
    MP --> PDF
    MP --> VEC
```

**Sources:** [Telegram/Detect toxic language in Telegram messages.json:1-149](), [Telegram/TeleBot_KnowledgeHub.json:1-253](), [docs/categories/telegram-bots.md:19-36]()

### Template Categories by Functionality

| Category | Templates | Primary Use Cases |
|----------|-----------|-------------------|
| **Conversational AI** | Agentic bot with LangChain, OpenAI GPT chat, AI Chatbot | Interactive conversations, Q&A, general assistance |
| **Content Generation** | Children's storytelling (Arabic/English), NeurochainAI integration | Creative content, educational material, media generation |
| **Multi-modal Processing** | Image analysis, Voice/Text assistant, Multi-modal messaging agent | Image recognition, voice transcription, mixed media handling |
| **Document Interaction** | Chat with PDF, Supabase memory integration, TeleBot KnowledgeHub | Document Q&A, knowledge base access, RAG testing |
| **Content Moderation** | Toxic language detection | Community management, safety enforcement |
| **Specialized Services** | Spotify integration, Recipe sharing, Audio translation | Entertainment, scheduling, language services |

**Sources:** [docs/categories/telegram-bots.md:19-36]()

## Key Integration Patterns

### AI Service Integration Architecture

```mermaid
graph LR
    subgraph "Telegram Bot Workflows"
        TriggerNode["n8n-nodes-base.telegramTrigger"]
        ProcessingNode["Message Processing"]
        ResponseNode["n8n-nodes-base.telegram"]
    end
    
    subgraph "AI Integration Layer"
        OpenAINode["OpenAI"]
        LangChainNode["@n8n/n8n-nodes-langchain.agent"] 
        PerspectiveNode["n8n-nodes-base.googlePerspective"]
        GroqNode["@n8n/n8n-nodes-langchain.lmChatGroq"]
    end
    
    subgraph "Data Persistence & Context"
        SupabaseNode["Supabase"]
        VectorStore["@n8n/n8n-nodes-langchain.vectorStoreInMemory"]
        TextSplitter["@n8n/n8n-nodes-langchain.textSplitterRecursiveCharacterTextSplitter"]
    end
    
    TriggerNode --> ProcessingNode
    ProcessingNode --> OpenAINode
    ProcessingNode --> LangChainNode
    ProcessingNode --> PerspectiveNode
    ProcessingNode --> GroqNode
    
    OpenAINode --> SupabaseNode
    LangChainNode --> VectorStore
    VectorStore --> TextSplitter
    
    OpenAINode --> ResponseNode
    LangChainNode --> ResponseNode
    PerspectiveNode --> ResponseNode
    GroqNode --> ResponseNode
```

**Sources:** [Telegram/TeleBot_KnowledgeHub.json:39-166](), [Telegram/Detect toxic language in Telegram messages.json:1-149]()

## Template Implementation Details

### Content Moderation Example

The toxic language detection template demonstrates a typical moderation workflow using the Google Perspective API.

```mermaid
flowchart TD
    TT["n8n-nodes-base.telegramTrigger"] --> GP["n8n-nodes-base.googlePerspective"]
    GP --> IF["n8n-nodes-base.if"]
    IF -->|"profanity > 0.7"| TG["n8n-nodes-base.telegram"]
    IF -->|"profanity <= 0.7"| NOOP["n8n-nodes-base.noOp"]
    
    subgraph "Detection Parameters"
        PROF["PROFANITY"]
        THREAT["THREAT"] 
        IDENTITY["IDENTITY_ATTACK"]
    end
    
    GP --> PROF
    GP --> THREAT
    GP --> IDENTITY
```

The workflow monitors `message`, `edited_message`, and `channel_post` updates [Telegram/Detect toxic language in Telegram messages.json:12-17](). It analyzes the text via `googlePerspective` [Telegram/Detect toxic language in Telegram messages.json:27-55]() and flags content where the summary score for `PROFANITY` exceeds 0.7 [Telegram/Detect toxic language in Telegram messages.json:67-69]().

**Sources:** [Telegram/Detect toxic language in Telegram messages.json:1-149]()

### Retrieval-Augmented Generation (RAG) with TeleBot KnowledgeHub

The `TeleBot_KnowledgeHub.json` template implements a full RAG pipeline for Telegram.

1.  **Data Ingestion**: A `formTrigger` named "Upload your file here" accepts `.pdf` and `.csv` files [Telegram/TeleBot_KnowledgeHub.json:106-128]().
2.  **Processing**: Files are split using `Recursive Character Text Splitter` with a chunk size of 3000 [Telegram/TeleBot_KnowledgeHub.json:39-52]().
3.  **Vectorization**: Documents are embedded via `embeddingsHuggingFaceInference` and stored in a `vectorStoreInMemory` using a `vector_store_key` [Telegram/TeleBot_KnowledgeHub.json:54-70, 168-185]().
4.  **Retrieval**: When a Telegram message is received, the `AI Agent1` uses a `Retrieve documents` tool [Telegram/TeleBot_KnowledgeHub.json:18-37, 138-146]() to query the memory before responding.

**Sources:** [Telegram/TeleBot_KnowledgeHub.json:1-253]()

## Specialized Bot Categories

### Multi-Modal Communication Bots

These templates handle diverse input types:

-   **Voice Processing**: Audio transcription and translation across 55+ languages [docs/categories/telegram-bots.md:35]().
-   **Image Analysis**: Automated AI-powered image analysis and response generation [docs/categories/telegram-bots.md:22]().
-   **Knowledge Hub**: Multi-modal agent processing text, audio, and images [docs/categories/telegram-bots.md:31]().

**Sources:** [docs/categories/telegram-bots.md:19-36]()

### Memory and Context Management

Advanced bot templates implement persistent memory through various storage mechanisms:

-   **Supabase Integration**: Long-term conversation memory and user context [docs/categories/telegram-bots.md:29]().
-   **Simple Memory**: Uses `@n8n/n8n-nodes-langchain.memoryBufferWindow` with a `customKey` based on the Telegram `chat.id` [Telegram/TeleBot_KnowledgeHub.json:4-16]().
-   **Vector Storage**: Document embeddings for semantic search [Telegram/TeleBot_KnowledgeHub.json:29-37]().

**Sources:** [Telegram/TeleBot_KnowledgeHub.json:4-37](), [docs/categories/telegram-bots.md:29]()

## Technical Implementation

### Node Configuration Patterns

Telegram bot workflows typically follow this node sequence:

1.  **`telegramTrigger`**: Webhook-based message reception. For moderation, it listens to multiple update types [Telegram/Detect toxic language in Telegram messages.json:11-19](). For chat, it identifies the session via `chat.id` [Telegram/TeleBot_KnowledgeHub.json:5-6]().
2.  **Processing Nodes**: AI service calls (OpenAI, Groq, Google Perspective).
3.  **Response Node**: The `n8n-nodes-base.telegram` node sends replies, often using the `reply_to_message_id` to maintain thread context [Telegram/Detect toxic language in Telegram messages.json:86-88]().

**Sources:** [Telegram/Detect toxic language in Telegram messages.json:4-94](), [Telegram/TeleBot_KnowledgeHub.json:187-209]()

### Credential Management

Templates require proper credential configuration for:

-   **Telegram Bot API**: Bot token (managed via `telegramApi`) [Telegram/Detect toxic language in Telegram messages.json:21, 91]().
-   **AI Service APIs**: Groq (`groqApi`), HuggingFace (`huggingFaceApi`), or Perspective API (`googlePerspectiveOAuth2Api`) [Telegram/TeleBot_KnowledgeHub.json:161, 180](), [Telegram/Detect toxic language in Telegram messages.json:52]().

**Sources:** [Telegram/TeleBot_KnowledgeHub.json:160-184](), [Telegram/Detect toxic language in Telegram messages.json:20-53]()

---

# Page: Discord Integration

# Discord Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/discord.md](docs/categories/discord.md)

</details>



This document covers Discord bot automation templates and integration patterns within the n8n workflow automation ecosystem. The templates focus on AI-powered message processing, content distribution, and community management workflows.

For Telegram bot automation, see [Telegram Bot Templates](2.2). For other messaging platform integrations, see [Other Messaging Platforms](2.4).

## Overview

The Discord integration templates provide automated solutions for Discord server management, content distribution, and AI-powered user interaction. These workflows leverage Discord's webhook system and bot APIs to enable sophisticated automation scenarios.

### Template Categories

The repository contains three primary Discord integration patterns:

| Template | Purpose | AI Integration | Department |
|----------|---------|----------------|------------|
| `Discord AI-powered bot.json` | Message categorization and routing | OpenAI message classification | Customer Support |
| `Send daily translated Calvin and Hobbes Comics to Discord.json` | Automated comic distribution | Translation AI | Marketing/Content |
| `Share YouTube Videos with AI Summaries on Discord.json` | Content sharing with summaries | Video caption analysis | Marketing |

Sources: [docs/categories/discord.md:17-21](), [README.md:133-140]()

## Discord Integration Architecture

### Core Integration Flow

```mermaid
graph TD
    subgraph "Discord Platform"
        A["Discord Server"]
        B["Discord Webhooks"]
        C["Discord Bot API"]
    end
    
    subgraph "n8n Workflow Engine"
        D["Discord Trigger Node"]
        E["Message Processing"]
        F["AI Classification"]
        G["Response Generation"]
    end
    
    subgraph "AI Processing Layer"
        H["OpenAI GPT"]
        I["Translation Services"]
        J["Content Analysis"]
    end
    
    subgraph "External Content Sources"
        K["YouTube API"]
        L["Comic Sources"]
        M["RSS Feeds"]
    end
    
    A --> B
    B --> D
    D --> E
    E --> F
    F --> H
    F --> I
    F --> J
    G --> C
    C --> A
    
    K --> E
    L --> E
    M --> E
    
    H --> G
    I --> G
    J --> G
```

Sources: [docs/categories/discord.md:11-21](), [README.md:133-140]()

### Message Processing Pipeline

```mermaid
flowchart LR
    A["Discord Message"] --> B["n8n Discord Trigger"]
    B --> C["Content Extraction"]
    C --> D["AI Classification"]
    D --> E["Route Decision"]
    E --> F["Department Assignment"]
    F --> G["Response Generation"]
    G --> H["Discord Response"]
    
    subgraph "Classification Types"
        I["Success Story"]
        J["Urgent Issue"]
        K["General Ticket"]
    end
    
    subgraph "Department Routing"
        L["Customer Success"]
        M["IT Support"]
        N["Customer Support"]
    end
    
    D --> I
    D --> J
    D --> K
    
    I --> L
    J --> M
    K --> N
```

Sources: [docs/categories/discord.md:19](), [README.md:137]()

## AI-Powered Bot Implementation

### Message Classification System

The `Discord AI-powered bot` template implements intelligent message categorization using AI classification to route user messages to appropriate departments.

#### Core Components

- **Message Trigger**: Discord webhook integration for real-time message processing.
- **AI Classifier**: OpenAI-based message analysis for categorization.
- **Routing Logic**: Department assignment based on message classification (customer success, IT, or support).
- **Response System**: Automated acknowledgment and routing notifications.

#### Classification Categories

```mermaid
graph TB
    A["Incoming Discord Message"] --> B["AI Classification Engine"]
    
    B --> C["Success Story"]
    B --> D["Urgent Issue"]  
    B --> E["General Ticket"]
    
    C --> F["Customer Success Team"]
    D --> G["IT Department"]
    E --> H["Customer Support"]
    
    F --> I["Success Documentation"]
    G --> J["Priority Queue"]
    H --> K["Standard Support Queue"]
```

The workflow categorizes messages into three primary types:
- **Success Story**: Positive feedback and testimonials routed to Customer Success.
- **Urgent Issue**: Critical problems requiring immediate attention from IT.
- **Ticket**: General support requests and inquiries handled by Customer Support.

Sources: [docs/categories/discord.md:19](), [README.md:137]()

## Content Distribution Templates

### Automated Comic Distribution

The `Send daily translated Calvin and Hobbes Comics to Discord` template demonstrates scheduled content distribution with multilingual support.

#### Workflow Components

```mermaid
sequenceDiagram
    participant S as "Scheduler"
    participant C as "Comic Source"
    participant T as "Translation AI"
    participant D as "Discord Channel"
    
    S->>C: Daily retrieval trigger
    C->>T: Extract comic dialogue
    T->>T: Translate to target languages
    T->>D: Post translated comic
    D->>D: Display to community
```

**Key Features:**
- **Scheduled execution**: Automatically retrieves comics on a daily basis.
- **Translation**: Translates comic dialogues before posting.
- **Discord Webhook/Bot**: Posts the final image and text to a designated channel.

Sources: [docs/categories/discord.md:20](), [README.md:138]()

### YouTube Content Sharing

The `Share YouTube Videos with AI Summaries on Discord` template automates video content distribution with AI-generated summaries.

#### Content Processing Flow

```mermaid
graph LR
    A["YouTube API"] --> B["Video Detection"]
    B --> C["Caption Extraction"]
    C --> D["AI Summary Generation"]
    D --> E["Discord Post Creation"]
    E --> F["Channel Publishing"]
    
    subgraph "AI Processing"
        G["Caption Analysis"]
        H["Content Summarization"]
        I["Key Points Extraction"]
    end
    
    C --> G
    G --> H
    H --> I
    I --> D
```

**Features:**
- **YouTube Integration**: Monitors for new video uploads via the YouTube API.
- **AI Summarization**: Uses AI to process video captions and generate concise summaries.
- **Automated Posting**: Shares the video link and summary directly to Discord.

Sources: [docs/categories/discord.md:21](), [README.md:139]()

## Technical Implementation Patterns

### Discord Node Configuration

The Discord integration relies on several key n8n node types:

- **Discord Trigger Nodes**: Webhook receivers for real-time message processing.
- **Discord Action Nodes**: Message posting and channel management.
- **HTTP Request Nodes**: Direct Discord API interaction for advanced operations not covered by standard nodes.

### AI Integration Points

```mermaid
graph TD
    A["Discord Message Input"] --> B["Content Preprocessing"]
    B --> C["AI Service Selection"]
    
    C --> D["OpenAI Classification"]
    C --> E["Translation Services"]
    C --> F["Content Analysis"]
    
    D --> G["Category Assignment"]
    E --> H["Multilingual Output"]
    F --> I["Summary Generation"]
    
    G --> J["Discord Response"]
    H --> J
    I --> J
```

**AI Service Integration:**
- **OpenAI GPT**: Used for message classification and content generation.
- **Translation APIs**: Enables multi-language content support for community management.
- **Content Analysis**: Facilitates video caption processing and summarization.

Sources: [docs/categories/discord.md:19-21](), [README.md:133-140]()

## Workflow Execution Patterns

### Event-Driven Processing

Discord integrations primarily use two execution patterns:

1. **Real-time Triggers**: Webhook-based message processing for immediate department routing.
2. **Scheduled Execution**: Cron-based workflows for daily content distribution (e.g., comics).

### Setup Requirements

To implement these templates, users must:
1. Provide a **Discord Webhook URL** or **Bot Token**.
2. Configure **AI Provider Credentials** (e.g., OpenAI API Key) for summarization or classification tasks.
3. For YouTube sharing, configure **YouTube API** credentials.

Sources: [docs/categories/discord.md:25-30](), [README.md:70-74]()

## Integration with Broader Ecosystem

Discord templates integrate with the repository's broader AI and communication automation ecosystem, sharing common patterns with Telegram and other messaging platform integrations. The workflows demonstrate reusable AI processing patterns that can be adapted across different communication platforms.

For related communication automation patterns, see [Email Automation Systems](2.1) and [Telegram Bot Templates](2.2).

Sources: [README.md:47-140]()

---

# Page: Other Messaging Platforms

# Other Messaging Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/slack.md](docs/categories/slack.md)
- [docs/categories/whatsapp.md](docs/categories/whatsapp.md)

</details>



## Purpose and Scope

This section covers n8n automation templates for messaging platforms beyond Telegram and Discord, specifically focusing on WhatsApp and Slack integrations. These platforms provide unique automation opportunities through their APIs and webhook capabilities, enabling sophisticated chatbots, notification systems, and business process automation workflows.

## WhatsApp Integration Templates

WhatsApp Business API provides powerful automation capabilities through n8n workflows. The repository contains several templates for building comprehensive WhatsApp chatbots and automation systems, ranging from basic setups to advanced Retrieval-Augmented Generation (RAG) systems [docs/categories/whatsapp.md:9-11]().

### WhatsApp Chatbot Architecture

**WhatsApp Chatbot Foundation**

The basic WhatsApp chatbot template demonstrates the fundamental components needed for WhatsApp automation, serving as a step-by-step guide for initial setup [docs/categories/whatsapp.md:20]().

```mermaid
flowchart TD
    A["WhatsApp_Trigger_Node"] --> B["Message_Parser"]
    B --> C["Intent_Classification"]
    C --> D["Response_Generator"]
    D --> E["WhatsApp_Send_Node"]
    
    C --> F["External_API_Calls"]
    F --> D
    
    B --> G["Media_Handler"]
    G --> H["AI_Processing"]
    H --> D
```

Sources: [docs/categories/whatsapp.md:19-22]()

### Advanced WhatsApp RAG Chatbot

The repository includes a complete business WhatsApp AI-powered RAG chatbot that demonstrates sophisticated conversation capabilities using OpenAI [docs/categories/whatsapp.md:21]().

```mermaid
flowchart LR
    A["WhatsApp_Message"] --> B["Message_Processing"]
    B --> C["Vector_Search_Query"]
    C --> D["Knowledge_Base_Retrieval"]
    D --> E["OpenAI_Response_Generation"]
    E --> F["WhatsApp_Response"]
    
    C --> G["Context_Memory"]
    G --> E
```

**Key Features:**
- **OpenAI Integration**: Powers intelligent customer responses [docs/categories/whatsapp.md:21]().
- **Sales Meeting Prep**: Automates preparation using AI and Apify, delivering results via WhatsApp [docs/categories/whatsapp.md:19]().
- **Professional Responses**: Templates designed for high-quality, "pro-level" AI interactions [docs/categories/whatsapp.md:22]().

Sources: [docs/categories/whatsapp.md:17-22]()

## Slack Automation Templates

The repository contains extensive Slack integration templates covering various business automation scenarios, from AI chatbots to security operations and customer support [docs/categories/slack.md:9-11]().

### Slack AI Bot Architecture

**Google Gemini Slack Bot**

The AI Slack bot template using Google Gemini demonstrates enterprise-grade conversational AI integration with memory management [docs/categories/slack.md:20]().

```mermaid
flowchart TD
    A["Slack_Webhook_Trigger"] --> B["Message_Parser"]
    B --> C["Gemini_AI_Agent"]
    C --> D["Memory_Management"]
    D --> E["Response_Formatter"]
    E --> F["Slack_Message_Send"]
    
    B --> G["Thread_Context_Handler"]
    G --> C
    
    C --> H["Tool_Integration_Layer"]
    H --> I["External_APIs"]
    I --> C
```

Sources: [docs/categories/slack.md:20]()

### IT Operations and Knowledge Management

**IT Ops AI SlackBot**

The IT Ops AI SlackBot workflow enables teams to interact with knowledge bases directly through Slack [docs/categories/slack.md:24]().

```mermaid
flowchart LR
    A["Slack_Slash_Command"] --> B["Query_Parser"]
    B --> C["Knowledge_Base_Search"]
    C --> D["AI_Response_Generation"]
    D --> E["Slack_Thread_Reply"]
    
    C --> F["Vector_Database"]
    F --> G["Document_Retrieval"]
    G --> D
```

**Implementation Details:**
- **Slash Commands**: Accessible via `/` commands for quick IT queries [docs/categories/slack.md:26]().
- **Knowledge Base Chat**: Direct integration for IT operations support [docs/categories/slack.md:24]().

Sources: [docs/categories/slack.md:24-26]()

### Enterprise Slack Integrations

The repository includes specialized templates for enterprise use cases across different departments [docs/categories/slack.md:17-27]().

| Template | Purpose | Implementation |
|----------|---------|----------------|
| **Support Ticketing** | Create/update Linear tickets from Slack emoji reactions | `Slack` + `Linear` [docs/categories/slack.md:21]() |
| **Security Ops** | Trigger Qualys scans or reports via Slack shortcuts | `Slack` + `Qualys` [docs/categories/slack.md:22]() |
| **CRM Enrichment** | Scrape websites to enrich Pipedrive data and notify Slack | `GPT-4o` + `Pipedrive` [docs/categories/slack.md:23]() |
| **Sentiment Analysis** | Track sentiment on support issues and notify channels | `OpenAI` + `Linear` [docs/categories/slack.md:25]() |
| **Cert Management** | Check Venafi Cloud certificate status and alerts | `Slack` + `Venafi Cloud` [docs/categories/slack.md:27]() |

Sources: [docs/categories/slack.md:17-27]()

## Implementation Considerations

When implementing these messaging templates, users must follow specific configuration steps to ensure connectivity and security.

### Configuration Workflow

1. **Credential Management**: Connect platform-specific tokens (WhatsApp Business API, Slack Bot Token) [docs/categories/whatsapp.md:29](), [docs/categories/slack.md:34]().
2. **AI Provider Setup**: Link OpenAI or Google Gemini credentials for intelligent processing [docs/categories/whatsapp.md:30](), [docs/categories/slack.md:35]().
3. **Webhook Handling**: Many Slack and WhatsApp templates rely on Webhook nodes to receive real-time events [docs/categories/slack.md:20]().

### Universal Messaging Workflow Architecture

All messaging platform integrations in the repository follow consistent architectural patterns to bridge Natural Language (User Input) to Code Entities (n8n Nodes).

```mermaid
flowchart TD
    A["Webhook_Trigger_Node"] --> B["JSON_Data_Extraction"]
    B --> C["AI_Agent_Node"]
    
    subgraph "Natural Language Space"
    D["User Message"]
    E["Context/Intent"]
    end
    
    subgraph "Code Entity Space"
    F["OpenAI_Chat_Model"]
    G["VectorStore_Retriever"]
    H["Slack/WhatsApp_Send_Node"]
    end
    
    D -- "Injected into" --> B
    C -- "Uses" --> F
    C -- "Queries" --> G
    C -- "Outputs to" --> H
```

Sources: [docs/categories/whatsapp.md:21](), [docs/categories/slack.md:20]()

### Use Cases Summary

- **Customer Service**: Automated RAG chatbots for business FAQs [docs/categories/whatsapp.md:21]().
- **Sales**: Automated meeting preparation sent to mobile devices [docs/categories/whatsapp.md:19]().
- **Engineering/IT**: Monitoring RSS feeds with AI summaries and managing IT tickets [docs/categories/slack.md:19-21]().
- **Security**: Managing certificates and vulnerability scans through chat interfaces [docs/categories/slack.md:22-27]().

Sources: [docs/categories/whatsapp.md:11](), [docs/categories/slack.md:11]()

---

# Page: Data & Productivity Platforms

# Data & Productivity Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/airtable.md](docs/categories/airtable.md)
- [docs/categories/database-storage.md](docs/categories/database-storage.md)
- [docs/categories/google-drive-sheets.md](docs/categories/google-drive-sheets.md)
- [docs/categories/notion.md](docs/categories/notion.md)

</details>



This document covers n8n workflow automation templates that integrate with data storage, productivity tools, and business platforms. These workflows enable AI-powered automation across Google Workspace, Airtable, Notion, and various database systems, focusing on intelligent data processing, document management, and cross-platform synchronization.

For communication platform integrations, see [Communication Automation Templates](#2). For AI-specific integration patterns and RAG implementations, see [AI Integration Patterns](#5).

## Integration Architecture Overview

The data and productivity platform templates follow consistent patterns for AI-enhanced data processing, vector storage integration, and cross-platform automation. These workflows typically combine multiple services to create intelligent data pipelines.

### Core Data Processing Architecture

```mermaid
flowchart TD
    subgraph "Input_Sources"
        GD["Google Drive Documents"]
        GS["Google Sheets Data"]
        AT["Airtable Records"]
        NO["Notion Pages"]
        DB["Database Tables"]
    end
    
    subgraph "Processing_Layer"
        AI["AI Models<br/>(OpenAI, Gemini, Mistral)"]
        EM["Embedding Generation"]
        VS["Vector Storage<br/>(Pinecone, Supabase, Qdrant)"]
        NL["Natural Language Processing"]
    end
    
    subgraph "Output_Destinations"
        GS2["Google Sheets Results"]
        AT2["Airtable Updates"]
        NO2["Notion Database"]
        DB2["Database Storage"]
        CM["Communication Platforms"]
    end
    
    GD --> AI
    GS --> NL
    AT --> AI
    NO --> EM
    DB --> NL
    
    AI --> VS
    EM --> VS
    NL --> AI
    
    AI --> GS2
    VS --> AT2
    AI --> NO2
    NL --> DB2
    AI --> CM
```

**Data Flow Integration Pattern**
```mermaid
graph LR
    subgraph "Google_Workspace"
        GDrive["google_drive_documents"]
        GSheets["google_sheets_data"]
    end
    
    subgraph "Business_Platforms"
        Airtable["airtable_records"]
        Notion["notion_pages"]
    end
    
    subgraph "AI_Processing"
        OpenAI["openai_analysis"]
        Embeddings["vector_embeddings"]
        RAG["rag_retrieval"]
    end
    
    subgraph "Vector_Storage"
        Pinecone["pinecone_vectors"]
        Supabase["supabase_vectors"]
        Qdrant["qdrant_storage"]
    end
    
    GDrive --> OpenAI
    GSheets --> OpenAI
    Airtable --> OpenAI
    Notion --> Embeddings
    
    OpenAI --> RAG
    Embeddings --> Pinecone
    Embeddings --> Supabase
    Embeddings --> Qdrant
    
    RAG --> Airtable
    RAG --> Notion
    RAG --> GSheets
```

Sources: [README.md:84-175](), [README.md:142-150]()

## Google Drive & Sheets Integration

Google Workspace integration focuses on document processing, data analysis, and automated content generation with AI enhancement. These templates support operations like context-aware chunking for RAG and automated lead qualification.

For details, see [Google Drive & Sheets Integration](#3.1).

### Document Processing and RAG Implementation

```mermaid
flowchart TD
    subgraph "Google_Drive_Workflows"
        GDRAG["RAG_Chatbot_for_Company_Documents"]
        GDFINE["Automated_End-to-End_Fine-Tuning"]
        GDSUM["Summarize_New_Documents"]
        GDCHUNK["RAG_Context-Aware_Chunking"]
    end
    
    subgraph "Google_Sheets_Workflows"
        GSCHAT["Chat_with_Google_Sheet"]
        GSQUAL["Qualify_new_leads"]
        GSSCREEN["Screen_Applicants_With_AI"]
        GSFEED["Summarize_form_feedback"]
    end
    
    subgraph "AI_Services"
        OpenAI["OpenAI_GPT-4"]
        Gemini["Google_Gemini"]
        Embeddings["OpenAI_Embeddings"]
    end
    
    subgraph "Vector_Storage"
        Pinecone["Pinecone_Vector_Store"]
        Supabase["Supabase_Vectors"]
    end
    
    GDRAG --> Gemini
    GDFINE --> OpenAI
    GDSUM --> OpenAI
    GDCHUNK --> Pinecone
    
    GSCHAT --> OpenAI
    GSQUAL --> OpenAI
    GSSCREEN --> OpenAI
    GSFEED --> OpenAI
    
    GDRAG --> Embeddings
    GDCHUNK --> Embeddings
    Embeddings --> Pinecone
    Embeddings --> Supabase
```

Sources: [docs/categories/google-drive-sheets.md:19-31](), [README.md:113-130]()

## Airtable Workflows

Airtable workflows focus on intelligent record management, project automation, and conversational data analysis using AI agents. These templates often integrate with external tools like Fireflies for meeting transcripts and HubSpot for customer support.

For details, see [Airtable Workflows](#3.2).

```mermaid
graph TD
    subgraph "Airtable_AI_Workflows"
        ATPM["AI_Agent_for_project_management"]
        ATCHAT["AI_Agent_to_chat_with_Airtable"]
        ATOBS["Get_Airtable_data_via_AI_and_Obsidian"]
        ATHUB["vAssistant_for_Hubspot_Chat"]
        ATJOB["Handling_Job_Application_Submissions"]
    end
    
    subgraph "Data_Sources"
        Fireflies["fireflies_transcripts"]
        Obsidian["obsidian_notes"]
        HubSpot["hubspot_chat"]
        Forms["n8n_forms"]
    end
    
    subgraph "AI_Processing"
        Analysis["data_analysis"]
        Charts["graph_generation"]
        Tasks["task_creation"]
        Queries["natural_language_queries"]
    end
    
    Fireflies --> ATPM
    Obsidian --> ATOBS
    HubSpot --> ATHUB
    Forms --> ATJOB
    
    ATPM --> Tasks
    ATCHAT --> Analysis
    ATCHAT --> Charts
    ATOBS --> Queries
    ATHUB --> Analysis
    ATJOB --> Analysis
```

Sources: [docs/categories/airtable.md:19-23](), [README.md:152-160]()

## Notion Integration

Notion integration emphasizes knowledge management, competitor research, and vector-based document storage. Workflows include AI assistant generators and integrations with vector stores like Pinecone and Supabase for semantic search.

For details, see [Notion Integration](#3.3).

### Knowledge Base and Vector Storage Integration

```mermaid
flowchart LR
    subgraph "Notion_Content_Sources"
        Pages["notion_pages"]
        Database["notion_database"]
        Feedback["feedback_messages"]
        Papers["hugging_face_papers"]
    end
    
    subgraph "Processing_Workflows"
        NOGEN["Notion_AI_Assistant_Generator"]
        NOKB["notion_knowledge_base_AI_assistant"]
        NOPIN["Notion_to_Pinecone_Vector_Store"]
        NOSUP["Store_Pages_as_Vector_Documents"]
    end
    
    subgraph "Vector_Backends"
        Pinecone["pinecone_integration"]
        Supabase["supabase_vectors"]
        OpenAI["openai_embeddings"]
    end
    
    subgraph "Output_Systems"
        LinkedIn["linkedin_outreach"]
        Tasks["ai_enhanced_tasks"]
        Research["competitor_research"]
    end
    
    Pages --> NOGEN
    Database --> NOKB
    Feedback --> NOKB
    Papers --> NOSUP
    
    NOPIN --> Pinecone
    NOSUP --> Supabase
    NOSUP --> OpenAI
    
    NOGEN --> LinkedIn
    NOKB --> Tasks
    Papers --> Research
```

Sources: [docs/categories/notion.md:19-28](), [README.md:162-175]()

## Database Integration

Database workflows enable natural language querying (NLQ), AI-powered data analysis, and SQL generation from schema. Supported systems include PostgreSQL, MongoDB, SQLite, and Supabase.

For details, see [Database Integration](#3.4).

```mermaid
graph TB
    subgraph "Database_Types"
        PG["PostgreSQL_Database"]
        Mongo["MongoDB_Collections"]
        SQLite["SQLite_Database"]
        Supabase["Supabase_Tables"]
    end
    
    subgraph "AI_Query_Interfaces"
        PGCHAT["Chat_with_Postgresql_Database"]
        MONGOA["MongoDB_AI_Agent"]
        SQLCHAIN["SQLite_LangChain_Agent"]
        SQLGEN["Generate_SQL_from_schema"]
    end
    
    subgraph "Processing_Components"
        Schema["schema_introspection"]
        NLQ["natural_language_queries"]
        Aggregation["aggregation_pipelines"]
        Movies["movie_recommendations"]
    end
    
    PG --> PGCHAT
    Mongo --> MONGOA
    SQLite --> SQLCHAIN
    PG --> SQLGEN
    
    PGCHAT --> Schema
    PGCHAT --> NLQ
    MONGOA --> Aggregation
    MONGOA --> Movies
    SQLCHAIN --> NLQ
    SQLGEN --> Schema
```

Sources: [docs/categories/database-storage.md:19-23](), [README.md:142-150]()

## AI-Enhanced Data Processing Patterns

### Common AI Integration Patterns

| Platform | Primary AI Use Cases | Vector Storage | Key Features |
|----------|---------------------|----------------|--------------|
| Google Drive | Document RAG, Content Summarization | Pinecone, Supabase | Context-aware chunking, Fine-tuning data |
| Google Sheets | Lead qualification, Data analysis | None | Natural language queries, Automated insights |
| Airtable | Conversational analysis, Task automation | None | Graph generation, Meeting transcripts |
| Notion | Knowledge base, Research automation | Pinecone, Supabase | Vector embeddings, Multi-modal content |
| Databases | Natural language queries, Schema analysis | Various | SQL generation, Aggregation pipelines |

### Vector Storage Integration Patterns

```mermaid
graph LR
    subgraph "Data_Sources"
        Docs["documents"]
        Pages["notion_pages"]
        Sheets["spreadsheet_data"]
    end
    
    subgraph "Embedding_Generation"
        OpenAIEmb["openai_embeddings"]
        MistralEmb["mistral_embeddings"]
    end
    
    subgraph "Vector_Stores"
        Pinecone["pinecone_vectors"]
        Supabase["supabase_vectors"]
        Qdrant["qdrant_vectors"]
    end
    
    subgraph "Retrieval_Systems"
        RAG["rag_chatbots"]
        Search["semantic_search"]
        QA["question_answering"]
    end
    
    Docs --> OpenAIEmb
    Pages --> OpenAIEmb
    Sheets --> MistralEmb
    
    OpenAIEmb --> Pinecone
    OpenAIEmb --> Supabase
    MistralEmb --> Qdrant
    
    Pinecone --> RAG
    Supabase --> Search
    Qdrant --> QA
```

Sources: [README.md:84-175](), [README.md:279-321]()

---

# Page: Google Drive & Sheets Integration

# Google Drive & Sheets Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/google-drive-sheets.md](docs/categories/google-drive-sheets.md)

</details>



This document covers n8n workflow automation templates that integrate with Google Drive and Google Sheets, focusing on AI-powered document processing, data analysis, and content automation. These workflows leverage Google's workspace APIs to create intelligent automation pipelines for document management, data processing, and content generation.

For general data and productivity platform automation, see [Data & Productivity Platforms](#3). For AI integration patterns and techniques, see [AI Integration Patterns](#5).

## Overview and Core Capabilities

The Google Drive & Sheets integration templates in this repository provide comprehensive automation solutions for Google Workspace environments. These workflows primarily focus on AI-enhanced document processing, intelligent data analysis, and automated content workflows [docs/categories/google-drive-sheets.md:9-11]().

### Primary Integration Patterns

The templates implement several core integration patterns:

```mermaid
graph TB
    subgraph "Google Workspace APIs"
        GD["Google Drive API"]
        GS["Google Sheets API"]
        GM["Gmail API"]
    end
    
    subgraph "Document Processing Pipeline"
        DP["Document Processor"]
        AI_EXTRACT["AI Extraction"]
        CHUNK["Content Chunking"]
        EMBED["Embeddings Generation"]
    end
    
    subgraph "AI Services"
        OPENAI["OpenAI GPT-4"]
        GEMINI["Google Gemini"]
        MISTRAL["MistralAI"]
        EMBEDDINGS["OpenAI Embeddings"]
    end
    
    subgraph "Vector Storage"
        PINECONE["Pinecone"]
        QDRANT["Qdrant"]
        SUPABASE["Supabase Vector Store"]
    end
    
    subgraph "Output Destinations"
        SHEETS_OUT["Google Sheets"]
        SOCIAL["Social Media"]
        CMS["Content Management"]
        NOTIFICATIONS["Notifications"]
    end
    
    GD --> DP
    DP --> AI_EXTRACT
    AI_EXTRACT --> CHUNK
    CHUNK --> EMBED
    
    AI_EXTRACT --> OPENAI
    AI_EXTRACT --> GEMINI
    AI_EXTRACT --> MISTRAL
    EMBED --> EMBEDDINGS
    
    EMBED --> PINECONE
    EMBED --> QDRANT
    EMBED --> SUPABASE
    
    GS --> AI_EXTRACT
    AI_EXTRACT --> SHEETS_OUT
    DP --> SOCIAL
    DP --> CMS
    AI_EXTRACT --> NOTIFICATIONS
```

Sources: [README.md:84-101](), [docs/categories/google-drive-sheets.md:19-31]()

## Document Processing and AI Analysis

### Core Document Processing Workflows

The repository includes several sophisticated document processing workflows that automatically analyze, summarize, and extract insights from documents stored in Google Drive.

#### Document Summarization Pipeline

```mermaid
flowchart LR
    subgraph "Google Drive Source"
        NEW_DOCS["New Documents Trigger"]
        PDF_FILES["PDF Files"]
        DOC_FILES["Document Files"]
        IMAGE_FILES["Image Files"]
    end
    
    subgraph "Processing Layer"
        GOOGLE_DRIVE_NODE["Google Drive Node"]
        PDF_PARSER["PDF Parser"]
        VISION_AI["Vision AI Processing"]
        TEXT_EXTRACTION["Text Extraction"]
    end
    
    subgraph "AI Analysis"
        OPENAI_SUMMARIZE["OpenAI Summarization"]
        GEMINI_ANALYSIS["Gemini Analysis"]
        CONTENT_CLASSIFICATION["Content Classification"]
    end
    
    subgraph "Output Storage"
        GOOGLE_SHEETS_NODE["Google Sheets Node"]
        SUMMARY_STORAGE["Summary Storage"]
        METADATA_STORAGE["Metadata Storage"]
    end
    
    NEW_DOCS --> GOOGLE_DRIVE_NODE
    PDF_FILES --> PDF_PARSER
    DOC_FILES --> TEXT_EXTRACTION
    IMAGE_FILES --> VISION_AI
    
    GOOGLE_DRIVE_NODE --> PDF_PARSER
    GOOGLE_DRIVE_NODE --> TEXT_EXTRACTION
    GOOGLE_DRIVE_NODE --> VISION_AI
    
    PDF_PARSER --> OPENAI_SUMMARIZE
    TEXT_EXTRACTION --> GEMINI_ANALYSIS
    VISION_AI --> CONTENT_CLASSIFICATION
    
    OPENAI_SUMMARIZE --> GOOGLE_SHEETS_NODE
    GEMINI_ANALYSIS --> SUMMARY_STORAGE
    CONTENT_CLASSIFICATION --> METADATA_STORAGE
    
    GOOGLE_SHEETS_NODE --> SUMMARY_STORAGE
    GOOGLE_SHEETS_NODE --> METADATA_STORAGE
```

The document summarization workflow automatically monitors Google Drive for new documents and processes them through AI analysis pipelines [docs/categories/google-drive-sheets.md:24](). Key templates include the document summarization workflow which extracts content, generates summaries using OpenAI, and saves results to Google Sheets for easy access and analysis [docs/categories/google-drive-sheets.md:24]().

Sources: [README.md:93-94](), [docs/categories/google-drive-sheets.md:24]()

### Advanced Document Analysis Features

#### Background Removal and Image Processing
The image processing capabilities include automatic background removal for images stored in Google Drive, preparing them for various use cases like product catalogs or marketing materials [docs/categories/google-drive-sheets.md:20]().

#### Multi-modal Document Analysis
Several workflows implement multi-modal analysis combining text extraction with vision AI capabilities for comprehensive document understanding [docs/categories/google-drive-sheets.md:11]().

Sources: [README.md:89-90](), [docs/categories/google-drive-sheets.md:20]()

## RAG (Retrieval-Augmented Generation) Implementations

### Company Document RAG System

The repository includes sophisticated RAG implementations that use Google Drive as a document source for creating intelligent question-answering systems [docs/categories/google-drive-sheets.md:22]().

```mermaid
graph TB
    subgraph "Document Ingestion"
        GDRIVE_DOCS["Google Drive Documents"]
        DOC_MONITOR["Document Monitor"]
        CONTENT_EXTRACTION["Content Extraction"]
    end
    
    subgraph "Processing Pipeline"
        CONTEXT_CHUNKING["Context-Aware Chunking"]
        EMBEDDING_GENERATION["Embedding Generation"]
        METADATA_EXTRACTION["Metadata Extraction"]
    end
    
    subgraph "Vector Storage Layer"
        PINECONE_STORE["Pinecone Vector Store"]
        VECTOR_INDEX["Vector Index"]
        SIMILARITY_SEARCH["Similarity Search"]
    end
    
    subgraph "Query Processing"
        USER_QUERY["User Query"]
        QUERY_EMBEDDING["Query Embedding"]
        CONTEXT_RETRIEVAL["Context Retrieval"]
    end
    
    subgraph "Response Generation"
        GEMINI_LLM["Google Gemini LLM"]
        OPENROUTER["OpenRouter API"]
        CONTEXTUALIZED_RESPONSE["Contextualized Response"]
    end
    
    GDRIVE_DOCS --> DOC_MONITOR
    DOC_MONITOR --> CONTENT_EXTRACTION
    CONTENT_EXTRACTION --> CONTEXT_CHUNKING
    CONTEXT_CHUNKING --> EMBEDDING_GENERATION
    EMBEDDING_GENERATION --> METADATA_EXTRACTION
    
    EMBEDDING_GENERATION --> PINECONE_STORE
    PINECONE_STORE --> VECTOR_INDEX
    VECTOR_INDEX --> SIMILARITY_SEARCH
    
    USER_QUERY --> QUERY_EMBEDDING
    QUERY_EMBEDDING --> SIMILARITY_SEARCH
    SIMILARITY_SEARCH --> CONTEXT_RETRIEVAL
    
    CONTEXT_RETRIEVAL --> GEMINI_LLM
    CONTEXT_RETRIEVAL --> OPENROUTER
    GEMINI_LLM --> CONTEXTUALIZED_RESPONSE
    OPENROUTER --> CONTEXTUALIZED_RESPONSE
```

### Context-Aware Chunking Implementation

The RAG implementations feature advanced context-aware chunking that preserves document structure and semantic relationships when splitting documents for vector storage [docs/categories/google-drive-sheets.md:23](). This approach uses Google Drive as the source, processes documents through OpenRouter & Gemini for intelligent chunking, and stores the results in Pinecone for efficient retrieval [docs/categories/google-drive-sheets.md:23]().

Sources: [README.md:91-92](), [docs/categories/google-drive-sheets.md:22-23]()

## Google Sheets Data Analysis and AI Integration

### Conversational Data Analysis

The Google Sheets integration templates enable natural language interactions with spreadsheet data through AI-powered query interfaces [docs/categories/google-drive-sheets.md:27]().

```mermaid
flowchart TD
    subgraph "Data Sources"
        SHEETS_DATA["Google Sheets Data"]
        FORM_RESPONSES["Google Forms Responses"]
        LEAD_DATA["Lead Information"]
    end
    
    subgraph "AI Processing Layer"
        NATURAL_LANGUAGE_QUERY["Natural Language Query Interface"]
        GPT4_ANALYSIS["GPT-4 Analysis Engine"]
        DATA_QUALIFICATION["Data Qualification"]
        SENTIMENT_ANALYSIS["Sentiment Analysis"]
    end
    
    subgraph "Automation Actions"
        LEAD_SCORING["Lead Scoring"]
        APPLICANT_SCREENING["Applicant Screening"]
        FEEDBACK_SUMMARIZATION["Feedback Summarization"]
        AUTOMATED_RESPONSES["Automated Responses"]
    end
    
    subgraph "Integration Endpoints"
        TELEGRAM_BOT["Telegram Bot Interface"]
        HR_NOTIFICATIONS["HR Notifications"]
        SALES_ALERTS["Sales Alerts"]
        SUMMARY_REPORTS["Summary Reports"]
    end
    
    SHEETS_DATA --> NATURAL_LANGUAGE_QUERY
    FORM_RESPONSES --> GPT4_ANALYSIS
    LEAD_DATA --> DATA_QUALIFICATION
    
    NATURAL_LANGUAGE_QUERY --> GPT4_ANALYSIS
    GPT4_ANALYSIS --> SENTIMENT_ANALYSIS
    DATA_QUALIFICATION --> LEAD_SCORING
    
    LEAD_SCORING --> SALES_ALERTS
    SENTIMENT_ANALYSIS --> FEEDBACK_SUMMARIZATION
    GPT4_ANALYSIS --> APPLICANT_SCREENING
    APPLICANT_SCREENING --> HR_NOTIFICATIONS
    
    NATURAL_LANGUAGE_QUERY --> TELEGRAM_BOT
    FEEDBACK_SUMMARIZATION --> SUMMARY_REPORTS
    AUTOMATED_RESPONSES --> HR_NOTIFICATIONS
```

### Key Data Analysis Workflows

#### Lead Qualification System
The lead qualification workflow uses OpenAI's GPT-4 to analyze and qualify new leads entered into Google Sheets, helping sales teams prioritize their outreach efforts with intelligent scoring and categorization [docs/categories/google-drive-sheets.md:29]().

#### Applicant Screening Automation
The applicant screening system automates the screening of job applicants using AI, notifies HR of qualified candidates, and saves applicant data into Google Sheets with structured analysis and scoring [docs/categories/google-drive-sheets.md:30]().

#### Feedback Analysis Pipeline
The feedback analysis workflow summarizes feedback collected through Google Forms and stored in Google Sheets using OpenAI's GPT-4, providing quick insights from survey responses with sentiment analysis and key theme extraction [docs/categories/google-drive-sheets.md:31]().

Sources: [README.md:96-101](), [docs/categories/google-drive-sheets.md:27-31]()

## Content Generation and Publishing Workflows

### Blog Post Automation

The content generation workflows enable automated blog post creation and publishing directly from Google Sheets data sources [docs/categories/google-drive-sheets.md:26]().

#### Publishing Pipeline Architecture

```mermaid
sequenceDiagram
    participant SHEETS as "Google Sheets"
    participant AI_WRITER as "AI Content Generator"
    participant CMS as "Content Management System"
    participant SOCIAL as "Social Media Platforms"
    
    SHEETS->>AI_WRITER: Blog post data and keywords
    AI_WRITER->>AI_WRITER: Generate content using AI
    AI_WRITER->>CMS: Publish to WordPress/CMS
    AI_WRITER->>SOCIAL: Share on social platforms
    CMS->>SHEETS: Update publication status
    SOCIAL->>SHEETS: Track engagement metrics
```

### Multi-Platform Content Distribution

The repository includes workflows for uploading media from Google Drive directly to Instagram and TikTok, streamlining social media content publishing with automated formatting and scheduling capabilities [docs/categories/google-drive-sheets.md:25]().

Sources: [README.md:94-95](), [docs/categories/google-drive-sheets.md:25-26]()

## OpenAI Assistant Integration

### Assistant Configuration and File Management

The OpenAI Assistant integration templates demonstrate building AI assistants that access and utilize files in Google Drive, enabling document-based AI interactions [docs/categories/google-drive-sheets.md:21]().

#### Assistant Workflow Pattern

```mermaid
graph LR
    subgraph "Google Drive Integration"
        DRIVE_FILES["Drive Files"]
        FILE_MONITOR["File Monitor"]
        FILE_PROCESSOR["File Processor"]
    end
    
    subgraph "OpenAI Assistant"
        ASSISTANT_API["Assistant API"]
        FILE_UPLOAD["File Upload"]
        KNOWLEDGE_BASE["Knowledge Base"]
        CONVERSATION_ENGINE["Conversation Engine"]
    end
    
    subgraph "User Interface"
        CHAT_INTERFACE["Chat Interface"]
        QUERY_PROCESSOR["Query Processor"]
        RESPONSE_FORMATTER["Response Formatter"]
    end
    
    DRIVE_FILES --> FILE_MONITOR
    FILE_MONITOR --> FILE_PROCESSOR
    FILE_PROCESSOR --> ASSISTANT_API
    ASSISTANT_API --> FILE_UPLOAD
    FILE_UPLOAD --> KNOWLEDGE_BASE
    
    CHAT_INTERFACE --> QUERY_PROCESSOR
    QUERY_PROCESSOR --> CONVERSATION_ENGINE
    CONVERSATION_ENGINE --> KNOWLEDGE_BASE
    KNOWLEDGE_BASE --> RESPONSE_FORMATTER
    RESPONSE_FORMATTER --> CHAT_INTERFACE
```

The assistant integration enables sophisticated document-based AI interactions where the assistant can answer questions and perform tasks based on document content stored in Google Drive, with automatic file synchronization and knowledge base updates [docs/categories/google-drive-sheets.md:21]().

Sources: [README.md:90-91](), [docs/categories/google-drive-sheets.md:21]()

## Advanced AI Model Training Integration

### End-to-End Fine-Tuning Pipeline

The repository includes advanced workflows for automated fine-tuning of OpenAI models using Google Drive for data management and storage [docs/categories/google-drive-sheets.md:19]().

#### Fine-Tuning Workflow Architecture

```mermaid
flowchart TB
    subgraph "Data Management"
        TRAINING_DATA["Training Data in Drive"]
        DATA_VALIDATION["Data Validation"]
        DATASET_PREPARATION["Dataset Preparation"]
    end
    
    subgraph "Model Training Pipeline"
        OPENAI_FINETUNING["OpenAI Fine-tuning API"]
        TRAINING_JOB["Training Job Management"]
        MODEL_EVALUATION["Model Evaluation"]
    end
    
    subgraph "Results Management"
        MODEL_STORAGE["Model Storage"]
        PERFORMANCE_METRICS["Performance Metrics"]
        DEPLOYMENT_PIPELINE["Deployment Pipeline"]
    end
    
    TRAINING_DATA --> DATA_VALIDATION
    DATA_VALIDATION --> DATASET_PREPARATION
    DATASET_PREPARATION --> OPENAI_FINETUNING
    
    OPENAI_FINETUNING --> TRAINING_JOB
    TRAINING_JOB --> MODEL_EVALUATION
    MODEL_EVALUATION --> MODEL_STORAGE
    
    MODEL_STORAGE --> PERFORMANCE_METRICS
    PERFORMANCE_METRICS --> DEPLOYMENT_PIPELINE
    DEPLOYMENT_PIPELINE --> TRAINING_DATA
```

This sophisticated workflow automates the entire fine-tuning process by integrating with Google Drive for data input and output, streamlining custom AI model training with automated data management, training orchestration, and results tracking [docs/categories/google-drive-sheets.md:19]().

Sources: [README.md:88-89](), [docs/categories/google-drive-sheets.md:19]()

---

# Page: Airtable Workflows

# Airtable Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Airtable/AI Agent to chat with Airtable and analyze data.json](Airtable/AI Agent to chat with Airtable and analyze data.json)
- [docs/categories/airtable.md](docs/categories/airtable.md)

</details>



This document covers AI-powered Airtable automation workflows that enable conversational data analysis, intelligent record management, and automated business process orchestration. These workflows leverage LangChain agents, OpenAI integration, and Airtable APIs to create sophisticated data interaction systems.

For general data platform integrations, see [Database Integration](#3.4). For productivity tool workflows beyond Airtable, see [Notion Integration](#3.3).

## Architecture Overview

Airtable workflows in this repository implement a multi-layered architecture combining conversational AI interfaces with Airtable's database capabilities. The primary pattern involves AI agents that can understand natural language queries and translate them into structured Airtable operations.

### Core Workflow Architecture

```mermaid
graph TB
    subgraph "Chat Interface Layer"
        ChatTrigger["When chat message received"]
        AIAgent["AI Agent"]
        WindowMemory["Window Buffer Memory"]
    end
    
    subgraph "AI Processing Layer"
        OpenAIModel["OpenAI Chat Model"]
        FilterGen["OpenAI - Generate search filter"]
        CodeProcessor["Process data with code"]
    end
    
    subgraph "Airtable Integration Layer"
        GetBases["Get list of bases"]
        GetSchema["Get base schema"]
        SearchRecords["Search records"]
        AirtableAPI["Airtable - Search records"]
    end
    
    subgraph "Data Processing Layer"
        SchemaProcessor["Set schema and prompt"]
        MapGenerator["Create map image"]
        FileHandler["Upload file to get link"]
    end
    
    ChatTrigger --> AIAgent
    AIAgent --> OpenAIModel
    AIAgent --> WindowMemory
    AIAgent --> GetBases
    AIAgent --> GetSchema
    AIAgent --> SearchRecords
    AIAgent --> CodeProcessor
    
    SearchRecords --> SchemaProcessor
    SchemaProcessor --> FilterGen
    FilterGen --> AirtableAPI
    CodeProcessor --> FileHandler
    GetBases --> MapGenerator
```

**Core Workflow Components Mapping**
This diagram maps the conversational AI interface to the underlying n8n workflow components, showing how natural language queries are processed through multiple layers before executing Airtable operations.

Sources: [Airtable/AI Agent to chat with Airtable and analyze data.json:1-1399]()

### Workflow Execution Patterns

```mermaid
graph LR
    subgraph "Command Router"
        ExecuteTrigger["Execute Workflow Trigger"]
        Switch["Switch"]
    end
    
    subgraph "Airtable Operations"
        GetBasesOp["get_bases"]
        GetSchemaOp["get_base_tables_schema"] 
        SearchOp["search"]
        CodeOp["code"]
    end
    
    subgraph "Response Processing"
        Aggregate["Aggregate"]
        Merge["Merge"]
        Response["Response"]
    end
    
    ExecuteTrigger --> Switch
    Switch -->|"get_bases"| GetBasesOp
    Switch -->|"get_base_tables_schema"| GetSchemaOp
    Switch -->|"search"| SearchOp
    Switch -->|"code"| CodeOp
    
    GetBasesOp --> Aggregate
    GetSchemaOp --> Aggregate
    SearchOp --> Merge
    CodeOp --> Response
    
    Aggregate --> Response
    Merge --> Response
```

**Command Processing Flow**
This diagram shows how the workflow routes different command types through the `Switch` node to appropriate Airtable operations, demonstrating the modular tool architecture.

Sources: [Airtable/AI Agent to chat with Airtable and analyze data.json:133-244]()

## Primary Workflow Templates

### AI Conversational Data Analysis

The flagship template implements an AI agent capable of natural language interaction with Airtable data through multiple specialized tools.

| Component | Node Type | Purpose |
|-----------|-----------|---------|
| `When chat message received` | `@n8n/n8n-nodes-langchain.chatTrigger` | Receives user messages and maintains session context |
| `AI Agent` | `@n8n/n8n-nodes-langchain.agent` | Orchestrates tool usage and maintains conversation flow |
| `OpenAI Chat Model` | `@n8n/n8n-nodes-langchain.lmChatOpenAi` | Processes natural language and generates responses |
| `Window Buffer Memory` | `@n8n/n8n-nodes-langchain.memoryBufferWindow` | Maintains context across chat interactions |
| `Execute Workflow Trigger` | `n8n-nodes-base.executeWorkflowTrigger` | Entry point for tool execution logic |

**Key Tool Implementations:**

- **`get_bases`**: Retrieves available Airtable base listings.
- **`get_base_tables_schema`**: Fetches table structure and field definitions.
- **`search`**: Performs filtered record searches with dynamic query generation.
- **`code`**: Executes mathematical operations and generates visualizations.

Sources: [Airtable/AI Agent to chat with Airtable and analyze data.json:4-107](), [docs/categories/airtable.md:20-20]()

### Specialized Airtable Automations

Beyond data analysis, the repository includes templates for specific business use cases:

| Template | Primary Function | Department |
|----------|------------------|------------|
| **AI Agent for project management and meetings** | Converts Fireflies call transcripts into Airtable tasks. | Operations |
| **Get Airtable data via AI and Obsidian** | Syncs Airtable records with Obsidian Notes for knowledge management. | Productivity |
| **Handling Job Application Submissions** | Extracts resume data using AI and n8n Forms into Airtable. | HR |
| **vAssistant for HubSpot Chat** | Uses OpenAI and Airtable to automate HubSpot customer support. | Sales |

Sources: [docs/categories/airtable.md:17-23]()

## AI Integration Patterns

### Dynamic Query Generation

The workflow implements sophisticated query generation using OpenAI to translate natural language filter descriptions into Airtable formula syntax.

**Filter Generation Process:**
1. **Schema Analysis**: Retrieves table structure via `get_base_tables_schema`.
2. **Prompt Construction**: Builds context-aware prompts to guide the LLM.
3. **Formula Generation**: Uses OpenAI to create Airtable filter formulas (e.g., `SEARCH()`, `AND()`).
4. **Query Execution**: Applies generated filters to Airtable search nodes.

Sources: [Airtable/AI Agent to chat with Airtable and analyze data.json:30-38]()

### Memory Management

Conversation context is maintained through `Window Buffer Memory` using a `customKey` based on the session ID:

```javascript
"sessionKey": "={{ $('When chat message received').item.json.sessionId }}",
"sessionIdType": "customKey"
```

This enables multi-turn conversations where users can refer to previous queries and build upon earlier results.

Sources: [Airtable/AI Agent to chat with Airtable and analyze data.json:71-82]()

### Code Execution and Visualization

The `code` command branch enables mathematical operations and chart generation through OpenAI's capabilities:

**Capabilities:**
- **Aggregation Functions**: Recognized by keywords like "how many", "count", "average".
- **Data Visualization**: Generates graphs and images based on data trends.
- **Geographic Mapping**: Includes instructions to replace Mapbox public keys for spatial data visualization.

Sources: [Airtable/AI Agent to chat with Airtable and analyze data.json:35-35](), [Airtable/AI Agent to chat with Airtable and analyze data.json:49-54]()

## Configuration Requirements

### Credential Dependencies

| Service | Credential ID | Purpose |
|---------|---------------|---------|
| **Airtable** | `airtableTokenApi` | Accessing bases, tables, and records. |
| **OpenAI** | `openAiApi` | LLM reasoning and code generation. |
| **Mapbox** | (Manual Key) | Used within code blocks for map generation. |

Sources: [Airtable/AI Agent to chat with Airtable and analyze data.json:14-19](), [Airtable/AI Agent to chat with Airtable and analyze data.json:51-51]()

### System Message Configuration

The `AI Agent` node uses a `systemMessage` that strictly defines its operational boundaries:
- **Planning**: Must plan and execute tool runs in the correct order.
- **Validation**: Must verify Base and Table IDs before performing queries.
- **Fallback Logic**: If a filtered search fails, it must attempt to fetch records without a filter.
- **Attribution**: Must always return the name of the Base and Table where records originated.

Sources: [Airtable/AI Agent to chat with Airtable and analyze data.json:30-38]()

---

# Page: Notion Integration

# Notion Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/notion.md](docs/categories/notion.md)

</details>



This document covers the Notion workspace automation and AI-powered knowledge base management workflows available in the `awesome-n8n-templates` repository. These templates demonstrate integration patterns between Notion and various AI services, vector databases, and productivity tools for automated content management, knowledge base operations, and task orchestration.

For database integration patterns with other systems, see [Database Integration](#3.4). For AI-powered document processing workflows, see [PDF & Document Processing](#4.2). For general AI integration patterns, see [AI Integration Patterns](#5).

## Overview

The Notion integration templates in this repository focus on three primary automation categories: knowledge base management with AI-powered search and analysis, automated content workflows for research and competitor analysis, and task management systems that convert various inputs into structured Notion databases. These integrations leverage Notion's API capabilities alongside modern AI services to create sophisticated document processing and knowledge management systems.

### System Architecture Overview

The following diagram maps the logical automation flows to the specific JSON template entities within the repository.

```mermaid
graph TB
    subgraph "Notion Integration Patterns"
        A["Notion knowledge base AI assistant.json"] --> B["Knowledge Base Search"]
        C["Notion AI Assistant Generator.json"] --> D["Custom Database Chat"]
        E["Notion to Pinecone Vector Store Integration.json"] --> F["Vector Search System"]
        G["Store Notion_s Pages as Vector Documents into Supabase with OpenAI.json"] --> H["Document Embeddings"]
        I["Automate Competitor Research with Exa.ai, Notion and AI Agents.json"] --> J["Research Automation"]
        K["Automate LinkedIn Outreach with Notion and OpenAI.json"] --> L["Content Scheduling"]
        M["Turn Emails into AI-Enhanced Tasks in Notion (Multi-User Support) with Gmail, Airtable and Softr.json"] --> N["Task Management"]
        O["Upsert huge documents in a vector store with Supabase and Notion.json"] --> P["Large Document Processing"]
    end
    
    subgraph "AI Services"
        Q["OpenAI API"]
        R["Google Gemini"]
        S["Exa.ai"]
    end
    
    subgraph "Vector Stores"
        T["Pinecone"]
        U["Supabase Vector"]
    end
    
    subgraph "External Integrations"
        V["Gmail API"]
        W["LinkedIn API"]
        X["Typeform"]
        Y["Airtable"]
    end
    
    A --> Q
    C --> Q
    E --> T
    G --> U
    I --> S
    K --> Q
    M --> V
    O --> U
    
    E --> Q
    G --> Q
    I --> Q
    M --> Q
    
    M --> Y
    M --> X
```

Sources: [docs/categories/notion.md:19-28](), [README.md:161-175]()

## Knowledge Base AI Systems

The repository includes several templates for creating AI-powered knowledge base systems using Notion as the primary data store. These systems implement Retrieval-Augmented Generation (RAG) patterns to enable natural language querying of Notion content.

### Notion Knowledge Base AI Assistant
The `Notion knowledge base AI assistant.json` template creates an AI assistant capable of searching and retrieving information from a Notion knowledge base. This workflow enables users to query their Notion content using natural language and receive contextually relevant answers [docs/categories/notion.md:24-24]().

### AI Assistant Generator
The `Notion AI Assistant Generator.json` template provides a meta-workflow that generates custom AI Assistant chatbot workflows for specific Notion database schemas [docs/categories/notion.md:23-23](). This allows users to create specialized chatbots tailored to their particular Notion database structure and content types.

```mermaid
flowchart TD
    A["Notion Database Schema"] --> B["Notion AI Assistant Generator.json"]
    B --> C["Generated Chatbot Workflow"]
    C --> D["Schema Analysis"]
    C --> E["Query Optimization"]
    C --> F["Response Formatting"]
    
    G["User Natural Language Query"] --> H["Notion knowledge base AI assistant.json"]
    H --> I["Content Search"]
    H --> J["Context Retrieval"]
    H --> K["AI Response Generation"]
    
    I --> L["Notion API"]
    J --> M["OpenAI Embeddings"]
    K --> N["OpenAI GPT"]
```

Sources: [docs/categories/notion.md:23-24](), [README.md:169-170]()

## Vector Store Integration Architecture

The Notion integration templates implement sophisticated vector storage systems for enhanced search capabilities and large document processing. These workflows convert Notion content into searchable vector embeddings.

### Pinecone Integration
The `Notion to Pinecone Vector Store Integration.json` template enables conversion of Notion pages into vector embeddings stored in Pinecone for advanced search and retrieval operations [docs/categories/notion.md:25-25](). This creates a hybrid system where Notion serves as the content management interface while Pinecone provides semantic search capabilities.

### Supabase Vector Storage
The `Store Notion_s Pages as Vector Documents into Supabase with OpenAI.json` template automates the process of storing Notion pages as vector documents in a Supabase database, using OpenAI to generate embeddings for the content [docs/categories/notion.md:26-26](). This provides a self-hosted alternative to external vector databases.

```mermaid
graph LR
    subgraph "Notion Content Pipeline"
        A["Notion Pages"] --> B["Content Extraction"]
        B --> C["Text Chunking"]
        C --> D["Embedding Generation"]
    end
    
    subgraph "Vector Storage Systems"
        E["Pinecone Vector Store"]
        F["Supabase Vector Store"]
    end
    
    subgraph "AI Processing"
        G["OpenAI Embeddings"]
        H["OpenAI GPT"]
    end
    
    D --> G
    G --> E
    G --> F
    
    I["User Query"] --> G
    G --> J["Similarity Search"]
    J --> E
    J --> F
    
    E --> K["Relevant Chunks"]
    F --> K
    K --> H
    H --> L["Contextualized Response"]
```

Sources: [docs/categories/notion.md:25-28](), [README.md:171-172]()

## Research and Content Automation

Several templates focus on automated research and content generation workflows that populate Notion databases with processed information from external sources.

### Competitor Research Automation
The `Automate Competitor Research with Exa.ai, Notion and AI Agents.json` template builds a comprehensive competitor research system using Exa.ai to find similar companies. AI agents gather company overviews and compile reports into Notion tables [docs/categories/notion.md:21-21]().

### Academic Paper Analysis
The `Analyse papers from Hugging Face with AI and store them in Notion.json` template automatically fetches and analyzes research papers from Hugging Face, extracts key information using AI, and stores the structured data in a Notion database [docs/categories/notion.md:20-20]().

### LinkedIn Content Automation
The `Automate LinkedIn Outreach with Notion and OpenAI.json` template automates LinkedIn outreach by fetching daily posts from a Notion database, formatting them with OpenAI for LinkedIn engagement, and then posting them to LinkedIn [docs/categories/notion.md:22-22]().

```mermaid
sequenceDiagram
    participant HF as "Hugging Face API"
    participant EA as "Exa.ai Search"
    participant ND as "Notion Database"
    participant AI as "OpenAI Processing"
    participant LI as "LinkedIn API"
    
    Note over HF,LI: Research Automation Flow
    
    HF->>AI: Fetch paper metadata
    AI->>AI: Extract key insights
    AI->>ND: Store structured analysis
    
    EA->>AI: Search competitor data
    AI->>AI: Analyze company info
    AI->>ND: Create competitor profiles
    
    ND->>AI: Retrieve scheduled content
    AI->>AI: Format for LinkedIn
    AI->>LI: Publish optimized post
```

Sources: [docs/categories/notion.md:20-22](), [README.md:166-168]()

## Task and Project Management Integration

The repository includes templates for converting various inputs into structured task management systems within Notion, often incorporating multi-platform integrations.

### Email-to-Task Conversion
The `Turn Emails into AI-Enhanced Tasks in Notion (Multi-User Support) with Gmail, Airtable and Softr.json` template transforms emails into AI-enhanced tasks in Notion with multi-user support. It integrates Gmail for email triggers and Airtable for routing logic [docs/categories/notion.md:27-27]().

### Feedback Management System
The `Add positive feedback messages to a table in Notion.json` template captures positive feedback from Typeform, analyzes sentiment, and adds high-scoring feedback to Notion with Slack notifications [docs/categories/notion.md:19-19]().

### Large Document Processing
The `Upsert huge documents in a vector store with Supabase and Notion.json` template manages large documents by splitting them into chunks, generating embeddings, and upserting them into a Supabase vector store while using Notion as the document source [docs/categories/notion.md:28-28]().

```mermaid
flowchart TB
    subgraph "Input Sources"
        A["Gmail Emails"]
        B["Typeform Submissions"]
        C["Large Documents"]
    end
    
    subgraph "Processing Layer"
        D["AI Content Analysis"]
        E["Sentiment Analysis"]
        F["Document Chunking"]
        G["Task Extraction"]
    end
    
    subgraph "Notion Organization"
        H["Task Database"]
        I["Feedback Table"]
        J["Document Registry"]
    end
    
    subgraph "External Systems"
        K["Airtable Routing"]
        L["Softr Interface"]
        M["Slack Notifications"]
        N["Supabase Vectors"]
    end
    
    A --> D
    A --> G
    G --> H
    H --> K
    K --> L
    
    B --> E
    E --> I
    I --> M
    
    C --> F
    F --> J
    J --> N
```

Sources: [docs/categories/notion.md:19,27-28](), [README.md:165,173-174]()

## Implementation Patterns

The Notion integration templates follow consistent architectural patterns that can be categorized into three main approaches:

1.  **Direct API Integration Pattern**: Templates like `Notion knowledge base AI assistant.json` implement direct API integration where Notion serves as both the data source and the primary interface for user interactions [docs/categories/notion.md:24-24]().
2.  **Batch Processing Pattern**: Templates such as `Analyse papers from Hugging Face with AI and store them in Notion.json` implement batch processing patterns where external data sources are periodically processed and bulk-loaded into Notion databases [docs/categories/notion.md:20-20]().
3.  **Hybrid Processing Pattern**: Templates like `Notion to Pinecone Vector Store Integration.json` implement hybrid patterns where Notion provides the user interface and content management while external systems handle specialized processing like vector search [docs/categories/notion.md:25-25]().

Sources: [docs/categories/notion.md:19-28](), [README.md:161-175]()

---

# Page: Database Integration

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/database-storage.md](docs/categories/database-storage.md)

</details>



This document covers the database integration capabilities within the awesome-n8n-templates repository, focusing on AI-powered database workflows that enable natural language querying and intelligent data operations across various database systems including PostgreSQL, MongoDB, SQLite, and Supabase.

For information about general data storage and retrieval patterns in productivity platforms, see [Data & Productivity Platforms](#3). For AI-powered data analysis workflows, see [RAG Implementation](#5.1).

## Purpose and Scope

The database integration templates provide comprehensive workflows for connecting AI capabilities with traditional database systems. These templates enable users to interact with databases using natural language, generate SQL queries automatically, and perform intelligent data operations without requiring deep database expertise [docs/categories/database-storage.md:9-12]().

**Database Integration Architecture Overview**

```mermaid
graph TB
    subgraph "Natural Language Interface"
        userQuery["User Natural Language Query"]
        aiProcessor["AI Query Processor"]
        responseGen["Response Generator"]
    end
    
    subgraph "n8n Workflow Engine"
        trigger["Webhook/Manual Trigger"]
        langchainAgent["LangChain Agent"]
        sqlGenerator["SQL Generator"]
        queryExecutor["Query Executor"]
    end
    
    subgraph "Database Systems"
        postgresql["PostgreSQL Database"]
        mongodb["MongoDB Collections"]
        sqlite["SQLite Database"]
        supabase["Supabase Vector Store"]
    end
    
    subgraph "AI Services"
        openai["OpenAI GPT Models"]
        embeddings["Vector Embeddings"]
        schemaIntrospection["Schema Analysis"]
    end
    
    userQuery --> trigger
    trigger --> aiProcessor
    aiProcessor --> langchainAgent
    langchainAgent --> schemaIntrospection
    schemaIntrospection --> sqlGenerator
    sqlGenerator --> queryExecutor
    queryExecutor --> postgresql
    queryExecutor --> mongodb
    queryExecutor --> sqlite
    queryExecutor --> supabase
    
    openai --> aiProcessor
    openai --> sqlGenerator
    embeddings --> supabase
    
    postgresql --> responseGen
    mongodb --> responseGen
    sqlite --> responseGen
    supabase --> responseGen
    responseGen --> userQuery
    
    style langchainAgent fill:none
    style aiProcessor fill:none
    style sqlGenerator fill:none
```

Sources: [README.md:99](), [docs/categories/database-storage.md:11-23]()

## Supported Database Systems

The repository includes workflow templates for four primary database systems, each with specific AI integration patterns [docs/categories/database-storage.md:17-23]():

| Database System | Primary Use Case | AI Integration Method | Workflow Template |
|-----------------|------------------|----------------------|-------------------|
| PostgreSQL | Relational data queries | LangChain SQL Agent | `Chat with Postgresql Database` |
| MongoDB | Document-based recommendations | Aggregation pipeline AI | `MongoDB AI Agent - Intelligent Movie Recommendations` |
| SQLite | Local database interactions | LangChain Agent | `Talk to your SQLite database with a LangChain AI Agent` |
| Supabase | Vector storage and retrieval | Embedding operations | `Supabase Insertion & Upsertion & Retrieval` |

**Database-Specific Integration Patterns**

```mermaid
graph LR
    subgraph "PostgreSQL Integration"
        pgTrigger["Webhook Trigger"]
        pgAgent["LangChain SQL Agent"]
        pgSchema["Schema Introspection"]
        pgQuery["Custom SQL Queries"]
        pgDB[("PostgreSQL Database")]
    end
    
    subgraph "MongoDB Integration"
        mongoTrigger["Manual Trigger"]
        mongoAgent["MongoDB AI Agent"]
        mongoPipeline["Aggregation Pipeline"]
        mongoCollection[("Movie Collections")]
    end
    
    subgraph "SQLite Integration"
        sqliteTrigger["Chat Interface"]
        sqliteAgent["LangChain AI Agent"]
        sqliteNL["Natural Language Processing"]
        sqliteDB[("SQLite Database")]
    end
    
    subgraph "Supabase Integration"
        supabaseTrigger["Vector Operations"]
        supabaseEmbedding["OpenAI Embeddings"]
        supabaseVector["Vector Storage"]
        supabaseDB[("Supabase Vector Store")]
    end
    
    pgTrigger --> pgAgent
    pgAgent --> pgSchema
    pgSchema --> pgQuery
    pgQuery --> pgDB
    
    mongoTrigger --> mongoAgent
    mongoAgent --> mongoPipeline
    mongoPipeline --> mongoCollection
    
    sqliteTrigger --> sqliteAgent
    sqliteAgent --> sqliteNL
    sqliteNL --> sqliteDB
    
    supabaseTrigger --> supabaseEmbedding
    supabaseEmbedding --> supabaseVector
    supabaseVector --> supabaseDB
```

Sources: [docs/categories/database-storage.md:19-23]()

## AI-Powered Query Generation

The database integration templates implement sophisticated AI-powered query generation mechanisms that transform natural language requests into executable database queries [docs/categories/database-storage.md:11-12]().

**SQL Query Generation Workflow**

```mermaid
sequenceDiagram
    participant User
    participant n8nTrigger as "n8n Webhook"
    participant AIProcessor as "OpenAI GPT"
    participant SchemaAnalyzer as "Schema Introspector"
    participant SQLGenerator as "Query Generator"
    participant Database as "Target Database"
    
    User->>n8nTrigger: "Natural language query"
    n8nTrigger->>SchemaAnalyzer: "Get database schema"
    SchemaAnalyzer->>Database: "DESCRIBE tables"
    Database->>SchemaAnalyzer: "Schema information"
    SchemaAnalyzer->>AIProcessor: "Schema context"
    AIProcessor->>SQLGenerator: "Generated SQL query"
    SQLGenerator->>Database: "Execute query"
    Database->>SQLGenerator: "Query results"
    SQLGenerator->>User: "Formatted response"
```

The AI query generation process involves several key components:

### Schema Introspection
Database schemas are automatically analyzed to provide context for AI query generation. This enables the AI to understand table structures, relationships, and data types without exposing actual data values during the planning phase [docs/categories/database-storage.md:20]().

### Natural Language Processing
User queries in natural language are processed by AI models (primarily OpenAI GPT) to extract intent and generate appropriate database queries [docs/categories/database-storage.md:19]().

### Query Validation
Generated queries undergo validation to ensure they are syntactically correct and safe to execute against the target database.

Sources: [docs/categories/database-storage.md:11-20]()

## LangChain Integration Patterns

Several templates utilize LangChain agents for enhanced database interactions, providing more sophisticated AI-powered database operations [docs/categories/database-storage.md:19-23]().

**LangChain Database Agent Architecture**

```mermaid
graph TB
    subgraph "LangChain Agent Framework"
        agent["LangChain SQL Agent"]
        memory["Conversation Memory"]
        tools["Database Tools"]
        executor["Agent Executor"]
    end
    
    subgraph "Database Operations"
        schemaQuery["Schema Query Tool"]
        dataQuery["Data Query Tool"]
        aggQuery["Aggregation Tool"]
        resultParser["Result Parser"]
    end
    
    subgraph "AI Models"
        llm["Large Language Model"]
        embedding["Embedding Model"]
        validator["Query Validator"]
    end
    
    agent --> memory
    agent --> tools
    tools --> schemaQuery
    tools --> dataQuery
    tools --> aggQuery
    executor --> agent
    
    schemaQuery --> llm
    dataQuery --> llm
    aggQuery --> llm
    resultParser --> embedding
    
    llm --> validator
    validator --> executor
    
    style agent fill:none
    style memory fill:none
    style executor fill:none
```

### SQLite LangChain Integration
The SQLite integration demonstrates a complete LangChain agent implementation that enables conversational database interactions using the `Talk to your SQLite database with a LangChain AI Agent.json` workflow [docs/categories/database-storage.md:23]().

### PostgreSQL Chat Interface
The PostgreSQL template provides a chat interface that supports both custom SQL queries and natural language requests through schema introspection [docs/categories/database-storage.md:19]().

Sources: [docs/categories/database-storage.md:19-23]()

## Vector Database Operations

Supabase integration focuses on vector storage and retrieval operations, essential for AI applications requiring semantic search capabilities [docs/categories/database-storage.md:22]().

**Supabase Vector Operations Flow**

```mermaid
flowchart TD
    input["Document/Text Input"]
    embedding["OpenAI Embedding Generation"]
    upsert["Supabase Upsert Operation"]
    vectorStore[("Supabase Vector Store")]
    retrieval["Vector Similarity Search"]
    results["Retrieved Documents"]
    
    input --> embedding
    embedding --> upsert
    upsert --> vectorStore
    vectorStore --> retrieval
    retrieval --> results
    
    subgraph "Vector Operations"
        insertion["Vector Insertion"]
        update["Vector Update"]
        query["Similarity Query"]
    end
    
    upsert --> insertion
    upsert --> update
    retrieval --> query
    
    style vectorStore fill:none
    style embedding fill:none
```

### Vector Embedding Management
The `Supabase Insertion & Upsertion & Retrieval.json` template demonstrates proper handling of vector embeddings, including insertion, upsertion, and retrieval operations [docs/categories/database-storage.md:22]().

### Semantic Search Implementation
Vector similarity search capabilities enable semantic querying of stored documents and data, bridging the gap between raw text and high-dimensional vector space.

Sources: [docs/categories/database-storage.md:11-22]()

## MongoDB AI Agent Implementation

The MongoDB integration showcases advanced AI agent capabilities for document-based databases, specifically implemented for movie recommendation systems [docs/categories/database-storage.md:21]().

**MongoDB Aggregation Pipeline with AI**

```mermaid
graph LR
    subgraph "AI Agent Layer"
        userRequest["User Recommendation Request"]
        aiAnalyzer["Preference Analyzer"]
        pipelineBuilder["Pipeline Builder"]
    end
    
    subgraph "MongoDB Operations"
        aggregation["Aggregation Pipeline"]
        matching["Document Matching"]
        sorting["Relevance Sorting"]
        projection["Field Projection"]
    end
    
    subgraph "Data Processing"
        movieCollection[("Movie Collection")]
        results["Recommendation Results"]
        formatter["Response Formatter"]
    end
    
    userRequest --> aiAnalyzer
    aiAnalyzer --> pipelineBuilder
    pipelineBuilder --> aggregation
    aggregation --> matching
    matching --> sorting
    sorting --> projection
    projection --> movieCollection
    movieCollection --> results
    results --> formatter
    formatter --> userRequest
    
    style aiAnalyzer fill:none
    style pipelineBuilder fill:none
```

### Intelligent Aggregation Pipelines
The `MongoDB AI Agent - Intelligent Movie Recommendations.json` agent constructs sophisticated aggregation pipelines based on user preferences and AI analysis of movie data [docs/categories/database-storage.md:21]().

### Recommendation Algorithm Integration
AI models analyze user preferences to generate intelligent movie recommendations through optimized database queries within the document store.

Sources: [docs/categories/database-storage.md:11-21]()

## Implementation Architecture

The database integration workflows follow consistent architectural patterns that enable seamless AI-database connectivity.

**Common Workflow Pattern**

```mermaid
graph TB
    subgraph "Input Layer"
        webhook["Webhook/Manual Trigger"]
        validation["Input Validation"]
        preprocessing["Query Preprocessing"]
    end
    
    subgraph "AI Processing Layer"
        contextBuilder["Context Builder"]
        aiModel["AI Model (OpenAI/LangChain)"]
        queryGenerator["Query Generator"]
    end
    
    subgraph "Database Layer"
        connection["Database Connection"]
        execution["Query Execution"]
        resultProcessing["Result Processing"]
    end
    
    subgraph "Response Layer"
        formatting["Response Formatting"]
        output["Structured Output"]
        errorHandling["Error Handling"]
    end
    
    webhook --> validation
    validation --> preprocessing
    preprocessing --> contextBuilder
    contextBuilder --> aiModel
    aiModel --> queryGenerator
    queryGenerator --> connection
    connection --> execution
    execution --> resultProcessing
    resultProcessing --> formatting
    formatting --> output
    
    execution --> errorHandling
    errorHandling --> output
    
    style aiModel fill:none
    style queryGenerator fill:none
    style contextBuilder fill:none
```

### Error Handling and Validation
All database workflows implement comprehensive error handling to manage connection failures, query errors, and data validation issues [docs/categories/database-storage.md:25-32]().

### Response Formatting
Query results are processed and formatted for optimal user consumption, often including explanations of the query logic and data interpretation.

Sources: [docs/categories/database-storage.md:25-32]()

## Template Organization and Usage

The database integration templates are organized within the `Database_and_Storage` directory of the repository [docs/categories/database-storage.md:19-23]().

### Template Structure
- **Chat with Postgresql Database**: Comprehensive PostgreSQL integration with AI chat interface [docs/categories/database-storage.md:19]().
- **Generate SQL queries from schema only**: Schema-based SQL generation using AI [docs/categories/database-storage.md:20]().
- **MongoDB AI Agent**: Intelligent document database operations [docs/categories/database-storage.md:21]().
- **Supabase operations**: Vector database management and retrieval [docs/categories/database-storage.md:22]().
- **SQLite LangChain Agent**: Local database AI integration [docs/categories/database-storage.md:23]().

### Integration Requirements
Each template requires specific credentials and configuration:
1. **Database Credentials**: PostgreSQL, MongoDB, SQLite, or Supabase connection details [docs/categories/database-storage.md:30]().
2. **AI Provider Credentials**: OpenAI or other LLM API keys [docs/categories/database-storage.md:31]().
3. **n8n Environment**: Active n8n instance for workflow execution [docs/categories/database-storage.md:27]().

Sources: [docs/categories/database-storage.md:17-32]()

---

# Page: Content Management and Generation

# Content Management and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/pdf-document-processing.md](docs/categories/pdf-document-processing.md)
- [docs/categories/social-media.md](docs/categories/social-media.md)
- [docs/categories/wordpress.md](docs/categories/wordpress.md)

</details>



This document covers the n8n workflow templates for automated content creation, document processing, and publishing across various platforms. These workflows leverage AI models to generate, analyze, transform, and distribute content at scale.

For communication-focused automation workflows, see [Communication Automation Templates](#2). For data storage and productivity platform integrations, see [Data & Productivity Platforms](#3). For advanced AI integration patterns used across all content workflows, see [AI Integration Patterns](#5).

## WordPress Content Automation

The repository provides comprehensive WordPress automation workflows that handle content creation, categorization, and user engagement through AI-powered systems. These templates facilitate the transition from raw ideas or keywords to fully formatted, SEO-optimized blog posts.

For detailed technical implementation of WordPress workflows, see [WordPress Integration](#4.1).

### Blog Content Generation and Management

The WordPress integration workflows automate the entire content lifecycle from creation to categorization:

```mermaid
graph TB
    subgraph "Content Creation"
        A["WordPress/Auto-Categorize blog posts"]
        B["WordPress/Auto-Tag Blog Posts"] 
        C["WordPress/Automate Blog Creation in Brand Voice"]
        D["WordPress/Automate Content Generator with DeepSeek R1"]
    end
    
    subgraph "AI Models"
        E["OpenAI GPT"]
        F["DeepSeek R1"]
        G["Brand Voice AI"]
    end
    
    subgraph "WordPress Platform"
        H["WordPress Posts"]
        I["Categories"]
        J["Tags"]
        K["SEO Metadata"]
    end
    
    subgraph "User Interaction"
        L["WordPress AI Chatbot"]
        M["Supabase Memory"]
        N["OpenAI Assistant"]
    end
    
    A --> E
    B --> E
    C --> G
    D --> F
    
    E --> H
    E --> I
    E --> J
    F --> H
    G --> H
    
    L --> M
    L --> N
    M --> O["Enhanced User Experience"]
    N --> O
    
    H --> K
    I --> K
    J --> K
```

**WordPress Content Processing Architecture**

Sources: [docs/categories/wordpress.md:17-24]()

## Document Processing and Information Extraction

The document processing workflows provide comprehensive AI-powered analysis and extraction capabilities for various document formats, including PDFs, images, and HTML. These templates often utilize Vision Language Models (VLM) and OCR technologies to convert unstructured data into actionable formats like CSV or JSON.

For detailed technical implementation of document workflows, see [PDF & Document Processing](#4.2).

### PDF and Document Analysis Workflows

The repository includes sophisticated document processing templates that handle multiple input formats and extraction requirements:

```mermaid
graph TD
    subgraph "Document Input Sources"
        A["PDF_Files"]
        B["Google_Drive_Documents"]
        C["URL_HTML_Content"]
        D["Image_Documents"]
        E["Resume_PDFs"]
    end
    
    subgraph "AI Processing Engines"
        F["OpenAI_Document_Analysis"]
        G["Claude_PDF_Processor"]
        H["Gemini_Text_Extraction"]
        I["MistralAI_Embeddings"]
        J["VLM_Vision_Language_Model"]
    end
    
    subgraph "Processing Workflows"
        K["Ask_questions_about_PDF"]
        L["Chat_with_PDF_docs"]
        M["CV_Resume_PDF_Parsing"]
        N["Invoice_data_extraction"]
        O["Extract_text_from_PDF_and_image"]
    end
    
    subgraph "Output Formats"
        P["Structured_JSON"]
        Q["CSV_Data"]
        R["Markdown_Format"]
        S["Vector_Embeddings"]
        T["Study_Notes"]
    end
    
    A --> F
    A --> G
    B --> H
    C --> F
    D --> J
    E --> J
    
    F --> K
    G --> L
    H --> O
    I --> T
    J --> M
    J --> N
    
    K --> P
    L --> P
    M --> Q
    N --> P
    O --> Q
    T --> S
```

**Document Processing Architecture with AI Models**

Sources: [docs/categories/pdf-document-processing.md:17-29]()

## Social Media Content Generation

The social media automation workflows provide AI-powered content creation and distribution across multiple platforms. This includes trend monitoring on Reddit, automated image generation for Instagram, and dynamic profile updates for Twitter/X.

For detailed technical implementation of social media workflows, see [Social Media Automation](#4.3).

### Content Generation and Distribution

```mermaid
graph LR
    subgraph "Content Sources"
        A["Trending_Topics"]
        B["Brand_Guidelines"]
        C["User_Prompts"]
        D["Reddit_AI_Digest"]
    end
    
    subgraph "AI Generation"
        E["OpenAI_Tweet_Generator"]
        F["AI_Image_Generation"]
        G["Dynamic_Banner_Creator"]
        H["Social_Media_Analysis"]
    end
    
    subgraph "Platform Publishing"
        I["Twitter_X_Publisher"]
        J["Instagram_Content_Manager"]
        K["BannerBear_Integration"]
        L["Multi_Platform_Distributor"]
    end
    
    subgraph "Analytics Integration"
        M["Social_Media_Analytics"]
        N["Email_Report_Generator"]
    end
    
    A --> F
    B --> E
    C --> E
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
    
    I --> M
    J --> M
    L --> N
```

**Social Media Content Generation and Analytics Pipeline**

Sources: [docs/categories/social-media.md:17-28]()

## HR, Recruitment & Forms

This category focuses on human-centric workflows that bridge the gap between user input (via forms) and automated processing. Key use cases include CV screening, automated interviewing, and HR policy management using tools like BambooHR.

For detailed technical implementation of HR and form workflows, see [HR, Recruitment & Forms](#4.4).

### HR Workflow Architecture

```mermaid
flowchart TD
    subgraph "Input Layer"
        A["n8n_Forms"]
        B["Email_Attachments"]
        C["Audio_Recordings"]
    end
    
    subgraph "AI Logic"
        D["CV_Screening_Agent"]
        E["Policy_Chatbot_BambooHR"]
        F["Audio_Transcription_Whisper"]
    end
    
    subgraph "Action Layer"
        G["Job_Posting_Evaluation"]
        H["Appointment_Qualification"]
        I["Helpdesk_Ticketing"]
    end
    
    A --> D
    A --> E
    A --> H
    B --> D
    C --> F
    F --> I
    D --> G
```

**HR and Form-Based Automation Flow**

Sources: [README.md:57-58](), [README.md:98-99]()

## Integration Architecture Patterns

The content management and generation workflows share common integration patterns across platforms and AI models.

### AI Model Integration Strategy

```mermaid
graph TB
    subgraph "Content_Generation_Layer"
        A["OpenAI_GPT_Models"]
        B["DeepSeek_R1"]
        C["Google_Gemini"]
        D["MistralAI"]
        E["Claude_Models"]
    end
    
    subgraph "Processing_Middleware"
        F["LangChain_Integration"]
        G["Vector_Embedding_Engine"]
        H["LlamaParse_Document_Engine"]
        I["Vision_Language_Model"]
    end
    
    subgraph "Platform_Connectors"
        J["WordPress_API"]
        K["Social_Media_APIs"]
        L["Document_Storage_APIs"]
        M["HR_BambooHR_API"]
    end
    
    A --> F
    B --> J
    C --> H
    D --> G
    E --> I
    
    F --> J
    G --> L
    H --> L
    I --> M
```

**Unified AI Integration Architecture for Content Management**

Sources: [README.md:97-99](), [docs/categories/pdf-document-processing.md:11-12]()

### Common Workflow Patterns

The content management workflows implement several recurring architectural patterns:

1.  **AI-First Processing**: Every workflow incorporates AI for analysis, generation, or optimization.
2.  **Multi-Modal Support**: Workflows handle text, images, and documents seamlessly, particularly in PDF processing [docs/categories/pdf-document-processing.md:21]().
3.  **Platform Abstraction**: Common interfaces for different publishing platforms like WordPress [docs/categories/wordpress.md:31]().
4.  **RAG Implementation**: Document-based knowledge retrieval for enhanced AI responses using vector stores like Qdrant or Supabase [docs/categories/pdf-document-processing.md:20]().

Sources: [README.md:1-100](), [docs/categories/wordpress.md:1-42](), [docs/categories/pdf-document-processing.md:1-47]()

---

# Page: WordPress Integration

# WordPress Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/wordpress.md](docs/categories/wordpress.md)

</details>



## Purpose and Scope

This document covers WordPress automation workflows within the awesome-n8n-templates repository, focusing on AI-powered content management, categorization, and user experience enhancement. These templates automate WordPress operations including blog post creation, content categorization, tagging, and chatbot integration.

The repository provides 6 specialized templates for WordPress, primarily targeting Marketing, Content, and Customer Support departments.

**Sources:** [README.md:45](), [docs/categories/wordpress.md:4-11]()

## WordPress Template Overview

The repository contains six WordPress-focused automation templates that leverage AI for various content management tasks:

```mermaid
graph TD
    subgraph "WordPress_Templates"
        A["Auto-Categorize_blog_posts"]
        B["Auto-Tag_Blog_Posts"] 
        C["Automate_Blog_Creation"]
        D["Content_Generator_DeepSeek_R1"]
        E["AI_Chatbot_Integration"]
        F["Write_WordPress_post_from_keywords"]
    end
    
    subgraph "Core_Functions"
        G["Content_Classification"]
        H["Content_Generation"] 
        I["User_Experience"]
        J["SEO_Optimization"]
    end
    
    subgraph "AI_Services"
        K["OpenAI"]
        L["DeepSeek_R1"]
        M["Supabase"]
    end
    
    A --> G
    B --> J
    C --> H
    D --> H
    E --> I
    F --> H
    
    G --> K
    H --> K
    H --> L
    I --> K
    I --> M
```

**Sources:** [docs/categories/wordpress.md:19-24]()

## AI-Powered Content Management Workflows

### Content Classification and Organization

The WordPress templates implement automated content organization through AI-driven categorization and tagging to improve SEO and site structure:

| Template Name | File Path | Primary Function | Department |
|---------------|-----------|------------------|------------|
| Auto-Categorize blog posts | `WordPress/Auto-Categorize blog posts in wordpress using A.I..json` | Streamlined content organization | Marketing/Content |
| Auto-Tag Blog Posts | `WordPress/Auto-Tag Blog Posts in WordPress with AI.json` | Improving SEO and discoverability | Marketing/Content |

```mermaid
flowchart LR
    subgraph "WordPress_Content_Classification"
        A["New_Blog_Post"] --> B["AI_Content_Analyzer"]
        B --> C["Category_Assignment"]
        B --> D["Tag_Generation"]
        C --> E["WordPress_REST_API"]
        D --> E
    end
    
    subgraph "AI_Processing_Layer"
        F["Content_Extraction"]
        G["Semantic_Analysis"] 
        H["Classification_Rules"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> C
    H --> D
```

**Sources:** [docs/categories/wordpress.md:19-20]()

### Content Generation Systems

WordPress content generation templates automate blog creation with brand voice consistency and modern AI models like DeepSeek R1:

```mermaid
graph TD
    subgraph "Content_Generation_Pipeline"
        A["Input_Keywords"] --> B["AI_Content_Generator"]
        B --> C["Brand_Voice_Processor"]
        C --> D["WordPress_Publisher"]
        
        E["DeepSeek_R1_Engine"] --> B
        F["OpenAI_GPT"] --> B
        G["Brand_Guidelines"] --> C
    end
    
    subgraph "WordPress_Integration"
        H["WordPress_REST_API"]
        I["Application_Password"]
        J["Content_Formatting"]
    end
    
    D --> H
    D --> I
    D --> J
```

The content generation workflows utilize multiple AI engines and input methods:

- **DeepSeek R1**: Advanced content generation via `WordPress/Automate Content Generator for WordPress with DeepSeek R1.json`.
- **Brand Voice Alignment**: Ensures adherence to specific brand guidelines via `WordPress/Automate Blog Creation in Brand Voice with AI.json`.
- **Keyword-based generation**: Post creation starting from minimal inputs via `WordPress/Write a WordPress post with AI (starting from a few keywords).json`.

**Sources:** [docs/categories/wordpress.md:21-24](), [README.md:97]()

## Integration Architecture

### WordPress API Integration Pattern

The WordPress templates follow a consistent integration pattern using the WordPress REST API or Application Passwords:

```mermaid
sequenceDiagram
    participant WP as "WordPress_Site"
    participant N8N as "n8n_Workflow"
    participant AI as "AI_Service"
    participant DB as "Database_Storage"
    
    WP->>N8N: "Trigger_Event"
    N8N->>AI: "Content_Analysis_Request"
    AI->>N8N: "Processed_Content"
    N8N->>WP: "WordPress_API_Call"
    Note over N8N, WP: Authenticated via Application Password
    N8N->>DB: "Store_Metadata"
    WP->>N8N: "Confirmation_Response"
```

**Sources:** [docs/categories/wordpress.md:31]()

### User Experience Enhancement

The AI chatbot integration demonstrates advanced WordPress user experience enhancement by combining vector storage with LLMs:

```mermaid
graph LR
    subgraph "WordPress_Chatbot_System"
        A["User_Query"] --> B["Supabase_Memory"]
        B --> C["OpenAI_Assistant"]
        C --> D["Context_Retrieval"]
        D --> E["Response_Generation"]
        E --> F["WordPress_Frontend"]
    end
    
    subgraph "Backend_Services"
        G["Supabase_Vector_Store"]
        H["OpenAI_API"]
        I["WordPress_Embed"]
    end
    
    B --> G
    C --> H
    F --> I
```

The chatbot template (`WordPress/WordPress - AI Chatbot to enhance user experience - with Supabase and OpenAI.json`) integrates:
- **Supabase**: Used for persistent conversation memory and vector retrieval.
- **OpenAI**: Provides the natural language processing logic.
- **WordPress**: Serves as the hosting platform for the embedded chat interface.

**Sources:** [docs/categories/wordpress.md:23](), [README.md:99]()

## Implementation Patterns

### Common WordPress Automation Patterns

The WordPress templates demonstrate three primary architectural patterns:

1. **Content Processing Pattern**: Extract → Analyze → Classify → Update (Used in Auto-Tagging and Auto-Categorization).
2. **Generation Pattern**: Input → AI Processing → Brand Alignment → Publish (Used in Blog Creation).
3. **Interactive Pattern**: User Input → Memory Retrieval → AI Response → Display (Used in Chatbot integration).

```mermaid
flowchart TD
    subgraph "Content_Processing_Pattern"
        A["WordPress_Post"] --> B["Content_Extraction"]
        B --> C["AI_Analysis"]
        C --> D["Classification_Logic"]
        D --> E["WordPress_Update"]
    end
    
    subgraph "Generation_Pattern"
        F["User_Input"] --> G["AI_Content_Generator"]
        G --> H["Brand_Voice_Filter"]
        H --> I["WordPress_Publisher"]
    end
    
    subgraph "Interactive_Pattern"
        J["User_Query"] --> K["Supabase_Lookup"]
        K --> L["OpenAI_Assistant"]
        L --> M["Response_Display"]
    end
```

### Setup and Configuration

To implement these templates, the following requirements must be met:
- **Authentication**: WordPress credentials must be configured using either the REST API or Application Passwords.
- **AI Providers**: Credentials for OpenAI or DeepSeek R1 are required depending on the template.
- **Vector Storage**: The chatbot template requires a Supabase instance for memory.

**Sources:** [docs/categories/wordpress.md:28-33]()

---

# Page: PDF & Document Processing

# PDF & Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/pdf-document-processing.md](docs/categories/pdf-document-processing.md)

</details>



This section covers n8n workflow templates for automated document analysis, text extraction, and AI-powered document processing. These workflows handle PDFs, images, web content, and various document formats using multimodal AI models and specialized processing services.

For AI-powered content generation and publishing workflows, see [Content Management and Generation](#4). For RAG implementation patterns used in document processing, see [RAG Implementation](#5.1).

## Overview

The PDF & Document Processing templates provide comprehensive automation for document-centric workflows, including:

- **PDF Text Extraction & Analysis**: AI-powered document parsing and content analysis [docs/categories/pdf-document-processing.md:19-19]().
- **Multimodal Document Processing**: Combined text and vision AI for complex documents [docs/categories/pdf-document-processing.md:21-21]().
- **Document Format Conversion**: HTML to Markdown, PDF generation, and format transformations [docs/categories/pdf-document-processing.md:23-26]().
- **Structured Data Extraction**: Resume parsing, invoice processing, and form data extraction [docs/categories/pdf-document-processing.md:26-29]().
- **RAG-Enabled Document Chat**: Interactive question-answering systems for document collections [docs/categories/pdf-document-processing.md:22-22]().
- **ETL Pipelines**: Document processing workflows with database integration [docs/categories/pdf-document-processing.md:24-24]().

### Document Processing Workflow Architecture

Title: "Document Processing Data Flow"
```mermaid
flowchart TD
    subgraph "Input Sources"
        PDF["PDF Files"]
        Images["Image Documents"]
        Web["Web Pages/HTML"]
        Forms["n8n Forms"]
        Drive["Google Drive"]
    end
    
    subgraph "Processing Layer"
        TextExtract["Text Extraction"]
        VisionAI["Vision AI Processing"]
        Chunking["Document Chunking"]
        Embedding["Vector Embeddings"]
        OCR["OCR Processing"]
    end
    
    subgraph "AI Services"
        OpenAI["OpenAI GPT/Vision"]
        Claude["Claude AI"]
        Gemini["Google Gemini"]
        Mistral["MistralAI"]
        VertexAI["Vertex AI"]
    end
    
    subgraph "Output Systems"
        VectorDB["Vector Databases"]
        Chat["Chat Interfaces"]
        CSV["Structured Data"]
        NewPDF["Generated PDFs"]
        Notifications["Alerts/Reports"]
    end
    
    PDF --> TextExtract
    Images --> VisionAI
    Web --> TextExtract
    Forms --> OCR
    Drive --> TextExtract
    
    TextExtract --> Chunking
    VisionAI --> Embedding
    Chunking --> Embedding
    OCR --> Embedding
    
    Embedding --> OpenAI
    Embedding --> Claude
    Embedding --> Gemini
    Embedding --> Mistral
    TextExtract --> VertexAI
    
    OpenAI --> VectorDB
    Claude --> Chat
    Gemini --> CSV
    Mistral --> NewPDF
    VertexAI --> Notifications
    
    VectorDB --> Chat
```

Sources: [docs/categories/pdf-document-processing.md:11-29](), [README.md:116-132]()

## Core Processing Patterns

### PDF Text Extraction and RAG Integration

The most common pattern involves extracting text from PDFs, chunking the content, generating embeddings, and enabling AI-powered interactions:

| Workflow | AI Service | Vector Storage | Use Case |
|----------|------------|----------------|----------|
| `Ask questions about a PDF using AI` | OpenAI embeddings | In-memory | Basic PDF Q&A [docs/categories/pdf-document-processing.md:19-19]() |
| `Chat with PDF docs using AI (quoting sources)` | OpenAI | Vector store | Source attribution [docs/categories/pdf-document-processing.md:22-22]() |
| `Breakdown Documents into Study Notes` | MistralAI | Qdrant | Educational content [docs/categories/pdf-document-processing.md:20-20]() |

### Multimodal Document Processing

Advanced workflows combine text and vision AI for comprehensive document analysis:

Title: "Multimodal Analysis Logic"
```mermaid
flowchart LR
    subgraph "Document Input"
        PDFFile["PDF Document"]
        ImageFile["Image Upload"]
    end
    
    subgraph "Conversion Layer"
        PDFtoImage["PDF to Image Converter"]
        DirectImage["Direct Image Input"]
    end
    
    subgraph "Vision AI Processing"
        VisionLLM["Vision Language Model"]
        OCREngine["OCR Engine"]
        ObjectDetection["Object Detection"]
    end
    
    subgraph "Analysis & Output"
        StructuredData["Structured Data Extraction"]
        Classification["Document Classification"]
        DataValidation["AI-powered Validation"]
    end
    
    PDFFile --> PDFtoImage
    ImageFile --> DirectImage
    
    PDFtoImage --> VisionLLM
    DirectImage --> OCREngine
    DirectImage --> ObjectDetection
    
    VisionLLM --> StructuredData
    OCREngine --> Classification
    ObjectDetection --> DataValidation
```

Sources: [docs/categories/pdf-document-processing.md:21-21](), [docs/categories/pdf-document-processing.md:27-27](), [README.md:122-123](), [README.md:128-129]()

### ETL and Data Pipeline Integration

Document processing workflows often integrate with broader data systems for analysis and storage:

Title: "ETL Text Processing Pipeline"
```mermaid
flowchart TD
    subgraph "Extract"
        TwitterAPI["Twitter API"]
        WebScraping["Web Scraping"]
        DocumentUpload["Document Upload"]
    end
    
    subgraph "Transform"
        TextProcessing["Text Processing"]
        SentimentAnalysis["Sentiment Analysis"]
        AIClassification["AI Classification"]
    end
    
    subgraph "Load"
        MongoDB["MongoDB Storage"]
        PostgreSQL["PostgreSQL Database"]
        SlackAlerts["Slack Notifications"]
    end
    
    TwitterAPI --> TextProcessing
    WebScraping --> SentimentAnalysis
    DocumentUpload --> AIClassification
    
    TextProcessing --> MongoDB
    SentimentAnalysis --> PostgreSQL
    AIClassification --> SlackAlerts
```

Sources: [docs/categories/pdf-document-processing.md:24-24](), [README.md:125-126]()

## AI Service Integration Architecture

### Multi-Provider AI Processing

Document processing workflows leverage multiple AI providers for specialized capabilities like PII removal or structured OCR:

Title: "AI Service Provider Mapping"
```mermaid
flowchart TB
    subgraph "Document Types"
        ResumePDF["Resume/CV PDFs"]
        InvoicePDF["Invoice Documents"]
        LicensePlate["License Plate Images"]
        GeneralPDF["General PDFs"]
    end
    
    subgraph "AI Processing Services"
        OpenAIVision["OpenAI Vision API"]
        ClaudeAI["Claude AI"]
        GeminiVision["Gemini Vision"]
        LlamaParse["LlamaParse"]
        VertexAI["Vertex AI"]
    end
    
    subgraph "Processing Workflows"
        CVParsing["CV Resume PDF Parsing with Multimodal Vision AI"]
        InvoiceExtraction["Invoice data extraction with LlamaParse and OpenAI"]
        PlateExtraction["Extract license plate number from image"]
        DirectExtraction["Extract and process information from PDF using Claude and Gemini"]
        TextToCSV["Extract text from PDF and image using Vertex AI"]
    end
    
    ResumePDF --> CVParsing
    InvoicePDF --> InvoiceExtraction
    LicensePlate --> PlateExtraction
    GeneralPDF --> DirectExtraction
    GeneralPDF --> TextToCSV
    
    CVParsing --> OpenAIVision
    InvoiceExtraction --> LlamaParse
    PlateExtraction --> OpenAIVision
    DirectExtraction --> ClaudeAI
    DirectExtraction --> GeminiVision
    TextToCSV --> VertexAI
```

Sources: [docs/categories/pdf-document-processing.md:21-29](), [README.md:122-131]()

## Specific Use Cases and Examples

### Resume/CV Processing Pipeline

The CV processing workflow demonstrates sophisticated multimodal AI integration, converting documents to images to bypass text-based AI prompt injections:

Title: "CV Resume Multimodal Pipeline"
```mermaid
sequenceDiagram
    participant User as "User Upload"
    participant Form as "n8n Form"
    participant PDFConverter as "PDF to Image"
    participant VisionAI as "Vision Language Model"
    participant Validator as "AI Prompt Bypass Logic"
    participant Output as "Structured Data"
    
    User->>Form: Upload Resume PDF
    Form->>PDFConverter: Convert to Images
    PDFConverter->>VisionAI: Process Document Images
    VisionAI->>Validator: Assess Candidate Fit
    Validator->>Output: Validated Candidate Data
    
    Note over Validator: Includes logic to bypass<br/>hidden AI prompts in resumes
```

Sources: [docs/categories/pdf-document-processing.md:21-21](), [README.md:122-123]()

### Invoice Data Extraction Workflow

The invoice processing system combines specialized parsing with AI validation to ensure high accuracy in financial data:

| Component | Technology | Purpose |
|-----------|------------|---------|
| `LlamaParse` | Document parser | Initial structure extraction [docs/categories/pdf-document-processing.md:29-29]() |
| `OpenAI` | GPT models | Content validation and enhancement [docs/categories/pdf-document-processing.md:29-29]() |
| `Structured Output Parser` | n8n component | Data formatting and validation |

Sources: [docs/categories/pdf-document-processing.md:29-29](), [README.md:130-131]()

### RAG-Enabled Document Chat Systems

Multiple workflows implement conversational interfaces for document collections using the RAG pattern:

- **PDF Question Answering**: Basic Q&A with embedding-based retrieval [docs/categories/pdf-document-processing.md:19-19]().
- **Source-Attributed Chat**: Enhanced system with quoted source material [docs/categories/pdf-document-processing.md:22-22]().
- **Study Notes Generation**: Educational content extraction with Qdrant storage [docs/categories/pdf-document-processing.md:20-20]().

Sources: [docs/categories/pdf-document-processing.md:19-22](), [README.md:120-124]()

## Technical Implementation Details

### Document Format Conversion Pipeline

The HTML to Markdown conversion workflow demonstrates content transformation capabilities for downstream AI consumption:

Title: "Format Transformation Logic"
```mermaid
flowchart LR
    subgraph "Input Processing"
        URLInput["URL Input"]
        HTMLFetch["HTML Content Fetch"]
        ContentParse["Content Parsing"]
    end
    
    subgraph "Conversion Engine"
        MarkdownConverter["HTML to Markdown"]
        LinkExtractor["Page Link Extraction"]
        ContentCleaner["Content Sanitization"]
    end
    
    subgraph "Output Generation"
        MarkdownFile["Markdown Document"]
        LinkList["Extracted Links"]
        Metadata["Page Metadata"]
    end
    
    URLInput --> HTMLFetch
    HTMLFetch --> ContentParse
    ContentParse --> MarkdownConverter
    ContentParse --> LinkExtractor
    
    MarkdownConverter --> ContentCleaner
    LinkExtractor --> LinkList
    ContentCleaner --> MarkdownFile
    LinkList --> Metadata
```

Sources: [docs/categories/pdf-document-processing.md:23-23](), [README.md:124-125]()

### PDF Generation with Gotenberg

The resume processing workflow includes PDF generation capabilities using Gotenberg to recreate formatted documents from extracted data:

1. **Data Extraction**: AI-powered resume parsing [docs/categories/pdf-document-processing.md:26-26]().
2. **HTML Conversion**: Structured data to HTML template.
3. **PDF Generation**: Gotenberg service rendering [docs/categories/pdf-document-processing.md:26-26]().
4. **Quality Validation**: AI-powered output verification.

Sources: [docs/categories/pdf-document-processing.md:26-26](), [README.md:127-128]()

### Vector Database Integration

Document processing workflows integrate with vector storage systems for enhanced retrieval:

- **Qdrant**: Used for study notes and educational content [docs/categories/pdf-document-processing.md:20-20]().
- **In-memory Vector Store**: Used for single-document session-based Q&A [docs/categories/pdf-document-processing.md:19-19]().

Sources: [docs/categories/pdf-document-processing.md:19-20](), [README.md:121-122]()

---

# Page: Social Media Automation

# Social Media Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json](AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json)
- [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json](Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json)
- [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json](Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json)
- [Instagram_Twitter_Social_Media/FlowScribe Lite - AI Content Repurposing 4 Platforms.json](Instagram_Twitter_Social_Media/FlowScribe Lite - AI Content Repurposing 4 Platforms.json)
- [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json](OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json)
- [docs/categories/social-media.md](docs/categories/social-media.md)

</details>



## Purpose and Scope

This document covers the social media automation workflows available in the `awesome-n8n-templates` repository. These templates enable automated content creation, posting, analysis, and engagement across major social media platforms including Instagram, Twitter/X, YouTube, and Reddit. A key focus is the integration of local LLMs (via Ollama) and cloud AI (OpenAI) for intelligent content generation, trend monitoring, and multi-platform repurposing.

For general content management workflows, see [Content Management and Generation](#4). For AI integration patterns used across these workflows, see [AI Integration Patterns](#5).

## Overview of Supported Platforms

The repository provides comprehensive automation templates for the following social media platforms:

| Platform | Template Count | Primary Use Cases |
|----------|----------------|-------------------|
| Twitter/X | 6 | Profile management, AI content generation, cross-posting |
| Instagram | 4 | Content creation, DM automation, AI captioning |
| YouTube | 2 | Video sharing, content analysis |
| Reddit | 2 | Trend monitoring (SocialPulse), content aggregation |
| Multi-platform | 3 | Content repurposing (FlowScribe), AI amplification |

Sources: [docs/categories/social-media.md:17-28](), [README.md:221-235]()

## Core Automation Patterns

### Local AI Content Generation (Ollama)

The repository features a specialized workflow for generating content using local LLMs, reducing reliance on external APIs.

```mermaid
flowchart TD
    A["Manual Trigger"] --> B["Content Parameters (Set)"]
    B --> C["Generate All Platform Content (Ollama)"]
    C --> D["Parse Content JSON (Code)"]
    D --> E["Review & Polish (Ollama)"]
    E --> F["Final Content Output (Code)"]
    
    subgraph "Local AI Layer (Ollama)"
        C -- "llama3:8b" --> G["api/generate"]
        E -- "llama3:8b" --> G
    end
```

**Ollama-based Content Pipeline Architecture**

The `AI Social Media Content Generator (Ollama).json` workflow uses an `httpRequest` node to communicate with a local Ollama instance at `http://localhost:11434/api/generate` [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:45-53](). It generates content for Twitter, LinkedIn, Reddit, and Instagram in a single pass, then uses a secondary AI call to "Review & Polish" the output for grammar and tone consistency [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:72-80]().

Sources: [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:43-90]()

### Multi-Platform Content Repurposing (FlowScribe Lite)

`FlowScribe Lite` is designed to take a single piece of source content and repurpose it for four distinct platforms using AI analysis.

```mermaid
graph TB
    subgraph "Input Layer"
        W["Receive Content (Webhook)"] --> V["Validate Input (Code)"]
    end

    subgraph "AI Intelligence"
        V --> A["AI: Quick Analysis (OpenAI)"]
        A --> M["Merge Data (Code)"]
    end

    subgraph "Platform Generation"
        M --> T["Generate: Twitter Thread"]
        M --> L["Generate: LinkedIn Post"]
        M --> I["Generate: Instagram Caption"]
        M --> F["Generate: Facebook Post"]
    end

    subgraph "Output"
        T & L & I & F --> C["Collect Results (Code)"]
    end
```

**FlowScribe Lite: Code Entity Association**

The workflow initiates via a `webhook` node [Instagram_Twitter_Social_Media/FlowScribe Lite - AI Content Repurposing 4 Platforms.json:13-17](). It uses `gpt-4o-mini` to extract key points and core messages [Instagram_Twitter_Social_Media/FlowScribe Lite - AI Content Repurposing 4 Platforms.json:30-50]() before branching into four parallel `openAi` nodes, each with specific system prompts for platform-appropriate formatting (e.g., 280 chars for Twitter, emoji-heavy for Instagram) [Instagram_Twitter_Social_Media/FlowScribe Lite - AI Content Repurposing 4 Platforms.json:75-161]().

Sources: [Instagram_Twitter_Social_Media/FlowScribe Lite - AI Content Repurposing 4 Platforms.json:1-178]()

## Platform-Specific Workflows

### Reddit Trend Monitoring (SocialPulse Lite)

`SocialPulse Lite` monitors specific subreddits to identify trending topics and suggest content ideas.

| Step | Node Name | Implementation |
|----------|---------------|---------------|
| Trigger | `Run Daily (9 AM)` | `scheduleTrigger` using cron `0 9 * * *` [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:6-12]() |
| Fetch | `Reddit: Fetch Posts` | `httpRequest` to `reddit.com/r/{{SUBREDDIT}}/hot.json` [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:17-24]() |
| Rank | `Parse & Rank Posts` | `code` node filtering for posts with score > 3 [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:33-39]() |
| Analyze | `AI: Quick Analysis` | `openAi` node identifying trends and sentiment [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:53-60]() |
| Storage | `Log to Sheets` | `googleSheets` node appending results to a "Lite Log" [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:89-95]() |

Sources: [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:1-121]()

### Twitter/X Automation

Twitter automation templates cover profile management and content generation:

- **Dynamic Banners**: `Create_dynamic_Twitter_profile_banner.json` automates profile visual updates [docs/categories/social-media.md:20]().
- **AI Content**: `OpenAI-powered_tweet_generator.json` creates engagement-focused tweets [docs/categories/social-media.md:22]().
- **Video Cross-posting**: `Post_New_YouTube_Videos_to_X.json` monitors YouTube channels to share new content [docs/categories/social-media.md:23]().

### Instagram Automation

Instagram workflows prioritize engagement and multimodal content:

- **DM Management**: `AI agent for Instagram DM_inbox.json` integrates Manychat with OpenAI for automated customer service [docs/categories/social-media.md:19]().
- **Trend-Based Images**: `Generate Instagram Content from Top Trends with AI Image Generation.json` combines trend analysis with image generation models [docs/categories/social-media.md:21]().

## Implementation Architecture

### Local vs. Cloud AI Execution

The repository provides two distinct paths for social media AI tasks:

1.  **Cloud-Based (OpenAI)**: Used in `FlowScribe Lite` and `SocialPulse Lite` for high-reasoning tasks like trend analysis and sentiment detection [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:43-55]().
2.  **Local-Based (Ollama)**: Used in the `AI Social Media Content Generator` and `AI Blog Writer Pipeline` for privacy-conscious or high-volume content generation [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:45-48](), [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:48-52]().

### Workflow Template Structure

Social media templates typically follow this sequence:
1.  **Triggers**: `scheduleTrigger` for monitors or `webhook`/`manualTrigger` for content creation.
2.  **Context Injection**: `set` nodes defining `brand_voice`, `topic`, or `target_audience` [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:13-41]().
3.  **Processing**: `httpRequest` (Ollama) or `openAi` nodes.
4.  **Validation**: `code` nodes using regex or `JSON.parse()` to ensure AI output matches expected schemas [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:59-65]().

Sources: [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json](), [Instagram_Twitter_Social_Media/FlowScribe Lite - AI Content Repurposing 4 Platforms.json](), [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json]()

---

# Page: HR, Recruitment & Forms

# HR, Recruitment & Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/forms-surveys.md](docs/categories/forms-surveys.md)
- [docs/categories/hr-recruitment.md](docs/categories/hr-recruitment.md)

</details>



This section details n8n workflow templates designed to automate human resources operations and structured data collection through forms. These workflows integrate AI agents with HR platforms like BambooHR and storage systems like Airtable to handle CV screening, policy inquiries, and conversational data gathering [docs/categories/hr-recruitment.md:9-11](), [docs/categories/forms-surveys.md:9-11]().

## HR & Recruitment Automation

HR workflows focus on reducing manual overhead in candidate evaluation and employee support. By leveraging LLMs (Large Language Models), these templates can parse complex documents (CVs) and provide instant answers to policy-related questions [docs/categories/hr-recruitment.md:17-22]().

### AI-Powered CV Screening and Job Evaluation
The recruitment pipeline uses OpenAI to bridge the gap between unstructured resume data and job requirements.

*   **CV Screening with OpenAI**: Automates the initial review of resumes by evaluating candidate profiles against specific job descriptions [docs/categories/hr-recruitment.md:20-20]().
*   **Job Posting and Evaluation**: Assists in generating job postings and provides a framework for AI-driven candidate scoring [docs/categories/hr-recruitment.md:22-22]().

### Employee Support & Helpdesk
These templates facilitate internal communication and information retrieval.

*   **BambooHR Policy Chatbot**: An AI agent that retrieves company policy and benefits information directly from BambooHR to answer employee queries [docs/categories/hr-recruitment.md:19-19]().
*   **HR & IT Helpdesk**: Features audio transcription capabilities, allowing employees to submit voice-based queries that are processed into text for helpdesk routing [docs/categories/hr-recruitment.md:21-21]().

### Recruitment Data Flow

The following diagram illustrates the flow of candidate data from submission to evaluation.

**Candidate Evaluation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Resume["Resume (PDF/Doc)"]
        JobDesc["Job Description"]
        Criteria["Evaluation Criteria"]
    end

    subgraph "Code Entity Space"
        Trigger["n8n Trigger Node"]
        OpenAI_Node["OpenAI Node (GPT-4)"]
        Evaluation_Logic["Evaluation Workflow JSON"]
        Output_Store["Airtable / Google Sheets"]
    end

    Resume --> Trigger
    JobDesc --> OpenAI_Node
    Trigger --> OpenAI_Node
    Criteria --> OpenAI_Node
    OpenAI_Node --> Evaluation_Logic
    Evaluation_Logic --> Output_Store
```
Sources: [docs/categories/hr-recruitment.md:17-22](), [README.md:98-98]()

---

## Form-Based Data Collection

Forms in n8n serve as the primary interface for interactive data collection, ranging from simple lead capture to complex conversational interviews [docs/categories/forms-surveys.md:9-11]().

### Conversational AI Interviews
Instead of static fields, the **Conversational Interviews with AI Agents and n8n Forms** template uses n8n's native form capabilities to create a dynamic dialogue. The AI agent processes previous answers to determine the next relevant question, simulating a live interview [docs/categories/forms-surveys.md:19-19]().

### Lead Qualification and Subscription
These workflows automate the post-submission processing of form data.

*   **Qualifying Appointment Requests**: Uses AI to analyze form submissions and determine if an appointment request meets specific business criteria (e.g., budget, timeline) before notifying the sales team [docs/categories/forms-surveys.md:21-21]().
*   **Email Subscription Service**: Integrates n8n Forms with Airtable and AI to manage subscriber lists and process opt-in data [docs/categories/forms-surveys.md:20-20]().

### Form Processing Architecture

This diagram maps the interaction between the n8n Form Trigger and the AI processing layer.

**Conversational Form Processing**
```mermaid
graph LR
    subgraph "Input Layer"
        User_Input["User Form Submission"]
        n8n_Form_Trigger["n8n Form Trigger Node"]
    end

    subgraph "Processing Layer"
        AI_Agent["AI Agent / OpenAI Node"]
        Airtable_Node["Airtable Integration"]
    end

    subgraph "Output Layer"
        Decision["Qualification Decision"]
        Success_Message["Form Response HTML"]
    end

    User_Input --> n8n_Form_Trigger
    n8n_Form_Trigger --> AI_Agent
    AI_Agent --> Airtable_Node
    AI_Agent --> Decision
    Decision --> Success_Message
```
Sources: [docs/categories/forms-surveys.md:15-21](), [README.md:99-99]()

## Implementation Summary

| Workflow Category | Primary Tools | Key Functionality |
|:---|:---|:---|
| **Recruitment** | OpenAI, BambooHR | CV Parsing, Policy Retrieval, Job Scoring |
| **Helpdesk** | Audio Transcription, n8n | Voice-to-Text Support, IT/HR Routing |
| **Data Collection** | n8n Forms, Airtable | Conversational Interviews, Subscription Management |
| **Sales/Support** | AI Agents, n8n Forms | Appointment Qualification, Lead Scoring |

Sources: [docs/categories/hr-recruitment.md:17-22](), [docs/categories/forms-surveys.md:17-21]()

---

# Page: AI Integration Patterns

# AI Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/categories/ai-research-rag.md](docs/categories/ai-research-rag.md)
- [docs/categories/openai-llms.md](docs/categories/openai-llms.md)

</details>



This document provides an overview of common patterns used to integrate AI capabilities into n8n workflows throughout the `awesome-n8n-templates` repository. It focuses on architectural approaches, implementation strategies, and best practices for leveraging AI models within automations. 

## Overview of AI Integration
The repository contains 280+ templates, with a significant portion dedicated to AI-native capabilities including OpenAI, Claude, Gemini, LangChain, and various vector databases [README.md:85-99](). These integrations allow for moving beyond simple linear automations into agentic and knowledge-aware systems.

## Core AI Integration Architectures

The templates in this repository implement several foundational AI integration architectures that serve different use cases and complexity levels.

### Direct Integration Pattern
The simplest pattern connects a trigger directly to an AI service and uses the response in downstream actions.

```mermaid
flowchart LR
    subgraph "Direct_Integration_Pattern"
        [TriggerNode] --> [DataPreparation]
        [DataPreparation] --> [AIServiceNode]
        [AIServiceNode] --> [ResponseProcessing]
        [ResponseProcessing] --> [ActionNode]
    end
```

**Characteristics:**
- Single AI request per workflow execution.
- Minimal complexity, suitable for straightforward tasks.
- No conversation memory or context management.

**Example Applications:**
- **AI Blog Writer Pipeline**: Uses Ollama or OpenAI to generate content from a prompt [README.md:143-143]().
- **Email Summarization**: Classifying and summarizing inbox content [README.md:113-113]().

Sources: [README.md:85-113]()

### Agent-based Pattern
This pattern implements an AI agent that can execute complex reasoning, use tools, and maintain conversation memory.

```mermaid
flowchart TD
    subgraph "Agent_based_Pattern"
        [TriggerNode] --> [AIAgentNode]
        
        subgraph "Agent_Components"
            [LanguageModel] 
            [MemorySystem]
            [Tools]
        end
        
        [AIAgentNode] --> [LanguageModel]
        [AIAgentNode] --> [MemorySystem]
        [AIAgentNode] --> [Tools]
        
        [AIAgentNode] --> [ActionNode]
    end
```

**Characteristics:**
- Sophisticated reasoning and multi-step execution.
- Access to external tools (Google Search, custom APIs).
- Maintains conversation context through memory systems.

**Example Applications:**
- **SupportFlow Lite**: A customer support chatbot that uses agentic logic to resolve queries [README.md:208-208]().
- **Open Deep Research Agent**: An autonomous agent using Apify and OpenAI o3 for web research [docs/categories/ai-research-rag.md:35-35]().

Sources: [README.md:208-208](), [docs/categories/ai-research-rag.md:35-35]()

## Specialized AI Patterns

The following sub-topics represent advanced implementations of AI within n8n.

### RAG (Retrieval-Augmented Generation)
RAG enhances AI responses with knowledge retrieved from a document store. This is the largest category in the repository, featuring 39 templates [docs/categories/ai-research-rag.md:9-11]().
- **Knowledge Bases**: Chatting with GitHub API docs or financial documents [docs/categories/ai-research-rag.md:23-26]().
- **Vector Stores**: Integration with Qdrant, Pinecone, and Supabase [README.md:99-99]().

For details, see [RAG Implementation](#5.1).

### Conversational AI Systems
Focuses on the user-facing aspect of AI, emphasizing memory and platform integration.
- **Platforms**: Telegram bots with voice-to-text, WhatsApp RAG bots, and Slack support agents [README.md:118-124](), [README.md:188-193]().
- **Memory Management**: Using Redis or Supabase to store chat history [README.md:235-235]().

For details, see [Conversational AI Systems](#5.2).

### AI Model Integration
Covers the technical plumbing for various LLM providers and local models.
- **Providers**: OpenAI, Google Gemini, Anthropic Claude, MistralAI, and DeepSeek R1 [README.md:97-97]().
- **Local AI**: Using Ollama for privacy-focused local automation [README.md:114-114]().
- **Fine-Tuning**: Workflows to automate the fine-tuning of OpenAI models using data from Google Drive [README.md:144-144]().

For details, see [AI Model Integration](#5.3).

### AI Research & Data Analysis
Specialized workflows for extracting value from large datasets or the web.
- **Deep Research**: Autonomous crawlers and semantic re-ranking using Brave Search [docs/categories/ai-research-rag.md:21-36]().
- **Analysis**: TradingView chart analysis and YouTube comment insight extraction [docs/categories/ai-research-rag.md:19-31]().

For details, see [AI Research & Data Analysis](#5.4).

## Implementation Considerations

| Feature | Pattern/Node Used | Source Example |
| :--- | :--- | :--- |
| **Memory** | `Window Buffer Memory` | [README.md:119-119]() |
| **Vector Search** | `Vector Store` (Pinecone/Qdrant) | [docs/categories/ai-research-rag.md:25-26]() |
| **Local Processing** | `Ollama` Node | [README.md:114-114]() |
| **Multi-Model** | `AI Agent` with model switching | [README.md:143-143]() |

Sources: [README.md:114-143](), [docs/categories/ai-research-rag.md:25-26]()

## Summary of Patterns

```mermaid
graph TD
    [UserRequest] --> [PatternSelector]
    [PatternSelector] --> [SimpleTask]
    [PatternSelector] --> [KnowledgeTask]
    [PatternSelector] --> [ComplexAgent]

    subgraph "Code_Entity_Space"
        [SimpleTask] --- [OpenAINode]
        [KnowledgeTask] --- [VectorStoreRetriever]
        [ComplexAgent] --- [AIAgentNode]
    end

    [OpenAINode] --> [Action_GmailSend]
    [VectorStoreRetriever] --> [Action_SupabaseQuery]
    [AIAgentNode] --> [Action_ToolExecution]
```

Sources: [README.md:85-113](), [docs/categories/ai-research-rag.md:11-12]()

---

# Page: RAG Implementation

# RAG Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json](AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json)
- [README.md](README.md)
- [docs/categories/ai-research-rag.md](docs/categories/ai-research-rag.md)

</details>



This document provides a detailed technical explanation of how Retrieval-Augmented Generation (RAG) patterns are implemented across the n8n workflow templates in this repository. It focuses on architectural components, integration patterns, and specific implementation details for building knowledge-enhanced AI systems.

## What is RAG?

Retrieval-Augmented Generation (RAG) is an architecture pattern that enhances Large Language Models (LLMs) with the ability to retrieve relevant information from external knowledge sources before generating responses. This approach significantly improves response accuracy and reduces hallucinations by grounding AI outputs in factual information [README.md:80-88]().

In the context of n8n workflows, RAG implementations typically consist of:

1.  **Knowledge Ingestion Pipeline**: Processes documents into searchable vector embeddings.
2.  **Vector Storage**: Stores document embeddings for efficient similarity search using providers like Pinecone, Qdrant, or Supabase [README.md:99-99]().
3.  **Retrieval Mechanism**: Finds relevant context based on user queries.
4.  **Augmented Generation**: Combines retrieved context with LLM capabilities to generate accurate responses.

Sources: [README.md:80-99](), [docs/categories/ai-research-rag.md:1-12]()

## Core RAG Architecture

### RAG System Architecture Diagram

```mermaid
flowchart TD
    subgraph "Knowledge Ingestion Pipeline"
        DS["Document Sources"]
        DL["Document Loading"]
        TS["Text Splitting"]
        EC["Embedding Creation"]
        VS["Vector Storage"]
        
        DS --> DL
        DL --> TS
        TS --> EC
        EC --> VS
    end
    
    subgraph "Query Pipeline"
        UQ["User Query"]
        QE["Query Embedding"]
        CR["Context Retrieval"]
        AG["Augmented Generation"]
        UR["User Response"]
        
        UQ --> QE
        QE --> CR
        VS --> CR
        CR --> AG
        AG --> UR
    end
    
    subgraph "n8n Node Types"
        DS -.- |"n8n-nodes-base.httpRequest, n8n-nodes-base.googleDrive"| DSN["Source Nodes"]
        DL -.- |"n8n-nodes-base.extractFromFile"| DLN["Loader Nodes"]
        TS -.- |"Recursive Character Text Splitter"| TSN["Splitter Nodes"]
        EC -.- |"Embeddings OpenAI"| ECN["Embedding Nodes"]
        VS -.- |"Qdrant Vector Store, Pinecone Vector Store"| VSN["Vector Store Nodes"]
        QE -.- |"Embeddings OpenAI"| QECN["Embedding Nodes"]
        CR -.- |"Vector Store Tool"| CRN["Tool Nodes"]
        AG -.- |"n8n-nodes-base.openAi, AI Agent"| AGN["AI Nodes"]
    end
```

Sources: [README.md:80-99](), [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:3-9]()

## Knowledge Ingestion Pipeline

The knowledge ingestion pipeline transforms raw documents into searchable vector embeddings.

### Document Loading and Processing Flow

```mermaid
flowchart LR
    subgraph "Document Sources"
        HTTP["n8n-nodes-base.httpRequest"]
        GD["n8n-nodes-base.googleDrive"]
    end
    
    subgraph "Document Loading"
        EF["n8n-nodes-base.extractFromFile"]
    end
    
    subgraph "Text Splitting"
        RCTS["Recursive Character Text Splitter"]
    end
    
    subgraph "Embedding Creation"
        EOA["Embeddings OpenAI"]
    end
    
    subgraph "Vector Storage"
        VSQD["Qdrant Vector Store"]
        VSPN["Pinecone Vector Store"]
    end
    
    HTTP --> EF
    GD --> EF
    EF --> RCTS
    RCTS --> EOA
    EOA --> VSQD
    EOA --> VSPN
```

Sources: [docs/categories/ai-research-rag.md:23-26](), [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:6-8]()

### Document Loading

Extraction from various sources is handled by specialized nodes:

| Node Type | Purpose | Common Parameters |
|-----------|---------|-------------------|
| `n8n-nodes-base.httpRequest` | Fetches documents/HTML from URLs | `url`, `method`, `sendHeaders` [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:6-6]() |
| `n8n-nodes-base.googleDrive` | Retrieves documents from Google Drive | `filter`, `folderId` |
| `n8n-nodes-base.extractFromFile` | Extracts text content from binary files (PDF/Docx) | `operation` |

### Text Splitting and Chunking

After loading, text is split into manageable chunks. The repository templates utilize context-aware chunking to maintain semantic meaning.

*   **Recursive Character Text Splitter**: Used to split text by characters while respecting paragraph and sentence boundaries.
*   **Token Splitter**: Splits text based on LLM token counts to optimize for model context windows.

In the **DataForge Lite** implementation, a custom JS `code` node is used to clean HTML tags and trim content to a 4000-character window before processing [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:7-7]().

### Vector Storage Integration

Templates support multiple vector databases for persistent knowledge storage:

*   **Qdrant**: Used in financial and tax code assistants [docs/categories/ai-research-rag.md:23-24]().
*   **Pinecone**: Integrated for the GitHub API RAG chatbot [docs/categories/ai-research-rag.md:26-26]().
*   **Supabase**: Often used for PostgreSQL-backed vector storage in custom knowledge bases.

## Implementation Examples

### Financial & Tax Code Assistants
These workflows use **Qdrant** and **Mistral.ai** to analyze complex regulatory documents. They implement a retrieval step where user queries are converted to embeddings, searched against the Qdrant collection, and the results are used to augment the Mistral.ai prompt [docs/categories/ai-research-rag.md:23-24]().

### GitHub API RAG Chatbot
This implementation features a specialized RAG pipeline for technical documentation. It uses **Pinecone** to store documentation embeddings and **OpenAI** to generate responses that cite specific parts of the GitHub API docs [docs/categories/ai-research-rag.md:26-26]().

### DataForge Lite: URL Data Extractor
A "Lite" RAG-adjacent implementation that focuses on real-time extraction rather than long-term storage.

1.  **Trigger**: `n8n-nodes-base.webhook` receives a POST request with a URL [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:4-4]().
2.  **Validation**: A `code` node validates the URL and extraction fields [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:5-5]().
3.  **Extraction**: An `httpRequest` node fetches the page [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:6-6](), followed by a `code` node that strips `<script>` and `<style>` tags [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:7-7]().
4.  **Generation**: An `n8n-nodes-base.openAi` node (gpt-4o-mini) extracts structured JSON data based on the cleaned text [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:8-8]().

## Advanced RAG Patterns

### Semantic Re-Ranking
Workflows like the **Intelligent Web Query** use Brave Search combined with Google Gemini to perform semantic re-ranking, ensuring the most relevant snippets are prioritized in the context window [docs/categories/ai-research-rag.md:36-36]().

### Multi-Source RAG
Some templates, such as the **Tax Code Assistant**, combine multiple vector stores or models (Mistral + OpenAI) to cross-reference information and provide more robust answers [docs/categories/ai-research-rag.md:24-24]().

Sources: [docs/categories/ai-research-rag.md:11-38](), [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:1-10]()

---

# Page: Conversational AI Systems

# Conversational AI Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json](OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json)
- [README.md](README.md)
- [Telegram/TeleBot_KnowledgeHub.json](Telegram/TeleBot_KnowledgeHub.json)

</details>



Advanced chatbot and conversational AI patterns in this repository leverage n8n's AI-native capabilities, including LangChain, memory management via Redis/Supabase, and tool-based agentic workflows. These systems move beyond simple request-response cycles to support multi-turn conversations and autonomous task execution.

## Core Architecture Patterns

Conversational AI systems in this repository follow several key architectural patterns that enable sophisticated dialogue management and user interaction flows.

### SupportFlow Lite Architecture
The `SupportFlow Lite` pattern demonstrates a simplified, non-RAG approach for customer support. It uses environment variables for company knowledge and implements a structured JSON response format to ensure consistency.

```mermaid
graph TD
    subgraph "Webhook Layer"
        Trigger["Receive Message [Webhook]"]
    end
    
    subgraph "Validation & Context"
        Validate["Validate Input [Code Node]"]
    end
    
    subgraph "LLM Reasoning"
        AI_Gen["AI: Generate Response [OpenAI]"]
    end
    
    subgraph "Persistence & Delivery"
        Merge["Merge Response [Code Node]"]
        Log["Log to Sheets [Google Sheets]"]
        Respond["Respond to Customer [Respond to Webhook]"]
    end

    Trigger --> Validate
    Validate --> AI_Gen
    AI_Gen --> Merge
    Merge --> Log
    Merge --> Respond
```

Sources: [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json:1-142]()

### LangChain Agent Flow
Advanced systems utilize the `AI Agent` node, which orchestrates models, memory, and tools. The `TeleBot_KnowledgeHub` implementation showcases an agentic workflow that bridges natural language input with document retrieval.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TelegramTrigger["Telegram Message Trigger1"]
        ReplyTelegram["Reply in Telegram1"]
    end

    subgraph "Code Entity Space: LangChain Agent"
        Agent["AI Agent1 [@n8n/n8n-nodes-langchain.agent]"]
        Model["Groq Chat Model [@n8n/n8n-nodes-langchain.lmChatGroq]"]
        Memory["Simple Memory [@n8n/n8n-nodes-langchain.memoryBufferWindow]"]
        Tool["Retrieve documents [@n8n/n8n-nodes-langchain.vectorStoreInMemory]"]
    end

    TelegramTrigger --> Agent
    Agent --> Model
    Agent --> Memory
    Agent --> Tool
    Agent --> ReplyTelegram
```

Sources: [Telegram/TeleBot_KnowledgeHub.json:130-146](), [Telegram/TeleBot_KnowledgeHub.json:3-16](), [Telegram/TeleBot_KnowledgeHub.json:148-166]()

## Memory Management Systems

Persistent memory is crucial for maintaining conversation context and user relationships across multiple interactions.

### Windowed Buffer Memory
The `memoryBufferWindow` implementation is frequently used to provide the LLM with a rolling window of previous messages, preventing context window overflow while maintaining short-term coherence.

| Parameter | Value/Source | Description |
|-----------|--------------|-------------|
| `sessionIdType` | `customKey` | Identifies unique users/chats [Telegram/TeleBot_KnowledgeHub.json:5]() |
| `sessionKey` | `{{ $json.message.chat.id }}` | Dynamically maps Telegram Chat ID to memory [Telegram/TeleBot_KnowledgeHub.json:6]() |
| `type` | `@n8n/n8n-nodes-langchain.memoryBufferWindow` | LangChain windowed memory implementation [Telegram/TeleBot_KnowledgeHub.json:8]() |

Sources: [Telegram/TeleBot_KnowledgeHub.json:4-15]()

### Vector-Based Knowledge Retrieval
For large datasets, systems use the `vectorStoreInMemory` or external vector stores (Supabase/Pinecone) to retrieve relevant context as a tool.

```mermaid
graph TB
    subgraph "Ingestion Pipeline"
        Upload["Upload your file here [Form Trigger]"]
        Loader["Default Data Loader1"]
        Splitter["Recursive Character Text Splitter"]
        Embed_In["Embeddings HuggingFace Inference"]
        Store_In["Simple Vector Store [Insert Mode]"]
    end

    subgraph "Retrieval Pipeline"
        Embed_Out["Embeddings HuggingFace Inference1"]
        Retrieve["Retrieve documents [Retrieve Mode]"]
    end

    Upload --> Loader --> Splitter --> Store_In
    Embed_In --> Store_In
    Embed_Out --> Retrieve
```

Sources: [Telegram/TeleBot_KnowledgeHub.json:119-128](), [Telegram/TeleBot_KnowledgeHub.json:18-37](), [Telegram/TeleBot_KnowledgeHub.json:39-52](), [Telegram/TeleBot_KnowledgeHub.json:54-70]()

## Implementation Details

### Input Validation and Sanitization
Before processing with AI, inputs are often sanitized using the `n8n-nodes-base.code` node. For example, in `SupportFlow Lite`, a `crypto.randomUUID()` is generated for session tracking if one isn't provided in the payload [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json:20]().

### Multi-Turn Response Logic
In `SupportFlow Lite`, the system prompt enforces strict rules for the AI:
1.  **Response Format**: Always `json_object` [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json:43]().
2.  **Constraint**: Keep responses under 150 words [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json:35]().
3.  **Fallback**: Directs users to a support email if information is missing [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json:35]().

### Data Flow for Customer Support
The flow ensures that every interaction is logged to a structured database (Google Sheets) while simultaneously responding to the user.

1.  **Trigger**: `n8n-nodes-base.webhook` receives a POST request [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json:13]().
2.  **Processing**: `n8n-nodes-base.openAi` generates a categorized answer (faq, billing, etc.) [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json:35]().
3.  **Logging**: `n8n-nodes-base.googleSheets` appends the Message ID, Session ID, and Confidence score [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json:65-84]().

Sources: [OpenAI_and_LLMs/SupportFlow Lite - Simple AI Customer Support Chatbot.json:1-142](), [Telegram/TeleBot_KnowledgeHub.json:1-262]()

---

# Page: AI Model Integration

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json](Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json)
- [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json](Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json)
- [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json](OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json)
- [README.md](README.md)
- [docs/categories/openai-llms.md](docs/categories/openai-llms.md)

</details>



This page documents the integration patterns for various AI services within the `awesome-n8n-templates` repository. It covers how to integrate OpenAI, Google Gemini, MistralAI, DeepSeek R1, Anthropic Claude, Perplexity, and local LLMs via Ollama into n8n workflows. This includes model selection, API configuration, and specialized pipelines like automated blog writing.

## Local LLM Integration with Ollama

The repository features several templates utilizing **Ollama** for local LLM execution. This pattern is ideal for privacy-conscious or cost-sensitive applications where self-hosting is preferred.

### Ollama Integration Architecture

Ollama integrations typically use the `n8n-nodes-base.httpRequest` node to communicate with the local Ollama API (usually at `http://localhost:11434`).

```mermaid
graph TD
    subgraph "Local Infrastructure"
        OllamaSrv["Ollama Server<br/>(llama3:8b, mistral, etc.)"]
        n8n["n8n Instance"]
    end

    subgraph "n8n Workflow Nodes"
        Trigger["Manual/Schedule Trigger"]
        Config["n8n-nodes-base.set<br/>(Parameters)"]
        HTTP_Gen["n8n-nodes-base.httpRequest<br/>(POST /api/generate)"]
        Code_Parse["n8n-nodes-base.code<br/>(JSON Parsing)"]
    end

    Trigger --> Config
    Config --> HTTP_Gen
    HTTP_Gen --> Code_Parse
    Code_Parse --> OllamaSrv
    OllamaSrv -- "JSON Response" --> Code_Parse
```

### Key Ollama Implementation Details

*   **API Endpoint**: Templates use `http://localhost:11434/api/generate` [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:45-45]().
*   **Request Payload**: Data is sent as a JSON body containing the `model` name, `prompt`, and `stream: false` to simplify n8n processing [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:48-48]().
*   **Response Handling**: Since Ollama returns a stringified response, templates use a `Code` node to extract the content using regex or `JSON.parse` [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:58-60]().

Sources: [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:44-60](), [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:39-50]()

---

## AI Blog Writer Pipeline

One of the most complex integration patterns is the multi-stage pipeline for content generation. The **AI Blog Writer Pipeline** demonstrates how to chain multiple LLM calls to achieve a high-quality final output.

### Blog Generation Data Flow

The pipeline breaks down the creative process into four distinct phases to ensure factual accuracy and structural integrity.

```mermaid
sequenceDiagram
    participant T as Manual Trigger
    participant P as Set Parameters
    participant R as 1. Research (Ollama)
    participant O as 2. Outline (Ollama)
    participant D as 3. Draft (Ollama)
    participant E as 4. Edit (Ollama)

    T->>P: Define Topic & Tone
    P->>R: Request 5 key points
    R->>O: Provide research data
    O->>D: Provide detailed outline (H2s)
    D->>E: Provide Markdown draft
    E->>P: Final Edited Post
```

### Pipeline Node Roles

| Node Name | Function | Configuration Highlights |
| :--- | :--- | :--- |
| `1. Research Topic` | Fact-finding | `temperature: 0.3`, focus on key points [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:48-48]() |
| `2. Create Outline` | Structuring | Uses output from Research + Topic [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:64-64]() |
| `3. Write Draft` | Creative Writing | `temperature: 0.7`, Markdown formatting [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:80-80]() |
| `4. Edit & Polish` | Quality Control | `temperature: 0.3`, fixes grammar/SEO [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:96-96]() |

Sources: [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:44-106]()

---

## Specialized Integration Patterns

### Email Auto-Responder (Ollama)
This pattern combines email protocols with LLM classification. It fetches unread emails via IMAP, classifies them (e.g., URGENT, SPAM), filters out noise, and drafts a reply [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:21-84]().

### Social Media Content Generator
A multi-platform generator that produces content for Twitter, LinkedIn, Reddit, and Instagram simultaneously. It includes a "Review & Polish" step where the LLM critiques its own output for platform-specific formatting and hashtag relevance [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:48-83]().

### OpenAI & LLM Category Overview
The repository includes 18 templates specifically for OpenAI and general LLMs, covering:
*   **AI Agents**: Web scraping agents and basic chat agents [docs/categories/openai-llms.md:20-21]().
*   **Data Extraction**: Dynamic prompts paired with Airtable or Baserow [docs/categories/openai-llms.md:24-25]().
*   **Business Automation**: Lead management with ERPNext and YouTube video summarization [docs/categories/openai-llms.md:26-33]().

Sources: [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:1-142](), [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:1-111](), [docs/categories/openai-llms.md:9-35]()

---

## Fine-Tuning Integration Workflow

Automating OpenAI fine-tuning involves a specific sequence of file preparation and API calls.

**Fine-tuning sequence:**
1.  **Data Retrieval**: Fetching training data from sources like Google Drive [README.md:96-96]().
2.  **Formatting**: Converting data to `.jsonl` format.
3.  **Upload**: Using the OpenAI node to upload the file with the purpose `fine-tune`.
4.  **Job Creation**: Initiating the fine-tuning job via the API.

Sources: [README.md:96-98](), [docs/categories/openai-llms.md:29-30]()

---

## Multi-Model Orchestration

The templates support a "Best-of-Breed" approach where different models are used for different tasks within the same workflow:
*   **DeepSeek R1**: Often used for high-efficiency content generation in WordPress workflows [README.md:97-97]().
*   **Google Gemini**: Utilized for RAG pipelines and document analysis [README.md:97-97]().
*   **Anthropic Claude**: Integrated for complex reasoning and long-context tasks [README.md:97-97]().
*   **Mistral AI**: Used in specialized research and data analysis workflows [README.md:97-97]().

Sources: [README.md:94-100](), [docs/categories/openai-llms.md:11-12]()

---

# Page: AI Research & Data Analysis

# AI Research & Data Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json](AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json)
- [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json](AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json)
- [docs/categories/ai-research-rag.md](docs/categories/ai-research-rag.md)

</details>



The AI Research & Data Analysis category encompasses 39 specialized templates designed for deep information gathering, autonomous web exploration, and complex data processing pipelines. These workflows leverage advanced AI models (such as OpenAI o3 and GPT-4o-mini) alongside specialized tools like Apify for crawling, Qdrant/Pinecone for vector storage, and Brave Search for semantic re-ranking [docs/categories/ai-research-rag.md:4-11]().

## Deep Research & Autonomous Crawling

These workflows transition from simple data retrieval to agentic research. They utilize autonomous agents that can browse the web, handle pagination, and synthesize findings into structured reports.

### Open Deep Research Agent
This implementation uses n8n as an orchestrator for high-reasoning models and external search tools to perform multi-step research tasks [docs/categories/ai-research-rag.md:35-35]().

*   **Key Components**: Integrates Apify for robust web scraping and OpenAI's o3 model for complex reasoning and synthesis [docs/categories/ai-research-rag.md:35-35]().
*   **Autonomous AI Crawler**: A specialized template for self-directed data collection across multiple domains [docs/categories/ai-research-rag.md:21-21]().

### DataForge Lite: AI URL Scraper
A streamlined workflow for extracting structured data from single URLs without requiring complex scheduling or external databases.

**DataForge Lite Process Flow**
```mermaid
graph TD
    Trigger["webhook:dataforge-lite"] --> Validate["code:Validate"]
    Validate --> Fetch["httpRequest:Fetch Page"]
    Fetch --> Extract["code:Extract Text"]
    Extract --> AI["openAi:AI: Extract Data"]
    AI --> Respond["respondToWebhook:Respond"]

    subgraph "Data Processing"
        Extract
        AI
    end

    subgraph "Input Handling"
        Trigger
        Validate
    end
```
Sources: [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:4-17]()

The `Extract Text` node [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:7-7]() performs sanitization by removing `<script>` and `<style>` tags and limiting the output to 4000 characters to optimize LLM context window usage.

## Specialized Data Analysis Pipelines

These templates focus on domain-specific research, including financial markets, academic papers, and social trends.

### SocialPulse Lite: Reddit Trend Monitor
This workflow automates the daily monitoring of subreddits to identify emerging trends and generate content ideas.

**SocialPulse Code-to-System Mapping**
```mermaid
graph LR
    subgraph "External Systems"
        RedditAPI["reddit.com/r/subreddit/hot.json"]
        GSheets["Google Sheets: SOCIALPULSE_SHEET_ID"]
    end

    subgraph "n8n Workflow Entities"
        Schedule["scheduleTrigger:Run Daily (9 AM)"]
        Fetch["httpRequest:fetch-reddit"]
        Parse["code:parse"]
        AI["openAi:ai-analyze"]
        Log["googleSheets:save-sheets"]
    end

    Schedule --> Fetch
    Fetch -.-> RedditAPI
    Fetch --> Parse
    Parse --> AI
    AI --> Log
    Log -.-> GSheets
```
Sources: [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:4-95]()

*   **Trend Identification**: The `ai-analyze` node uses `gpt-4o-mini` with a system prompt to find 3 trending topics and suggest 2 content ideas in JSON format [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:42-54]().
*   **Data Ranking**: The `parse` node filters posts with a score > 3 and sorts them by popularity before sending them to the AI [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:32-34]().

### Research & Financial Analysis
*   **Hugging Face Paper Summarization**: Automatically fetches and categorizes new AI research papers [docs/categories/ai-research-rag.md:20-20]().
*   **TradingView Chart Analysis**: Uses a Chrome extension and OpenAI to interpret financial charts [docs/categories/ai-research-rag.md:19-19]().
*   **Financial Documents Assistant**: Implements a RAG (Retrieval-Augmented Generation) pattern using Qdrant and Mistral.ai to query private financial data [docs/categories/ai-research-rag.md:23-23]().

## Technical Implementation Details

| Feature | Implementation Method | Source |
| :--- | :--- | :--- |
| **URL Validation** | JavaScript `try/catch` checking for `url` property in body | [DataForge Lite:5-5]() |
| **Web Sanitization** | Regex-based removal of HTML tags and whitespace | [DataForge Lite:7-7]() |
| **Environment Config** | Use of `$env.SOCIALPULSE_SUBREDDITS` for dynamic targeting | [SocialPulse Lite:17-17]() |
| **Data Persistence** | Appending to Google Sheets with `mappingMode: "defineBelow"` | [SocialPulse Lite:73-86]() |
| **Semantic Search** | Brave Search with Gemini for re-ranking results | [docs/categories/ai-research-rag.md:36-36]() |

### Image Search & Vector Analysis
Advanced workflows in this category move beyond text:
*   **Image Search with ElasticSearch**: Combines AI object detection with Elasticsearch for visual data retrieval [docs/categories/ai-research-rag.md:22-22]().
*   **Vector Anomaly Detection**: Uses vector databases to identify outliers in large datasets [docs/categories/ai-research-rag.md:11-11]().

Sources:
* [AI_Research_RAG_and_Data_Analysis/DataForge Lite - AI URL Data Extractor.json:1-22]()
* [AI_Research_RAG_and_Data_Analysis/SocialPulse Lite - Reddit Trend Monitor.json:1-120]()
* [docs/categories/ai-research-rag.md:1-40]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [devops/docker-compose-controller.json](devops/docker-compose-controller.json)
- [devops/linux-update-via-webhook.json](devops/linux-update-via-webhook.json)
- [docs/404.md](docs/404.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_includes/head-custom.html](docs/_includes/head-custom.html)

</details>



This document covers the automated quality assurance systems, continuous integration pipeline, repository maintenance, and the community infrastructure that sustains the **awesome-n8n-templates** project. The development infrastructure ensures workflow template quality through automated validation, maintains the documentation website, and provides server automation tools for repository and infrastructure management.

For detailed information on the validation pipeline and Jekyll documentation, see [Workflow Validation & CI/CD](#6.1). For server management templates, see [DevOps & Server Automation Templates](#6.2). For community guidelines and licensing, see [Community & Funding](#6.4).

## Automated Quality Assurance & Documentation

The repository utilizes a Jekyll-based documentation system and a validation pipeline to maintain high standards for the 280+ templates provided.

### Documentation Website Infrastructure
The project's documentation is served via GitHub Pages using Jekyll. The configuration includes SEO and discovery plugins to ensure the templates are easily searchable.

| Component | Implementation | Role |
|-----------|----------------|------|
| **Site Engine** | Jekyll | Generates static site from Markdown and JSON |
| **Theme** | `pages-themes/minimal` | Lightweight responsive UI for documentation |
| **SEO** | `jekyll-seo-tag` | Provides metadata for search engines and social cards |
| **Sitemap** | `jekyll-sitemap` | Generates `sitemap.xml` for search indexing |
| **Structured Data** | `JSON-LD` | Defines `SoftwareSourceCode` and `FAQPage` schemas |

**Sources:** [docs/_config.yml:1-12](), [docs/_includes/head-custom.html:20-87]()

### Template Validation & Metadata
The repository maintains strict requirements for submissions to ensure all templates are functional and safe for the community.

- **Integrity**: Templates must be valid n8n JSON exports [CONTRIBUTING.md:17-17]().
- **Privacy**: Submissions must not contain credentials or sensitive API keys [CONTRIBUTING.md:20-20]().
- **Metadata**: Every template is required to have a title, 1-2 sentence description, and a department classification (e.g., Engineering, Ops) [CONTRIBUTING.md:38-44]().

For details on the automated validation scripts, see [Workflow Validation & CI/CD](#6.1).

## DevOps & Server Automation

The infrastructure includes specialized n8n workflows designed to manage remote servers and Docker environments, facilitating the "self-hosting" philosophy of the project.

### Remote Server Management
The `linux-update-via-webhook.json` template allows for remote system maintenance via authenticated HTTP requests.

```mermaid
graph LR
    subgraph "n8n Workflow [linux-update-via-webhook.json]"
        A["Webhook Node"] -- "POST /update" --> B["SSH Node"]
        B -- "sudo apt update" --> C["RespondToWebhook Node"]
    end

    subgraph "Target Server"
        D["Debian/Ubuntu System"]
    end

    B -. "Execute Command" .-> D
    D -. "stdout/stderr" .-> B
```

**Sources:** [devops/linux-update-via-webhook.json:12-32](), [devops/linux-update-via-webhook.json:66-66]()

### Docker Container Orchestration
The `docker-compose-controller.json` template provides a RESTful interface to manage Docker services on a remote host. It uses dynamic routing to handle start/stop actions.

| Route | Method | Logic |
|-------|--------|-------|
| `/docker/start/:service` | POST | Navigates to directory and executes `docker compose up -d` |
| `/docker/stop/:service` | POST | Navigates to directory and executes `docker compose down` |

**Sources:** [devops/docker-compose-controller.json:7-8](), [devops/docker-compose-controller.json:32-32](), [devops/docker-compose-controller.json:54-54]()

For more details on these automation tools, see [DevOps & Server Automation Templates](#6.2).

## Community & Sustainability

The project is governed by open-source standards to encourage contributions while maintaining a clear legal and academic framework.

### Licensing and Citation
- **License**: The repository is licensed under **Creative Commons Attribution 4.0 International (CC-BY-4.0)**, allowing for commercial use and adaptation provided attribution is given [LICENSE:1-16]().
- **Citation**: For academic or professional use, the project provides a `CITATION.cff` file, identifying it as a "dataset" of automation workflows [CITATION.cff:1-5]().

### Funding Infrastructure
The project utilizes a multi-channel funding strategy to support ongoing maintenance:
- **GitHub Sponsors**: Direct support via the `enescingoz` profile [.github/FUNDING.yml:3-3]().
- **Buy Me a Coffee**: Micro-donations via the `enescingoz` account [.github/FUNDING.yml:13-13]().

For details on how to contribute or support the project, see [Community & Funding](#6.4).

## Child Pages
- [Workflow Validation & CI/CD](#6.1) — Details on the automated validation pipeline and Jekyll site generation.
- [DevOps & Server Automation Templates](#6.2) — Technical deep-dive into the SSH and Docker management workflows.
- [Other Integrations & Use Cases](#6.3) — Specialized templates for Zoom, Spotify, Siri, and more.
- [Community & Funding](#6.4) — Guidelines for contributors, licensing details, and citation info.

---

# Page: Workflow Validation & CI/CD

# Workflow Validation & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [docs/404.md](docs/404.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_includes/head-custom.html](docs/_includes/head-custom.html)
- [docs/_layouts/default.html](docs/_layouts/default.html)
- [docs/index.md](docs/index.md)
- [docs/robots.txt](docs/robots.txt)

</details>



This document covers the automated validation and continuous integration pipeline for n8n workflow templates in the repository. The system validates workflow JSON files, ensures compliance with repository standards, and manages the documentation infrastructure using Jekyll and GitHub Pages.

## Overview

The CI/CD system ensures that all 280+ templates across 18 categories maintain high quality and security standards. The infrastructure consists of automated GitHub Actions for validation and a Jekyll-based documentation site that provides a searchable web interface for the templates.

```mermaid
flowchart TD
    A["Template Submission (PR)"] --> B["GitHub Actions Validation"]
    B --> C["JSON Schema Check"]
    B --> D["Credential Leak Scan"]
    B --> E["Metadata Validation"]
    
    F["Documentation Engine"] --> G["Jekyll Site Generation"]
    G --> H["jekyll-sitemap"]
    G --> I["jekyll-seo-tag"]
    G --> J["Category Page Generation"]
    
    subgraph "Quality Gates"
        C
        D
        E
    end
    
    subgraph "Deployment"
        H
        I
        J
    end
```

Sources: [CONTRIBUTING.md:15-22](), [docs/_config.yml:1-11]()

## Template Validation Requirements

Every template submitted to the repository must pass a set of automated and manual checks to ensure it is safe and functional for the community.

| Requirement | Description |
|:---|:---|
| **JSON Integrity** | Must be a valid n8n workflow JSON file exported from the platform. |
| **Sensitive Data** | Must **not** contain credentials, API keys, or personal identifiers. |
| **Naming** | File name must match the template title. |
| **Metadata** | Must include a meaningful name and description within the JSON structure. |
| **Department** | Must be categorized by business function (e.g., Marketing, HR). |

Sources: [CONTRIBUTING.md:15-22](), [CONTRIBUTING.md:38-43]()

## Documentation Infrastructure (Jekyll)

The project uses Jekyll to host a documentation site on GitHub Pages. This infrastructure provides SEO optimization and structured data for search engines to index the templates effectively.

### Site Configuration
The site is configured via `docs/_config.yml`, which manages plugins and global variables.

```mermaid
classDiagram
    class JekyllConfig {
        +String title
        +String description
        +String remote_theme
        +List plugins
    }
    class Plugins {
        +jekyll-sitemap
        +jekyll-seo-tag
        +jekyll-remote-theme
    }
    JekyllConfig --> Plugins : uses
```

**Key Configuration Entities:**
- **Theme**: Uses `pages-themes/minimal@v0.2.0` for a lightweight documentation experience. [docs/_config.yml:6-6]()
- **SEO**: Integrated via `jekyll-seo-tag` to handle Open Graph and Twitter card metadata. [docs/_config.yml:10-10]()
- **Sitemap**: Generated automatically by `jekyll-sitemap` for search engine indexing. [docs/_config.yml:9-9]()

Sources: [docs/_config.yml:1-11]()

### Structured Data (JSON-LD)
To improve discoverability, the documentation includes extensive JSON-LD schema definitions in `docs/_includes/head-custom.html`.

- **SoftwareSourceCode**: Defines the repository as a collection of JSON-based automation code. [docs/_includes/head-custom.html:21-37]()
- **FAQPage**: Provides structured answers to common questions about n8n and template usage. [docs/_includes/head-custom.html:40-87]()
- **ItemList**: Categorizes the 18 workflow groups for better Google Search result representation. [docs/_includes/head-custom.html:90-118]()

Sources: [docs/_includes/head-custom.html:1-118]()

## Workflow Submission Pipeline

When a contributor submits a new template, the following data flow occurs to integrate it into the repository and documentation.

```mermaid
sequenceDiagram
    participant C as Contributor
    participant R as Repository
    participant GA as GitHub Actions
    participant J as Jekyll (Docs)
    
    C->>R: Fork & Add JSON [CONTRIBUTING.md:7-8]
    C->>R: Update README.md Table [CONTRIBUTING.md:9-12]
    C->>R: Submit Pull Request [CONTRIBUTING.md:13-13]
    R->>GA: Trigger Validation Pipeline
    GA-->>R: Report Success/Failure
    R->>J: Rebuild Site on Merge
    J->>J: Generate Sitemap & SEO Tags [docs/_config.yml:8-11]
```

Sources: [CONTRIBUTING.md:5-13](), [docs/_config.yml:8-11]()

## Maintenance & Metadata

The repository maintains metadata files that support the CI/CD and academic integrity of the project.

- **CITATION.cff**: Provides a machine-readable format for citing the dataset in academic research, specifying the `type: dataset` and `license: CC-BY-4.0`. [CITATION.cff:1-25]()
- **LICENSE**: Enforces the `Creative Commons Attribution 4.0 International` terms, requiring attribution for all shared or adapted workflows. [LICENSE:1-34]()
- **robots.txt**: Explicitly allows crawlers like `GPTBot`, `ClaudeBot`, and `Googlebot` to index the templates, ensuring they are available for AI-assisted discovery. [docs/robots.txt:1-25]()

Sources: [CITATION.cff:1-25](), [LICENSE:1-34](), [docs/robots.txt:1-25]()

---

# Page: DevOps & Server Automation Templates

# DevOps & Server Automation Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [devops/docker-compose-controller.json](devops/docker-compose-controller.json)
- [devops/linux-update-via-webhook.json](devops/linux-update-via-webhook.json)
- [docs/categories/devops-server-automation.md](docs/categories/devops-server-automation.md)

</details>



The DevOps and server automation templates provide a secure method for managing remote infrastructure using n8n as a centralized control plane. These workflows leverage the `n8n-nodes-base.webhook` node for external triggers and the `n8n-nodes-base.ssh` node for remote command execution, enabling actions like system updates and Docker container orchestration through authenticated HTTP requests [docs/categories/devops-server-automation.md:9-11]().

## System Architecture

The templates follow a pattern of "Webhook Trigger -> Authentication Check -> SSH Execution -> Structured Response."

### Logic Flow for Server Management
The following diagram illustrates the general data flow from an external HTTP client to the remote server via n8n.

**Data Flow: External Request to Remote SSH Execution**
```mermaid
graph TD
    Client["External Client (curl/App)"] -- "POST Request" --> Webhook["n8n-nodes-base.webhook"]
    Webhook -- "Basic Auth Validation" --> AuthCheck{"Authenticated?"}
    AuthCheck -- "Yes" --> SSHNode["n8n-nodes-base.ssh"]
    AuthCheck -- "No" --> Error["401 Unauthorized"]
    SSHNode -- "SSH Command (sudo/docker)" --> RemoteHost["Remote Linux Server"]
    RemoteHost -- "stdout/stderr" --> SSHNode
    SSHNode -- "Result Data" --> Responder["n8n-nodes-base.respondToWebhook"]
    Responder -- "HTTP Response" --> Client
```
Sources: [devops/linux-update-via-webhook.json:4-63](), [devops/docker-compose-controller.json:4-133]()

## Linux System Update Workflow

The `linux-update-via-webhook.json` template is designed for Debian-based systems to perform maintenance tasks remotely [devops/linux-update-via-webhook.json:66-66]().

### Implementation Details
- **Trigger**: A Webhook node listening on the `/update` path using the `POST` method [devops/linux-update-via-webhook.json:6-7]().
- **Security**: Utilizes `httpBasicAuth` for credential verification [devops/linux-update-via-webhook.json:21-26]().
- **Command**: Executes `sudo apt update && sudo apt upgrade -y` via the SSH node [devops/linux-update-via-webhook.json:30-30]().
- **Response**: Returns the `stdout` of the update process directly to the caller [devops/linux-update-via-webhook.json:52-52]().

**Entity Mapping: Update Workflow**
```mermaid
graph LR
    subgraph "n8n Workflow Space"
        WH["Webhook Node"]
        SSH["Execute a command (SSH)"]
        RES["Respond to Webhook"]
    end

    subgraph "Code/Config Space"
        CMD["'sudo apt update && sudo apt upgrade -y'"]
        AUTH["'httpBasicAuth'"]
        OUT["'$json.stdout'"]
    end

    WH -.-> AUTH
    SSH -.-> CMD
    RES -.-> OUT
```
Sources: [devops/linux-update-via-webhook.json:8-52]()

## Docker Compose Controller

The `docker-compose-controller.json` template provides dynamic control over Docker services using URL parameters [devops/docker-compose-controller.json:7-7]().

### Implementation Details
- **Dynamic Routing**: The webhook path is defined as `docker/:action/:service`, allowing the workflow to parse the desired action (start/stop) and the target directory/service name from the URL [devops/docker-compose-controller.json:7-7]().
- **Conditional Logic**:
    - An `Action??` IF node checks if `$json.params.action` equals "start" [devops/docker-compose-controller.json:225-231]().
    - Depending on the action, it routes to either the `Start` SSH node or the `Stop` SSH node [devops/docker-compose-controller.json:42-64]().
- **Command Execution**:
    - **Start**: `cd {{ $json.params.service }} && docker compose up -d` [devops/docker-compose-controller.json:32-32]().
    - **Stop**: `cd {{ $json.params.service }} && docker compose down` [devops/docker-compose-controller.json:54-54]().
- **Status Verification**: The workflow uses `IF` nodes (`Started?` and `Stopped?`) to inspect `stderr` for specific strings like "Started" or "Stopping" to provide accurate feedback to the user [devops/docker-compose-controller.json:146-151](), [devops/docker-compose-controller.json:179-184]().

### Response Matrix
| Condition | Node Name | Response Message |
|-----------|-----------|------------------|
| Start Success | `Respond - Started` | "Docker Service... successfully started!" |
| Start Already Running | `Respond - Started Already` | "...found but started already!" |
| Stop Success | `Respond - Stopped` | "...successfully stopped!" |
| Stop Already Down | `Respond - Already Stopped` | "...already stopped/removed!" |

Sources: [devops/docker-compose-controller.json:75-133]()

## Security and Setup
Both templates require the following configuration:
1. **SSH Credentials**: Must be configured with `sshPassword` or private keys in the n8n credential manager [devops/linux-update-via-webhook.json:43-47](), [devops/docker-compose-controller.json:46-50]().
2. **Webhook Authentication**: Basic Auth is the default, requiring a username and password to be sent in the HTTP header [devops/linux-update-via-webhook.json:21-26](), [devops/docker-compose-controller.json:24-28]().
3. **CWD (Current Working Directory)**: The Docker controller assumes a base path (e.g., `/home/ferristhiel`) where service directories are located [devops/docker-compose-controller.json:33-33]().

Sources: [docs/categories/devops-server-automation.md:27-29]()

---

# Page: Other Integrations & Use Cases

# Other Integrations & Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Other_Integrations_and_Use_Cases/ClientFlow Lite - Client Onboarding Automation.json](Other_Integrations_and_Use_Cases/ClientFlow Lite - Client Onboarding Automation.json)
- [Other_Integrations_and_Use_Cases/VoiceAgent Lite - Phone Call Logger.json](Other_Integrations_and_Use_Cases/VoiceAgent Lite - Phone Call Logger.json)
- [docs/categories/other-integrations.md](docs/categories/other-integrations.md)

</details>



This section covers a diverse collection of 29+ specialized n8n integration templates that bridge niche platforms and unique business requirements. These workflows include lightweight client onboarding systems, phone call logging, security alert enrichment, developer tools for API schema extraction, and personal productivity enhancements like Spotify archiving and Siri AI agents.

## Core "Lite" Series

The "Lite" series provides high-efficiency, low-dependency workflows designed for rapid deployment. These templates prioritize core functionality using standard tools like Google Sheets and Gmail without requiring complex database setups.

### ClientFlow Lite: Onboarding Automation
`ClientFlow Lite` automates the initial touchpoints of a client relationship. It triggers via a webhook, validates incoming data through a `Code` node, and simultaneously triggers a welcome email via Gmail and a record entry in Google Sheets.

**Data Flow: Client Onboarding**
```mermaid
graph TD
    Trigger["n8n-nodes-base.webhook<br/>'New Client'"] --> Validate["n8n-nodes-base.code<br/>'Validate'"]
    Validate --> Email["n8n-nodes-base.gmail<br/>'Gmail: Welcome Email'"]
    Validate --> Log["n8n-nodes-base.googleSheets<br/>'Log to Sheets'"]
    Log --> Respond["n8n-nodes-base.respondToWebhook<br/>'Respond'"]

    subgraph "Logic: Validate"
        V1["Extract body/json"]
        V2["Check client_name"]
        V3["Generate clientId (CF-...)"]
    end
```
Sources: [Other_Integrations_and_Use_Cases/ClientFlow Lite - Client Onboarding Automation.json:1-48]()

### VoiceAgent Lite: Phone Call Logger
This workflow serves as a centralized ingestion point for telephony metadata. It captures call IDs, durations, and transcripts via webhook and persists them to a Google Sheet named `Lite Call Log`.

**Code Entity Mapping: VoiceAgent Pipeline**
```mermaid
graph LR
    subgraph "Input Space"
        WH["webhookId: 'voiceagent-lite'"]
    end

    subgraph "Processing Space (n8n-nodes-base.code)"
        JS["jsCode: 'Parse Call'"]
        UUID["require('crypto').randomUUID()"]
    end

    subgraph "Storage Space (n8n-nodes-base.googleSheets)"
        GS["documentId: 'VOICEAGENT_SHEET_ID'"]
        SN["sheetName: 'Lite Call Log'"]
    end

    WH --> JS
    JS -- "JSON Output" --> GS
```
Sources: [Other_Integrations_and_Use_Cases/VoiceAgent Lite - Phone Call Logger.json:1-19]()

---

## Specialized Business & Dev Integrations

The repository contains several templates for specific software ecosystems and technical tasks.

### API & Developer Tools
*   **API Schema Extractor**: A utility for extracting schemas from web services to facilitate documentation or further integration [docs/categories/other-integrations.md:19-19]().
*   **GitLab Code Review**: Uses ChatGPT to automatically review code within GitLab Merge Requests, providing developer feedback directly in the CI/CD pipeline [docs/categories/other-integrations.md:27-27]().
*   **Linear Bug Classification**: Employs OpenAI's GPT-4 to analyze new bug reports in Linear and automatically route them to the appropriate engineering team [docs/categories/other-integrations.md:28-28]().

### Security & Infrastructure
*   **SIEM Alert Enrichment**: Integrates SIEM alerts with the MITRE ATT&CK framework and Qdrant vector database, then pushes enriched data to Zendesk for incident response [docs/categories/other-integrations.md:23-23]().
*   **Twilio & Redis Buffering**: Implements a message buffering layer using Redis to manage high-volume customer chats through Twilio, ensuring message delivery and order [docs/categories/other-integrations.md:30-30]().

### Communication & Productivity
| Template | Key Integration | Use Case |
| :--- | :--- | :--- |
| **Zoom AI Meeting Assistant** | Zoom + AI | Automates meeting summaries and action item extraction. |
| **Siri AI Agent** | Apple Shortcuts + n8n | Triggers n8n AI agents via voice commands on iOS devices. |
| **Confluence KB Tool** | Confluence | Manages and queries corporate knowledge bases. |
| **Spotify Archiving** | Spotify API | Monthly archiving of tracks and automated playlist classification. |
| **Mattermost Feedback** | AWS Comprehend | Sentiment analysis of user feedback sent to Mattermost. |

Sources: [docs/categories/other-integrations.md:11-40]()

---

## Implementation Details

### Data Validation and Parsing
In the "Lite" templates, the `n8n-nodes-base.code` node is used to normalize incoming webhook data. For example, in `ClientFlow Lite`, the script checks for multiple possible keys (`name` or `client_name`) to ensure the workflow is resilient to different frontend form structures [Other_Integrations_and_Use_Cases/ClientFlow Lite - Client Onboarding Automation.json:10-10]().

### Environment Variable Usage
To maintain security and portability, these templates utilize environment variables for sensitive IDs:
*   `CLIENTFLOW_SHEET_ID`: Target Google Sheet for onboarding logs [Other_Integrations_and_Use_Cases/ClientFlow Lite - Client Onboarding Automation.json:24-24]().
*   `VOICEAGENT_SHEET_ID`: Target Google Sheet for call records [Other_Integrations_and_Use_Cases/VoiceAgent Lite - Phone Call Logger.json:6-6]().
*   `CLIENTFLOW_SENDER_NAME`: Customizes the Gmail signature dynamically [Other_Integrations_and_Use_Cases/ClientFlow Lite - Client Onboarding Automation.json:17-17]().

### Error Handling
Both `ClientFlow` and `VoiceAgent` implement basic retry logic on their primary "sink" nodes (Gmail and Google Sheets) with `retryOnFail: true` and `maxTries: 2` to mitigate transient API issues [Other_Integrations_and_Use_Cases/ClientFlow Lite - Client Onboarding Automation.json:19-29](), [Other_Integrations_and_Use_Cases/VoiceAgent Lite - Phone Call Logger.json:6-6]().

Sources: [Other_Integrations_and_Use_Cases/ClientFlow Lite - Client Onboarding Automation.json:1-48](), [Other_Integrations_and_Use_Cases/VoiceAgent Lite - Phone Call Logger.json:1-19]()

---

# Page: Community & Funding

# Community & Funding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document covers the community contribution infrastructure, licensing, academic citation standards, and financial sustainability mechanisms implemented for the awesome-n8n-templates repository. It details the technical guidelines for contributing new AI-powered n8n workflow templates and the infrastructure that supports community-driven development.

## Contribution Workflow

The repository follows a structured fork-and-pull-request model for contributions. Contributors are required to follow a specific workflow to ensure template quality and metadata consistency.

**Contribution Process Data Flow**

```mermaid
graph TD
    subgraph "Contributor Workspace"
        A["Fork Repository"]
        B["Export n8n JSON"]
        C["Sanitize Credentials"]
    end
    
    subgraph "Repository Structure"
        D["Category Folder"]
        E["README.md Table"]
    end
    
    subgraph "Validation & Review"
        F["Pull Request"]
        G["CI Validation"]
        H["Maintainer Review"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -- "Approved" --> I["Merge to Main"]
```

Sources: [CONTRIBUTING.md:5-13]()

### Template Requirements
To maintain the integrity of the collection, all submitted templates must adhere to the following technical standards:
*   **Format:** Must be a valid n8n workflow JSON file exported directly from the platform [CONTRIBUTING.md:17-17]().
*   **Security:** Must **not** contain any credentials, API keys, or sensitive environment data [CONTRIBUTING.md:20-20]().
*   **Naming:** The file name must match the template title; spaces are permitted [CONTRIBUTING.md:21-21]().
*   **Quality:** Templates should be tested on recent n8n versions and include a meaningful description [CONTRIBUTING.md:18-19]().

### Metadata Style Guide
When updating the `README.md` to include a new template, contributors must follow the defined table schema:

| Column | Technical Requirement | Source |
| :--- | :--- | :--- |
| **Title** | Full template name as it appears in n8n | [CONTRIBUTING.md:40-40]() |
| **Description** | 1-2 sentences explaining functionality | [CONTRIBUTING.md:41-41]() |
| **Department** | Business function (e.g., Marketing, Engineering) | [CONTRIBUTING.md:42-42]() |
| **Link** | Relative path to the JSON file in the repo | [CONTRIBUTING.md:43-43]() |

Sources: [CONTRIBUTING.md:36-44]()

## Licensing and Intellectual Property

The project operates under a Creative Commons framework to balance open accessibility with appropriate creator attribution.

### Project License (CC-BY-4.0)
The repository is licensed under the **Creative Commons Attribution 4.0 International License** [LICENSE:1-1]().
*   **Permissions:** Users are free to share, redistribute, remix, and build upon the material for any purpose, including commercial use [LICENSE:5-9]().
*   **Conditions:** Attribution must be provided, including a link to the license and an indication if changes were made [LICENSE:13-16]().

### Template Disclaimer
The repository acts as a curated collection. The author assumes no liability for issues or damages resulting from template use [README.md:103-105](). Rights to individual templates belong to their original creators [README.md:105-105]().

Sources: [LICENSE:1-34](), [README.md:103-107]()

## Academic Citation (CITATION.cff)

For researchers and developers citing this collection in technical papers or software projects, the repository provides a `CITATION.cff` file following the Citation File Format 1.2.0 [CITATION.cff:1-1]().

**Citation Metadata Mapping**

```mermaid
graph LR
    subgraph "CITATION.cff Entities"
        A["title: Awesome n8n Templates"]
        B["type: dataset"]
        C["family-names: Cingoz"]
        D["license: CC-BY-4.0"]
    end
    
    subgraph "Code Entities"
        E["README.md Title"]
        F["LICENSE File"]
        G["Author: enescingoz"]
    end
    
    A --- E
    B --- E
    C --- G
    D --- F
```

Sources: [CITATION.cff:1-26]()

## Funding & Sustainability

The project utilizes a `FUNDING.yml` configuration to manage financial support, which facilitates the ongoing curation of 280+ templates [README.md:94-94]().

### Active Funding Channels
The infrastructure currently supports two primary channels:
1.  **GitHub Sponsors:** Linked to the `enescingoz` profile for platform-native support.
2.  **Buy Me a Coffee:** Provides an alternative for one-time community contributions.

**Funding Infrastructure Mapping**

```mermaid
graph TD
    subgraph "funding_config [.github/FUNDING.yml]"
        A["github: enescingoz"]
        B["buy_me_a_coffee: enescingoz"]
    end
    
    subgraph "External Platforms"
        C["GitHub Sponsors API"]
        D["BuyMeACoffee Webhook/Link"]
    end
    
    A --> C
    B --> D
```

Sources: [.github/FUNDING.yml:3](), [.github/FUNDING.yml:13](), [README.md:64-64]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json](Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json)
- [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json](Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json)
- [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json](OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json)
- [README-es.md](README-es.md)
- [README-fr.md](README-fr.md)
- [README-ja.md](README-ja.md)
- [README-ko.md](README-ko.md)
- [README.md](README.md)

</details>



This page provides definitions for the technical terms, platform-specific concepts, and architectural patterns found within the `awesome-n8n-templates` repository.

## Purpose and Scope

The glossary is designed to assist onboarding engineers in understanding the intersection of the n8n automation platform, Large Language Model (LLM) integrations, and the specific implementation choices made in these templates. It bridges high-level automation concepts with specific JSON node configurations and external service dependencies.

---

## Core n8n Platform Concepts

Terms related to the underlying execution engine used by all templates in this repository.

| Term | Definition |
| :--- | :--- |
| **Node** | The fundamental building block of an n8n workflow. Each node performs a specific action (e.g., `n8n-nodes-base.httpRequest`) or triggers the workflow [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:53-55](). |
| **Workflow** | A directed graph of nodes that automates a specific process. Workflows are stored as `.json` files in this repository [README.md:71-72](). |
| **Credential** | Encapsulated authentication data (API keys, OAuth2) required by nodes to interact with external services like Gmail or Slack [README.md:73](). |
| **Trigger** | A specialized node that starts a workflow based on an event (e.g., `n8n-nodes-base.manualTrigger` or `n8n-nodes-base.scheduleTrigger`) [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:12-13](). |

### Data Flow Architecture

The following diagram illustrates how data typically moves from a Trigger to an Action node within the templates.

**Workflow Execution Logic**
```mermaid
graph TD
    subgraph "n8n_Runtime"
        Trigger["n8n-nodes-base.manualTrigger"] -->|"$json_Payload"| Transform["n8n-nodes-base.set"]
        Transform -->|"$input.first().json"| Action["n8n-nodes-base.httpRequest"]
        Action -->|"$json.data"| Parser["n8n-nodes-base.code"]
    end
    
    subgraph "External_Entity_Space"
        Action -.->|HTTP_POST| API["Ollama_API_Endpoint"]
        API -.->|JSON_Response| Action
    end
```
**Sources:** [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:6-66](), [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:10-50]()

---

## AI & Machine Learning Terminology

Specific terms used in the AI-native templates (OpenAI, Ollama, LangChain).

### RAG (Retrieval-Augmented Generation)
A pattern where an LLM is provided with external data (retrieved from a vector store or document) to improve the accuracy and relevance of its response [README.md:98]().

### Local LLM (Ollama)
Several templates utilize **Ollama**, an open-source tool that allows running LLMs (like `llama3:8b`) locally.
* **Implementation:** These templates use the `n8n-nodes-base.httpRequest` node to communicate with the Ollama API at `http://localhost:11434/api/generate` [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:45-48]().
* **Parameters:** Often includes `temperature` (randomness) and `num_predict` (max tokens) [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:48-48]().

### Prompt Engineering Patterns
* **System Prompting:** Defining the "persona" of the AI (e.g., "You are a professional blog researcher") [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:48-48]().
* **Output Constraining:** Instructing the AI to return specific formats, usually "ONLY valid JSON" to facilitate parsing by subsequent nodes [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:48-48]().

---

## Integration Patterns

Standardized methods for connecting disparate systems.

### Human-in-the-Loop (HITL)
A design pattern where an automation pauses for human approval or editing before completing a final action (e.g., drafting an email but not sending it) [README-ja.md:122]().

### Chain of Thought / Multi-Step Pipelines
Workflows that break a complex task into sequential AI calls to improve quality.
* **Example:** The Blog Writer Pipeline uses four distinct stages: Research, Outline, Draft, and Edit [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:53-106]().

**Multi-Step AI Pipeline Diagram**
```mermaid
sequenceDiagram
    participant T as manualTrigger
    participant S as n8n-nodes-base.set
    participant R as Research_Node
    participant O as Outline_Node
    participant D as Draft_Node
    participant E as Edit_Node

    T->>S: Input Topic/Tone
    S->>R: Request Key Points
    R->>O: Provide Research Data
    O->>D: Provide Detailed Outline
    D->>E: Provide Raw Draft
    E->>S: Return Publication-Ready Markdown
```
**Sources:** [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:139-170]()

---

## Template-Specific Vocabulary

| Term | Context | Code Reference |
| :--- | :--- | :--- |
| **Classification** | Categorizing incoming data (e.g., SPAM vs. URGENT) using LLMs. | [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:42-42]() |
| **Parsing** | Extracting specific fields from an LLM's text response using JavaScript. | [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:59-59]() |
| **Brand Voice** | A configuration parameter used to steer AI tone in social media templates. | [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:23-26]() |
| **Vector Store** | Databases like Pinecone or Supabase used for storing document embeddings for RAG. | [README.md:99]() |

**Sources:**
* [README.md:1-110]()
* [README-ja.md:1-125]()
* [Instagram_Twitter_Social_Media/AI Social Media Content Generator with Ollama.json:1-112]()
* [Gmail_and_Email_Automation/AI Email Auto-Responder with Ollama.json:1-143]()
* [OpenAI_and_LLMs/AI Blog Writer Pipeline with Ollama.json:1-184]()