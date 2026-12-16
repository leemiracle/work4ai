<!-- source: DeepWiki mcp.deepwiki.com · repo tw93/Kami · page 6 Content & Writing Standards · fetched 2026-11-19 -->

# Content & Writing Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/diagrams.md](references/diagrams.md)
- [references/writing.md](references/writing.md)

</details>



The Kami framework is built on the philosophy that good typography with poor content is merely "polished mediocrity" [references/writing.md:3-3](). This page outlines the core writing strategy, document-specific content rules, and the editorial rhythm required to maintain the "Kami style."

## Core Content Principles

Kami enforces shared principles across all document types to ensure clarity, authority, and professional judgment.

### 1. Data Over Adjectives
Avoid subjective descriptors like "significant growth" or "fast performance." Every sentence must survive the question: "How much, specifically?" [references/writing.md:9-14](). If a specific number or delta cannot be provided, the statement should be removed rather than fluffed with adjectives.

### 2. Judgment Over Execution
Kami content moves beyond task lists. While junior writing focuses on "what" and mid-level on "how," senior-level content in Kami must emphasize **why** a decision was made and how that judgment was proven correct [references/writing.md:16-22]().

### 3. Distinctive Phrasing
Avoid industry clichés and jargon such as "leverage," "unlock," or "digital transformation paradigms" [references/writing.md:23-28](). Distinctive, original phrasing is more memorable and signals a thinking individual rather than a generic template.

### 4. Honest Boundaries & Sources
Precision is favored over fabrication. If an exact figure is unknown, an honest magnitude is preferred over false precision [references/writing.md:30-34](). Furthermore, Kami prioritizes official sources (docs, press releases, filings) over generic media or LLM hallucinations [references/writing.md:36-38]().

---

## The Writing-to-Code Bridge

The writing standards are not just abstract rules; they are enforced by specific code entities and CSS classes. The following diagram illustrates how natural language concepts map to technical implementations within the repository.

**Writing Logic to Entity Mapping**

```mermaid
graph TD
    subgraph ["Natural Language Space"]
        ["A_Data"] --> ["Quantifiable Metrics"]
        ["B_Judgment"] --> ["Thesis/Claim Paragraphs"]
        ["C_Emphasis"] --> ["Visual Rhythm"]
    end

    subgraph ["Code Entity Space"]
        ["Quantifiable Metrics"] --> ["Metric_Cards"]
        ["Thesis/Claim Paragraphs"] --> ["Section_Heads"]
        ["Visual Rhythm"] --> ["HL_Span"]
    end

    ["Metric_Cards"] --- ["div.metrics in templates"]
    ["Section_Heads"] --- ["h2, h3 in templates"]
    ["HL_Span"] --- ["span.hl { color: var(--brand) }"]

    style ["Metric_Cards"] stroke-width:2px
    style ["Section_Heads"] stroke-width:2px
    style ["HL_Span"] stroke-width:2px
```
Sources: [references/writing.md:64-64](), [references/writing.md:88-88](), [references/writing.md:150-150]()

---

## Document-Specific Strategies

Kami provides specific content frameworks for different archetypes. For full details, see **[Writing Rules by Document Type](#6.1)**.

| Document Type | Primary Goal | Target Metric |
| :--- | :--- | :--- |
| **One-Pager** | 30-second comprehension | 400–600 CN characters / 200-350 EN words [references/writing.md:70-70]() |
| **Long Doc** | Independent chapter thesis | Every chapter opens with a "claim paragraph" [references/writing.md:86-86]() |
| **Letter** | Editorial/Formal tone | Paragraph spacing ≥ 10pt [references/writing.md:107-107]() |
| **Portfolio** | Visual-first outcomes | Every outcome must be quantifiable [references/writing.md:134-134]() |
| **Resume** | Role/Action/Impact triad | Strictly 2 A4 pages [references/writing.md:144-144]() |
| **Equity Report** | Investment Thesis | Parallel logic: Bull/Bear cases [SKILL.md:112-112]() |
| **Changelog** | Release Clarity | tw93/Mole format [SKILL.md:113-113]() |

---

## Editorial Style & Emphasis Rhythm

Kami utilizes a specific "Emphasis Rhythm" to guide the reader's eye without cluttering the page. For technical implementation details, see **[Editorial Style & Emphasis Rhythm](#6.2)**.

### Emphasis Rules
*   **No Bold**: Do not use `font-weight: bold`. It breaks the single-weight design language. Use `<span class="hl">` which applies `color: var(--brand)` (Ink Blue) instead [references/writing.md:182-182]().
*   **Density**: Limit to ≤ 2 emphasized items per line [references/writing.md:173-173]().
*   **Targets**: Only emphasize quantifiable numbers or distinctive phrases; never adjectives [references/writing.md:174-175]().

### Number Formatting Standards
Consistent formatting is required to maintain professional polish:
*   **Thousands**: Use commas (e.g., `5,000+`) [references/writing.md:179-179]().
*   **Percentages**: No space before the symbol (e.g., `90%`) [references/writing.md:180-180]().
*   **Arrows**: Use the `->` character sequence rather than the Unicode `→` in English contexts to avoid rendering inconsistencies [references/writing.md:183-183]().

---

## Editorial Checklist

Before a document is considered "production-ready," it must pass the following audit:

1.  **Jargon Purge**: Remove "leverage," "unlock," or "pioneer" [references/writing.md:195-195]().
2.  **Claim Check**: Does every paragraph's first sentence stand alone as a claim? [references/writing.md:196-196]().
3.  **Emphasis Audit**: Are brand-colored spans limited to numbers and unique phrases? [references/writing.md:199-200]().
4.  **Constraint Check**: Does the page count match the template (e.g., Resume is exactly 2 pages)? [references/writing.md:203-203]().

**Content Validation Pipeline**

```mermaid
graph LR
    ["Draft"] --> ["A_Jargon_Scan"]
    ["A_Jargon_Scan"] --> ["B_Data_Verification"]
    ["B_Data_Verification"] --> ["C_Emphasis_Check"]
    ["C_Emphasis_Check"] --> ["D_Build_Verification"]
    
    subgraph ["scripts/build.py"]
        ["D_Build_Verification"] --> ["CSS Violation Scanner"]
        ["D_Build_Verification"] --> ["Page Count Check"]
    end
```
Sources: [references/writing.md:191-204](), [SKILL.md:102-113]()

---
**Child Pages:**
*   [Writing Rules by Document Type](#6.1)
*   [Editorial Style & Emphasis Rhythm](#6.2)

Sources: [references/writing.md:1-204](), [SKILL.md:1-118](), [references/diagrams.md:9-27]()

---

