<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · page 6 Layer 3 — Tradition and Trade · fetched 2026-11-12 -->

# Layer 3 — Tradition and Trade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-american-case-studies/SKILL.md
- plugins/screenwriting/skills/sw-industry-business/SKILL.md
- plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md
- plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md

</details>



Layer 3 encapsulates regional creative paradigms—spanning American, Japanese, Korean, and French methodologies—alongside the commercial trade mechanics, legal frameworks, and production chains that govern screenwriting execution. While Layers 1 and 2 define universal dramaturgy and medium-specific structures, Layer 3 grounds these principles in cultural context and industry reality.

For full details on regional craft paradigms, see [Regional Methodologies](#6.1). For mainland production pipelines, see [Chinese Series Practice and Production Chain](#6.2). For commercialization, contracts, and market entry, see [Industry and Business](#6.3).

---

## 6.1 Regional Methodologies

Regional methodologies analyze distinct national production environments and craft paradigms. The codebase aggregates these into specialized skills: `sw-american-case-studies`, `sw-japanese-screenwriting`, and `sw-korean-french-screenwriting`. 

The Korean and French practices emphasize rigorous field research, emotional continuity, table reads, and producer-writer-director triads [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:10-12](). Japanese methodologies balance structure-first approaches against character- and fragment-driven models [plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:14-23](). American case studies dissect classical Hollywood genre mechanics, value pairs, and structural blueprints [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:10-22]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A[""Korean-French Craft Paradigm""] --> B[""Field Research & Dialogue Last""]
      C[""Japanese Craft Paradigm""] --> D[""Structure vs Fragment Priority""]
      E[""American Craft Paradigm""] --> F[""Genre Mechanics & Value Pairs""]
    end
    subgraph "Code Entity Space"
      B --> G[""plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md""]
      D --> H[""plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md""]
      F --> I[""plugins/screenwriting/skills/sw-american-case-studies/SKILL.md""]
    end
```
Sources: `plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:1-12`, `plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:14-23`, `plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:10-22`

---

## 6.2 Chinese Series Practice and Production Chain

The Chinese series practice module codifies mainland television workflows, regulatory constraints, approval filing stages, and sample documents. It maps the complex bureaucratic and creative pipeline required to develop serialized content for mainland broadcast and streaming platforms.

This domain handles the transition from initial concept approval and synopsis filing to episode-by-episode script execution under strict censorship and genre guidelines. For deep technical breakdowns, sample documents, and case analyses, refer to the child page [Chinese Series Practice and Production Chain](#6.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
      P1[""Mainland TV Workflow""] --> P2[""Regulatory Filing & Censorship""]
      P2 --> P3[""Series Production Chain""]
    end
    subgraph "Code Entity Space"
      P3 --> P4[""plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md""]
    end
```
Sources: `plugins/screenwriting/skills/sw-workflow/terms.md:1-50`

---

## 6.3 Industry and Business

The industry and business layer governs the economic and professional survival of the screenwriter. It parses buyer perspectives, logline pitches, query letters, WGA minimum agreements, option contracts, and credit arbitration rules [plugins/screenwriting/skills/sw-industry-business/SKILL.md:3-10]().

The skill `sw-industry-business` codifies the transactional interface between creators and gatekeepers. Key operational vectors include the PROBLEM seven-element idea test [plugins/screenwriting/skills/sw-industry-business/SKILL.md:30-41](), query letter protocols [plugins/screenwriting/skills/sw-industry-business/SKILL.md:70-72](), option agreements versus outright sales, and WGA screen credit arbitration workflows [plugins/screenwriting/skills/sw-industry-business/SKILL.md:82-84]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      B1[""Idea Evaluation & PROBLEM Test""] --> B2[""Query Letter & Submission""]
      B2 --> B3[""Contracts Options & WGA Credits""]
    end
    subgraph "Code Entity Space"
      B1 --> B4[""plugins/screenwriting/skills/sw-industry-business/SKILL.md""]
      B2 --> B4
      B3 --> B4
    end
```
Sources: `plugins/screenwriting/skills/sw-industry-business/SKILL.md:3-84`

---

