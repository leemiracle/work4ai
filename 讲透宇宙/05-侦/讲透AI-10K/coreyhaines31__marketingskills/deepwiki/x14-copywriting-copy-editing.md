<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Copywriting & Copy Editing · fetched 2026-11-19 -->

# Copywriting & Copy Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/community-marketing/SKILL.md](skills/community-marketing/SKILL.md)
- [skills/community-marketing/evals/evals.json](skills/community-marketing/evals/evals.json)
- [skills/community-marketing/references/community-models.md](skills/community-marketing/references/community-models.md)
- [skills/copy-editing/SKILL.md](skills/copy-editing/SKILL.md)
- [skills/copy-editing/evals/evals.json](skills/copy-editing/evals/evals.json)
- [skills/copy-editing/references/checklist.md](skills/copy-editing/references/checklist.md)
- [skills/copy-editing/references/content-refresh.md](skills/copy-editing/references/content-refresh.md)
- [skills/copywriting/SKILL.md](skills/copywriting/SKILL.md)
- [skills/copywriting/evals/evals.json](skills/copywriting/evals/evals.json)
- [skills/copywriting/references/ai-tells.md](skills/copywriting/references/ai-tells.md)
- [skills/copywriting/references/copy-frameworks.md](skills/copywriting/references/copy-frameworks.md)
- [skills/seo-audit/evals/evals.json](skills/seo-audit/evals/evals.json)

</details>



## Purpose and Scope

This page documents the `copywriting` and `copy-editing` skills located in `skills/copywriting/SKILL.md` and `skills/copy-editing/SKILL.md`. These modular markdown knowledge bases guide AI agents through writing conversion-focused marketing copy, diagnosing existing drafts, executing systematic editing sweeps, identifying "AI tells," and refreshing outdated content using structured frameworks and reference files.

Sources: [skills/copywriting/SKILL.md:1-6](), [skills/copy-editing/SKILL.md:1-6]()

---

## Core Skills Architecture & System Overview

The copywriting and copy-editing capabilities operate as dual-mode skills. Depending on the input signal (blank slate, rough draft with voice, or line-level request), the system invokes either the generation pipeline or the editing pipeline.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL1["'Write homepage copy for SaaS'"]
        NL2["'Review and edit this copy'"]
        NL3["'Fix this headline'"]
    end

    subgraph "Code Entity Space"
        CW["skills/copywriting/SKILL.md"]
        CE["skills/copy-editing/SKILL.md"]
        CF["skills/copywriting/references/copy-frameworks.md"]
        AT["skills/copywriting/references/ai-tells.md"]
        CK["skills/copy-editing/references/checklist.md"]
        CR["skills/copy-editing/references/content-refresh.md"]
    end

    NL1 --> CW
    NL2 --> CE
    NL3 --> CE
    
    CW --> CF
    CW --> AT
    CE --> CK
    CE --> CR
    CE --> AT
```

Sources: [skills/copywriting/SKILL.md:1-6](), [skills/copy-editing/SKILL.md:1-27]()

---

## Copywriting Implementation & Protocols

The `copywriting` skill establishes strict prerequisites before generating any text. It reads `.agents/product-marketing.md` first to extract brand voice, positioning, and historical learnings [skills/copywriting/SKILL.md:12-18]().

### Situation Diagnosis

Before drafting, the agent categorizes the input into three distinct operational situations:
* **Situation A (Blank or slop):** Builds the argument from the brief and product context. Latitude on angle; zero latitude on facts [skills/copywriting/SKILL.md:48]().
* **Situation B (Real voice present):** Restores and refines an existing draft. Preserves vocabulary, emphasis, and argument structure while eliminating AI tells [skills/copywriting/SKILL.md:49]().
* **Situation C (Point edit):** Targets only requested modifications with minimal surrounding context adjustments [skills/copywriting/SKILL.md:50]().

### The Three-Question Gate
Every generated or retained line must pass three strict evaluation criteria:
1. **Can the reader picture it?** (Concrete scene over abstraction) [skills/copywriting/SKILL.md:67]()
2. **Can it be proven true or false?** (Falsifiable claim over decoration) [skills/copywriting/SKILL.md:68]()
3. **Could a competitor write this exact sentence?** (The swap test) [skills/copywriting/SKILL.md:69]()

Sources: [skills/copywriting/SKILL.md:12-78]()

---

## Copy Frameworks & Page Structures

The copywriting skill references `skills/copywriting/references/copy-frameworks.md` for headline formulas and landing page section layouts [skills/copywriting/references/copy-frameworks.md:1-12]().

### Headline Formula Taxonomy

| Category | Formula Pattern | Example |
|---|---|---|
| **Outcome-Focused** | `{Achieve desirable outcome} without {pain point}` | Understand how users experience your site without drowning in numbers [skills/copywriting/references/copy-frameworks.md:18-19]() |
| **Problem-Focused** | `Never {unpleasant event} again` | Never miss a sales opportunity again [skills/copywriting/references/copy-frameworks.md:34-35]() |
| **Audience-Focused** | `{Key feature} for {target audience}` | Advanced analytics for Shopify e-commerce [skills/copywriting/references/copy-frameworks.md:47-48]() |
| **Differentiation** | `The {category} that {key differentiator}` | The CRM that updates itself [skills/copywriting/references/copy-frameworks.md:63-64]() |
| **Proof-Focused** | `[Number] [people] use [product] to [outcome]` | 50,000 marketers use Drip to send better emails [skills/copywriting/references/copy-frameworks.md:70-71]() |

Sources: [skills/copywriting/references/copy-frameworks.md:12-76]()

---

## Copy Editing & The Seven Sweeps Framework

The `copy-editing` skill (`skills/copy-editing/SKILL.md`) implements a sequential, multi-pass editing process designed to catch systematic flaws without flattening the author's authentic voice.

```mermaid
graph TB
    subgraph "Natural Language Space"
        REQ["'Make this sound human' / 'Clean up this text'"]
    end

    subgraph "Code Entity Space"
        SKILL["skills/copy-editing/SKILL.md"]
        CHK["skills/copy-editing/references/checklist.md"]
        REF["skills/copy-editing/references/content-refresh.md"]
        
        S1["Sweep 1: Clarity"]
        S2["Sweep 2: Voice & Tone"]
        S3["Sweep 3: So What"]
        S4["Sweep 4: Prove It"]
        S5["Sweep 5: Specificity"]
        S6["Sweep 6: Heightened Emotion"]
        S7["Sweep 7: Zero Risk"]
    end

    REQ --> SKILL
    SKILL --> CHK
    CHK --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> S7
    SKILL --> REF
