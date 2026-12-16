<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · extra page Qupai Case Library · fetched 2026-11-12 -->

# Qupai Case Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-bashan.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-taohuashan.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md

</details>



### Purpose and Scope
The `sw-chinese-opera-qupai-cases` skill provides empirical, worked structural analyses of major full-length traditional and modern *qupai* (曲牌体) opera scripts [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:1-4](). Operating as a pure corpus rather than a methodology manual, it stores concrete act-by-act data, tune counts, prosodic breakdowns, and staging conventions for Guan Hanqing’s Yuan *zaju* (元杂剧), Tang Xianzu’s *Mudanting* (牡丹亭), Kong Shangren’s *Taohuashan* (桃花扇), Hong Sheng’s *Changshengdian* (长生殿), and Wei Minglun’s *Bashan Xiucai* (巴山秀才) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:6-10](). 

---

## 1. Corpus Architecture and Reference Data Mapping

To maintain token budget efficiency within the core agent runtime, the skill separates directional design conclusions from raw tabular data. The root `SKILL.md` contains strict structural rules and macro-conclusions, while all act-by-act data tables, full tune sequence listings, and primary text instances are offloaded to dedicated reference markdown files (`reference-zaju.md`, `reference-mudanting.md`, `reference-taohuashan.md`, `reference-changshengdian.md`, `reference-bashan.md`) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:10-12]().

```mermaid
graph TD
    A["SKILL.md"] --> B["reference-zaju.md"]
    A --> C["reference-mudanting.md"]
    A --> D["reference-taohuashan.md"]
    A --> E["reference-changshengdian.md"]
    A --> F["reference-bashan.md"]
    
    subgraph "Natural Language Space"
        N1["Yuan Zaju Corpus"]
        N2["Mudanting 55 Scenes"]
        N3["Taohuashan Dual-Line"]
        N4["Changshengdian 50 Scenes"]
        N5["Bashan Xiucai Gaoqiang"]
    end
    
    N1 -.-> B
    N2 -.-> C
    N3 -.-> D
    N4 -.-> E
    N5 -.-> F
```

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:10-13]()`, `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md:1-5]()`

---

## 2. Yuan Zaju Corpus: Twelve Acts of Empirical Evidence

Covering three representative plays by Guan Hanqing (*Dou E Yuan*, *Jiu Fengchen*, and *Jin Xianchi*), this segment establishes the baseline metrics of Northern *zaju* structure across twelve total acts plus wedges [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:34-38]().

### Structural and Prosodic Constants
- **Tune Count & Mode Consistency:** Across 126 total tune instances (41/44/41 per play), the first act strictly utilizes the *Xianlv* (仙吕) mode and the final act utilizes *Shuangdiao* (双调) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:42]().
- **Exclusive Solo Singing (排他唱权):** All four acts of a standard *zaju* are sung exclusively by the designated lead role (typically the *zhengdan*, 正旦) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:42](). Secondary characters possess zero vocal assignments in the acts, creating an uncompromised single-protagonist audio channel.
- **Rhyme Unit Rule:** Each act maintains a single rhyme scheme from start to finish without modulation, while adjacent acts transition to entirely new rhyme sets [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:42]().

```mermaid
graph LR
    W["Wedge / 楔子\nOptional / Mode Varies"] --> A1["Act 1 / 第一折\nXianlv Mode / Single Rhyme"]
    A1 --> A2["Act 2 / 第二折\nNanlv Mode / Single Rhyme"]
    A2 --> A3["Act 3 / 第三折\nZhengong Mode / Highest Density"]
    A3 --> A4["Act 4 / 第四折\nShuangdiao Mode / Resolution"]
    
    subgraph "Code Entity Space: reference-zaju.md §1"
        W
        A1
        A2
        A3
        A4
    end
```

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:34-47](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md:7-47]()`

---

## 3. *Mudanting*: The 55-Scene Southern Drama Benchmark

Tang Xianzu’s *Mudanting* (牡丹亭) represents the zenith of Southern *chuanqi* (传奇) writing, spanning 55 scenes and approximately 420 individual tunes [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:67-75]().

