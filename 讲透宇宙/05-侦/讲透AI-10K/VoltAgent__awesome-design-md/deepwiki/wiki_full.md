# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `awesome-design-md` repository is a curated collection of design system specifications following the `DESIGN.md` format. It provides a library of high-fidelity design tokens and principles extracted from leading developer-focused websites and AI platforms. The primary goal is to enable AI coding agents to generate pixel-perfect, consistent user interfaces by providing them with a structured, markdown-based design reference [README.md:29-31]().

## What is DESIGN.md?

`DESIGN.md` is a plain-text design system document, a concept introduced by Google Stitch, optimized for consumption by Large Language Models (LLMs) [README.md:34-38](). Unlike traditional design handoffs that rely on complex Figma exports or JSON schemas, `DESIGN.md` uses Markdown—the format LLMs read most effectively—to define the visual identity of a project [README.md:38-43]().

### The Role of Markdown in AI Development

| File | Consumer | Primary Responsibility |
|------|----------|-------------------------|
| `AGENTS.md` | Coding Agents | Defines how to build and architect the project |
| `DESIGN.md` | Design/Coding Agents | Defines how the project should look and feel |

Sources: [README.md:40-44]()

## Core Components of an Entry

Every entry in this collection is standardized to ensure compatibility with AI agents. Each directory typically contains three critical files that bridge the gap between abstract design rules and concrete implementation.

### System Architecture Diagram

The following diagram illustrates how the `DESIGN.md` file interacts with the preview assets and the AI agent to produce code.

"System-to-Code Interaction"
```mermaid
graph TD
    subgraph "Design System Entry"
        D["DESIGN.md"]
        P1["preview.html (Light)"]
        P2["preview-dark.html (Dark)"]
    end

    subgraph "Implementation Space"
        Agent["AI Coding Agent"]
        Project["Project Source Code"]
    end

    D -- "Context Provider" --> Agent
    P1 -- "Visual Validation" --> Agent
    P2 -- "Visual Validation" --> Agent
    Agent -- "Generates UI" --> Project
    
    style D stroke-width:2px
    style Agent stroke-width:2px
```
Sources: [README.md:49-72]()

### The Standardized Structure
Each `DESIGN.md` file in this repository follows an extended version of the Stitch format, organized into nine mandatory sections [README.md:49-51]():

1.  **Visual Theme & Atmosphere**: Mood and design philosophy [README.md:55]().
2.  **Color Palette & Roles**: Semantic naming and functional roles [README.md:56]().
3.  **Typography Rules**: Font families and hierarchy tables [README.md:57]().
4.  **Component Stylings**: Interactive states for buttons, cards, and inputs [README.md:58]().
5.  **Layout Principles**: Spacing scales and grid philosophy [README.md:59]().
6.  **Depth & Elevation**: Shadow systems and surface hierarchy [README.md:60]().
7.  **Do's and Don'ts**: Design guardrails and anti-patterns [README.md:61]().
8.  **Responsive Behavior**: Breakpoints and collapsing strategies [README.md:62]().
9.  **Agent Prompt Guide**: Ready-to-use prompts for LLMs [README.md:63]().

