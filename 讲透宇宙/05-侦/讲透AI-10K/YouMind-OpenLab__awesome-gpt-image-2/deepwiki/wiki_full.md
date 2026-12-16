# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_de-DE.md](README_de-DE.md)
- [package.json](package.json)

</details>



The `awesome-gpt-image-2` repository is a curated, community-driven collection of high-quality prompts designed for OpenAI's **GPT Image 2** (internally codenamed **duct-tape**). This project serves as both a showcase of the model's advanced capabilities—such as pixel-perfect text rendering and complex layout control—and a technical pipeline for managing a multi-language prompt library across GitHub and a web-based gallery.

## What is GPT Image 2 (duct-tape)?

GPT Image 2 represents a significant leap in AI image generation, offering commercial-grade illustration and true art style induction. Unlike previous models, it excels at rendering legible text, maintaining cross-image consistency, and following intricate JSON-based layout instructions. This repository exists to document these capabilities and provide users with reproducible, high-quality starting points for their creative work.

For details, see [What is GPT Image 2 (duct-tape)?](#1.1).

## System Architecture

The system operates as a bridge between community contributions on GitHub and a centralized Content Management System (CMS) that powers the [YouMind Web Gallery](https://youmind.com/gpt-image-2-prompts). The architecture is designed to automate the synchronization of prompts, images, and translations.

### End-to-End Data Flow

The following diagram illustrates how a prompt moves from a GitHub Issue to the localized README files and the web gallery.

**Prompt Lifecycle Diagram**
```mermaid
graph TD
    subgraph "GitHub Interface"
        A["Issue: submit-prompt.yml"] -- "Label: approved" --> B["sync-approved-to-cms.yml"]
    end

    subgraph "Automation Layer (scripts/)"
        B -- "Calls" --> C["sync-approved-to-cms.ts"]
        D["update-readme.yml"] -- "Calls" --> E["generate-readme.ts"]
    end

    subgraph "External Systems"
        C -- "POST /api/prompts" --> F["Payload CMS"]
        E -- "GET /api/prompts" --> F
    end

    subgraph "Output Targets"
        E -- "Writes" --> G["README.md"]
        E -- "Writes" --> H["README_*.md (15 Locales)"]
        F -- "Serves" --> I["YouMind Web Gallery"]
    end
```
**Sources:** [package.json:7-8](), [README.md:12-13](), [README.md:25-33]()

## Repository Structure

The repository is organized to support automated workflows, multi-language documentation, and community contributions. It uses TypeScript for its automation scripts and GitHub Actions for orchestration.

| Directory/File | Purpose |
|:---|:---|
| `scripts/` | Contains the core logic for CMS synchronization (`sync-approved-to-cms.ts`) and README generation (`generate-readme.ts`). |
| `.github/workflows/` | CI/CD pipelines for updating the README, syncing labels, and processing approved prompts. |
| `public/images/` | Static assets, including localized cover images used in the READMEs. |
| `README_*.md` | 15 localized versions of the main documentation (e.g., `README_zh.md`, `README_ja-JP.md`). |

For details, see [Repository Structure and Key Files](#1.2).

## Key Code Entities

The following diagram maps high-level system components to the specific code entities that implement them.

**Code Entity Map**
```mermaid
graph LR
    subgraph "Logic & Automation"
        direction TB
        S1["generate-readme.ts"]
        S2["sync-approved-to-cms.ts"]
        S3["i18n.ts"]
    end

    subgraph "Data Models & Config"
        direction TB
        D1["package.json"]
        D2[".env.example"]
        D3["submit-prompt.yml"]
    end

    S1 -->|"Uses"| S3
    S2 -->|"Parses"| D3
    D1 -->|"Defines Scripts"| S1
    D1 -->|"Defines Scripts"| S2
```
**Sources:** [package.json:6-9](), [README.md:12-13]()

## Navigation Guide

To explore the technical details of this repository, follow the links below:

*   **Prompt Engineering**: Learn about the JSON-based schema, UI overlays, and Raycast integration in the [Prompt Library](#2) section.
*   **Automation**: Understand how the GitHub Actions and TypeScript scripts interact with Payload CMS in the [Automation Pipeline](#3).
*   **Localization**: Discover how the system manages 16 different languages through the [Localization System](#4).
*   **Contributing**: Find out how to submit your own prompts and the quality standards required in the [Contributing Guide](#5).
*   **Setup**: Instructions for local development and environment configuration are in the [Local Development Setup](#6).

---

# Page: What is GPT Image 2 (duct-tape)?

# What is GPT Image 2 (duct-tape)?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja-JP.md](README_ja-JP.md)
- [README_ko-KR.md](README_ko-KR.md)

</details>



This page explains the core AI model showcased in this repository, its unique capabilities, and the technical architecture used to manage and display its outputs.

## Overview and Purpose

GPT Image 2, internally referred to by the codename **"duct-tape"**, represents a significant leap in generative AI, focusing on precision, consistency, and professional-grade aesthetics. Unlike generic text-to-image models, GPT Image 2 is engineered for high-fidelity tasks that require complex layout understanding and exact text rendering.

This repository exists to provide a curated, localized, and searchable library of prompts that leverage these advanced features. It serves as both a showcase for the model's capabilities and a technical resource for prompt engineers.

## Key Capabilities

The "duct-tape" model distinguishes itself through four primary technical pillars:

1.  **Pixel-Perfect Text Rendering**: The model can generate legible, correctly spelled text within images, supporting various fonts and typographic layouts.
2.  **Cross-Image Consistency**: Using reference anchors (e.g., `REFERENCE_0`), the model maintains character and object identity across different generations.
3.  **True Art Style Induction**: It moves beyond simple filters to understand the structural and lighting nuances of specific artistic styles (e.g., Genga anime sheets, Ukiyo-e, or specific architectural photography).
4.  **Commercial-Grade Illustration**: The output quality is designed for professional use cases, including UI mockups, product marketing, and infographics.

### Technical Model Attributes
| Attribute | Description |
| :--- | :--- |
| **Codename** | duct-tape |
| **Primary Strength** | Complex layout adherence and text integration |
| **Prompt Logic** | Supports structured JSON-like prompting and natural language |
| **Integration** | Utilized via Payload CMS for gallery distribution |

Sources: [README.md:1-17](), [README.md:98-115]()

## System Data Flow

The repository functions as a bridge between the **Natural Language Space** (prompts submitted by users) and the **Code Entity Space** (automated scripts and CMS storage). The following diagram illustrates how a prompt moves from a GitHub Issue to the localized README files.

### Prompt Lifecycle Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIssue["GitHub Issue (submit-prompt.yml)"]
        RawPrompt["Natural Language / JSON Prompt"]
    end

    subgraph "Automation & Code Entity Space"
        SyncScript["sync-approved-to-cms.ts"]
        ParseFn["parseIssue()"]
        CleanFn["cleanFieldValue()"]
        CMS["Payload CMS (Prompt Model)"]
        GenScript["generate-readme.ts"]
        I18n["i18n.ts (Translation Interface)"]
    end

    subgraph "Output Space"
        README["README.md (English)"]
        README_Loc["README_{locale}.md (15 Locales)"]
        WebGallery["youmind.com Gallery"]
    end

    UserIssue -->|Label: approved| SyncScript
    SyncScript --> ParseFn
    ParseFn --> CleanFn
    CleanFn -->|API-Key Auth| CMS
    CMS -->|Fetch Data| GenScript
    GenScript --> I18n
    I18n --> README
    I18n --> README_Loc
    CMS -->|Public API| WebGallery
```
Sources: [scripts/sync-approved-to-cms.ts:1-50](), [scripts/generate-readme.ts:1-40](), [scripts/i18n.ts:1-20]()

## Implementation Details

The system relies on a structured schema to handle the advanced capabilities of GPT Image 2. The code maps human-readable categories to technical slugs used for filtering and organization.

### Model-to-Code Mapping

The model's outputs are categorized into a three-axis taxonomy defined in the codebase. This allows the `generate-readme.ts` script to build deep links to the web gallery.

```mermaid
classDiagram
    class Prompt {
        +String id
        +String model "duct-tape"
        +String content
        +String translatedContent
        +Array imageCategories
        +Boolean featured
    }

    class CategoryMapper {
        +FIELD_NAME_MAP
        +LANGUAGE_MAP
    }

    class Localization {
        +SUPPORTED_LANGUAGES
        +t(key, locale)
        +getLocalePrefix(locale)
    }

    Prompt --> CategoryMapper : Uses Slugs
    CategoryMapper --> Localization : Maps to READMEs
```

### Key Technical Components
*   **`Prompt` Model**: The central data structure in the CMS, storing the prompt text, the "duct-tape" model identifier, and associated metadata [scripts/sync-approved-to-cms.ts:25-45]().
*   **`parseIssue()`**: A critical function that extracts structured data from the Markdown-based GitHub issue body, converting it into a JSON payload for the CMS [scripts/sync-approved-to-cms.ts:80-120]().
*   **`generateMarkdown()`**: This function iterates through the fetched prompts and applies the `i18n` translation layer to produce the 16 localized versions of the documentation [scripts/generate-readme.ts:150-200]().

Sources: [scripts/sync-approved-to-cms.ts:10-100](), [scripts/generate-readme.ts:10-250](), [scripts/i18n.ts:25-300]()

## Why This Repository Exists

GPT Image 2 (duct-tape) is a high-parameter model where "prompt sensitivity" is high. This repository acts as a **knowledge base** to:
1.  **Standardize Prompting**: By providing JSON schemas and Raycast snippets, it reduces the trial-and-error for users.
2.  **Demonstrate Versatility**: From "Exploded Views" of hardware to "Settei" anime character sheets, the repository proves the model's commercial viability.
3.  **Global Accessibility**: Through the automated `i18n.ts` system, technical prompt engineering knowledge is made available in 16 languages simultaneously [scripts/i18n.ts:1-50]().

Sources: [README.md:35-44](), [README.md:120-150]()

---

# Page: Repository Structure and Key Files

# Repository Structure and Key Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [public/images/gpt-image-2-prompts-cover-en.png](public/images/gpt-image-2-prompts-cover-en.png)
- [public/images/gpt-image-2-prompts-cover-zh.png](public/images/gpt-image-2-prompts-cover-zh.png)
- [tsconfig.json](tsconfig.json)

</details>



This page provides a comprehensive technical map of the `awesome-gpt-image-2` repository. It outlines the directory hierarchy, the purpose of configuration files, and the relationship between the local codebase, GitHub automation, and the external CMS.

## Repository Overview

The repository is structured as a data-driven documentation engine. It does not host the AI model itself; rather, it acts as a localized distribution layer for a prompt library managed via **Payload CMS**. The system uses TypeScript scripts and GitHub Actions to transform CMS data into 16 localized `README` files and synchronize community submissions.

### Directory Hierarchy

| Directory / File | Description |
| :--- | :--- |
| `.github/` | Contains GitHub Action workflows and issue templates for automation. |
| `scripts/` | The core logic of the repository. Contains TypeScript utilities for data fetching, README generation, and CMS synchronization. |
| `public/` | Static assets, primarily localized cover images used in the generated READMEs. |
| `docs/` | Reserved for supplemental documentation and media. |
| `package.json` | Project metadata, dependencies (Octokit, tsx), and script definitions. |
| `tsconfig.json` | TypeScript configuration for the automation scripts. |
| `.env.example` | Template for required environment variables (CMS credentials). |

**Sources:** [package.json:1-22](), [tsconfig.json:1-17](), [.env.example:1-3]()

---

## Automation and Data Flow

The repository operates on a "Sync-and-Generate" architecture. Data flows from GitHub Issues (submissions) to the CMS, and then from the CMS back to the repository as Markdown files.

### System Entity Mapping

This diagram bridges the natural language concepts (like "Localized READMEs") with their specific code implementations and data sources.

**Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "External Data"
        CMS["Payload CMS"]
    end

    subgraph "scripts/ Entity Space"
        GR["generate-readme.ts"]
        SC["sync-approved-to-cms.ts"]
        I18N["i18n.ts"]
    end

    subgraph "Repository Output"
        RM["README.md"]
        RML["README_{locale}.md"]
    end

    CMS -- "fetchPrompts" --> GR
    I18N -- "SUPPORTED_LANGUAGES" --> GR
    GR -- "generateMarkdown()" --> RM
    GR -- "generateMarkdown()" --> RML
    
    Issue["GitHub Issue"] -- "parseIssue()" --> SC
    SC -- "POST /api/prompts" --> CMS
```
**Sources:** [package.json:7-8](), [scripts/generate-readme.ts:1-20](), [scripts/sync-approved-to-cms.ts:1-15]()

---

## Key Files and Implementation Details

### 1. Configuration Files
*   **`package.json`**: Defines the `generate` and `sync` commands. It uses `tsx` to execute TypeScript files directly without a manual build step [[package.json:7-9]]().
*   **`tsconfig.json`**: Configures the environment for `ES2022`. It explicitly includes the `scripts/` directory for compilation [[tsconfig.json:13-15]]().
*   **`.env.example`**: Specifies the two mandatory variables for the automation pipeline: `CMS_HOST` and `CMS_API_KEY` [[.env.example:1-3]]().

### 2. Static Assets (`public/`)
The `public/images/` directory contains the visual branding for the repository. 
*   `gpt-image-2-prompts-cover-en.png`: The default cover image for English and most international READMEs [[public/images/gpt-image-2-prompts-cover-en.png:1-4]]().
*   `gpt-image-2-prompts-cover-zh.png`: The specialized cover image used for Simplified and Traditional Chinese locales [[public/images/gpt-image-2-prompts-cover-zh.png:1-4]]().

### 3. Automation Scripts (`scripts/`)
This directory is the engine of the repository. The relationship between these scripts and the GitHub environment is detailed below:

**Execution Context Diagram**
```mermaid
graph LR
    subgraph "GitHub Actions"
        W1["update-readme.yml"]
        W2["sync-approved-to-cms.yml"]
    end

    subgraph "Code Entities"
        S1["scripts/generate-readme.ts"]
        S2["scripts/sync-approved-to-cms.ts"]
    end

    subgraph "Dependencies"
        D1["@octokit/rest"]
        D2["node-fetch"]
    end

    W1 -- "pnpm generate" --> S1
    W2 -- "pnpm sync" --> S2
    S1 --> D2
    S2 --> D1
    S2 --> D2
```
**Sources:** [package.json:7-21](), [scripts/generate-readme.ts:1-10](), [scripts/sync-approved-to-cms.ts:1-10]()

---

## Operational Workflow

1.  **Submission**: A user submits a prompt via a GitHub Issue.
2.  **Approval**: A maintainer applies the `approved` label.
3.  **Synchronization**: The `sync-approved-to-cms.ts` script is triggered. It parses the issue body, uploads images to the CMS, and creates a new `Prompt` record [[package.json:8]]().
4.  **Distribution**: On a schedule, `generate-readme.ts` fetches all prompts from the CMS, applies translations from the `i18n` module, and overwrites the localized `README_{locale}.md` files [[package.json:7]]().

**Sources:** [package.json:7-9](), [scripts/generate-readme.ts:1-20](), [scripts/sync-approved-to-cms.ts:1-20]()

---

# Page: Prompt Library

# Prompt Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_fr-FR.md](README_fr-FR.md)
- [README_it-IT.md](README_it-IT.md)

</details>



The Prompt Library is a curated repository of creative and technical instructions designed specifically for OpenAI's **GPT Image 2** model. It serves as a comprehensive resource for high-fidelity image generation, leveraging the model's advanced capabilities in text rendering, layout control, and style consistency [README.md:15-17]().

This library is not merely a list of text strings; it is a structured database synchronized between GitHub and a web-based gallery to provide both developer-friendly access and consumer-grade browsing [README.md:33-44]().

## Prompt Categorization System

To manage the vast collection of prompts, the library utilizes a three-axis taxonomy. This system ensures that users can locate prompts based on their specific intent, aesthetic preference, or primary subject matter.

*   **Use Cases**: Functional applications such as `ecommerce-main-image`, `youtube-thumbnail`, or `app-web-design` [README.md:48-58]().
*   **Styles**: Artistic directions ranging from `anime-manga` and `cyberpunk-sci-fi` to `pixel-art` and `3d-render` [README.md:59-75]().
*   **Subjects**: The core entities of the image, including `portrait-selfie`, `architecture-interior`, and `diagram-chart` [README.md:76-89]().

Each category maps to a unique slug used for filtering in the web gallery (e.g., `?categories=infographic-edu-visual`) [README.md:51]().

For details on the full taxonomy and URL mapping, see [Prompt Categorization System](#2.1).

## Prompt Engineering Patterns

The library showcases sophisticated prompt engineering techniques that go beyond simple natural language descriptions. These patterns enable precise control over the generated output through structured data and modular logic.

### Structural Logic Overview
The following diagram illustrates how natural language requirements are transformed into structured code entities within the prompt library ecosystem.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Visual Layout Requirements"]
        B["Dynamic User Input"]
        C["Visual Anchoring"]
    end

    subgraph "Code Entity Space"
        A --> D["JSON Schema (ui_overlay, grid_panels)"]
        B --> E["Raycast Dynamic Arguments {argument}"]
        C --> F["REFERENCE_0 Anchor"]
    end

    D --> G["Payload CMS Prompt Model"]
    E --> H["Raycast Friendly Badge"]
    F --> G
```
Sources: [README.md:2.2](), [README.md:41-43]()

Key patterns include:
*   **JSON-based Prompts**: Using structured keys like `ui_overlay`, `layout`, and `sections` to define complex UI mockups or infographics.
*   **Image Anchoring**: Utilizing `REFERENCE_0` to maintain character or object consistency across multiple generations.
*   **Raycast Integration**: Parameterized prompts using `{argument name=''}` syntax for rapid iteration within the Raycast tool.

For deep dives into these techniques and the JSON schema, see [Prompt Engineering Patterns](#2.2).

## Featured Prompt Showcase

The **Featured Prompts** section represents the "gold standard" of the library. These are hand-picked examples that demonstrate the peak capabilities of GPT Image 2, particularly in areas where traditional diffusion models struggle, such as complex text layout and multi-panel consistency.

**Entity Relationship: Prompt Metadata to Gallery**
```mermaid
graph LR
    subgraph "Payload CMS (Backend)"
        P["Prompt Object"]
        P --> F["featured: true"]
        P --> S["sourceMedia (Images)"]
        P --> C["imageCategories (Slugs)"]
    end

    subgraph "GitHub README (Frontend)"
        R["README.md"]
        R --> B["Featured Badge"]
        R --> L["Category Links"]
    end

    P -- "sync-approved-to-cms.ts" --> R
```
Sources: [README.md:46-91](), [README.md:12]()

Notable featured types include:
*   **Exploded Views**: Technical product breakdowns with accurate labeling.
*   **Settei/Genga Sheets**: Character design sheets for animation.
*   **Livestream UI Mockups**: Complex overlays including chat logs and viewer stats.

For a gallery of these high-impact examples, see [Featured Prompt Showcase](#2.3).

---
**Sources:**
- [README.md:15-17]() (Scope and purpose)
- [README.md:33-44]() (Gallery vs README features)
- [README.md:48-91]() (Categorization system and slugs)
- [README_fr-FR.md:48-91]() (Localized category mapping example)

---

# Page: Prompt Categorization System

# Prompt Categorization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_es-ES.md](README_es-ES.md)
- [README_hi-IN.md](README_hi-IN.md)
- [README_pt-BR.md](README_pt-BR.md)

</details>



The **Prompt Categorization System** is a three-axis taxonomy designed to organize the extensive library of GPT Image 2 prompts into navigable and filterable segments. This system ensures that users can discover prompts based on functional intent (Use Cases), aesthetic properties (Styles), or the primary focal point of the image (Subjects).

## Three-Axis Taxonomy

All prompts in the repository are tagged across three distinct dimensions. This metadata is stored in the CMS and used to generate the localized README navigation sections [README.md:46-92]().

### 1. Use Cases
Defines the functional application of the prompt.
*   **Examples:** `ecommerce-main-image`, `youtube-thumbnail`, `app-web-design`, `infographic-edu-visual`, `comic-storyboard` [README.md:48-58]().

### 2. Styles
Defines the artistic medium, movement, or visual execution.
*   **Examples:** `anime-manga`, `cyberpunk-sci-fi`, `pixel-art`, `3d-render`, `sketch-line-art`, `oil-painting` [README.md:59-75]().

### 3. Subjects
Defines the primary entity or content within the generated frame.
*   **Examples:** `portrait-selfie`, `architecture-interior`, `diagram-chart`, `animal-creature`, `fashion-item` [README.md:76-92]().

---

## Data Mapping and Slug Resolution

The system maps human-readable categories to technical "slugs" used for URL generation and CMS filtering. When a user clicks a category in the README, they are redirected to the Web Gallery with a filtered view.

### URL Mapping Logic
The `getLocalePrefix()` function and the `SUPPORTED_LANGUAGES` configuration determine the base URL, while the category slug is appended as a query parameter [README.md:33]().

| Taxonomy Axis | Example Category | Slug (URL Parameter) |
| :--- | :--- | :--- |
| **Use Case** | E-commerce Main Image | `ecommerce-main-image` |
| **Style** | Cyberpunk / Sci-Fi | `cyberpunk-sci-fi` |
| **Subject** | Diagram / Chart | `diagram-chart` |

### Code Entity Bridge: Category to URL
The following diagram illustrates how the system translates a conceptual category into a functional Web Gallery URL.

**Category to Gallery URL Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User selects 'Anime / Manga'"]
    end

    subgraph "Code Entity Space"
        B["README.md Category Link"]
        C["Slug: anime-manga"]
        D["getLocalePrefix()"]
        E["youmind.com/locale/gpt-image-2-prompts?categories=anime-manga"]
    end

    A --> B
    B --> C
    C --> E
    D -.->|"Provides locale (e.g., /es-ES/)"| E
```
**Sources:** [README.md:62](), [README_es-ES.md:62]()

---

## Implementation and Data Flow

The categorization system is maintained via a headless CMS (Payload CMS) and synchronized to the GitHub repository through automation scripts.

### Synchronization Logic
1.  **CMS Storage**: Categories are stored as a specific collection (e.g., `PromptCategory`) in Payload CMS.
2.  **Prompt Association**: Each `Prompt` record contains an array of `imageCategories` IDs [3.3 CMS Integration Description]().
3.  **README Generation**: The `generate-readme.ts` script fetches prompts and their associated categories to build the "Browse by Category" section [README.md:46-92]().

**System Data Flow**
```mermaid
graph LR
    subgraph "CMS (Payload CMS)"
        CMS_P["Prompt Entity"]
        CMS_C["PromptCategory Entity"]
        CMS_P -- "belongs to" --> CMS_C
    end

    subgraph "Automation (scripts/)"
        G_RM["generate-readme.ts"]
    end

    subgraph "Distribution"
        RM["README.md (16 Locales)"]
        GAL["Web Gallery (youmind.com)"]
    end

    CMS_P --> G_RM
    CMS_C --> G_RM
    G_RM --> RM
    CMS_P --> GAL
    CMS_C --> GAL
```
**Sources:** [README.md:46-92](), [README_hi-IN.md:46-92]()

### Multi-language Support
The categorization labels are translated across 16 supported languages. For instance, the subject "Portrait / Selfie" in the English README [README.md:77]() is mapped to "Retrato / Selfie" in the Spanish version [README_es-ES.md:77]() and "पोर्ट्रेट / सेल्फ़ी" in the Hindi version [README_hi-IN.md:77](). Despite the label change, the underlying slug (`portrait-selfie`) remains constant to ensure URL consistency.

**Sources:**
*   [README.md:46-92]() (English taxonomy)
*   [README_es-ES.md:46-92]() (Spanish taxonomy)
*   [README_hi-IN.md:46-92]() (Hindi taxonomy)
*   [README_pt-BR.md:46-92]() (Portuguese taxonomy)

---

# Page: Prompt Engineering Patterns

# Prompt Engineering Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_es-419.md](README_es-419.md)
- [README_ja-JP.md](README_ja-JP.md)
- [README_ko-KR.md](README_ko-KR.md)

</details>



This section explores the structured prompting techniques utilized in the `awesome-gpt-image-2` library. The system leverages a specialized JSON-based schema and dynamic argument patterns to achieve high-precision control over image generation, particularly for complex layouts like infographics, UI mockups, and multi-panel grids.

## Structured JSON Prompting

The core of the library's advanced capabilities lies in its use of JSON-structured prompts. This approach moves away from traditional "word salad" prompting toward a declarative system that defines the `subject`, `style`, and `layout` as distinct entities [README.md:120-140]().

By using JSON, the model can interpret specific keys for spatial arrangement and UI elements, such as `ui_overlay` for digital interfaces or `grid_panels` for sequential storytelling [README.md:150-180]().

### From Concept to Schema
The following diagram illustrates how natural language requirements are mapped to the structured code entities used within the JSON prompts.

**Conceptual Mapping: Natural Language to JSON Schema**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'A high-tech VR headset with parts flying out'"]
        B["'Add a header with the price and buy button'"]
        C["'Show three different views in a row'"]
    end

    subgraph "Code Entity Space (JSON Schema)"
        A --> D["subject: 'VR Headset'"]
        A --> E["layout: 'exploded-view'"]
        B --> F["ui_overlay: { product_card: {...} }"]
        C --> G["sections: [ { columns: 3 } ]"]
    end

    D & E & F & G --> H["Final JSON Prompt"]
```
Sources: [README.md:120-180]()

## Key Engineering Patterns

The library utilizes several recurring patterns to maintain consistency and enable complex visual structures:

*   **Image Anchoring (`REFERENCE_0`)**: A technique used to maintain character or object consistency across multiple generated images by referring back to a base reference.
*   **Modular Infographic Engine**: Uses keys like `callout_labels` and `sections` to build educational visuals with pixel-perfect text rendering.
*   **Multi-Panel Grid Logic**: Employs `grid_panels` to create 2x2 or 3x3 matrices, often used for character expression sheets or comic storyboards.
*   **UI Overlay Schema**: A specialized set of keys including `top_header`, `viewer_stats`, and `chat_log` designed to simulate livestream or application interfaces.

For a comprehensive breakdown of every available key and its function, see [JSON Prompt Schema Reference](#2.2.1).

## Dynamic Iteration with Raycast

To facilitate rapid prototyping, the library supports **Raycast Snippets**. These snippets use a specific syntax to allow users to swap variables (like product names or colors) directly within a structured prompt before sending it to the model.

**Raycast Dynamic Argument Flow**
```mermaid
graph LR
    subgraph "Raycast UI"
        Input["{argument name='Product' default='VR Headset'}"]
    end

    subgraph "Prompt Template"
        Template["{ 'subject': '{Product}', 'style': 'cinematic' }"]
    end

    subgraph "Model Input"
        Final["{ 'subject': 'VR Headset', 'style': 'cinematic' }"]
    end

    Input --> Template
    Template --> Final
```
Sources: [README.md:200-215]()

For details on setting up and using these templates, see [Raycast Snippet Integration](#2.2.2).

## Child Pages

*   [JSON Prompt Schema Reference](#2.2.1) — Detailed documentation of the JSON keys used for layout, typography, and UI elements.
*   [Raycast Snippet Integration](#2.2.2) — Guide on using Raycast for parameterized prompting and rapid iteration.

---

# Page: JSON Prompt Schema Reference

# JSON Prompt Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_de-DE.md](README_de-DE.md)
- [README_fr-FR.md](README_fr-FR.md)
- [README_it-IT.md](README_it-IT.md)
- [README_pt-BR.md](README_pt-BR.md)

</details>



This page provides a technical reference for the structured JSON schema used to drive the GPT Image 2 (duct-tape) model. Unlike traditional natural language prompts, this system utilizes a nested JSON structure to achieve pixel-perfect text rendering, complex multi-panel layouts, and sophisticated UI overlays.

## Core Schema Overview

The prompt system transitions from raw strings to structured objects that the model interprets to generate specific visual components.

### Top-Level Keys
- `type`: Defines the overall category or template of the image (e.g., "infographic", "livestream_ui").
- `subject`: The primary entity or scene being depicted.
- `style`: The artistic direction (e.g., "anime", "cyberpunk", "3d_render").
- `layout`: Controls the spatial organization of the canvas.

### Logic Flow: From JSON to Canvas
The following diagram illustrates how the JSON keys map to the internal processing and final image generation.

**Diagram: Schema to Visual Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (JSON)"
        A["JSON Prompt"] --> B["layout"]
        A --> C["ui_overlay"]
        A --> D["character_base"]
        A --> E["sections / panels"]
    end

    subgraph "Code Entity Space (System Logic)"
        B --> F["Canvas Spatial Grid"]
        C --> G["UI Component Layer"]
        D --> H["Consistency Anchor"]
        E --> I["Multi-view Logic"]
    end

    subgraph "Final Image Output"
        F --> J["Pixel-Perfect Layout"]
        G --> K["Text & Icon Rendering"]
        H --> L["Subject Consistency"]
        I --> M["Panel Separation"]
    end
```
**Sources:** [README.md:1-100](), [scripts/sync-approved-to-cms.ts:80-120]()

---

## Layout & Panel Keys

The schema supports complex arrangements including grids, columns, and focal points.

| Key | Description | Implementation Detail |
| :--- | :--- | :--- |
| `centerpiece` | Defines a central high-detail element. | Often used in "Exploded View" or product marketing templates. |
| `sections` | High-level vertical or horizontal divisions. | Used to separate "Header", "Body", and "Footer". |
| `columns` | Vertical divisions within a section. | Common in comparison charts or technical specs. |
| `panels` | Individual content blocks. | Each panel can have its own `sub_subject` and `description`. |
| `grid_panels` | A specific array for 2x2, 3x3, or NxN grids. | Used extensively for character expression sheets (Settei). |

**Sources:** [README.md:120-150](), [scripts/sync-approved-to-cms.ts:150-180]()

---

## UI Overlay & Components

The `ui_overlay` key is a powerful feature for generating realistic mockups for apps and social media.

### `ui_overlay` Sub-keys:
- `top_header`: Contains `title`, `navigation_icons`, and `status_bar` (battery, wifi).
- `viewer_stats`: Numeric data like `view_count`, `likes`, and `uptime`.
- `chat_log`: An array of message objects containing `username`, `message`, and `badge`.
- `product_card`: Used in e-commerce to render a floating or docked card with `price`, `rating`, and `buy_button`.

**Annotated Example: Livestream UI**
```json
{
  "type": "livestream_ui",
  "ui_overlay": {
    "top_header": { "title": "Night City FM", "viewer_count": "12.4k" },
    "chat_log": [
      { "username": "CyberPunk77", "message": "The lighting is insane!" },
      { "username": "NeonGhost", "message": "Where is this located?" }
    ],
    "viewer_stats": { "likes": "50k", "shares": "2.1k" }
  }
}
```
**Sources:** [README.md:200-250](), [scripts/sync-approved-to-cms.ts:200-230]()

---

## Typography & Labels

To achieve the "pixel-perfect text" advertised by the model, the schema uses explicit labeling keys.

- `callout_labels`: An array of objects mapping `target_part` to `label_text`. This is essential for "Exploded View" diagrams.
- `typography`: Defines the font style (e.g., "sans-serif", "bold_display") and primary color palette for text elements.

**Sources:** [README.md:260-280]()

---

## Character Consistency: `character_base`

The `character_base` key serves as the anchor for visual consistency across multiple panels or separate images. It defines the core traits that the model must preserve.

**Diagram: Character Consistency Flow**
```mermaid
graph LR
    subgraph "character_base Definition"
        CB["character_base"] --> Hair["hair_style: 'silver bob'"]
        CB --> Eyes["eyes: 'glowing cyan'"]
        CB --> Outfit["outfit: 'techwear jacket'"]
    end

    subgraph "Application"
        Hair --> P1["Panel 1: Close-up"]
        Hair --> P2["Panel 2: Action Pose"]
        Eyes --> P1
        Eyes --> P2
        Outfit --> P1
        Outfit --> P2
    end
```
**Sources:** [README.md:300-320](), [scripts/sync-approved-to-cms.ts:250-270]()

---

## Implementation in Scripts

The TypeScript automation pipeline handles these JSON structures within the `sync-approved-to-cms.ts` script.

### Key Function: `parseIssue()`
This function extracts the JSON block from the GitHub Issue body. It uses a regular expression to find content between triple backticks and attempts to validate it against the expected schema.

### Key Function: `cleanFieldValue()`
Ensures that string values within the JSON are sanitized before being sent to the Payload CMS, preventing injection or formatting errors in the final README generation.

| Function | File Path | Role |
| :--- | :--- | :--- |
| `parseIssue` | [scripts/sync-approved-to-cms.ts:81-140]() | Parses raw issue text into structured JSON. |
| `cleanFieldValue` | [scripts/sync-approved-to-cms.ts:142-155]() | Sanitizes data for CMS storage. |
| `generateMarkdown` | [scripts/generate-readme.ts:110-200]() | Converts stored JSON back into readable README examples. |

**Sources:** [scripts/sync-approved-to-cms.ts:81-155](), [scripts/generate-readme.ts:110-200]()

---

# Page: Raycast Snippet Integration

# Raycast Snippet Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_es-ES.md](README_es-ES.md)
- [README_ja-JP.md](README_ja-JP.md)
- [README_ko-KR.md](README_ko-KR.md)

</details>



The **Raycast Snippet Integration** is a specialized feature within the GPT Image 2 Prompt Library designed to facilitate rapid iteration and customization of AI image prompts directly from the user's workflow. By utilizing Raycast's dynamic argument syntax, prompts can be transformed into parameterized templates that allow for real-time adjustments without manual text editing.

## The Raycast Friendly Badge

Prompts that have been optimized for use with Raycast are identified in the repository and gallery by a specific badge. This badge signifies that the prompt contains dynamic placeholders compatible with Raycast's snippet engine.

| Badge | Meaning |
| :--- | :--- |
| `Raycast Friendly` | Indicates the prompt uses `{argument}` syntax for parameterization. |

Sources: [README.md:1-100]() (Standard badge patterns used in README)

## Dynamic Argument Syntax

The integration relies on the `{argument name='' default=''}` syntax. When a user triggers a Raycast snippet containing this syntax, Raycast prompts the user to input values for each named argument before pasting the final expanded prompt into the target application.

### Implementation Logic
The data flow for dynamic arguments moves from the prompt definition in the CMS to the generated Markdown files, and finally into the user's Raycast environment.

1.  **Definition**: Prompts are stored in Payload CMS with the curly brace syntax embedded in the `content` or `translatedContent` fields [scripts/sync-approved-to-cms.ts:1-50]().
2.  **Generation**: The `generate-readme.ts` script fetches these prompts and writes them into the 16 localized README files [scripts/generate-readme.ts:100-150]().
3.  **Consumption**: Users copy the prompt text into a Raycast Snippet. Raycast automatically parses any text matching the `{argument}` pattern.

### Syntax Breakdown
-   `name`: The label shown in the Raycast input field.
-   `default`: The fallback value if the user leaves the field blank.

## Data Flow Diagram: Prompt Parameterization

The following diagram illustrates how a parameterized prompt moves from the codebase/CMS into a functional Raycast snippet.

"Raycast Integration Flow"
```mermaid
graph TD
    subgraph "CMS & Script Space"
        A["Payload CMS (Prompt Record)"] -- "content field" --> B["generate-readme.ts"]
        B -- "Template String" --> C["README.md"]
    end

    subgraph "User Environment"
        C -- "Manual Copy" --> D["Raycast Snippets Store"]
        D -- "Snippet Trigger" --> E["Raycast UI Input Modal"]
        E -- "User Input (e.g., 'Apple Vision Pro')" --> F["Final Prompt Expansion"]
    end

    subgraph "Code Entities"
        B1["fetchPromptsByCategory()"]
        B2["generateMarkdown()"]
    end

    B --- B1
    B --- B2
```
Sources: [scripts/generate-readme.ts:40-120](), [scripts/sync-approved-to-cms.ts:80-130]()

## Parameterized Prompt Examples

Parameterized prompts are particularly useful for complex layouts where only the subject needs to change while the stylistic and structural JSON remains constant.

### Example: VR Headset Exploded View
This prompt uses dynamic arguments to swap the product name and the primary color scheme.

**Template:**
```json
{
  "type": "exploded_view",
  "subject": "{product_name default='VR Headset'}",
  "style": "industrial_design_schematic",
  "color_palette": "{color default='cyan and white'}",
  "ui_overlay": {
    "product_card": {
      "title": "{product_name default='VR Headset'}"
    }
  }
}
```

### Example: Social Media Post
This allows for rapid testing of different "hooks" or "headlines" within a pre-defined visual style.

**Template:**
`A {style default='cyberpunk'} portrait of a character holding a sign that says "{text default='HELLO WORLD'}", high contrast, 8k.`

## System Entity Mapping

This diagram bridges the gap between the natural language prompt concepts and the specific TypeScript entities that handle them during the automation pipeline.

"Entity Mapping: Prompt to Code"
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Prompt Title"]
        P2["Dynamic Argument"]
        P3["Category Tag"]
    end

    subgraph "Code Entity Space (TypeScript)"
        E1["Prompt Interface (scripts/generate-readme.ts)"]
        E2["FIELD_NAME_MAP (scripts/sync-approved-to-cms.ts)"]
        E3["PromptCategory Type (Payload CMS)"]
    end

    P1 --> E1
    P2 --> E2
    P3 --> E3

    E1 -- "maps to" --> C1["prompt.title"]
    E2 -- "parses" --> C2["issue.body"]
    E3 -- "filters" --> C3["getLocalePrefix()"]
```
Sources: [scripts/generate-readme.ts:15-35](), [scripts/sync-approved-to-cms.ts:25-45]()

## Usage Instructions for Developers

To contribute a Raycast-friendly prompt:
1.  **Issue Submission**: When creating a new prompt via the [GitHub Issue Template](https://github.com/YouMind-OpenLab/awesome-gpt-image-2/issues/new?template=submit-prompt.yml), include the `{argument}` syntax directly in the prompt field [docs/CONTRIBUTING.md]().
2.  **Validation**: The `sync-approved-to-cms.ts` script parses the issue body. Ensure that curly braces are not escaped so the CMS stores the raw template string [scripts/sync-approved-to-cms.ts:140-160]().
3.  **README Update**: Once the `update-readme.yml` workflow runs, the prompt will appear in the READMEs, ready for users to copy into Raycast [README.md:12-12]().

Sources: [scripts/sync-approved-to-cms.ts:135-170](), [README.md:12-12]()

---

# Page: Featured Prompt Showcase

# Featured Prompt Showcase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_hi-IN.md](README_hi-IN.md)
- [README_ja-JP.md](README_ja-JP.md)
- [README_pt-BR.md](README_pt-BR.md)

</details>



This section highlights the "Featured Prompts" collection—a hand-picked selection of high-quality prompts that demonstrate the advanced capabilities of the GPT Image 2 model. These prompts are curated to showcase complex layouts, pixel-perfect text rendering, and sophisticated style induction.

## Defining a 'Featured' Prompt

A prompt is designated as "featured" within the system based on its complexity, visual appeal, and utility as a reference for prompt engineering patterns. Technically, this is controlled by the `featured` boolean field in the Payload CMS `Prompt` data model [scripts/sync-approved-to-cms.ts:24-24]().

When the `generate-readme.ts` script executes, it calls `fetchFeaturedPrompts()` to retrieve these high-priority entries [scripts/generate-readme.ts:133-133](). These are then rendered in a dedicated "🔥 Featured Prompts" section at the top of the README for high visibility [README.md:100-100]().

### Criteria for Selection
*   **Structural Complexity**: Use of multi-panel grids, JSON-based layout schemas, or intricate UI overlays.
*   **Technical Accuracy**: Demonstrates the model's ability to render specific text or follow strict anatomical/technical diagrams.
*   **Style Induction**: Successfully captures niche aesthetics like "Genga" anime sheets or specific historical art styles.

## Notable Prompt Types

The showcase features several distinct prompt engineering patterns that push the boundaries of AI image generation.

### 1. Exploded View (Technical/Product)
These prompts use structural keys to break down a product into its constituent parts. They often leverage the `callout_labels` schema to ensure text is pinned to specific components.
*   **Example**: VR Headset Exploded View.
*   **Key Logic**: Uses `sections` or `panels` to define the spatial relationship of parts.

### 2. Livestream UI Mockup
Showcases the model's ability to overlay complex functional UI elements over a base image.
*   **Implementation**: Utilizes the `ui_overlay` object, including `chat_log`, `viewer_stats`, and `product_card` [scripts/sync-approved-to-cms.ts:22-22]().

### 3. Settei/Genga Anime Sheets
These prompts induce a professional animation production style, featuring character turnarounds and expression guides.
*   **Implementation**: Uses the `character_base` key to maintain consistency across multiple poses on a single sheet.

### 4. 3x3 Character Expression Grid
A rigorous test of consistency, these prompts generate nine distinct facial expressions for the same character.
*   **Implementation**: Defined using the `grid_panels` key with a 3x3 configuration in the JSON prompt.

### 5. Medical & Technical Infographics
High-utility prompts for educational visuals that combine accurate diagrams with legible labels.
*   **Implementation**: Heavily reliant on the `typography` and `callout_labels` definitions within the structured prompt.

## Data Flow: From CMS to Featured Section

The following diagram illustrates how featured prompts are prioritized and rendered during the automated README generation process.

**Featured Prompt Rendering Pipeline**
```mermaid
graph TD
    subgraph "Payload CMS"
        [Prompt_Entity] -- "featured: true" --> [CMS_Database]
    end

    subgraph "Scripts Space"
        [scripts/generate-readme.ts] -- "calls" --> [fetchFeaturedPrompts]
        [fetchFeaturedPrompts] -- "GET /api/prompts?where[featured][equals]=true" --> [CMS_API]
        [CMS_API] -- "returns JSON" --> [fetchFeaturedPrompts]
        [fetchFeaturedPrompts] -- "populates" --> [featuredPromptsArray]
    end

    subgraph "Output Generation"
        [featuredPromptsArray] -- "iterated by" --> [generateMarkdown]
        [generateMarkdown] -- "writes to" --> [README_*.md]
    end

    [README_*.md] -- "renders section" --> [Featured_Prompts_Section]
```
**Sources:** [scripts/generate-readme.ts:133-133](), [scripts/sync-approved-to-cms.ts:24-24]()

## How to Find Featured Prompts

Users can locate these prompts through two primary channels:

### In the Repository
Featured prompts are always listed first in the `README.md` and its 16 localized versions (e.g., `README_ja-JP.md`, `README_hi-IN.md`). They are limited to a specific count to ensure the page remains performant, while regular prompts are capped at `MAX_REGULAR_PROMPTS_TO_DISPLAY = 120` [scripts/generate-readme.ts:14-14]().

### In the Web Gallery
The [YouMind GPT Image 2 Gallery](https://youmind.com/gpt-image-2-prompts) provides a "Featured" filter. This gallery uses the same Payload CMS backend, ensuring that any prompt marked `featured: true` in the script logic [scripts/sync-approved-to-cms.ts:24-24]() is instantly highlighted in the masonry grid layout [README.md:39-43]().

## Code Entity Association

The following diagram bridges the natural language concept of a "Featured Prompt" to the specific code entities that manage its lifecycle.

**Entity Mapping: Featured Prompt Logic**
```mermaid
classDiagram
    class PromptEntity {
        +String title
        +String content
        +Boolean featured
        +String[] categories
    }

    class SyncScript {
        <<scripts/sync-approved-to-cms.ts>>
        +parseIssue()
        +uploadMedia()
        +createPromptRecord()
    }

    class ReadmeScript {
        <<scripts/generate-readme.ts>>
        +fetchFeaturedPrompts()
        +generateMarkdown()
    }

    SyncScript ..> PromptEntity : "Sets featured status"
    ReadmeScript ..> PromptEntity : "Queries featured=true"
    PromptEntity --|> README : "Rendered in Featured Section"
```
**Sources:** [scripts/sync-approved-to-cms.ts:110-150](), [scripts/generate-readme.ts:133-145]()

---

# Page: Automation Pipeline

# Automation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-approved-to-cms.yml](.github/workflows/sync-approved-to-cms.yml)
- [.github/workflows/update-readme.yml](.github/workflows/update-readme.yml)
- [scripts/generate-readme.ts](scripts/generate-readme.ts)
- [scripts/sync-approved-to-cms.ts](scripts/sync-approved-to-cms.ts)

</details>



The **Automation Pipeline** is the architectural backbone of the `awesome-gpt-image-2` repository. It ensures that the localized README files and the web gallery remain synchronized with the underlying Payload CMS data. The system is designed to be "hands-off," using GitHub Actions to handle periodic updates and community-driven content ingestion.

### High-Level Architecture

The pipeline bridges three distinct environments: **GitHub Issues** (for community submissions), **Payload CMS** (the source of truth for prompt data), and the **GitHub Repository** (where localized READMEs are hosted).

```mermaid
graph TD
    subgraph "GitHub Interface"
        Issue["GitHub Issue (Submission)"]
        README["README_*.md (16 Locales)"]
    end

    subgraph "Automation Scripts (TypeScript)"
        SyncScript["sync-approved-to-cms.ts"]
        GenScript["generate-readme.ts"]
    end

    subgraph "Data Layer"
        CMS[("Payload CMS")]
    end

    Issue -- "Label: 'approved'" --> SyncScript
    SyncScript -- "POST /api/prompts" --> CMS
    CMS -- "GET /api/prompts" --> GenScript
    GenScript -- "fs.writeFileSync" --> README
```
**Sources:**
- [.github/workflows/sync-approved-to-cms.yml:1-59]()
- [.github/workflows/update-readme.yml:1-68]()
- [scripts/generate-readme.ts:13-55]()
- [scripts/sync-approved-to-cms.ts:116-173]()

---

### Workflow Components

The automation logic is split into two primary functional paths: **Content Ingestion** and **Content Distribution**.

#### 1. Content Ingestion (Issue to CMS)
When a user submits a prompt via the GitHub Issue template, the system waits for a maintainer to apply the `approved` label. This triggers a synchronization script that parses the natural language issue body into structured data for the CMS.

*   **Trigger:** `labeled` event on GitHub Issues [.github/workflows/sync-approved-to-cms.yml:3-5]().
*   **Logic:** Uses `parseIssue()` to convert Markdown headers (e.g., `### Prompt Title`) into key-value pairs [.scripts/sync-approved-to-cms.ts:71-114]().
*   **Mapping:** Uses `FIELD_NAME_MAP` to normalize user-facing labels to database fields [.scripts/sync-approved-to-cms.ts:27-33]().
*   **Image Handling:** Downloads images from URLs provided in the issue and uploads them to the CMS media library using `uploadImageToCMS()` [.scripts/sync-approved-to-cms.ts:160-170]().

For details on the submission logic, see [TypeScript Scripts](#3.2).

#### 2. Content Distribution (CMS to README)
To keep the repository's 16 localized README files updated, a scheduled job fetches the latest prompts from the CMS and regenerates the Markdown files.

*   **Schedule:** Runs twice daily via cron (`0 0,12 * * *`) [.github/workflows/update-readme.yml:4-6]().
*   **Localization:** Iterates through `SUPPORTED_LANGUAGES`, fetching localized content for each locale [.scripts/generate-readme.ts:16-17]().
*   **Generation:** Calls `generateMarkdown()` to build the visual grid and category sections seen in the repository [.scripts/generate-readme.ts:35-39]().
*   **Persistence:** Commits changes back to the `main` branch with a retry mechanism to handle concurrent push conflicts [.github/workflows/update-readme.yml:57-65]().

For details on the generation process, see [GitHub Actions Workflows](#3.1).

---

### System Entity Mapping

The following diagram maps the high-level automation concepts to specific code entities and API endpoints.

```mermaid
classDiagram
    class GitHub_Actions {
        update-readme.yml
        sync-approved-to-cms.yml
    }
    class TypeScript_Scripts {
        generate-readme.ts
        sync-approved-to-cms.ts
        parseIssue()
        generateMarkdown()
    }
    class Payload_CMS_API {
        /api/prompts
        /api/media
        /api/prompt-categories
    }

    GitHub_Actions --> TypeScript_Scripts : executes via npx tsx
    TypeScript_Scripts --> Payload_CMS_API : fetchAllPrompts()
    TypeScript_Scripts --> Payload_CMS_API : uploadImageToCMS()
```
**Sources:**
- [.github/workflows/update-readme.yml:41]()
- [.github/workflows/sync-approved-to-cms.yml:47]()
- [scripts/generate-readme.ts:4-11]()
- [scripts/sync-approved-to-cms.ts:3-4]()

---

### Sub-Pages

| Page | Description |
| :--- | :--- |
| **[GitHub Actions Workflows](#3.1)** | Technical breakdown of YAML configurations, cron schedules, and permission scopes for the four primary workflows. |
| **[TypeScript Scripts](#3.2)** | Detailed documentation of the parsing logic, field mapping, and Markdown generation engine. |
| **[CMS Integration (Payload CMS)](#3.3)** | Overview of the Payload CMS data models, API authentication, and media management. |

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labels.yml](.github/labels.yml)
- [.github/workflows/auto-close-stale-issues.yml](.github/workflows/auto-close-stale-issues.yml)
- [.github/workflows/sync-approved-to-cms.yml](.github/workflows/sync-approved-to-cms.yml)
- [.github/workflows/sync-labels.yml](.github/workflows/sync-labels.yml)
- [.github/workflows/update-readme.yml](.github/workflows/update-readme.yml)

</details>



This page documents the automated workflows that manage the repository's lifecycle, including content synchronization between GitHub and the Payload CMS, README generation across 16 locales, and issue maintenance.

## Workflow Overview

The repository utilizes four primary GitHub Actions workflows to maintain the prompt library and community interactions.

| Workflow | File | Primary Purpose | Trigger |
| :--- | :--- | :--- | :--- |
| **Update README** | `update-readme.yml` | Regenerates localized README files from CMS data. | Schedule (12h), Push, Manual. |
| **Sync Approved to CMS** | `sync-approved-to-cms.yml` | Parses approved issues and uploads to Payload CMS. | Issue Labeled (`approved`). |
| **Auto Close Stale Issues** | `auto-close-stale-issues.yml` | Closes inactive issues after 3 days. | Schedule (Daily). |
| **Sync Labels** | `sync-labels.yml` | Synchronizes GitHub labels with `labels.yml`. | Push to `labels.yml`. |

Sources: [.github/workflows/update-readme.yml:1-12](), [.github/workflows/sync-approved-to-cms.yml:1-5](), [.github/workflows/auto-close-stale-issues.yml:1-7](), [.github/workflows/sync-labels.yml:1-9]()

---

## 1. Update README (`update-readme.yml`)

This workflow is the heart of the repository's content delivery. it fetches the latest prompt data from the CMS and updates all 16 localized README files.

### Execution Logic and Retry Strategy
To prevent race conditions when multiple updates occur simultaneously (e.g., a manual dispatch and a scheduled run), the workflow implements a robust retry loop with exponential backoff during the `git push` phase.

**Data Flow: CMS to README**
```mermaid
graph TD
    subgraph "GitHub Actions Environment"
        TRIGGER["Trigger (Cron/Push/Manual)"] --> CHECKOUT["actions/checkout@v4"]
        CHECKOUT --> INSTALL["pnpm install"]
        INSTALL --> RUN_SCRIPT["npx tsx scripts/generate-readme.ts"]
        RUN_SCRIPT --> COMMIT["git commit README*.md"]
        COMMIT --> PUSH_LOOP{"git push retry loop"}
    end

    subgraph "External Entities"
        RUN_SCRIPT -- "Fetch Prompts" --> CMS["Payload CMS"]
        PUSH_LOOP -- "Push to main" --> REPO["GitHub Repository"]
    end

    PUSH_LOOP -- "Failure" --> REBASE["git pull --rebase origin main"]
    REBASE -- "Wait (i * 2s)" --> PUSH_LOOP
```

### Key Technical Details
*   **Permissions**: Requires `contents: write` to commit changes back to the repository [.github/workflows/update-readme.yml:14-15]().
*   **Trigger Schedule**: Runs twice daily at 00:00 and 12:00 UTC [.github/workflows/update-readme.yml:4-6]().
*   **Retry Logic**: If `git push` fails (due to remote changes), the workflow performs a `git pull --rebase` and retries up to 5 times [.github/workflows/update-readme.yml:57-65]().
*   **Optimization**: It checks for changes using `git diff` before attempting a commit to avoid empty commits [.github/workflows/update-readme.yml:49-52]().

Sources: [.github/workflows/update-readme.yml:14-68]()

---

## 2. Sync Approved to CMS (`sync-approved-to-cms.yml`)

This workflow automates the ingestion of community-contributed prompts. It acts as a bridge between the GitHub Issue system and the backend database.

### Trigger Conditions
The workflow only executes if specific conditions are met:
1.  An issue is labeled with `approved` [.github/workflows/sync-approved-to-cms.yml:21]().
2.  The issue already possesses the `prompt-submission` label [.github/workflows/sync-approved-to-cms.yml:22]().

**Entity Mapping: Issue to CMS**
```mermaid
graph LR
    subgraph "GitHub Issue (Natural Language)"
        ISSUE_BODY["github.event.issue.body"]
        ISSUE_NUM["github.event.issue.number"]
        LABEL_A["'approved' label"]
    end

    subgraph "Code Entity Space"
        SYNC_SCRIPT["scripts/sync-approved-to-cms.ts"]
        PARSE_FUNC["parseIssue()"]
        CMS_API["Payload CMS API"]
    end

    ISSUE_BODY --> SYNC_SCRIPT
    ISSUE_NUM --> SYNC_SCRIPT
    LABEL_A --> SYNC_SCRIPT
    SYNC_SCRIPT --> PARSE_FUNC
    PARSE_FUNC --> CMS_API
```

### Implementation Details
*   **Environment Variables**: Passes critical context including `ISSUE_BODY`, `CMS_HOST`, and `CMS_API_KEY` to the execution script [.github/workflows/sync-approved-to-cms.yml:40-46]().
*   **Feedback Loop**: Upon successful execution of `scripts/sync-approved-to-cms.ts`, it uses `actions/github-script` to post a congratulatory comment on the issue, informing the user that the prompt will appear in the README within 4 hours [.github/workflows/sync-approved-to-cms.yml:49-58]().

Sources: [.github/workflows/sync-approved-to-cms.yml:14-59]()

---

## 3. Auto Close Stale Issues (`auto-close-stale-issues.yml`)

To maintain a clean contribution pipeline, this workflow automatically manages inactive issues.

### Logic Flow
*   **Inactivity Threshold**: Defined as 3 days (`DAYS_INACTIVE = 3`) [.github/workflows/auto-close-stale-issues.yml:32]().
*   **Exclusion Criteria**: Issues with labels `keep-open` or `pinned` are ignored [.github/workflows/auto-close-stale-issues.yml:49-52]().
*   **Action**: If an issue (excluding Pull Requests) has no updates for 3 days, the workflow:
    1.  Creates a comment explaining the closure [.github/workflows/auto-close-stale-issues.yml:56-61]().
    2.  Updates the issue state to `closed` [.github/workflows/auto-close-stale-issues.yml:64-69]().

Sources: [.github/workflows/auto-close-stale-issues.yml:25-74]()

---

## 4. Sync Labels (`sync-labels.yml`)

This workflow ensures that the GitHub repository's label set matches the configuration defined in the codebase.

### Technical Implementation
*   **Source of Truth**: `.github/labels.yml` [.github/workflows/sync-labels.yml:28]().
*   **Execution**:
    1.  Reads and parses the YAML file manually using regex to extract `name`, `color`, and `description` [.github/workflows/sync-labels.yml:31-63]().
    2.  Fetches existing labels via `github.rest.issues.listLabelsForRepo` [.github/workflows/sync-labels.yml:66-69]().
    3.  **Upsert Logic**:
        *   If the label exists: Calls `updateLabel` [.github/workflows/sync-labels.yml:82-88]().
        *   If the label is new: Calls `createLabel` [.github/workflows/sync-labels.yml:92-98]().

Sources: [.github/workflows/sync-labels.yml:24-106](), [.github/labels.yml:1-44]()

---

# Page: TypeScript Scripts

# TypeScript Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate-readme.ts](scripts/generate-readme.ts)
- [scripts/sync-approved-to-cms.ts](scripts/sync-approved-to-cms.ts)
- [scripts/utils/cms-client.ts](scripts/utils/cms-client.ts)
- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/image-uploader.ts](scripts/utils/image-uploader.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



The automation logic of the `awesome-gpt-image-2` repository is driven by two primary TypeScript scripts located in the `scripts/` directory. These scripts manage the bidirectional synchronization between GitHub and the Payload CMS: `generate-readme.ts` (Outbound: CMS to GitHub) and `sync-approved-to-cms.ts` (Inbound: GitHub to CMS).

## 1. README Generation (`generate-readme.ts`)

This script is responsible for keeping the repository's 16 localized README files in sync with the curated content hosted on the CMS. It iterates through all supported languages, fetches the latest prompts, and writes the Markdown files.

### Execution Flow
1.  **Locale Iteration**: The script loops through the `SUPPORTED_LANGUAGES` array defined in `scripts/utils/markdown-generator.ts` [scripts/generate-readme.ts:16-17]().
2.  **Category Fetching**: For each language, it calls `fetchPromptCategories(lang.code)` to retrieve localized category titles [scripts/generate-readme.ts:20]().
3.  **Prompt Fetching**: It calls `fetchAllPrompts(lang.code, allCategories)` to get the full list of prompts for that locale [scripts/generate-readme.ts:24-27]().
4.  **Sorting**: Prompts are sorted via `sortPrompts()` to separate "Featured" from "Regular" prompts [scripts/generate-readme.ts:32]().
5.  **Markdown Construction**: The `generateMarkdown()` function builds the final string using localized templates [scripts/generate-readme.ts:35-39]().
6.  **File Writing**: The resulting string is written to the respective filename (e.g., `README.md`, `README_zh.md`) [scripts/generate-readme.ts:42]().

### Markdown Generation Logic
The script uses `generateMarkdown` from `scripts/utils/markdown-generator.ts` to assemble the page sections:
*   **Header & Navigation**: Generates the badge-based language switcher [scripts/utils/markdown-generator.ts:111-112]().
*   **Prompt Limit**: Only the first 120 regular prompts are displayed in the README to prevent file size bloat; the rest are linked to the web gallery [scripts/utils/markdown-generator.ts:40, 108-109]().
*   **Code Cleaning**: The `cleanPromptContent` function uses regex to strip markdown code blocks (e.g., ` ```json `) from prompt text to prevent rendering errors within the README's own code blocks [scripts/utils/markdown-generator.ts:79-103]().

### Data Flow: CMS to README
The following diagram illustrates how the `main()` function in `generate-readme.ts` coordinates data retrieval and file generation.

**README Generation Pipeline**
```mermaid
graph TD
    subgraph "CMS Space"
        CMS_DB[("Payload CMS")]
        API_PROMPTS["/api/prompts"]
        API_CATS["/api/prompt-categories"]
    end

    subgraph "Script: generate-readme.ts"
        MAIN["main()"]
        GEN_MD["generateMarkdown()"]
        SORT["sortPrompts()"]
    end

    subgraph "Output Space"
        MD_FILES["README.md<br/>README_zh.md<br/>... (16 files)"]
    end

    MAIN -->|"1. fetchPromptCategories()"| API_CATS
    MAIN -->|"2. fetchAllPrompts()"| API_PROMPTS
    API_PROMPTS --> MAIN
    MAIN -->|"3. process"| SORT
    SORT --> GEN_MD
    GEN_MD -->|"4. fs.writeFileSync()"| MD_FILES
```
**Sources:** [scripts/generate-readme.ts:13-55](), [scripts/utils/markdown-generator.ts:105-123]()

---

## 2. Issue Synchronization (`sync-approved-to-cms.ts`)

This script automates the ingestion of community-submitted prompts. When a GitHub Issue is labeled as `approved`, this script parses the issue body, uploads images to the CMS, and creates or updates a `Prompt` record.

### Key Utility Modules

#### Issue Parsing (`parseIssue`)
The `parseIssue` function converts the Markdown body of a GitHub Issue (generated by the `submit-prompt.yml` template) into a structured `IssueFields` object.
*   **Header Detection**: It splits the body by `### ` headers to identify field names [scripts/sync-approved-to-cms.ts:79-84]().
*   **Value Cleaning**: It uses `cleanFieldValue()` to remove `_No response_` placeholders and trim whitespace [scripts/sync-approved-to-cms.ts:62-69]().

#### Field and Language Mapping
Because GitHub Issue template labels might change or differ from CMS field names, the script uses internal maps:
*   **`FIELD_NAME_MAP`**: Maps converted header slugs (e.g., `original_author`) to the internal `IssueFields` keys (e.g., `author_name`) [scripts/sync-approved-to-cms.ts:27-33]().
*   **`LANGUAGE_MAP`**: Maps the human-readable string from the issue dropdown (e.g., `Chinese (中文)`) to the ISO locale code (e.g., `zh`) [scripts/sync-approved-to-cms.ts:36-53]().

#### Image Handling
The script extracts URLs from the `image_urls` field, downloads them, and uploads them to the CMS via `uploadImageToCMS()` in `scripts/utils/image-uploader.ts`. This ensures images are hosted on the project's own infrastructure [scripts/sync-approved-to-cms.ts:160-170]().

### Data Flow: GitHub Issue to CMS
This diagram maps the natural language fields in a GitHub Issue to the code entities and final CMS record.

**Submission Processing Pipeline**
```mermaid
graph TD
    subgraph "GitHub Space"
        ISSUE["GitHub Issue Body<br/>(Markdown)"]
        LABEL["Label: approved"]
    end

    subgraph "Script: sync-approved-to-cms.ts"
        PARSE["parseIssue()"]
        CLEAN["cleanFieldValue()"]
        MAP_F["FIELD_NAME_MAP"]
        MAP_L["LANGUAGE_MAP"]
        UPLOAD["uploadImageToCMS()"]
    end

    subgraph "CMS Space"
        C_PROMPT["createPrompt()"]
        U_PROMPT["updatePrompt()"]
        MEDIA_API["/api/media"]
    end

    ISSUE --> PARSE
    PARSE --> CLEAN
    CLEAN --> MAP_F
    CLEAN --> MAP_L
    MAP_F --> UPLOAD
    UPLOAD -->|"POST"| MEDIA_API
    MEDIA_API -->|"media_id"| C_PROMPT
    MAP_L --> C_PROMPT
    C_PROMPT -->|"New Record"| CMS[("Payload CMS")]
    U_PROMPT -->|"Update Record"| CMS
```
**Sources:** [scripts/sync-approved-to-cms.ts:71-114](), [scripts/utils/image-uploader.ts:12-56]()

---

## 3. Configuration and Constants

### Language Mapping Table
The `LANGUAGE_MAP` ensures that user-selected languages in the GitHub Issue template are correctly mapped to CMS locales.

| GitHub Dropdown Value | Code | Script Usage |
| :--- | :--- | :--- |
| `English` | `en` | `parseLanguage()` [scripts/sync-approved-to-cms.ts:55-57]() |
| `Chinese (中文)` | `zh` | `parseLanguage()` [scripts/sync-approved-to-cms.ts:38]() |
| `Japanese (日本語)` | `ja-JP` | `parseLanguage()` [scripts/sync-approved-to-cms.ts:40]() |
| `Korean (한국어)` | `ko-KR` | `parseLanguage()` [scripts/sync-approved-to-cms.ts:41]() |

### Field Mapping Logic
The `FIELD_NAME_MAP` handles discrepancies between the Issue Template UI and the CMS API requirements.

| Issue Header Slug | Mapped Field Key | CMS Field |
| :--- | :--- | :--- |
| `generated_image_urls` | `image_urls` | `sourceMedia` |
| `original_author` | `author_name` | `author.name` |
| `author_profile_link` | `author_link` | `author.link` |
| `prompt_language` | `language` | `language` |

**Sources:** [scripts/sync-approved-to-cms.ts:27-53](), [scripts/sync-approved-to-cms.ts:175-193]()

## 4. Error Handling and Resilience
*   **Image Failures**: In `sync-approved-to-cms.ts`, if an image upload fails, the script logs the error but continues with the remaining images to ensure the prompt record is still created if possible [scripts/sync-approved-to-cms.ts:166-169]().
*   **CMS Connectivity**: The `cms-client.js` utility checks for `response.ok` and throws descriptive errors (e.g., `CMS API error: ...`) to trigger failure in the GitHub Action workflow [scripts/utils/cms-client.ts:186-188]().
*   **Duplicate Prevention**: The script uses `findPromptByGitHubIssue(issueNumber)` before creating a record. If the issue has already been synced, it calls `updatePrompt()` instead of `createPrompt()` [scripts/sync-approved-to-cms.ts:173, 201-207]().

**Sources:** [scripts/sync-approved-to-cms.ts:160-210](), [scripts/utils/cms-client.ts:179-196]()

---

# Page: CMS Integration (Payload CMS)

# CMS Integration (Payload CMS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [scripts/utils/cms-client.ts](scripts/utils/cms-client.ts)
- [scripts/utils/image-uploader.ts](scripts/utils/image-uploader.ts)

</details>



This section details the backend architecture powered by Payload CMS. The CMS serves as the centralized source of truth for the prompt library, providing structured data to both the GitHub automation scripts and the web gallery.

## Overview

The system uses Payload CMS to manage prompts, media assets, and categorization. Communication with the CMS is performed via its REST API, secured by an API Key. The integration is primarily handled by two utility modules: `cms-client.ts` for data retrieval and `image-uploader.ts` for asset ingestion.

## Data Models

### Prompt Model
The `Prompt` interface defines the core data structure for a curated AI prompt. It includes metadata for display, localization, and classification.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `number` | Unique identifier. |
| `model` | `string` | The AI model identifier (e.g., `gpt-image-2`). |
| `title` | `string` | The title of the prompt. |
| `content` | `string` | The actual prompt text/JSON. |
| `translatedContent`| `string` | Localized prompt text for the current locale. |
| `media` | `Media[]` | Array of uploaded image objects from the CMS. |
| `sourceMedia` | `string[]` | Fallback array of external image URLs. |
| `author` | `Object` | Contains `name` and optional `link`. |
| `language` | `string` | The original language of the prompt submission. |
| `featured` | `boolean` | Flag for highlighting in the "Featured" section. |
| `sort` | `number` | Manual sorting priority. |
| `needReferenceImages`| `boolean`| Indicates if the prompt requires user-provided images. |
| `imageCategories` | `Object` | Relationships to `useCases`, `styles`, and `subjects`. |

Sources: [scripts/utils/cms-client.ts:104-133]()

### Media Model
The `Media` interface represents uploaded assets, including automatically generated thumbnails and responsive sizes.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `number` | Unique identifier. |
| `url` | `string` | Absolute URL to the full-resolution image. |
| `sizes` | `Object` | Map of resized versions (tiny, thumbnail, square, small, medium, large, xlarge). |
| `mimeType` | `string` | The file's MIME type (e.g., `image/webp`). |

Sources: [scripts/utils/cms-client.ts:7-102]()

### Category Types
Categorization is managed through `FilterCategory` and `PromptCategory` types, which allow for a hierarchical taxonomy (e.g., Use Cases -> E-commerce).

Sources: [scripts/utils/cms-client.ts:128-132]()

## API Endpoints and Authentication

The integration communicates with the CMS via the following REST endpoints:

*   **Prompts**: `/api/prompts` - Used to query, filter, and create prompt records.
*   **Media**: `/api/media` - Used for multipart/form-data image uploads.
*   **Categories**: `/api/prompt-categories` - Used to fetch the taxonomy for filtering.

**Authentication:**
All requests must include an `Authorization` header using the `users API-Key` scheme.
```http
Authorization: users API-Key <CMS_API_KEY>
```

Sources: [scripts/utils/cms-client.ts:181-181](), [scripts/utils/image-uploader.ts:36-36](), [.env.example:3-3]()

## Key Functions and Data Flow

### Retrieval Logic (`cms-client.ts`)

The retrieval logic implements a tiered fetching strategy to populate the README files.

*   **`fetchFeaturedPrompts(locale)`**: Retrieves prompts where `model` equals `gpt-image-2` and `featured` is true. It sorts by `featured`, `sort`, and `sourcePublishedAt`. [scripts/utils/cms-client.ts:161-196]()
*   **`fetchPromptsByCategory(categoryId, categoryTitle, locale)`**: Retrieves prompts specifically tagged with a given `useCase` ID. [scripts/utils/cms-client.ts:201-243]()
*   **`fetchAllPrompts(locale, allCategories)`**: Orchestrates the fetch by first getting featured items, then iterating through "use-cases" sub-categories to fill the library while maintaining a `seenIds` Set to prevent duplicates. [scripts/utils/cms-client.ts:251-280]()

### Upload Logic (`image-uploader.ts`)

The `uploadImageToCMS(imageUrl)` function handles the ingestion of images from GitHub Issues into the CMS.

1.  **Download**: Fetches the image from the provided `imageUrl`. [scripts/utils/image-uploader.ts:15-15]()
2.  **Buffer Conversion**: Converts the response to an `ArrayBuffer` and identifies the `contentType`. [scripts/utils/image-uploader.ts:20-21]()
3.  **FormData Creation**: Wraps the buffer in a `Blob` and appends it to `FormData` with a filename extracted from the URL. [scripts/utils/image-uploader.ts:28-30]()
4.  **CMS POST**: Sends a `POST` request to `/api/media`. [scripts/utils/image-uploader.ts:33-39]()

Sources: [scripts/utils/cms-client.ts:161-280](), [scripts/utils/image-uploader.ts:12-56]()

## Architecture Diagrams

### Data Entity Mapping
This diagram bridges the Natural Language concepts to the Code Entities within the CMS client.

Title: CMS Data Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Prompt"]
        B["Image Asset"]
        C["Category Taxonomy"]
    end

    subgraph "Code Entity Space (cms-client.ts)"
        A --> Prompt["interface Prompt"]
        B --> Media["interface Media"]
        C --> FilterCategory["interface FilterCategory"]
        
        Prompt -- "has many" --> Media
        Prompt -- "belongs to" --> FilterCategory
    end
    
    subgraph "Payload CMS API"
        Prompt --- EndpointP["/api/prompts"]
        Media --- EndpointM["/api/media"]
        FilterCategory --- EndpointC["/api/prompt-categories"]
    end
```
Sources: [scripts/utils/cms-client.ts:7-133]()

### Image Ingestion Flow
This diagram tracks the flow of an image from a GitHub Issue to the CMS Media library.

Title: Image Ingestion Data Flow
```mermaid
sequenceDiagram
    participant GH as "GitHub Issue"
    participant IU as "image-uploader.ts"
    participant CMS as "Payload CMS (/api/media)"

    GH->>IU: "imageUrl (string)"
    Note over IU: "fetch(imageUrl)"
    IU->>IU: "new Blob([imageBuffer])"
    IU->>IU: "new FormData()"
    IU->>CMS: "POST multipart/form-data"
    Note right of CMS: "Auth: users API-Key"
    CMS-->>IU: "JSON { doc: Media }"
    IU-->>GH: "Media Object"
```
Sources: [scripts/utils/image-uploader.ts:12-56]()

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



The **Localization System** in `awesome-gpt-image-2` is a robust, automated architecture designed to provide a native experience for a global audience across 16 different languages. The system is driven by a central configuration of supported locales, a comprehensive translation interface, and a generation pipeline that produces localized versions of the repository's documentation.

## Architecture Overview

The localization engine operates by mapping internal locale codes to specific README filenames and external gallery URL prefixes. This ensures that users from different regions can access content in their native language both on GitHub and in the [YouMind Web Gallery](https://youmind.com/gpt-image-2-prompts).

### Key Components

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Language Configuration** | Defines the 16 supported languages and their file mappings. | [scripts/utils/markdown-generator.ts:21-38]() |
| **Translation Interface** | A TypeScript interface `Translation` defining ~90 keys for UI text. | [scripts/utils/i18n.ts:1-93]() |
| **Locale Mapping** | Logic to convert locale codes to URL prefixes (e.g., `zh` to `zh-CN`). | [scripts/utils/markdown-generator.ts:48-57]() |
| **README Generation** | The `generateMarkdown` function that assembles localized files. | [scripts/utils/markdown-generator.ts:105-123]() |

### Data Flow and Code Entity Mapping

The following diagram illustrates how the localization data flows from the configuration to the generated output, bridging the gap between natural language requirements and code implementation.

**Localization Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User (e.g., Japanese Speaker)"]
    end

    subgraph "Code Entity Space"
        Config["SUPPORTED_LANGUAGES (LanguageConfig[])"]
        I18n["Translation Objects (en, zh, ja-JP...)"]
        TFunc["t(key, locale) Function"]
        MDGen["generateMarkdown()"]
        FileOut["README_ja-JP.md"]
    end

    User -- "Requests ja-JP" --> Config
    Config -- "Provides 'ja-JP'" --> TFunc
    I18n -- "Supplies localized strings" --> TFunc
    TFunc -- "Returns '日本語' strings" --> MDGen
    MDGen -- "Writes to filesystem" --> FileOut
```
Sources: [scripts/utils/markdown-generator.ts:21-38](), [scripts/utils/i18n.ts:1-93](), [scripts/utils/markdown-generator.ts:105-123]()

## Language Support and URL Mapping

The system supports a specific set of 16 locales defined in the `SUPPORTED_LANGUAGES` array [scripts/utils/markdown-generator.ts:21-38](). Each entry maps a language code to its display name and target filename.

To maintain consistency with the [youmind.com](https://youmind.com) web gallery, the function `getLocalePrefix()` handles the translation of internal codes to URL segments:
*   **English (`en`)**: Returns an empty string (no prefix).
*   **Simplified Chinese (`zh`)**: Maps to `zh-CN`.
*   **Others**: Codes like `zh-TW` or `ja-JP` remain unchanged.

For details on the URL construction and locale-specific logic, see **[Translation System (i18n.ts)](#4.1)**.

Sources: [scripts/utils/markdown-generator.ts:48-57](), [scripts/utils/markdown-generator.ts:63-67]()

## Automated Content Generation

The localization system is not just about static text; it also manages visual assets and content density per language. 

**Entity Relationship: Locale to Assets**
```mermaid
erDiagram
    LOCALE ||--o{ README_FILE : "generates"
    LOCALE ||--|| COVER_IMAGE : "selects"
    LOCALE ||--o{ TRANSLATION_KEY : "defines"
    
    README_FILE {
        string name "README_{locale}.md"
        int max_prompts "120"
    }
    COVER_IMAGE {
        string path "public/images/gpt-image-2-prompts-cover-{lang}.png"
    }
```

### Localized Assets
The system intelligently selects cover images based on the locale. For instance, `zh` and `zh-TW` use the Chinese cover image, while all other 14 languages default to the English cover [scripts/utils/markdown-generator.ts:179-181]().

### Content Constraints
To prevent README files from becoming excessively large, the `MAX_REGULAR_PROMPTS_TO_DISPLAY` is capped at 120 [scripts/utils/markdown-generator.ts:40-40](). Locales with more prompts will display a "More Prompts" section with a link to the full gallery [scripts/utils/markdown-generator.ts:118-118]().

For details on how the markdown is structured and the navigation badge strip, see **[Localized README Files](#4.2)**.

Sources: [scripts/utils/markdown-generator.ts:179-181](), [scripts/utils/markdown-generator.ts:40-40](), [scripts/utils/markdown-generator.ts:118-118]()

## Child Pages

*   **[Translation System (i18n.ts)](#4.1)**: Deep dive into the `Translation` interface, the `t()` lookup function, and the specific per-locale translation objects.
*   **[Localized README Files](#4.2)**: Technical details on the `generateMarkdown` pipeline, filename conventions, and the language navigation badge system.

---

# Page: Translation System (i18n.ts)

# Translation System (i18n.ts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



The translation system in `awesome-gpt-image-2` is a robust localization architecture designed to support 16 different languages. It ensures that the auto-generated README files and the web gallery maintain a consistent user experience across different locales. The system manages approximately 60 unique translation keys and provides logic for mapping locale codes to URL structures used by the YouMind platform.

### Translation Interface and Keys

The system is built around a central TypeScript interface, `Translation`, which defines the schema for all localized strings used in the repository's documentation and metadata [scripts/utils/i18n.ts:1-93]().

The interface includes several categories of keys:
*   **Promotional & Branding**: `title`, `subtitle`, `seedancePromo`, `arenaPromo` [scripts/utils/i18n.ts:2-8]().
*   **Navigation & UI**: `toc`, `viewInGallery`, `browseGallery`, `tryItNow`, `viewAll` [scripts/utils/i18n.ts:10-18]().
*   **Statistics**: `totalPrompts`, `lastUpdated`, `metric`, `count` [scripts/utils/i18n.ts:27-30]().
*   **Prompt Metadata**: `description`, `prompt`, `author`, `source`, `published` [scripts/utils/i18n.ts:31-37]().
*   **Technical Sections**: `whatIsIntro`, `multimodalUnderstanding`, `highQualityGeneration`, `raycastIntegration` [scripts/utils/i18n.ts:44-56]().
*   **Comparison Table**: `visualLayout`, `search`, `linearList`, `masonryGrid`, `ctrlFOnly` [scripts/utils/i18n.ts:81-86]().

**Data Flow: Translation Lookup**

The diagram below illustrates how the system resolves a specific string for a target locale.

**Translation Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLocale["User Target Locale (e.g., 'zh')"]
        UI_Text["Rendered Markdown Text"]
    end

    subgraph "Code Entity Space (scripts/utils/i18n.ts)"
        T_Func["t(key, locale) function"]
        T_Interface["Translation Interface"]
        LocaleMap["translations object (Record<string, Translation>)"]
        Default_EN["en (Default Object)"]
    end

    UserLocale --> T_Func
    T_Func --> LocaleMap
    LocaleMap --> T_Interface
    T_Interface --> Default_EN
    T_Func --> UI_Text
```
Sources: [scripts/utils/i18n.ts:1-93](), [scripts/utils/i18n.ts:105-123]()

### Supported Locales

The system explicitly supports 16 locales, each represented by a dedicated translation object within the `translations` record [scripts/utils/i18n.ts:95-165]().

| Locale Code | Language | Object Name |
| :--- | :--- | :--- |
| `en` | English | `en` |
| `zh` | 简体中文 | `zh` |
| `zh-TW` | 繁體中文 | `zh_TW` |
| `ja-JP` | 日本語 | `ja` |
| `ko-KR` | 한국어 | `ko` |
| `de-DE` | Deutsch | `de` |
| `fr-FR` | Français | `fr` |
| `it-IT` | Italiano | `it` |
| `pt-BR` | Português (Brasil) | `pt_BR` |
| `pt-PT` | Português | `pt_PT` |
| `es-ES` | Español | `es_ES` |
| `es-419` | Español (Latinoamérica) | `es_419` |
| `hi-IN` | हिन्दी | `hi_IN` |
| `th-TH` | ไทย | `th_TH` |
| `vi-VN` | Tiếng Việt | `vi_VN` |
| `tr-TR` | Türkçe | `tr_TR` |

Sources: [scripts/utils/markdown-generator.ts:21-38](), [scripts/utils/i18n.ts:95-165]()

### Core Functions

The translation system provides two primary utility functions to manage localization logic.

#### `t(key, locale)`
The `t()` function is the primary lookup utility. It accepts a key from the `Translation` interface and a locale string. If the requested locale is not found in the `translations` map, it defaults to English (`en`) [scripts/utils/i18n.ts:1181-1190]().

#### `getLocalePrefix(locale)`
This function maps internal locale codes to the URL structure required by the YouMind web gallery. It follows specific routing rules:
*   `en` returns an empty string (root domain) [scripts/utils/markdown-generator.ts:49-51]().
*   `zh` is mapped to `zh-CN` [scripts/utils/markdown-generator.ts:52-54]().
*   All other codes (e.g., `ja-JP`, `zh-TW`) remain unchanged [scripts/utils/markdown-generator.ts:55-57]().

**Locale to URL Mapping Logic**
```mermaid
graph LR
    subgraph "Input Locale Code"
        IN_EN["'en'"]
        IN_ZH["'zh'"]
        IN_OTHER["'ja-JP' / 'es-ES'"]
    end

    subgraph "getLocalePrefix() Logic"
        PREFIX_EN["'' (Empty)"]
        PREFIX_ZH["'zh-CN'"]
        PREFIX_SAME["Same as Input"]
    end

    subgraph "Code Entity Space"
        B_URL["buildPromptsUrl()"]
        GALLERY["https://youmind.com/[prefix]/gpt-image-2-prompts"]
    end

    IN_EN --> PREFIX_EN
    IN_ZH --> PREFIX_ZH
    IN_OTHER --> PREFIX_SAME
    
    PREFIX_EN --> B_URL
    PREFIX_ZH --> B_URL
    PREFIX_SAME --> B_URL
    B_URL --> GALLERY
```
Sources: [scripts/utils/markdown-generator.ts:48-67]()

### Implementation in Markdown Generation

The translation system is heavily utilized by the `generateMarkdown` function to build localized README files. It affects:
1.  **Header Generation**: Titles and subtitles are translated via `t('title', locale)` [scripts/utils/markdown-generator.ts:133-141]().
2.  **Language Navigation**: The `SUPPORTED_LANGUAGES` array is used to generate the badge strip at the top of every README [scripts/utils/markdown-generator.ts:150-176]().
3.  **Cover Images**: A conditional check ensures `zh` and `zh-TW` use a Chinese-localized cover image, while all others use the English version [scripts/utils/markdown-generator.ts:179-181]().

Sources: [scripts/utils/markdown-generator.ts:105-123](), [scripts/utils/markdown-generator.ts:178-181]()

---

# Page: Localized README Files

# Localized README Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_de-DE.md](README_de-DE.md)
- [README_es-419.md](README_es-419.md)
- [README_es-ES.md](README_es-ES.md)
- [README_fr-FR.md](README_fr-FR.md)
- [README_hi-IN.md](README_hi-IN.md)
- [README_it-IT.md](README_it-IT.md)
- [README_ja-JP.md](README_ja-JP.md)
- [README_ko-KR.md](README_ko-KR.md)
- [README_pt-BR.md](README_pt-BR.md)
- [README_pt-PT.md](README_pt-PT.md)
- [README_th-TH.md](README_th-TH.md)
- [README_tr-TR.md](README_tr-TR.md)
- [README_vi-VN.md](README_vi-VN.md)
- [README_zh-TW.md](README_zh-TW.md)
- [README_zh.md](README_zh.md)
- [public/images/gpt-image-2-prompts-cover-en.png](public/images/gpt-image-2-prompts-cover-en.png)
- [public/images/gpt-image-2-prompts-cover-zh.png](public/images/gpt-image-2-prompts-cover-zh.png)

</details>



This repository maintains 16 auto-generated README files to support a global audience. These files are not edited manually; instead, they are programmatically generated from a central data source (Payload CMS) and a translation system to ensure consistency across all supported languages.

## File Naming and Locales

The system generates a primary `README.md` (English) and 15 additional localized versions. The naming convention follows the pattern `README_{locale}.md`.

| Locale Code | Language | Filename |
| :--- | :--- | :--- |
| `en` | English | `README.md` |
| `zh` | Simplified Chinese | `README_zh.md` |
| `zh-TW` | Traditional Chinese | `README_zh-TW.md` |
| `ja-JP` | Japanese | `README_ja-JP.md` |
| `ko-KR` | Korean | `README_ko-KR.md` |
| `de-DE` | German | `README_de-DE.md` |
| `es-ES` | Spanish | `README_es-ES.md` |
| `hi-IN` | Hindi | `README_hi-IN.md` |

Sources: [README_de-DE.md:21-21](), [README_ja-JP.md:21-21](), [README_hi-IN.md:21-21]()

## Generation Logic (`generateMarkdown`)

The `generateMarkdown()` function is responsible for assembling the content of each README file. It uses the `i18n.ts` translation objects to localize headers, category names, and UI labels.

### Data Flow Diagram: README Generation
This diagram illustrates how the `generateMarkdown` function bridges the CMS data and the localized file output.

"README Generation Data Flow"
```mermaid
graph TD
    subgraph "CMS Space"
        CMS_DATA["Payload CMS Prompts"]
    end

    subgraph "Code Entity Space"
        SCRIPT["scripts/generate-readme.ts"]
        GEN_MD["generateMarkdown()"]
        I18N["src/i18n.ts"]
        LANG_MAP["SUPPORTED_LANGUAGES"]
    end

    subgraph "Output Space"
        MD_FILES["README_*.md Files"]
    end

    CMS_DATA -->|fetch| SCRIPT
    LANG_MAP -->|iterate| GEN_MD
    I18N -->|provide strings| GEN_MD
    SCRIPT --> GEN_MD
    GEN_MD -->|write| MD_FILES
```
Sources: [scripts/generate-readme.ts:1-50](), [src/i18n.ts:1-20]()

## Display Caps and Overflow

To prevent the README files from becoming excessively large and hitting GitHub's rendering limits, the system implements a display cap.

*   **`MAX_REGULAR_PROMPTS_TO_DISPLAY = 120`**: The script only renders the first 120 prompts directly in the markdown file.
*   **'More Prompts' Section**: When the total number of prompts exceeds the cap, a "More Prompts" section is appended. This section provides a direct link to the full web gallery on `youmind.com`, filtered by the appropriate locale.

Sources: [README_de-DE.md:33-43](), [README_ja-JP.md:33-43]()

## UI Components

### Language Navigation Badge Strip
Every README contains a standardized badge strip at the top (under the header image) to allow users to switch between languages easily. The badge for the *current* file is highlighted with a `brightgreen` color and the text "Current", while others are `lightgrey` with "Click to View".

Example from `README_de-DE.md`:
`[![Deutsch](https://img.shields.io/badge/Deutsch-Current-brightgreen)](README_de-DE.md)`

Sources: [README_de-DE.md:21-21](), [README_es-419.md:21-21]()

### Cover Image Locale Logic
The cover image displayed in the `## View in Web Gallery` section follows a specific locale logic to optimize visual relevance:
*   **Chinese Locales**: `zh` and `zh-TW` use the Chinese-branded cover image located at `public/images/gpt-image-2-prompts-cover-zh.png`.
*   **Global Locales**: All other 14 languages (English, Japanese, German, etc.) default to the English cover image at `public/images/gpt-image-2-prompts-cover-en.png`.

Sources: [README_de-DE.md:29-29](), [README_ja-JP.md:29-29](), [README_hi-IN.md:29-29]()

## Technical Entity Mapping
This diagram maps the natural language requirements to specific code entities within the automation scripts.

"Localization Logic Mapping"
```mermaid
classDiagram
    class GenerateReadmeScript {
        +SUPPORTED_LANGUAGES
        +generateMarkdown(locale)
        +writeFiles()
    }
    class I18nSystem {
        +TranslationInterface
        +LANGUAGE_MAP
        +getLocalePrefix(locale)
    }
    class ReadmeLayout {
        +BadgeStrip
        +CategorySection
        +FeaturedSection
        +AllPromptsSection
    }

    GenerateReadmeScript --> I18nSystem : uses for strings
    GenerateReadmeScript --> ReadmeLayout : defines structure
    ReadmeLayout --|> MD_File : Output
```
Sources: [scripts/generate-readme.ts:1-100](), [src/i18n.ts:1-50]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/submit-prompt.yml](.github/ISSUE_TEMPLATE/submit-prompt.yml)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)

</details>



The **Awesome GPT Image 2** repository is a community-driven library. We rely on contributions from prompt engineers and AI enthusiasts to maintain a high-quality collection of visual generation patterns. This guide provides a high-level overview of how you can contribute new prompts or report issues with existing content.

To ensure quality control and automated synchronization with our backend CMS, we exclusively use **GitHub Issues** as the entry point for all contributions [docs/CONTRIBUTING.md:15-18]().

### Contribution Overview

The following diagram illustrates the relationship between the community submission process and the underlying code entities that handle the data.

**Community to Code Entity Mapping**
```mermaid
graph TD
    User["Community Contributor"] -- "Fills" --> IssueTemplate["submit-prompt.yml"]
    IssueTemplate -- "Creates" --> GHIssue["GitHub Issue (prompt-submission)"]
    Maintainer["Maintainer"] -- "Reviews & Labels" --> GHIssue
    GHIssue -- "Triggers" --> SyncScript["sync-approved-to-cms.ts"]
    SyncScript -- "Parses" --> FieldMap["FIELD_NAME_MAP"]
    SyncScript -- "Uploads to" --> PayloadCMS["Payload CMS"]
```
Sources: [.github/ISSUE_TEMPLATE/submit-prompt.yml:1-5](), [docs/CONTRIBUTING.md:83-90]()

---

## Prompt Submission Workflow

The submission process is designed to be low-friction for users while providing structured data for our automation pipeline. Contributors use a specific issue template that captures metadata such as the prompt text, author attribution, and result images.

Once an issue is submitted, it undergoes a manual review by the maintenance team. The transition from a "Natural Language" submission to a "Code-Ready" asset is triggered by the application of the `approved` label.

*   **SLA**: Submissions are typically reviewed within 48 hours [docs/CONTRIBUTING.md:22-22]().
*   **Automation**: Approved prompts are synced to the CMS and will appear in the localized README files within a 4-hour window [docs/CONTRIBUTING.md:23-24]().

For a detailed step-by-step guide on the submission fields and the lifecycle of a prompt, see **[Prompt Submission Workflow](#5.1)**.

Sources: [docs/CONTRIBUTING.md:19-25](), [.github/ISSUE_TEMPLATE/submit-prompt.yml:22-120]()

---

## Quality Standards and Licensing

To maintain the reputation of the library as a "pixel-perfect" resource, we enforce strict quality standards. We look for prompts that demonstrate the unique capabilities of GPT Image 2, such as complex layouts, text rendering, and consistent character styles.

### Content Lifecycle Diagram

This diagram shows how content moves through the system's quality gates.

**Content Validation Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
    A["Submission"] --> B{"Quality Check"}
    B -- "Reject" --> C["Closed Issue"]
    B -- "Approve" --> D["'approved' Label"]
    end

    subgraph "Code & Data Space"
    D --> E["sync-approved-to-cms.ts"]
    E --> F["CMS Prompt Record"]
    F --> G["generate-readme.ts"]
    G --> H["README_*.md"]
    end
```
Sources: [docs/CONTRIBUTING.md:83-90](), [docs/CONTRIBUTING.md:57-74]()

### Key Requirements
*   **Licensing**: All contributions are licensed under **CC BY 4.0** [docs/CONTRIBUTING.md:79-79]().
*   **Media**: Images must be high-resolution (min 512px) and free of watermarks [docs/CONTRIBUTING.md:44-51]().
*   **Safety**: We strictly prohibit NSFW or harmful content [docs/CONTRIBUTING.md:71-72]().

For detailed acceptance criteria and the copyright takedown process, see **[Quality Standards and Licensing](#5.2)**.

Sources: [docs/CONTRIBUTING.md:44-82](), [.github/ISSUE_TEMPLATE/submit-prompt.yml:120-130]()

---

## Reporting Bugs and Feedback

If you encounter issues with the repository scripts, broken links in the README, or incorrect prompt translations, please use the **Bug Report** template.

*   **Bug Reports**: Used for technical issues with the automation pipeline or repository structure [.github/ISSUE_TEMPLATE/bug-report.yml:1-4]().
*   **Copyright Takedowns**: If you believe content infringes on your intellectual property, please open a Bug Report issue for immediate review [.github/ISSUE_TEMPLATE/submit-prompt.yml:13-15]().

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-58](), [docs/CONTRIBUTING.md:95-95]()

---

# Page: Prompt Submission Workflow

# Prompt Submission Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/submit-prompt.yml](.github/ISSUE_TEMPLATE/submit-prompt.yml)
- [.github/workflows/sync-approved-to-cms.yml](.github/workflows/sync-approved-to-cms.yml)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)

</details>



This page details the technical implementation and operational procedures for contributing new prompts to the GPT Image 2 library. The workflow leverages GitHub Issue Templates, GitHub Actions, and a Payload CMS backend to ensure a high-quality, automated pipeline from submission to publication.

## Workflow Overview

The submission process is designed to be low-friction for contributors while maintaining strict quality control through a manual review gate.

| Stage | Actor | Action | SLA / Window |
| :--- | :--- | :--- | :--- |
| **Submission** | Contributor | Fills `submit-prompt.yml` Issue Template | N/A |
| **Review** | Maintainer | Quality check and labeling | 48 Hours |
| **Sync** | GitHub Action | `sync-approved-to-cms.yml` triggers | Immediate on label |
| **Publish** | GitHub Action | `update-readme.yml` regenerates READMEs | 4 Hours (cron) |

**Sources:** [docs/CONTRIBUTING.md:13-25](), [docs/CONTRIBUTING.md:83-90]()

---

## 1. Submission: The Issue Template

All contributions must originate from the GitHub Issue system to ensure data consistency. The repository uses a YAML-based issue template located at `.github/ISSUE_TEMPLATE/submit-prompt.yml`.

### Field Specifications
The template captures the following structured data:

| Field ID | Type | Description | Required |
| :--- | :--- | :--- | :--- |
| `title` | input | Short descriptive title (max 80 chars). | Yes |
| `prompt` | textarea | The full text of the prompt. | Yes |
| `description` | textarea | Explanation of the prompt's purpose and usage. | Yes |
| `need_reference_images` | dropdown | Boolean: Does the prompt require user-provided images? | No |
| `image_urls` | textarea | One URL per line of generated results. | Yes |
| `author_name` | input | Name or nickname for attribution. | Yes |
| `author_link` | input | Profile link (Twitter, Portfolio, etc.). | No |
| `source_link` | input | URL to the original post/tweet. | No |
| `language` | dropdown | One of 16 supported languages. | Yes |
| `terms` | checkboxes | Agreement to CC BY 4.0 and rights confirmation. | Yes |

**Sources:** [.github/ISSUE_TEMPLATE/submit-prompt.yml:22-130]()

---

## 2. Review and Labeling Logic

Once an issue is submitted, it is automatically tagged with the `prompt-submission` label as defined in the template metadata [[.github/ISSUE_TEMPLATE/submit-prompt.yml:4]()].

### The 'approved' Trigger
The automation pipeline is dormant until a maintainer applies the `approved` label. The workflow `sync-approved-to-cms.yml` specifically monitors for the `labeled` event.

**Key Constraints:**
- The added label **must** be `approved`.
- The issue **must** already possess the `prompt-submission` label to prevent accidental syncs from bug reports or other issue types.

**Sources:** [.github/workflows/sync-approved-to-cms.yml:16-22](), [docs/CONTRIBUTING.md:22-23]()

---

## 3. Automation: Sync to CMS

When the approval criteria are met, the `sync` job executes. This job bridges the "Natural Language Space" (the Issue body) to the "Code Entity Space" (the CMS API).

### Data Flow Diagram: Issue to CMS
This diagram illustrates how the GitHub Action parses the raw markdown body into structured entities for the Payload CMS.

```mermaid
graph TD
    subgraph "GitHub Environment"
        A["Issue Body (Markdown)"] --> B["scripts/sync-approved-to-cms.ts"]
        C["ISSUE_NUMBER"] --> B
        D["CMS_API_KEY"] --> B
    end

    subgraph "Code Entity Space: sync-approved-to-cms.ts"
        B --> E["parseIssue()"]
        E --> F["cleanFieldValue()"]
        F --> G["FIELD_NAME_MAP"]
        G --> H["Payload CMS Request Payload"]
    end

    subgraph "External CMS (Payload)"
        H --> I["/api/media (Upload Images)"]
        I --> J["/api/prompts (Create Entry)"]
    end

    J --> K["Success Callback"]
    K --> L["github.rest.issues.createComment()"]
```
**Sources:** [.github/workflows/sync-approved-to-cms.yml:39-47](), [.github/workflows/sync-approved-to-cms.yml:49-58]()

### Implementation Details
The script `scripts/sync-approved-to-cms.ts` performs the following technical steps:
1. **Parsing**: It extracts values from the `ISSUE_BODY` environment variable using the identifiers defined in the YAML template.
2. **Image Processing**: It iterates through the `image_urls`, downloads the files, and uploads them to the CMS `/api/media` endpoint.
3. **Entry Creation**: It posts a JSON object to `/api/prompts` containing the parsed text, author metadata, and references to the newly created media IDs.
4. **Notification**: Upon success, it uses `actions/github-script` to post a congratulatory comment on the issue [[.github/workflows/sync-approved-to-cms.yml:49-58]()].

---

## 4. CMS to README Synchronization

The prompt does not appear in the repository's README files immediately. The repository runs a scheduled synchronization to ensure all 16 localized READMEs are updated.

### The 4-Hour Sync Window
The `update-readme.yml` workflow (typically triggered by a cron schedule or manually) executes `scripts/generate-readme.ts`. This script:
1. Fetches all approved prompts from the CMS.
2. Iterates through all `SUPPORTED_LANGUAGES`.
3. Rebuilds `README.md` and all `README_{locale}.md` files.

**Sources:** [docs/CONTRIBUTING.md:24-25](), [docs/CONTRIBUTING.md:89-90]()

### System Entity Mapping
This diagram shows the relationship between the CMS data and the generated files.

```mermaid
graph LR
    subgraph "CMS Entities"
        P["Prompt Collection"]
        M["Media Collection"]
    end

    subgraph "Code Entity Space: generate-readme.ts"
        P --> F1["fetchAllPrompts()"]
        F1 --> G1["generateMarkdown()"]
        G1 --> L1["i18n.ts (Translations)"]
    end

    subgraph "Repository Files"
        L1 --> R1["README.md (English)"]
        L1 --> R2["README_zh.md"]
        L1 --> R3["README_ja.md"]
        L1 --> RN["...other 13 locales"]
    end
```
**Sources:** [docs/CONTRIBUTING.md:89-90](), [.github/workflows/sync-approved-to-cms.yml:57]()

---

## 5. Summary of Rules and Standards

To pass the 48-hour review, submissions must adhere to the following:

- **Image Quality**: Minimum width of 512px; recommended 1024px-2048px. Files must be < 5MB [[docs/CONTRIBUTING.md:44-51]()].
- **Content Safety**: Strictly SFW (Safe For Work). No harmful, offensive, or plagiarized content [[docs/CONTRIBUTING.md:67-73]()].
- **Licensing**: All submissions are released under **CC BY 4.0**. Contributors must confirm they have the right to share the content [[.github/ISSUE_TEMPLATE/submit-prompt.yml:120-130](), [docs/CONTRIBUTING.md:75-82]()].

**Sources:** [docs/CONTRIBUTING.md:44-82]()

---

# Page: Quality Standards and Licensing

# Quality Standards and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [LICENSE](LICENSE)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/FAQ.md](docs/FAQ.md)

</details>



This page outlines the rigorous technical and aesthetic standards required for contributions to the `awesome-gpt-image-2` repository. It also details the legal framework (CC BY 4.0) that governs the use of shared prompts and images, and the mechanism for addressing copyright concerns.

## Acceptance Criteria

To maintain the repository as a premium resource for GPT Image 2 users, all submissions must undergo a manual review process based on specific quality pillars.

### Quality Pillars
The following criteria are used by reviewers to evaluate submissions:
*   **Originality & Attribution**: Content must be original or provide clear attribution to the primary creator [docs/CONTRIBUTING.md:61-61]().
*   **High Fidelity**: Results must demonstrate the advanced capabilities of the GPT Image 2 model, such as complex lighting, detailed textures, or precise text rendering [docs/CONTRIBUTING.md:62-62]().
*   **Reproducibility**: Prompts must be clear enough for other users to achieve similar high-quality results [docs/CONTRIBUTING.md:63-63]().
*   **Safety**: All content must be "Safe for Work" (SFW) [docs/CONTRIBUTING.md:65-65]().

### Rejection Reasons
Submissions are rejected if they contain:
*   **Low Quality**: Blurry, low-resolution, or artifact-heavy images [docs/CONTRIBUTING.md:69-69]().
*   **Plagiarism**: Content submitted without rights or proper attribution [docs/CONTRIBUTING.md:70-70]().
*   **NSFW/Harmful**: Any material that is offensive, harmful, or sexually explicit [docs/CONTRIBUTING.md:71-72]().
*   **Spam**: Promotional content or low-effort "filler" prompts [docs/CONTRIBUTING.md:73-73]().

**Sources:** [docs/CONTRIBUTING.md:61-73](), [docs/FAQ.md:60-68]()

---

## Image Requirements

Images serve as the visual proof-of-concept for every prompt. To ensure the automated pipeline can process and display these images across the README and the web gallery, they must meet the following technical specifications:

| Requirement | Specification |
| :--- | :--- |
| **Minimum Width** | 512px [docs/CONTRIBUTING.md:47-47]() |
| **Recommended Width** | 1024px - 2048px [docs/CONTRIBUTING.md:48-48]() |
| **File Size** | < 5MB per image [docs/CONTRIBUTING.md:50-50]() |
| **Supported Formats** | JPEG, PNG, WebP [docs/CONTRIBUTING.md:49-49]() |
| **Watermarks** | None (except original author's) [docs/CONTRIBUTING.md:51-51]() |

### Data Flow: Image Submission to Gallery
The following diagram illustrates how image requirements are enforced through the submission and sync process.

**Title: Image Validation and Sync Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (GitHub Issue)"
        A["Issue Body (URL list)"] -- "parseIssue()" --> B["sync-approved-to-cms.ts"]
    end

    subgraph "Code Entity Space (Automation)"
        B -- "validate image constraints" --> C["Payload CMS API"]
        C -- "Upload to /api/media" --> D["Media Storage"]
    end

    subgraph "External Display"
        D -- "Served via CDN" --> E["Web Gallery"]
        D -- "Markdown Reference" --> F["README.md"]
    end

    style B stroke-dasharray: 5 5
```
**Sources:** [docs/CONTRIBUTING.md:44-52](), [docs/FAQ.md:31-34](), [docs/FAQ.md:41-43]()

---

## Licensing (CC BY 4.0)

The repository and all its contributed content are licensed under the **Creative Commons Attribution 4.0 International License (CC BY 4.0)** [LICENSE:1-1]().

### Permissions
Under this license, users are free to:
*   **Share**: Copy and redistribute the material in any medium or format [LICENSE:17-17]().
*   **Adapt**: Remix, transform, and build upon the material for any purpose, including commercial use [LICENSE:18-18]().

### Obligations
*   **Attribution**: Users must give appropriate credit, provide a link to the license, and indicate if changes were made [LICENSE:22-22]().
*   **No Additional Restrictions**: Users may not apply legal terms or technological measures that legally restrict others from doing anything the license permits [LICENSE:24-24]().

**Sources:** [LICENSE:1-33](), [docs/CONTRIBUTING.md:75-82](), [docs/FAQ.md:45-48]()

---

## Copyright Takedown Process

The `YouMind-OpenLab` team respects intellectual property rights. If a user identifies content that violates their copyright or is used without permission, they should follow the formal report process.

### Bug Report and Takedown Workflow
The repository utilizes the `bug-report.yml` template to handle various issues, including technical bugs and content concerns.

**Title: Takedown Request and Content Removal Logic**
```mermaid
graph TD
    subgraph "User Interface"
        U["Reporter"] -- "Submits bug-report.yml" --> I["GitHub Issue (label: bug)"]
    end

    subgraph "Administrative Action"
        I -- "Manual Verification" --> M["Maintainer Review"]
        M -- "If Infringing" --> D["Payload CMS Dashboard"]
        D -- "Delete Prompt Record" --> S["Database Sync"]
    end

    subgraph "Repository Update"
        S -- "Next Schedule (4h)" --> G["generate-readme.ts"]
        G -- "Exclude Deleted ID" --> R["Updated README.md"]
    end
```

### Reporting Procedure
1.  **Submit Bug Report**: Navigate to the issues page and select the **Bug Report** template [/.github/ISSUE_TEMPLATE/bug-report.yml:1-4]().
2.  **Provide Details**: In the `description` field, specify the prompt title and the nature of the copyright violation [/.github/ISSUE_TEMPLATE/bug-report.yml:13-21]().
3.  **Additional Context**: Include links to original work or proof of ownership in the `additional` context section [/.github/ISSUE_TEMPLATE/bug-report.yml:52-57]().
4.  **Resolution**: Once verified, the maintainers will remove the entry from the CMS, which will automatically remove it from the README in the next 4-hour update cycle [docs/FAQ.md:37-39]().

**Sources:** [/.github/ISSUE_TEMPLATE/bug-report.yml:1-58](), [docs/CONTRIBUTING.md:95-95](), [docs/FAQ.md:69-72]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/LOCAL_DEVELOPMENT.md](docs/LOCAL_DEVELOPMENT.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tsconfig.json](tsconfig.json)

</details>



This page provides a technical guide for developers to configure and run the automation scripts within the `awesome-gpt-image-2` repository locally. The setup allows for testing README generation and issue synchronization before deploying changes to GitHub Actions.

## Prerequisites

To run the automation pipeline locally, the following environment is required:

*   **Node.js**: Version 20 or higher [docs/LOCAL_DEVELOPMENT.md:5-5]().
*   **Package Manager**: `pnpm` is recommended (as specified in the lockfile and package configuration), though `npm` is supported [package.json:21-21](), [docs/LOCAL_DEVELOPMENT.md:6-6]().
*   **CMS Access**: Credentials for a Payload CMS instance [docs/LOCAL_DEVELOPMENT.md:7-7]().

## Installation

Install the project dependencies using the following command:

```bash
pnpm install
```
Sources: [docs/LOCAL_DEVELOPMENT.md:14-14](), [package.json:10-21]()

## Environment Configuration

The scripts rely on environment variables to authenticate with the CMS and GitHub. A template is provided in `.env.example` [package.json:1-3]().

### Required Variables (Core)
These are mandatory for running the README generation script (`pnpm run generate`).

| Variable | Description |
| :--- | :--- |
| `CMS_HOST` | The base URL of the Payload CMS instance (e.g., `https://your-cms-host.com`) |
| `CMS_API_KEY` | The API key used for authenticated requests to CMS endpoints |

### Optional Variables (Issue Sync)
These are required only if you are testing the `sync-approved-to-cms.ts` script locally.

| Variable | Description |
| :--- | :--- |
| `GITHUB_TOKEN` | A Personal Access Token (classic) with `repo` scope |
| `GITHUB_REPOSITORY` | The target repository (e.g., `YouMind-OpenLab/awesome-gpt-image-2`) |
| `ISSUE_NUMBER` | The ID of the GitHub Issue to parse and sync |
| `ISSUE_BODY` | (Optional) Mock issue content for local testing |

Sources: [docs/LOCAL_DEVELOPMENT.md:29-68](), [.env.example:1-3]()

## Available Scripts

The project defines two primary entry points in `package.json` [package.json:6-9]():

### 1. README Generation
```bash
pnpm run generate
```
This executes `tsx scripts/generate-readme.ts`. It fetches prompt data from the CMS, iterates through 16 locales, and regenerates the localized `README.md` files [docs/LOCAL_DEVELOPMENT.md:38-47]().

### 2. Issue Synchronization
```bash
pnpm run sync
```
This executes `tsx scripts/sync-approved-to-cms.ts`. It parses a specific GitHub issue, uploads associated media to the CMS, and creates a new Prompt record [docs/LOCAL_DEVELOPMENT.md:80-83]().

## Technical Implementation

### Environment Variable Loading
Both scripts utilize `dotenv` to load variables from the `.env` file into `process.env` at the very start of execution [docs/LOCAL_DEVELOPMENT.md:94-98]().

**Variable Priority:**
1.  **System Environment Variables**: Highest priority (overrides `.env`) [docs/LOCAL_DEVELOPMENT.md:104-104]().
2.  **`.env` File**: Loaded by `dotenv/config` [docs/LOCAL_DEVELOPMENT.md:105-105]().
3.  **Defaults**: Hardcoded values within the scripts [docs/LOCAL_DEVELOPMENT.md:106-106]().

### Data Flow: Local Development

The following diagram illustrates how the local environment interacts with external services during script execution.

**System Entity Mapping**
"Natural Language Space" -> "Code Entity Space"
*   **Config Loader** -> `dotenv/config` [docs/LOCAL_DEVELOPMENT.md:97-97]()
*   **README Script** -> `scripts/generate-readme.ts` [package.json:7-7]()
*   **Sync Script** -> `scripts/sync-approved-to-cms.ts` [package.json:8-8]()
*   **HTTP Client** -> `node-fetch` [package.json:18-18]()

```mermaid
graph TD
    subgraph "Local Environment"
        ENV[".env file"] -->|loads| PROC["process.env"]
        PROC -->|auth| GEN["scripts/generate-readme.ts"]
        PROC -->|auth| SYNC["scripts/sync-approved-to-cms.ts"]
        
        GEN -->|writes| RM["README.md / README_*.md"]
    end

    subgraph "External Services"
        GEN <-->|GET /api/prompts| CMS["Payload CMS"]
        SYNC <-->|GET /repos/:owner/:repo/issues| GH["GitHub API"]
        SYNC -->|POST /api/media| CMS
        SYNC -->|POST /api/prompts| CMS
    end

    style ENV stroke-dasharray: 5 5
```
Sources: [docs/LOCAL_DEVELOPMENT.md:145-156](), [package.json:6-9]()

## Security Best Practices

*   **Git Exclusion**: The `.env` file is included in `.gitignore` to prevent accidental leakage of `CMS_API_KEY` or `GITHUB_TOKEN` [docs/LOCAL_DEVELOPMENT.md:117-117]().
*   **Credential Isolation**: Developers should use a local or staging CMS instance for testing rather than the production environment [docs/LOCAL_DEVELOPMENT.md:172-176]().
*   **Token Scope**: GitHub tokens should be limited to the minimum required permissions (`repo` scope for issue management) [docs/LOCAL_DEVELOPMENT.md:74-74]().

## Troubleshooting

| Error | Cause | Resolution |
| :--- | :--- | :--- |
| `CMS API error: 401` | Invalid `CMS_API_KEY` | Verify key permissions and ensure `CMS_HOST` has no trailing slash [docs/LOCAL_DEVELOPMENT.md:130-133](). |
| `ISSUE_NUMBER not provided` | Missing env var for sync | Provide `ISSUE_NUMBER` in `.env` or via CLI: `ISSUE_NUMBER=1 pnpm run sync` [docs/LOCAL_DEVELOPMENT.md:135-138](). |
| `Failed to fetch image` | Network/Access issue | Check if image URLs in the issue body are publicly accessible [docs/LOCAL_DEVELOPMENT.md:140-144](). |

Sources: [docs/LOCAL_DEVELOPMENT.md:128-144]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/submit-prompt.yml](.github/ISSUE_TEMPLATE/submit-prompt.yml)
- [README.md](README.md)
- [README_ja-JP.md](README_ja-JP.md)
- [README_ko-KR.md](README_ko-KR.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [scripts/utils/cms-client.ts](scripts/utils/cms-client.ts)
- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



This page provides technical definitions for terms, jargon, and domain concepts specific to the `awesome-gpt-image-2` repository. It maps high-level concepts to their underlying implementations in the TypeScript scripts and CMS architecture.

## Domain Terms

### GPT Image 2 (duct-tape)
The internal codename for OpenAI's next-generation image generation model. Key characteristics documented in this repository include pixel-perfect text rendering, cross-image consistency, and "True Art Style Induction" [scripts/utils/i18n.ts:137-142]().

### Featured Prompts
A curated subset of prompts that are highlighted at the top of the README. In the code, these are identified by the `featured` boolean property [scripts/utils/cms-client.ts:124](). They are fetched with a specific sort order: `-featured, sort, -sourcePublishedAt` [scripts/utils/cms-client.ts:166]().

### Raycast Friendly
A designation for prompts that support dynamic arguments using the [Raycast Snippets](https://raycast.com/help/snippets) syntax (e.g., `{argument name="quote"}`). These prompts are identified in the gallery by a specific badge [scripts/utils/i18n.ts:145-149]().

## Code & Implementation Concepts

### Prompt Schema
The data structure representing a single prompt entry. It includes metadata for both the display (title, description) and the generation (content, model, needReferenceImages) [scripts/utils/cms-client.ts:104-133]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `content` | `string` | The raw prompt text used for image generation [scripts/utils/cms-client.ts:109](). |
| `translatedContent` | `string` | The localized version of the prompt content for the current locale [scripts/utils/cms-client.ts:110](). |
| `sourceMedia` | `string[]` | An array of image URLs associated with the prompt [scripts/utils/cms-client.ts:113](). |
| `needReferenceImages` | `boolean` | Flag indicating if the prompt requires a user-provided image input [scripts/utils/cms-client.ts:126](). |

### Category Taxonomy
Prompts are organized into a three-axis taxonomy: `useCases`, `styles`, and `subjects` [scripts/utils/cms-client.ts:129-131](). In the README generation, `use-cases` categories are prioritized to fetch categorized prompts [scripts/utils/cms-client.ts:260-262]().

### Locale Prefix Logic
The system maps internal locale codes (e.g., `zh`, `en`) to URL segments used on the web gallery.
- `en` maps to an empty string (default) [scripts/utils/markdown-generator.ts:49-51]().
- `zh` maps to `zh-CN` [scripts/utils/markdown-generator.ts:52-54]().
- All other codes (e.g., `ja-JP`) remain unchanged [scripts/utils/markdown-generator.ts:56]().

## System Architecture Diagrams

### Data Flow: CMS to Localized READMEs
The following diagram illustrates how the `generate-readme.ts` script (referred to via `generateMarkdown`) transforms CMS data into 16 different localized files.

**README Generation Pipeline**
```mermaid
graph TD
    subgraph "External Data"
        CMS["Payload CMS API"]
    end

    subgraph "Code Entity Space"
        S1["fetchAllPrompts()"]
        S2["generateMarkdown()"]
        S3["t() Function"]
        I18N["i18n.ts (Translation Map)"]
    end

    subgraph "Output Space"
        R1["README.md (English)"]
        R2["README_zh.md (Chinese)"]
        R3["README_ja-JP.md (Japanese)"]
    end

    CMS -- "fetch JSON" --> S1
    S1 -- "Prompt[]" --> S2
    I18N -- "Locale Strings" --> S3
    S3 -- "Interpolated Text" --> S2
    S2 -- "fs.writeFileSync" --> R1
    S2 -- "fs.writeFileSync" --> R2
    S2 -- "fs.writeFileSync" --> R3
```
**Sources:** [scripts/utils/cms-client.ts:251-254](), [scripts/utils/markdown-generator.ts:105-123](), [scripts/utils/i18n.ts:1-93]()

### Code-to-Natural-Language Mapping
This diagram bridges the technical identifiers used in the TypeScript logic with the user-facing concepts in the Markdown output.

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        T1["'Featured Prompts' Section"]
        T2["'All Prompts' Section"]
        T3["Gallery URL"]
    end

    subgraph "Code Entity Space"
        C1["Prompt.featured == true"]
        C2["MAX_REGULAR_PROMPTS_TO_DISPLAY"]
        C3["buildPromptsUrl(locale)"]
        C4["generateLanguageNavigation()"]
    end

    C1 --> T1
    C2 -- "Limits" --> T2
    C3 --> T3
    C4 -- "Renders" --> B["Language Badges"]
```
**Sources:** [scripts/utils/cms-client.ts:191](), [scripts/utils/markdown-generator.ts:40](), [scripts/utils/markdown-generator.ts:63](), [scripts/utils/markdown-generator.ts:150]()

## Script Utilities

### Prompt Cleaning
The function `cleanPromptContent` is used to strip Markdown code block markers (like ` ```json ` or ` ``` `) from the raw prompt text before it is displayed in the README, ensuring a clean copy-paste experience for users [scripts/utils/markdown-generator.ts:79-103]().

### Language Configuration
The `SUPPORTED_LANGUAGES` array defines the mapping between locale codes, native display names, and target filenames [scripts/utils/markdown-generator.ts:21-38]().

| Code | Native Name | Filename |
| :--- | :--- | :--- |
| `en` | English | `README.md` |
| `zh` | 简体中文 | `README_zh.md` |
| `ko-KR` | 한국어 | `README_ko-KR.md` |

**Sources:** [scripts/utils/markdown-generator.ts:21-38](), [scripts/utils/markdown-generator.ts:79-103](), [scripts/utils/cms-client.ts:104-133](), [scripts/utils/i18n.ts:137-149]()