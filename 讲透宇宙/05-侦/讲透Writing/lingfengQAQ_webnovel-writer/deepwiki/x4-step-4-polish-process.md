<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · extra page Step 4: Polish Process · fetched 2026-11-12 -->

# Step 4: Polish Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md
- webnovel-writer/skills/webnovel-write/references/polish-guide.md

</details>



## Purpose and Scope

Step 4 implements a mandatory five-stage polish pipeline that transforms reviewed chapter drafts into publication-ready text. This step executes **after** the five-dimensional parallel review (Step 3) and **before** data extraction (Step 5). The polish process enforces quality gates through automated detection, fixes critical narrative issues, and ensures output naturalness while respecting immutable narrative constraints ("redlines").

This process is governed by the `polish-guide.md` which defines the boundary between style transformation (Step 2B) and quality/issue fixing (Step 4).

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:1-18]()

---

## Sequential Sub-step Architecture

The polish process enforces a strict sequential order with mandatory checkpoints. Each sub-step must complete before the next can begin, and skipping any sub-step invalidates the entire workflow.

**Diagram: Polish Pipeline State Machine**

```mermaid
stateDiagram-v2
    [*] --> Step4_Start: "Review reports available"
    
    Step4_Start --> Sub40: "Begin polish"
    
    state Sub40 {
        [*] --> LoadPolishGuide: "Load polish-guide.md"
        LoadPolishGuide --> LoadAntiAIGuide: "Load anti-ai-guide.md"
        LoadAntiAIGuide --> [*]: "Guides loaded"
    }
    
    Sub40 --> Sub41: "✓ Guides loaded"
    
    state Sub41 {
        [*] --> ClassifyIssues: "Load issues from Step 3 JSON"
        ClassifyIssues --> FixCritical: "priority: critical"
        FixCritical --> FixHigh: "priority: high"
        FixHigh --> FixMedium: "priority: medium/low"
        FixMedium --> [*]: "Issues addressed"
    }
    
    Sub41 --> Sub42: "✓ Issues fixed"
    
    state Sub42 {
        [*] --> AntiAI_Check: "Execute 7-layer rules"
        AntiAI_Check --> HighRisk_WordCheck: "Grep 200+ word library"
        HighRisk_WordCheck --> SentencePattern_Check: "Check structure"
        SentencePattern_Check --> Rewrite: "Fail threshold"
        Rewrite --> AntiAI_Check: "Re-verify"
        SentencePattern_Check --> [*]: "anti_ai_force_check: pass"
    }
    
    Sub42 --> Sub43: "✓ AI traces pass"
    
    state Sub43 {
        [*] --> Naturalize: "Apply Hard/Soft rules"
        Naturalize --> CheckMetrics: "Verify pause/short-sentence ratios"
        CheckMetrics --> [*]: "Naturalization complete"
    }
    
    Sub43 --> Sub44: "✓ Naturalization checked"
    
    state Sub44 {
        [*] --> NoPoison_Check: "Execute No-Poison rules"
        NoPoison_Check --> Redline_Verify: "Check 4 Redlines"
        Redline_Verify --> [*]: "No violations"
    }
    
    Sub44 --> Sub45: "✓ Redlines valid"
    
    state Sub45 {
        [*] --> BuildChecklist: "Format final report"
        BuildChecklist --> [*]: "Output markdown table"
    }
    
    Sub45 --> Step5: "Proceed to Data Agent"
```

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:38-45]()

---

## 4.0: Loading Reference Guides

Sub-step 4.0 is a mandatory prerequisite that loads reference documents into the context.

### Required Files
The system reads the following via the Bash tool:
1. `skills/webnovel-write/references/polish-guide.md`: Master polish guidelines including the 200+ word Anti-AI library, No-Poison checks, and redline verification. [webnovel-writer/skills/webnovel-write/references/polish-guide.md]()
2. `skills/webnovel-write/references/anti-ai-guide.md`: Provides additional Anti-AI writing guidelines, common pitfalls, and quick checks. [webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md]()

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:1-18](), [webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md:1-10]()

---

## 4.1: Review Issue Remediation

Sub-step 4.1 addresses issues identified in Step 3's review. Issues are prioritized by severity as defined in the `polish-guide.md`.

### Severity-Based Priority Queue
The `issues` input to the polish process is a JSON array, where each issue has a `severity` field [webnovel-writer/skills/webnovel-write/references/polish-guide.md:23-28](). The system processes these issues in a defined order: `critical` first, then `high`, then `medium`, and finally `low`.

| Severity | Processing Rule | Implementation |
|----------|-----------------|----------------|
| `critical` | **Must Fix** | Blocks workflow if unaddressed without deviation log. |
| `high` | **Priority Fix** | Must be addressed before lower tiers. |
| `medium` | **Conditional Fix** | Processed if there is sufficient context length and clear benefit. |
| `low` | **Optional Fix** | May be addressed if time and context allow. |