For a deep dive into these sections, see **[Nine-Section Structure](#2.1)**.

## Workflow and Navigation

The repository is organized by industry categories to help developers find an aesthetic that matches their project's intent.

### Category Breakdown
The collection currently includes over 50 design systems across several categories [README.md:19-20]():
*   **AI & Machine Learning**: High-tech, often dark-themed interfaces like Claude, Mistral, and VoltAgent [README.md:81-94]().
*   **Developer Tools**: Precise, code-centric designs such as Vercel, Linear, and Supabase [README.md:96-111]().
*   **Infrastructure & Cloud**: Technical and blueprint-style systems like Stripe and HashiCorp [README.md:113-122]().
*   **Design & Productivity**: Diverse aesthetics from Notion's minimalism to Figma's gallery style [README.md:124-135]().

### High-Level Usage Flow
"Natural Language to Code Entity Space"
```mermaid
sequenceDiagram
    participant User as "Developer"
    participant Repo as "awesome-design-md"
    participant Agent as "AI Agent (e.g. Cursor/Claude)"
    participant Code as "Project Codebase"

    User->>Repo: Selects design (e.g., /design-md/vercel/)
    User->>Code: Copies DESIGN.md to root directory
    User->>Agent: "Build a landing page using DESIGN.md"
    Agent->>Agent: Parses Section 2 (Colors) & Section 4 (Components)
    Agent->>Code: Generates components with --theme-primary variables
```
Sources: [README.md:73-77]()

## Detailed Guides

For more specific information on using or expanding this collection, refer to the following child pages:

*   **[Getting Started](#1.1)**: A step-by-step guide on the "Select → Copy → Instruct" workflow and how to use the `preview.html` files to validate AI output.
*   **[Contributing New Entries](#1.2)**: Requirements for adding new sites to the collection, including quality bars for the `DESIGN.md` content and HTML preview standards.

Sources: [README.md:73-77](), [README.md:49-72]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [design-md/airtable/README.md](design-md/airtable/README.md)
- [design-md/cal/README.md](design-md/cal/README.md)

</details>



This guide provides a step-by-step technical workflow for integrating the **Awesome Design MD** collection into your development process. By leveraging the `DESIGN.md` format, you can provide AI coding agents with a structured, plain-text design system that ensures visual consistency without the need for complex design handoff tools.

## The Two-Step Workflow

The core utility of this repository revolves around a simple "Select and Instruct" pattern. This workflow bridges the gap between high-level aesthetic choices and the implementation of UI components by an AI agent.

### 1. Select: Picking a Design System
Browse the `design-md/` directory to find a brand or aesthetic that matches your project's goals. Each entry in the collection is self-contained within its own folder [README.md:81-111]().

To validate a choice before implementation, every design system includes two visual catalogs:
*   `preview.html`: A single-file HTML catalog demonstrating the light-mode implementation of the tokens [README.md:70]().
*   `preview-dark.html`: The corresponding dark-mode catalog [README.md:71]().

These files serve as a "Living Style Guide," rendering the exact CSS variables, typography scales, and component geometries defined in the `DESIGN.md` file [design-md/airtable/README.md:17-18]().

### 2. Instruct: Deploying to your Project
Once a system is chosen, copy the `DESIGN.md` file into your project's root directory [README.md:76](). This file acts as the "source of truth" for the design agent, much like an `AGENTS.md` file acts as the source of truth for logic and architecture [README.md:40-43]().

**The Instruction Phase:**
Point your AI agent (e.g., Cursor, Claude, or Google Stitch) to the file and provide a prompt such as:
> "Using the design tokens and principles defined in `DESIGN.md`, build a landing page hero section with a primary CTA and a feature grid."

## Relationship Between Files

The repository structure ensures that the design intent (Markdown) is verifiable (HTML).

### Data Flow: Markdown to Browser
The following diagram illustrates how the `DESIGN.md` file informs both the AI agent's code generation and the visual previews provided in the repository.

**Design System Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["DESIGN.md"]
    end

    subgraph "Code Entity Space"
        B["AI Agent (Cursor/Claude)"]
        C["preview.html / preview-dark.html"]
        D["Project Source Code"]
    end

    A -- "Context Injection" --> B
    A -- "Token Reference" --> C
    B -- "Generates UI via" --> D
    C -- "Visual Validation" --> A
    
    style A stroke-width:2px
```
Sources: [README.md:34-46](), [design-md/airtable/README.md:7-13]()

## Technical Breakdown of DESIGN.md

Every `DESIGN.md` file in this collection follows a standardized nine-section structure derived from the Google Stitch format [README.md:51-53](). This structure is optimized for LLM consumption, moving from abstract "Atmosphere" to concrete "Agent Prompts."

| Section | Code Entity / Purpose | Key Data Points |
| :--- | :--- | :--- |
| **1. Visual Theme** | `Atmosphere` | Mood, density, and core philosophy [README.md:55](). |
| **2. Color Palette** | `Design Tokens` | Semantic names, Hex codes, and functional roles [README.md:56](). |
| **3. Typography** | `Type Scale` | Font families, weights, and hierarchy tables [README.md:57](). |
| **4. Components** | `UI Patterns` | Button states, card geometries, and input styles [README.md:58](). |
| **5. Layout** | `Spacing Scale` | Grid systems and whitespace philosophy [README.md:59](). |
| **6. Depth** | `Elevation` | Shadow systems and surface layering [README.md:60](). |
| **7. Guardrails** | `Do's & Don'ts` | Anti-patterns to prevent "hallucinated" styles [README.md:61](). |
| **8. Responsive** | `Breakpoints` | Mobile-to-desktop transition strategies [README.md:62](). |
| **9. Prompt Guide** | `Agent Instructions` | Ready-to-use snippets for the LLM [README.md:63](). |

### Mapping Markdown to Implementation
The AI agent maps the text-based definitions in `DESIGN.md` to specific CSS implementations.

**Token-to-CSS Mapping**
```mermaid
graph LR
    subgraph "DESIGN.md Section 2 & 3"
        T1["'Primary Accent: #10b981'"]
        T2["'Font: Geist Sans'"]
    end

    subgraph "Generated Code (CSS Variables)"
        C1["--theme-primary"]
        C2["--font-main"]
    end

    subgraph "UI Component"
        U1["Button.tsx"]
    end

    T1 --> C1
    T2 --> C2
    C1 --> U1
    C2 --> U1
```
Sources: [README.md:56-58](), [design-md/airtable/README.md:13-17]()

## Using Previews for Validation

Before committing to a design, open `preview.html` or `preview-dark.html` in a browser. These files are designed to be "Interactive Design Token Catalogs" [design-md/airtable/README.md:10-11]().

*   **Color Swatches:** Verify the semantic roles (e.g., `background`, `foreground`, `muted`).
*   **Typography Scale:** Inspect the line-heights and letter-spacing defined in Section 3.
*   **Component Gallery:** See how the "Component Stylings" from Section 4 look when rendered with the defined shadows and radii.

By using these previews, developers can ensure the `DESIGN.md` they provide to an AI agent will result in the desired aesthetic before a single line of project code is written.

Sources: [README.md:65-72](), [design-md/cal/README.md:15-23]()

---

# Page: Contributing New Entries

# Contributing New Entries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [design-md/airtable/README.md](design-md/airtable/README.md)

</details>



This page provides technical guidance for contributors wishing to expand the **Awesome Design MD** collection. It covers the mandatory standards for `DESIGN.md` files and the accompanying preview HTML catalogs, ensuring that every submission maintains the high fidelity required for AI agents to generate pixel-perfect UI.

## Contribution Workflow

The contribution process follows a standard GitHub PR flow but requires specific technical artifacts for each new design system entry.

### Requesting and Submitting
1.  **Request a Site**: Open an issue to suggest a new website or platform to be reverse-engineered into a `DESIGN.md`.
2.  **Submit a PR**: Create a new directory under `design-md/{site-name}/` containing the three required files: `DESIGN.md`, `preview.html`, and `preview-dark.html` [README.md:65-72]().
3.  **Update Root**: Add the new entry to the categorized list in the root `README.md` [README.md:79-115]().

### Submission Data Flow
The following diagram illustrates how a contributor's manual analysis of a target website is transformed into the repository's standardized structure.

**Contribution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Target Website Analysis"] -- "Manual Extraction" --> B["Drafting DESIGN.md"]
        B -- "Define Rules" --> C["Visual Theme & Atmosphere"]
        B -- "Define Tokens" --> D["Color Palette & Roles"]
    end

    subgraph "Code Entity Space"
        B -- "Generate" --> E["design-md/site/DESIGN.md"]
        E -- "Mirror Tokens" --> F["design-md/site/preview.html"]
        E -- "Mirror Tokens" --> G["design-md/site/preview-dark.html"]
        F -- "Self-contained" --> H["CSS Variables --theme_*"]
    end

    E -.-> I["AI Agent Consumption"]
    F -.-> J["Visual Validation"]
```
Sources: [README.md:34-45](), [README.md:49-64](), [README.md:65-72]()

## Quality Bar Requirements

Every entry must adhere to the [Stitch DESIGN.md format](https://stitch.withgoogle.com/docs/design-md/format/) with extended sections specific to this repository [README.md:49-51]().

### The Nine-Section Standard
A submission is only accepted if it includes all nine mandatory sections in the `DESIGN.md` file:

| # | Section | Requirement |
|---|---------|-------------|
| 1 | **Visual Theme & Atmosphere** | Captures mood, density, and core design philosophy [README.md:55](). |
| 2 | **Color Palette & Roles** | Must include semantic names, HEX codes, and functional roles [README.md:56](). |
| 3 | **Typography Rules** | Full hierarchy table including families, weights, and sizes [README.md:57](). |
| 4 | **Component Stylings** | Detailed specs for buttons, cards, and inputs with state definitions [README.md:58](). |
| 5 | **Layout Principles** | Spacing scales (e.g., 8px grid) and whitespace philosophy [README.md:59](). |
| 6 | **Depth & Elevation** | Precise shadow systems and surface hierarchy levels [README.md:60](). |
| 7 | **Do's and Don'ts** | Design guardrails and common anti-patterns [README.md:61](). |
| 8 | **Responsive Behavior** | Breakpoints and mobile collapsing strategies [README.md:62](). |
| 9 | **Agent Prompt Guide** | Ready-to-use prompts for AI agents [README.md:63](). |

Sources: [README.md:49-64]()

## Preview HTML Standards

The `preview.html` and `preview-dark.html` files serve as the "ground truth" for the design system. They are interactive catalogs that validate the rules written in the `DESIGN.md` [design-md/airtable/README.md:15-18]().

### Technical Constraints
*   **Self-Contained**: Each HTML file must be a single standalone file. All CSS must be in a `<style>` block, and no external dependencies (other than fonts) should be required.
*   **Token Mirroring**: Every color and spacing value defined in the `DESIGN.md` must be represented as a CSS variable (e.g., `--theme_primary`, `--theme_bg_surface`) within the preview files.
*   **Component Coverage**: The preview must render a visual catalog of:
    *   Color swatches with labels.
    *   Typography scale (H1 through Small).
    *   Buttons (Primary, Secondary, Ghost) in all states (Hover, Active).
    *   Cards and elevation levels.
    *   Form elements (Inputs, Checkboxes).

Sources: [README.md:65-72](), [design-md/airtable/README.md:15-18]()

## Pull Request Checklist

Before submitting a PR, ensure the following technical checks are met:

1.  **Directory Structure**: Files are located in `design-md/{site-name}/`.
2.  **Naming Convention**: Files are exactly named `DESIGN.md`, `preview.html`, and `preview-dark.html`.
3.  **Markdown Integrity**: The `DESIGN.md` uses valid GFM (GitHub Flavored Markdown) so LLMs can parse it without errors [README.md:36-38]().
4.  **Visual Match**: The preview files accurately reflect the aesthetic of the target site (e.g., if submitting "Vercel", the preview should use "Geist" font and 0px border-radius where appropriate) [README.md:109]().
5.  **Categorization**: The site is added to the correct category in the root `README.md` (e.g., AI & Machine Learning, Dev Tools, etc.) [README.md:79-130]().

### Component Mapping Logic
The following diagram shows how the `DESIGN.md` sections map to specific code entities in the `preview.html` file.

**Token-to-Preview Mapping**
```mermaid
classDiagram
    class DESIGN_md {
        +Section2_ColorPalette
        +Section3_Typography
        +Section5_SpacingScale
    }
    class preview_html {
        +CSS_Variables
        +Style_Guide_Layout
        +Component_Library
    }
    DESIGN_md --|> preview_html : "Defines Values"
    
    note for preview_html "CSS Variables:
--theme_bg
--theme_text
--theme_radius
--theme_shadow"

    note for DESIGN_md "Rules:
'Use 8px grid'
'Use Inter font'
'Use #000 for text'"
```
Sources: [README.md:49-72](), [design-md/airtable/README.md:15-18]()

---

# Page: The DESIGN.md Format

# The DESIGN.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)

</details>



The `DESIGN.md` file is the core primitive of this collection. It serves as a standardized, plain-text design system document specifically optimized for consumption by Large Language Models (LLMs) and AI coding agents [README.md:34-38](). By providing a structured markdown representation of a brand's visual identity, it enables agents to generate UI that adheres to specific aesthetic constraints without requiring Figma access or complex JSON schemas [README.md:36-38]().

Every entry in the `awesome-design-md` repository follows a strict nine-section specification to ensure consistency and machine-readability across all 54+ design systems [README.md:19-51]().

### Structure Overview

The following diagram illustrates how the `DESIGN.md` format bridges the gap between high-level brand concepts and the specific code entities used to implement them.

**Design System Mapping: Concept to Code**
```mermaid
graph TD
    subgraph "Natural Language Space (DESIGN.md)"
        A["Visual Theme & Atmosphere"] --> B["Color Palette & Roles"]
        B --> C["Typography Rules"]
        C --> D["Component Stylings"]
    end

    subgraph "Code Entity Space (Implementation)"
        E["--theme_primary"]
        F["--theme_text-weak"]
        G[".btn-primary"]
        H["font-family: 'Haas'"]
        I["box-shadow: ..."]
    end

    B -.->|"Maps to"| E
    B -.->|"Maps to"| F
    C -.->|"Defines"| H
    D -.->|"Applies"| G
    D -.->|"Uses"| I
```
Sources: [README.md:53-63](), [design-md/airtable/DESIGN.md:14-27]()

---

### [Nine-Section Structure](#2.1)

Each `DESIGN.md` file is divided into nine mandatory sections that capture the full spectrum of a site's visual language. This ranges from the abstract "Atmosphere" (Section 1) to concrete "Responsive Behavior" (Section 8) and an "Agent Prompt Guide" (Section 9) [README.md:53-63]().

The structure ensures that an AI agent understands not just *what* color to use, but *why* and *where* it belongs in the hierarchy. For example, Section 2 (Color Palette & Roles) defines semantic names like `--theme_text-weak` alongside their hex values, while Section 4 (Component Stylings) explains how those colors apply to button states and card borders [design-md/airtable/DESIGN.md:16-38](), [design-md/airtable/DESIGN.md:60-69]().

For a detailed breakdown of what belongs in each section, see **[Nine-Section Structure](#2.1)**.

### [Design Tokens and CSS Variables](#2.2)

A critical feature of the `DESIGN.md` format is the translation of design values into functional design tokens. These tokens are typically expressed as CSS custom properties (variables) within the documentation [design-md/airtable/DESIGN.md:14-14]().

The collection utilizes specific naming conventions such as `--theme_*` or `--cds-*` to categorize tokens by their functional role [design-md/airtable/DESIGN.md:22-27](). This allows AI agents to write styles that are theme-aware, making it trivial to swap a `DESIGN.md` file and see the entire UI update instantly.

**Token Flow Diagram**
```mermaid
flowchart LR
    subgraph "DESIGN.md Definitions"
        Token["'Airtable Blue' (#1b61c9)"]
        Role["'Primary CTA'"]
    end

    subgraph "CSS Implementation"
        Var["--theme_button-bg: #1b61c9;"]
        Class[".btn { background: var(--theme_button-bg); }"]
    end

    Token --> Var
    Role --> Var
    Var --> Class
```
Sources: [design-md/airtable/DESIGN.md:18-20](), [design-md/airtable/DESIGN.md:63-63]()

For details on naming conventions and token pipelines, see **[Design Tokens and CSS Variables](#2.2)**.

### [Preview HTML Catalogs](#2.3)

To complement the markdown documentation, every design system includes a `preview.html` and, where applicable, a `preview-dark.html` file [README.md:67-71](). These serve as "living style guides" that provide visual validation of the `DESIGN.md` rules.

These files are self-contained and demonstrate:
* **Color Swatches**: Visual representation of the primary, semantic, and neutral palettes [design-md/airtable/DESIGN.md:18-34]().
* **Typography Scales**: Examples of the font hierarchy from Display Hero to Caption [design-md/airtable/DESIGN.md:47-58]().
* **Component Gallery**: Realized versions of buttons, cards, and inputs defined in the text [design-md/airtable/DESIGN.md:60-69]().
* **Spacing & Elevation**: Visualizing the 8px grid and shadow systems [design-md/airtable/DESIGN.md:70-76]().

For more information on the structure and requirements of these catalogs, see **[Preview HTML Catalogs](#2.3)**.

---
**Sources:**
* [README.md:34-71]()
* [design-md/airtable/DESIGN.md:1-90]()

---

# Page: Nine-Section Structure

# Nine-Section Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/cal/DESIGN.md](design-md/cal/DESIGN.md)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)

</details>



This page provides a detailed technical breakdown of the nine mandatory sections required in every `DESIGN.md` file within the `awesome-design-md` collection. These sections are engineered to bridge the gap between high-level brand aesthetics and concrete implementation details that AI agents and developers need to generate pixel-perfect interfaces.

The structure follows the [Stitch DESIGN.md format](https://stitch.withgoogle.com/docs/design-md/format/) but extends it with specific technical requirements for color roles, typography scales, and agent prompting [README.md:49-64]().

### Data Flow Overview

The `DESIGN.md` file serves as the source of truth for the visual system. In the `awesome-design-md` workflow, these definitions are mirrored in `preview.html` and `preview-dark.html` as CSS custom properties to provide a live validation environment [README.md:65-72]().

**Natural Language to Code Mapping**

| DESIGN.md Section | Code Entity Equivalent | Purpose |
|:---|:---|:---|
| 2. Color Palette & Roles | `--theme_*`, `--cds-*` variables | Maps semantic intent to hex values |
| 3. Typography Rules | `font-family`, `line-height`, `letter-spacing` | Defines the rhythmic scale of text |
| 4. Component Stylings | `.btn-primary`, `.card`, `:hover` states | Defines CSS class properties and interactions |
| 6. Depth & Elevation | `box-shadow`, `z-index`, `backdrop-filter` | Defines the Z-axis hierarchy |

---

## 1. Visual Theme & Atmosphere
This section captures the "vibe" and design philosophy. It uses descriptive technical language to set the stage for the AI agent.

*   **Mandatory Content:** Primary mood (e.g., "cinematic dark," "warm minimalism"), density (compact vs. airy), and key brand identifiers [design-md/framer/DESIGN.md:3-9]().
*   **Why:** It provides the "Global Style" context that prevents the agent from making generic design choices.

**Sources:** [design-md/airtable/DESIGN.md:3-15](), [design-md/framer/DESIGN.md:3-19]()

---

## 2. Color Palette & Roles
A structured list of colors categorized by their functional utility.

*   **Mandatory Content:** Hex codes paired with semantic names (e.g., `Airtable Blue (#1b61c9)`) and their specific roles (e.g., "Primary CTA") [design-md/airtable/DESIGN.md:16-38]().
*   **Implementation:** These should be mapped directly to CSS variables like `--theme_text-primary` or `--theme_button-bg` [design-md/airtable/DESIGN.md:14-14]().

**Sources:** [design-md/airtable/DESIGN.md:16-38](), [design-md/cal/DESIGN.md:21-53]()

---

## 3. Typography Rules
The most data-dense section, defining the font stack and the hierarchy table.

*   **Mandatory Content:**
    *   **Font Families**: Primary, Display, and Monospace stacks [design-md/cal/DESIGN.md:54-63]().
    *   **Hierarchy Table**: Columns for Role, Font, Size, Weight, Line Height, and Letter Spacing [design-md/framer/DESIGN.md:59-81]().
*   **Technical Detail:** Must specify `letter-spacing` (tracking) and `line-height` (leading) as these are often the "secret sauce" of premium designs (e.g., Framer's -5.5px tracking) [design-md/framer/DESIGN.md:63-63]().

**Sources:** [design-md/framer/DESIGN.md:50-87](), [design-md/cal/DESIGN.md:54-90]()

---

## 4. Component Stylings
Detailed specifications for recurring UI elements.

*   **Mandatory Content:** Visual specs for Buttons (padding, radius, states), Cards (borders, shadows), and Inputs [design-md/airtable/DESIGN.md:60-69]().
*   **Interaction States:** Must define `:hover`, `:active`, and `:focus` behaviors [design-md/cal/DESIGN.md:93-96]().

**Sources:** [design-md/airtable/DESIGN.md:60-69](), [design-md/cal/DESIGN.md:91-100]()

---

## 5. Layout Principles
The rules governing the grid and whitespace.

*   **Mandatory Content:** The base spacing unit (usually 4px or 8px), standard section padding, and the border-radius scale [design-md/airtable/DESIGN.md:70-73]().

**Sources:** [design-md/airtable/DESIGN.md:70-73](), [design-md/cal/DESIGN.md:101-104]()

---

## 6. Depth & Elevation
The system for shadows and surface layering.

*   **Mandatory Content:** Specific `box-shadow` values and "ring" border techniques [design-md/cal/DESIGN.md:9-9]().
*   **Technical Detail:** Multi-layer shadow strings are preferred over single values to achieve "soft" professional depth [design-md/airtable/DESIGN.md:35-38]().

**Sources:** [design-md/airtable/DESIGN.md:74-77](), [design-md/cal/DESIGN.md:105-115]()

---

## 7. Do's and Don'ts
Guardrails to prevent the AI from hallucinating off-brand patterns.

*   **Mandatory Content:** Bulleted lists of "Always" vs "Never" behaviors (e.g., "Don't use heavy shadows," "Do use positive letter-spacing") [design-md/airtable/DESIGN.md:78-81]().

**Sources:** [design-md/airtable/DESIGN.md:78-81](), [design-md/framer/DESIGN.md:100-105]()

---

## 8. Responsive Behavior
Instructions for how the design adapts to different screens.

*   **Mandatory Content:** Breakpoint values (e.g., 425px, 1024px) and specific collapsing strategies (e.g., "grid collapse to single column") [design-md/airtable/DESIGN.md:82-83]().

**Sources:** [design-md/airtable/DESIGN.md:82-83](), [README.md:62-62]()

---

## 9. Agent Prompt Guide
The "TL;DR" for the AI, optimized for quick context injection.

*   **Mandatory Content:** A condensed list of core colors and a pre-written prompt the user can copy-paste to start building [design-md/airtable/DESIGN.md:85-90]().

**Sources:** [design-md/airtable/DESIGN.md:85-90](), [README.md:63-63]()

---

## System Architecture Diagrams

### Diagram 1: Design-to-Code Mapping
This diagram shows how the natural language definitions in `DESIGN.md` map to the technical implementation in the `preview.html` files.

```mermaid
graph TD
    subgraph "Natural Language Space (DESIGN.md)"
        A["Section 2: Color Palette"] -- "defines" --> B["Airtable Blue (#1b61c9)"]
        C["Section 3: Typography"] -- "defines" --> D["Haas Font (48px)"]
        E["Section 6: Depth"] -- "defines" --> F["Blue-tinted shadow"]
    end

    subgraph "Code Entity Space (preview.html)"
        G["--theme_accent: #1b61c9;"]
        H["font-family: 'Haas', sans-serif;"]
        I["box-shadow: rgba(45,127,249,0.28) 0px 1px 3px;"]
    end

    B -.-> G
    D -.-> H
    F -.-> I
```
**Sources:** [design-md/airtable/DESIGN.md:13-20](), [README.md:65-72]()

### Diagram 2: AI Agent Consumption Flow
This diagram illustrates how an AI Agent processes the `DESIGN.md` structure to generate a component.

```mermaid
sequenceDiagram
    participant User
    participant Agent as AI Coding Agent
    participant DesignMD as DESIGN.md File
    participant CSS as Output CSS/HTML

    User->>Agent: "Build a primary button"
    Agent->>DesignMD: Lookup Section 2 (Color Roles)
    DesignMD-->>Agent: "Primary CTA = #1b61c9"
    Agent->>DesignMD: Lookup Section 4 (Component Stylings)
    DesignMD-->>Agent: "Radius: 12px, Padding: 16px 24px"
    Agent->>DesignMD: Lookup Section 3 (Typography)
    DesignMD-->>Agent: "Font: Haas, Weight: 500, Size: 16px"
    Agent->>CSS: Generate .btn-primary { ... }
```
**Sources:** [README.md:31-44](), [design-md/airtable/DESIGN.md:57-63]()

---

# Page: Design Tokens and CSS Variables

# Design Tokens and CSS Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/airtable/preview.html](design-md/airtable/preview.html)
- [design-md/cal/preview.html](design-md/cal/preview.html)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)

</details>



This page details the technical implementation of design tokens within the `awesome-design-md` repository. It explains how high-level aesthetic principles documented in `DESIGN.md` files are translated into functional CSS custom properties within the preview HTML catalogs, and how these tokens serve as the primary interface for AI agents.

## Token Architecture and Data Flow

Design tokens in this system bridge the gap between natural language descriptions and executable code. The architecture follows a strict pipeline where visual characteristics are first codified in a `DESIGN.md` file and then mirrored as CSS variables in `preview.html` and `preview-dark.html`.

### The Token-to-Component Pipeline

1.  **Extraction**: Visual properties (hex codes, font stacks, spacing values) are identified from the target brand's production environment.
2.  **Documentation**: These values are recorded in the `## 2. Color Palette & Roles` and `## 3. Typography Rules` sections of a `DESIGN.md` file [design-md/airtable/DESIGN.md:16-59]().
3.  **Variable Mapping**: Tokens are mapped to CSS custom properties within the `:root` selector of the preview files [design-md/airtable/preview.html:11-11]().
4.  **Component Consumption**: UI components (buttons, cards, navbars) reference these variables rather than hardcoded values to ensure system-wide consistency [design-md/airtable/preview.html:20-20]().

### Technical Data Flow Diagram

The following diagram illustrates how a single token (e.g., a primary brand color) moves from the specification phase to the rendered output.

**Figure 1: Token Propagation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["DESIGN.md Section 2: Color Palette"] -- "Defines Hex" --> B["#1b61c9 (Airtable Blue)"]
        C["DESIGN.md Section 9: Agent Guide"] -- "Maps Role" --> D["CTA: #1b61c9"]
    end

    subgraph "Code Entity Space"
        B --> E[":root CSS Variables"]
        E -- "--blue: #1b61c9" --> F[".nav-cta Class"]
        E -- "--blue: #1b61c9" --> G[".btn-blue Class"]
        F -- "background: var(--blue)" --> H["Rendered Navigation Button"]
        G -- "background: var(--blue)" --> I["Rendered Hero CTA"]
    end
```
**Sources:** [design-md/airtable/DESIGN.md:9-14](), [design-md/airtable/preview.html:11-20]()

## Naming Conventions and Semantic Roles

The repository utilizes three primary naming conventions for CSS variables to handle different levels of abstraction.

### 1. Brand-Specific Tokens (`--theme_*`)
Used primarily in the `DESIGN.md` specifications to define the core identity of the system. These are often semantic rather than literal.
*   Example: `--theme_button-text-spotlight` [design-md/airtable/DESIGN.md:22-22]().
*   Example: `--theme_success-text` [design-md/airtable/DESIGN.md:25-25]().

### 2. Global Component Tokens (`--cds-*` or `--mds-*`)
Referencing established design systems like IBM's Carbon (`--cds`) or Material Design (`--mds`), these tokens are used when a `DESIGN.md` entry is modeled after a structured enterprise system.

### 3. Utility Tokens (Short-form)
In the `preview.html` files, variables are often shortened for readability and rapid prototyping while maintaining the link to the design system.
*   `--white`: Primary surface [design-md/airtable/preview.html:11-11]().
*   `--navy`: Primary text [design-md/airtable/preview.html:11-11]().
*   `--blue`: Primary interactive accent [design-md/airtable/preview.html:11-11]().

| Category | Variable Example | Purpose |
| :--- | :--- | :--- |
| **Colors** | `--charcoal` | Defines the core brand color palette [design-md/cal/preview.html:12-12](). |
| **Typography** | `--font-display` | Sets the typeface for high-impact headings [design-md/cal/preview.html:21-21](). |
| **Elevation** | `--shadow-ring` | Defines the specific shadow/depth signature [design-md/cal/preview.html:18-18](). |

**Sources:** [design-md/airtable/DESIGN.md:14-14](), [design-md/cal/preview.html:11-24]()

## Implementation Detail: Typography and Spacing

Typography tokens are more complex than color tokens, often involving multiple properties (size, weight, line-height, and letter-spacing).

### Letter Spacing as a Token
A unique feature of this collection is the precise documentation of letter-spacing (tracking). For instance, Framer uses extreme negative tracking (`-5.5px`) for display text [design-md/framer/DESIGN.md:63-63](), while Airtable uses positive tracking (`0.08px`) for body text [design-md/airtable/DESIGN.md:55-55](). These are mirrored in the CSS as `letter-spacing` properties [design-md/airtable/preview.html:13-13]().

### Spacing and Radius Scales
The system typically follows an 8px base grid for spacing tokens [design-md/airtable/DESIGN.md:71-71](). Radius tokens are categorized by component type:
*   **Buttons**: Often 8px [design-md/cal/preview.html:77-77]() or 12px [design-md/airtable/DESIGN.md:72-72]().
*   **Cards**: Larger radius, typically 16px to 24px [design-md/airtable/DESIGN.md:72-72]().
*   **Pills**: 9999px or 40px+ for rounded ends [design-md/framer/DESIGN.md:91-91]().

**Sources:** [design-md/airtable/DESIGN.md:47-58](), [design-md/framer/DESIGN.md:61-80](), [design-md/cal/preview.html:21-24]()

## AI Agent Consumption

Section 9 of every `DESIGN.md` file serves as the "Agent Prompt Guide" [design-md/airtable/DESIGN.md:85-90](). This section distills the complex token system into a concise set of instructions for LLMs.

**Figure 2: Agent Token Processing Logic**
```mermaid
graph LR
    subgraph "Agent Input"
        P["User Prompt: 'Build a login page using Airtable style'"]
    end

    subgraph "Token Resolution"
        A["Agent reads Section 9"]
        A -- "Primary Text" --> T1["#181d26"]
        A -- "CTA Color" --> T2["#1b61c9"]
        A -- "Border" --> T3["#e0e2e6"]
    end

    subgraph "Code Generation"
        T1 & T2 & T3 --> CSS["Generated CSS with variables"]
    end
```

By providing these tokens in a structured format, the agent can generate code that is visually identical to the reference system without needing to "guess" hex codes or spacing values.

**Sources:** [design-md/airtable/DESIGN.md:85-90](), [design-md/framer/DESIGN.md:100-105]()

---

# Page: Preview HTML Catalogs

# Preview HTML Catalogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airtable/preview-dark.html](design-md/airtable/preview-dark.html)
- [design-md/airtable/preview.html](design-md/airtable/preview.html)
- [design-md/cal/preview-dark.html](design-md/cal/preview-dark.html)
- [design-md/cal/preview.html](design-md/cal/preview.html)

</details>



The `preview.html` and `preview-dark.html` files serve as **living style guides** and visual validation tools for every design system in the repository. They provide a tangible implementation of the rules defined in `DESIGN.md`, allowing developers and AI agents to see how design tokens translate into functional UI components.

## Purpose and Scope

Each entry in the collection must include these two self-contained HTML files. Their primary roles are:
1.  **Visual Validation**: Ensuring that the CSS variables and stylings accurately reflect the brand's aesthetic (e.g., Airtable's specific blue [design-md/airtable/preview.html:11-11]() or Cal.com's "Cal Sans" typography [design-md/cal/preview.html:9-9]()).
2.  **Component Reference**: Providing a gallery of pre-styled components (Buttons, Cards, Forms) that can be copied or referenced by AI agents during code generation.
3.  **Token Demonstration**: Showing the interaction between CSS variables and UI elements, particularly how elevation and spacing scales are applied.

### Single-File Requirement
To ensure portability and ease of use for AI agents, every preview catalog must be a **self-contained single file**.
-   **CSS**: Must be embedded within `<style>` tags [design-md/airtable/preview.html:10-84]().
-   **Fonts**: Must be linked via external CDNs (typically Google Fonts) [design-md/cal/preview.html:7-9]().
-   **Assets**: Icons or complex graphics should be avoided or included as inline SVGs to maintain zero external dependencies.

---

## Catalog Structure and Mandatory Displays

A standard preview catalog is divided into sections that mirror the `DESIGN.md` structure.

### 1. Color Swatches
The catalog must display the full color palette, including Primary, Secondary, and Neutral tones. Each swatch includes the visual color, the variable name, and the hex code.
-   **Implementation**: Grid layouts (`display: grid`) are used to organize swatches [design-md/airtable/preview.html:35-41]().
-   **Data Flow**: Swatches pull colors directly from `:root` CSS variables [design-md/airtable/preview.html:11-11]().

### 2. Typography Scale
Displays the font stack, weight variants, and the type scale (H1 through Small text).
-   **Implementation**: Each sample includes metadata about the font-size and line-height used [design-md/airtable/preview.html:43-45]().

### 3. Component Variants
The catalog acts as a UI kit, showcasing:
-   **Buttons**: Primary, secondary, outline, and ghost variants, including hover and focus states [design-md/airtable/preview.html:27-28]().
-   **Cards**: Different elevation levels and border-radius applications [design-md/cal/preview.html:227-236]().
-   **Form Elements**: Inputs, textareas, and labels, demonstrating focus rings and error states [design-md/airtable/preview.html:56-63]().

### 4. System Scales
Technical sections that visualize the underlying system logic:
-   **Spacing Scale**: Visual blocks representing the pixel values for margins and padding [design-md/airtable/preview.html:65-68]().
-   **Radius & Elevation**: Boxes demonstrating different `border-radius` values and `box-shadow` depth levels [design-md/airtable/preview.html:70-78]().

**Sources:** [design-md/airtable/preview.html:1-100](), [design-md/cal/preview.html:1-240]().

---

## Technical Implementation

The catalogs utilize a "Token-First" architecture where all styling is derived from a central `:root` block.

### CSS Variable Architecture
The `:root` element defines the design tokens. These are then consumed by utility classes and component selectors.

| Token Category | Example Variable (Airtable) | Usage |
| :--- | :--- | :--- |
| **Colors** | `--blue: #1b61c9` | `.btn-blue { background: var(--blue); }` |
| **Typography** | `--font: 'Inter', ...` | `body { font-family: var(--font); }` |
| **Borders** | `--border: #e0e2e6` | `.card { border: 1px solid var(--border); }` |

**Sources:** [design-md/airtable/preview.html:11-13](), [design-md/airtable/preview.html:27-27](), [design-md/airtable/preview.html:52-52]().

### Dark Mode Logic
Unlike standard websites that might use a toggle script, this repository provides a dedicated `preview-dark.html`. This ensures that AI agents can see the specific color shifts required for dark mode (e.g., shifting from a white background to `--dk-bg: #0a0a0a` in Cal.com [design-md/cal/preview-dark.html:22-22]()).

#### Visual Relationship Diagram: Token to UI
This diagram illustrates how tokens defined in the HTML header flow into the rendered UI components.

```mermaid
graph TD
    subgraph "Header: CSS Variable Space"
        ROOT[":root Variables"]
        COLOR_VAR["--blue: #1b61c9"]
        RADIUS_VAR["--radius: 12px"]
        FONT_VAR["--font: 'Inter'"]
        ROOT --> COLOR_VAR
        ROOT --> RADIUS_VAR
        ROOT --> FONT_VAR
    end

    subgraph "Body: Component Space"
        BTN_CLASS[".btn-blue Class"]
        CARD_CLASS[".card Class"]
        HERO_CLASS[".hero h1 Class"]
        
        COLOR_VAR -.-> BTN_CLASS
        RADIUS_VAR -.-> BTN_CLASS
        RADIUS_VAR -.-> CARD_CLASS
        FONT_VAR -.-> HERO_CLASS
    end

    subgraph "Rendered UI Space"
        BTN_RENDER["Primary Button"]
        CARD_RENDER["Surface Card"]
        HERO_RENDER["Hero Heading"]
        
        BTN_CLASS --> BTN_RENDER
        CARD_CLASS --> CARD_RENDER
        HERO_CLASS --> HERO_RENDER
    end
```
**Sources:** [design-md/airtable/preview.html:11-30](), [design-md/airtable/preview.html:52-52](), [design-md/airtable/preview.html:90-91]().

---

## Visual Validation Workflow

The catalogs serve as a bridge between the abstract rules in `DESIGN.md` and the final code.

### The Validation Loop
1.  **Instruction**: The AI agent reads `DESIGN.md`.
2.  **Implementation**: The agent generates `preview.html` based on the design tokens.
3.  **Validation**: A human or automated tool reviews the `preview.html`. If the "Shadow-as-border" technique for Vercel is missing, the agent is corrected using the catalog as the "Gold Standard."

#### Component Structure Diagram
This diagram shows the relationship between the HTML elements and the CSS classes used to create the catalog sections.

```mermaid
graph LR
    subgraph "HTML Structure (preview.html)"
        NAV["nav.nav"]
        HERO["section.hero"]
        COLORS["section#colors"]
        TYPE["section#typography"]
        CARDS["section#cards"]
    end

    subgraph "CSS Definitions (style tag)"
        NAV_CSS[".nav { position: sticky; ... }"]
        COLOR_GRID[".color-grid { display: grid; ... }"]
        SWATCH[".color-swatch { border-radius: 12px; }"]
        CARD_CSS[".card { padding: 20px; ... }"]
    end

    NAV --> NAV_CSS
    COLORS --> COLOR_GRID
    COLOR_GRID --> SWATCH
    CARDS --> CARD_CSS
```
**Sources:** [design-md/airtable/preview.html:15-15](), [design-md/airtable/preview.html:35-36](), [design-md/airtable/preview.html:52-52](), [design-md/airtable/preview.html:88-95]().

### Key Functions and Classes
-   `.nav`: Standard sticky navigation bar [design-md/airtable/preview.html:15-15]().
-   `.color-swatch-block`: A `div` used to display a solid color from the palette [design-md/airtable/preview.html:37-37]().
-   `.type-sample`: A container for typography testing that includes label metadata [design-md/airtable/preview.html:43-45]().
-   `.elevation-card`: Specialized card components used to demonstrate shadow depth [design-md/airtable/preview.html:76-76]().

**Sources:** [design-md/airtable/preview.html:1-100](), [design-md/cal/preview.html:1-100](), [design-md/cal/preview-dark.html:1-100]().

---

# Page: Design System Collection

# Design System Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Awesome Design MD collection contains 54 design systems extracted from industry-leading websites, specifically curated for use by AI coding agents. These systems are documented using the `DESIGN.md` format, which provides a plain-text representation of a brand's visual identity that LLMs can ingest to generate pixel-perfect UI [README.md:34-46]().

The collection is organized into six primary categories, ranging from high-density developer tools to cinematic AI platforms and established enterprise brands. Each entry includes a `DESIGN.md` file for agent consumption, alongside `preview.html` and `preview-dark.html` files that serve as visual catalogs for human verification [README.md:65-72]().

### Collection Architecture

The following diagram illustrates how the natural language design definitions in `DESIGN.md` map to the technical implementation seen in the preview catalogs and eventually in generated code.

**Design-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (DESIGN.md)"
        A["Visual Theme & Atmosphere"]
        B["Color Palette & Roles"]
        C["Typography Rules"]
        D["Component Stylings"]
    end

    subgraph "Code Entity Space (Preview & Implementation)"
        E["--theme-background"]
        F["--theme-primary"]
        G["font-family: 'Geist'"]
        H[".btn-primary"]
        I[".card-elevation-2"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    D --> I
```
Sources: [README.md:53-63](), [README.md:67-71]()

---

## AI & Machine Learning
This category features 12 design systems from leading AI research labs and infrastructure providers. These systems often prioritize "cinematic" or "editorial" aesthetics to differentiate themselves in the emerging AI space.
*   **Aesthetics**: Ranges from the warm, parchment-like editorial feel of **Claude** to the void-black, emerald-accented terminal aesthetic of **VoltAgent**.
*   **Key Systems**: Mistral AI (European minimalism), ElevenLabs (audio-centric dark), and xAI (stark monochrome).

For details, see [AI & Machine Learning](#3.1).
Sources: [README.md:81-94]()

## Developer Tools & Platforms
The largest category in the collection (14 entries), focusing on tools built for engineers. These systems are characterized by "dark-mode-native" interfaces, high information density, and a heavy emphasis on monospace typography and code-centric layouts.
*   **Aesthetics**: High-precision minimalism (Vercel, Linear), playful developer branding (PostHog, Lovable), and keyboard-first premium dark UI (Superhuman, Raycast).
*   **Key Systems**: Cursor, Supabase, and Warp.

For details, see [Developer Tools & Platforms](#3.2).
Sources: [README.md:96-111]()

## Infrastructure & Cloud
These 6 systems represent enterprise-grade cloud platforms. They often utilize sophisticated token-driven architectures to maintain consistency across complex documentation and dashboard environments.
*   **Aesthetics**: Technical yellow accents (ClickHouse), purple gradients with weight-300 elegance (Stripe), and multi-product color systems (HashiCorp).
*   **Key Systems**: MongoDB, Sanity, and Composio.

For details, see [Infrastructure & Cloud](#3.3).
Sources: [README.md:113-120]()

## Design & Productivity
This group of 10 systems covers tools used for creation and collaboration. The aesthetics vary significantly, from "infinite canvas" concepts to structured monochromatic restraint.
*   **Aesthetics**: Warm minimalism with serif accents (Notion), sophisticated simplicity (Airtable), and cinematic void canvases (Framer).
*   **Key Systems**: Figma, Miro, Cal.com, and Intercom.

For details, see [Design & Productivity](#3.4).
Sources: [README.md:122-132]()

## Fintech & Crypto
A collection of 4 systems that balance the need for "institutional trust" with modern digital-first aesthetics. These systems often use specific color psychology (blues and greens) to signal security and growth.
*   **Aesthetics**: Clean institutional blue (Coinbase), data-dense purple dark mode (Kraken), and bright, friendly clarity (Wise).
*   **Key Systems**: Revolut.

For details, see [Fintech & Crypto](#3.5).
Sources: [README.md:134-138]()

## Enterprise & Consumer
These 8 systems come from established global brands. They are notable for their use of proprietary typography and extreme restraint in layout, often letting high-quality photography or product imagery drive the visual experience.
*   **Aesthetics**: Warm coral photography-driven (Airbnb), cinematic binary light/dark (Apple), and German precision (BMW).
*   **Key Systems**: IBM (Carbon), NVIDIA, SpaceX, and Uber.

For details, see [Enterprise & Consumer](#3.6).
Sources: [README.md:140-148]()

---

### System Categorization Overview

The following diagram maps specific design systems to their primary categories and the core technical components (like fonts and primary accents) defined within their respective `DESIGN.md` files.

**System Category and Token Mapping**
```mermaid
graph LR
    subgraph "Categories"
        AI["AI & ML"]
        DEV["Dev Tools"]
        INF["Infrastructure"]
    end

    subgraph "Design Systems"
        CL["Claude"]
        VC["Vercel"]
        ST["Stripe"]
    end

    subgraph "Technical Tokens"
        T1["font-family: 'Anthropic Serif'"]
        T2["font-family: 'Geist'"]
        T3["--theme-primary: #635bff"]
    end

    AI --- CL
    DEV --- VC
    INF --- ST

    CL --- T1
    VC --- T2
    ST --- T3
```
Sources: [README.md:83](), [README.md:109](), [README.md:119]()

---

# Page: AI & Machine Learning

# AI & Machine Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/claude/README.md](design-md/claude/README.md)
- [design-md/cohere/README.md](design-md/cohere/README.md)
- [design-md/elevenlabs/DESIGN.md](design-md/elevenlabs/DESIGN.md)
- [design-md/elevenlabs/README.md](design-md/elevenlabs/README.md)
- [design-md/elevenlabs/preview-dark.html](design-md/elevenlabs/preview-dark.html)
- [design-md/elevenlabs/preview.html](design-md/elevenlabs/preview.html)

</details>



This section covers the design systems of 12 leading AI and Machine Learning platforms. These systems represent a shift from traditional "SaaS Blue" aesthetics toward more evocative, atmospheric, and technically-inflected visual languages. They range from the warm, editorial parchment of Claude to the stark, terminal-inspired monochrome of Ollama and xAI.

## Overview of AI Design Systems

The AI/ML category is characterized by several distinct aesthetic patterns:
- **Warm Editorial:** Using serif fonts and parchment-like neutrals to humanize complex technology (Claude, Mistral AI).
- **Cinematic Dark:** High-contrast dark modes with vibrant accents or glows to suggest power and depth (RunwayML, ElevenLabs, VoltAgent).
- **Technical Blueprint:** Monospace fonts and grid-based layouts that emphasize developer utility and precision (Together AI, Ollama).
- **Vibrant Gradients:** Using complex color transitions to represent data flow and model "intelligence" (Cohere).

### Platform Comparison Table

| Platform | Primary Aesthetic | Signature Element | Primary Colors |
| :--- | :--- | :--- | :--- |
| **Claude** | Warm Editorial | Anthropic Serif | Parchment, Terracotta |
| **ElevenLabs** | Cinematic Light/Dark | Whisper-thin typography | Warm Stone, Pure White/Black |
| **Cohere** | Vibrant Technical | Complex Gradients | Coral, Teal, Deep Indigo |
| **Mistral AI** | European Warmth | Golden Amber accents | Warm Gray, Amber |
| **Ollama** | Terminal Minimal | Monospace-first | Monochrome Black/White |
| **VoltAgent** | Void-Black | Emerald Green accents | Deep Black, Emerald |

**Sources:** [design-md/elevenlabs/DESIGN.md:5-20](), [design-md/elevenlabs/preview.html:11-21]()

---

## Technical Implementation: ElevenLabs Case Study

The ElevenLabs design system serves as a prime example of the "Cinematic" approach in the AI space. It relies on extremely subtle shadow stacks and light-weight typography to create a sense of ethereal precision.

### Data Flow & Design Tokens
The system translates high-level design principles from `DESIGN.md` into actionable CSS variables within the `preview.html` and `preview-dark.html` files.

#### Visualizing the Token Pipeline
The following diagram illustrates how natural language design definitions in `DESIGN.md` map to technical CSS entities.

**Diagram: Design-to-Code Mapping (ElevenLabs)**
```mermaid
graph TD
    subgraph "Natural Language Space (DESIGN.md)"
        A["'Whisper-thin' Headings"] 
        B["'Warm Stone' Signature"]
        C["'Multi-layered' Shadows"]
    end

    subgraph "Code Entity Space (preview.html)"
        A1["h1 { font-weight: 300; }"]
        B1["--warm-stone: rgba(245,242,239,0.8);"]
        C1["--shadow-card: rgba(0,0,0,0.06) 0px 0px 0px 1px..."]
    end

    A --> A1
    B --> B1
    C --> C1
```
**Sources:** [design-md/elevenlabs/DESIGN.md:7-9](), [design-md/elevenlabs/preview.html:11-21](), [design-md/elevenlabs/preview.html:33-33]()

### Component Architecture
Components in these systems are often "pill-shaped" or use high border-radii to suggest a modern, approachable interface.

**Diagram: Component Structure & Styling**
```mermaid
graph LR
    subgraph "Component: .btn-warm"
        direction TB
        L1["background: var(--warm-stone)"]
        L2["border-radius: 30px"]
        L3["box-shadow: var(--shadow-warm)"]
        L4["font-family: var(--font-sans)"]
    end

    subgraph "Global Variables (:root)"
        V1["--warm-stone"]
        V2["--shadow-warm"]
        V3["--font-sans"]
    end

    V1 --> L1
    V2 --> L3
    V3 --> L4
```
**Sources:** [design-md/elevenlabs/DESIGN.md:102-108](), [design-md/elevenlabs/preview.html:37-37]()

---

## Aesthetic Patterns Across Brands

### 1. Typography as Brand Identity
Unlike traditional software that uses system fonts, AI brands frequently utilize proprietary or distinctive display faces:
- **Claude:** Uses `Anthropic Serif` for a humanistic, scholarly feel.
- **ElevenLabs:** Employs `Waldenburg` at weight 300 for "ethereal" headings [design-md/elevenlabs/DESIGN.md:7-7]().
- **Ollama:** Relies on `Monospace` to emphasize its CLI-first nature.

### 2. The Shadow-as-Border Technique
Many AI platforms avoid heavy borders, instead using complex shadow stacks to define boundaries. ElevenLabs uses an "Inset Border" (`rgba(0,0,0,0.075) 0px 0px 0px 0.5px inset`) to create crisp edges without visual clutter [design-md/elevenlabs/DESIGN.md:41-41]().

### 3. Color Roles and Semantics
Platforms in this category often use a "Signature Neutral" rather than pure gray.
- **ElevenLabs:** Uses `Warm Stone` (`#f5f2ef`) for primary actions [design-md/elevenlabs/DESIGN.md:26-26]().
- **Mistral AI:** Utilizes `Golden Amber` to signify "European warmth."
- **VoltAgent:** Uses `Emerald` against a `Void-Black` background to create a high-energy developer environment.

### 4. Interactive Elements
Buttons in these systems typically fall into three categories:
1.  **The Pill:** Full radius (`9999px`) for primary CTAs [design-md/elevenlabs/DESIGN.md:92-92]().
2.  **The Soft Square:** `12px` to `20px` radius for cards and inputs [design-md/elevenlabs/preview.html:64-64]().
3.  **The Ghost:** Transparent backgrounds with `border-subtle` or `shadow-as-border` [design-md/elevenlabs/DESIGN.md:118-118]().

| Variable | Value (Light) | Value (Dark) | Usage |
| :--- | :--- | :--- | :--- |
| `--white` | `#ffffff` | `#0a0a0a` | Primary Surface |
| `--black` | `#000000` | `#f0f0f0` | Primary Text |
| `--border` | `#e5e5e5` | `#2a2a2a` | UI Dividers |
| `--shadow-warm` | `rgba(78,50,23,0.04)` | `rgba(78,50,23,0.04)` | Signature Depth |

**Sources:** [design-md/elevenlabs/preview.html:11-21](), [design-md/elevenlabs/preview-dark.html:11-21](), [design-md/elevenlabs/DESIGN.md:21-49]()

---

## Design System Files
Each AI design system in the collection includes three core files:
- `DESIGN.md`: The technical specification and prompt guide.
- `preview.html`: A self-contained style guide for light mode.
- `preview-dark.html`: A self-contained style guide for dark mode.

**Sources:** [design-md/elevenlabs/README.md:7-11](), [design-md/claude/README.md:7-11](), [design-md/cohere/README.md:7-11]()

---

# Page: Developer Tools & Platforms

# Developer Tools & Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/cursor/README.md](design-md/cursor/README.md)
- [design-md/expo/README.md](design-md/expo/README.md)
- [design-md/posthog/DESIGN.md](design-md/posthog/DESIGN.md)
- [design-md/posthog/README.md](design-md/posthog/README.md)
- [design-md/raycast/DESIGN.md](design-md/raycast/DESIGN.md)
- [design-md/raycast/README.md](design-md/raycast/README.md)
- [design-md/raycast/preview-dark.html](design-md/raycast/preview-dark.html)
- [design-md/raycast/preview.html](design-md/raycast/preview.html)
- [design-md/superhuman/DESIGN.md](design-md/superhuman/DESIGN.md)
- [design-md/superhuman/README.md](design-md/superhuman/README.md)
- [design-md/superhuman/preview-dark.html](design-md/superhuman/preview-dark.html)
- [design-md/superhuman/preview.html](design-md/superhuman/preview.html)
- [design-md/warp/DESIGN.md](design-md/warp/DESIGN.md)
- [design-md/warp/README.md](design-md/warp/README.md)

</details>



This section covers 14 design systems specifically tailored for developer-centric tools and platforms. These systems are characterized by a strong "dark-mode-native" aesthetic, technical typography (often pairing geometric sans-serifs with high-quality monospaced fonts), and precision-engineered UI components that prioritize flow and performance.

The collection includes: **Cursor**, **Expo**, **Linear**, **Lovable**, **Mintlify**, **PostHog**, **Raycast**, **Resend**, **Sentry**, **Supabase**, **Superhuman**, **Vercel**, **Warp**, and **Zapier**.

## 1. Aesthetic Archetypes

Developer tool aesthetics in this collection generally fall into three categories:
1.  **The Obsidian Void:** High-contrast dark interfaces with precision borders and "glass" surfaces (e.g., Raycast, Vercel, Linear).
2.  **The Warm Technical:** Earthy, low-contrast dark modes or parchment-based light modes that reduce eye strain (e.g., PostHog, Warp).
3.  **The High-Performance Utility:** Systems that mimic native IDEs or terminal environments, focusing on density and keyboard-driven interaction (e.g., Warp, Cursor).

### System Component Mapping
The following diagram bridges the conceptual brand names with the technical entities and tokens defined in their respective `DESIGN.md` files.

**Title: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PH["PostHog (Irreverent/Warm)"]
        RC["Raycast (Precision/macOS)"]
        SH["Superhuman (Luxury/Compressed)"]
        WP["Warp (Campfire/Earthy)"]
    end

    subgraph "Code Entity Space (DESIGN.md)"
        PH_T["'Olive Ink' (#4d4f46)<br/>'Warm Parchment' (#fdfdf8)"]
        RC_T["'Near-Black Blue' (#07080a)<br/>'Raycast Red' (#FF6363)"]
        SH_T["'Mysteria Purple' (#1b1938)<br/>'Super Sans VF'"]
        WP_T["'Warm Parchment' (#faf9f6)<br/>'Matter Regular'"]
        
        PH_C["'.dark-near-black-button'<br/>'IBM Plex Sans Variable'"]
        RC_C["'.btn-primary-pill'<br/>'GeistMono'"]
        SH_C["'.warm-cream-button'<br/>'Super Sans VF'"]
        WP_C["'.dark-pill-button'<br/>'Matter Mono'"]
    end

    PH --> PH_T
    PH --> PH_C
    RC --> RC_T
    RC --> RC_C
    SH --> SH_T
    SH --> SH_C
    WP --> WP_T
    WP --> WP_C
```
**Sources:** [design-md/posthog/DESIGN.md:21-46](), [design-md/raycast/DESIGN.md:20-51](), [design-md/superhuman/DESIGN.md:20-42](), [design-md/warp/DESIGN.md:20-43]()

---

## 2. Key System Deep Dives

### 2.1 PostHog: The Anti-Corporate Wiki
PostHog rejects the standard "SaaS Blue" in favor of a "Warm Parchment" background and "Olive Ink" typography [design-md/posthog/DESIGN.md:5-7](). It utilizes `IBM Plex Sans Variable` to maintain technical credibility while appearing approachable [design-md/posthog/DESIGN.md:13-14]().

*   **Primary Background:** `#fdfdf8` (Warm Parchment) [design-md/posthog/DESIGN.md:34]()
*   **Interaction Signal:** `PostHog Orange` (`#F54E00`) appears only on hover [design-md/posthog/DESIGN.md:14]()
*   **Architecture:** Built on Tailwind CSS, Radix UI, and shadcn/ui [design-md/posthog/DESIGN.md:19]()

### 2.2 Raycast: The Obsidian Instrument
Raycast mimics macOS native window chrome, using a blue-tinted near-black background (`#07080a`) and multi-layer inset shadows to simulate physical depth [design-md/raycast/DESIGN.md:5-7]().

*   **Typography:** Inter with positive letter-spacing (+0.2px) to ensure readability on dark surfaces [design-md/raycast/DESIGN.md:15]().
*   **Key Token:** `Raycast Red` (`#FF6363`) used sparingly for brand punctuation [design-md/raycast/DESIGN.md:25]().

### 2.3 Superhuman: Understated Luxury
Superhuman employs a "Mysteria Purple" (`#1b1938`) hero gradient that transitions into a stark white content body [design-md/superhuman/DESIGN.md:5-9](). It is notable for using non-standard font weights (460, 540) in its custom `Super Sans VF` [design-md/superhuman/DESIGN.md:13]().

*   **Headlines:** Compressed with `0.96` line-height [design-md/superhuman/DESIGN.md:14]().
*   **CTA Strategy:** Uses `Warm Cream` (`#e9e5dd`) instead of high-saturation colors [design-md/superhuman/DESIGN.md:15]().

### 2.4 Warp: Earthy Flow
Warp uses a "Deep Void" background that leans warm (charred wood) rather than blue [design-md/warp/DESIGN.md:5-6](). It pairs this with the `Matter` font family, avoiding bold weights (700+) entirely to maintain a "calm" typographic texture [design-md/warp/DESIGN.md:88-91]().

---

## 3. Implementation and Data Flow

The developer tool design systems are implemented as self-contained catalogs in `preview.html` and `preview-dark.html` files. These files consume the tokens defined in `DESIGN.md` via CSS Custom Properties.

**Title: Token to Component Data Flow**
```mermaid
graph LR
    subgraph "Token Definition (DESIGN.md)"
        T1["'Color: Deep Void'"]
        T2["'Font: Matter'"]
        T3["'Radius: Pill'"]
    end

    subgraph "CSS Variable Mapping (preview.html)"
        V1["'--bg: #07080a'"]
        V2["'--font-family: Matter'"]
        V3["'--radius-lg: 86px'"]
    end

    subgraph "Component Classes"
        C1["'.nav-cta'"]
        C2["'.btn-primary'"]
        C3["'.card-surface'"]
    end

    T1 --> V1
    T2 --> V2
    T3 --> V3
    V1 --> C3
    V2 --> C1
    V3 --> C2
```
**Sources:** [design-md/raycast/preview-dark.html:11-39](), [design-md/superhuman/preview.html:8-19](), [design-md/warp/DESIGN.md:95-99]()

### Technical Comparison Table

| Feature | PostHog | Raycast | Superhuman | Warp |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Font** | IBM Plex Sans Var | Inter | Super Sans VF | Matter Regular |
| **Base Weight** | 400 | 500 | 460 | 400 |
| **Primary BG** | `#fdfdf8` | `#07080a` | `#ffffff` | Near-black (warm) |
| **Accent Color** | `#F54E00` | `#FF6363` | `#cbb7fb` | Monochromatic |
| **Corner Radius** | Component-based | 6px / 86px | 8px / 16px | 50px (Pill) |

**Sources:** [design-md/posthog/DESIGN.md:60-85](), [design-md/raycast/DESIGN.md:72-90](), [design-md/superhuman/DESIGN.md:59-81](), [design-md/warp/DESIGN.md:63-86]()

## 4. Design Tokens and Variables

Across these 14 systems, specific CSS variables are frequently used to manage the "Developer Aesthetic." For instance, Raycast defines complex shadow rings and floating elevations to achieve its macOS-like depth.

### Example Token Implementation: Raycast
In `design-md/raycast/preview-dark.html`, tokens are mapped to functional roles:
*   `--bg`: `#040506` [design-md/raycast/preview-dark.html:12]()
*   `--shadow-ring`: `rgb(22, 23, 25) 0px 0px 0px 1px, rgb(4, 5, 6) 0px 0px 0px 1px inset` [design-md/raycast/preview-dark.html:34]()
*   `--shadow-float`: A 4-layer shadow including two insets for glass-like highlights [design-md/raycast/preview-dark.html:36]()

### Example Token Implementation: Superhuman
In `design-md/superhuman/preview-dark.html`, typography tokens prioritize the custom variable font:
*   `--font-family`: `system-ui, -apple-system, ...` [design-md/superhuman/preview-dark.html:18]()
*   `--dark-text-primary`: `rgba(255,255,255,0.92)` [design-md/superhuman/preview-dark.html:25]()

**Sources:** [design-md/raycast/preview-dark.html:11-39](), [design-md/superhuman/preview-dark.html:8-28]()

---

# Page: Infrastructure & Cloud

# Infrastructure & Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/clickhouse/README.md](design-md/clickhouse/README.md)
- [design-md/composio/README.md](design-md/composio/README.md)
- [design-md/mongodb/DESIGN.md](design-md/mongodb/DESIGN.md)
- [design-md/mongodb/README.md](design-md/mongodb/README.md)
- [design-md/mongodb/preview-dark.html](design-md/mongodb/preview-dark.html)
- [design-md/mongodb/preview.html](design-md/mongodb/preview.html)

</details>



This section covers the design systems of six major infrastructure and cloud platforms. These systems are characterized by their enterprise-grade reliability, technical precision, and complex token architectures. They often feature "dual-mode" designs that transition between dark technical environments (consoles, heroes) and light documentation or marketing environments.

## System Architectures

The infrastructure category utilizes high-contrast palettes and rigorous typographic hierarchies to manage dense technical information. Key examples include MongoDB's "Forest" aesthetic and ClickHouse's technical yellow accents.

### Visual Identity Mapping
The following diagram bridges the natural language descriptions of these systems to the specific CSS variables and font families defined in their respective `preview.html` and `DESIGN.md` files.

**Infrastructure Design Entity Map**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MongoDB Forest"]
        B["Stripe Elegance"]
        C["ClickHouse Technical"]
    end

    subgraph "Code Entity Space"
        A --> A1["--forest: #001e2b"]
        A --> A2["font-family: 'DM Serif Display'"]
        A --> A3[".btn-green { background: --dark-green }"]
        
        B --> B1["--theme_accent: #635bff"]
        B --> B2["font-weight: 300"]
        
        C --> C1["--ch-yellow: #ffcc00"]
        C --> C2[".terminal-block"]
    end
```
Sources: [design-md/mongodb/DESIGN.md:1-20](), [design-md/mongodb/preview.html:11-19](), [design-md/clickhouse/README.md:1-10]()

## MongoDB: The "Deep Forest" System

MongoDB implements a distinctive "Forest-Dark" aesthetic rather than a standard "Space-Dark" theme. It relies on a deep teal-black base (`#001e2b`) contrasted with a neon bioluminescent green (`#00ed64`).

### Color Architecture
The system uses a dual-mode approach where hero sections utilize dark teal backgrounds, while content sections transition to white with teal-gray borders.

| Role | Token Name | Hex Value | Application |
| :--- | :--- | :--- | :--- |
| Background | `Forest Black` | `#001e2b` | Primary dark surface |
| Accent | `MongoDB Green`| `#00ed64` | Highlights, underlines, gradients |
| Functional | `Dark Green` | `#00684a` | Button borders, links on light |
| Interaction | `Action Blue` | `#006cfa` | Secondary interactive elements |
| Border | `Silver Teal` | `#b8c4c2` | Dividers on light surfaces |

Sources: [design-md/mongodb/DESIGN.md:22-42](), [design-md/mongodb/preview.html:11-15]()

### Typography Hierarchy
MongoDB employs an ambitious three-font system to balance editorial authority with engineering precision.

```mermaid
graph LR
    subgraph "Font Roles"
        R1["Editorial Authority"]
        R2["UI Workhorse"]
        R3["Technical Labeling"]
    end

    subgraph "Code Implementation"
        R1 --> F1["MongoDB Value Serif"]
        R2 --> F2["Euclid Circular A"]
        R3 --> F3["Source Code Pro"]
    end

    F1 --- S1["96px / Weight 400"]
    F2 --- S2["16px / Weight 300"]
    F3 --- S3["14px / 1-3px tracking"]
```
Sources: [design-md/mongodb/DESIGN.md:51-82](), [design-md/mongodb/preview-dark.html:16-18]()

## Component Implementations

Infrastructure systems prioritize state-driven components that handle complex user interactions.

### MongoDB Button Logic
Buttons in the MongoDB system are primarily pill-shaped (`100px` radius) and utilize specific scaling transforms for interaction feedback.

*   **Primary Green (Dark Surface):** Uses `--dark-green` (`#00684a`) background with black text. Features a hover scale of `1.1` and an active scale of `0.85`. [design-md/mongodb/DESIGN.md:88-95]()
*   **Dark Teal Button:** Background `#1c2d38` with border `#3d4f58`. On hover, it transitions to background `#1eaedb` (Teal Active) and performs a `translateX(5px)`. [design-md/mongodb/DESIGN.md:97-103]()

### Elevation and Shadows
Shadows in this category are often "tinted" to match the brand's primary dark color, ensuring they don't look muddy on dark backgrounds.

*   **Forest Shadow:** `rgba(0, 30, 43, 0.12) 0px 26px 44px`. The inclusion of the teal base (`0, 30, 43`) in the RGBA value maintains the "forest" atmosphere. [design-md/mongodb/DESIGN.md:45](), [design-md/mongodb/preview.html:15]()

## Infrastructure Category Overview

| System | Key Aesthetic | Primary Tokens |
| :--- | :--- | :--- |
| **ClickHouse** | Technical Yellow | Yellow accents, terminal-style blocks |
| **Composio** | Dark/Colorful | Dark surfaces with vibrant functional icons |
| **HashiCorp** | Multi-product | Dual-mode, specific colors for Terraform, Vault, etc. |
| **MongoDB** | Deep Forest | `#001e2b` background, Neon Green accents |
| **Sanity** | Editorial Red | Red accents, high-contrast typography |
| **Stripe** | Elegant Purple | Purple gradients, `weight-300` typography |

Sources: [design-md/mongodb/README.md:1-20](), [design-md/clickhouse/README.md:1-10](), [design-md/composio/README.md:1-10]()

## Data Flow: Token to Preview

The design systems in this category are delivered as a combination of a `DESIGN.md` specification and interactive HTML catalogs.

```mermaid
sequenceDiagram
    participant D as DESIGN.md
    participant H as preview.html
    participant A as AI Agent (Claude/Cursor)

    D->>H: Defines --vars (e.g. --forest, --green)
    H->>H: Renders Component Catalog
    A->>D: Reads Visual Rules & Tokens
    A->>H: References CSS Variable Implementation
    Note over A: Generates UI matching Infrastructure Spec
```
Sources: [design-md/mongodb/README.md:13-17](), [design-md/mongodb/preview.html:11-21]()

---

# Page: Design & Productivity

# Design & Productivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/cal/DESIGN.md](design-md/cal/DESIGN.md)
- [design-md/clay/DESIGN.md](design-md/clay/DESIGN.md)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)
- [design-md/intercom/DESIGN.md](design-md/intercom/DESIGN.md)
- [design-md/miro/DESIGN.md](design-md/miro/DESIGN.md)
- [design-md/pinterest/DESIGN.md](design-md/pinterest/DESIGN.md)
- [design-md/posthog/DESIGN.md](design-md/posthog/DESIGN.md)
- [design-md/webflow/DESIGN.md](design-md/webflow/DESIGN.md)

</details>



This section covers the design systems of 10 leading design and productivity platforms. These systems are characterized by a diverse range of aesthetic approaches, from the "sophisticated simplicity" of Airtable to the "cinematic dark" of Framer and the "warm minimalism" of Notion. These systems prioritize high-performance typography, sophisticated elevation models (often using multi-layer shadows instead of borders), and distinct brand accents that signal creative or organizational utility.

## 1. System Overview & Aesthetics

The Design & Productivity category showcases a broad spectrum of visual identities, ranging from stark monochrome to vibrant, pastel-accented palettes.

| System | Primary Aesthetic | Key Typography | Signature Element |
|:---|:---|:---|:---|
| **Airtable** | Sophisticated Simplicity | Haas (Display + Text) | Blue-tinted multi-layer shadows |
| **Cal.com** | Monochromatic Restraint | Cal Sans + Inter | Shadow-first depth (11 definitions) |
| **Clay** | Organic & Playful | Roobert (5 Stylistic Sets) | `rotateZ(-8deg)` hover animations |
| **Figma** | Variable Precision | figmaSans (Variable) | Black-white gallery with 2px borders |
| **Framer** | Cinematic Dark | GT Walsheim (Tight) | Absolute void black (`#000000`) canvas |
| **Intercom** | Friendly & Editorial | Saans (Custom) | Fin Orange (`#ff5600`) AI accent |
| **Miro** | Infinite Collaboration | Roobert PRO | Pastel accent palette (Light/Dark pairs) |
| **Notion** | Warm Minimalism | Lyon-Text (Serif) | Warm parchment (`#fffefc`) surfaces |
| **Pinterest** | Visual Inspiration | Pin Sans (Proprietary) | Red accent (`#e60023`) & masonry layout |
| **Webflow** | Marketing Precision | WF Visual Sans | 5-layer cascading shadow system |

Sources: [design-md/airtable/DESIGN.md:3-15](), [design-md/cal/DESIGN.md:3-20](), [design-md/clay/DESIGN.md:3-20](), [design-md/framer/DESIGN.md:3-19](), [design-md/intercom/DESIGN.md:3-20](), [design-md/miro/DESIGN.md:3-18](), [design-md/webflow/DESIGN.md:3-16]().

## 2. Technical Implementation: Natural Language to Code

The following diagram bridges the high-level design concepts found in the documentation with the specific CSS variables and technical tokens used in the implementation.

### Mapping Design Concepts to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["Sophisticated Simplicity"]
        A2["Monochromatic Restraint"]
        A3["Cinematic Dark"]
        A4["Friendly AI"]
    end

    subgraph "Code Entity Space (CSS Tokens)"
        B1["--theme_button-text-spotlight"]
        B2["--wsc-color-black-80"]
        B3["--_swatches---color--matcha-600"]
        B4["--_color---primary--webflow-blue"]
        B5["--comp-badge-color-background-wash-light"]
    end

    A1 -->|"Airtable"| B1
    A2 -->|"Intercom"| B2
    A3 -->|"Framer"| B3
    A4 -->|"Webflow"| B4
    A4 -->|"Pinterest"| B5
```
Sources: [design-md/airtable/DESIGN.md:22-27](), [design-md/intercom/DESIGN.md:40-43](), [design-md/clay/DESIGN.md:31-33](), [design-md/webflow/DESIGN.md:21-23](), [design-md/pinterest/DESIGN.md:46-48]().

## 3. Visual Identity & Color Roles

This category utilizes semantic token naming conventions to manage complex palettes, particularly in tools like Clay and Miro that use color to categorize features.

### Color Palette Architecture
| System | Background | Primary Text | Brand Accent |
|:---|:---|:---|:---|
| **Airtable** | `#ffffff` | `#181d26` (Deep Navy) | `#1b61c9` (Airtable Blue) |
| **Cal.com** | `#ffffff` | `#242424` (Charcoal) | Monochrome (Grayscale) |
| **Clay** | `#faf9f7` (Cream) | `#000000` (Black) | Swatch Palette (Matcha, Ube, etc.) |
| **Framer** | `#000000` (Void) | `#ffffff` (White) | `#0099ff` (Framer Blue) |
| **Intercom** | `#faf9f6` (Cream) | `#111111` (Off Black) | `#ff5600` (Fin Orange) |
| **Miro** | `#ffffff` | `#1c1c1e` | `#5b76fe` (Blue 450) |
| **Webflow** | `#ffffff` | `#080808` | `#146ef5` (Webflow Blue) |

Sources: [design-md/airtable/DESIGN.md:18-21](), [design-md/cal/DESIGN.md:23-26](), [design-md/clay/DESIGN.md:23-27](), [design-md/framer/DESIGN.md:22-26](), [design-md/intercom/DESIGN.md:23-28](), [design-md/miro/DESIGN.md:21-25](), [design-md/webflow/DESIGN.md:19-24]().

## 4. Typography & Layout Systems

Typography in this category is highly specialized, often using custom-engineered fonts with extreme tracking (letter-spacing) and specific OpenType features.

### Typographic Strategies
*   **Airtable**: Uses the Haas family with positive letter-spacing (0.08px–0.28px) to achieve a "Swiss-precision" feel [design-md/airtable/DESIGN.md:10-11]().
*   **Cal.com**: Employs `Cal Sans` for headings with extremely tight spacing, switching to `Inter` for body text [design-md/cal/DESIGN.md:7-8]().
*   **Framer**: Utilizes `GT Walsheim` with aggressive negative tracking (up to -5.5px) for high-impact headlines [design-md/framer/DESIGN.md:7-8]().
*   **Intercom**: Features `Saans` with a consistent 1.00 line-height across all heading sizes [design-md/intercom/DESIGN.md:7-8]().
*   **Clay**: Leverages 5 OpenType stylistic sets (`ss01`, `ss03`, `ss10`, `ss11`, `ss12`) on `Roobert` to create a "quirky geometric character" [design-md/clay/DESIGN.md:82-83]().

### Data Flow: Typography Hierarchy
```mermaid
graph LR
    subgraph "Typography Engine"
        T1["Display Hero"]
        T2["Section Heading"]
        T3["Body Text"]
        T4["Mono/Code"]
    end

    subgraph "System Implementation"
        S1["Saans 80px / LH 1.00"]
        S2["Cal Sans 48px / LH 1.10"]
        S3["Roobert 18px / LH 1.60"]
        S4["Space Mono / Azeret Mono"]
    end

    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4
```
Sources: [design-md/intercom/DESIGN.md:59-60](), [design-md/cal/DESIGN.md:68-69](), [design-md/clay/DESIGN.md:95-96](), [design-md/framer/DESIGN.md:56-57]().

## 5. Component Logic & Interaction

Interaction patterns in this category range from subtle opacity shifts to complex physical simulations.

### Interactive Patterns
*   **Clay**: Buttons feature a `rotateZ(-8deg)` and `translateY(-80%)` animation on hover, combined with a hard offset shadow [design-md/clay/DESIGN.md:9-10]().
*   **Intercom**: Uses a `scale(1.1)` expansion for button hovers and `scale(0.85)` for active states [design-md/intercom/DESIGN.md:82-83]().
*   **Webflow**: Implements a `translate(6px)` hover animation on buttons [design-md/webflow/DESIGN.md:67-68]().
*   **Airtable**: Uses a 12px radius for buttons, contrasting with 16px–32px for cards [design-md/airtable/DESIGN.md:71-72]().

### Depth & Shadow Models
| System | Shadow Implementation | Role |
|:---|:---|:---|
| **Airtable** | `rgba(45,127,249,0.28) 0px 1px 3px` | Blue-tinted multi-layer depth |
| **Cal.com** | 11 Shadow Definitions | Ring borders + diffused shadows |
| **Clay** | `rgba(0,0,0,0.04) 0px -1px 1px inset` | Multi-layer with inset highlight |
| **Miro** | `rgb(224,226,232) 0px 0px 0px 1px` | Ring shadow as border |
| **Webflow** | 5-layer cascading stack | Sophisticated marketing depth |

Sources: [design-md/airtable/DESIGN.md:36-37](), [design-md/cal/DESIGN.md:9-10](), [design-md/clay/DESIGN.md:74-75](), [design-md/miro/DESIGN.md:83-84](), [design-md/webflow/DESIGN.md:43-44]().

---

# Page: Fintech & Crypto

# Fintech & Crypto

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/coinbase/DESIGN.md](design-md/coinbase/DESIGN.md)
- [design-md/coinbase/README.md](design-md/coinbase/README.md)
- [design-md/coinbase/preview-dark.html](design-md/coinbase/preview-dark.html)
- [design-md/coinbase/preview.html](design-md/coinbase/preview.html)
- [design-md/kraken/DESIGN.md](design-md/kraken/DESIGN.md)
- [design-md/revolut/DESIGN.md](design-md/revolut/DESIGN.md)
- [design-md/wise/DESIGN.md](design-md/wise/DESIGN.md)

</details>



This section covers the design systems of four major financial and cryptocurrency platforms: **Coinbase**, **Kraken**, **Revolut**, and **Wise**. These systems demonstrate how modern financial brands balance the requirement for institutional trust with cutting-edge digital aesthetics. While Coinbase and Kraken focus on "crypto-grade" precision and data density, Revolut and Wise utilize "stadium-scale" typography and vibrant accents to redefine the consumer banking experience.

## Financial Trust vs. Modern Aesthetics

The fintech category is characterized by a shift away from traditional "bank blue" towards high-contrast palettes, proprietary typography, and precise component geometry.

| Brand | Primary Accent | Core Aesthetic | Typography Strategy |
|:---|:---|:---|:---|
| **Coinbase** | `#0052ff` | Institutional, Clean | 4-font proprietary system (Display, Sans, Text, Icons) |
| **Kraken** | `#7132f5` | Professional, Data-dense | Dual-font (Kraken-Brand + Kraken-Product) |
| **Revolut** | `#191c1f` | Bold, Minimalist | Billboard-scale Aeonik Pro (136px) |
| **Wise** | `#9fe870` | Optimistic, Physical | Wise Sans Black (900 weight) + 0.85 line-height |

Sources: [design-md/coinbase/DESIGN.md:3-16](), [design-md/kraken/DESIGN.md:3-13](), [design-md/revolut/DESIGN.md:3-19](), [design-md/wise/DESIGN.md:3-19]()

---

## Coinbase: Institutional Precision

Coinbase utilizes a binary blue-and-white palette to communicate reliability. The system is highly structured, alternating between white light sections and near-black (`#0a0b0d`) feature sections [design-md/coinbase/DESIGN.md:7-13]().

### Implementation Details
*   **Pill CTAs**: A distinctive `56px` border-radius is applied to primary buttons [design-md/coinbase/DESIGN.md:65-70]().
*   **Typography**: Headlines use `CoinbaseDisplay` with an ultra-tight `1.00` line-height for maximum impact [design-md/coinbase/DESIGN.md:47-49]().
*   **Surface Tokens**: Secondary surfaces use a cool gray (`#eef0f3`) with a subtle blue tint [design-md/coinbase/DESIGN.md:15-24]().

### Coinbase Entity Mapping
The following diagram bridges the natural language design requirements to the CSS variables and classes found in the preview implementations.

**Title: Coinbase Design-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Institutional Blue"]
        B["Pill Button"]
        C["Dark Section"]
    end

    subgraph "Code Entity Space"
        A --> D["--blue: #0052ff"]
        B --> E[".btn-blue"]
        E --> F["border-radius: 56px"]
        C --> G[".section-dark"]
        G --> H["background: var(--black)"]
        H --> I["#0a0b0d"]
    end
```
Sources: [design-md/coinbase/DESIGN.md:119-130](), [design-md/coinbase/preview.html:11-31]()

---

## Kraken: Data-Dense Professionalism

Kraken's identity is built on "Kraken Purple" (`#7132f5`) and a sophisticated neutral scale. Unlike Coinbase's large pills, Kraken limits button radius to `12px` to maintain a more compact, data-centric feel [design-md/kraken/DESIGN.md:5-12]().

### Component Architecture
*   **Button Variants**: Includes Primary Purple, Purple Outlined (`#5741d8`), and a unique Purple Subtle (`rgba(133,91,251,0.16)`) for secondary actions [design-md/kraken/DESIGN.md:59-76]().
*   **Semantic States**: Success states use a specific green (`#149e61`) at 16% opacity for badges with dark green text (`#026b3f`) [design-md/kraken/DESIGN.md:31-32]().
*   **Shadow System**: Extremely subtle "whisper-level" shadows (`rgba(0,0,0,0.03) 0px 4px 24px`) are used to create depth without visual clutter [design-md/kraken/DESIGN.md:98-99]().

Sources: [design-md/kraken/DESIGN.md:15-33](), [design-md/kraken/DESIGN.md:57-91]()

---

## Revolut: Stadium-Scale Minimalism

Revolut's design system, built on the `--rui-*` (Revolut UI) token architecture, emphasizes "fintech confidence" through massive typography and the complete absence of shadows [design-md/revolut/DESIGN.md:5-17]().

### Layout and Depth
*   **Typography**: Headlines use `Aeonik Pro` at sizes up to `136px` with weight `500` and aggressive negative tracking (`-2.72px`) [design-md/revolut/DESIGN.md:60-61]().
*   **Universal Pills**: Every button in the system uses a `9999px` radius [design-md/revolut/DESIGN.md:130]().
*   **Shadow Philosophy**: Revolut uses **zero shadows**. Depth is achieved solely through color contrast between `#191c1f` (Dark) and `#ffffff` (White) surfaces [design-md/revolut/DESIGN.md:136-139]().

### Revolut Semantic Token Flow
This diagram illustrates how semantic tokens flow from the design specification into the UI component states.

**Title: Revolut Token Architecture Flow**
```mermaid
flowchart LR
    subgraph "Semantic Tokens"
        T1["--rui-color-danger"]
        T2["--rui-color-blue"]
        T3["--rui-color-grey-tone-20"]
    end

    subgraph "UI Component Roles"
        T1 --> C1["Destructive Actions (#e23b4a)"]
        T2 --> C2["Primary Brand (#494fdf)"]
        T3 --> C3["Borders & Dividers (#c9c9cd)"]
    end

    subgraph "Visual Implementation"
        C1 --> V1["Error States"]
        C2 --> V2["Active Links"]
        C3 --> V3["Section Separators"]
    end
```
Sources: [design-md/revolut/DESIGN.md:20-48](), [design-md/revolut/DESIGN.md:132-140]()

---

## Wise: Physical & Optimistic

Wise distinguishes itself with "Wise Green" (`#9fe870`) and a "physical" design language. Text is rendered at weight `900` (Black) to feel "stamped" or "pressed" into the interface [design-md/wise/DESIGN.md:5-9]().

### Interaction and Motion
*   **Growth on Hover**: Instead of color shifts, buttons use `scale(1.05)` to physically grow on interaction [design-md/wise/DESIGN.md:80-81]().
*   **Typography Density**: Headlines use a `0.85` line-height, causing letters to overlap vertically for a billboard effect [design-md/wise/DESIGN.md:67-68]().
*   **Elevation**: Uses "Ring Shadows" (`rgba(14,15,12,0.12) 0px 0px 0px 1px`) rather than traditional offset shadows to define card boundaries [design-md/wise/DESIGN.md:123-126]().

### Wise Component Specifications
| Component | Radius | Background | Text Color |
|:---|:---|:---|:---|
| Primary Button | `9999px` | `#9fe870` | `#163300` |
| Secondary Button | `9999px` | `rgba(22,51,0,0.08)` | `#0e0f0c` |
| Feature Card | `30px–40px` | `#ffffff` | `#0e0f0c` |

Sources: [design-md/wise/DESIGN.md:73-95](), [design-md/wise/DESIGN.md:107-117]()

---

# Page: Enterprise & Consumer

# Enterprise & Consumer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airbnb/DESIGN.md](design-md/airbnb/DESIGN.md)
- [design-md/airbnb/README.md](design-md/airbnb/README.md)
- [design-md/apple/README.md](design-md/apple/README.md)
- [design-md/bmw/DESIGN.md](design-md/bmw/DESIGN.md)
- [design-md/spacex/DESIGN.md](design-md/spacex/DESIGN.md)
- [design-md/spotify/DESIGN.md](design-md/spotify/DESIGN.md)

</details>



This section covers the design systems of 8 global enterprise and consumer brands. These systems are characterized by extreme restraint, proprietary typography, and high-fidelity visual assets. Unlike developer-centric systems that prioritize information density, these brands focus on atmosphere, cinematic presentation, and brand-specific "signature" elements (e.g., Airbnb's Rausch Red, BMW's 0px radius, or SpaceX's full-bleed photography).

## System Mapping: Natural Language to Code Entities

The following diagrams bridge the gap between brand-specific design language and the technical implementation found in the `DESIGN.md` files.

### Brand Identity and CSS Token Mapping
This diagram maps brand-specific aesthetic concepts to the CSS variable patterns and functional roles used in the repository.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A1["'Rausch Red'"]
        A2["'German Precision'"]
        A3["'Void of Space'"]
        A4["'Spotify Green'"]
    end

    subgraph "Code Entity Space (DESIGN.md)"
        B1["--palette-bg-primary-core"]
        B2["border-radius: 0px"]
        B3["background: #000000"]
        B4["--text-announcement"]
    end

    subgraph "Design Systems"
        S1["Airbnb"]
        S2["BMW"]
        S3["SpaceX"]
        S4["Spotify"]
    end

    A1 --> S1
    S1 --> B1
    
    A2 --> S2
    S2 --> B2
    
    A3 --> S3
    S3 --> B3
    
    A4 --> S4
    S4 --> B4
```
**Sources:** [design-md/airbnb/DESIGN.md:25-25](), [design-md/bmw/DESIGN.md:105-106](), [design-md/spacex/DESIGN.md:24-24](), [design-md/spotify/DESIGN.md:38-38]()

### Component Geometry and Typography Logic
This diagram illustrates how specific brand requirements translate into component-level CSS properties.

```mermaid
graph LR
    subgraph "Brand Requirements"
        R1["Warm & Approachable"]
        R2["Industrial Stencil"]
        R3["Tactile Audio Device"]
        R4["Showroom Lighting"]
    end

    subgraph "Component Properties"
        P1["Airbnb Cereal VF (-0.44px tracking)"]
        P2["D-DIN-Bold (uppercase)"]
        P3["Pill Radius (9999px)"]
        P4["BMWTypeNextLatin (Weight 300)"]
    end

    R1 --> P1
    R2 --> P2
    R3 --> P3
    R4 --> P4

    P1 --> C1["Airbnb Cards"]
    P2 --> C2["SpaceX Hero"]
    P3 --> C3["Spotify Buttons"]
    P4 --> C4["BMW Headings"]
```
**Sources:** [design-md/airbnb/DESIGN.md:7-9](), [design-md/spacex/DESIGN.md:7-7](), [design-md/spotify/DESIGN.md:9-9](), [design-md/bmw/DESIGN.md:7-7]()

---

## 1. Airbnb: Warm Marketplace
Airbnb utilizes a "photography-first" approach where the UI serves as a clean, white canvas for listing content.

*   **Primary Accent:** Rausch Red (`#ff385c`), mapped to `--palette-bg-primary-core` [design-md/airbnb/DESIGN.md:25-25]().
*   **Typography:** Uses `Airbnb Cereal VF`. Headings feature negative letter-spacing (-0.18px to -0.44px) to create an "intimate" feel [design-md/airbnb/DESIGN.md:7-7]().
*   **Elevation:** A three-layer shadow system: `rgba(0,0,0,0.02) 0px 0px 0px 1px, rgba(0,0,0,0.04) 0px 2px 6px, rgba(0,0,0,0.1) 0px 4px 8px` [design-md/airbnb/DESIGN.md:48-48]().
*   **Geometry:** High variance in radius, from 8px (buttons) to 32px (large elements) [design-md/airbnb/DESIGN.md:16-16]().

**Sources:** [design-md/airbnb/DESIGN.md:1-21](), [design-md/airbnb/README.md:1-24]()

## 2. BMW: Industrial Precision
BMW's system reflects German engineering through sharp angles and extreme typographic weight contrast.

*   **Geometry:** **Zero border-radius.** Every element is a precise rectangle [design-md/bmw/DESIGN.md:106-106]().
*   **Typography:** `BMWTypeNextLatin`. Signature contrast between weight 300 (Light) for 60px uppercase headings and weight 900 for navigation [design-md/bmw/DESIGN.md:58-58]().
*   **Theming:** Uses context-aware tokens like `--site-context-highlight-color` (`#1c69d4`) and `--site-context-metainfo-color` [design-md/bmw/DESIGN.md:9-9]().
*   **Atmosphere:** Alternates between dark hero sections and white content blocks to mimic showroom lighting [design-md/bmw/DESIGN.md:5-5]().

**Sources:** [design-md/bmw/DESIGN.md:1-18]()

## 3. SpaceX: Cinematic Minimalism
SpaceX treats the web interface as a "heads-up display" over full-viewport aerospace photography.

*   **Visual Strategy:** Photography occupies 100% of the viewport. There are no cards, containers, or traditional grids [design-md/spacex/DESIGN.md:5-5]().
*   **Typography:** `D-DIN` (industrial geometric). Almost all text is uppercase with positive tracking (0.96px–1.17px) [design-md/spacex/DESIGN.md:7-7]().
*   **Color:** Spectral White (`#f0f0fa`) — a near-white with a slight blue-violet tint to mimic starlight [design-md/spacex/DESIGN.md:25-25]().
*   **Interaction:** A single "Ghost Button" variant with `rgba(240, 240, 250, 0.1)` background and 32px radius [design-md/spacex/DESIGN.md:63-70]().

**Sources:** [design-md/spacex/DESIGN.md:1-20]()

## 4. Spotify: Immersive Dark
Spotify's design recedes into near-black surfaces to let album artwork provide the primary color.

*   **Surfaces:** Immersive dark theme using `#121212` (deepest), `#181818` (cards), and `#1f1f1f` (interactive) [design-md/spotify/DESIGN.md:25-27]().
*   **Geometry:** Extensive use of "pill" shapes (9999px radius) for buttons and search inputs [design-md/spotify/DESIGN.md:9-9]().
*   **Typography:** `SpotifyMixUI`. Buttons use uppercase labels with wide tracking (1.4px–2px) [design-md/spotify/DESIGN.md:7-7]().
*   **Shadows:** Heavy elevation shadows (`rgba(0,0,0,0.5) 0px 8px 24px`) used for menus and dialogs [design-md/spotify/DESIGN.md:50-50]().

**Sources:** [design-md/spotify/DESIGN.md:1-19]()

## 5. Summary Table: Enterprise Aesthetics

| Brand | Primary Accent | Corner Radius | Key Font | Atmosphere |
| :--- | :--- | :--- | :--- | :--- |
| **Airbnb** | Rausch Red (`#ff385c`) | 8px–32px | Airbnb Cereal VF | Warm, Magazine-like |
| **BMW** | BMW Blue (`#1c69d4`) | 0px | BMWTypeNextLatin | Industrial, Precise |
| **SpaceX** | Spectral White (`#f0f0fa`) | 0px (4px utility) | D-DIN | Cinematic, Aerospace |
| **Spotify** | Spotify Green (`#1ed760`) | 9999px (Pill) | SpotifyMixUI | Dark, Immersive |

**Sources:** [design-md/airbnb/DESIGN.md:11-20](), [design-md/bmw/DESIGN.md:11-19](), [design-md/spacex/DESIGN.md:11-19](), [design-md/spotify/DESIGN.md:11-19]()

---

# Page: Design Patterns & Techniques

# Design Patterns & Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/cal/DESIGN.md](design-md/cal/DESIGN.md)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)

</details>



This page provides a cross-cutting analysis of recurring design patterns and technical strategies found throughout the `awesome-design-md` collection. While each `DESIGN.md` entry captures a unique brand identity, several high-level architectural patterns emerge when comparing systems like **Vercel**, **Stripe**, **Airtable**, and **Framer**.

The following sections introduce key thematic areas of the collection. For deep technical specifications, refer to the respective child pages.

## Color Systems and Palette Strategies
The collection showcases a spectrum of color philosophies, ranging from the "monochromatic restraint" of **Cal.com** to the "warm parchment" of **Claude**. A recurring pattern is the move away from generic naming (e.g., `blue-500`) toward functional semantic tokens like `--theme_button-text-spotlight` [design-md/airtable/DESIGN.md:22-22]() or `--theme_success-text` [design-md/airtable/DESIGN.md:25-25]().

Key strategies include:
*   **Single-Accent Monochrome**: Using a pure white or black canvas with one high-contrast brand color (e.g., Vercel, Linear).
*   **Dark-Mode-Native**: Systems designed primarily for "the void," using absolute blacks (`#000000`) rather than dark grays to create cinematic depth [design-md/framer/DESIGN.md:12-12]().
*   **Warm Neutrals**: Utilizing off-white and parchment tones to reduce eye strain and communicate approachability (e.g., Notion, Claude).

For details, see [Color Systems and Palette Strategies](#4.1).

## Typography Systems
Typography in this collection is treated as a core brand identifier rather than just a content vehicle. Many entries utilize proprietary or highly customized variable fonts to create "compressed" or "kinetic" layouts. A signature technique seen in **Framer** and **Cal.com** is the use of extreme negative letter-spacing for large display text to create architectural density [design-md/framer/DESIGN.md:13-13](), [design-md/cal/DESIGN.md:13-13]().

### Typographic Hierarchy Mapping
| Brand | Display Font | Body Font | Signature Move |
| :--- | :--- | :--- | :--- |
| **Airtable** | Haas Groot Disp | Haas | Positive tracking (0.18px) [design-md/airtable/DESIGN.md:55-55]() |
| **Cal.com** | Cal Sans | Inter | Weight 600 dominance [design-md/cal/DESIGN.md:88-88]() |
| **Framer** | GT Walsheim | Inter | 6+ OpenType features [design-md/framer/DESIGN.md:84-84]() |

For details, see [Typography Systems](#4.2).

## Elevation, Shadows, and Depth
Modern design systems in this collection often favor "shadow-as-border" techniques over traditional CSS borders. **Cal.com**, for instance, defines 11 distinct shadow layers to create depth [design-md/cal/DESIGN.md:9-9](). **Airtable** and **Stripe** utilize blue-tinted multi-layer shadows to maintain vibrancy even in shadowed areas [design-md/airtable/DESIGN.md:13-13]().

### Depth Entity Relationship
The following diagram illustrates how depth tokens are associated with specific UI components across the systems.

**Visual Depth Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sophisticated Simplicity"]
        B["Cinematic Void"]
        C["Monochromatic Depth"]
    end

    subgraph "Code Entity Space (Tokens)"
        D["--theme_blue-tinted-shadow"]
        E["--glass-frosted-bg"]
        F["--ring-border-shadow"]
    end

    subgraph "Component Implementation"
        G["Airtable Card [design-md/airtable/DESIGN.md:67-67]"]
        H["Framer Frosted Pill [design-md/framer/DESIGN.md:91-91]"]
        I["Cal.com Primary Button [design-md/cal/DESIGN.md:94-94]"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
```
Sources: [design-md/airtable/DESIGN.md:13-14](), [design-md/framer/DESIGN.md:33-34](), [design-md/cal/DESIGN.md:43-43]()

For details, see [Elevation, Shadows, and Depth](#4.3).

## Component Patterns: Buttons, Cards, and Forms
Recurring geometry patterns define the "feel" of these systems. While **Airtable** uses a standard 12px radius for buttons [design-md/airtable/DESIGN.md:12-12](), **Framer** and **Uber** lean heavily into pill-shaped (40px-100px radius) interactive elements [design-md/framer/DESIGN.md:15-15]().

### Component Logic Flow
```mermaid
graph LR
    subgraph "Interaction Logic"
        direction TB
        Hover["Hover State"]
        Active["Active State"]
        Focus["Focus Ring"]
    end

    subgraph "CSS Variables & Styles"
        direction TB
        Opacity["opacity: 0.7 [design-md/cal/DESIGN.md:94-94]"]
        Scale["transform: scale(0.85) [design-md/framer/DESIGN.md:94-94]"]
        Halo["rgba(0, 153, 255, 0.15) [design-md/framer/DESIGN.md:43-43]"]
    end

    Hover --> Opacity
    Active --> Scale
    Focus --> Halo
```
Sources: [design-md/cal/DESIGN.md:94-94](), [design-md/framer/DESIGN.md:43-43](), [design-md/framer/DESIGN.md:94-94]()

For details, see [Component Patterns: Buttons, Cards, and Forms](#4.4).

## Responsive Behavior and Layout Principles
Most entries follow an 8px base grid for spacing [design-md/airtable/DESIGN.md:71-71](). However, the complexity of responsiveness varies wildly; **Airtable** documents a highly granular system with 23 distinct breakpoints ranging from 425px to 1664px [design-md/airtable/DESIGN.md:83-83](). Common patterns include hero typography scaling (reducing line-height and font-size) and grid collapse for mobile touch targets.

For details, see [Responsive Behavior and Layout Principles](#4.5).

---

# Page: Color Systems and Palette Strategies

# Color Systems and Palette Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/cal/DESIGN.md](design-md/cal/DESIGN.md)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)
- [design-md/resend/DESIGN.md](design-md/resend/DESIGN.md)
- [design-md/revolut/DESIGN.md](design-md/revolut/DESIGN.md)
- [design-md/spotify/DESIGN.md](design-md/spotify/DESIGN.md)

</details>



This page analyzes the diverse color philosophies and palette strategies implemented across the `awesome-design-md` collection. It explores how different brands utilize color to establish identity, from the monochromatic restraint of developer tools to the warm, organic palettes of AI platforms and the high-contrast "void" systems of cinematic dark modes.

## 1. Core Palette Philosophies

The collection reveals four dominant strategies for color application, often tied to the product's industry and target audience.

### 1.1 Single-Accent Monochrome
Common in high-precision developer tools and scheduling platforms, this strategy uses a grayscale foundation where a single, vibrant color is reserved strictly for interactive elements.

*   **Vercel/Cal.com**: Utilizes a "grayscale world" where boldness comes from black text on white space [design-md/cal/DESIGN.md:5-5](). Color is treated as a "controlled substance," appearing only as a rare blue link or green badge [design-md/cal/DESIGN.md:5-5]().
*   **Linear**: Focuses on ultra-minimal dark themes with indigo accents.
*   **Airtable**: Employs "Airtable Blue" (`#1b61c9`) as the primary interactive accent against a white canvas and deep navy text [design-md/airtable/DESIGN.md:5-9]().

### 1.2 Dark-Mode-Native "Void" Systems
These systems utilize absolute black (`#000000`) or near-black (`#121212`) as a primary canvas to create an immersive, cinematic experience.

*   **Framer**: Uses a "pure black void canvas" (`#000000`) that makes elements feel like they are floating in deep space [design-md/framer/DESIGN.md:5-5]().
*   **Spotify**: Implements "content-first darkness" (`#121212` to `#1f1f1f`) where the UI recedes so that album art provides the primary color [design-md/spotify/DESIGN.md:5-5]().
*   **Resend**: Treats infrastructure like a luxury product using a pure black background and near-white (`#f0f0f0`) text for a "gallery-like" feel [design-md/resend/DESIGN.md:5-5]().

### 1.3 Warm-Neutral and Organic Palettes
Typically found in AI platforms and collaborative tools to evoke "human" warmth and approachability.

*   **Claude/Notion**: Often uses warm parchment or soft grays instead of stark white.
*   **Mistral AI**: Employs golden amber and European warmth.
*   **Revolut**: While predominantly near-black (`#191c1f`), it uses a "Brown" (`#936d62`) token for warm neutral accents [design-md/revolut/DESIGN.md:41-41]().

### 1.4 Multi-Product Token Systems
Enterprise-grade systems that manage complex color relationships through semantic tokens.

*   **HashiCorp**: Uses a dual-mode system across multiple product lines.
*   **Revolut**: Features a comprehensive `--rui-*` token architecture with semantic naming for states like `danger` (`#e23b4a`), `warning` (`#ec7e00`), and `teal` (`#00a87e`) [design-md/revolut/DESIGN.md:7-7]().

**Sources:**
[design-md/cal/DESIGN.md:5-5](), [design-md/airtable/DESIGN.md:5-9](), [design-md/framer/DESIGN.md:5-5](), [design-md/spotify/DESIGN.md:5-5](), [design-md/resend/DESIGN.md:5-5](), [design-md/revolut/DESIGN.md:7-41]().

---

## 2. Semantic Color Mapping and Tokens

Modern design systems in this collection move away from literal color naming (e.g., `blue-500`) toward functional role mapping (e.g., `action-primary`).

### Data Flow: Palette to Component
The following diagram illustrates how raw hex values are transformed into semantic tokens before being consumed by UI components.

**Color Token Pipeline**
```mermaid
graph TD
    subgraph "Base Palette (Primitives)"
        P1["#1ed760 (Spotify Green)"]
        P2["#191c1f (Revolut Dark)"]
        P3["#0099ff (Framer Blue)"]
    end

    subgraph "Semantic Layer (Roles)"
        S1["--rui-color-danger"]
        S2["--text-base"]
        S3["--theme_button-text-spotlight"]
        S4["--color-orange-10"]
    end

    subgraph "Component Space"
        C1["Primary CTA Button"]
        C2["Error Alert Box"]
        C3["Navigation Link"]
    end

    P1 --> S2
    P2 --> S3
    P3 --> C3
    S1 --> C2
    S2 --> C1
    S4 --> C1
```
**Sources:**
[design-md/spotify/DESIGN.md:24-30](), [design-md/revolut/DESIGN.md:23-33](), [design-md/airtable/DESIGN.md:22-25](), [design-md/resend/DESIGN.md:29-29]().

### Functional Role Comparison

| Brand | Primary Background | Primary Text | Accent/Action |
| :--- | :--- | :--- | :--- |
| **Airtable** | `#ffffff` (White) | `#181d26` (Deep Navy) | `#1b61c9` (Airtable Blue) |
| **Spotify** | `#121212` (Near Black) | `#ffffff` (White) | `#1ed760` (Spotify Green) |
| **Revolut** | `#ffffff` (White) | `#191c1f` (Revolut Dark) | `#494fdf` (Revolut Blue) |
| **Framer** | `#000000` (Void Black) | `#ffffff` (White) | `#0099ff` (Framer Blue) |
| **Resend** | `#000000` (Void Black) | `#f0f0f0` (Near White) | `--color-orange-10` |

**Sources:**
[design-md/airtable/DESIGN.md:18-21](), [design-md/spotify/DESIGN.md:24-30](), [design-md/revolut/DESIGN.md:23-28](), [design-md/framer/DESIGN.md:22-25](), [design-md/resend/DESIGN.md:24-30]().

---

## 3. Advanced Depth and Shadow Strategies

Color is frequently used within shadows and borders to create "tinted depth," moving beyond simple black/gray shadows.

### 3.1 Blue-Tinted Shadow Systems
A hallmark of sophisticated enterprise designs (Airtable, Stripe, Resend) is the use of blue-tinted shadows to create a "crystalline" or "cold" feel.

*   **Airtable**: Uses a multi-layer blue-tinted shadow: `rgba(45,127,249,0.28) 0px 1px 3px` [design-md/airtable/DESIGN.md:13-13]().
*   **Resend**: Implements "icy blue-tinted borders" using `rgba(214, 235, 253, 0.19)` to give containers a cold, crystalline quality [design-md/resend/DESIGN.md:9-9]().
*   **Resend (Ring Shadow)**: Employs a blue-tinted shadow-as-border: `rgba(176, 199, 217, 0.145) 0px 0px 0px 1px` [design-md/resend/DESIGN.md:66-66]().

### 3.2 Shadow-as-Border (Ring Shadows)
Instead of CSS `border` properties, several systems use `box-shadow` with 0 blur to create "ring borders" that allow for more flexible layering.

*   **Cal.com**: Uses 11 shadow definitions including ring borders (`0px 0px 0px 1px`) to achieve depth [design-md/cal/DESIGN.md:9-9]().
*   **Spotify**: Uses an inset border-shadow combo for inputs: `rgb(124,124,124) 0px 0px 0px 1px inset` [design-md/spotify/DESIGN.md:52-52]().

**Depth Mapping Entity Space**
```mermaid
graph LR
    subgraph "CSS Implementation"
        B1["box-shadow: 0 0 0 1px"]
        B2["box-shadow: 0 8px 24px"]
        B3["rgba(45,127,249,0.28)"]
    end

    subgraph "System Entities"
        E1["Ring Shadow (Cal.com)"]
        E2["Heavy Shadow (Spotify)"]
        E3["Blue Tint (Airtable)"]
    end

    subgraph "Visual Result"
        R1["Faux Border"]
        R2["Floating Elevation"]
        R3["Sophisticated Depth"]
    end

    B1 --> E1
    B2 --> E2
    B3 --> E3
    E1 --> R1
    E2 --> R2
    E3 --> R3
```
**Sources:**
[design-md/cal/DESIGN.md:9-14](), [design-md/spotify/DESIGN.md:50-52](), [design-md/airtable/DESIGN.md:13-13](), [design-md/resend/DESIGN.md:64-66]().

---

## 4. Interaction States and Overlays

Color strategies for interactive states vary between "subtractive" (opacity reduction) and "additive" (glows/tints).

*   **Subtractive (Opacity)**: Cal.com and Revolut primarily use opacity reduction (e.g., `0.85` or `0.7`) for hover states rather than changing the hex value [design-md/cal/DESIGN.md:94-94](), [design-md/revolut/DESIGN.md:86-86]().
*   **Additive (Glows)**: Framer uses a "Blue Glow" (`rgba(0, 153, 255, 0.15)`) as a focus ring shadow to create a halo effect around elements [design-md/framer/DESIGN.md:43-43]().
*   **Frosted Glass**: Framer and Resend utilize semi-transparent white overlays (`rgba(255, 255, 255, 0.1)`) on dark surfaces to create "glass-effect" buttons [design-md/framer/DESIGN.md:91-91](), [design-md/resend/DESIGN.md:59-59]().

**Sources:**
[design-md/cal/DESIGN.md:94-94](), [design-md/revolut/DESIGN.md:86-86](), [design-md/framer/DESIGN.md:43-91](), [design-md/resend/DESIGN.md:59-59]().

---

# Page: Typography Systems

# Typography Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/cal/DESIGN.md](design-md/cal/DESIGN.md)
- [design-md/cal/preview-dark.html](design-md/cal/preview-dark.html)
- [design-md/cal/preview.html](design-md/cal/preview.html)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)
- [design-md/warp/DESIGN.md](design-md/warp/DESIGN.md)

</details>



The typography systems within the `awesome-design-md` collection represent a sophisticated intersection of brand identity and technical implementation. These systems leverage proprietary typefaces, variable font technology, and aggressive OpenType configurations to create distinctive "atmospheres" that define each brand. This page details the strategies used to manage typographic hierarchy, letter-spacing conventions, and font pairings across the 54 design systems.

## 1. Proprietary and Signature Typefaces

Many entries in the collection utilize custom or high-end proprietary fonts that serve as the primary anchor for the brand's visual identity. These are often paired with robust open-source "workhorse" fonts for body text to balance character with readability.

| Brand | Primary Display Font | Body/UI Font | Key Characteristic |
|-------|----------------------|--------------|--------------------|
| **Airtable** | Haas Groot Disp | Haas | Swiss-precision, positive tracking [design-md/airtable/DESIGN.md:41-43]() |
| **Cal.com** | Cal Sans | Inter | Extremely tight display spacing [design-md/cal/DESIGN.md:7-8]() |
| **Framer** | GT Walsheim | Inter Variable | Cinematic, aggressive negative tracking [design-md/framer/DESIGN.md:7-8]() |
| **Warp** | Matter Regular | Matter Mono | Warm, geometric, no bold weights [design-md/warp/DESIGN.md:7-8]() |
| **Vercel** | Geist Sans | Geist Mono | Technical precision, monochrome [design-md/vercel/DESIGN.md:38-40]() |

### Data Flow: Font Loading to Component Styling
The following diagram illustrates how font families are defined in the `DESIGN.md` tokens and injected into the `preview.html` environment via CSS variables.

**Typographic Token Pipeline**
```mermaid
graph TD
    subgraph "DESIGN.md (Natural Language Space)"
        A["## 3. Typography Rules"] --> B["Font Families: 'Cal Sans', 'Inter'"]
        A --> C["Hierarchy Table: Sizes, Weights, Tracking"]
    end

    subgraph "preview.html (Code Entity Space)"
        B --> D[":root { --font-display: 'Cal Sans'; --font-body: 'Inter'; }"]
        C --> E[".hero h1 { font-family: var(--font-display); letter-spacing: 0px; }"]
        C --> F[".body-text { font-family: var(--font-body); line-height: 1.5; }"]
    end

    D -.-> E
    D -.-> F
```
Sources: [design-md/cal/DESIGN.md:54-62](), [design-md/cal/preview.html:18-23]()

## 2. Tracking and Letter-Spacing Strategies

A defining technical characteristic of modern web design in this collection is the non-standard use of `letter-spacing` (tracking).

### Negative Tracking for Display
High-impact brands like **Framer** and **Cal.com** use extreme negative tracking at large font sizes to create a "compressed" or "architectural" feel.
*   **Framer**: Applies as much as `-5.5px` on `110px` display text [design-md/framer/DESIGN.md:63-63]().
*   **Cal.com**: Uses `0px` at `64px` for Cal Sans, which is "intentionally spaced to be extremely close" by design [design-md/cal/DESIGN.md:68-68](), [design-md/cal/DESIGN.md:86-86]().
*   **Warp**: Uses `-2.4px` on its `80px` Hero display [design-md/warp/DESIGN.md:67-67]().

### Positive Tracking for Legibility
Conversely, **Airtable** employs a "Swiss-precision" strategy using positive letter-spacing across all body text to increase airiness and professional clarity.
*   **Body Text**: `0.18px` tracking at `18px` size [design-md/airtable/DESIGN.md:55-55]().
*   **Captions**: Up to `0.28px` tracking at `14px` size [design-md/airtable/DESIGN.md:58-58]().

## 3. OpenType Feature Activation

Systems like **Framer** utilize the `Inter` variable font not just for weight, but for its extensive OpenType feature set to achieve "micro-typography" refinement.

**Framer's OpenType Configuration Map**
```mermaid
classDiagram
    class InterVariable {
        +cv01 (Alternate a)
        +cv05 (Lower l with hook)
        +cv09 (Square periods)
        +cv11 (Single-story a)
        +ss03 (Lower r variant)
        +ss07 (Mashed m)
    }
    class ComponentUsage {
        <<Selector>>
        +CardTitle: cv01, cv05, cv09, cv11, ss03, ss07
        +NavUI: cv06, cv11, dlig, ss03
        +Badge: cv01, cv09
    }
    InterVariable --|> ComponentUsage : "font-feature-settings"
```
Sources: [design-md/framer/DESIGN.md:7-8](), [design-md/framer/DESIGN.md:68-79]()

## 4. Dual-Font and Monospace Pairings

The collection frequently pairs a high-character Display font with a neutral Body font or a specialized Monospace companion for technical contexts.

### The "Display vs. Body" Split
*   **Cal.com**: Uses `Cal Sans` for headings ("Cal Sans speaks") and `Inter` for body ("Inter explains") [design-md/cal/DESIGN.md:7-8]().
*   **Framer**: Pairs `GT Walsheim` (Display) with `Inter Variable` (Body) [design-md/framer/DESIGN.md:7-8]().

### Monospace Companions
For developer-centric tools, the monospace font is a first-class citizen rather than a fallback for code blocks.
*   **Warp**: Pairs `Matter Regular` with `Geist Mono` for terminal UI headings and `Matter Mono` for code body [design-md/warp/DESIGN.md:60-61](), [design-md/warp/DESIGN.md:83-84]().
*   **Cal.com**: Utilizes `Roboto Mono` for all technical and code-related content [design-md/cal/DESIGN.md:61-61]().

## 5. Comparison of Line-Height Conventions

Line-height (leading) varies significantly based on the brand's intended "energy."

| System | Display Line-Height | Body Line-Height | Philosophy |
|--------|---------------------|------------------|------------|
| **Framer** | 0.85 – 1.00 | 1.30 – 1.60 | Dense, urgent headlines vs. airy body [design-md/framer/DESIGN.md:63-74]() |
| **Warp** | 1.00 – 1.20 | 1.30 – 1.40 | Even, calm texture throughout [design-md/warp/DESIGN.md:67-77]() |
| **Airtable** | 1.15 – 1.25 | 1.30 – 1.50 | Structured, professional grid [design-md/airtable/DESIGN.md:49-58]() |
| **Cal.com** | 1.10 | 1.50 | High-contrast hierarchy [design-md/cal/DESIGN.md:68-76]() |

Sources: [design-md/framer/DESIGN.md:59-81](), [design-md/warp/DESIGN.md:63-86](), [design-md/airtable/DESIGN.md:45-59](), [design-md/cal/DESIGN.md:64-83]()

---

# Page: Elevation, Shadows, and Depth

# Elevation, Shadows, and Depth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/airtable/preview-dark.html](design-md/airtable/preview-dark.html)
- [design-md/cal/DESIGN.md](design-md/cal/DESIGN.md)
- [design-md/cal/preview-dark.html](design-md/cal/preview-dark.html)
- [design-md/cal/preview.html](design-md/cal/preview.html)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)

</details>



This page provides a technical deep dive into the elevation and depth strategies employed across the design system collection. Rather than relying on traditional CSS borders, these systems utilize multi-layered shadow stacks, ring-shadow systems, and inverted elevation models to create a sense of hierarchy and tactile interface quality.

## The Shadow-as-Border Technique (Vercel)

A recurring pattern in modern minimalist interfaces is the replacement of standard `border` properties with high-precision box shadows. This technique, popularized by Vercel and Geist design language, allows for sub-pixel precision and smoother transitions between elevated states.

By using a `0px 0px 0px 1px` shadow instead of a border, designers avoid layout shifts during state changes and can layer multiple effects (like an inner glow and an outer soft shadow) on a single element.

| Technique | Implementation | Benefit |
|:---|:---|:---|
| **Ring Shadow** | `box-shadow: 0 0 0 1px var(--border);` | Sub-pixel precision; no layout box impact. |
| **Composite Border** | `box-shadow: 0 0 0 1px inset, 0 1px 2px 0;` | Combines internal structure with external depth. |

**Sources:** [design-md/cal/DESIGN.md:9-14](), [design-md/cal/preview.html:18-20]()

## Blue-Tinted Multi-Layer Shadows

Systems like **Airtable** and **Stripe** move away from neutral gray shadows in favor of tinted shadow stacks. By injecting a hint of the brand's primary blue into the shadow's `rgba` value, the depth feels integrated into the brand's color space rather than an after-thought.

### Airtable Shadow Stack
Airtable uses a four-layer stack to achieve "sophisticated simplicity":
1.  **Sharp Ring**: `rgba(0,0,0,0.32) 0px 0px 1px` (Defines the edge)
2.  **Soft Diffusion**: `rgba(0,0,0,0.08) 0px 0px 2px` (Smooths the transition)
3.  **Brand Tint**: `rgba(45,127,249,0.28) 0px 1px 3px` (The "Airtable Blue" glow)
4.  **Inner Structure**: `rgba(0,0,0,0.06) 0px 0px 0px 0.5px inset` (Adds internal bevel)

**Sources:** [design-md/airtable/DESIGN.md:13-14](), [design-md/airtable/DESIGN.md:35-38]()

## Ring Shadow Systems (Cal.com, Notion)

Cal.com utilizes a sophisticated system of 11 shadow definitions. The core of this system is the "Ring Shadow," which creates a hairline boundary that performs better than CSS borders on high-DPI displays.

### Data Flow: Elevation Token to Component
The following diagram illustrates how the `Ring Shadow` system is abstracted from natural language design principles into CSS variables and applied to UI components.

**Title: Elevation Token Mapping (Cal.com)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Nuanced Depth Hierarchy'"] --> B["'Ring Borders'"]
        A --> C["'Soft Diffused Shadows'"]
    end

    subgraph "Code Entity Space (CSS Variables)"
        B --> D["--shadow-ring: rgba(34, 42, 53, 0.08)"]
        C --> E["--shadow-soft: rgba(34, 42, 53, 0.05)"]
        F["--shadow-contact: rgba(19, 19, 22, 0.7)"]
    end

    subgraph "Component Implementation"
        D --> G[".nav"]
        E --> G
        F --> G
        D --> H[".card-shadow"]
        E --> H
    end

    style G stroke-width:2px
    style H stroke-width:2px
```
**Sources:** [design-md/cal/DESIGN.md:9-14](), [design-md/cal/preview.html:18-20](), [design-md/cal/preview.html:50-51]()

## Inverted Elevation and Dark Themes

In dark-mode-native systems like **Framer** and **Linear**, traditional shadow logic is inverted. Since shadows are invisible on a pure black (`#000000`) background, depth is created through "Inverted Elevation" — using lighter surface colors or subtle glows to indicate height.

### Framer's "Void" Depth
Framer uses a "Void Black" canvas where depth is achieved through translucency and scale rather than drop shadows.

*   **Surface Lifts**: Instead of a shadow, an elevated element uses a lighter background like `Near Black (#090909)`.
*   **Frosted Glass**: Buttons use `rgba(255, 255, 255, 0.1)` with a backdrop blur to appear floating above the void.
*   **Blue Glows**: Interactive elements use a "Blue Halo" (`rgba(0, 153, 255, 0.15)`) to signal focus.

**Sources:** [design-md/framer/DESIGN.md:5-9](), [design-md/framer/DESIGN.md:27-35](), [design-md/framer/DESIGN.md:91-94]()

## The Five-Level Elevation Hierarchy

Most professional systems in this collection implement a 5-level hierarchy to manage complexity. This allows the AI agent or developer to consistently apply depth across the application.

| Level | Purpose | Example Entity | Implementation Strategy |
|:---|:---|:---|:---|
| **L0: Base** | The Canvas | `body` | Flat background color (`#ffffff` or `#000000`). |
| **L1: Flat** | Subtle grouping | `section` | 1px border or light gray tint. |
| **L2: Raised** | Interactive cards | `.card` | Ring shadow + soft ambient shadow. |
| **L3: Overlay** | Navigation/Menus | `nav` | Contact shadow + backdrop-filter blur. |
| **L4: Modal** | High priority | `.modal` | Deep multi-layer shadow + dark backdrop overlay. |

### Component Depth Logic
This diagram bridges the conceptual hierarchy with specific CSS classes and variables used in the Airtable dark-mode preview.

**Title: Depth Hierarchy to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Hierarchy Levels"
        L0["L0: Base Canvas"]
        L2["L2: Raised Component"]
        L3["L3: Overlay/Nav"]
    end

    subgraph "Airtable Code Entities"
        L0 --> V1["var(--white)"]
        V1 --> B["body { background: var(--white) }"]
        
        L2 --> V2["var(--border)"]
        V2 --> C[".card { border: 1px solid var(--border) }"]
        
        L3 --> V3["var(--blue)"]
        V3 --> N[".nav { border-bottom: 1px solid var(--border) }"]
        L3 --> F[".form-input:focus { box-shadow: 0 0 0 1px var(--blue) }"]
    end
```
**Sources:** [design-md/airtable/preview-dark.html:11-15](), [design-md/airtable/preview-dark.html:52-59]()

## Frosted Glass Surfaces

A premium depth technique found in **Framer** and **Cal.com** is the use of `backdrop-filter`. This creates a "Frosted Glass" effect where the background is blurred as it passes under an elevated surface.

*   **Implementation**: Combining a semi-transparent background with a blur.
*   **Cal.com Example**: `background: rgba(255,255,255,0.95); backdrop-filter: blur(12px);` [design-md/cal/preview.html:47-48]()
*   **Framer Example**: `rgba(255, 255, 255, 0.1)` on dark surfaces creates a glass-effect button. [design-md/framer/DESIGN.md:91-92]()

This technique is preferred over simple opacity because it maintains text readability while providing a sense of physical layering and material depth.

**Sources:** [design-md/cal/preview.html:47-50](), [design-md/framer/DESIGN.md:17-18]()

---

# Page: Component Patterns: Buttons, Cards, and Forms

# Component Patterns: Buttons, Cards, and Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airtable/preview-dark.html](design-md/airtable/preview-dark.html)
- [design-md/airtable/preview.html](design-md/airtable/preview.html)
- [design-md/cal/preview.html](design-md/cal/preview.html)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)
- [design-md/intercom/DESIGN.md](design-md/intercom/DESIGN.md)
- [design-md/miro/DESIGN.md](design-md/miro/DESIGN.md)

</details>



This page analyzes the recurring component patterns across the design systems in the collection. It focuses on the technical implementation of button geometries, border-radius scales, state systems, card elevation strategies, and form input behaviors. By examining specific implementations from Airtable, Cal.com, Framer, Spotify, and Uber, we can identify how different brands balance utility with distinct visual identities.

## 1. Button Geometry and Radius Scales

The collection reveals two dominant geometric philosophies: **Pill-shaped** (organic, approachable) and **Rectangular/Sharp** (industrial, precise).

### 1.1 Pill-Shaped Systems
Brands like **Framer**, **Spotify**, and **Uber** utilize extreme border-radii to create "pill" buttons. 
*   **Framer** uses a `40px` to `100px` radius for its primary CTA buttons [design-md/framer/DESIGN.md:15-15]().
*   **Cal.com** defines a `.btn-pill` class with a `9999px` radius [design-md/cal/preview.html:214-224]().
*   **Uber** uses a consistent pill geometry for high-emphasis actions.

### 1.2 Rectangular and Low-Radius Systems
In contrast, **Intercom** and **Airtable** opt for tighter, more structured geometries.
*   **Intercom** enforces a strict `4px` border-radius for buttons, describing it as "sharp geometry" that defines their identity [design-md/intercom/DESIGN.md:81-81]().
*   **Airtable** uses a `12px` radius for its primary `.btn-blue` and `.btn-outline` components, balancing softness with a grid-like structure [design-md/airtable/preview.html:27-28]().
*   **Miro** utilizes an `8px` radius for standard outlined buttons [design-md/miro/DESIGN.md:73-73]().

### Button Geometry Mapping
The following diagram maps brand identities to their specific CSS radius implementations.

**Title: Button Geometry Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Pill["Pill-Shaped (Organic)"]
        Sharp["Sharp (Industrial)"]
        SoftRect["Soft Rectangular"]
    end

    subgraph "Code Entity Space"
        FramerPill[".btn-pill / radius: 100px"]
        CalPill[".btn-pill / radius: 9999px"]
        IntercomSharp[".btn-primary / radius: 4px"]
        AirtableSoft[".btn-blue / radius: 12px"]
        MiroSoft[".btn-outlined / radius: 8px"]
    end

    Pill --> FramerPill
    Pill --> CalPill
    Sharp --> IntercomSharp
    SoftRect --> AirtableSoft
    SoftRect --> MiroSoft
```
Sources: [design-md/framer/DESIGN.md:92-92](), [design-md/cal/preview.html:218-218](), [design-md/intercom/DESIGN.md:81-81](), [design-md/airtable/preview.html:27-27](), [design-md/miro/DESIGN.md:73-73]()

## 2. Button State Systems

Interaction feedback is handled through three primary methods: scale transforms, opacity shifts, and color overlays.

| Brand | Hover State | Active/Pressed State |
| :--- | :--- | :--- |
| **Intercom** | `scale(1.1)` expansion [design-md/intercom/DESIGN.md:82-82]() | `scale(0.85)` and color change [design-md/intercom/DESIGN.md:83-83]() |
| **Framer** | `scale(1.05)` or matrix transform [design-md/framer/DESIGN.md:94-94]() | `scale(0.85)` matrix transform [design-md/framer/DESIGN.md:94-94]() |
| **Cal.com** | `opacity: 0.7` [design-md/cal/preview.html:86-86]() | Box-shadow depth increase [design-md/cal/preview.html:145-145]() |
| **Airtable** | Color tint shift (CSS variable) | Inset shadow or darker shade |

### Technical Implementation: Intercom Scale Pattern
Intercom's physical "growing" interaction is a signature pattern:
```css
.button-primary:hover {
  transform: scale(1.1);
  background: var(--white);
  color: var(--color-off-black);
}
.button-primary:active {
  transform: scale(0.85);
  background: var(--color-green);
}
```
Sources: [design-md/intercom/DESIGN.md:75-83]()

## 3. Card Elevation and Depth Strategies

The collection highlights a move away from traditional heavy shadows toward "Ring Shadows" and surface-tinting.

### 3.1 Ring Shadows (Shadow-as-Border)
Many modern systems use a multi-layered box shadow to simulate a border that feels more integrated than a standard `1px solid`.
*   **Cal.com** uses `--shadow-ring: rgba(34, 42, 53, 0.08)` combined with a soft shadow [design-md/cal/preview.html:18-19]().
*   **Miro** uses `rgb(224,226,232) 0px 0px 0px 1px` to create a crisp, non-native border effect [design-md/miro/DESIGN.md:83-83]().

### 3.2 Elevation Levels
**Airtable** implements a tiered elevation system for its cards, moving from flat to highly elevated [design-md/airtable/preview.html:75-78]().
*   **Level 1**: Border only (`1px solid var(--border)`).
*   **Level 2**: Subtle shadow for standard UI cards.
*   **Level 3**: Deep shadows for modals and popovers.

**Title: Card Elevation Data Flow**
```mermaid
flowchart LR
    subgraph "Surface Tokens"
        S1["--white (#fff)"]
        S2["--light (#f8fafc)"]
    end

    subgraph "Elevation Classes"
        C1[".card / border: 1px"]
        C2[".card-shadow / shadow-soft"]
        C3[".card-elevated / shadow-deep"]
    end

    subgraph "Visual Result"
        R1["Flat Surface"]
        R2["Interactive Card"]
        R3["Overlay/Modal"]
    end

    S1 --> C1 --> R1
    S1 --> C2 --> R2
    S2 --> C3 --> R3
```
Sources: [design-md/airtable/preview.html:52-52](), [design-md/cal/preview.html:227-236]()

## 4. Form Input Patterns

Form inputs across the collection prioritize focus states and error validation through color and shadow rings.

### 4.1 Input States
The standard implementation for inputs follows a three-state transition:
1.  **Default**: Subdued border (e.g., Airtable's `#e0e2e6` [design-md/airtable/preview.html:11]()).
2.  **Focus**: Accent border + Glow. **Airtable** uses `box-shadow: 0 0 0 1px var(--blue)` [design-md/airtable/preview.html:59-60]().
3.  **Error**: High-contrast red border (e.g., `#c00` [design-md/airtable/preview.html:61-61]()).

### 4.2 Form Layout and Spacing
Most systems, including **Miro** and **Cal.com**, use a `16px` internal padding for inputs to maintain touch targets and readability [design-md/miro/DESIGN.md:78-78]().

| Feature | Airtable Implementation | Miro Implementation |
| :--- | :--- | :--- |
| **Radius** | `12px` [design-md/airtable/preview.html:58-58]() | `8px` [design-md/miro/DESIGN.md:78-78]() |
| **Border** | `1px solid var(--border)` | `1px solid #e9eaef` |
| **Focus Color** | `--blue (#1b61c9)` | Blue 450 (`#5b76fe`) |

Sources: [design-md/airtable/preview.html:56-63](), [design-md/miro/DESIGN.md:78-78](), [design-md/cal/preview.html:237-248]()

---

# Page: Responsive Behavior and Layout Principles

# Responsive Behavior and Layout Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/cal/DESIGN.md](design-md/cal/DESIGN.md)
- [design-md/cal/preview-dark.html](design-md/cal/preview-dark.html)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)
- [design-md/posthog/DESIGN.md](design-md/posthog/DESIGN.md)
- [design-md/webflow/DESIGN.md](design-md/webflow/DESIGN.md)

</details>



This page details the responsive strategies and layout architectures found across the `awesome-design-md` collection. It analyzes how different design systems handle the transition from high-resolution desktop displays to touch-centric mobile devices, focusing on breakpoint systems, grid structures, and fluid scaling techniques.

## 1. Grid and Spacing Foundations

The majority of design systems in the collection utilize an **8px base grid** for spacing, padding, and margins. This provides a consistent mathematical foundation that simplifies scaling across device categories.

### 1.1. Spacing Systems
*   **Standard 8px Scale**: Used by Airtable [design-md/airtable/DESIGN.md:71-71]() and most enterprise systems to ensure alignment.
*   **Fractional Scaling**: Webflow utilizes a more granular fractional scale (1px, 2.4px, 3.2px, 4px, 5.6px, etc.) to achieve precise visual rhythm [design-md/webflow/DESIGN.md:75-75]().
*   **Section Padding**: Standard desktop section padding typically ranges from 80px to 96px [design-md/cal/preview-dark.html:92-92](), [design-md/cal/preview-dark.html:140-140]().

### 1.2. Radius and Geometry
Layouts are often defined by their "sharpness" or "roundness" tokens:
*   **Conservative**: Webflow uses a 4px–8px radius for a technical, precise feel [design-md/webflow/DESIGN.md:71-71]().
*   **Organic/Pill**: Cal.com and Framer utilize a wide range from 2px up to 9999px (pill shapes) for interactive elements [design-md/cal/DESIGN.md:16-16](), [design-md/framer/DESIGN.md:15-15]().

**Sources:**
* [design-md/airtable/DESIGN.md:71-71]()
* [design-md/webflow/DESIGN.md:71-75]()
* [design-md/cal/DESIGN.md:16-16]()
* [design-md/cal/preview-dark.html:92-140]()

---

## 2. Breakpoint Systems

The collection exhibits two primary approaches to breakpoints: standard tier-based systems and highly granular fluid systems.

### 2.1. Standard Tiers
Most systems follow a 3-to-4 tier approach, as seen in the Webflow specification:
*   **Mobile**: < 479px [design-md/webflow/DESIGN.md:85-85]()
*   **Tablet**: 768px [design-md/webflow/DESIGN.md:85-85]()
*   **Desktop**: 992px+ [design-md/webflow/DESIGN.md:85-85]()

### 2.2. High-Granularity Systems
Enterprise platforms like Airtable document a much wider range of breakpoints (425px to 1664px), featuring up to 23 distinct transition points to maintain "sophisticated simplicity" across all possible browser widths [design-md/airtable/DESIGN.md:83-83]().

### 2.3. Entity Mapping: Breakpoint to Code Implementation

The following diagram maps the conceptual breakpoints defined in `DESIGN.md` files to their implementation in the `preview.html` templates.

**Breakpoint Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (DESIGN.md)"
        A["Section 8: Responsive Behavior"]
        B["Breakpoint Definitions (e.g., 768px, 992px)"]
    end

    subgraph "Code Entity Space (preview.html)"
        C["@media (max-width: 768px)"]
        D["Flex-wrap: wrap"]
        E["Grid-template-columns: 1fr"]
        F[".hero h1 { font-size: clamp(...) }"]
    end

    A --> B
    B -- "Informs" --> C
    C -- "Triggers" --> D
    C -- "Triggers" --> E
    B -- "Defines Scaling" --> F
```
**Sources:**
* [design-md/webflow/DESIGN.md:85-85]()
* [design-md/airtable/DESIGN.md:83-83]()
* [design-md/cal/preview-dark.html:111-111]()

---

## 3. Typography Scaling

Responsive typography in these systems rarely uses simple fixed sizes. Instead, it employs fluid scaling or significant jumps at key breakpoints.

### 3.1. Hero Scaling Patterns
Display type often undergoes aggressive reduction for mobile:
*   **Framer**: Scales from 110px (Desktop) with -5.5px letter-spacing [design-md/framer/DESIGN.md:63-63]() to significantly smaller mobile equivalents.
*   **Cal.com**: Uses 64px for Desktop Hero headings [design-md/cal/DESIGN.md:68-68](), which typically collapses to ~32px-40px on mobile to prevent overflow.

### 3.2. Letter-Spacing Adjustments
A critical responsive rule in systems like Cal.com is the inversion of letter-spacing:
*   **Desktop Display**: Extremely tight or negative tracking (e.g., -5.5px) [design-md/framer/DESIGN.md:63-63]().
*   **Mobile/Small Scale**: Positive letter-spacing (+0.2px) must be applied to maintain legibility when the font size drops below 20px [design-md/cal/DESIGN.md:86-86]().

**Sources:**
* [design-md/framer/DESIGN.md:63-63]()
* [design-md/cal/DESIGN.md:68-86]()

---

## 4. Layout Collapse Patterns

The transition from desktop to mobile is handled through standardized CSS patterns reflected in the `preview.html` catalogs.

### 4.1. Grid-to-Stack Transition
Multi-column grids (common in "Feature" sections) transition to single-column stacks.
*   **Implementation**: `grid-template-columns: repeat(auto-fill, minmax(300px, 1fr))` is the standard pattern for cards [design-md/cal/preview-dark.html:207-207]().
*   **Flex Behavior**: Hero button groups use `flex-wrap: wrap` and `justify-content: center` to handle narrow viewports [design-md/cal/preview-dark.html:111-111]().

### 4.2. Navigation Strategies
*   **Desktop**: Horizontal links with 28px–40px gaps [design-md/cal/preview-dark.html:67-74]().
*   **Mobile**: Transition to a sticky header with `backdrop-filter: blur(12px)` for legibility over scrolling content [design-md/cal/preview-dark.html:68-69]().

### 4.3. System Architecture: Component Layout Flow

This diagram illustrates how layout principles are applied to components like `.card-grid` and `.hero` across different viewport states.

**Layout Component Architecture**
```mermaid
graph LR
    subgraph "Desktop State (>992px)"
        D_Nav["nav { display: flex }"]
        D_Grid[".card-grid { grid-template-columns: repeat(3, 1fr) }"]
        D_Hero[".hero { padding: 96px }"]
    end

    subgraph "Mobile State (<768px)"
        M_Nav["nav { justify-content: space-between }"]
        M_Grid[".card-grid { grid-template-columns: 1fr }"]
        M_Hero[".hero { padding: 48px }"]
    end

    D_Nav -- "Breakpoint Trigger" --> M_Nav
    D_Grid -- "Auto-fill / Minmax" --> M_Grid
    D_Hero -- "Spacing Scale" --> M_Hero
```
**Sources:**
* [design-md/cal/preview-dark.html:60-72]()
* [design-md/cal/preview-dark.html:92-92]()
* [design-md/cal/preview-dark.html:207-207]()

---

## 5. Summary Table: Layout Principles by Brand

| Brand | Base Grid | Primary Radius | Mobile Breakpoint | Key Layout Feature |
| :--- | :--- | :--- | :--- | :--- |
| **Airtable** | 8px | 12px (Buttons) | 425px | 23 specific breakpoints [design-md/airtable/DESIGN.md:83-83]() |
| **Cal.com** | 8px | 6-8px (Buttons) | 768px | Multi-layered shadow-based depth [design-md/cal/DESIGN.md:9-9]() |
| **Framer** | 8px | Pill (40px+) | N/A (Fluid) | Absolute void (#000000) canvas [design-md/framer/DESIGN.md:5-5]() |
| **PostHog** | 8px | 8px | N/A (Tailwind) | Editorial, magazine-style content flow [design-md/posthog/DESIGN.md:18-18]() |
| **Webflow** | Fractional | 4px | 479px | 5-layer cascading shadow system [design-md/webflow/DESIGN.md:43-43]() |

**Sources:**
* [design-md/airtable/DESIGN.md:12-83]()
* [design-md/cal/DESIGN.md:9-94]()
* [design-md/framer/DESIGN.md:5-15]()
* [design-md/posthog/DESIGN.md:18-18]()
* [design-md/webflow/DESIGN.md:43-85]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/airtable/preview.html](design-md/airtable/preview.html)
- [design-md/cal/DESIGN.md](design-md/cal/DESIGN.md)
- [design-md/cal/preview.html](design-md/cal/preview.html)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)

</details>



This glossary defines the technical terms, design tokens, and domain-specific jargon used throughout the `awesome-design-md` repository. It serves as a foundational reference for engineers and AI agents to ensure architectural consistency when implementing design systems from this collection.

## Core Concepts

| Term | Definition |
|:---|:---|
| **DESIGN.md** | A standardized Markdown file that serves as a plain-text design system. It is optimized for consumption by LLMs (Large Language Models) to generate consistent UI code [README.md:36-38](). |
| **Agent Prompt Guide** | Section 9 of a `DESIGN.md` file. It contains condensed color references and pre-baked instructions for AI agents to follow during code generation [README.md:63-63](). |
| **Visual Catalog** | The `preview.html` and `preview-dark.html` files. These are self-contained style guides that visually demonstrate the tokens defined in the `DESIGN.md` [README.md:70-71](). |
| **Semantic Tokens** | Variable names that describe a color or value's *purpose* (e.g., `--theme_button-bg`) rather than its *appearance* (e.g., `--blue-500`) [design-md/airtable/DESIGN.md:14-14](). |
| **Void Canvas** | A design philosophy using pure black (`#000000`) as the primary background to create high contrast and a "cinematic" feel [design-md/framer/DESIGN.md:5-5](). |

Sources: [README.md:36-71](), [design-md/airtable/DESIGN.md:14-14](), [design-md/framer/DESIGN.md:5-5]()

## Technical Terms & Jargon

### Typography & Spacing
*   **Negative Tracking**: The practice of reducing letter-spacing (often expressed in `px` or `em`) to create dense, high-impact headlines. Common in "cinematic" systems like Framer [design-md/framer/DESIGN.md:13-13]().
*   **Positive Tracking**: Increasing letter-spacing to improve readability, especially in enterprise-focused systems like Airtable [design-md/airtable/DESIGN.md:11-11]().
*   **8px Base Grid**: A layout principle where all spacing, padding, and margins are multiples of 8px (e.g., 8, 16, 24, 32, 48) [design-md/airtable/DESIGN.md:71-71]().
*   **OpenType Features**: Specific CSS font-feature-settings (e.g., `cv01`, `ss03`) used to access alternate glyphs in professional fonts like Inter [design-md/framer/DESIGN.md:7-7]().

### Visual Effects
*   **Ring Shadow**: A box-shadow technique using a 0-blur spread (e.g., `0px 0px 0px 1px`) to simulate a border without affecting layout box-model calculations [design-md/cal/DESIGN.md:9-9]().
*   **Frosted Glass**: A UI treatment using semi-transparent backgrounds (`rgba(255, 255, 255, 0.1)`) combined with `backdrop-filter: blur()` [design-md/framer/DESIGN.md:17-17]().
*   **Blue-Tinted Shadows**: Multi-layered shadows that use a translucent blue instead of pure black/gray to create a "cleaner" depth effect [design-md/airtable/DESIGN.md:13-13]().

Sources: [design-md/framer/DESIGN.md:7-17](), [design-md/airtable/DESIGN.md:11-71](), [design-md/cal/DESIGN.md:9-9]()

## System Architecture Diagrams

### From Natural Language to Code Entities
The following diagram illustrates how abstract design concepts in a `DESIGN.md` file map directly to concrete CSS entities within the `preview.html` file.

**Mapping Design Intent to Implementation**
```mermaid
graph TD
    subgraph "Natural Language Space (DESIGN.md)"
        A["'Visual Theme & Atmosphere'"] -- defines --> B["Mood & Canvas Style"]
        C["'Color Palette & Roles'"] -- defines --> D["Semantic Role Mapping"]
        E["'Typography Rules'"] -- defines --> F["Type Hierarchy & Tracking"]
    end

    subgraph "Code Entity Space (preview.html)"
        B --> G[":root CSS Variables"]
        D --> H["CSS Classes (e.g., .btn-blue, .nav-cta)"]
        F --> I["Font-Family & Letter-Spacing rules"]
    end

    G["--white: #ffffff"] --- B
    H[".btn-blue { background: var(--blue); }"] --- D
    I["letter-spacing: 0.08px;"] --- F
```
Sources: [design-md/airtable/DESIGN.md:3-16](), [design-md/airtable/preview.html:10-20]()

### Component Anatomy: The Button Pattern
This diagram breaks down how a component's technical specification in Markdown translates into a rendered code object, using the "Pill" button common in modern systems.

**Component Data Flow**
```mermaid
graph LR
    subgraph "Markdown Spec (DESIGN.md)"
        J["'Component Stylings'"]
        K["Radius: 9999px (Pill)"]
        L["Hover: Opacity 0.7"]
    end

    subgraph "Implementation (preview.html)"
        M["HTML: button class='btn-pill'"]
        N["CSS: .btn-pill { border-radius: 9999px; }"]
        O["CSS: .btn-pill:hover { opacity: 0.7; }"]
    end

    J --> M
    K --> N
    L --> O
```
Sources: [design-md/cal/DESIGN.md:91-94](), [design-md/cal/preview.html:214-224]()

## Token Naming Conventions

The repository utilizes specific prefixes for CSS variables to ensure clarity for AI agents:

| Prefix | Usage | Example |
|:---|:---|:---|
| `--theme_*` | Semantic theme tokens used for functional UI roles. | `--theme_button-text-spotlight` [design-md/airtable/DESIGN.md:22-22]() |
| `--font-*` | Typography-specific tokens defining family and fallback. | `--font-display: 'Cal Sans'` [design-md/cal/preview.html:21-21]() |
| `--shadow-*` | Depth and elevation system definitions. | `--shadow-ring: rgba(34, 42, 53, 0.08)` [design-md/cal/preview.html:18-18]() |

Sources: [design-md/airtable/DESIGN.md:22-22](), [design-md/cal/preview.html:18-21]()