```

Sources: [skills/copy-editing/SKILL.md:29-32](), [skills/copy-editing/references/checklist.md:1-15]()

### The Seven Sweeps Passes

1. **Clarity:** Checks for confusing structures, pronoun ambiguity, and buried points [skills/copy-editing/SKILL.md:33-49]().
2. **Voice and Tone:** Validates consistency across brand personality and formality levels [skills/copy-editing/SKILL.md:60-75]().
3. **So What:** Evaluates whether every feature or claim answers "why should I care?" via benefit bridges [skills/copy-editing/SKILL.md:88-107]().
4. **Prove It:** Audits claims for missing social proof, stats, testimonials, or guarantees [skills/copy-editing/SKILL.md:121-143]().
5. **Specificity:** Replaces vague adjectives (`optimize`, `enhance`) with concrete metrics and timeframes [skills/copy-editing/SKILL.md:154-179]().
6. **Heightened Emotion:** Ensures pain points and aspirations evoke authentic feeling [skills/copy-editing/references/checklist.md:71-76]().
7. **Zero Risk:** Verifies risk reversals, trial details, and trust signals near call-to-action elements [skills/copy-editing/references/checklist.md:78-83]().

Sources: [skills/copy-editing/SKILL.md:29-181](), [skills/copy-editing/references/checklist.md:36-84]()

---

## AI Tells Blacklist

Both the copywriting and copy-editing skills enforce constraints against machine-generated writing patterns ("AI tells") defined in `skills/copywriting/references/ai-tells.md` and `skills/copy-editing/references/checklist.md`.

| Pattern Type | Rule / Scope | Description & Correction |
|---|---|---|
| **Contrast Reveal** | **Ban** | "It's not X, it's Y" / "Not because X. Because Y." State Y directly with evidence [skills/copywriting/references/ai-tells.md:41-53]() |
| **Negation List** | **Ban** | "No X, no Y, no Z." State what happens plainly next to the CTA [skills/copywriting/references/ai-tells.md:55-63]() |
| **Trailing Pile-On** | **Ban** | Complete claim followed by a comma and a string of `-ing` clauses or restatements [skills/copywriting/references/ai-tells.md:67-75]() |
| **Rhetorical Setup** | **Ban** | "The result?", "The catch?", "Why does this matter?" Delete question, keep answer [skills/copywriting/references/ai-tells.md:78-84]() |
| **Em Dashes** | **Ban in short copy**<br/>**Cap 1-2 in long** | Overuse of em dashes as default pauses in headers, ads, and subject lines [skills/copywriting/references/ai-tells.md:106-110]() |

Sources: [skills/copywriting/references/ai-tells.md:37-111](), [skills/copy-editing/references/checklist.md:85-95]()

---

## Content Refresh Workflow

Outdated content decay is managed through `skills/copy-editing/references/content-refresh.md`. When refreshing high-traffic or decayed pages, agents execute a gap analysis before rewriting [skills/copy-editing/references/content-refresh.md:1-24]().

### Gap Analysis Matrix
Agents map competing pages to identify missing subtopics:

| Subtopic / Element | Your Post | Competitor 1 | Competitor 2 | Competitor 3 |
|---|---|---|---|---|
| Core Definition | ✓ | ✓ | ✓ | ✓ |
| Comparison Table | ✗ | ✓ | — | ✓ |
| Current-Year Data | ✗ | ✓ | ✓ | ✓ |
| Uncovered Angle | ✗ | — | — | — |

Sources: [skills/copy-editing/references/content-refresh.md:22-44]()

---

## Evaluation Systems

Both skills validate performance via dedicated test suites (`skills/copywriting/evals/evals.json` and `skills/copy-editing/evals/evals.json`).

| Eval File | Test Focus | Key Assertions |
|---|---|---|
| `skills/copywriting/evals/evals.json` | SaaS Homepage Generation | Checks for product context, structured sections, CTA formulas, headline alternatives [skills/copywriting/evals/evals.json:4-18]() |
| `skills/copy-editing/evals/evals.json` | Seven Sweeps Application | Validates clarity, voice consistency, specificity, and rewriting quality [skills/copy-editing/evals/evals.json:4-18]() |

Sources: [skills/copywriting/evals/evals.json:1-100](), [skills/copy-editing/evals/evals.json:1-82]()

---