### Remediation Actions
The `polish-guide.md` specifies concrete actions for different issue categories:
- `OOC`: Restore character voice, risk preference, and decision boundaries.
- `POWER_CONFLICT`: Roll back abilities to legal realms or add "cost/path" logic.
- `TIMELINE_ISSUE`: Add temporal anchors to clarify time progression.
- `LOCATION_ERROR`: Add movement descriptions and spatial anchors.
- `PACING_IMBALANCE`: Insert missing events or remove redundant explanatory paragraphs.
- `CONTINUITY_BREAK`: Add transition sentences and anchoring actions.

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:243-260]()

---

## 4.2: AI Trace Detection (Phase 1 Anti-AI)

Sub-step 4.2 implements a comprehensive 7-layer detection and rewrite algorithm to eliminate "AI-flavor" (mechanical/academic tone) from the generated text. This is a mandatory check, and failure (`anti_ai_force_check: fail`) requires re-entry into Step 4.

### The 7-Layer Rule System
The `polish-guide.md` details the rules, which are applied to the entire chapter, including dialogue and chapter boundaries.
1.  **High-Risk Words (Layer 1)**: Checks against a 200+ word library categorized into:
    *   Summary/Conclusion words (e.g., "综合", "总之", "由此可见") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:105-107]()
    *   Enumeration/Template words (e.g., "首先", "其次", "第一") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:109-112]()
    *   Academic/Formal words (e.g., "某种程度上", "本质上", "在于") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:114-116]()
    *   Logical Connectors (e.g., "因此", "然而", "与此同时") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:118-120]()
    *   Direct Emotion statements (e.g., "非常愤怒", "心中五味杂陈") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:122-124]()
    *   Action clichés (e.g., "皱起眉头", "深吸一口气", "缓缓开口") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:126-128]()
    *   Environmental clichés (e.g., "空气仿佛凝固", "夜色如墨") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:130-132]()
    *   Narrative Fillers (e.g., "事实上", "某种意义上", "一般来说") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:134-136]()
    *   Abstract/Vague words (e.g., "命运", "成长", "价值") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:138-140]()
    *   Mechanical Openings/Closings (e.g., "故事要从", "未完待续", "更大的阴谋正在酝酿") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:142-144]()
    *   Expression Templates (e.g., "眸中闪过", "嘴角微微上扬") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:146-148]()
    *   Generic Adverbs (e.g., "缓缓", "淡淡", "微微") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:152-154]()
    *   Internal Monologue clichés (e.g., "心中暗道", "心中一凛") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:157-159]()
    *   Transition/Progression Templates (e.g., "话虽如此", "然而下一刻") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:163-165]()
2.  **Sentence Patterns (Layer 2)**: Prohibits "首先/其次/最后" structures, continuous "Subject + Verb + Object" sentences, and list-style narration. Enforces sentence length variation. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:170-181]()
3.  **Adjective and Adverb Limits (Layer 3)**: Rewrites consecutive adjectives and limits high-frequency adverbs like "很/非常". Prioritizes "action + result + cost" over abstract evaluations. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:183-187]()
4.  **Four-Character Idiom/Cliché Limits (Layer 4)**: Limits density and ensures idioms serve a narrative function. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:189-193]()
5.  **Dialogue De-AI (Layer 5)**: Removes "manual-style" explanations, ensures dialogue has intent (probing, pressuring, evading), allows for natural interruptions and non-standard speech patterns. Limits generic "said tags". [webnovel-writer/skills/webnovel-write/references/polish-guide.md:195-203]()
6.  **Paragraph Structure (Layer 6)**: Enforces a single-sentence paragraph ratio of 25-45% and suggests paragraph length (20-100 characters). [webnovel-writer/skills/webnovel-write/references/polish-guide.md:205-209]()
7.  **Punctuation Rhythm (Layer 7)**: Limits consecutive ellipses/exclamation marks and suggests splitting long sentences with many commas. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:211-215]()

### Anti-AI Rewrite Algorithm
The system applies specific linguistic transformations to address detected AI traces:
-   **Abstract Emotion** → `Physiological Reaction + Current Intent + Next Action` [webnovel-writer/skills/webnovel-write/references/polish-guide.md:218]()
-   **Conclusion Sentence** → `Fact Details + Cost/Risk + Decision` [webnovel-writer/skills/webnovel-write/references/polish-guide.md:219]()
-   **Continuous Explanations** (>=3 sentences) → Mix of dialogue, action, and rhetorical questions [webnovel-writer/skills/webnovel-write/references/polish-guide.md:220]()
-   **Continuous Homogeneous Sentences** (>=3) → Break with short sentences or action anchors [webnovel-writer/skills/webnovel-write/references/polish-guide.md:221]()
-   **Dialogue Explaining Background** → Transform into "confrontational dialogue with intent" [webnovel-writer/skills/webnovel-write/references/polish-guide.md:222]()
-   **Emotion Tags** (e.g., "他感到X") → Physiological reaction + micro-action + environmental mapping (e.g., "他的手在发抖，茶水洒了半桌") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:223]()
-   **Instant Emotion Switching** → Add transitions (lingering feelings, hesitation) [webnovel-writer/skills/webnovel-write/references/polish-guide.md:224]()
-   **Generic Reactions** → Customize reactions based on character personality [webnovel-writer/skills/webnovel-write/references/polish-guide.md:225]()

