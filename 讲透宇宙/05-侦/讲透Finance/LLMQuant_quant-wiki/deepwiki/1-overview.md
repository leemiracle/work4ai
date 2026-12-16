<!-- source: DeepWiki mcp.deepwiki.com · repo LLMQuant/quant-wiki · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [README.md](README.md)
- [docs/asset/wechat-group.jpg](docs/asset/wechat-group.jpg)
- [docs/chatbot/overview.md](docs/chatbot/overview.md)
- [docs/index.md](docs/index.md)
- [docs/repo/quant_repo.md](docs/repo/quant_repo.md)
- [requirements.txt](requirements.txt)

</details>



Quant Wiki is an open-source knowledge platform dedicated to quantitative finance, with a focus on breaking down information barriers in the industry. This page provides a high-level overview of the project's structure, components, and how they interrelate to serve users from beginners to professionals in the quantitative finance field.

Sources: [README.md:11-14]()

## Mission and Purpose

Quant Wiki aims to build a free, continuously updated knowledge sharing platform focused on quantitative finance. The project provides comprehensive resources including core knowledge, common models, algorithm design, and practical trading strategies. It covers a wide range of topics from factor models to event-driven strategies and execution cost optimization, helping users master the core skills of quantitative investment.

The platform bridges the information gap between domestic and international quantitative finance industries by providing Chinese translations of key resources and original content, making advanced knowledge accessible to Chinese-speaking audiences.

Sources: [README.md:11-14](), [docs/index.md:5-11]()

## System Architecture

```mermaid
graph TD
    subgraph "Core System Components"
        QW["Quant-Wiki System"] --> SCHOLAR["QUANT-SCHOLAR"]
        QW --> EDU["Educational Content"]
        QW --> INDUSTRY["Industry & Career Resources"]
        QW --> INFRA["Development Infrastructure"]
        QW --> AI["AI Integration"]
    end
    
    subgraph "QUANT-SCHOLAR Components"
        SCHOLAR --> PAPERS["Research Papers"]
        SCHOLAR --> CATEGORIES["Paper Categories"]
    end
    
    subgraph "Educational Content"
        EDU --> FUNDAMENTALS["Trading Fundamentals"]
        EDU --> PROJECTS["Portfolio Projects"]
        EDU --> RISK["Risk Management"]
    end
    
    subgraph "Industry Resources"
        INDUSTRY --> ROLES["Quant Roles"]
        INDUSTRY --> EMPLOYERS["Quant Employers"]
        INDUSTRY --> COMP["Compensation"]
        INDUSTRY --> CITIES["Best Cities"]
    end
    
    subgraph "Career Development"
        CAR["Career Path"] --> EDUCATION["Educational Paths"]
        CAR --> INTERVIEW["Interview Preparation"]
        CAR --> INTERNSHIP["Internship Guides"]
    end
    
    subgraph "AI Applications"
        AI --> LLM["LLM Applications"]
        AI --> LANGCHAIN["LangChain Analysis"]
        AI --> FINROBOT["FinRobot Framework"]
    end
    
    subgraph "Technical Infrastructure"
        INFRA --> GH["GitHub Repository"]
        INFRA --> MKDOCS["MkDocs Framework"]
        INFRA --> DEPLOY["Deployment Process"]
    end
    
    FUNDAMENTALS --> PROJECTS
    PAPERS --> FUNDAMENTALS
    INDUSTRY --> CAR
    AI --> EDU
```

The diagram above illustrates the main components of the Quant Wiki system and their relationships. The system is organized into five core areas, with QUANT-SCHOLAR serving as the primary knowledge repository, supported by educational content, industry resources, development infrastructure, and AI integration.

Sources: [README.md:16-18]()

## Core Components Breakdown

### 1. QUANT-SCHOLAR

QUANT-SCHOLAR is the central knowledge repository of Quant Wiki, providing a curated collection of quantitative finance research papers organized into categories. This component forms the academic foundation of the platform.

| Category | Description |
|----------|-------------|
| Machine Learning in Finance | Papers on ML applications in financial markets |
| Deep Learning in Finance | Advanced neural network approaches to financial problems |
| Reinforcement Learning | RL methods for trading and investment strategies |
| Time Series Forecasting | Specialized methods for financial time series analysis |

Sources: [JSON TOC sections 2-2.1]()

### 2. Educational Content

This component provides structured learning paths for users at different levels, from beginners to advanced practitioners. It includes:

- **Quant Trading Fundamentals**: Basic concepts of exchanges, orders, and market making
- **Portfolio Projects**: Guides for building practical project portfolios
- **Risk Management**: Techniques including Value at Risk (VaR) and Expected Shortfall calculations

Sources: [JSON TOC sections 3-3.3]()

### 3. Industry & Career Resources

Provides practical information about the quantitative finance industry:

- **Quant Roles**: Descriptions of different job types (traders, researchers, developers)
- **Quant Employers**: Information about employers like banks, hedge funds, and exchanges
- **Compensation**: Salary expectations across different roles and locations
- **Career Development**: Educational paths, interview preparation, and internship guides

Sources: [JSON TOC sections 4-5.3]()

### 4. AI Integration

Explores the application of artificial intelligence in quantitative finance:

- **LLM Applications**: How large language models can be applied to finance
- **LangChain for Investment Analysis**: Using LangChain with LLMs for analysis
- **FinRobot Framework**: A framework for stock research using language models

