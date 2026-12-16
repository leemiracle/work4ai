<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guides/README.md](guides/README.md)
- [guides/prompts-advanced-usage.md](guides/prompts-advanced-usage.md)
- [guides/prompts-adversarial.md](guides/prompts-adversarial.md)
- [guides/prompts-applications.md](guides/prompts-applications.md)
- [guides/prompts-basic-usage.md](guides/prompts-basic-usage.md)
- [guides/prompts-intro.md](guides/prompts-intro.md)
- [guides/prompts-reliability.md](guides/prompts-reliability.md)
- [img/active-prompt.png](img/active-prompt.png)
- [img/ape-zero-shot-cot.png](img/ape-zero-shot-cot.png)
- [img/dsp.jpeg](img/dsp.jpeg)
- [notebooks/pe-chatgpt-adversarial.ipynb](notebooks/pe-chatgpt-adversarial.ipynb)
- [notebooks/pe-pal.ipynb](notebooks/pe-pal.ipynb)
- [pages/index.en.mdx](pages/index.en.mdx)
- [pages/introduction/basics.en.mdx](pages/introduction/basics.en.mdx)
- [pages/introduction/elements.en.mdx](pages/introduction/elements.en.mdx)
- [pages/introduction/settings.en.mdx](pages/introduction/settings.en.mdx)
- [pages/introduction/tips.en.mdx](pages/introduction/tips.en.mdx)
- [pages/techniques/cot.en.mdx](pages/techniques/cot.en.mdx)
- [pages/techniques/fewshot.en.mdx](pages/techniques/fewshot.en.mdx)
- [pages/techniques/prompt_chaining.en.mdx](pages/techniques/prompt_chaining.en.mdx)
- [pages/techniques/rag.en.mdx](pages/techniques/rag.en.mdx)
- [pages/techniques/react.en.mdx](pages/techniques/react.en.mdx)
- [pages/techniques/zeroshot.en.mdx](pages/techniques/zeroshot.en.mdx)

</details>



This document provides a high-level introduction to the Prompt Engineering Guide repository, its purpose, architecture, and organization. The repository is an open-source educational platform hosted at `https://github.com/dair-ai/Prompt-Engineering-Guide` and deployed as a web application at `https://www.promptingguide.ai/`.

