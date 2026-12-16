<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/THUOCL · page 2 Lexicon Domains · fetched 2026-11-19 -->

# Lexicon Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page summarizes all eleven domain-specific lexicons included in THUOCL, providing a consolidated reference for entry counts, source corpora, file locations, and example terms. It covers the scope and rationale of the domain breakdown.

For details on the file format shared by all lexicons, see [Lexicon File Format](#1.1). For the corpora used to compute DF values, see [Source Corpora](#1.2). For integration with the THULAC segmenter, see [Integration with THULAC](#3).

---

## Domain Reference Table

The following table lists every lexicon in the `data/` directory with its key attributes.

| Domain | File | Entries | Corpus | Last Updated |
|---|---|---|---|---|
| IT | `data/THUOCL_IT.txt` | 16,000 | CSDN Blog | 2016-12-24 |
| Finance | `data/THUOCL_caijing.txt` | 3,830 | Sina News | 2016-12-24 |
| Idioms | `data/THUOCL_chengyu.txt` | 8,519 | Sina News | 2016-12-24 |
| Place Names | `data/THUOCL_diming.txt` | 44,805 | Sogou | 2017-06-01 |
| Historical Figures | `data/THUOCL_lishimingren.txt` | 13,658 | Sina News | 2016-12-24 |
| Poetry | `data/THUOCL_poem.txt` | 13,703 | Sina News | 2017-01-20 |
| Medical | `data/THUOCL_medical.txt` | 18,749 | Sina News | 2017-01-20 |
| Food | `data/THUOCL_food.txt` | 8,974 | Sogou | 2017-04-20 |
| Law | `data/THUOCL_law.txt` | 9,896 | Sogou | 2017-04-28 |
| Automotive | `data/THUOCL_car.txt` | 1,752 | Sogou | 2017-05-15 |
| Animals | `data/THUOCL_animal.txt` | 17,287 | Sogou | 2017-06-01 |

Sources: [README.md:33-132]()

---

## Domain Size Distribution

**Diagram: Entry Count by Lexicon File**

```mermaid
bar
    title "Entry Count per Lexicon File"
    x-axis ["THUOCL_IT.txt", "THUOCL_caijing.txt", "THUOCL_chengyu.txt", "THUOCL_diming.txt", "THUOCL_lishimingren.txt", "THUOCL_poem.txt", "THUOCL_medical.txt", "THUOCL_food.txt", "THUOCL_law.txt", "THUOCL_car.txt", "THUOCL_animal.txt"]
    y-axis "Entry Count" 0 --> 50000
    bar [16000, 3830, 8519, 44805, 13658, 13703, 18749, 8974, 9896, 1752, 17287]
```

Sources: [README.md:33-132]()

---

## Corpus-to-Domain Mapping

Each lexicon's DF values are computed against a corpus chosen to match that domain's typical publication context. The corpus assignment affects the magnitude and comparability of DF values between lexicons.

**Diagram: Corpus Assignment per Lexicon File**

```mermaid
graph LR
    CSDN["CSDN Blog\n3,785,976 docs\n2014.07–2016.07"]
    SINA["Sina News\n8,421,097 docs\n2008.01–2016.11"]
    SOGOU["Sogou Corpus\n729,008,561 docs"]

    CSDN --> IT["data/THUOCL_IT.txt\n16,000 entries"]

    SINA --> CAI["data/THUOCL_caijing.txt\n3,830 entries"]
    SINA --> CHE["data/THUOCL_chengyu.txt\n8,519 entries"]
    SINA --> LIS["data/THUOCL_lishimingren.txt\n13,658 entries"]
    SINA --> POE["data/THUOCL_poem.txt\n13,703 entries"]
    SINA --> MED["data/THUOCL_medical.txt\n18,749 entries"]

    SOGOU --> DIM["data/THUOCL_diming.txt\n44,805 entries"]
    SOGOU --> FOO["data/THUOCL_food.txt\n8,974 entries"]
    SOGOU --> LAW["data/THUOCL_law.txt\n9,896 entries"]
    SOGOU --> CAR["data/THUOCL_car.txt\n1,752 entries"]
    SOGOU --> ANI["data/THUOCL_animal.txt\n17,287 entries"]
```

Sources: [README.md:28-132]()

> **Note on DF comparability:** DF values within a single file are internally consistent, but values from files backed by different corpora are not directly comparable in magnitude. `THUOCL_IT.txt` DF values come from a 3.8M-document corpus, while `THUOCL_diming.txt` DF values come from a 729M-document corpus — roughly 193× larger.

---

## Domain Summaries

Each domain below maps to a dedicated child page. The table below provides example terms drawn from the README for quick orientation.

**Diagram: Domain, File, and Example Terms**

```mermaid
graph TD
    DATA["data/"]

    DATA --> IT["THUOCL_IT.txt"]
    DATA --> CAI["THUOCL_caijing.txt"]
    DATA --> CHE["THUOCL_chengyu.txt"]
    DATA --> DIM["THUOCL_diming.txt"]
    DATA --> LIS["THUOCL_lishimingren.txt"]
    DATA --> POE["THUOCL_poem.txt"]
    DATA --> MED["THUOCL_medical.txt"]
    DATA --> FOO["THUOCL_food.txt"]
    DATA --> LAW["THUOCL_law.txt"]
    DATA --> CAR["THUOCL_car.txt"]
    DATA --> ANI["THUOCL_animal.txt"]

    IT --> IT_EX["e.g. 文件备份, C++编程, 虚拟地址"]
    CAI --> CAI_EX["e.g. 全面收购, 调整方案, 差价"]
    CHE --> CHE_EX["e.g. 故作高深, 因地制宜, 用之不竭"]
    DIM --> DIM_EX["e.g. 浙江, 澳大利亚, 珠穆朗玛峰"]
    LIS --> LIS_EX["e.g. 诸葛亮, 陆游, 孙权"]
    POE --> POE_EX["e.g. 更上一层楼, 路漫漫其修远兮"]
    MED --> MED_EX["e.g. 充血, 皮疹, 冬虫夏草"]
    FOO --> FOO_EX["e.g. 土豆, 火锅, 意大利面"]
    LAW --> LAW_EX["e.g. 版权, 有限责任公司"]
    CAR --> CAR_EX["e.g. 轿车, 车展, 前挡风玻璃"]
    ANI --> ANI_EX["e.g. 信鸽, 梅花鹿, 斑尾林鸽"]
```

Sources: [README.md:35-132]()

| Domain | File | Sample Terms | Detail Page |
|---|---|---|---|
| IT | `THUOCL_IT.txt` | 文件备份, 虚拟地址, C++编程 | [IT Lexicon](#2.1) |
| Finance | `THUOCL_caijing.txt` | 全面收购, 调整方案, 差价 | [Finance Lexicon](#2.2) |
| Idioms | `THUOCL_chengyu.txt` | 故作高深, 因地制宜, 求贤若渴 | [Idioms Lexicon](#2.3) |
| Place Names | `THUOCL_diming.txt` | 浙江, 澳大利亚, 珠穆朗玛峰 | [Place Names Lexicon](#2.4) |
| Historical Figures | `THUOCL_lishimingren.txt` | 诸葛亮, 陆游, 张伯伦 | [Historical Figures Lexicon](#2.5) |
| Poetry | `THUOCL_poem.txt` | 更上一层楼, 路漫漫其修远兮 | [Poetry Lexicon](#2.6) |
| Medical | `THUOCL_medical.txt` | 充血, 皮疹, 冬虫夏草 | [Medical Lexicon](#2.7) |
| Food | `THUOCL_food.txt` | 土豆, 火锅, 意大利面 | [Food Lexicon](#2.8) |
| Law | `THUOCL_law.txt` | 版权, 有限责任公司 | [Law Lexicon](#2.9) |
| Automotive | `THUOCL_car.txt` | 轿车, 车展, 前挡风玻璃 | [Automotive Lexicon](#2.10) |
| Animals | `THUOCL_animal.txt` | 信鸽, 梅花鹿, 斑尾林鸽 | [Animals Lexicon](#2.11) |

Sources: [README.md:35-132]()

---

## Rationale for Domain Selection

The eleven domains were selected to cover vocabulary clusters that are most commonly underserved by general-purpose Chinese word segmenters. Several considerations drove the choices:

- **High term density in specific corpora.** IT jargon is dense in CSDN blogs; medical terminology appears heavily in news but with distinct vocabulary not covered by general lexicons.
- **Proper noun coverage.** Place names (`THUOCL_diming.txt`, 44,805 entries — the largest file) and historical figures (`THUOCL_lishimingren.txt`) are categories where standard segmenters frequently err.
- **Classical and literary language.** Idioms (`THUOCL_chengyu.txt`) and poetry phrases (`THUOCL_poem.txt`) use multi-character fixed expressions that behave differently from standard compound words.
- **Ongoing expansion.** The README explicitly states the collection is open to new categories. See [Contributing and License](#4) for details.

Sources: [README.md:11-21](), [README.md:134-137]()

---

