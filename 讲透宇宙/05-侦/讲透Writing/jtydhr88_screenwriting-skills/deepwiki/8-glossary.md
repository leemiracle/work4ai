<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md
- plugins/screenwriting/skills/sw-workflow/SKILL.md
- plugins/screenwriting/skills/sw-workflow/terms.md

</details>



## Purpose and Scope
This page defines the core codebase entities, agent standards, general dramaturgy concepts, television infrastructure terms, and Chinese opera craft vocabulary implemented across the `screenwriting-skills` repository. It serves as a technical reference linking natural-language craft concepts to their exact file paths, schemas, and orchestration contexts.

---

## 1. Codebase Architecture & File Structures

*   **`SKILL.md`**: The primary executable unit for agent runtimes following the open `agentskills.io` specification. Contains YAML frontmatter (`name`, `description`) and Markdown instruction bodies [plugins/screenwriting/skills/sw-workflow/SKILL.md:1-4](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:1-4]().
*   **`reference.md`**: Supplementary markdown files containing tabular data, board card layouts, metric charts, and deep-dive historical/technical rules referenced conditionally by primary skills [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:20-24](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:1-7]().
*   **`story-bible.md`**: A single-file persisted session state artifact that tracks project phase progress, immutable decisions, and a chronological decision log, eliminating context loss across agent sessions [plugins/screenwriting/skills/sw-workflow/SKILL.md:8-12](), [plugins/screenwriting/skills/sw-workflow/SKILL.md:16-34]().
*   **`terms.md`**: The multilingual terminology anchoring infrastructure. Maps standard English craft vocabulary to Chinese source translations and preserves non-English/traditional terms (e.g., *戏眼*, *扣子*, *ト書き*) with mandatory glosses across runtime outputs [plugins/screenwriting/skills/sw-workflow/terms.md:1-14]().
*   **`agentskills.io`**: The open technical standard governing directory layout, frontmatter constraints (`description` <= 1024 characters, matching directory names), and multi-agent compatibility for Claude Code and OpenAI Codex [README.md:7]().
*   **`marketplace.json` policy fields**: Configuration properties inside plugin marketplace manifests (`.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json`) defining plugin distribution parameters, categories, and safety/policy assertions.

