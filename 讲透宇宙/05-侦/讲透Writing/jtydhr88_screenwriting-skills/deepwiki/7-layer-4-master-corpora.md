<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · page 7 Layer 4 — Master Corpora · fetched 2026-11-12 -->

# Layer 4 — Master Corpora

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md
- plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md

</details>



Layer 4 provides author- and text-specific parsing skills built directly from primary scripts, plays, and master corpuses. While previous layers establish general dramaturgy, medium constraints, and regional traditions, Layer 4 dissects complete works to extract reusable structural patterns, dialogue protocols, and stylistic signatures.

---

## Architecture & Code Entity Mapping

The following diagram bridges natural language concepts of master-corpus parsing to their corresponding code entities and skill directories within the repository.

```mermaid
graph TD
    NL_Ozu[""Ozu Cinematic Style""] --> Code_Ozu[""plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md""]
    NL_Chekhov[""Chekhovian Dramaturgy""] --> Code_Chekhov[""plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md""]
    NL_Succession[""Succession Ensemble Method""] --> Code_Succession[""plugins/screenwriting/skills/succession-series-writing/SKILL.md""]
    NL_Cases[""Series Case Studies""] --> Code_Cases[""plugins/screenwriting/skills/sw-series-case-studies/SKILL.md""]

    Code_Ozu --> Ref_Ozu[""ozu-screenplay-style/reference.md""]
    Code_Chekhov --> Ref_Chekhov[""chekhov-dramaturgy/reference.md""]
    
    sub5[""Master Corpora Engine""] --> NL_Ozu
    sub5 --> NL_Chekhov
    sub5 --> NL_Succession
    sub5 --> NL_Cases
```
*Sources: [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-15](), [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-15]()*

---

## 7.1. Chekhov and Ozu

The `chekhov-dramaturgy` and `ozu-screenplay-style` skills distill structural approaches from classic dramatic and cinematic masters [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-15](), [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-15](). They focus on indirect action, mood-driven structures, and minimalist confessions.

Ozu's style relies on six complete screenplays (such as *Late Spring*, *Early Summer*, and *Tokyo Story*), emphasizing the "family member leaves" master plot, off-screen events paired with on-screen reactions, lie-driven push mechanisms, and pillow-shot scene breaks [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:3-14]. Chekhovian dramaturgy utilizes four-act mood-based structures lacking traditional central climaxes, where major events happen off-stage while characters engage in subtext-heavy, half-step-off dialogue [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:3-14].

For detailed breakdowns of structural tables, reference scripts, and execution rules, see [Chekhov and Ozu](#7.1).

*Sources: [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-45](), [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-45]()*

---

## 7.2. Succession and Series Case Studies

This sub-topic encompasses the `succession-series-writing` ensemble method alongside pilot parsing and Asian series reference libraries (`sw-series-case-studies`). It examines multi-season narrative engines, power dynamics, and family-corporate friction.

The ensemble parsing framework deconstructs modern high-end television writing, analyzing how room workflows, recurring motifs, and character hierarchies drive serialized drama. Case studies unpack pilot architecture, act-out structures, and regional adaptation strategies across Western and Asian broadcasting models.

For detailed breakdowns of pilot analysis, series bibles, and reference libraries, see [Succession and Series Case Studies](#7.2).

*Sources: [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:10-15](), [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:10-15]()*

---