### Core Structural Mechanics
- **Scene-Length Density Curve:** Scene lengths range from 2 to 20 tunes. The density of tune placement directly correlates with the emotional weight of the scene [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:75](). Major emotional outbursts (e.g., Scene 10 *Jingmeng*, Scene 12 *Xunmeng*) are systematically buffered by short, low-tune transitional scenes (e.g., Scene 11 *Cijie*) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md:29-32]().
- **North-South Tune Division of Labor:** Northern suites are reserved for externalized dramatic forces (military incursions, underworld judgment, official court trials) and are restricted to single-character solo delivery, preserving Yuan *zaju* conventions within the Southern framework [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:79](). Southern suites handle internal emotional states, domestic drama, and multi-character lyrical exchanges.
- **Composite Suite Execution:** Advanced structures like the *Yuanjia* (圆驾) suite merge northern and southern tunes into tightly governed musical arcs [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:3]().

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:67-83](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md:8-36]()`

---

## 4. *Taohuashan*: Dual-Line Intertwining and Authorial Rules

Kong Shangren’s *Taohuashan* (桃花扇) structures 44 scenes (40 numbered plus 4 unnumbered operational frames) around parallel narrative threads: the romantic liaison (离合线) of Hou Fang域 and Li Xiangjun versus the dynastic collapse (兴亡线) of the Ming court [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:101-109]().

### Structural Interlocking Rules
- **Anti-Clumping Rule:** Never sequence more than two consecutive scenes on the exact same narrative line [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-taohuashan.md:60-65](). When the political faction (兴亡线) gains momentum, an immediate counter-scene of suffering or vulnerability must follow on the romance line (离合线) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:109]().
- **Midpoint Division:** The play divides cleanly into upper and lower halves of 20 scenes each, performed across two consecutive nights, with the first half maintaining self-contained structural integrity without premature closure [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:109]().
- **Object Transformation:** The central prop—a folding fan—undergoes seven distinct formal and symbolic transformations, mirroring the moral shifts of the characters and physically anchoring narrative progression [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:3]().

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:101-109](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-taohuashan.md:1-17]()`

---

## 5. *Changshengdian* and *Bashan Xiucai*: Staging Tables and Modern Adaptations

### Hong Sheng’s *Changshengdian* Staging Metrics
Wang Jilie’s formal analysis of *Changshengdian* supplies a 50-scene structural matrix governed by the "Three Non-Repeats" principle: tunes do not repeat across the entire body, adjacent scenes do not share musical modes, and adjacent scenes do not repeat principal characters [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:10-15](). Furthermore, South tunes are categorized into six functional emotional classes (*Joy*, *Travel*, *Grief*, *Melancholy*, *Action*, *Expression*) to guide orchestration [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:65-74]().

### Wei Minglun’s *Bashan Xiucai* (1983 Sichuan Gaoqiang)
Demonstrating modern adaptation of the *qupai* system, *Bashan Xiucai* incorporates 43 tunes and 9 *bangqiang* (帮腔 - offstage chorus assistance) passages [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:3](). The *bangqiang* acts as an objective narrative commentator, interjecting to reinforce psychological subtext, bridge temporal gaps, or amplify individual grief into collective historical resonance [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-bashan.md:67-118]().

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:3](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:7-81](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-bashan.md:7-118]()`

---

## 6. Transferable Craft Devices and Structural Error Diagnostics

Writers utilize the case library to diagnose structural flaws and deploy proven classical techniques across new screenplays or traditional librettos [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:1-4]().

| Diagnostic Symptom | Classical Source Case | Corrective Technical Action |
|---|---|---|
| Monologue feels static or purely expository | Guan Hanqing (*reference-zaju.md* §5) | Cut tune length; slice tune into 2–3 segments separated by physical stage business (*kejie*, 科介) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md:54-62]() |
| Ensemble scene lacks focus | Tang Xianzu (*reference-mudanting.md* §2) | Assign a unified theme tune via parallel solo segments (*tongpai fanyong*, 同牌反复) with differing emotional modifiers [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md:79-90]() |
| Act-to-act pacing fatigue | Hong Sheng (*reference-changshengdian.md* §4) | Insert an obligatory short transitional "bridge scene" (*guomai xi*, 过脉戏) utilizing fast-tempo short tunes [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:98-110]() |
| Historical adaptation lacks structural friction | Kong Shangren (*reference-taohuashan.md* §8) | Isolate the protagonist by removing supportive kin, criminalize safe actions, and force moral compromise [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-taohuashan.md:1-5]() |

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:10-12](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md:54-62](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md:79-90](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:98-110]()`

---