Sources: [JSON TOC sections 6-6.3]()

### 5. Development Infrastructure

The technical foundation that supports the creation, maintenance, and delivery of the Quant Wiki content:

- **GitHub Repository**: Code and content storage
- **MkDocs Framework**: Documentation system for building the website
- **Deployment Process**: How content is published to the live site

Sources: [README.md:26-47]()

## Content Organization and Flow

```mermaid
flowchart TD
    subgraph "Knowledge Creation"
        AUTHORS["Content Authors"] --> MD["Markdown Files"]
        MD --> GIT["GitHub Repository"]
    end
    
    subgraph "Build Process"
        GIT --> ACTIONS["GitHub Actions"]
        ACTIONS --> BUILD["MkDocs Build"]
        BUILD --> HTML["Static HTML"]
    end
    
    subgraph "Deployment"
        HTML --> SERVER["Web Server"]
        SERVER --> WEBSITE["quant-wiki.com"]
    end
    
    subgraph "User Interaction"
        WEBSITE --> USERS["Users"]
        USERS --> FEEDBACK["Feedback"]
        FEEDBACK --> ISSUES["GitHub Issues"]
        ISSUES --> PR["Pull Requests"]
        PR --> GIT
    end
    
    subgraph "Knowledge Flow"
        CORE["Core Knowledge"] --> APPLIED["Applied Knowledge"]
        APPLIED --> CAREER["Career Information"]
        AI_TECH["AI Technologies"] --> APPLIED
    end
    
    CORE -.-> |"Informs"| AUTHORS
    APPLIED -.-> |"Informs"| AUTHORS
    AI_TECH -.-> |"Enhances"| AUTHORS
```

This diagram illustrates both the technical flow of content from creation to deployment, and the conceptual flow of knowledge through the Quant Wiki system. Content authors create Markdown files that are stored in the GitHub repository, which then goes through a build process using GitHub Actions and MkDocs to generate static HTML files. These files are deployed to the web server, making the content available on quant-wiki.com. Users can provide feedback through GitHub issues, which may lead to pull requests that update the repository.

Sources: [README.md:20-47](), [.github/CONTRIBUTING.md:1-29]()

## User Educational Pathways

Quant Wiki caters to various user needs through different learning pathways:

```mermaid
graph LR
    subgraph "Entry Points"
        NEW["New User"] --> INTERESTS{{"Interest Area"}}
    end
    
    subgraph "Learning Paths"
        INTERESTS --> FUNDAMENTAL["Fundamentals Track"]
        INTERESTS --> ACADEMIC["Academic Research Track"]
        INTERESTS --> PRACTICAL["Practical Skills Track"]
        INTERESTS --> CAREER["Career Planning Track"]
    end
    
    subgraph "Fundamentals Content"
        FUNDAMENTAL --> FINANCE["Finance Basics"]
        FUNDAMENTAL --> STATS["Statistics & Probability"]
        FUNDAMENTAL --> CONCEPTS["Trading Concepts"]
    end
    
    subgraph "Research Content"
        ACADEMIC --> ML["Machine Learning Papers"]
        ACADEMIC --> DL["Deep Learning Papers"]
        ACADEMIC --> RL["Reinforcement Learning"]
    end
    
    subgraph "Practical Content"
        PRACTICAL --> STRATEGIES["Trading Strategies"]
        PRACTICAL --> PORTFOLIO["Portfolio Construction"]
        PRACTICAL --> HFT["High-Frequency Trading"]
    end
    
    subgraph "Career Content"
        CAREER --> ROLES["Quant Roles"]
        CAREER --> COMPANIES["Company Profiles"]
        CAREER --> INTERVIEWS["Interview Preparation"]
    end
    
    FUNDAMENTAL -.-> PRACTICAL
    ACADEMIC -.-> PRACTICAL
    PRACTICAL -.-> CAREER
```

This diagram shows how users with different interests can navigate through the content based on their goals, from fundamental concepts to specialized knowledge and career development.

Sources: [JSON TOC organization]()

## Contributing to Quant Wiki

The project welcomes contributions from the community. The general process for contributing is:

1. Fork the repository
2. Make changes to the relevant files in the `docs` directory
3. Update the navigation in `mkdocs.yml` if adding new files
4. Create an issue describing the problem addressed
5. Submit a pull request

For detailed contribution guidelines, see the [Contributing](#1.1) page.

Sources: [.github/CONTRIBUTING.md:1-29](), [README.md:20-24]()

## Local Development

To set up a local development environment for Quant Wiki:

```
git clone https://github.com/LLMQuant/quant-wiki.git
cd quant-wiki
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdocs serve
```

This creates a virtual environment, installs the required dependencies, and starts a local server for previewing changes.

Sources: [README.md:26-47](), [requirements.txt]()

## Community and Support

Quant Wiki is supported by the [LLMQuant community](https://llmquant.com/) and welcomes user feedback and contributions. Users can join the project's WeChat group for discussions and support.

Sources: [docs/index.md:15-19]()

## License Information

Quant Wiki is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0), which allows for sharing and adaptation of the material under specific conditions:

- **Attribution** - You must give appropriate credit and indicate if changes were made
- **NonCommercial** - You may not use the material for commercial purposes
- **ShareAlike** - If you remix or build upon the material, you must distribute your contributions under the same license

Sources: [README.md:49-74]()

---