For detailed information about specific subsystems, see:
- Platform architecture and build system: [Documentation Platform Architecture](#2)
- Prompt engineering educational content: [Prompt Engineering Basics](#3), [Prompting Techniques](#4)
- LLM model documentation: [LLM Models Documentation](#6)
- Interactive learning materials: [Interactive Learning Resources](#11)
- Commercial services: [Services and Monetization](#12)

## Purpose and Scope

The Prompt Engineering Guide serves as a comprehensive educational resource for learning prompt engineering techniques, understanding LLM capabilities, and applying these concepts in practical applications. The repository combines static documentation, interactive notebooks, research references, and external tool catalogs to support learners from beginners to advanced practitioners.

The system is built on Next.js 13 with Nextra 2.13 for static site generation, supports 11 languages, and includes over 745 pages of content covering topics from basic prompting to advanced techniques like Chain-of-Thought (CoT), Tree of Thoughts (ToT), Retrieval Augmented Generation (RAG), and ReAct.

Sources: [README.md:1-162](), [pages/index.en.mdx:1-42]()

## Repository Structure

The repository follows a three-layer architecture: documentation platform, content organization, and educational content delivery.

```mermaid
graph TB
    subgraph "Root Directory"
        README["README.md<br/>Project entry point"]
        PackageJSON["package.json<br/>Dependencies & scripts"]
        NextConfig["next.config.js<br/>Next.js configuration"]
        ThemeConfig["theme.config.tsx<br/>Nextra theme setup"]
    end
    
    subgraph "Content Directories"
        Pages["pages/**/*.mdx<br/>MDX documentation pages"]
        Guides["guides/**/*.md<br/>Legacy markdown guides"]
        Notebooks["notebooks/**/*.ipynb<br/>Jupyter notebooks"]
        Images["img/**/*<br/>Visual assets"]
    end
    
    subgraph "Configuration Files"
        Meta["pages/**/_meta.*.json<br/>Navigation metadata"]
        TSConfig["tsconfig.json<br/>TypeScript config"]
        I18NConfig["next.config.js:i18n<br/>Locale configuration"]
    end
    
    subgraph "Custom Components"
        Components["components/**/*.tsx<br/>React components"]
        CopyDropdown["CopyPageDropdown.tsx<br/>AI chat integration"]
        CourseCard["CourseCard.tsx<br/>Monetization widgets"]
        API["pages/api/**/*.ts<br/>API routes"]
    end
    
    README --> Pages
    PackageJSON --> NextConfig
    NextConfig --> ThemeConfig
    Pages --> Meta
    ThemeConfig --> Components
    Components --> CopyDropdown
    Components --> CourseCard
    Pages --> API
    
    Pages --> Guides
    Pages --> Notebooks
    Pages --> Images
```

Sources: [README.md:125-134](), [package.json]() (referenced in diagram 1)

## Platform Technology Stack

The documentation platform uses Next.js for the application framework and Nextra for documentation-specific features. The build process transforms MDX content into static HTML pages with interactive React components.

```mermaid
graph LR
    subgraph "Build Tools"
        PNPM["pnpm<br/>Package manager"]
        NextJS["next@13.0.6<br/>React framework"]
        Nextra["nextra@2.13.2<br/>SSG engine"]
    end
    
    subgraph "Core Dependencies"
        React["react@18.2.0<br/>UI library"]
        ReactDOM["react-dom@18.2.0<br/>DOM rendering"]
        Theme["nextra-theme-docs@2.13.2<br/>Documentation theme"]
    end
    
    subgraph "Development"
        TypeScript["TypeScript@4.9.4<br/>Type checking"]
        ESLint["eslint-config-next<br/>Linting"]
    end
    
    PNPM --> NextJS
    PNPM --> Nextra
    NextJS --> React
    NextJS --> ReactDOM
    Nextra --> Theme
    NextJS --> TypeScript
    NextJS --> ESLint
```

The build command is `pnpm dev` for local development (listening on `localhost:3000`) and `pnpm build` for production static generation. The platform requires Node.js >= 18.0.0.

Sources: [README.md:125-133](), [package.json]() (referenced in diagrams)

## Content Organization

Content is organized into multiple categories, each serving distinct educational purposes:

| Category | Location | Format | Purpose |
|----------|----------|--------|---------|
| Introduction | `pages/introduction/*.mdx` | MDX | Basic concepts, LLM settings, prompt elements |
| Techniques | `pages/techniques/*.mdx` | MDX | Zero-shot, few-shot, CoT, RAG, ReAct, etc. |
| Applications | `pages/applications/*.mdx` | MDX | Function calling, code generation, case studies |
| Models | `pages/models/*.mdx` | MDX | GPT-4, ChatGPT, LLaMA, Mistral documentation |
| Risks | `pages/risks/*.mdx` | MDX | Adversarial prompting, biases, factuality |
| Research | `pages/papers.*.mdx` | MDX | Academic paper collections (600+ papers) |
| Tools | `pages/tools.*.mdx` | MDX | External tool catalog (70+ tools) |
| Notebooks | `notebooks/*.ipynb` | Jupyter | Executable code examples |
| Legacy Guides | `guides/*.md` | Markdown | Original documentation (deprecated) |

Sources: [README.md:43-113](), [guides/README.md:1-11]()

## Navigation and Metadata

Navigation structure is defined through `_meta.*.json` files distributed throughout the `pages/` directory. These files control menu ordering, page titles, and language-specific navigation.

```mermaid
graph TB
    subgraph "Metadata Files"
        MetaEN["_meta.en.json<br/>English navigation"]
        MetaZH["_meta.zh.json<br/>Chinese navigation"]
        MetaJP["_meta.jp.json<br/>Japanese navigation"]
        OtherMeta["_meta.*.json<br/>Other 8 languages"]
    end
    
    subgraph "Page Files"
        IndexEN["index.en.mdx<br/>English home"]
        BasicsEN["introduction/basics.en.mdx"]
        TechEN["techniques/*.en.mdx"]
    end
    
    subgraph "Rendered Output"
        Navigation["Site Navigation<br/>Menu structure"]
        Breadcrumbs["Breadcrumbs<br/>Current location"]
        Sidebar["Sidebar<br/>Page hierarchy"]
    end
    
    MetaEN -.defines.-> IndexEN
    MetaEN -.defines.-> BasicsEN
    MetaEN -.defines.-> TechEN
    
    IndexEN --> Navigation
    BasicsEN --> Breadcrumbs
    TechEN --> Sidebar
    
    MetaZH -.localizes.-> Navigation
    MetaJP -.localizes.-> Navigation
    OtherMeta -.localizes.-> Navigation
```

Sources: [README.md:27](), Diagram 1 from provided context

## Content Delivery Pipeline

The system transforms source content into interactive web pages through a multi-stage pipeline:

```mermaid
graph LR
    subgraph "Source Content"
        MDX["*.mdx files<br/>React + Markdown"]
        MD["*.md files<br/>Plain Markdown"]
        IPYNB["*.ipynb files<br/>Jupyter notebooks"]
    end
    
    subgraph "Processing"
        NextBuild["next build<br/>Compilation"]
        MDXCompiler["@mdx-js/loader<br/>MDX processing"]
        ComponentInjection["Custom components<br/>CourseCard, CopyPageDropdown"]
    end
    
    subgraph "Output"
        StaticHTML["Static HTML<br/>Pre-rendered pages"]
        ClientJS["Client JavaScript<br/>Interactive features"]
        Assets["Static assets<br/>Images, styles"]
    end
    
    MDX --> MDXCompiler
    MD --> MDXCompiler
    MDXCompiler --> ComponentInjection
    ComponentInjection --> NextBuild
    NextBuild --> StaticHTML
    NextBuild --> ClientJS
    IPYNB --> Assets
    StaticHTML --> Assets
```

Sources: [README.md:125-133](), [package.json]() (build scripts)

## Multilingual Support

The platform supports 11 languages through Next.js i18n configuration and content duplication:

| Language | Code | Example File |
|----------|------|--------------|
| English | `en` | `index.en.mdx` |
| Chinese | `zh` | `index.zh.mdx` |
| Korean | `kr` | `index.kr.mdx` |
| Japanese | `jp` | `index.jp.mdx` |
| Spanish | `es` | `index.es.mdx` |
| Portuguese | `pt` | `index.pt.mdx` |
| Turkish | `tr` | `index.tr.mdx` |
| Russian | `ru` | `index.ru.mdx` |
| French | `fr` | `index.fr.mdx` |
| German | `de` | `index.de.mdx` |
| Italian | `it` | `index.it.mdx` |

Language switching is handled by Next.js routing: `/{locale}/{path}` (e.g., `/zh/introduction/basics`).

Sources: [README.md:27](), Diagram 1 and Diagram 3 from provided context

## Key Educational Pathways

The content is structured to support progressive learning:

```mermaid
graph TD
    Entry["README.md<br/>Project overview"]
    Index["index.en.mdx<br/>Prompt engineering intro"]
    
    Basics["introduction/basics.en.mdx<br/>Basic prompting"]
    Settings["introduction/settings.en.mdx<br/>LLM parameters"]
    Elements["introduction/elements.en.mdx<br/>Prompt components"]
    Tips["introduction/tips.en.mdx<br/>Design principles"]
    
    ZeroShot["techniques/zeroshot.en.mdx"]
    FewShot["techniques/fewshot.en.mdx"]
    CoT["techniques/cot.en.mdx<br/>Chain-of-Thought"]
    RAG["techniques/rag.en.mdx<br/>Retrieval Augmented Generation"]
    ReAct["techniques/react.en.mdx<br/>Reasoning + Acting"]
    
    Apps["applications/**/*.mdx<br/>Practical use cases"]
    Models["models/**/*.mdx<br/>Model-specific guides"]
    
    Entry --> Index
    Index --> Basics
    Basics --> Settings
    Basics --> Elements
    Basics --> Tips
    
    Tips --> ZeroShot
    Tips --> FewShot
    ZeroShot --> CoT
    FewShot --> CoT
    CoT --> RAG
    CoT --> ReAct
    
    RAG --> Apps
    ReAct --> Apps
    Basics --> Models
```

Sources: [README.md:46-113](), [pages/index.en.mdx:1-42](), [pages/introduction/basics.en.mdx:1-176]()

## Interactive Features

The platform includes custom React components for enhanced interactivity and monetization:

```mermaid
graph TB
    subgraph "Custom Components"
        CopyPage["components/CopyPageDropdown.tsx<br/>Content export & AI integration"]
        CourseCard["components/CourseCard.tsx<br/>Course promotion widgets"]
        TabsComponent["components/TabsComponent<br/>Multi-model code examples"]
        Screenshot["components/screenshot<br/>Image display utilities"]
    end
    
    subgraph "API Routes"
        GetPageContent["pages/api/getPageContent.ts<br/>Fetch cleaned markdown"]
    end
    
    subgraph "External Integrations"
        Claude["claude.ai/new<br/>Open page in Claude"]
        ChatGPT["chatgpt.com<br/>Open page in ChatGPT"]
        ThinkificCourses["dair-ai.thinkific.com<br/>Paid courses"]
    end
    
    CopyPage --> GetPageContent
    GetPageContent --> Claude
    GetPageContent --> ChatGPT
    
    CourseCard --> ThinkificCourses
```

The `CopyPageDropdown` component (referenced in diagram 3) enables users to copy page content as markdown or open it directly in Claude/ChatGPT by fetching cleaned content via the `/api/getPageContent` endpoint.

Sources: Diagram 3 from provided context, component references in MDX files

## Research and External Resources

The platform catalogs extensive research and tools:

**Research Papers**: The `pages/papers.*.mdx` files organize 600+ academic papers into categories:
- Overviews and surveys
- Technique papers (CoT, ToT, ReAct, APE, etc.)
- Application papers
- Benchmarking studies

**External Tools**: The `pages/tools.*.mdx` files catalog 70+ tools across categories:
- LLM frameworks (LangChain, LlamaIndex, LMFlow)
- Prompt engineering tools (PromptPerfect, PromptBase, Promptmetheus)
- Development platforms (OpenAI Playground, Google AI Studio)
- Security tools (Guardrails, PromptInject)

Sources: [README.md:105-113](), Diagram 6 from provided context

## Jupyter Notebooks

The `notebooks/` directory contains executable Python notebooks demonstrating key concepts:

| Notebook | Purpose | Key Libraries |
|----------|---------|---------------|
| `pe-lecture.ipynb` | Comprehensive overview lecture | OpenAI, LangChain |
| `pe-chatgpt-intro.ipynb` | ChatGPT API introduction | OpenAI |
| `pe-function-calling.ipynb` | Function calling patterns | OpenAI |
| `pe-rag.ipynb` | RAG implementation | Vector stores, retrieval |
| `pe-pal.ipynb` | Program-Aided Language models | Python execution |
| `pe-chatgpt-adversarial.ipynb` | Adversarial prompting defenses | OpenAI |

These notebooks are referenced from MDX pages and can be executed locally or via cloud platforms.

Sources: [README.md:119-122](), [guides/prompts-basic-usage.md:294-299](), [guides/prompts-applications.md:209-214](), [notebooks/pe-chatgpt-adversarial.ipynb:1-342]()

## Monetization Integration

The platform integrates DAIR.AI's commercial services through embedded components:

```mermaid
graph LR
    subgraph "Free Content"
        Documentation["MDX pages<br/>Open source"]
        GitHubRepo["GitHub repository<br/>MIT License"]
    end
    
    subgraph "Embedded Promotions"
        CoursePromo["CoursePromo component<br/>Discount codes"]
        CourseCards["CourseCard component<br/>Individual courses"]
        AnnouncementBar["Announcement bar<br/>Featured offers"]
    end
    
    subgraph "External Platform"
        ThinkificCourses["dair-ai.thinkific.com<br/>Paid courses<br/>$199-$249"]
        ServicesPages["pages/services.*.mdx<br/>Consulting & training"]
    end
    
    Documentation --> CoursePromo
    Documentation --> CourseCards
    CoursePromo --> ThinkificCourses
    CourseCards --> ThinkificCourses
    ServicesPages --> ThinkificCourses
```

Course promotions include discount codes (e.g., `PROMPTING20` for 20% off) and appear throughout educational content via the `CourseCard` and `CoursePromo` React components.

Sources: [README.md:13-26](), [pages/index.en.mdx:15-42](), [pages/introduction/basics.en.mdx:148-175](), Diagram 7 from provided context

## Build and Deployment

**Local Development**:
```bash
pnpm i next react react-dom nextra nextra-theme-docs
pnpm dev  # Starts on localhost:3000
```

**Production Build**:
```bash
pnpm build  # Generates static site
```

The static output is deployed to `promptingguide.ai` via standard Next.js deployment processes.

Sources: [README.md:125-133]()

## Community and Contribution

The repository is open source (MIT License) and accepts contributions. Community channels include:
- Discord: `discord.gg/YbMT8k6GfX`
- Twitter: `@dair_ai`
- YouTube: Educational videos and lectures
- Newsletter: `nlpnews.substack.com`

The project has reached over 3 million learners as of January 2024 and has been featured in Wall Street Journal, Forbes, and other publications.

Sources: [README.md:21-40](), [README.md:136-159]()

---

