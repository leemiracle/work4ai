<!-- source: DeepWiki mcp.deepwiki.com · repo op7418/guizang-ppt-skill · page 2 The SKILL.md Workflow · fetched 2026-11-19 -->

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

