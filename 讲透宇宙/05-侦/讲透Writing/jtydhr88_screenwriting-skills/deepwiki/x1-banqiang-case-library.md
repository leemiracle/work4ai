<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · extra page Banqiang Case Library · fetched 2026-11-12 -->

# Banqiang Case Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md

</details>



## Purpose and Scope
This page documents the technical implementation and corpus architecture of `sw-chinese-opera-banqiang-cases`, the worked full-length script corpus and creation records for the Banqiang (板腔体) system within the `screenwriting-skills` framework [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:1-4](). It provides empirical reference data, aria statistics, rhyme schemes, and structural breakdowns for classic, modern, and contemporary experimental opera texts. Methodological rules are defined in `sw-chinese-opera-banqiang`, whereas this page governs the canonical text analyses, version diffs, and authorial creation records [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:10]().

---

## 1. Corpus Architecture and Reference File Routing

The skill is structured around a central manifest (`SKILL.md`) that delegates technical analyses to dedicated Markdown reference files based on genre, author, and regional system [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:10-12](). 

```mermaid
graph TD
    A["sw-chinese-opera-banqiang-cases/SKILL.md"] --> B["reference-jingju.md"]
    A --> C["reference-baishezhuan.md"]
    A --> D["reference-chaoyanggou.md"]
    A --> E["reference-panjinlian.md"]
    A --> F["reference-luo-yueju.md"]
    A --> G["reference-luo-difangxi.md"]
    A --> H["reference-chuangzuoji.md"]
    B --> B1["Suolinnang Banshi & Aria Count"]
    B --> B2["Shajiabang Two-Version Diff"]
    C --> C1["Baishezhuan 16-Scene Breakdown"]
    D --> D2["Chaoyanggou 50 Arias & Rhymes"]
    E --> E1["Panjinlian 14 Structural Units"]
    F --> F1["Li Qingzhao Word-Match Framework"]
    G --> G1["Jinlong yu Fuyou Allegory Units"]
    H --> H1["Weng Ouhong & Fan Junhong Index"]

    classDef default stroke:#333,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping natural opera scripts to structured markdown reference entities (`reference-*.md`).*

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:1-12]()

---

## 2. Jingju Corpora: *Suolinnang* and *Shajiabang*

The Jingju corpus establishes benchmarks for aria distribution in classical aria-heavy plays (*Suolinnang*) and structural modernization (*Shajiabang*) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:31-70]().

### *Suolinnang* (锁麟囊) Structural Layout
- **Version Base**: Revised score edition edited by Wang Yinqiu and transcribed by Gu Yongxiang (Shanghai Wenyi, 1983), representing the post-premiere canonical score rather than the 1940 premiere script [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:33]().
- **Structural Distribution**: 12 scenes, 65 arias spanning ~196 lines [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:35]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:16-30](). Four scenes contain zero arias (Scenes 1, 4, 6, 8), while Scene 12 concentrates 28 arias (43% of the text) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:35]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:16-30]().
- **Aria Mechanics**: Only 20 of 65 arias are metred board-songs (上板段), while free-rhythm sanban and yaoban account for 40% (27 arias) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:37]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:31](). The `[Erliu]` (二六) metre appears exactly twice, symmetrically bracketing the structural arc (Scene 5 and Scene 12), always immediately following `[Liushui]` (流水) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:37]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:136]().

### *Shajiabang* (沙家浜) Modernization Mechanics
- **Version Base**: 1965 August text (China Theater Publishing House), featuring 10 scenes and 36 arias, distinct from the 1970 Red Flag canonical text [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:53]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:6]().
- **Aria-Dialogue Functional Split**: Xipi (西皮) is assigned to physical action and direct confrontation, whereas Erhuang (二黄) is restricted to retrospective narration and psychological entrapment (all four Erhuang arias fail to advance plot) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:57]().
- **Rhyme System Constraints**: Exactly 7 rhyme groups are used across 36 arias. The *Jiangyang* (江阳) group dominates with 15 arias; every scene operates under a strict single-rhyme constraint where rhyme switching signals a scene boundary or line transition [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:57]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:31-70](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:1-148]()

---

## 3. Traditional Adaptation & Versioning: *Baishezhuan*

Tian Han's 1955 edition of *Baishezhuan* (作家出版社, 16 scenes) serves as the baseline for traditional script revision, contrasting with modified online texts [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:73]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md:1-5]().

```mermaid
graph TD
    A["Raw Traditional Material"] --> B["Audit Layer 1: Retention List"]
    A --> C["Audit Layer 2: Relocation & Deletion"]
    A --> D["Audit Layer 3: New Structural Insertion"]
    B --> E["Retain Traditional Paizi & Dingchangshi"]
    C --> D1["Delete 'Jianyao' Scene"]
    C --> D2["Relocate Duet into 'Shiyi'"]
    D --> F1["Add Wind God Escorting Xuxian"]
    D --> F2["Insert Xuxian Fanyipi Aria"]

    classDef default stroke:#333,fill:none;
