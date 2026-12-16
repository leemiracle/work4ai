<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 8 Verification and Quality Assurance · fetched 2026-11-19 -->

# Verification and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [prompts/diff-review.md](prompts/diff-review.md)
- [prompts/fact-check.md](prompts/fact-check.md)
- [prompts/plan-review.md](prompts/plan-review.md)

</details>



The visual-explainer system implements a **two-stage validation architecture** that ensures both factual accuracy and presentation quality. The first stage (verification checkpoint) validates data against authoritative sources before HTML generation begins. The second stage (quality check gates) tests the generated output against seven distinct quality criteria. This dual approach prevents both hallucination (generating false information) and presentation failures (broken layouts, missing features).

For detailed information about the verification checkpoint process, see [Verification Checkpoint](#8.1). For the seven quality gates and their remediation strategies, see [Quality Check Gates](#8.2).

---

## Two-Stage Validation Architecture

The system separates **data verification** (Stage 1) from **output quality** (Stage 2), ensuring that even beautifully styled output is rejected if factually incorrect, and factually correct output is refined until presentation meets standards.

### Stage 1: Verification Checkpoint

**When it applies**: Prompt templates that gather data from external sources (`/diff-review`, `/plan-review`, `/project-recap`, `/fact-check`). Does not apply to `/generate-web-diagram`, which generates from a topic without data gathering.

**When it runs**: After data gathering completes but before HTML generation begins. This prevents false information from entering the output.

**Diagram: Verification Checkpoint in the Workflow**

```mermaid
flowchart TD
    User["User invokes prompt template"]
    Gather["Data Gathering Phase<br/>Run git commands<br/>Read files<br/>Parse conversation context"]
    Checkpoint{"Prompt uses<br/>verification?"}
    Extract["Extract All Claims<br/>Quantitative figures<br/>Function/type names<br/>Behavior descriptions<br/>Structural assertions<br/>Temporal facts"]
    Verify["Verify Each Claim<br/>Re-run git commands<br/>Re-read files<br/>Check existence<br/>Validate behavior"]
    Classify["Classify Results<br/>✓ Confirmed<br/>⚠️ Corrected<br/>❌ Unverifiable"]
    FactSheet["Generate Fact Sheet<br/>Source of truth<br/>All claims + citations<br/>No speculation"]
    Generate["HTML Generation<br/>Must use Fact Sheet<br/>Cannot deviate"]
    QualityGates["Quality Check Gates<br/>7-gate validation"]
    Deliver["Deliver to User"]
    
    User --> Gather
    Gather --> Checkpoint
    Checkpoint -->|"diff-review<br/>plan-review<br/>project-recap<br/>fact-check"| Extract
    Checkpoint -->|"generate-web-diagram"| Generate
    Extract --> Verify
    Verify --> Classify
    Classify --> FactSheet
    FactSheet --> Generate
    Generate --> QualityGates
    QualityGates --> Deliver
```

**Sources**: [SKILL.md:1-226](), [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38]()

### Stage 2: Quality Check Gates

**When it applies**: All generated HTML outputs, regardless of prompt template.

**When it runs**: After HTML generation completes, before delivery to user. Each gate must pass before proceeding.

**Diagram: Quality Check Gates Flow**

```mermaid
flowchart TD
    Gen["HTML Generated"]
    Q1["Gate 1: Squint Test<br/>Visual hierarchy clear when blurred?"]
    Q2["Gate 2: Swap Test<br/>Distinguishable from template?"]
    Q3["Gate 3: Both Themes<br/>Light & dark both intentional?"]
    Q4["Gate 4: Content Complete<br/>Conveys what user asked for?"]
    Q5["Gate 5: Overflow Check<br/>Content clips or escapes?"]
    Q6["Gate 6: Mermaid Zoom<br/>Every diagram has zoom controls?"]
    Q7["Gate 7: Clean File<br/>No console errors or layout shifts?"]
    Deliver["Deliver to User"]
    
    Gen --> Q1
    Q1 -->|Pass| Q2
    Q2 -->|Pass| Q3
    Q3 -->|Pass| Q4
    Q4 -->|Pass| Q5
    Q5 -->|Pass| Q6
    Q6 -->|Pass| Q7
    Q7 -->|Pass| Deliver
    
    Q1 -->|Fail| Fix1["Strengthen visual distinction"]
    Q2 -->|Fail| Fix2["Push aesthetic further"]
    Q3 -->|Fail| Fix3["Fix broken theme"]
    Q4 -->|Fail| Fix4["Add missing information"]
    Q5 -->|Fail| Fix5["Apply min-width: 0<br/>overflow-wrap<br/>absolute markers"]
    Q6 -->|Fail| Fix6["Add +/-/reset buttons<br/>Ctrl+scroll<br/>click-drag"]
    Q7 -->|Fail| Fix7["Debug and fix issues"]
    
    Fix1 --> Q1
    Fix2 --> Q2
    Fix3 --> Q3
    Fix4 --> Q4
    Fix5 --> Q5
    Fix6 --> Q6
    Fix7 --> Q7
```

**Sources**: [SKILL.md:217-226]()

---

## The Verification Checkpoint Process

The verification checkpoint creates a **Fact Sheet** that serves as the source of truth during HTML generation. This section provides an overview; see [Verification Checkpoint](#8.1) for detailed mechanics.

### Claim Extraction

The system extracts every verifiable factual claim from gathered data:

| Claim Type | Examples | Verification Method |
|------------|----------|---------------------|
| **Quantitative** | Line counts, file counts, function counts, test counts, any numeric metrics | Re-run git commands, compare output |
| **Naming** | Function names, type names, module names, file paths | Re-read files, verify existence |
| **Behavioral** | Descriptions of what code does, how things work, before/after comparisons | Read code, trace execution paths |
| **Structural** | Architecture claims, dependency relationships, import chains, module boundaries | Parse imports, analyze file structure |
| **Temporal** | Git history claims, commit attributions, timeline entries | Re-run `git log`, `git show`, `git diff` |

**Sources**: [prompts/diff-review.md:27-32](), [prompts/fact-check.md:17-23]()

### Verification Against Source

For each extracted claim, the system goes to the authoritative source:

```mermaid
flowchart LR
    Claim["Extracted Claim"]
    Type{"Claim Type"}
    GitCmd["Re-run git command<br/>git diff --stat<br/>git log<br/>git show"]
    ReadFile["Re-read file<br/>Check function signature<br/>Validate behavior"]
    CheckExist["Check existence<br/>File path<br/>Function/type name"]
    Compare["Compare claim vs. reality"]
    Result["Classification:<br/>Confirmed / Corrected / Unverifiable"]
    
    Claim --> Type
    Type -->|"Quantitative<br/>Temporal"| GitCmd
    Type -->|"Behavioral<br/>Structural"| ReadFile
    Type -->|Naming| CheckExist
    GitCmd --> Compare
    ReadFile --> Compare
    CheckExist --> Compare
    Compare --> Result
```

**Sources**: [prompts/fact-check.md:26-36](), [prompts/diff-review.md:16-26]()

### Classification System

Each claim receives one of three classifications:

| Classification | Meaning | Action in HTML |
|----------------|---------|----------------|
| **✓ Confirmed** | Claim matches code/output exactly | Use as stated |
| **⚠️ Corrected** | Claim was inaccurate | Use corrected value, note in fact sheet |
| **❌ Unverifiable** | Claim cannot be checked (file doesn't exist, requires runtime testing) | Mark as "uncertain" rather than stating as fact |

The system explicitly avoids omitting unverifiable claims—transparency prevents false confidence. If a claim cannot be verified, it is labeled as uncertain rather than treated as confirmed.

**Sources**: [prompts/fact-check.md:33-36](), [prompts/diff-review.md:31-32]()

### The Fact Sheet as Source of Truth

The verification checkpoint produces a **Fact Sheet**—a structured document containing all extracted claims, their classifications, and source citations. During HTML generation, the agent must adhere to the Fact Sheet without deviation. No inference, speculation, or elaboration beyond the verified data is permitted.

**Diagram: Fact Sheet Structure and Usage**

```mermaid
flowchart TD
    subgraph FactSheet["Fact Sheet Structure"]
        Claims["All Extracted Claims"]
        Class["Classification per claim:<br/>Confirmed / Corrected / Unverifiable"]
        Cite["Source citations:<br/>git command output<br/>file:line references"]
        Corrected["Corrected values<br/>for inaccurate claims"]
    end
    
    subgraph Generation["HTML Generation Phase"]
        Read["Read Fact Sheet"]
        NoDeviate["No deviation allowed<br/>No inference<br/>No speculation"]
        UseData["Use only verified data"]
        MarkUncertain["Mark unverifiable claims<br/>as 'uncertain'"]
    end
    
    Claims --> Read
    Class --> Read
    Cite --> Read
    Corrected --> Read
    Read --> NoDeviate
    NoDeviate --> UseData
    NoDeviate --> MarkUncertain
```

**Sources**: [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38]()

---

## Quality Check Gates

The seven quality gates test different aspects of the generated HTML. Each gate has specific validation criteria and remediation actions. This section provides an overview; see [Quality Check Gates](#8.2) for detailed validation methods.

### Gate Responsibilities

| Gate | Tests | Failure Indicates | Remediation File Reference |
|------|-------|-------------------|----------------------------|
| **1. Squint Test** | Visual hierarchy perceivable when blurred | Insufficient visual distinction between sections | [SKILL.md:219]() |
| **2. Swap Test** | Output distinguishable after font/color replacement | Over-reliance on template, no unique aesthetic | [SKILL.md:220]() |
| **3. Both Themes** | Light and dark modes both look intentional | Broken color scheme in one theme | [SKILL.md:221]() |
| **4. Content Complete** | Output addresses user request | Missing information, incomplete answer | [SKILL.md:222]() |
| **5. Overflow Check** | No content clipping or container escape | Missing `min-width: 0`, `overflow-wrap`, or marker positioning | [SKILL.md:223]() |
| **6. Mermaid Zoom** | Every Mermaid diagram has interactive zoom controls | Missing `+/-/reset` buttons, `Ctrl+scroll`, or `click-drag` | [SKILL.md:224]() |
| **7. Clean File** | No console errors, broken fonts, or layout shifts | Technical errors, broken dependencies | [SKILL.md:225]() |

**Sources**: [SKILL.md:217-226]()

### Parallel Validation with Sequential Gating

While the diagram in the previous section shows a linear flow, the gates are conceptually **parallel validations**—each tests a distinct aspect (visual hierarchy, theme switching, overflow protection, etc.). However, they are checked **sequentially** to provide clear remediation paths. If a gate fails, the specific remediation action is applied before rechecking.

**Diagram: Gate-Specific Validations Mapped to Code Patterns**

```mermaid
flowchart LR
    subgraph Gates["Quality Gates"]
        G1["Squint Test"]
        G2["Swap Test"]
        G3["Both Themes"]
        G4["Content Complete"]
        G5["Overflow Check"]
        G6["Mermaid Zoom"]
        G7["Clean File"]
    end
    
    subgraph Patterns["CSS Pattern References"]
        CSS1["Visual hierarchy<br/>depth tiers<br/>hero/elevated/flat/recessed"]
        CSS2["Aesthetic variation<br/>9 aesthetic directions"]
        CSS3[":root CSS custom properties<br/>@media prefers-color-scheme"]
        CSS4["Section structure<br/>from prompt template"]
        CSS5["min-width: 0<br/>overflow-wrap<br/>absolute list markers"]
        CSS6[".mermaid-wrap zoom controls<br/>+/-/reset buttons<br/>Ctrl+scroll<br/>click-drag panning"]
        CSS7["CDN imports<br/>script initialization<br/>error handling"]
    end
    
    G1 --> CSS1
    G2 --> CSS2
    G3 --> CSS3
    G4 --> CSS4
    G5 --> CSS5
    G6 --> CSS6
    G7 --> CSS7
```

**Sources**: [SKILL.md:217-226]()

### Critical Gates: Overflow and Mermaid Zoom

Two gates are particularly strict due to common failure modes:

**Gate 5 (Overflow Check)** prevents content from clipping or escaping containers—a frequent issue in CSS Grid and Flexbox layouts where child elements don't automatically constrain their intrinsic size. The required fixes are:
- `min-width: 0` on all grid/flex children
- `overflow-wrap: break-word` on text containers
- Absolute positioning for list markers (never `display: flex` on `<li>`)

**Gate 6 (Mermaid Zoom)** is non-negotiable: every `.mermaid-wrap` container must have zoom controls. Complex Mermaid diagrams render at small sizes and are unreadable without zoom. Required features:
- `+` / `-` / `reset` buttons
- `Ctrl+scroll` or `Cmd+scroll` zoom
- Click-and-drag panning with `cursor: grab` / `cursor: grabbing`

**Sources**: [SKILL.md:223-224]()

---

## Verification in Different Prompt Templates

Each prompt template uses the verification checkpoint differently based on its data gathering strategy.

**Diagram: Verification Usage by Prompt Template**

```mermaid
flowchart TD
    subgraph Templates["Prompt Templates"]
        Gen["/generate-web-diagram<br/>prompts/generate-web-diagram.md"]
        Diff["/diff-review<br/>prompts/diff-review.md"]
        Plan["/plan-review<br/>prompts/plan-review.md"]
        Recap["/project-recap<br/>prompts/project-recap.md"]
        Check["/fact-check<br/>prompts/fact-check.md"]
    end
    
    subgraph Verification["Verification Approach"]
        None["No verification checkpoint<br/>No data gathering"]
        GitVerify["Git command verification<br/>diff --stat, log, show<br/>Re-run to confirm metrics"]
        FileVerify["File cross-reference<br/>Plan vs. codebase<br/>Check all references exist"]
        TimelineVerify["Timeline verification<br/>git log re-run<br/>Confirm activity narrative"]
        FullVerify["Comprehensive re-verification<br/>Re-read all files<br/>Re-run all git commands<br/>Surgical corrections"]
    end
    
    Gen --> None
    Diff --> GitVerify
    Plan --> FileVerify
    Recap --> TimelineVerify
    Check --> FullVerify
```

**Sources**: [prompts/diff-review.md:1-69](), [prompts/plan-review.md:1-86](), [prompts/fact-check.md:1-64]()

### `/diff-review` Verification

**Data gathered**: Git diffs, file changes, line counts, new API surface, feature inventory, commit messages.

**Verification checkpoint** ([prompts/diff-review.md:27-32]()):
- Re-run `git diff --stat`, `git diff --name-status`, `git show` commands
- Verify quantitative figures: line counts, file counts, function counts
- Verify function/type names by re-reading changed files
- Verify behavior descriptions by reading full code paths
- Verify CHANGELOG and docs updates

**Fact Sheet contents**: Every metric in the 9-section output (Executive Summary KPIs, Dashboard figures, File Map indicators, Test Coverage numbers, Code Review findings).

**Sources**: [prompts/diff-review.md:16-32]()

### `/plan-review` Verification

**Data gathered**: Plan document, current codebase files, dependency mappings, blast radius analysis.

**Verification checkpoint** ([prompts/plan-review.md:33-38]()):
- Verify every file/function/type the plan references actually exists
- Verify the plan's description of current behavior matches actual code
- Verify quantitative estimates (file counts, line estimates, test counts)
- Cross-reference plan scope against actual dependencies

**Fact Sheet contents**: Every claim about current state vs. planned state, impact metrics, risk assessments, dependency relationships.

**Sources**: [prompts/plan-review.md:12-38]()

### `/project-recap` Verification

**Data gathered**: Recent git commits, progress documents, TODO comments, conversation context.

**Verification checkpoint**: Re-run `git log` commands to confirm timeline and activity narrative. Verify decision rationale recovery by checking progress files and conversation history.

**Fact Sheet contents**: Timeline entries, commit counts, decision logs with confidence levels (High/Medium/Low).

**Sources**: Referenced in [SKILL.md:3]() prompt description

### `/fact-check` Verification

**Data gathered**: Existing document content (HTML review, markdown plan, or any text document).

**Verification strategy**: Most comprehensive. Re-verifies every claim in the document by re-running git commands and re-reading files. Makes surgical corrections in place.

**Phases** ([prompts/fact-check.md:17-56]()):
1. Extract every verifiable claim from the document
2. Verify each claim against source (git history, code files)
3. Classify as Confirmed / Corrected / Unverifiable
4. Correct inaccuracies in place (surgical text replacement)
5. Add verification summary banner or section

**Output**: The original document with corrections applied and a verification summary appended.

**Sources**: [prompts/fact-check.md:1-64]()

---

## Verification and Generation Independence

The verification checkpoint and HTML generation are **strictly separated**:

1. **Verification produces a Fact Sheet** (structured data, not HTML)
2. **HTML generation reads the Fact Sheet** (cannot gather new data)
3. **No feedback loop**: If HTML generation needs information not in the Fact Sheet, it must mark it as "uncertain" rather than inferring or hallucinating

This separation ensures that the HTML generation phase is **deterministic**—given the same Fact Sheet, it produces the same output. All non-determinism (git command variability, file system changes) is isolated in the verification phase.

**Diagram: Separation of Concerns**

```mermaid
flowchart TD
    subgraph Verification["Verification Phase - Non-deterministic"]
        GatherData["Gather data from<br/>git commands<br/>file system<br/>conversation context"]
        ExtractClaims["Extract claims"]
        VerifyClaims["Verify against source<br/>Re-run commands<br/>Re-read files"]
        FactSheetGen["Generate Fact Sheet<br/>Structured data<br/>All claims classified<br/>All sources cited"]
    end
    
    subgraph Boundary["Strict Boundary"]
        FactSheet["Fact Sheet<br/>Frozen artifact<br/>Source of truth"]
    end
    
    subgraph Generation["HTML Generation Phase - Deterministic"]
        ReadFS["Read Fact Sheet"]
        SelectTemplate["Select template"]
        ApplyStyle["Apply aesthetic"]
        WriteHTML["Write HTML"]
        NoNewData["Cannot gather new data<br/>Cannot infer<br/>Cannot hallucinate"]
    end
    
    GatherData --> ExtractClaims
    ExtractClaims --> VerifyClaims
    VerifyClaims --> FactSheetGen
    FactSheetGen --> FactSheet
    FactSheet --> ReadFS
    ReadFS --> SelectTemplate
    SelectTemplate --> ApplyStyle
    ApplyStyle --> WriteHTML
    NoNewData -.constraint.-> ReadFS
    NoNewData -.constraint.-> SelectTemplate
    NoNewData -.constraint.-> ApplyStyle
    NoNewData -.constraint.-> WriteHTML
```

**Sources**: [prompts/diff-review.md:27-34](), [prompts/plan-review.md:33-38]()

---

## Quality Assurance Without Verification

The `/generate-web-diagram` prompt template does not use the verification checkpoint (it generates from a topic without gathering data), but it still undergoes all seven quality check gates. This demonstrates that **verification** (Stage 1) and **quality assurance** (Stage 2) are independent:

- **Verification** validates data accuracy
- **Quality assurance** validates presentation quality

A diagram generated without verification can still fail quality gates for overflow issues, missing zoom controls, broken themes, or insufficient visual hierarchy.

**Sources**: [SKILL.md:19-40]()

---

## Workflow Integration

The verification and quality assurance system integrates with the four-phase workflow defined in [SKILL.md:17-131]():

1. **Think Phase** (5 seconds): Choose aesthetic, diagram type, audience
2. **Structure Phase**: Read reference templates, select rendering approach
3. **Style Phase**: Apply typography, colors, depth, animations
4. **Deliver Phase**: Generate output, run quality checks, open in browser

**Verification occurs before Structure Phase** (for data-gathering prompts).
**Quality checks occur after Style Phase** (for all prompts).

**Sources**: [SKILL.md:17-131]()

---