The `anti-ai-guide.md` further reinforces these principles by highlighting common AI pitfalls and providing a "quick check" list for authors. For example, it advises against "every paragraph completes a closed loop" and "using adverbs to modify everything" [webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md:11-23]().

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:47-234](), [webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md:1-75]()

---

## 4.3: Naturalization and Style Adaptation

Sub-step 4.3 applies "Hard" and "Soft" rules to ensure the text fits the webnovel medium, integrating with the `style-adapter` linguistic transformation. This step aims to enhance readability and engagement for the target audience.

### Hard Rules (Mandatory)
These rules must be satisfied for the chapter to pass:
1.  The chapter must contain at least one clear "Progress Point" (information, action, relationship, or situation advancement). [webnovel-writer/skills/webnovel-write/references/polish-guide.md:264]()
2.  Key dialogues must have discernible intent (e.g., probing, pressuring, evading, inducing). [webnovel-writer/skills/webnovel-write/references/polish-guide.md:265]()
3.  Abstract judgment sentences must be converted into expressions of "action/reaction/cost". [webnovel-writer/skills/webnovel-write/references/polish-guide.md:266]()

### Soft Rules (Recommended)
These are best practices for webnovel pacing and engagement:
1.  The chapter opening should introduce conflict, risk, or strong emotion within the first 200-400 characters. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:269]()
2.  The middle section of the chapter should have rhythmic pulses (e.g., a peak every 800-1400 characters, or at least one in shorter chapters). [webnovel-writer/skills/webnovel-write/references/polish-guide.md:270]()
3.  The latter part or end of the chapter should leave an unresolved issue or an anchor for future expectations. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:271]()

### Style Rules (Context-Dependent)
These rules are applied based on the chapter's type and narrative needs:
1.  Avoid continuous large paragraphs of pure explanation; prioritize alternating "information + action/reaction". [webnovel-writer/skills/webnovel-write/references/polish-guide.md:274]()
2.  Allow for a gentle conclusion, but avoid abrupt endings. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:275]()

### Naturalization Metrics
The `polish-guide.md` provides quantitative targets for naturalization:

| Metric | Undesirable | Target |
|--------|-------------|--------|
| Pause Words (e.g., "嗯", "这个") | < 0.5 times/500 chars | 1-2 times/500 chars |
| Uncertain Expressions | 0 times | >= 2 times/chapter |
| Short Sentence Ratio | < 20% | 30-50% |
| Colloquialisms | 0 times/1000 chars | >= 2 times/1000 chars |

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:70-81](), [webnovel-writer/skills/webnovel-write/references/polish-guide.md:262-278]()

---

## 4.4: No-Poison Check and Redline Verification

Sub-step 4.4 performs two critical checks: the "No-Poison" check to avoid common webnovel pitfalls and "Redline Verification" to ensure core narrative integrity.

### No-Poison (毒点规避) Check
This check identifies and addresses common "poison points" that can alienate webnovel readers. If any poison point is hit, the system must add at least two of "motivation/resistance/cost" to justify the narrative choice.
1.  **Lowered IQ for Plot (降智推进)**: Characters ignore common sense solely to advance the plot.
2.  **Forced Misunderstanding (强行误会)**: Misunderstandings that could be resolved with a simple explanation are prolonged.
3.  **Saintly Behavior Without Cost (圣母无代价)**: Unconditional forgiveness of high-risk individuals without consequences.
4.  **Tool-like Side Characters (工具人配角)**: Side characters appear only at functional plot points without independent motivations.
5.  **Double Standards (双标裁决)**: Inconsistent evaluation standards for similar actions without narrative explanation.

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:280-287]()

### Redline Verification
This step enforces the "Polish Redlines" to prevent the AI from hallucinating changes to the core narrative during the cleanup process. These are immutable constraints:
1.  **No Plot Changes**: "Outline is Law" (大纲即法律). The core plot structure and events from the outline cannot be altered.
2.  **No Setting Changes**: "Setting is Physics" (设定即物理). Established world rules, magic systems, and physical laws must remain consistent.
3.  **No Deletion of Foreshadowing**: Critical setups, hints, and future plot points must be preserved.
4.  **No Relationship Base-line Shifts**: Core character dynamics, established relationships, and personality traits are immutable.

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:290-293]()

---

## 4.5: Output and Checklist

The polish process concludes with a mandatory checklist and report generation. If `anti_ai_force_check` or `poison_check` is `fail`, the workflow is blocked from proceeding to Step 5, requiring further iteration within Step 4.

### Output Contract
The system must output a `[润色报告]` (Polish Report) containing:
-   Counts of fixed issues (Critical/High/Medium).
-   `anti_ai_force_check: pass/fail` [webnovel-writer/skills/webnovel-write/references/polish-guide.md:85]()
-   `poison_check: pass/fail` (derived from the No-Poison check).
-   **Deviation Records**: Documenting any high-risk expressions or narrative choices retained for plot necessity, including their location, reason, and cost. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:87]()

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:83-87](), [webnovel-writer/skills/webnovel-write/references/polish-guide.md:235-240]()

---