```
*Figure 2: Three-Column Audit Pipeline for Traditional Opera Adaptation mapped from Tian Han's methodological practice.*

- **Scene Length Proportions**: Spans extreme inequalities. The longest scenes—*Duanqiao* (15 pages), *Jiubian* (11 pages), and *Youhu* (10 pages)—map directly to the three turning points of the Bai-Xu relationship, while functional transit scenes (*Shoushan*, *Shuidou*, *Dujiang*) occupy 2 pages each [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:75]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md:9-29]().
- **Wang Yaoqing's Five Rules**:
  1. Lyrics need not be overly rigid to allow melodic room for vocal styling [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]().
  2. Cut redundant scenes (e.g., *Jianyao*) but preserve core duets by relocating them into subsequent scenes (*Shiyi*) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md:77]().
  3. Precise lexical edits alter subtext (e.g., changing "ancestor protects him" to "facing toward him") [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]().
  4. Integration of non-standard boards (*Gaobaizi*) without genre conflict [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]().
  5. Whole-scene acoustic shifts between Xipi and Erhuang [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:71-90](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md:1-117]()

---

## 4. Vernacular Integration & Dialect Scaling: *Chaoyanggou*

Yang Lanchun's *Chaoyanggou* (人民文学出版社 1978 rev. ed., 9 scenes, 50 arias) demonstrates how vernacular speech and regional dialects enter operatic lyricism [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:92-98]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:1-24]().

- **Singing-to-Dialogue Ratio**: Ranges from 8:92 in Scene 5 (mass crowd scenes relying on speech) to 73:26 in Scene 8 (intense mother-daughter confrontation relying on arias), proving the structural rule: *ensemble scenes use dialogue, polarized duels use arias* [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:96]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:13-27]().
- **Metrical Distribution**: The `[Erban]` (二八板) family dominates with 11 distinct usages (medium, fast, slow, Eastern/Western Henan styles), while slow boards are strictly sequestered to opening soliloquies and off-stage choruses [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:98]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:90-94]().
- **Rhyme Tolerances**: Lower bounds on vernacular art require 100% rhyme matching on line endings (lower lines) and ~50% on upper lines, accepting wide rhymes (*kuandie*), dialect alignment, and intra-aria rhyme shifts across 50 arias without strict enforcement of classical strictures [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:98]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:35-37]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:92-98](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:1-103]()

---

## 5. Absurdity and Trans-Spatial Dramaturgy: *Panjinlian*

Wei Minglun’s *Panjinlian* (北方文艺出版社 1987) establishes an absurd, trans-spatial Sichuan opera model across 14 non-sequential structural units [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:1-33]().

- **Trans-Spatial Character Table**: Incorporates non-diegetic commentators (Shi Nai'an, Lu Shasha, Jia Baoyu, Anna Karenina, Wu Zetian, Tang Cheng) who share the physical stage via an elevated cloud-platform (*Yuntai*) without altering the historical storyline [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:36-52]().
- **Bangqiang (帮腔) Functions**: Off-stage ensemble backing does not merely maintain rhythm; it functions as an objective moral narrator, subtext translator, and psychological foil that breaks dramatic illusion [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:64-102]().
- **Sichuan Rhyme Adjustments**: Operates on Sichuan Mandarin phonology where front/back nasal endings merge (e.g., *Renchen* and *Zhongdong* rhyme together) and entering tones map to oblique categories, requiring distinct evaluation rules compared to standard Mandarin rhyme dictionaries [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:57]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:1-102]()

---

## 6. Contemporary Regional Opera & Yueju Corpora

The corpus includes modern Yueju works by Luo Huaizhen (*Li Qingzhao*, *Zhenjia Fuma*) and regional pieces (*Jinlong yu Fuyou*, *Dianqi*) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:12]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md:1-6]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md:1-6]().

### Yueju Word-Match Framework (*Li Qingzhao*)
- **Structure**: 7 scenes corresponding to 7 Ci poems, where each poem frames the dramatic boundaries of the scene [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md:11]().
- **Aria-Dialogue Interface**: Every lyric segment begins with an explicit vocative or conversational prefix (e.g., "Mingchang ya—", "Zhao gongzi ya—"), establishing a strict rule for bridging spoken text to sung meter [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md:124]().

### Regional Opera Allegory (*Jinlong yu Fuyou*)
- **Structure**: 7 units (Prologue, 5 Acts, Epilogue) set in an unnamed pre-dynastic feudal state using allegorical character names (*Jinlong* as royal power, *Fuyou* as ephemeral life) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md:11-25]().
- **Prop Chain Integration**: A single physical helmet functions as cooking pot, proof of lineage, instrument of mutilation, and the final visual motif of cyclic political corruption [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md:116]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md:1-127](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md:1-120]()

---

## 7. Authorial Creation Records and Adaptation Logs

The corpus indexes Weng Ouhong's 50+ creation notes (*Bianju Shengyai*) and Fan Junhong's adaptation essays, capturing metadata on commercial viability versus structural purity [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md:1-55]().

- **Weng Ouhong’s Structural Rule for Remakes**: When adding book-ends to traditional skeleton plays (*Guzi laoxi*), the success criterion for new material is that *it must be indistinguishable from the original text* [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md:31]().
- **Actor-Driven Architecture**: Plays are tailored strictly to actor line-type hierarchies (e.g., balancing supporting Chou roles to carry comedic relief in tragic frameworks, as in *Suolinnang*) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:35]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md:33]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md:1-55]()

---