```mermaid
graph TD
    A["NaturalLanguageQuery"] --> B["RuntimeOrchestrator"]
    B --> C["sw-workflow/SKILL.md"]
    C --> D["story-bible.md"]
    C --> E["terms.md"]
    C --> F["sw-chinese-opera-banqiang/reference.md"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [README.md:7](), [plugins/screenwriting/skills/sw-workflow/SKILL.md:1-34](), [plugins/screenwriting/skills/sw-workflow/terms.md:1-14]() *

---

## 2. Workflow & Structural Orchestration

*   **Stage Table**: Sequential execution maps defined in `sw-workflow`. Features follow stages 0-7 (startup to business/submission), while TV/streaming series follow a dedicated series stage table (S0-S7) [plugins/screenwriting/skills/sw-workflow/SKILL.md:39-49](), [plugins/screenwriting/skills/sw-workflow/SKILL.md:82-91]().
*   **Entry Path**: Initialization routing logic that inspects user intent and establishes the starting stage (e.g., standard feature development, reverse-engineering an existing draft, adaptation, or specialized opera tracks) [plugins/screenwriting/skills/sw-workflow/SKILL.md:63-76]().
*   **Act Out**: Structural segment boundaries in television and series scripts designed around commercial breaks or narrative pressure points that trigger narrative questions [plugins/screenwriting/skills/sw-workflow/terms.md:84]().
*   **Beat Sheet**: A chronological list of narrative turning points, micro-actions, and emotional shifts (such as Blake Snyder's BS2 15-beat map or episodic beat outlines) [plugins/screenwriting/skills/sw-workflow/terms.md:33]().
*   **Logline**: A one-sentence summary encapsulating the protagonist, inciting incident, core conflict, and stakes (referred to in translation traditions as *计程绳*) [plugins/screenwriting/skills/sw-workflow/terms.md:51]().

Sources: [plugins/screenwriting/skills/sw-workflow/SKILL.md:39-91](), [plugins/screenwriting/skills/sw-workflow/terms.md:33-84]()

---

## 3. Series & Television Infrastructure

*   **Series Engine**: The sustainable structural and thematic framework that allows a multi-episode or multi-season series to generate infinite valid story permutations without exhausting its core premise [plugins/screenwriting/skills/sw-workflow/SKILL.md:85]().
*   **Franchise Four Elements**: The foundational setup comprising concept, conflict, theme, and story pattern used in series bibles [plugins/screenwriting/skills/sw-workflow/SKILL.md:85]().
*   **Showrunner**: The total producer and head writer (`剧目管理人`) responsible for overall vision, staffing, and final script cohesion [plugins/screenwriting/skills/sw-workflow/terms.md:72]().
*   **Writers' Room**: The collaborative environment where story breaking, beat sheet mapping, outline locking, and revision notes take place under showrunner oversight [plugins/screenwriting/skills/sw-workflow/SKILL.md:89-90]().

Sources: [plugins/screenwriting/skills/sw-workflow/SKILL.md:85-90](), [plugins/screenwriting/skills/sw-workflow/terms.md:72]()

---

## 4. Chinese Opera & Traditional Craft

*   **Banqiang / 板腔体**: The metric singing system used in Peking opera, Yu opera, Yue opera, and Qinqiang, where sung passages rely on paired seven- or ten-character lines varied by metre (*banshi*) rather than fixed tune patterns [plugins/screenwriting/skills/sw-workflow/terms.md:153](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3-36]().
*   **Qupai / 曲牌体**: The tune-pattern singing system used in Yuan Zaju, Ming/Qing Chuanqi, and Kunqu, where lyrics are fitted into pre-existing, fixed-melodic-structure musical units (*qupai*) [plugins/screenwriting/skills/sw-workflow/terms.md:154](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:33-37]().
*   **Banshi / 板式**: Metre types within the banqiang system (e.g., *daoban*, *manban*, *yuanban*, *kuaiban*) that dictate tempo, emotional coloring, and syllable constraints [plugins/screenwriting/skills/sw-workflow/terms.md:155](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:10-70]().
*   **Shisanzhe / 十三辙**: The thirteen rhyming categories governing operatic lyric composition and rhyme scheme enforcement [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md:1-13]().
*   **Luogu / 锣鼓**: Percussion accompaniment patterns (*luogubang*) that structure stage movements, entrances, exits, and emotional transitions [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:20-23]().
*   **Hangdang / 行当**: The formalized role-type classification system (*Sheng, Dan, Jing, Chou*) that dictates character execution, physical styling (*qianshi*), and musical range prior to psychological individualization [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md:11-19]().
*   **戏眼 (Xìyǎn)**: The one-line core aesthetic attraction or focal point of an episode or scene [plugins/screenwriting/skills/sw-workflow/terms.md:134]().
*   **扣子 (Kòuzi)**: The suspension or cliffhanger device at the end of a segment or scene (*收煞*) [plugins/screenwriting/skills/sw-workflow/terms.md:135]().
*   **Medium Boundary Table**: A prescriptive matrix mapping which general dramaturgical rules apply to traditional media (such as Chinese opera) and which are explicitly overridden (e.g., replacing 3-act paradigm card structures with flowing field-based scene structures) [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:44-69]().

```mermaid
graph TD
    A["OperaQueryOrInvocation"] --> B["sw-chinese-opera-banqiang/SKILL.md"]
    B --> C["reference.md"]
    B --> D["reference-hangdang.md"]
    B --> E["reference-shisanzhe.md"]
    C --> F["BanshiMetricsTable"]
    D --> G["HangdangFiveFactors"]
    E --> H["ShisanzheRhymeTable"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3-24](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:10-70](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md:11-30](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md:1-15]()*