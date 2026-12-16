<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/instagram-agent-skill · page 3 Humanizer Subsystem · fetched 2026-12-01 -->

# Humanizer Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-human/SKILL.md](skills/ig-human/SKILL.md)

</details>



The Humanizer subsystem (`ig-human`) serves as the mandatory quality gate for the `instagram-agent-skill` codebase. Its primary purpose is to strip machine fingerprints—such as AI slop words, invisible watermark characters, and unnatural typographic choices—from generated text before any caption, script, comment, reply, or DM is presented to the user [skills/ig-human/SKILL.md:2-10](). 

The subsystem coordinates three primary file-based assets: a decontamination script `humanize.py`, a reference lexicon `slop.json`, and a scoring panel `detect.py` [skills/ig-human/SKILL.md:14-29](). 

For full technical details on each component, refer to the child pages:
- [humanize.py Decontamination Pipeline](#3.1)
- [The Slop Lexicon (slop.json)](#3.2)
- [detect.py: Five-Check Panel](#3.3)

---

## Subsystem Architecture and Execution Flow

The humanization process enforces a strict order of operations [skills/ig-human/SKILL.md:103-111](). Raw text passes through automated stripping and lexical replacement in `humanize.py`, followed by manual structural edits for flagged syntax, and finally evaluation via `detect.py`.

```mermaid
graph TD
    A["RawDraftText"] --> B["humanize.py"]
    B --> C["SlopLexiconSlopJson"]
    B --> D["CleanedTextOutput"]
    D --> E["ManualStructuralRewrite"]
    E --> F["detect.py"]
    F --> G["FiveCheckPanel"]
    G --> H{{"PassVerdict70Plus"}}
    
    subgraph "Natural Language Space"
        A
        D
        E
    end

    subgraph "Code Entity Space"
        B
        C
        F
        G
    end
```
*Sources: [skills/ig-human/SKILL.md:1-111]() *

---

## 3.1 humanize.py Decontamination Pipeline

The `humanize.py` utility acts as the automated decontamination engine. It executes deterministic string operations to clean mechanical artifacts that standard editors cannot see. This includes wiping invisible zero-width characters, normalizing typographic punctuation (such as converting em dashes to commas and curly quotes to straight quotes), and swapping stock AI phrases using reference entries from `slop.json` [skills/ig-human/SKILL.md:40-58]().

For deep technical documentation on URL shielding, invisible character stripping, typographic mapping, and restoration passes, see [humanize.py Decontamination Pipeline](#3.1).

*Sources: [skills/ig-human/SKILL.md:39-58]() *

---

## 3.2 The Slop Lexicon (slop.json)

Lexical replacement rules are centralized in `slop.json`. The lexicon codifies 154 stock words and phrases, 18 invisible character classes, 11 typographic substitutions, and 16 structural tells [skills/ig-human/SKILL.md:23-28](). It includes an Instagram-specific vocabulary block targeting platform clichés like "stop scrolling" and "tag someone who needs this" [skills/ig-human/SKILL.md:25-28]().

For detailed breakdowns of phrase families, invisible code points, and structural regexes, see [The Slop Lexicon (slop.json)](#3.2).

*Sources: [skills/ig-human/SKILL.md:23-28]() *

---

## 3.3 detect.py: Five-Check Panel

To verify output quality, `detect.py` runs a five-check heuristic evaluation panel measuring **BURSTINESS**, **SPECIFICITY**, **SLOP DENSITY**, **FINGERPRINT**, and **VOICE** [skills/ig-human/SKILL.md:77-88](). The verdict engine weights the overall mean at 60% and the weakest single check at 40%, requiring a score of 70+ overall with no individual check falling below 55 to achieve a PASS verdict [skills/ig-human/SKILL.md:89-91]().

```mermaid
graph TD
    A["CleanedTextInput"] --> B["detect.py"]
    B --> C["BurstinessCheck"]
    B --> D["SpecificityCheck"]
    B --> E["SlopDensityCheck"]
    B --> F["FingerprintCheck"]
    B --> G["VoiceCheck"]
    C --> H["ScoreAggregation"]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I{{"FinalVerdictMean60Weakest40"}}

    subgraph "Heuristic Scoring Panel"
        C
        D
        E
        F
        G
    end

    subgraph "Code Entity Space"
        B
        H
        I
    end
```
*Sources: [skills/ig-human/SKILL.md:77-92]() *

For comprehensive documentation on individual check implementations and score calculation formulas, see [detect.py: Five-Check Panel](#3.3).

---

