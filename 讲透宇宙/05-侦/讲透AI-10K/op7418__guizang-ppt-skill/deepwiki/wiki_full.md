# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



The `guizang-ppt-skill` is a technical framework and AI agent skill designed to generate high-end, single-file HTML presentations [README.md:5-5](). It is specifically engineered for [Claude Code](https://agentskills.io/) and other AI agents to automate the creation of slide decks that follow an "**Electronic Magazine × Electronic Ink**" aesthetic [README.md:5-5]().

The project prioritizes structural integrity and typography over traditional presentation software decorations, resulting in decks that resemble high-quality editorial layouts like *Monocle* magazine [README.md:105-106]().

## Project Purpose & Scope

This repository provides the necessary assets, layout skeletons, and quality constraints for an AI agent to function as a professional presentation designer.

### Ideal Use Cases
*   **Offline Keynotes:** Industry sharing, AI product launches, and demo days [README.md:22-22]().
*   **Personal Branding:** Presentations requiring a strong, unique visual voice [README.md:22-22]().
*   **Single-File Portability:** Decks that must run in any browser without a server or build step [README.md:18-18]().

### Non-Goals
*   **Data-Heavy Reporting:** Not suitable for massive tables or high-density training materials [README.md:24-24]().
*   **Collaborative Editing:** As the output is static HTML, it is not designed for real-time multi-user editing like Google Slides [README.md:24-24]().

## System Architecture

The system bridges natural language requests (e.g., "Make me a magazine-style deck") to a rigid CSS/JS engine via a structured 6-step workflow.

### Workflow to Code Entity Mapping

The following diagram illustrates how the AI agent's conceptual workflow interacts with specific files and code entities within the repository.

**Agent Workflow Integration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        Trigger["'Make me a magazine-style deck'"]
    end

    subgraph "Agent Logic (SKILL.md)"
        Step1["1. Clarify Requirements"]
        Step2["2. Initialize Template"]
        Step3["3. Content Population"]
        Step4["4. Self-Inspection"]
    end

    subgraph "Code Entity Space"
        Template["assets/template.html"]
        Themes["references/themes.md"]
        Layouts["references/layouts.md"]
        Checklist["references/checklist.md"]
        
        CSS_Vars[":root CSS Variables"]
        Grid_System[".frame & .grid- classes"]
    end

    User --> Trigger
    Trigger --> Step1
    Step1 -.-> Step2
    Step2 --> Template
    Step2 --> Themes
    Themes --> CSS_Vars
    Step3 --> Layouts
    Layouts --> Grid_System
    Step4 --> Checklist
```
Sources: [README.md:54-65](), [SKILL.md:1-10](), [assets/template.html:1-50]()

## Repository Organization

The repository is structured to separate the execution logic from the design assets and reference documentation.

| Path | Description | Role |
| :--- | :--- | :--- |
| `SKILL.md` | The main entry point for AI agents. | Defines the 6-step workflow and core rules [README.md:71-71](). |
| `assets/template.html` | The "Seed" file for every presentation. | Contains the CSS engine, WebGL background system, and JS navigation [README.md:74-74](). |
| `references/layouts.md` | 10 pre-defined HTML skeletons. | Provides copy-paste structures for various slide types [README.md:77-77](). |
| `references/themes.md` | 5 curated color presets. | Enforces aesthetic constraints by forbidding custom hex codes [README.md:78-78](). |
| `references/components.md` | UI Primitives library. | Catalog of typography, icons, and specialized UI components [README.md:76-76](). |
| `references/checklist.md` | Quality Assurance tiers. | P0-P3 priority list for the agent to verify output quality [README.md:79-79](). |

Sources: [README.md:67-80]()

## Core Technical Components

The generated PPTs rely on three internal sub-systems embedded within the `template.html` file.

**Presentation Engine Components**
```mermaid
graph LR
    subgraph "assets/template.html"
        direction TB
        subgraph "Visual Layer"
            WebGL["WebGL Backgrounds"]
            CSS_Engine["CSS Layout Engine"]
        end
        subgraph "Logic Layer"
            Nav_JS["Navigation & State"]
        end
    end

    subgraph "Code Entities"
        FragmentShaders["Holographic/Spiral Shaders"]
        LayoutAPI[".frame / .grid-2-8-4 / .h-hero"]
        KeyEvents["go(n) / wheelAcc / ESC Index"]
    end

    WebGL --- FragmentShaders
    CSS_Engine --- LayoutAPI
    Nav_JS --- KeyEvents
```
Sources: [README.md:11-18](), [assets/template.html:1-100]()

## Navigation to Child Pages

For detailed documentation on specific areas of the `guizang-ppt-skill`, please refer to the following sections:

*   **[Getting Started & Installation](#1.1)**: Learn how to install the skill into `~/.claude/skills/magazine-web-ppt` and trigger it using natural language.
*   **[Core Design Philosophy](#1.2)**: Understand the "Electronic Ink" aesthetic and the mandatory design constraints that ensure high-quality output.
*   **[The SKILL.md Workflow](#2)**: A deep dive into the 6-step agent process, from requirement clarification to final iteration.
*   **[Template Engine (assets/template.html)](#3)**: Technical details of `assets/template.html`, including the CSS Grid system, WebGL shaders, and Javascript navigation.
*   **[Reference Library](#4)**: Documentation for the layouts, theme presets, and components used to build slides.

---
Sources: [README.md:1-121](), [README.en.md:1-120]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page provides a comprehensive guide for setting up the **Magazine Web PPT** skill within a Claude Code environment. It covers installation, triggering mechanisms, and a high-level overview of the 6-step architectural workflow used to generate "Electronic Magazine × Electronic Ink" style presentations.

## Purpose and Scope

The `guizang-ppt-skill` is designed to transform Claude Code into an expert slide designer capable of generating single-file HTML presentations [README.md:1-5](). Unlike traditional presentation software, this skill enforces a strict aesthetic inspired by *Monocle* magazine, utilizing WebGL backgrounds, sophisticated typography hierarchies, and constrained layout skeletons [SKILL.md:10-20]().

## Installation Guide

The skill is designed to reside in the standard Claude Code skills directory (`~/.claude/skills/`).

### Recommended Installation (via AI Agent)
The most efficient way to install the skill is to provide the following instructions directly to Claude Code or any agent with shell access:

> "Help me install the `guizang-ppt-skill`. Please follow these steps:
> 1. Ensure the `~/.claude/skills/` directory exists.
> 2. Execute `git clone https://github.com/op7418/guizang-ppt-skill.git ~/.claude/skills/magazine-web-ppt`
> 3. Verify that `SKILL.md`, `assets/`, and `references/` exist in that directory."
> [README.md:28-35]()

### Manual Installation
Alternatively, run the following command in your terminal:
```bash
git clone https://github.com/op7418/guizang-ppt-skill.git ~/.claude/skills/magazine-web-ppt
```
[README.md:39-43]()

## Triggering the Skill

Once installed, Claude Code automatically indexes the `SKILL.md` file. The skill is triggered by natural language phrases associated with its core identity:

| Language | Trigger Phrases |
| :--- | :--- |
| **Chinese** | "帮我做一份杂志风 PPT", "electronic ink 风格演讲 slides" |
| **English** | "generate a horizontal swipe deck", "editorial magazine style presentation" |

Sources: [README.md:45-53](), [SKILL.md:1-4]()

## High-Level Workflow (The 6-Step Process)

The skill operates through a structured 6-step workflow to ensure visual consistency and technical validity.

### Workflow Architecture: Natural Language to Code Entity
The following diagram maps the conceptual workflow steps to the specific files and code entities involved in the generation process.

**Workflow Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (User Interaction)"
        A["Step 1: Requirement Clarification"] -- "6-Question Checklist" --> B["Step 2: Template Initialization"]
    end

    subgraph "Code Entity Space (File System & Logic)"
        B -- "cp assets/template.html" --> C["index.html (Target)"]
        C -- "Select Theme" --> D["references/themes.md"]
        D -- "Update :root" --> E["Step 3: Content Population"]
        E -- "Copy Skeletons" --> F["references/layouts.md"]
        F -- "Class Pre-flight" --> G["template.html <style>"]
    end

    subgraph "Validation & Output"
        G -- "P0-P3 Check" --> H["references/checklist.md"]
        H -- "open command" --> I["Browser Preview"]
    end
```
Sources: [README.md:54-65](), [SKILL.md:34-35](), [SKILL.md:128-130]()

### Step-by-Step Breakdown

| Step | Action | Key Entities / Functions |
| :--- | :--- | :--- |
| **1. Clarification** | Align on audience, duration, and imagery. | Narrative Arc Template [SKILL.md:36-67]() |
| **2. Initialization** | Copy `template.html` to the project directory. | `mkdir -p images`, `cp template.html` [SKILL.md:84-91]() |
| **3. Customization** | Select one of 5 theme presets and update CSS variables. | `:root` vars in `themes.md` [SKILL.md:105-121]() |
| **4. Population** | Insert content using 10 layout skeletons. | `references/layouts.md`, `references/components.md` [SKILL.md:158-175]() |
| **5. Self-Inspection** | Validate against the P0–P3 quality checklist. | `references/checklist.md` [SKILL.md:193-195]() |
| **6. Preview** | Open the generated file in a local browser. | `open index.html` [SKILL.md:207-213]() |

## System Data Flow

The data flow within the skill moves from static reference definitions into a dynamic, single-file HTML output.

**Technical Data Flow Diagram**
```mermaid
flowchart LR
    subgraph "Input Assets"
        T["assets/template.html"]
        L["references/layouts.md"]
        TH["references/themes.md"]
    end

    subgraph "Processing Logic"
        PF["Class Pre-flight Check"]
        TR["Theme Rhythm Planning"]
    end

    subgraph "Final Entity"
        O["index.html"]
    end

    T -- "Provides CSS/JS Engine" --> O
    TH -- "Injects --ink/--paper vars" --> O
    L -- "Provides <section> DOM" --> PF
    PF -- "Validates against <style>" --> O
    TR -- "Sets hero/light/dark classes" --> O
```
Sources: [SKILL.md:128-146](), [SKILL.md:84-95](), [README.md:67-80]()

### Key Implementation Details
*   **Theme Constraints**: Custom hex values are strictly forbidden to maintain aesthetic integrity. Users must choose from the 5 presets defined in `references/themes.md` [SKILL.md:105-107]().
*   **Class Pre-flight**: Before writing any HTML, the system must read the `<style>` block of the target `index.html` to ensure layout classes (e.g., `.grid-2-7-5`, `.h-hero`) are defined [SKILL.md:130-143]().
*   **Image Management**: Images are stored in a relative `images/` folder and must follow the `{page}-{description}.{ext}` naming convention [SKILL.md:69-81]().

Sources: [SKILL.md:105-143](), [SKILL.md:69-81]()

---

# Page: Core Design Philosophy

# Core Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page documents the foundational aesthetic and structural principles of the `guizang-ppt-skill`. It explains the "Electronic Magazine × Electronic Ink" vision, the technical enforcement of design constraints, and the transition from natural language requirements to a high-fidelity web-based presentation.

## The Aesthetic: Electronic Magazine × Electronic Ink

The system is designed to produce presentations that feel like a digital edition of *Monocle* magazine rather than a traditional corporate slide deck. This is achieved through a specific "Electronic Ink" (e-ink) aesthetic characterized by high-contrast typography, disciplined whitespace, and a specialized font hierarchy [SKILL.md:10-19]().

### Visual Pillars
1.  **Three-Tier Type System**: 
    *   **Serif**: Headlines (`Noto Serif SC`, `Playfair Display`) for authority and editorial feel.
    *   **Sans-Serif**: Body text (`Noto Sans SC`, `Inter`) for readability.
    *   **Monospace**: Metadata (`IBM Plex Mono`) for technical or auxiliary details [SKILL.md:14-14]().
2.  **Dynamic WebGL Backgrounds**: Fluid, dispersion, or contour-line shaders that appear prominently on "Hero" slides but remain restrained on content-heavy slides [README.md:98-98](), [SKILL.md:13-13]().
3.  **Horizontal Editorial Flow**: Navigation mimics a physical magazine layout using horizontal swipes and page-dot indicators [README.md:15-15]().

**Sources:** [README.md:11-18](), [SKILL.md:10-19]()

---

## The 6 Guiding Design Principles

The system follows six core principles to maintain visual integrity across AI-generated content:

| Principle | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Restraint over Showmanship** | WebGL effects are limited to "Hero" slides to prevent visual fatigue. | Controlled via `.hero` class in `template.html` [README.md:98-98](). |
| **Structure over Decoration** | Hierarchy is created through typography and grid whitespace, not shadows or floating cards. | No CSS `box-shadow` or `border-radius` on cards [README.md:99-99](). |
| **Images as First-Class Citizens** | Images must maintain integrity; they are cropped only from the bottom. | Enforced by `frame-img` class rules [README.md:100-100](). |
| **Rhythm via Hero Slides** | Alternating between "Hero" and "Content" slides to maintain engagement. | 1 Hero slide every 3-4 content slides [SKILL.md:154-154](). |
| **Consistent Terminology** | Avoid mixed-language translations for technical concepts (e.g., "Skills" stays "Skills"). | Enforced during content generation [README.md:101-101](). |
| **Constraints over Choice** | Users cannot choose custom colors; they must select from 5 curated presets. | Defined in `themes.md` [README.md:84-84](). |

**Sources:** [README.md:96-102](), [SKILL.md:144-156]()

---

## Enforced Constraints vs. Freedom

The `guizang-ppt-skill` intentionally limits user and AI freedom to ensure a professional result. 

### Theme Enforcement
The system forbids custom Hex values. AI agents must replace specific `:root` variables in `template.html` with one of the 5 predefined blocks from `references/themes.md` [SKILL.md:105-127]().

### Layout Skeletons
Instead of generating free-form HTML, the AI must select from 10 "Layout Skeletons" defined in `references/layouts.md`. This ensures that the generated DOM structure matches the complex CSS grid system defined in the `template.html` `<style>` block [SKILL.md:158-175]().

**Sources:** [README.md:82-94](), [SKILL.md:105-127](), [SKILL.md:158-175]()

---

## System Architecture: Natural Language to Code Entity

The following diagrams illustrate how user intent is translated into the technical components of the repository.

### Mapping Concepts to Code Entities
This diagram bridges the "Natural Language Space" (what the user wants) to the "Code Entity Space" (the files and classes used).

**Concept Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Make it look like a tech keynote'"]
        B["'Add a process flow'"]
        C["'Change the mood to dark'"]
    end

    subgraph "Code Entity Space"
        A -->|Select Theme| T["themes.md: Indigo Porcelain preset"]
        T -->|Update :root| TH["template.html: --ink, --paper vars"]
        
        B -->|Select Layout| L["layouts.md: Layout 6 (Pipeline)"]
        L -->|Insert Classes| LC["template.html: .pipeline, .step"]
        
        C -->|Set Rhythm| R["SKILL.md: Step 3.0.5 Rhythm Planning"]
        R -->|Apply Class| RC["template.html: section.slide.dark"]
    end
```
**Sources:** [SKILL.md:118-121](), [SKILL.md:144-146](), [SKILL.md:169-169]()

### Implementation Data Flow
This diagram shows how the AI agent processes the core files to generate the final `index.html`.

**Data Flow Diagram**
```mermaid
graph LR
    subgraph "Source Assets"
        Seed["assets/template.html"]
        Themes["references/themes.md"]
        Layouts["references/layouts.md"]
    end

    subgraph "AI Agent Logic (SKILL.md)"
        Step2["Step 2: Initialize index.html"]
        Step3["Step 3: Content Population"]
        Preflight["3.0 Pre-flight Check"]
    end

    Seed --> Step2
    Themes -->|Inject :root| Step2
    
    Step2 --> Preflight
    Preflight -->|Verify Classes| Layouts
    
    Layouts -->|Copy Skeletons| Step3
    Step3 -->|Final Render| Output["project/index.html"]
```
**Sources:** [SKILL.md:84-94](), [SKILL.md:128-143](), [SKILL.md:158-160]()

---

## Technical Implementation Details

### The Pre-flight Mechanism
The most critical technical step is the **Class Pre-flight** [SKILL.md:130-143](). Because the CSS layout engine is contained within the `<style>` block of `template.html`, the AI must read the CSS definitions before attempting to use classes like `.grid-2-7-5` or `.h-hero`. If a class is missing in the local `index.html`, the AI is instructed to patch the `<style>` block rather than using inline styles [SKILL.md:138-139]().

### Theme Rhythm Rules
The system enforces a "Rhythm" to prevent visual monotony. This is implemented via the `section` class hierarchy:
*   **Hero Transition**: Slides marked with `class="slide hero dark"` or `class="slide hero light"` trigger the WebGL background visibility via the `go(n)` function in the JS navigation system [SKILL.md:144-156]().
*   **Alternation**: The system forbids more than 3 consecutive slides of the same theme type [SKILL.md:151-151]().

**Sources:** [SKILL.md:130-156](), [README.md:98-101]()

---

# Page: The SKILL.md Workflow

# The SKILL.md Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page provides a high-level overview of the 6-step AI agent workflow used to generate "Electronic Magazine × Electronic Ink" style presentations. The workflow is designed to ensure visual consistency, technical stability, and a high-quality narrative arc by moving from requirement alignment to template initialization and finally to content population.

The workflow is defined in the primary skill instruction file [SKILL.md:34-220]().

## Workflow Overview

The process follows a linear progression from abstract ideas to a functional, single-file HTML presentation.

```mermaid
graph TD
    Step1["Step 1: Clarification"] -->|6-Question Checklist| Step2["Step 2: Initialization"]
    Step2 -->|Copy template.html| Step3["Step 3: Content Population"]
    Step3 -->|Layout Skeletons| Step4["Step 4: Self-Inspection"]
    Step4 -->|P0-P3 Checklist| Step5["Step 5: Preview"]
    Step5 -->|Browser View| Step6["Step 6: Iteration"]
    Step6 -->|Fine-tuning| Step3
```

Sources: [SKILL.md:34-67](), [README.md:54-65]()

---

## Step 1: Requirement Clarification
Before generating any code, the agent must align with the user on six key dimensions: audience, duration, materials, images, theme, and constraints [SKILL.md:42-52](). If an outline is missing, the agent uses a "Narrative Arc" template (Hook → Context → Core → Shift → Takeaway) to structure the deck [SKILL.md:53-67]().

For details on the 6-question checklist and image naming conventions, see [Step 1: Requirement Clarification](#2.1).

Sources: [SKILL.md:36-83]()

---

## Step 2: Template Initialization & Theme Selection
The technical phase begins by creating a project directory and copying the seed file `assets/template.html` to `index.html` [SKILL.md:84-93](). The agent must immediately replace the `[必填]` (Mandatory) title placeholder to prevent display errors in the browser tab [SKILL.md:95-103]().

During this step, one of five preset themes (e.g., Ink Classic, Indigo Porcelain) is selected from `references/themes.md` [SKILL.md:105-116](). Custom hex values are strictly forbidden to maintain the aesthetic integrity of the "Electronic Ink" style [SKILL.md:123-127]().

For details on file setup and CSS variable replacement, see [Step 2: Template Initialization & Theme Selection](#2.2).

Sources: [SKILL.md:84-127](), [README.md:82-95]()

---

## Step 3: Content Population & Pre-flight Checks
This is the most critical technical step. Before writing slide content, the agent performs a **Pre-flight Check** [SKILL.md:130-143](). It must verify that the required CSS classes (e.g., `.h-hero`, `.grid-2-7-5`, `.stat-card`) are defined in the `<style>` block of the local `index.html` file.

Content is then populated using the 10 layout skeletons from `references/layouts.md` [SKILL.md:158-175](). The agent must also plan the "Theme Rhythm," ensuring a balanced alternation between `light`, `dark`, and `hero` slides to prevent visual fatigue [SKILL.md:144-157]().

For details on pre-flight verification and layout selection, see [Step 3: Content Population & Pre-flight Checks](#2.3).

Sources: [SKILL.md:128-192](), [README.md:111-114]()

---

## Steps 4–6: Self-Inspection, Preview & Iteration
Once the HTML is generated, the agent performs a self-audit against `references/checklist.md`. This checklist prioritizes issues from P0 (blockers like missing fonts or emoji usage) to P3 (minor polish) [SKILL.md:193-206]().

Finally, the user previews the file locally. Any adjustments to spacing, font sizes, or image heights are handled via `inline styles` in the HTML, allowing for rapid iteration without breaking the core CSS framework [SKILL.md:217-219]().

For details on the quality checklist and iteration techniques, see [Steps 4–6: Self-Inspection, Preview & Iteration](#2.4).

Sources: [SKILL.md:193-220](), [README.md:61-63]()

---

## Workflow Data Flow: From Concept to Entity

The following diagram illustrates how natural language requirements are transformed into specific code entities within the `index.html` file throughout the workflow.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["User Requirements"]
        ThemeName["Theme Name (e.g. Dune)"]
        LayoutType["Layout Choice (e.g. Pipeline)"]
    end

    subgraph "Code Entity Space (index.html)"
        TitleTag["<title> Tag"]
        RootVars[":root { --ink, --paper }"]
        MainDeck["main#deck"]
        SlideSection["section.slide.light/dark"]
        ComponentClasses[".stat-card, .pipeline, .h-hero"]
    end

    Req -->|Step 2.1| TitleTag
    ThemeName -->|Step 2.2| RootVars
    LayoutType -->|Step 3.1| SlideSection
    SlideSection -->|Step 3.0| ComponentClasses
    MainDeck -->|Contains| SlideSection
```

Sources: [SKILL.md:95-103](), [SKILL.md:119-122](), [SKILL.md:130-143](), [SKILL.md:158-175]()

---

# Page: Step 1: Requirement Clarification

# Step 1: Requirement Clarification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)

</details>



This stage is the most critical phase of the `magazine-web-ppt` skill workflow. Before generating any HTML or CSS, the system must align with the user on structural, aesthetic, and logistical constraints. Failure to perform this step often leads to high refactoring costs in Step 3 due to misaligned content density or incorrect layout choices.

Sources: [SKILL.md:36-40]()

## The 6-Question Clarification Checklist

If a user provides a vague prompt (e.g., "Make me a PPT about AI"), the system must use the following checklist to align expectations. This data informs the language style, page count, and theme selection.

| # | Question | Purpose | Technical Impact |
|---|---|---|---|
| 1 | **Target Audience & Context** | Determine language depth and tone. | Influences typography hierarchy choices. |
| 2 | **Duration/Length** | Estimate slide count (15m ≈ 10 slides, 30m ≈ 20 slides). | Determines the scope of the `index.html` file. |
| 3 | **Source Materials** | Identify existing documents or data. | Reduces hallucinations; provides raw text for layouts. |
| 4 | **Image Assets** | Confirm availability and location. | Triggers image naming/folder convention rules. |
| 5 | **Theme Selection** | Choose from 5 presets in `references/themes.md`. | Determines the `:root` CSS variables in the template. |
| 6 | **Hard Constraints** | Identify "must-have" data or "must-avoid" topics. | Prevents iterative rework of content blocks. |

Sources: [SKILL.md:42-51]()

## Narrative Arc & Outline Construction

For users without a predefined outline, the skill applies a "Narrative Arc" template. This structure ensures a rhythmic flow between high-impact "Hero" slides and information-dense content slides.

### The Template Structure
- **Hook (1 Slide):** Uses `hero dark` or `hero light` with `Layout 1` or `Layout 7`.
- **Context (1-2 Slides):** Introduces the speaker or background.
- **Core (3-5 Slides):** Detailed content using Layouts 4, 5, 6, 9, or 10.
- **Shift (1 Slide):** A pivot point or new perspective.
- **Takeaway (1-2 Slides):** Summary, quotes, or calls to action.

### Narrative to Code Mapping
The following diagram illustrates how the conceptual Narrative Arc is mapped to specific technical entities within the codebase.

**Diagram: Narrative Arc to Technical Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["User Topic"] --> B["Narrative Arc Planning"]
        B --> B1["Hook/Opening"]
        B --> B2["Core Content"]
        B3["Closing/CTA"]
    end

    subgraph "Code Entity Space (System Implementation)"
        B1 --> C["Layout 1: Hero Cover"]
        B1 --> D["Layout 2: Act Divider"]
        B2 --> E["Layout 6: Pipeline"]
        B2 --> F["Layout 10: Lead Image"]
        B3 --> G["Layout 8: Big Quote"]
        
        C & D & E & F & G --> H["index.html (deck)"]
        H --> I["section.slide"]
    end

    style C stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
Sources: [SKILL.md:53-67](), [references/layouts.md:160-174]()

## Image Conventions and Asset Management

The system enforces strict conventions for image handling to ensure that the generated HTML remains portable and that the visual engine (which uses `object-fit: cover` and specific aspect ratios) functions correctly.

### 1. Folder Structure
Images must be stored in a sibling directory to the HTML file:
`Project/ppt/images/`

### 2. Naming Convention
Files must follow the pattern: `{PageNumber}-{SemanticDescription}.{ext}`
*   Example: `01-cover.jpg`, `03-architecture.png`.
*   **Zero-padding** is mandatory for correct sorting.

### 3. Specification Requirements
- **Width:** ≥ 1600px to prevent blurring on high-DPI displays.
- **Formats:** JPG for photographs; PNG for UI screenshots or transparent assets.
- **Total Size:** Recommended < 10MB for smooth navigation performance.

### 4. Implementation Logic
The system should communicate to the user that if images are missing, "Placeholder Color Blocks" will be used initially. However, layouts like `Layout 4` (Quote + Image) and `Layout 10` (Lead Image) cannot be visually validated without actual assets.

**Diagram: Image Asset Flow**
```mermaid
graph LR
    subgraph "User Environment"
        U["User Image Files"] -- "Manual Copy" --> Dir["/images/ folder"]
    end

    subgraph "Code Implementation (SKILL.md / index.html)"
        Dir --> Path["Relative Path: images/01-cover.jpg"]
        Path --> Tag["img.frame-img"]
        Tag --> CSS[".frame-img { object-fit: cover }"]
    end

    U -- "Rename" --> Conv["01-name.jpg"]
    Conv --> Path
```

Sources: [SKILL.md:69-82](), [references/components.md:180-190]()

---

# Page: Step 2: Template Initialization & Theme Selection

# Step 2: Template Initialization & Theme Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/themes.md](references/themes.md)

</details>



This step focuses on transitioning from the conceptual outline to a technical foundation. It involves initializing the project structure using the seed template and applying a constrained visual identity through one of five predefined themes.

## 1. Template Initialization

The initialization process transforms the `assets/template.html` seed file into a functional project index. This file contains the complete CSS layout engine, WebGL background sub-system, and navigation logic required for the "Electronic Magazine" aesthetic [SKILL.md:93-94]().

### 1.1 Project Structure Setup
The AI agent must create a specific directory structure to ensure relative paths for images and assets function correctly [SKILL.md:86-91]().

| Action | Command / Path | Purpose |
| :--- | :--- | :--- |
| **Create Directory** | `mkdir -p "project/path/ppt/images"` | Prepares the image asset folder [SKILL.md:89](). |
| **Copy Seed** | `cp "assets/template.html" "project/path/ppt/index.html"` | Initializes the deck from the master template [SKILL.md:90](). |

### 1.2 Mandatory Placeholder Replacement
Upon copying, the agent must immediately replace the mandatory `<title>` placeholder to prevent unprofessional browser tab labels [SKILL.md:97-101]().

*   **Target**: `<title>[必填] 替换为 PPT 标题 · Deck Title</title>` [SKILL.md:101]().
*   **Requirement**: Must be replaced with the actual deck title (e.g., `New Way of Working · Luke Wroblewski`) [SKILL.md:101]().
*   **Verification**: The agent is instructed to `grep` for "[必填]" to ensure no placeholders remain [SKILL.md:103]().

### Implementation Data Flow: Initialization
The following diagram illustrates the transition from the repository assets to a localized project instance.

**Template Deployment Flow**
```mermaid
graph TD
    subgraph "Repository Space"
        A["assets/template.html"]
        B["references/themes.md"]
    end

    subgraph "Project Instance (Code Entity Space)"
        C["index.html (Local Copy)"]
        D["images/ folder"]
    end

    A -- "cp command" --> C
    C -- "Replace [必填]" --> C
    B -- "Extract :root CSS" --> C
    D -- "Store 01-cover.jpg, etc." --> C

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
**Sources:** [SKILL.md:86-103](), [SKILL.md:73-75]()

---

## 2. Theme Selection & CSS Injection

The system enforces a strict "No Custom Hex" policy to maintain the "Electronic Ink" aesthetic. Custom hex values are forbidden because they often break the sophisticated contrast ratios required for the magazine style [SKILL.md:107-108]().

### 2.1 The 5 Theme Presets
Themes are selected based on the content's tone or user preference [references/themes.md:9-10]().

| Theme | Tone | Best Use Case |
| :--- | :--- | :--- |
| **Ink Classic** | Warm Rice + Ink Black | General business, Monocle-style [references/themes.md:17-20]() |
| **Indigo Porcelain** | Porcelain White + Deep Indigo | Tech, Research, Engineering [references/themes.md:33-36]() |
| **Forest Ink** | Ivory + Forest Green | Sustainability, Culture, National Geographic style [references/themes.md:49-52]() |
| **Kraft Paper** | Warm Beige + Deep Brown | Humanities, Literature, Independent Zines [references/themes.md:65-68]() |
| **Dune** | Sand + Charcoal Grey | Art, Fashion, Gallery brochures [references/themes.md:81-84]() |

### 2.2 Technical Injection Process
The agent does not modify individual element colors. Instead, it performs a bulk replacement of the `:root` CSS variable block [references/themes.md:11-13]().

1.  **Locate**: Find the `:root` block in the `<style>` section of the newly created `index.html` [references/themes.md:10-11]().
2.  **Replace**: Overwrite the specific lines marked with "主题色" (Theme Color) comments [SKILL.md:120]().
3.  **Variables**: The replacement involves exactly six CSS custom properties:
    *   `--ink`: The primary text and line color [references/themes.md:23]().
    *   `--ink-rgb`: RGB components for transparency effects [references/themes.md:24]().
    *   `--paper`: The primary background color [references/themes.md:25]().
    *   `--paper-rgb`: RGB components for background overlays [references/themes.md:26]().
    *   `--paper-tint`: A slightly darker/lighter variant for UI elements [references/themes.md:27]().
    *   `--ink-tint`: A softer variant of the ink color [references/themes.md:28]().

### 2.3 Hard Rules for Themes
*   **Single Theme**: Only one theme per deck; mixing themes is strictly prohibited [references/themes.md:111]().
*   **No Mixing**: Do not take `--ink` from one theme and `--paper` from another [references/themes.md:118]().
*   **Standard Shaders**: The WebGL shaders (Titanium Dispersion / Silver Flow) are designed to work with all 5 presets without modification [references/themes.md:112]().

### Mapping Natural Language to CSS Entities
This diagram shows how a user's choice of a "Tech" theme maps to specific code variables within the `index.html`.

**Theme Mapping Logic**
```mermaid
graph LR
    subgraph "Natural Language Choice"
        Choice["'I want a tech/research look'"]
    end

    subgraph "Theme Engine (references/themes.md)"
        IP["Indigo Porcelain Preset"]
    end

    subgraph "CSS Variables (index.html :root)"
        V1["--ink: #0a1f3d"]
        V2["--paper: #f1f3f5"]
        V3["--paper-tint: #e4e8ec"]
    end

    Choice -- "Selection" --> IP
    IP -- "Property Injection" --> V1
    IP -- "Property Injection" --> V2
    IP -- "Property Injection" --> V3
```
**Sources:** [references/themes.md:33-45](), [SKILL.md:107-121]()

**Sources:**
- [SKILL.md:73-121]()
- [references/themes.md:1-123]()

---

# Page: Step 3: Content Population & Pre-flight Checks

# Step 3: Content Population & Pre-flight Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/layouts.md](references/layouts.md)

</details>



This phase covers the transition from a blank template to a structured, high-fidelity presentation. It focuses on the mandatory **Pre-flight Check** (verifying CSS availability), planning the **Theme Rhythm** to ensure visual variety, selecting appropriate **Layout Skeletons**, and adhering to strict **Image Aspect Ratio** rules to prevent layout breakage.

## 3.0 Pre-flight: Class Verification

Before generating any slide content, the agent must verify that the required CSS classes exist within the `assets/template.html` file. This prevents "silent failures" where a slide is written with complex layout classes (e.g., `.stat-card` or `.grid-2-7-5`) that have no corresponding definition in the `<style>` block, causing the browser to fall back to unstyled, broken layouts.

### Implementation Logic
1.  **Read the Template**: Access `assets/template.html` and scan the `<style>` block [SKILL.md:130-136]().
2.  **Compare with Layouts**: Cross-reference the classes used in `references/layouts.md` with those found in the template [references/layouts.md:9-11]().
3.  **No Invention**: Do not invent new class names. If a visual adjustment is needed that isn't in the template, use inline `style="..."` [SKILL.md:139-140]().

### Pre-flight Checklist Table
The following classes are critical for the "Electronic Magazine" aesthetic and must be confirmed:

| Category | Essential Classes |
| :--- | :--- |
| **Typography** | `h-hero`, `h-xl`, `h-sub`, `lead`, `kicker`, `meta-row` |
| **Grids** | `grid-2-7-5`, `grid-2-8-4`, `grid-3-3`, `grid-6`, `grid-3`, `grid-4` |
| **Components** | `stat-card`, `pipeline`, `step`, `frame`, `frame-img`, `callout` |
| **Metadata** | `chrome`, `foot` |

**Sources:** [SKILL.md:130-142](), [references/layouts.md:9-14]()

---

## 3.1 Theme Rhythm Planning

Visual fatigue is avoided by alternating between `light` and `dark` themes. The system uses a dual-canvas WebGL background; the `go(n)` function in `template.html` toggles visibility based on these classes [SKILL.md:144-147]().

### Rhythm Hard Rules
- **No Stacking**: Never use the same theme class for more than 3 consecutive slides [SKILL.md:150-151]().
- **Hero Requirement**: Decks longer than 8 slides must include at least one `hero dark` and one `hero light` slide [SKILL.md:152-153]().
- **Breathing Space**: Insert a `hero` slide (Cover, Divider, or Big Quote) every 3-4 slides to create a "reset" for the viewer [SKILL.md:155-156]().

### Theme-Layout Mapping
| Layout | Default Theme | Purpose |
| :--- | :--- | :--- |
| **1. Hero Cover** | `hero dark` | High-impact opening [references/layouts.md:92]() |
| **2. Act Divider** | `hero dark/light` | Alternating for rhythm [references/layouts.md:93]() |
| **3. Big Numbers** | `light` | Clarity for data [references/layouts.md:94]() |
| **4. Left Text/Right Image** | `light/dark` | Main narrative flow [references/layouts.md:95]() |
| **8. Big Quote** | `dark` | Emphasis and "takeaway" [references/layouts.md:99]() |

**Sources:** [SKILL.md:144-156](), [references/layouts.md:84-108]()

---

## 3.2 Layout Selection & Skeletons

The codebase provides 10 pre-defined layout skeletons in `references/layouts.md`. These should be treated as copy-paste components rather than starting from scratch.

### Layout Workflow Diagram
This diagram shows how the system maps Natural Language requirements to specific Code Entities (Layouts).

"Natural Language to Code Layout Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Requirement"]
        DataPoint["'Show me the numbers'"]
        Process["'How it works'"]
        Contrast["'Old vs New'"]
        Impact["'A powerful quote'"]
    end

    subgraph "Code Entity Space (references/layouts.md)"
        L3["Layout 3: Big Numbers Grid (.stat-card)"]
        L6["Layout 6: Pipeline (.pipeline)"]
        L9["Layout 9: Comparison (.grid-2)"]
        L8["Layout 8: Big Quote (.h-hero)"]
    end

    UserReq --> DataPoint
    UserReq --> Process
    UserReq --> Contrast
    UserReq --> Impact

    DataPoint -.-> L3
    Process -.-> L6
    Contrast -.-> L9
    Impact -.-> L8
```
**Sources:** [references/layouts.md:161-173]()

---

## 3.3 Image Constraints & Aspect Ratios

Images must follow strict sizing rules to prevent them from "breaking" the grid or being obscured by the browser's UI/Navigation dots.

### Aspect Ratio Rules
| Scene | Recommended Ratio | Implementation |
| :--- | :--- | :--- |
| **Main Image (Side-by-side)** | 16:10 or 4:3 | `aspect-ratio: 16/10; max-height: 54vh` |
| **Image Grid** | Uniform | **Fixed `height: 26vh`** (No aspect-ratio) |
| **Hero Visual** | 16:9 | `aspect-ratio: 16/9; max-height: 64vh` |
| **Small Illustration** | 3:2 | `aspect-ratio: 3/2; max-width: 30vw` |

### Positioning Architecture
To ensure images do not "stack" at the bottom of the page (where they are covered by the `.foot` metadata bar or navigation dots), the system uses a specific Grid-to-Flex hierarchy.

"Image Positioning Data Flow"
```mermaid
graph LR
    subgraph "DOM Structure (template.html)"
        Section["section.slide"]
        Frame["div.frame.grid-2-7-5"]
        LeftCol["div (Content)"]
        RightCol["figure.frame-img"]
    end

    subgraph "CSS Constraints"
        GridAlign["align-items: start"]
        ImgFit["object-fit: cover"]
        PosTop["object-position: top center"]
    end

    Section --> Frame
    Frame --> LeftCol
    Frame --> RightCol
    
    GridAlign -- "Applied to" --> Frame
    ImgFit -- "Applied to" --> RightCol
    PosTop -- "Prevents cropping heads" --> RightCol
```

**Sources:** [SKILL.md:177-191](), [references/layouts.md:15-41]()

---

## 3.4 Summary Checklist for Step 3
1. **Grep Check**: `grep "[必填]"` to ensure all title placeholders are replaced [SKILL.md:103]().
2. **Pre-flight**: Confirm all layout classes exist in the `template.html` `<style>` block [SKILL.md:136-137]().
3. **Rhythm Check**: `grep 'class="slide'` on the final file to verify `light/dark` alternation [SKILL.md:156]().
4. **Asset Paths**: Ensure images are referenced as `images/filename.ext` [SKILL.md:215]().

**Sources:** [SKILL.md:103-156](), [references/layouts.md:1-125]()

---

# Page: Steps 4–6: Self-Inspection, Preview & Iteration

# Steps 4–6: Self-Inspection, Preview & Iteration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/checklist.md](references/checklist.md)

</details>



This stage of the workflow ensures the generated deck meets the "Electronic Magazine × Electronic Ink" aesthetic standards and technical requirements. It transitions from the content population phase into a rigorous quality assurance loop, utilizing a tiered priority checklist to identify visual and structural defects before final delivery.

### 4.1 Tiered Self-Inspection (The Quality Checklist)

The self-inspection process is governed by `references/checklist.md`, which categorizes potential issues into four priority tiers (P0–P3). This phase is critical because the AI agent must verify that the CSS classes used in the layout skeletons are actually defined within the current file's `<style>` block.

#### P0: Critical Blockers
These issues directly break the layout or the core aesthetic:
*   **Class Pre-flight**: Ensuring classes like `.h-hero`, `.grid-2-7-5`, and `.stat-card` exist in the `template.html` copy [references/checklist.md:11-22]().
*   **No Emojis**: Replacing standard emojis with Lucide icons (e.g., `<i data-lucide="target"></i>`) to maintain a professional editorial tone [references/checklist.md:23-37]().
*   **Image Integrity**: Enforcing fixed heights (e.g., `26vh`) and `object-fit: cover` for grids instead of `aspect-ratio`, which can cause container overflows [references/checklist.md:39-60]().
*   **Theme Rhythm**: Verifying that the deck isn't "washed out" by ensuring a mix of `light`, `dark`, `hero light`, and `hero dark` slides. Continuous 3-page stretches of the same theme are forbidden [references/checklist.md:73-88]().

#### P1–P3: Polish and Operations
*   **Typography Hierarchy (P1)**: Enforcing Serif fonts for headings (`.h-hero`, `.h-xl`) and Sans-serif for body text [references/checklist.md:110-117]().
*   **Visual Polish (P2)**: Adjusting WebGL mask opacities (e.g., 12-15% for dark hero vs 92-95% for content pages) to balance background visibility with text readability [references/checklist.md:177-183]().
*   **Operational Details (P3)**: Using relative paths for images and hardcoding static page numbers in the `.chrome` metadata bar [references/checklist.md:209-216]().

**Sources:** [SKILL.md:193-206](), [references/checklist.md:1-225]()

### 4.2 Local Browser Preview

The system is designed to run as a standalone static HTML file. Previewing does not require a local web server, as all dependencies (fonts, icons, scripts) are loaded via CDN, and images are referenced via relative paths.

| Action | Command / Method | Purpose |
| :--- | :--- | :--- |
| **Open File** | `open "path/to/index.html"` | Launches the deck in the default browser (macOS) [SKILL.md:211-213](). |
| **Verify Images** | Relative path check | Ensures `images/xxx.png` resolves correctly [SKILL.md:215](). |
| **Test Navigation** | Keyboard / Scroll / Dots | Validates the `go(n)` function and event listeners [references/checklist.md:218-219](). |

**Sources:** [SKILL.md:207-215](), [references/checklist.md:218-219]()

### 4.3 The Iteration Loop

The final step involves fine-tuning the deck based on visual feedback. Because the CSS is highly parameterized using CSS Variables and viewport units (`vw`, `vh`), most adjustments are performed via inline styles on specific elements rather than modifying the global stylesheet.

#### Common Iteration Targets
1.  **Heading Scale**: If a Chinese heading wraps awkwardly (1 character per line), the `font-size` is reduced (e.g., from `10vw` to `7.2vw`) or `white-space: nowrap` is applied [references/checklist.md:98-108]().
2.  **Layout Spacing**: Adjusting `gap: Zvh` or `height: Yvh` on grid containers to prevent content from being obscured by the `.foot` metadata bar or navigation dots [SKILL.md:218-219](), [references/checklist.md:119-128]().
3.  **Image Alignment**: Moving away from `align-self: end` (which fails if parent classes are missing) to flex-box configurations like `justify-content: space-between` on text columns to create a "bottom-aligned" look [references/checklist.md:119-129]().

### 4.4 Logic Flow: Inspection to Iteration

The following diagram illustrates how the system transitions from raw content to a polished deck through the inspection and iteration gates.

**Logic Gate: Inspection & Iteration Flow**
```mermaid
graph TD
    subgraph "Step 4: Self-Inspection"
        S4["Start Checklist"] --> P0{"P0 Blockers?"}
        P0 -- "Yes" --> FIX_P0["Fix Classes/Images/Themes"]
        FIX_P0 --> P0
        P0 -- "No" --> P1_P3["Check P1-P3 (Typography/Rhythm)"]
    end

    subgraph "Step 5: Preview"
        P1_P3 --> OPEN["Execute 'open index.html'"]
        OPEN --> VISUAL{"Visual Check"}
    end

    subgraph "Step 6: Iteration"
        VISUAL -- "Defects Found" --> INLINE["Apply Inline Styles (vw/vh)"]
        INLINE --> OPEN
        VISUAL -- "Pass" --> FINAL["Final Delivery"]
    end

    style P0 stroke-width:2px
    style VISUAL stroke-width:2px
```
**Sources:** [SKILL.md:193-219](), [references/checklist.md:9-142]()

### 4.5 Data Flow: Theme & Rhythm Validation

This diagram bridges the Natural Language requirements (Theme Rhythm) to the Code Entities (CSS Classes and JavaScript state).

**Theme Rhythm Data Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        R1["'Hero Dark' (Cover)"]
        R2["'Light' (Content)"]
        R3["'Dark' (Content)"]
    end

    subgraph "Code Entity Space (index.html)"
        C1["section.slide.hero.dark"]
        C2["section.slide.light"]
        C3["section.slide.dark"]
        
        JS_GO["function go(n)"]
        BODY_CLASS["document.body.classList"]
    end

    R1 --> C1
    R2 --> C2
    R3 --> C3

    C1 & C2 & C3 --> JS_GO
    JS_GO -- "Update BG Opacity" --> BODY_CLASS
```
**Sources:** [references/checklist.md:62-88](), [SKILL.md:144-156]()

### 4.6 Final Delivery Checklist
Before completing the task, the agent performs a final verification of the `index.html` file using `grep` and visual scanning:
*   **Title Check**: `grep "[必填]"` must return no results [SKILL.md:103]().
*   **Theme Scan**: `grep 'class="slide'` to verify the "Theme Rhythm" (no more than 3 consecutive identical themes) [SKILL.md:156]().
*   **Relative Paths**: Confirming all `<img>` tags use `images/` relative paths [references/checklist.md:210-211]().

**Sources:** [SKILL.md:103, 156](), [references/checklist.md:209-211, 227-247]()

---

# Page: Template Engine (assets/template.html)

# Template Engine (assets/template.html)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/template.html](assets/template.html)

</details>



The `assets/template.html` file is the core "seed" of the Magazine Web PPT system. It is a standalone, dependency-free HTML file that provides the CSS layout engine, WebGL background system, and JavaScript navigation logic required to render a high-end editorial presentation.

When a new deck is created, this file is copied to the project directory and populated with slide content. It enforces a strict "Electronic Magazine" aesthetic through its internal sub-systems, ensuring visual consistency across all generated decks.

## System Architecture Overview

The template engine is composed of three primary layers that work in orchestration. The following diagram maps the high-level system concepts to their specific code entities within `assets/template.html`.

### System Entity Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Magazine Look'"] 
        B["'Fluid Background'"]
        C["'Slide Deck'"]
    end

    subgraph "Code Entity Space (assets/template.html)"
        A --> L_ENG["CSS Layout Engine"]
        L_ENG --> FRAME[".slide / .frame"]
        L_ENG --> TYPO[".h1-zh / .body-zh / .display"]
        
        B --> W_GL["WebGL Sub-system"]
        W_GL --> C_DARK["canvas#bg-dark"]
        W_GL --> C_LIGHT["canvas#bg-light"]
        W_GL --> B_GL["bootGL()"]
        
        C --> NAV["Navigation JS"]
        NAV --> GO["go(n)"]
        NAV --> WHEEL["wheelAcc / debounce"]
        NAV --> DECK["div#deck"]
    end

    L_ENG -.-> |"Theme Classes"| W_GL
    NAV -.-> |"Update State"| L_ENG
```
**Sources:** [assets/template.html:10-105](), [assets/template.html:150-165](), [assets/template.html:430-500]()

---

## 1. CSS Layout Engine & Grid System

The layout engine uses a "Layout API v2" approach, relying on a set of utility classes to handle complex magazine-style typography and grids. It avoids traditional "PPT boxes" in favor of structured flex and grid containers that respond to the viewport.

*   **The Slide Frame**: Every slide is a `.slide` container that manages padding, flex direction, and background overlays [assets/template.html:43-58]().
*   **Typography Hierarchy**: A rigid set of classes (e.g., `.display-zh`, `.h1-zh`, `.kicker`) defines the "three-level" font system: Serif for titles, Sans-serif for body, and Monospace for metadata [assets/template.html:70-89]().
*   **Grid Ratios**: Layouts are built using predefined grid classes like `.grid-6`, `.split-55`, and `.grid-3` to ensure alignment [assets/template.html:91-99]().
*   **Chrome & Foot**: Standardized regions for slide numbers, titles, and metadata that persist across the deck [assets/template.html:59-65]().

For details, see [CSS Layout Engine & Grid System](#3.1).

**Sources:** [assets/template.html:40-105]()

---

## 2. WebGL Background Sub-system

To achieve the "Fluid/Holographic" aesthetic, the template utilizes two `<canvas>` elements that run fragment shaders in the background.

*   **Dual-Canvas Architecture**: `canvas#bg-dark` and `canvas#bg-light` run separate shaders optimized for the current theme [assets/template.html:33-38]().
*   **Initialization**: The `bootGL()` function initializes the WebGL context and loads the shaders [assets/template.html:150-160]().
*   **Dynamic Opacity**: The background visibility is controlled by the `.hero` class on a slide. Hero slides reduce the overlay opacity to let the WebGL effect "pop," while content slides increase opacity to maintain text legibility [assets/template.html:51-53]().

For details, see [WebGL Background Sub-system](#3.2).

**Sources:** [assets/template.html:33-38](), [assets/template.html:51-57](), [assets/template.html:150-420]()

---

## 3. Navigation & Interaction System

The navigation system transforms a long horizontal `div#deck` into an interactive presentation through JavaScript.

*   **State Management**: The current slide index `idx` is managed by the `go(n)` function, which updates the CSS `transform` on the `#deck` container [assets/template.html:440-460]().
*   **Input Handling**: Supports keyboard (arrows, space, ESC), mouse wheel (with a `wheelAcc` accumulator to prevent over-scrolling), and touch swipes [assets/template.html:470-520]().
*   **Overview Mode**: Triggered by the `ESC` key, this mode uses `cloneNode` to generate a thumbnail index of all slides for rapid jumping [assets/template.html:530-550]().

For details, see [Navigation & Interaction System](#3.3).

### Interaction Flow
```mermaid
sequenceDiagram
    participant User
    participant JS as Navigation JS (go)
    participant DOM as #deck / body
    participant GL as WebGL System

    User->>JS: KeyDown (Right) / Wheel
    JS->>JS: Update idx
    JS->>DOM: Update transform: translateX
    JS->>DOM: Toggle .light-bg on body
    DOM->>GL: Transition opacity (1.2s)
    JS->>DOM: Update Pagination Dots
```
**Sources:** [assets/template.html:430-530](), [assets/template.html:33-38]()

---

## Related Documentation
*   [CSS Layout Engine & Grid System](#3.1)
*   [WebGL Background Sub-system](#3.2)
*   [Navigation & Interaction System](#3.3)
*   [Layout Skeletons (references/layouts.md)](#4.1)

---

# Page: CSS Layout Engine & Grid System

# CSS Layout Engine & Grid System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/template.html](assets/template.html)
- [references/layouts.md](references/layouts.md)

</details>



The CSS Layout Engine in the `guizang-ppt-skill` project is a specialized framework designed to transform semantic HTML into high-fidelity, magazine-style presentation slides. It utilizes a constraint-based grid system, a strict typographic hierarchy, and a dual-layered WebGL background integration to ensure visual consistency and professional aesthetics.

### 1. The .frame Container & Core Slide Structure

Every slide is encapsulated within a `.slide` section, which acts as a flexbox container. The `.frame` div serves as the primary content wrapper, providing the necessary padding and structural alignment for inner components.

*   **`.slide`**: A `100vw` by `100vh` container that uses `flex-direction: column` to stack the header (`.chrome`), main content (`.frame`), and footer (`.foot`). [assets/template.html:43-43]()
*   **`.frame`**: The central content area. While not explicitly styled in the base CSS beyond its role as a child of the flex slide, it is frequently used with inline grid styles to define the internal layout. [references/layouts.md:135-135]()
*   **Theme Integration**: Slides must carry a theme class (`light`, `dark`, `hero light`, or `hero dark`). These classes control text color via CSS variables and determine the opacity of the underlying WebGL canvases. [assets/template.html:44-57]()

#### Implementation Diagram: Slide Layering
```mermaid
graph TD
    subgraph Slide_DOM_Structure ["Slide DOM Structure"]
        A[".slide (Section)"] --> B[".chrome (Top Meta)"]
        A --> C[".frame (Main Content)"]
        A --> D[".foot (Bottom Meta)"]
    end

    subgraph CSS_Layers ["Visual Layers (Z-Index)"]
        L1["WebGL Canvases (z-index: 0)"]
        L2["Slide Pseudo-elements ::before/::after (z-index: -1)"]
        L3["#deck Content (z-index: 10)"]
    end

    A -.-> L3
    L2 -.->|"Blur & Tint"| L1
```
**Sources:** [assets/template.html:34-64](), [references/layouts.md:50-64]()

---

### 2. Grid Ratio System (Layout API v2)

The engine provides a set of pre-defined grid classes to handle complex multi-column layouts. These classes are designed to prevent "content drifting" and ensure that images and text align perfectly across different slides.

| Class | Definition | Use Case |
| :--- | :--- | :--- |
| `.grid-2-7-5` | `grid-template-columns: 7fr 5fr` | Primary layout for "Lead Text + Side Image". [assets/template.html:120-120]() |
| `.grid-2-8-4` | `grid-template-columns: 8fr 4fr` | Used for "Callout + Secondary Visual". [assets/template.html:121-121]() |
| `.grid-3-3` | `grid-template-columns: 3fr 3fr` | Symmetrical comparison or dual-feature lists. [assets/template.html:123-123]() |
| `.grid-6` | `3 columns x 2 rows` | Data matrices or small feature cards. [assets/template.html:94-94]() |
| `.grid-3` / `.grid-4` | Symmetrical columns | Horizontal feature lists or image galleries. [assets/template.html:96-97]() |

**Key Layout Rules:**
*   **Grid Alignment**: Grid containers default to `align-items: start` to keep elements pinned to the top, preventing the "piling at the bottom" issue common in AI-generated layouts. [references/layouts.md:37-38]()
*   **Gap Management**: Standardized gaps (`4vw` to `6vw`) are enforced to maintain "breathing room" between content blocks. [assets/template.html:94-98]()

**Sources:** [assets/template.html:91-125](), [references/layouts.md:15-41]()

---

### 3. Typography Hierarchy

The system uses a strict hierarchy to differentiate between "Hero" moments and "Information" density. It utilizes a mix of Serif (for impact/tradition) and Sans-Serif (for readability) fonts.

#### Hierarchy Classes
*   **`.h-hero`**: The largest display type (10vw). Used exclusively for cover titles and act dividers. [assets/template.html:112-112]()
*   **`.h-xl`**: Large section headings (6.5vw). [assets/template.html:113-113]()
*   **`.h-sub`**: Subtitles (3.2vw), often paired with `.h-hero`. [assets/template.html:115-115]()
*   **`.lead`**: Editorial-style introductory text (1.9vw). [assets/template.html:83-83]()
*   **`.kicker`**: A small, all-caps prefix (12px) used to "kick off" a headline. [assets/template.html:75-75]()
*   **`.meta-row`**: A horizontal row for small metadata like author names or dates. [assets/template.html:118-118]()

#### Typographic Logic Diagram
```mermaid
graph LR
    subgraph "Visual Weight"
        H1[".h-hero / .display"]
        H2[".h-xl / .h-sub"]
        H3[".lead / .body-zh"]
        H4[".kicker / .meta"]
    end

    subgraph "Font Family Assignment"
        SERIF["--serif-zh (Noto Serif SC)"]
        SANS["--sans-zh (Noto Sans SC)"]
        MONO["--mono (IBM Plex Mono)"]
    end

    H1 --> SERIF
    H2 --> SERIF
    H3 --> SANS
    H4 --> MONO
```
**Sources:** [assets/template.html:70-90](), [references/layouts.md:70-83]()

---

### 4. Chrome & Foot Metadata Regions

The "Magazine Chrome" consists of the persistent UI elements that frame the content, providing context and navigation cues.

*   **`.chrome`**: Located at the top.
    *   **`.left`**: Displays the column name or chapter (e.g., "Act I · Data"). [references/layouts.md:76-76]()
    *   **`.right`**: Displays the slide count/index (e.g., "05 / 20"). [references/layouts.md:77-77]()
*   **`.foot`**: Located at the bottom.
    *   **`.title`**: A secondary description or copyright notice. [assets/template.html:64-64]()
    *   **Page Numbering**: Uses a separator (`— · —`) to ground the page visually. [references/layouts.md:61-61]()

**Design Constraint**: The `.chrome` and `.kicker` must not contain the same text. The chrome is for **navigation/meta**, while the kicker is for **narrative hook**. [references/layouts.md:70-83]()

**Sources:** [assets/template.html:59-64](), [references/layouts.md:50-64]()

---

### 5. Image Handling (`.frame-img`)

Images are treated as structured components rather than inline assets. They must be wrapped in a `<figure class="frame-img">` to ensure proper cropping and scaling.

*   **Cropping Logic**: Images use `object-fit: cover` and `object-position: top center`. This ensures that faces or subjects (usually in the top/middle) are preserved while the bottom is cropped if necessary. [references/layouts.md:27-27]()
*   **Aspect Ratios**: The engine enforces standard ratios via inline styles:
    *   `16/10` or `4/3` for main visual blocks.
    *   `1/1` for small side-illustrations.
    *   `16/9` for full-width hero visuals. [references/layouts.md:19-25]()

**Sources:** [references/layouts.md:15-28](), [assets/template.html:130-136]()

---

# Page: WebGL Background Sub-system

# WebGL Background Sub-system

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/template.html](assets/template.html)
- [references/checklist.md](references/checklist.md)

</details>



The WebGL Background Sub-system provides the "Electronic Ink" aesthetic that defines the visual identity of the deck. It utilizes a dual-canvas architecture to render high-performance, generative fragment shaders that respond to theme transitions. This system ensures that every slide, whether light or dark, has a subtle, living texture beneath the content layer.

## Dual-Canvas Architecture

The system maintains two full-screen WebGL canvases simultaneously: `canvas#bg-dark` and `canvas#bg-light`. This "hot-swappable" approach allows for seamless transitions between dark and light themes without re-initializing WebGL contexts or switching shaders mid-animation.

### Canvas Management
- **`canvas#bg-dark`**: Renders the **Holographic Dispersion** shader. It is the default background for `hero dark` and `dark` slides [assets/template.html:36-36]().
- **`canvas#bg-light`**: Renders the **Spiral Vortex / FBM** shader. It is used for `hero light` and `light` slides [assets/template.html:35-35]().

The visibility of these canvases is controlled via CSS opacity transitions (1.2s duration) triggered by the `light-bg` class on the `<body>` element [assets/template.html:34-38]().

### Visual Masking
To ensure text legibility, a pseudo-element mask (`.slide::before`) is layered between the WebGL canvas and the slide content [assets/template.html:48-50]().
- **Standard Slides**: High opacity mask (~78% with 3px blur) to keep the background subtle [assets/template.html:49-50]().
- **Hero Slides**: Low opacity mask (12-16%, no blur) to allow the WebGL effects to dominate the visual field [assets/template.html:52-53]().

### Background Logic Flow
The following diagram illustrates how the system determines which canvas to display based on the slide's metadata.

**Title: Background Theme State Machine**
```mermaid
graph TD
    subgraph "DOM State"
        A["Slide Class List"] --> B{"Contains 'light'?"}
        B -- "Yes" --> C["Add .light-bg to body"]
        B -- "No" --> D["Remove .light-bg from body"]
    end

    subgraph "CSS Layer"
        C --> E["canvas#bg-light { opacity: 1 }"]
        C --> F["canvas#bg-dark { opacity: 0 }"]
        D --> G["canvas#bg-light { opacity: 0 }"]
        D --> H["canvas#bg-dark { opacity: 1 }"]
    end

    subgraph "Shader Output"
        E --> I["Spiral Vortex (Light)"]
        H --> J["Holographic Dispersion (Dark)"]
    end
```
Sources: [assets/template.html:34-38](), [assets/template.html:2460-2464]()

---

## Shader Implementations

The sub-system uses two distinct fragment shaders defined as string constants within the initialization script.

### 1. Holographic Dispersion (Dark Theme)
This shader, assigned to `canvas#bg-dark`, creates a "Titanium Dispersion" effect. It uses a combination of sine-wave distortions and color shifting to produce a metallic, flowing aesthetic suitable for dark backgrounds.
- **Key Characteristics**: High contrast, center-weighted structures, chromatic aberration [references/checklist.md:191-193]().
- **Code Entity**: `frag_dark` [assets/template.html:2375-2405]().

### 2. Spiral Vortex / FBM (Light Theme)
Assigned to `canvas#bg-light`, this shader provides a "Paper-like" movement. It utilizes Fractional Brownian Motion (FBM) to create domain warping, resulting in a soft, cloud-like flow.
- **Key Characteristics**: Low contrast, subtle "rainbow" color shifts (clamped < 0.05), no strong focal point to avoid distracting from text [references/checklist.md:187-189]().
- **Code Entity**: `frag_light` [assets/template.html:2407-2437]().

Sources: [assets/template.html:2375-2437](), [references/checklist.md:187-193]()

---

## Initialization and Lifecycle

The `bootGL()` function serves as the entry point for the WebGL sub-system. It initializes both canvases, compiles the shaders, and starts the animation loop.

### `bootGL(canvasId, fragmentSource)`
This internal helper function performs the following steps for each canvas [assets/template.html:2340-2373]():
1. **Context Acquisition**: Obtains the `webgl` context from the provided `canvasId`.
2. **Buffer Setup**: Creates a simple quad (two triangles) covering the entire clip space.
3. **Shader Compilation**: Compiles the vertex shader (a static pass-through) and the provided fragment shader source.
4. **Uniform Mapping**: Maps `u_time` for animation and `u_resolution` for aspect ratio correction.
5. **Animation Loop**: Uses `requestAnimationFrame` to update the `u_time` uniform and redraw the frame.

### Global Interface
- **`initGL()`**: A wrapper that calls `bootGL` twice—once for `bg-dark` with `frag_dark` and once for `bg-light` with `frag_light` [assets/template.html:2439-2442]().
- **Automatic Execution**: `initGL()` is called immediately upon script execution [assets/template.html:2443-2443]().

**Title: WebGL Sub-system Component Map**
```mermaid
classDiagram
    class Global_JS {
        +initGL()
        +go(n)
    }
    class bootGL {
        +canvasId
        +fragmentSource
        +renderLoop()
    }
    class Shader_Assets {
        +frag_dark
        +frag_light
    }
    class DOM_Elements {
        +canvas#bg-dark
        +canvas#bg-light
        +body.light-bg
    }

    Global_JS --> bootGL : "calls for each canvas"
    bootGL --> Shader_Assets : "compiles"
    bootGL --> DOM_Elements : "renders to"
    Global_JS --> DOM_Elements : "toggles .light-bg class via go()"
```
Sources: [assets/template.html:2340-2443](), [assets/template.html:2460-2465]()

---

## Integration with Navigation

The background state is synchronized with the slide navigation via the `go(n)` function.

### Theme Detection
Whenever a user navigates to a slide, the `go()` function inspects the `classList` of the target slide [assets/template.html:2460-2460]().
- If the slide contains the class `light`, the `light-bg` class is added to the `document.body` [assets/template.html:2461-2462]().
- Otherwise, the class is removed, reverting the background to the dark canvas [assets/template.html:2463-2464]().

### Critical Constraints
- **Explicit Classes**: Every slide must have either a `light` or `dark` class. Failure to include these will result in the background failing to transition correctly [references/checklist.md:68-71]().
- **Performance**: Because both canvases run their animation loops continuously, the shaders are optimized for low GPU overhead to ensure smooth transitions on mobile devices.

Sources: [assets/template.html:2460-2465](), [references/checklist.md:62-72]()

---

# Page: Navigation & Interaction System

# Navigation & Interaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/template.html](assets/template.html)

</details>



The Navigation & Interaction System in `guizang-ppt-skill` provides a fluid, magazine-like browsing experience. It manages state transitions between slides, handles multi-modal inputs (keyboard, mouse, touch), and implements an "Overview Mode" for rapid deck navigation. The system is designed with a high-performance transition engine using CSS transforms and a WebGL background synchronization layer.

## Core Navigation Logic: `go(n)`

The `go(n)` function is the central controller for the deck's state. It calculates the target slide index, updates the DOM for the deck container, manages the WebGL background state, and updates the pagination indicators.

### Implementation Details
- **Boundary Protection**: The function ensures the index `n` remains within the range of `0` to `totalSlides - 1` [[assets/template.html:565-567]]().
- **Slide Transition**: It moves the `#deck` container using a `translateX` transform based on the target index [[assets/template.html:571-571]]().
- **WebGL State Sync**: It checks the class list of the target slide. If the slide contains the `.light` class, it adds `.light-bg` to the `<body>`, triggering the WebGL canvas cross-fade [[assets/template.html:575-578]]().
- **UI Updates**: It updates the `active` state of pagination dots and the global `cur` variable [[assets/template.html:580-584]]().

### Data Flow for `go(n)`

| Step | Action | Code Entity |
| :--- | :--- | :--- |
| 1 | Validate index range | `go(n)` [[assets/template.html:565-567]]() |
| 2 | Calculate Offset | `translateX(-${n * 100}vw)` [[assets/template.html:571-571]]() |
| 3 | Theme Detection | `slides[n].classList.contains('light')` [[assets/template.html:575-575]]() |
| 4 | Background Toggle | `document.body.classList.toggle('light-bg', ...)` [[assets/template.html:578-578]]() |
| 5 | Pagination Sync | `dots.forEach(...)` [[assets/template.html:581-583]]() |

**Sources:** [[assets/template.html:563-585]]()

---

## Input Mapping & Event Handling

The system supports a variety of input methods to ensure compatibility across desktop and mobile environments.

### Keyboard Mapping
The `keydown` event listener maps standard presentation keys to navigation commands:
- **Next Slide**: `ArrowRight`, `PageDown`, `Space` [[assets/template.html:594-596]]().
- **Previous Slide**: `ArrowLeft`, `PageUp` [[assets/template.html:591-593]]().
- **Overview Mode**: `Escape` (ESC) toggles the thumbnail view [[assets/template.html:597-597]]().

### Scroll-Wheel Accumulator (Debounce Logic)
To prevent "accidental" rapid scrolling with high-sensitivity trackpads or mouse wheels, the system uses a `wheelAcc` (accumulator) logic:
1. **Accumulation**: The `deltaY` of the wheel event is added to `wheelAcc` [[assets/template.html:601-601]]().
2. **Threshold**: Navigation only triggers when `Math.abs(wheelAcc)` exceeds `50` [[assets/template.html:602-602]]().
3. **Reset**: Once the threshold is met, `wheelAcc` is reset to `0`, and a `300ms` lockout timer (`wheelTimer`) is set to prevent jitter [[assets/template.html:603-608]]().

### Touch Swipe Detection
Touch interactions are handled via `touchstart` and `touchend` events:
- **Capture**: The system records `startX` and `startY` on touch start [[assets/template.html:614-617]]().
- **Calculation**: On touch end, it calculates `diffX` and `diffY` [[assets/template.html:620-621]]().
- **Threshold**: If horizontal movement (`diffX`) is greater than `50px` and exceeds vertical movement, a slide change is triggered [[assets/template.html:622-625]]().

### Input Logic Diagram

"Input Mapping to Navigation"
```mermaid
graph TD
    subgraph "Input_Events"
        K["KeyboardEvent"]
        W["WheelEvent"]
        T["TouchEvent"]
    end

    subgraph "Processing_Logic"
        K_MAP["Key Mapping Logic"]
        W_ACC["wheelAcc Accumulator"]
        T_SWIPE["Swipe Vector Analysis"]
    end

    subgraph "State_Update"
        GO_N["go(n)"]
        TOGGLE_OV["toggleOverview()"]
    end

    K --> K_MAP
    W --> W_ACC
    T --> T_SWIPE

    K_MAP -- "ArrowRight/Space" --> GO_N
    K_MAP -- "Escape" --> TOGGLE_OV
    W_ACC -- "abs(wheelAcc) > 50" --> GO_N
    T_SWIPE -- "diffX > 50" --> GO_N
```
**Sources:** [[assets/template.html:587-627]]()

---

## Overview Mode (Index View)

The Overview Mode provides a bird's-eye view of the entire deck, allowing users to jump to specific slides quickly.

### Implementation via `cloneNode`
Instead of rendering secondary thumbnails, the system dynamically clones the existing slides:
1. **Cloning**: The `toggleOverview()` function selects all `.slide` elements and creates clones using `node.cloneNode(true)` [[assets/template.html:636-638]]().
2. **Thumbnail Container**: Clones are appended to a `#overview` overlay [[assets/template.html:633-633]]().
3. **Click-to-Jump**: Each thumbnail is assigned a click listener that calls `go(index)` and closes the overview [[assets/template.html:640-643]]().

### Performance Considerations
- **Dynamic Cleanup**: To save memory, the `#overview` inner HTML is cleared every time the mode is toggled off [[assets/template.html:632-632]]().
- **Visuals**: The overview uses a fixed-position overlay with a high `z-index` (2000) and a grid layout to display thumbnails [[assets/template.html:533-541]]().

**Sources:** [[assets/template.html:629-647]](), [[assets/template.html:533-550]]()

---

## Pagination & Progress Indicators

The system includes two primary visual indicators for the user's position within the deck.

### Bottom Pagination Dots
- **Initialization**: On page load, the system generates a dot for every slide in the `#deck` and appends it to `.dots-container` [[assets/template.html:555-561]]().
- **Interaction**: Clicking a dot calls `go(index)` [[assets/template.html:559-559]]().
- **Styling**: The active dot is highlighted via the `.active` class, which increases opacity and scale [[assets/template.html:518-522]]().

### Metadata Progress
- **Slide Numbers**: Every slide typically contains a `.chrome` or `.foot` section where the current page number and total count are displayed as static text [[assets/template.html:60-64]](). *Note: These are manually populated during the AI generation phase as per the Quality Checklist.*

"Navigation UI Entity Relationship"
```mermaid
graph LR
    subgraph "DOM_Entities"
        DECK["#deck container"]
        SLIDES[".slide elements"]
        DOTS[".dots-container"]
        OV["#overview overlay"]
    end

    subgraph "Control_Functions"
        GO["go(n)"]
        TOGGLE["toggleOverview()"]
        BOOT["bootGL()"]
    end

    GO -- "updates transform" --> DECK
    GO -- "updates active class" --> DOTS
    TOGGLE -- "clones" --> SLIDES
    TOGGLE -- "populates" --> OV
    SLIDES -- "contains theme class" --> GO
    GO -- "toggles canvas" --> BOOT
```

**Sources:** [[assets/template.html:510-531]](), [[assets/template.html:552-561]]()

---

# Page: Reference Library

# Reference Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/checklist.md](references/checklist.md)
- [references/components.md](references/components.md)
- [references/layouts.md](references/layouts.md)
- [references/themes.md](references/themes.md)

</details>



The `references/` directory contains four critical documents that serve as the "guardrails" for the AI agent. These files constrain the design space to ensure every generated deck adheres to the "Electronic Magazine × Electronic Ink" aesthetic. Instead of providing infinite choice, this library enforces specific layouts, color palettes, and UI components that have been pre-tested for visual harmony and technical stability.

### System Architecture Overview

The reference library bridges high-level user requirements to the low-level CSS/JS implementation in `assets/template.html`.

**Reference Library to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Requirements"]
        StyleReq["'Professional' or 'Artistic'"]
    end

    subgraph "Reference Library (Constraints)"
        L_Skel["Layout Skeletons (layouts.md)"]
        T_Pre["Theme Presets (themes.md)"]
        C_Lib["Component Library (components.md)"]
        Q_Check["Quality Checklist (checklist.md)"]
    end

    subgraph "Code Entity Space (assets/template.html)"
        CSS_Var[":root CSS Variables"]
        Slide_Class[".slide .light .dark .hero"]
        Grid_Sys[".grid-2-7-5 .grid-6 .grid-3"]
        UI_Comp[".stat-card .callout .pillar"]
    end

    UserReq --> L_Skel
    StyleReq --> T_Pre
    L_Skel --> Slide_Class
    L_Skel --> Grid_Sys
    T_Pre --> CSS_Var
    C_Lib --> UI_Comp
    Q_Check --> CSS_Var
    Q_Check --> UI_Comp
```
Sources: [references/layouts.md:1-13](), [references/themes.md:1-14](), [references/components.md:1-3]()

---

## 4.1 Layout Skeletons
The Layout Skeleton library provides 10 pre-defined HTML structures. Each layout is designed to handle specific content types, such as data visualization, narrative storytelling, or process flows.

*   **Key Concept**: "Theme Rhythm." The library mandates a specific alternation between `light` and `dark` themes and `hero` vs. non-hero slides to prevent visual fatigue [references/layouts.md:84-109]().
*   **Standard Layouts**: Includes Hero Covers, Act Dividers, Big Numbers Grids, Image Grids, and the "Pipeline" process view [references/layouts.md:127-220]().
*   **Grid System**: Leverages specific CSS grid ratios like `.grid-2-7-5` (20% sidebar, 70% main, 5% gutter) defined in the template [references/layouts.md:11-13]().

For implementation details and copy-paste code blocks, see **[Layout Skeletons (references/layouts.md)](#4.1)**.

Sources: [references/layouts.md:1-125]()

---

## 4.2 Theme Presets
To maintain the "Electronic Ink" aesthetic, the system forbids custom hex values. Instead, it provides 5 curated CSS variable presets.

*   **Presets**: Ink Classic (Default), Indigo Porcelain (Tech/Data), Forest Ink (Culture), Kraft Paper (Humanities), and Dune (Art/Design) [references/themes.md:17-93]().
*   **Variable Injection**: Themes are applied by replacing the `:root` block in `assets/template.html` with the specific variables for `--ink`, `--paper`, and their respective RGB/tint variants [references/themes.md:7-14]().
*   **Constraints**: Users must choose one theme for the entire deck; mixing themes or providing external hex codes is prohibited [references/themes.md:109-120]().

For the full list of color values and selection logic, see **[Theme Presets (references/themes.md)](#4.2)**.

Sources: [references/themes.md:1-123]()

---

## 4.3 Component Library
The Component Library catalogs the atomic UI primitives used within the layout skeletons. These components ensure typography and spacing remain consistent.

*   **Typography Hierarchy**: Strict rules for Serif (titles/quotes) vs. Sans-Serif (body/descriptions) vs. Monospace (metadata) [references/components.md:44-63]().
*   **UI Primitives**: Includes `.stat-card` for data, `.callout` for quotes, `.pillar` for conceptual blocks, and `.rowline` for table-like lists [references/components.md:99-203]().
*   **Visual Assets**: Guidelines for using Lucide icons via `<i data-lucide="...">` and strict image container rules using `<figure class="frame-img">` to prevent layout breaking [references/components.md:205-253]().

For the complete component API and usage examples, see **[Component Library (references/components.md)](#4.3)**.

Sources: [references/components.md:1-253]()

---

## 4.4 Quality Checklist
The Quality Checklist is a tiered system (P0–P3) used for self-inspection before a deck is considered "finished."

*   **P0 (Blockers)**: Critical checks like verifying class definitions in `template.html` before generation and ensuring no emojis are used as icons [references/checklist.md:9-35]().
*   **P1 (Rhythm)**: Rules regarding the alternation of hero slides and consistency in terminology [references/checklist.md:144-171]().
*   **P2/P3 (Polish)**: Fine-tuning WebGL mask opacities and ensuring relative file paths for images [references/checklist.md:175-212]().

For the full self-check protocol, see **[Quality Checklist (references/checklist.md)](#4.4)**.

Sources: [references/checklist.md:1-227]()

---

### Code Entity Integration

The following diagram illustrates how the Reference Library constraints manifest as specific code entities within a generated `index.html`.

**Constraint to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Constraint (Reference Library)"
        Theme["Theme: Indigo Porcelain"]
        Layout["Layout 4: Left-Text Right-Image"]
        Comp["Component: Stat Matrix"]
    end

    subgraph "Implementation (Code Entities)"
        Root[":root { --ink: #0a1f3d; }"]
        Sect["section class='slide light'"]
        Grid["div class='frame grid-2-7-5'"]
        Stat["div class='stat-card'"]
    end

    Theme -- "Defines" --> Root
    Layout -- "Applies to" --> Sect
    Layout -- "Uses" --> Grid
    Comp -- "Populates" --> Stat
    Grid -- "Contains" --> Stat
```
Sources: [references/themes.md:39-45](), [references/layouts.md:37-40](), [references/components.md:117-130]()

---

# Page: Layout Skeletons (references/layouts.md)

# Layout Skeletons (references/layouts.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/layouts.md](references/layouts.md)

</details>



This page documents the 10 standardized HTML layout skeletons used to build presentations. Each skeleton is a self-contained `<section class="slide">` block designed for copy-paste implementation. These skeletons enforce the "Electronic Magazine" aesthetic by utilizing pre-defined CSS grid ratios, typography hierarchies, and theme-switching logic.

## Pre-flight Requirements

Before selecting a layout, the system must adhere to specific structural and visual constraints to ensure consistency and technical compatibility with the underlying engine.

### Class Verification
All layout classes (e.g., `h-hero`, `grid-2-7-5`, `stat-card`, `frame-img`) are pre-defined in the `<style>` block of `assets/template.html`. 
*   **Constraint:** Do not invent new class names. 
*   **Override:** If a unique style is required, use inline `style="..."` attributes [references/layouts.md:9-13]().

### Image Specification
Images must be wrapped in a `<figure class="frame-img">` container to ensure proper cropping (`object-fit: cover` and `top center` positioning) [references/layouts.md:27-27]().
*   **Aspect Ratios:** Use standard ratios (16:10, 4:3, 1:1) rather than original file dimensions [references/layouts.md:17-25]().
*   **Positioning:** Avoid `position: absolute` or `align-self: end` outside of grid containers, as these cause overlapping with navigation elements or layout collapse [references/layouts.md:31-40]().

### Metadata Strategy
The `chrome` (header) and `kicker` (lead-in) serve distinct roles:
*   **Chrome:** Navigation metadata (e.g., "Act II · Workflow"). It is stable across multiple slides [references/layouts.md:76-76]().
*   **Kicker:** A dramatic "hook" specific to the current slide (e.g., "BUT", "Phase 01") [references/layouts.md:78-78]().

## Theme Rhythm Planning

The interaction between the HTML structure and the WebGL background is governed by the `light`, `dark`, `hero light`, and `hero dark` classes. These classes trigger the `go(n)` function to toggle visibility between `canvas#bg-dark` and `canvas#bg-light` [references/layouts.md:86-86]().

### Rhythm Rules
1.  **Max Repetition:** No more than 3 consecutive slides of the same theme (light/dark) [references/layouts.md:105-105]().
2.  **Hero Requirement:** Decks longer than 8 slides must include at least one `hero dark` and one `hero light` slide [references/layouts.md:106-106]().
3.  **Contrast:** A deck cannot consist of only `light` slides; `dark` slides must be interspersed to provide visual "breathing" [references/layouts.md:107-107]().

### Default Theme Mapping
| Layout | Default Theme | Purpose |
| :--- | :--- | :--- |
| Hero Cover | `hero dark` | High impact opening |
| Act Divider | `hero light` / `hero dark` | Alternating rhythm |
| Big Numbers | `light` | Readability |
| Pipeline | `light` | Clarity for diagrams |
| Big Quote | `dark` | Emphasis/Gravity |

**Sources:** [references/layouts.md:86-123](), [references/layouts.md:42-47]()

## Layout Skeletons

### 1. Hero Cover
Used for the presentation start. It utilizes `h-hero` (10vw) for maximum impact and centers content vertically.
*   **Key Entities:** `.h-hero`, `.meta-row`, `.lead`.
*   **Theme:** `hero dark`.
*   **Source:** [references/layouts.md:127-158]()

### 2. Act Divider
Minimalist transition slides used to signal new chapters.
*   **Key Entities:** `.kicker`, `.h-hero` (scaled to 8.5vw).
*   **Theme:** Alternating `hero light` and `hero dark`.
*   **Source:** [references/layouts.md:161-188]()

### 3. Big Numbers Grid
Displays quantitative data using a responsive grid (usually `grid-6` or `grid-4`).
*   **Key Entities:** `.stat-card`, `.stat-nb`, `.stat-unit`, `.stat-note`.
*   **Source:** [references/layouts.md:190-220]()

### 4. Quote + Image (Split Layout)
A common layout for testimonials or storytelling, using the `grid-2-7-5` ratio (left column 7 parts, right column 5 parts).
*   **Key Entities:** `.callout`, `.callout-src`, `.frame-img`.
*   **Implementation Note:** The left column uses `flex column` with `justify-content: space-between` to anchor the quote to the bottom while the image remains top-aligned [references/layouts.md:39-39]().

### 5. Image Grid
Used for showcasing multiple screenshots or photos.
*   **Rule:** Images in a grid should use a fixed `height: 26vh` rather than aspect ratios to ensure row alignment [references/layouts.md:22-22]().

### 6. Pipeline (Process Flow)
Visualizes steps or workflows using the `.pipeline` and `.step` classes.
*   **Key Entities:** `.pipeline-section`, `.step-nb`, `.step-title`.

### 7. Hero Question
A high-contrast slide featuring a single provocative question.
*   **Theme:** Usually `hero dark`.

### 8. Big Quote
Focuses entirely on a single powerful statement.
*   **Key Entities:** `.callout` (with large font-size), `.callout-src`.

### 9. A vs B Comparison
A split-screen layout for comparing two concepts or states.
*   **Key Entities:** `.grid-2-6-6` or `.grid-3-3`.

### 10. Lead Image + Side Text
Focuses on a large visual with supporting commentary on the side.
*   **Key Entities:** `.frame-img` with `max-height: 54vh`.

## System Integration Diagram

The following diagram illustrates how the Layout Skeletons in `references/layouts.md` interface with the CSS Layout Engine and the WebGL controller.

### Layout to Engine Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User: 'Create a data slide'"]
        Step3["Step 3: Content Population"]
    end

    subgraph "Code Entity Space (layouts.md)"
        L3["Layout 3: Big Numbers Grid"]
        L4["Layout 4: Quote + Image"]
        ThemeRules["Theme Rhythm Rules"]
    end

    subgraph "Code Entity Space (template.html)"
        CSS[".stat-card / .grid-2-7-5"]
        JS_Go["go(n) function"]
        WebGL["canvas#bg-dark / canvas#bg-light"]
    end

    UserReq --> Step3
    Step3 --> L3
    Step3 --> L4
    L3 --> CSS
    L4 --> CSS
    ThemeRules --> JS_Go
    JS_Go --> WebGL
```
**Sources:** [references/layouts.md:86-102](), [references/layouts.md:9-13](), [assets/template.html:1-50]()

## Implementation Flow

The process of applying a layout follows a strict data flow from the `references/layouts.md` definitions to the final `index.html`.

### Data Flow Diagram
```mermaid
sequenceDiagram
    participant AI as Claude Agent
    participant Ref as references/layouts.md
    participant Temp as assets/template.html
    participant Out as index.html

    AI->>Ref: Read Layout Skeleton (e.g. Layout 4)
    AI->>Temp: Verify class definitions (Pre-flight)
    AI->>AI: Apply Theme Rhythm Table (Light/Dark)
    AI->>Out: Inject <section class="slide [theme]">
    Note over Out: Contains .frame.grid-2-7-5 structure
```
**Sources:** [references/layouts.md:7-13](), [references/layouts.md:84-123]()

---

# Page: Theme Presets (references/themes.md)

# Theme Presets (references/themes.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/themes.md](references/themes.md)

</details>



This page documents the 5 curated color palettes designed to maintain the "Electronic Magazine × Electronic Ink" aesthetic. The theme system is built on strict CSS variable constraints to ensure visual harmony across all generated slides.

## Theme Architecture

The theme system relies on six specific CSS custom properties defined in the `:root` block of `assets/template.html`. These variables control the foreground (ink) and background (paper) colors, as well as their semi-transparent or tinted variants used for UI elements like borders and cards.

### CSS Custom Properties
The system uses the following variables to drive the entire UI:

| Variable | Description | Use Case |
| :--- | :--- | :--- |
| `--ink` | Primary text and line color | Headings, body text, primary borders. |
| `--ink-rgb` | RGB comma-separated values | Used for `rgba()` calculations for overlays. |
| `--paper` | Primary background color | The "canvas" of the slide. |
| `--paper-rgb` | RGB comma-separated values | Used for `rgba()` background transparency effects. |
| `--paper-tint` | Secondary background color | Used for "Card" components or slightly darker paper areas. |
| `--ink-tint` | Secondary foreground color | Used for secondary text or subtle UI lines. |

**Sources:**
- [references/themes.md:12-13]()
- [references/themes.md:23-28]()

---

## The 5 Preset Palettes

### 1. Ink Classic (Monocle Default) 🖋
The default choice, inspired by *Monocle* magazine and *A Book Apart* publications.
*   **Intended Use:** General sharing, business announcements, technology products.
*   **Tone:** Pure ink black + warm rice white; high contrast and classic magazine feel.

```css
--ink:#0a0a0b;
--ink-rgb:10,10,11;
--paper:#f1efea;
--paper-rgb:241,239,234;
--paper-tint:#e8e5de;
--ink-tint:#18181a;
```

### 2. Indigo Porcelain 🌊
*   **Intended Use:** Research, data sharing, engineering culture, technical keynotes.
*   **Tone:** Deep indigo + porcelain white; calm, rational, and scholarly.

```css
--ink:#0a1f3d;
--ink-rgb:10,31,61;
--paper:#f1f3f5;
--paper-rgb:241,243,245;
--paper-tint:#e4e8ec;
--ink-tint:#152a4a;
```

### 3. Forest Ink 🌿
*   **Intended Use:** Sustainability, culture, non-fiction, outdoor brands.
*   **Tone:** Deep forest green + ivory; steady and breathable, reminiscent of vintage *National Geographic*.

```css
--ink:#1a2e1f;
--ink-rgb:26,46,31;
--paper:#f5f1e8;
--paper-rgb:245,241,232;
--paper-tint:#ece7da;
--ink-tint:#253d2c;
```

### 4. Kraft Paper 🍂
*   **Intended Use:** Nostalgia, literature, history, independent magazines, handmade brands.
*   **Tone:** Deep brown + warm beige; warm and aged, like a kraft envelope.

```css
--ink:#2a1e13;
--ink-rgb:42,30,19;
--paper:#eedfc7;
--paper-rgb:238,223,199;
--paper-tint:#e0d0b6;
--ink-tint:#3a2a1d;
```

### 5. Dune 🌙
*   **Intended Use:** Arts, design, creative fashion, gallery brochures.
*   **Tone:** Charcoal grey + sand; restrained, high-end, and neutral.

```css
--ink:#1f1a14;
--ink-rgb:31,26,20;
--paper:#f0e6d2;
--paper-rgb:240,230,210;
--paper-tint:#e3d7bf;
--ink-tint:#2d2620;
```

**Sources:**
- [references/themes.md:17-93]()

---

## Implementation Data Flow

The following diagram illustrates how a chosen theme preset propagates from the reference file to the final rendered HTML.

### Theme Application Logic
Title: "Theme Variable Injection Process"
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent (e.g. 'Make it look techy')"]
        Agent["AI Agent (SKILL.md Step 2)"]
    end

    subgraph "Code Entity Space"
        ThemesMD["references/themes.md"]
        TemplateHTML["assets/template.html"]
        RootBlock[":root { ... }"]
        CSSVars["--ink, --paper, etc."]
    end

    User -->|Triggers| Agent
    Agent -->|Lookup| ThemesMD
    ThemesMD -->|Provides Hex Values| Agent
    Agent -->|Write/Replace| RootBlock
    RootBlock -->|Contains| CSSVars
    TemplateHTML -->|Hosts| RootBlock
    CSSVars -->|Drive| SlideUI[".frame / .h-hero / .card"]
```

**Sources:**
- [references/themes.md:9-13]()
- [references/themes.md:111-115]()

---

## Governance Rules

To maintain the high-quality aesthetic of the Guizang PPT Skill, the following rules are strictly enforced:

### 1. No Custom Hex Values
The AI agent must not accept custom hex codes from users. If a user requests a custom color, the agent should politely decline and present the 5 presets as the only valid options [references/themes.md:119]().

### 2. Single Theme Per Deck
Mixing themes within a single presentation is forbidden. A deck must maintain a consistent palette from the cover to the final slide to ensure visual continuity [references/themes.md:111]().

### 3. Variable-Only Styling
No colors should be hardcoded in the HTML body or within additional `<style>` blocks. All elements must use `var(--ink)` or `var(--paper)` to ensure that switching themes in the `:root` block updates the entire document instantly [references/themes.md:120]().

### 4. Compatibility with WebGL
The WebGL shaders (Holographic Dispersion and Spiral Vortex) are designed to be neutral (gold/silver tones) and are compatible with all 5 theme presets without modification [references/themes.md:112]().

### 5. Automatic Border/Icon Adaptation
The codebase utilizes `currentColor` for borders and Lucide icons. These elements automatically inherit the text color of their parent section (either `--ink` or `--paper` depending on whether the slide is a `.hero` or standard slide), requiring no manual color overrides [references/themes.md:113]().

### Theme Selection Guide
Title: "Theme Selection Logic (System-to-Code Mapping)"
```mermaid
graph LR
    subgraph "Requirement (NL)"
        Tech["AI / Tech / Product"]
        Culture["Culture / Observation"]
        Design["Art / Brand / Design"]
        History["History / Literature"]
        Default["General / Business"]
    end

    subgraph "Theme Preset (Code)"
        Indigo["Indigo Porcelain"]
        Forest["Forest Ink"]
        Dune["Dune"]
        Kraft["Kraft Paper"]
        Ink["Ink Classic"]
    end

    Tech --> Indigo
    Culture --> Forest
    Design --> Dune
    History --> Kraft
    Default --> Ink
```

**Sources:**
- [references/themes.md:97-105]()
- [references/themes.md:116-121]()

---

# Page: Component Library (references/components.md)

# Component Library (references/components.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/components.md](references/components.md)

</details>



This page catalogs the UI primitives and visual building blocks available in the `guizang-ppt-skill`. These components are pre-styled in `assets/template.html` and are designed to maintain a consistent "Electronic Magazine" aesthetic.

## Overview of Visual Language

The component library bridges the gap between raw content and structured slide design. It relies on a specific typographic hierarchy and a set of layout-agnostic UI widgets.

### Natural Language to Code Entity Mapping

The following diagram maps design concepts to their specific CSS class implementations and data structures.

**Component Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Metadata Bars"]
        B["Data Visualization"]
        C["Emphasis Elements"]
        D["Content Containers"]
        E["Images & Media"]
    end

    subgraph "Code Entity Space (assets/template.html)"
        A1[".chrome & .foot"]
        B1[".stat & .plat"]
        C1[".callout & .ghost"]
        D1[".pillar & .rowline"]
        E1["figure.tile > .frame-img"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1

    A1 -.->|Provides| "Page numbers & Act titles"
    B1 -.->|Provides| "Numerical metrics & Platform stats"
    C1 -.->|Provides| "Quotes & Background decorative text"
    D1 -.->|Provides| "Grid-based concept cards & Lists"
    E1 -.->|Provides| "Cropped image containers with captions"
```
**Sources:** [references/components.md:1-19](), [assets/template.html:1-50]()

---

## Typography Hierarchy

Typography is the most critical constraint in the system. Mixing fonts or ignoring the hierarchy breaks the magazine aesthetic.

| Class | Purpose | Font Family | Size |
| :--- | :--- | :--- | :--- |
| `.display` | Large English Hero text | Playfair Display 700 | 11vw |
| `.display-zh` | Large Chinese Hero titles | Noto Serif SC 700 | 7.8vw |
| `.h1-zh` | Main page title | Noto Serif SC 700 | 4.6vw |
| `.body-zh` | **Body text (Sans-serif)** | Noto Sans SC 400 | 1.22vw |
| `.kicker` | Small label above titles | IBM Plex Mono | 12px |
| `.big-num` | Giant numbers | Playfair Display 800 | 10vw |

**Core Rules:**
*   **Serif (`-zh` / `serif-en`):** Used for "Visual Emphasis" (titles, quotes, numbers) [references/components.md:60-60]().
*   **Sans-serif (`sans-zh`):** Used for "Information Density" (descriptions, long paragraphs) [references/components.md:61-61]().
*   **Monospace (`mono`):** Used for "Decorative Rhythm" (labels, meta-info, footers) [references/components.md:62-62]().

**Sources:** [references/components.md:44-62]()

---

## Structural Components

### Chrome & Foot (Metadata Bars)
Every slide (except specific Hero covers) should include these bars to maintain the magazine structure.

*   **Chrome:** Top bar. The `right` section always contains the page number `NN / TOTAL` [references/components.md:93-93]().
*   **Foot:** Bottom bar. Contains the project title and the current "Act" description [references/components.md:86-90]().

### Callout (Quote Boxes)
Used for key takeaways or quotes.
*   Uses `.q-big` for the text and `.cite` for the attribution [references/components.md:104-108]().
*   On `hero` slides, add `z-index: 2` to ensure visibility over the WebGL background [references/components.md:113-113]().

### Stat & Platform Cards
*   **Stat:** A three-part structure: `.m` (label) → `.n` (giant number) → `.l` (description) [references/components.md:123-127]().
*   **Plat:** Specifically for social media metrics (Weibo, Twitter, etc.) [references/components.md:146-151]().

**Sources:** [references/components.md:72-151]()

---

## Content Matrices

### Pillar Cards
Used for parallel concepts (usually in groups of 3).
*   Structure: `.ic` (Icon/Number) → `.t` (Title) → `.d` (Description) [references/components.md:196-200]().
*   Icons are integrated via **Lucide Icons** using `<i data-lucide="...">` [references/components.md:208-208]().

### Rowline (Table Rows)
A clean, list-based layout for items like file lists or feature sets.
*   Columns: `.k` (Keyword) | `.v` (Value/Description) | `.m` (Meta tag) [references/components.md:177-182]().

**Sources:** [references/components.md:172-212]()

---

## Image Handling (Figure & Frame)

The `figure` component is highly constrained to prevent layout breakage.

**Image Component Data Flow**
```mermaid
graph LR
    subgraph "Input Data"
        IMG["Image Source"]
        CAP["Caption Data"]
    end

    subgraph "CSS Constraints (assets/template.html)"
        H["Fixed height: Nvh"]
        P["object-position: top center"]
        O["overflow: hidden"]
    end

    subgraph "Output Component"
        T["figure.tile"]
        F[".frame-img"]
        FC[".frame-cap"]
    end

    IMG --> F
    CAP --> FC
    H --> F
    P --> F
    O --> F
    F --> T
    FC --> T
```

**Critical Constraints:**
1.  **Fixed Height:** Must use `height: Nvh` (e.g., `22vh`) rather than `aspect-ratio` to prevent grid overflow [references/components.md:257-259]().
2.  **Cropping:** Images are pinned to `top center`. Only the bottom may be cropped; never crop the sides or top as they contain the "identity" of the image [references/components.md:261-262]().
3.  **Captions:** Use `.frame-cap` with `.pf` (platform/name) and `.nb` (number/stat) [references/components.md:248-251]().

**Sources:** [references/components.md:237-262]()

---

## Visual Accents

*   **Ghost Text:** Giant, low-opacity background text (usually 1-2 words) used for decorative atmosphere [references/components.md:18-18]().
*   **Highlight:** Inline markers for emphasizing specific words within a paragraph [references/components.md:19-19]().
*   **Tag Capsules:** Small, bordered containers for categorizing items or listing attributes [references/components.md:227-233]().
*   **Kicker:** Small uppercase text placed directly above a heading to provide context [references/components.md:220-224]().

**Sources:** [references/components.md:218-233]()

---

# Page: Quality Checklist (references/checklist.md)

# Quality Checklist (references/checklist.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/checklist.md](references/checklist.md)

</details>



This page details the tiered quality system used to ensure that generated presentations meet the "Electronic Magazine × Electronic Ink" aesthetic standards. The system is categorized into four priority levels (P0–P3), ranging from critical functional blockers to minor visual polish.

## P0: Critical Blockers (Functional & Structural)

P0 items are non-negotiable requirements. Failure to adhere to these results in broken layouts, unreadable text, or a complete loss of the intended design system.

### 0. Class Pre-flight Verification
The most frequent cause of broken layouts is using CSS classes in a slide that are not defined in the `template.html` `<style>` block. If a class is missing, the browser falls back to default browser styling, breaking the magazine aesthetic [references/checklist.md:11-15]().

*   **Action**: Before generating content, the system must `Read` `assets/template.html` to verify the existence of classes like `.h-hero`, `.grid-2-7-5`, `.pipeline`, and `.stat-card` [references/checklist.md:17-19]().
*   **Correction**: If a class is missing, it must be added to the `<style>` block of `template.html` rather than being written as inline styles on individual slides [references/checklist.md:20-21]().

### 1. Iconography Standards
Emoji (🎯, 💡) are strictly forbidden as they degrade the professional magazine aesthetic. All icons must use the **Lucide** library via CDN [references/checklist.md:23-27]().

### 2. Image Cropping and Containers
To prevent images from breaking the grid or overflowing the viewport, specific container rules apply:
*   **Rule**: Images must only be cropped from the bottom. Top and sides must remain intact [references/checklist.md:39-41]().
*   **Implementation**: Use a fixed `height` (e.g., `26vh`) with `overflow: hidden`. The `img` tag should use `object-fit: cover` and `object-position: top` [references/checklist.md:43-51]().
*   **Forbidden**: Never use `aspect-ratio` inside a grid container as it can force the container to expand beyond its bounds [references/checklist.md:53-58]().

### 3. Theme Switching and WebGL Sync
The WebGL background system relies on the `go(n)` function to toggle opacity between `canvas#bg-dark` and `canvas#bg-light`.
*   **Requirement**: Every slide **must** explicitly include a theme class: `hero light`, `hero dark`, `light`, or `dark` [references/checklist.md:68-70]().
*   **Logic**: If a deck is entirely `light`, the body may never receive the `light-bg` class, causing the dark canvas to remain visible and creating a "muddy" or gray appearance [references/checklist.md:62-66]().

### 4. Typography Hierarchy
*   **Size Constraints**: `h-hero` is limited to 10vw and a maximum of 5 characters. `h-xl` is used for titles between 6vw-7vw [references/checklist.md:98-104]().
*   **Font Families**: Titles and quotes must use **Serif** fonts (Noto Serif SC); body text and descriptions must use **Sans-serif** (Noto Sans SC); metadata and code must use **Monospace** [references/checklist.md:110-117]().

---

## P1: Rhythm and Consistency

P1 rules focus on the "breathability" and logical flow of the deck.

### Theme Rhythm Planning
A deck must follow a "Theme Rhythm Table" to avoid visual fatigue.
*   **Hard Rule**: No more than 3 consecutive slides of the same theme [references/checklist.md:81]().
*   **Balance**: Decks longer than 8 slides must contain at least one `hero dark` and one `hero light` slide [references/checklist.md:81]().
*   **Logic**: Layouts like "A vs B Comparison" or "Pipeline" require `light` backgrounds for clarity, while "Hero Questions" or "Act Dividers" should use `hero dark` for impact [references/checklist.md:82-86]().

### Terminology and Metadata
*   **Consistency**: English/Chinese terminology must be unified (e.g., always use "Pipeline", not a mix of "Pipeline" and "流水线") [references/checklist.md:160-168]().
*   **Metadata Distinction**: The `.chrome` element (header) is for navigation/tags; the `.kicker` is a unique lead-in for the specific slide's title. They should never contain the same text [references/checklist.md:89-96]().

---

## P2: Visual Polish

P2 details refine the WebGL interaction and fine-grained alignment.

### WebGL Mask Opacity
The visibility of the background shaders is controlled by the mask opacity on the `.slide` container [references/checklist.md:177-178]():
| Slide Type | Mask Opacity | Purpose |
| :--- | :--- | :--- |
| **Dark Hero** | 12-15% | High shader visibility for impact |
| **Light Hero** | 16-20% | Subtle shader movement |
| **Standard Slide** | 92-95% | Near-solid background for maximum readability |

### Alignment and Frames
*   **Layout 4 (Left Text/Right Image)**: Use `justify-content: space-between` on the text column to pin the title to the top and the callout to the bottom [references/checklist.md:195-197]().
*   **Corner Radii**: Images (`.frame-img`) should have a subtle `4px` border-radius. Values exceeding `8px` are prohibited as they look like mobile app UIs rather than magazines [references/checklist.md:201-203]().

---

## P3: Operational Details

P3 covers the technical "hygiene" of the HTML file.
*   **Paths**: All images must use relative paths (e.g., `images/photo.png`) [references/checklist.md:209-211]().
*   **Page Numbers**: While the navigation dots are dynamic, the page numbers in the `.chrome` area (e.g., `05 / 27`) are static and must be manually updated [references/checklist.md:213-216]().
*   **Viewport Stability**: Use `min-height: 80vh` instead of `100vh` to prevent content from being cut off by browser toolbars [references/checklist.md:221-223]().

---

## System Architecture: Quality Enforcement

The following diagram illustrates how the Quality Checklist interacts with the code entities during the generation process.

### Quality Logic Flow
Title: "Quality Logic & Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["Theme Rhythm Planning"]
        R2["Class Pre-flight Check"]
        R3["Image Cropping Rules"]
    end

    subgraph "Code Entities (assets/template.html)"
        CSS["<style> Block"]
        JS_GO["function go(n)"]
        BODY["<body class='...'>"]
    end

    subgraph "Generated Content (index.html)"
        SLIDE["div.slide"]
        FIG["figure.frame-img"]
        META["div.chrome"]
    end

    R1 -->|Enforces| SLIDE
    SLIDE -->|Reads classList| JS_GO
    JS_GO -->|Updates| BODY
    
    R2 -->|Validates| CSS
    CSS -->|Styles| SLIDE
    
    R3 -->|Controls| FIG
    FIG -->|Uses| CSS
    
    META -->|Static Content| R1
```
Sources: [references/checklist.md:11-22](), [references/checklist.md:62-72](), [references/checklist.md:177-184]()

### Pre-flight Validation Diagram
Title: "P0 Pre-flight Validation Sequence"
```mermaid
sequenceDiagram
    participant AI as AI Agent
    participant TMPL as assets/template.html
    participant SKEL as references/layouts.md
    participant OUT as index.html

    AI->>TMPL: Read <style> block
    AI->>SKEL: Select Layout Skeleton (e.g., Layout 6)
    Note over AI: Check if .grid-6 exists in TMPL style
    alt Class Exists
        AI->>OUT: Generate Slide with class="grid-6"
    else Class Missing
        AI->>TMPL: Append .grid-6 to <style>
        AI->>OUT: Generate Slide with class="grid-6"
    end
    AI->>OUT: Apply object-position: top to images
```
Sources: [references/checklist.md:11-21](), [references/checklist.md:43-51]()

## Final Self-Check Checklist

| Category | Item | Verification |
| :--- | :--- | :--- |
| **Pre-flight** | CSS Class Check | `Read template.html` style block? [references/checklist.md:233]() |
| **Pre-flight** | Rhythm Table | No 3+ consecutive same-theme slides? [references/checklist.md:235-236]() |
| **Content** | Iconography | All icons use `<i data-lucide="...">`? [references/checklist.md:241]() |
| **Content** | Terminology | Terms like "Pipeline" used consistently? [references/checklist.md:242]() |
| **Typography** | Font Hierarchy | Serif for titles, Sans for body? [references/checklist.md:110-115]() |
| **Visuals** | Image Cropping | `object-position: top` applied? [references/checklist.md:51]() |
| **Visuals** | WebGL Sync | Every slide has `light` or `dark` class? [references/checklist.md:69]() |

Sources: [references/checklist.md:227-247]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the legal framework governing the `guizang-ppt-skill` repository. The project is released under the **MIT License**, a permissive free software license that allows for high flexibility in use, modification, and distribution while maintaining a standard disclaimer of warranty.

## License Overview

The repository is owned and copyrighted by **op7418 (歸藏)** as of 2026 [LICENSE:3-3](). The MIT License is chosen to encourage the adoption of the "Electronic Magazine × Electronic Ink" aesthetic in automated presentation generation workflows.

### Permitted Actions
Under the terms of the MIT License, any person obtaining a copy of the software and associated documentation files is granted permission to:
*   **Use**: Execute the skill within `Claude Code` or other environments [LICENSE:5-7]().
*   **Copy & Distribute**: Share the original or modified source code [LICENSE:8-9]().
*   **Modify**: Alter the CSS layout engine, WebGL shaders, or AI prompt logic [LICENSE:7-7]().
*   **Merge & Sublicense**: Incorporate the code into larger projects or commercial products [LICENSE:7-9]().
*   **Sell**: Sell copies of the software as part of a package or service [LICENSE:8-9]().

### Compliance Requirements
The license imposes one primary condition for all users and redistributors:
*   **Preservation of Notice**: The original copyright notice and the permission notice must be included in all copies or substantial portions of the software [LICENSE:12-13]().

**Sources:**
* [LICENSE:1-22]()

---

## Technical Implementation of Licensing Terms

The following diagram illustrates how the license governs the interaction between the "Natural Language Space" (User Intent) and the "Code Entity Space" (Repository Assets).

### Diagram: License Governance Flow

| Type | Description |
| :--- | :--- |
| **User Entity** | The individual or organization interacting with the repository. |
| **Code Entity** | The specific files and logic defined in the `guizang-ppt-skill` codebase. |
| **Legal Boundary** | The MIT License wrapper defining the transition of rights. |

**License Interaction Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Actions)"
        A["'Install this skill'"]
        B["'Modify the WebGL shader'"]
        C["'Distribute custom templates'"]
    end

    subgraph "Legal Boundary (MIT License)"
        L1["Copyright Notice (c) 2026 op7418"]
        L2["Permission Grant"]
        L3["Warranty Disclaimer"]
    end

    subgraph "Code Entity Space (Repository Assets)"
        F1["assets/template.html"]
        F2["references/themes.md"]
        F3["SKILL.md"]
        F4["LICENSE"]
    end

    A --> L2
    B --> L2
    C --> L2
    
    L2 -.->|"Governs Access"| F1
    L2 -.->|"Governs Logic"| F3
    L1 -.->|"Must be included in"| F4
    L3 -.->|"Protects Author of"| F1
```
**Sources:**
* [LICENSE:3-13]()

---

## Warranty and Liability Disclaimer

The software is provided on an "AS IS" basis. This section clarifies the limits of the author's responsibility regarding the performance or output of the `guizang-ppt-skill`.

### Disclaimer Table

| Provision | Description | Code Reference |
| :--- | :--- | :--- |
| **No Warranty** | No guarantees of merchantability or fitness for a particular purpose (e.g., specific presentation outcomes). | [LICENSE:15-17]() |
| **Liability Limit** | The author (`op7418`) is not liable for any claims, damages, or other liability arising from the use of the code. | [LICENSE:17-21]() |
| **Scope of Protection** | Applies to contract actions, torts, or any other dealings related to the software. | [LICENSE:19-21]() |

### Data Flow of Liability Protection
This diagram bridges the functional execution of the code to the legal protections afforded to the author.

**Liability Protection Mapping**
```mermaid
graph LR
    subgraph "Code Execution (Code Entity Space)"
        E1["bootGL() Execution"]
        E2["go(n) Navigation"]
        E3["CSS Grid Rendering"]
    end

    subgraph "Outcome Space"
        O1["Visual Glitch"]
        O2["Runtime Error"]
        O3["Data Loss"]
    end

    subgraph "Legal Shield (License Disclaimer)"
        D["THE SOFTWARE IS PROVIDED 'AS IS'"]
    end

    E1 --> O1
    E2 --> O2
    E3 --> O3

    O1 --> D
    O2 --> D
    O3 --> D
```

**Sources:**
* [LICENSE:15-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [assets/template.html](assets/template.html)
- [references/checklist.md](references/checklist.md)
- [references/components.md](references/components.md)
- [references/layouts.md](references/layouts.md)
- [references/themes.md](references/themes.md)

</details>



This page defines the technical terms, CSS class hierarchies, and design concepts used in the `guizang-ppt-skill`. It serves as a bridge between the high-level "Electronic Magazine" aesthetic and the specific code entities in `template.html` and the `references/` library.

## 1. Core Design Concepts

These terms define the structural and aesthetic rules that the AI agent must follow during generation.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Hero Page** | A slide with high visual impact, featuring a thin background mask (12-16% opacity) that allows the WebGL background to be clearly visible. Used for covers and transitions. | `.slide.hero` [assets/template.html:51-53]() |
| **Non-Hero Page** | A content-heavy slide with a thick background mask (78% opacity) to ensure text readability. | `.slide:not(.hero)` [assets/template.html:47-50]() |
| **Theme Rhythm** | The deliberate alternation between `light` and `dark` themes and `hero`/`non-hero` states to prevent visual fatigue. | `references/layouts.md` [references/layouts.md:84-108]() |
| **Pre-flight Check** | The mandatory step of reading the `<style>` block in the target HTML file to ensure all layout classes are defined before populating content. | `SKILL.md` [SKILL.md:130-143]() |
| **Chrome** | The "Magazine Header" containing metadata like section titles and page numbers. | `.chrome` [assets/template.html:60-62]() |
| **Foot** | The "Magazine Footer" containing the deck title and act markers. | `.foot` [assets/template.html:63-65]() |

**Sources:** [SKILL.md:130-143](), [assets/template.html:47-65](), [references/layouts.md:84-108]()

---

## 2. Technical Mapping: Natural Language to Code

The following diagrams map the conceptual requirements provided by a user to the specific code entities used in the implementation.

### 2.1 Aesthetic Mapping
This diagram shows how the "Electronic Magazine" visual style is translated into specific CSS variables and font stacks.

**Title: Aesthetic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Electronic Ink' Style"]
        B["'Magazine Typography'"]
        C["'WebGL Background'"]
    end

    subgraph "Code Entity Space (template.html)"
        A --> D[":root { --ink, --paper }"]
        B --> E["--serif-zh: Noto Serif SC"]
        B --> F["--sans-zh: Noto Sans SC"]
        B --> G["--mono: IBM Plex Mono"]
        C --> H["canvas#bg-dark"]
        C --> I["canvas#bg-light"]
    end

    D --- J["references/themes.md"]
    E --- K[".display, .h1-zh, .lead"]
    F --- L[".body-zh"]
    G --- M[".kicker, .meta, .chrome"]
```
**Sources:** [assets/template.html:11-38](), [references/themes.md:1-29](), [references/components.md:40-68]()

### 2.2 Component Mapping
This diagram maps common presentation elements to the specific HTML/CSS structures provided in the `references/` library.

**Title: Component to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Req1["'Show 6 Key Metrics'"]
        Req2["'Process Flow'"]
        Req3["'Quote with Image'"]
        Req4["'Section Divider'"]
    end

    subgraph "Code Entity Space (layouts.md & components.md)"
        Req1 --> C1[".grid-6 > .stat-card"]
        Req2 --> C2[".pipeline > .step"]
        Req3 --> C3[".frame.grid-2-7-5 > .callout + .frame-img"]
        Req4 --> C4[".slide.hero.dark > .h-hero"]
    end
```
**Sources:** [references/layouts.md:127-220](), [references/components.md:99-130](), [references/components.md:237-253]()

---

## 3. CSS Class Glossary

### 3.1 Typography Hierarchy
These classes enforce the "Serif for emphasis, Sans for density" rule.

| Class | Purpose | Implementation Details |
|:---|:---|:---|
| `.h-hero` | Largest title (10vw) | Serif English/Chinese, used in Hero slides. [assets/template.html:76-77]() |
| `.h-xl` | Large title (6-7vw) | Serif, used for major content headers. [references/checklist.md:104-104]() |
| `.lead` | Intro paragraph | Serif, 1.9vw, lower opacity (0.85). [assets/template.html:83-83]() |
| `.body-zh` | Main body text | **Non-serif**, 1.22vw, line-height 1.75. [assets/template.html:81-81]() |
| `.kicker` | Pre-title hook | Mono, 12px, uppercase, 0.3em letter spacing. [assets/template.html:75-75]() |

### 3.2 Layout & Grid System
The system uses a 12-column-equivalent grid for complex layouts.

| Class | Implementation | Use Case |
|:---|:---|:---|
| `.grid-2-7-5` | `grid-template-columns: 7fr 5fr` | Left text (wide), Right image (narrow). [assets/template.html:108-108]() |
| `.grid-2-8-4` | `grid-template-columns: 8fr 4fr` | Extreme focus on left content. [assets/template.html:109-109]() |
| `.grid-6` | `repeat(3, 1fr)` x `repeat(2, 1fr)` | 3x2 Matrix for `.stat-card`. [assets/template.html:94-94]() |
| `.frame-img` | `overflow: hidden` | Container for images; uses `object-fit: cover`. [assets/template.html:112-115]() |

**Sources:** [assets/template.html:70-115](), [references/components.md:40-68]()

---

## 4. State Management (Navigation JS)

The PPT state is managed by a global variable and a transition function in `template.html`.

### 4.1 Key Entities
*   `cur`: Integer tracking the current slide index (0-based). [assets/template.html:252-252]()
*   `go(n)`: The core navigation function. It updates `cur`, applies `transform: translateX` to `#deck`, and toggles the `light-bg` class on `body`. [assets/template.html:262-276]()
*   `wheelAcc`: An accumulator for mouse wheel events to prevent rapid slide skipping (debounce logic). [assets/template.html:253-253]()

### 4.2 Theme Switching Logic
The `go(n)` function inspects the `classList` of the target slide. If the slide contains `light`, it adds `light-bg` to the body, which triggers the WebGL canvas transition via CSS:

```mermaid
sequenceDiagram
    participant JS as go(n)
    participant Body as body.classList
    participant CanvasD as canvas#bg-dark
    participant CanvasL as canvas#bg-light

    JS->>Body: add/remove "light-bg"
    alt light-bg added
        Body-->>CanvasD: opacity: 0 (transition 1.2s)
        Body-->>CanvasL: opacity: 1 (transition 1.2s)
    else light-bg removed
        Body-->>CanvasD: opacity: 1
        Body-->>CanvasL: opacity: 0
    end
```
**Sources:** [assets/template.html:33-38](), [assets/template.html:262-276]()

---

## 5. Theme Variables (CSS Custom Properties)

Every theme defined in `references/themes.md` must provide exactly these six variables to be compatible with the system.

| Variable | Description | Use Case |
|:---|:---|:---|
| `--ink` | Primary foreground color | Text, icons, borders in `light` mode. |
| `--ink-rgb` | RGB triplet of `--ink` | Used for `rgba()` backgrounds and masks. |
| `--paper` | Primary background color | Page background in `light` mode. |
| `--paper-rgb` | RGB triplet of `--paper` | Used for `rgba()` masks on `light` slides. |
| `--paper-tint` | Secondary background | Subtle backgrounds for cards or tags. |
| `--ink-tint` | Secondary foreground | Subtle text or borders in `dark` mode. |

**Sources:** [assets/template.html:11-21](), [references/themes.md:22-29]()