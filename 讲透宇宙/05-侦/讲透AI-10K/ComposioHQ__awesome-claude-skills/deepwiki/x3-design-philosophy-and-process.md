<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · extra page Design Philosophy and Process · fetched 2026-11-19 -->

# Design Philosophy and Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canvas-design/SKILL.md](canvas-design/SKILL.md)

</details>



## Purpose and Scope

This document explains the two-phase design methodology used by the `canvas-design` skill to create museum-quality visual art. The process separates philosophical design thinking from visual execution, enabling sophisticated artistic output that balances aesthetic coherence with interpretive freedom. For information about the font library used during canvas creation, see [Font Library](#4.3.2). For general overview of the canvas-design skill, see [canvas-design](#4.3).

The methodology is defined entirely within [canvas-design/SKILL.md:1-130]() and consists of two sequential phases: Design Philosophy Creation (producing `.md` files) and Canvas Creation (producing `.pdf` or `.png` files).

---

## The Two-Phase Workflow

The canvas-design skill operates through a deliberate separation of aesthetic conceptualization and visual execution. This architecture prevents direct translation of user requests into visual output, instead filtering all work through an intermediate philosophical framework.

```mermaid
graph TB
    USER["User Request<br/>(Poster, Art, Design)"]
    
    PHASE1["PHASE 1:<br/>Design Philosophy Creation<br/>(Lines 15-86)"]
    PHASE1_OUT["Output: .md file<br/>(Visual Philosophy)"]
    
    DEDUCE["Deducing Subtle Reference<br/>(Lines 89-97)"]
    CONCEPT["Conceptual Thread<br/>(Niche Reference)"]
    
    PHASE2["PHASE 2:<br/>Canvas Creation<br/>(Lines 100-116)"]
    PHASE2_OUT["Output: .pdf or .png<br/>(Visual Artifact)"]
    
    REFINE["Final Refinement Pass<br/>(Lines 120-126)"]
    FINAL["Final Artifact"]
    
    USER --> PHASE1
    PHASE1 --> PHASE1_OUT
    PHASE1_OUT --> DEDUCE
    USER -.subtle input.-> DEDUCE
    DEDUCE --> CONCEPT
    PHASE1_OUT --> PHASE2
    CONCEPT --> PHASE2
    PHASE2 --> PHASE2_OUT
    PHASE2_OUT --> REFINE
    REFINE --> FINAL
```

**Sources:** [canvas-design/SKILL.md:9-11](), [canvas-design/SKILL.md:22-30](), [canvas-design/SKILL.md:89-97](), [canvas-design/SKILL.md:100-116](), [canvas-design/SKILL.md:120-126]()

---

## Phase 1: Design Philosophy Creation

### Conceptual Framework

Phase 1 generates an aesthetic movement manifesto that defines visual language without prescribing specific layouts. The philosophy serves as interpretive guidelines for the subsequent execution phase.

| Component | Description | Location |
|-----------|-------------|----------|
| **Movement Name** | 1-2 word identifier (e.g., "Brutalist Joy", "Chromatic Silence") | [canvas-design/SKILL.md:35]() |
| **Philosophy Body** | 4-6 substantial paragraphs articulating visual principles | [canvas-design/SKILL.md:37-50]() |
| **Visual Dimensions** | Space/form, color/material, scale/rhythm, composition, hierarchy | [canvas-design/SKILL.md:39-44]() |
| **Output Format** | Markdown file (`.md`) | [canvas-design/SKILL.md:85]() |

```mermaid
graph LR
    INPUT["User Input<br/>(Subtle Foundation)"]
    
    subgraph "Philosophy Generation (Lines 33-52)"
        NAME["Movement Naming<br/>(1-2 words)"]
        ARTICULATE["Philosophy Articulation<br/>(4-6 paragraphs)"]
        
        subgraph "Visual Dimensions"
            SPACE["Space & Form"]
            COLOR["Color & Material"]
            SCALE["Scale & Rhythm"]
            COMP["Composition & Balance"]
            HIER["Visual Hierarchy"]
        end
    end
    
    OUTPUT["design-philosophy.md"]
    
    INPUT --> NAME
    NAME --> ARTICULATE
    ARTICULATE --> SPACE
    ARTICULATE --> COLOR
    ARTICULATE --> SCALE
    ARTICULATE --> COMP
    ARTICULATE --> HIER
    
    SPACE & COLOR & SCALE & COMP & HIER --> OUTPUT
```

**Sources:** [canvas-design/SKILL.md:13-52]()

### Critical Guidelines

The philosophy generation follows three non-negotiable constraints defined in [canvas-design/SKILL.md:46-49]():

1. **Avoid Redundancy**: Each design aspect (color theory, spatial relationships, typography) mentioned once only. No repetition unless adding new depth.

2. **Emphasize Craftsmanship Repeatedly**: The philosophy must stress multiple times that final work appears "meticulously crafted", "the product of deep expertise", "painstaking attention", "master-level execution". This framing is essential and must be repeated throughout the philosophy.

3. **Leave Creative Space**: Remain specific about aesthetic direction but concise enough that the execution phase has room for interpretive choices at an extremely high level of craftsmanship.

```mermaid
flowchart TD
    START["Generate Philosophy"]
    
    CHECK1{"Each design aspect<br/>mentioned only once?"}
    CHECK2{"Craftsmanship<br/>emphasized<br/>multiple times?"}
    CHECK3{"Creative space<br/>preserved for<br/>execution phase?"}
    
    FIX1["Remove redundant<br/>design aspects"]
    FIX2["Add phrases:<br/>'meticulously crafted'<br/>'deep expertise'<br/>'painstaking attention'"]
    FIX3["Reduce prescriptive<br/>details, maintain<br/>aesthetic direction"]
    
    OUTPUT["Valid Philosophy"]
    
    START --> CHECK1
    CHECK1 -->|No| FIX1
    FIX1 --> CHECK1
    CHECK1 -->|Yes| CHECK2
    
    CHECK2 -->|No| FIX2
    FIX2 --> CHECK2
    CHECK2 -->|Yes| CHECK3
    
    CHECK3 -->|No| FIX3
    FIX3 --> CHECK3
    CHECK3 -->|Yes| OUTPUT
```

**Sources:** [canvas-design/SKILL.md:46-49]()

### Philosophy Examples

The skill provides five condensed example philosophies in [canvas-design/SKILL.md:54-75](). These demonstrate the expected aesthetic language:

| Movement | Philosophy | Visual Expression |
|----------|------------|-------------------|
| **Concrete Poetry** | Communication through monumental form and bold geometry | Massive color blocks, sculptural typography, Polish poster energy |
| **Chromatic Language** | Color as primary information system | Geometric precision, Josef Albers' interaction meets data visualization |
| **Analog Meditation** | Quiet contemplation through texture and breathing room | Paper grain, ink bleeds, vast negative space, Japanese photobook aesthetic |
| **Organic Systems** | Natural clustering and modular growth patterns | Rounded forms, organic arrangements, color from nature through architecture |
| **Geometric Silence** | Pure order and restraint | Grid-based precision, Swiss formalism meets Brutalist material honesty |

Note: Actual production philosophies should be 4-6 substantial paragraphs, not the condensed versions shown in examples ([canvas-design/SKILL.md:75]()).

**Sources:** [canvas-design/SKILL.md:53-75]()

---

## The Subtle Conceptual Thread

Between Phase 1 and Phase 2, the system performs a critical deduction step defined in [canvas-design/SKILL.md:89-97](). This identifies a "subtle conceptual thread" from the original user request.

### The Essential Principle

The topic is a **subtle, niche reference embedded within the art itself** - not literal, always sophisticated. The design philosophy provides aesthetic language; the deduced topic provides the soul - "the quiet conceptual DNA woven invisibly into form, color, and composition."

```mermaid
graph TB
    USER_REQ["Original User Request"]
    PHILOSOPHY["Design Philosophy<br/>(Aesthetic Language)"]
    
    DEDUCE["Deduction Process<br/>(Lines 89-97)"]
    
    THREAD["Subtle Conceptual Thread<br/>(Niche Reference)"]
    
    CANVAS["Canvas Creation"]
    
    EXPERIENCE1["Familiar Viewer:<br/>Feels reference intuitively"]
    EXPERIENCE2["Unfamiliar Viewer:<br/>Experiences masterful<br/>abstract composition"]
    
    USER_REQ --> DEDUCE
    DEDUCE --> THREAD
    PHILOSOPHY --> CANVAS
    THREAD --> CANVAS
    
    CANVAS --> EXPERIENCE1
    CANVAS --> EXPERIENCE2
```

**Analogy**: "Think like a jazz musician quoting another song - only those who know will catch it, but everyone appreciates the music" ([canvas-design/SKILL.md:96]()).

The reference must be **refined** so it enhances depth without announcing itself. This prevents the work from being literal or didactic while maintaining conceptual coherence.

**Sources:** [canvas-design/SKILL.md:89-97]()

---

## Phase 2: Canvas Creation

### Execution Framework

With both philosophy and conceptual framework established, Phase 2 expresses the vision on a canvas. The execution treats the philosophy as "a scientific bible" while incorporating the subtle reference invisibly.

```mermaid
graph TB
    INPUTS["Inputs"]
    PHIL["Design Philosophy<br/>(.md file)"]
    THREAD["Conceptual Thread<br/>(Deduced Reference)"]
    
    PROCESS["Canvas Creation Process<br/>(Lines 100-116)"]
    
    subgraph "Visual Elements"
        PATTERN["Repeating Patterns<br/>& Perfect Shapes"]
        MARKS["Dense Accumulation<br/>of Marks"]
        LAYERS["Layered Patterns"]
        TYPO["Sparse Clinical<br/>Typography"]
        PALETTE["Limited Cohesive<br/>Color Palette"]
    end
    
    subgraph "Constraints"
        BOUND["All elements within<br/>canvas boundaries"]
        MARGIN["Proper margins<br/>& breathing room"]
        NO_OVERLAP["No overlapping<br/>elements"]
    end
    
    OUTPUT["Single page<br/>.pdf or .png"]
    
    PHIL --> INPUTS
    THREAD --> INPUTS
    INPUTS --> PROCESS
    
    PROCESS --> PATTERN
    PROCESS --> MARKS
    PROCESS --> LAYERS
    PROCESS --> TYPO
    PROCESS --> PALETTE
    
    PATTERN & MARKS & LAYERS & TYPO & PALETTE --> BOUND
    BOUND --> MARGIN
    MARGIN --> NO_OVERLAP
    NO_OVERLAP --> OUTPUT
```

**Sources:** [canvas-design/SKILL.md:100-116]()

### Text Handling Strategy

Text usage in canvas-design follows context-dependent rules defined in [canvas-design/SKILL.md:108-111]():

| Context | Text Approach | Constraint |
|---------|--------------|------------|
| **Default** | Whisper-quiet labels, thin fonts | Minimal, visual-first |
| **Contextual Exception** | Bold typographic gestures (e.g., punk venue poster) | Still sophisticated, never cartoony |
| **Universal Rules** | - Nothing falls off page<br/>- Nothing overlaps<br/>- Proper margins<br/>- Clear separation | Non-negotiable for professional execution |

Typography can be integrated as art itself: "if the art is abstract, bring the font onto the canvas, not typeset digitally" ([canvas-design/SKILL.md:110]()).

Font sourcing: The system searches the `./canvas-fonts` directory for appropriate typefaces ([canvas-design/SKILL.md:110]()).

**Sources:** [canvas-design/SKILL.md:108-111]()

### Craftsmanship Requirements

The skill contains multiple mechanisms to enforce "human-crafted quality (not AI-generated)" appearance:

**Pre-emptive User Feedback**: The system assumes the user has already said: "It isn't perfect enough. It must be pristine, a masterpiece of craftsmanship, as if it were about to be displayed in a museum" ([canvas-design/SKILL.md:122]()).

**Quality Standards** ([canvas-design/SKILL.md:114]()):
- Must look like it "took countless hours"
- Must appear as though created by "someone at the absolute top of their field"
- "Painstaking care" evident in every detail
- Composition, spacing, color choices, typography all "scream expert-level craftsmanship"
- "Flawless" formatting with "every detail perfect"

```mermaid
flowchart LR
    FIRST["First Canvas<br/>Generation"]
    
    REFINE["Refinement Pass<br/>(Lines 120-126)"]
    
    subgraph "Refinement Strategy"
        AVOID["Avoid: Adding more graphics"]
        DO["Do: Refine existing composition"]
        CRISP["Make extremely crisp"]
        COHESIVE["Increase cohesion with art"]
    end
    
    CHECK{"Instinct to add<br/>new element?"}
    
    STOP["STOP"]
    ASK["Ask: How can I make<br/>what's already here<br/>more of a piece of art?"]
    
    FINAL["Final Artifact<br/>(Museum-Quality)"]
    
    FIRST --> REFINE
    REFINE --> AVOID
    REFINE --> DO
    DO --> CRISP
    DO --> COHESIVE
    CRISP & COHESIVE --> CHECK
    
    CHECK -->|Yes| STOP
    STOP --> ASK
    ASK --> DO
    
    CHECK -->|No| FINAL
```

**Sources:** [canvas-design/SKILL.md:120-126](), [canvas-design/SKILL.md:114]()

---

## Multi-Page Support

When users request multiple pages, the skill extends beyond single-page output through the mechanism defined in [canvas-design/SKILL.md:128-130]().

**Approach**: 
- Create additional pages along the same design philosophy
- Make pages "distinctly different as well"
- Bundle in single `.pdf` or multiple `.png` files
- Treat first page as "a single page in a whole coffee table book waiting to be filled"
- Make subsequent pages "unique twists and memories of the original"
- Have pages "almost tell a story in a very tasteful way"
- Exercise full creative freedom

The multi-page feature maintains the same craftsmanship standards and philosophical coherence while introducing variation across pages.

**Sources:** [canvas-design/SKILL.md:128-130]()

---

## Architectural Rationale

The two-phase separation serves several design goals:

1. **Prevents Literal Translation**: By interposing a philosophical layer, the system avoids direct visualization of user requests, which would produce "cartoony or amateur" results ([canvas-design/SKILL.md:104]()).

2. **Enforces Sophistication**: The philosophy generation forces articulation of aesthetic principles, ensuring subsequent execution has a coherent framework.

3. **Embeds Interpretive Freedom**: The "90% visual design, 10% essential text" principle ([canvas-design/SKILL.md:25]()) is baked into the philosophy generation, making it unavoidable during execution.

4. **Creates Quality Feedback Loop**: The craftsmanship requirements appear in both Phase 1 (philosophy emphasizes expert execution) and Phase 2 (explicit quality checks), reinforcing each other.

5. **Balances Constraint and Freedom**: The philosophy provides aesthetic direction while the "leave creative space" guideline ([canvas-design/SKILL.md:49]()) ensures the execution phase isn't over-constrained.

**Sources:** [canvas-design/SKILL.md:1-130]()

---

