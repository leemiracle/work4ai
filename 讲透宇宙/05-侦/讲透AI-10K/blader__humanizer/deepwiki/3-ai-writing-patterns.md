<!-- source: DeepWiki mcp.deepwiki.com · repo blader/humanizer · page 3 AI Writing Patterns · fetched 2026-11-19 -->

# AI Writing Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



## Purpose and Scope

This parent page provides a high-level overview of the 26 AI writing patterns (§1–§26) detected and corrected by the Humanizer skill [README.md:30](). Derived from Wikipedia's "Signs of AI writing" guide maintained by WikiProject AI Cleanup [README.md:8](), these patterns capture the structural, rhythmic, and stylistic artifacts produced when large language models optimize for statistical safety across broad subjects [SKILL.md:17-28](). 

The patterns are grouped into six distinct sections (A through F) based on their underlying generative cause [README.md:126-150](). For detailed pattern definitions, before/after examples, and remediation rules, see the child pages:
- [Pattern Catalog Overview](#3.1)
- [Section A — Staging Instead of Stating (§1–§5)](#3.2)
- [Section B — Rhythm by Rule (§6–§11)](#3.3)
- [Section C — Inflation and Borrowed Authority (§12–§18)](#3.4)
- [Section D — Formatting by Rule (§19–§21)](#3.5)
- [Section E — Chat and Draft Leftovers (§22–§25)](#3.6)
- [Section F — Writing for the Wrong Reader (§26)](#3.7)

Sources: [SKILL.md:17-28](), [README.md:8-30]()

---

## Wikipedia Foundation and Pattern Strength

The Humanizer's pattern catalog translates empirical observations from Wikipedia into executable editing rules [README.md:8](). Because language models use statistical algorithms to select what comes next, their output gravitates toward safe, generalized defaults that apply to the widest variety of cases [SKILL.md:17-19](). 

Patterns are numbered sequentially from strongest to weakest [SKILL.md:30](). Patterns §1 through §5 are exceptionally strong tells that justify editing on a single sighting [SKILL.md:30](). Conversely, patterns marked *weak alone* require corroborating tells within the same passage because careful human writers may employ them intentionally [SKILL.md:30]().

```mermaid
graph TB
    subgraph WikipediaSource["Wikipedia Source Material"]
        Article["Wikipedia: 'Signs of AI writing'<br/>WikiProject AI Cleanup"]
    end
    
    subgraph SkillSpec["SKILL.md Behavioral Spec"]
        Catalog["26 Numbered Patterns (§1–§26)<br/>Grouped into Sections A–F"]
        StrengthRules["Pattern Strength Rules<br/>• §1–§5: Strong (instant edit)<br/>• Weak Alone: Needs corroboration"]
    end
    
    subgraph Documentation["Documentation Layer"]
        ReadmeTable["README.md Pattern Table<br/>[README.md:126-150]()"]
    end
    
    Article -->|"Defines behavioral artifacts"| Catalog
    Catalog --> StrengthRules
    Catalog --> ReadmeTable
```

Sources: [SKILL.md:17-31](), [README.md:8-30]()

---

## The Six Pattern Sections (A–F)

The 26 patterns are categorized into six functional groups within `SKILL.md` and `README.md` [README.md:126-150](). 

```mermaid
graph LR
    Root["HumanizerPatternCatalog<br/>SKILL.md"]
    
    SecA["SectionA<br/>StagingInsteadOfStating<br/>§1–§5"]
    SecB["SectionB<br/>RhythmByRule<br/>§6–§11"]
    SecC["SectionC<br/>InflationAndAuthority<br/>§12–§18"]
    SecD["SectionD<br/>FormattingByRule<br/>§19–§21"]
    SecE["SectionE<br/>ChatLeftovers<br/>§22–§25"]
    SecF["SectionF<br/>WrongReader<br/>§26"]
    
    Root --> SecA
    Root --> SecB
    Root --> SecC
    Root --> SecD
    Root --> SecE
    Root --> SecF
```

### Section A — Staging Instead of Stating (§1–§5)
Covers conversational scaffolding that signals importance rather than delivering facts. This includes `NotXButY` contrasts (§1), one-line closers and dramatic fragments (§2), deep-sounding sayings (§3), staged run-ups (§4), and arguing with unraised objections (§5) [README.md:126-135](). 
For details, see [Section A — Staging Instead of Stating (§1–§5)](#3.2).

### Section B — Rhythm by Rule (§6–§11)
Addresses mechanical cadences imposed on prose, such as forced triads (§6), repeated sentence openings (§7), dash overuse (§8), stacked qualifiers (§9), hyphenated pairs (§10), and passive voice or missing subjects (§11) [README.md:136-145](). Several of these are classified as *weak alone*.
For details, see [Section B — Rhythm by Rule (§6–§11)](#3.3).

### Section C — Inflation and Borrowed Authority (§12–§18)
Examines overused AI vocabulary (§12), inflated significance (§13), vague associations (§14), shallow `-ing` phrases (§15), sales language (§16), borrowed authority (§17), and avoiding simple copulas like `is`/`are`/`has` (§18).
For details, see [Section C — Inflation and Borrowed Authority (§12–§18)](#3.4).

### Section D — Formatting by Rule (§19–§21)
Focuses on typographic embellishments, including bold text used as decoration (§19), decorative headings with Title Case, emojis, or separators (§20), and curly quotation marks applied by rule (§21).
For details, see [Section D — Formatting by Rule (§19–§21)](#3.5).

### Section E — Chat and Draft Leftovers (§22–§25)
Identifies conversational residue left over from generation, such as chatbot wrapper phrases (§22), knowledge-limit disclaimers and guesses (§23), headings repeated verbatim in the first sentence (§24), and writing about the document or prompt rather than its subject (§25).
For details, see [Section E — Chat and Draft Leftovers (§22–§25)](#3.6).

### Section F — Writing for the Wrong Reader (§26)
Covers pattern §26, which involves re-explaining background information the reader already knows and delaying core decisions in replies. It highlights audience adaptation rules and voice-sample overrides.
For details, see [Section F — Writing for the Wrong Reader (§26)](#3.7).

Sources: [README.md:126-150](), [SKILL.md:57-150]()

---

