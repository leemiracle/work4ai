<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/THUOCL · page 4 Contributing and License · fetched 2026-11-19 -->

# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page covers how external contributors can participate in THUOCL, the terms under which the lexicon data is released, and the citation requirements for academic use. For a description of the lexicon contents and file formats, see [Overview](#1). For domain-specific lexicon details, see [Lexicon Domains](#2).

---

## License

THUOCL is released under the **MIT License**. The full license text is in [LICENSE:1-21]().

| Field | Value |
|---|---|
| License type | MIT |
| Copyright holder | THUNLP |
| Copyright year | 2018 |
| Permitted uses | Research and commercial use, freely |
| Conditions | Copyright and permission notice must be included in all copies or substantial portions |
| Warranty | None (provided "AS IS") |

The MIT License grants any person or organization the right to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the data, subject to retaining the copyright notice in [LICENSE:3]().

**MIT License Permissions and Conditions**

```mermaid
flowchart LR
    LIC["LICENSE\n(MIT, 2018 THUNLP)"]

    subgraph "Granted"
        P1["Use"]
        P2["Copy"]
        P3["Modify"]
        P4["Distribute"]
        P5["Sublicense"]
        P6["Sell"]
    end

    subgraph "Conditions"
        C1["Retain copyright notice\nin all copies"]
        C2["Include permission notice\nin all copies"]
    end

    subgraph "Exclusions"
        E1["No warranty\n(AS IS)"]
        E2["No liability\nfor damages"]
    end

    LIC --> P1 & P2 & P3 & P4 & P5 & P6
    LIC --> C1 & C2
    LIC --> E1 & E2
```

Sources: [LICENSE:1-21]()

---

## Academic Citation

If THUOCL is used in published research or reported scientific results, the README requires an explicit acknowledgment [README.md:138-146]().

**Required acknowledgment statement:** "使用了清华大学开放中文词库" (Used Tsinghua University Open Chinese Lexicon)

**Citation formats:**

> **Chinese:**
> 韩世依, 张钰晖, 马云山, 涂存超, 郭志芃, 刘知远, 孙茂松. THUOCL：清华大学开放中文词库. 2016.

> **English:**
> Shiyi Han, Yuhui Zhang, Yunshan Ma, Cunchao Tu, Zhipeng Guo, Zhiyuan Liu, Maosong Sun. THUOCL: Tsinghua Open Chinese Lexicon. 2016.

Sources: [README.md:138-146]()

---

## Contributing

### Contact

Contributions are welcomed via email:

| Purpose | Contact |
|---|---|
| Joining the open lexicon collaborative effort | thunlp@gmail.com |
| Feedback, suggestions, and bug reports | thunlp@gmail.com |

This is stated directly in [README.md:19]() and [README.md:137]().

### Scope of Contributions

THUOCL operates on an **open update cycle**: existing lexicons are revised over time and new domain categories are added. As described in [README.md:19](), the project explicitly welcomes domain specialists to collaborate.

There are two categories of contribution in scope:

| Contribution type | Description |
|---|---|
| Updating existing lexicons | Adding, removing, or correcting entries in any file under `data/` |
| New domain categories | Proposing and building entirely new `THUOCL_*.txt` files for domains not yet covered |

For the production pipeline that new or updated entries must go through (candidate collection, DF computation, manual screening), see [Lexicon Production Pipeline](#1.3).

**Contributing Path: Contact to Published File**

```mermaid
flowchart TD
    EMAIL["thunlp@gmail.com\n(contact point)"]
    COORD["Coordination with\nTHUNLP team"]

    subgraph "Contribution types"
        U["Update existing\ndata/THUOCL_*.txt"]
        N["New domain file\ndata/THUOCL_[domain].txt"]
    end

    subgraph "Pipeline (README.md lines 13-21)"
        CAND["Candidate word collection\n(social tags, hot words,\ninput method lexicons)"]
        DF["DF value computation\nagainst matched corpus"]
        SCREEN["Multi-round manual screening"]
        PUB["Publish to data/"]
    end

    EMAIL --> COORD
    COORD --> U & N
    U & N --> CAND --> DF --> SCREEN --> PUB
```

Sources: [README.md:19](), [README.md:137]()

---

## Authors

The initial authors and supervisors are listed in [README.md:150-152]().

**Contributors**

```mermaid
graph TD
    subgraph "Contributors"
        HAN["Shiyi Han\n韩世依\nBeihang University"]
        ZHA["Yuhui Zhang\n张钰晖\nTsinghua University"]
        MA["Yunshan Ma\n马云山"]
        TU["Cunchao Tu\n涂存超\nTsinghua University PhD"]
        GUO["Zhipeng Guo\n郭志芃\nTsinghua University"]
    end

    subgraph "Supervisors"
        LIU["Zhiyuan Liu\n刘知远\nAssistant Professor, Tsinghua"]
        SUN["Maosong Sun\n孙茂松\nProfessor, Tsinghua"]
    end

    subgraph "Lab"
        THUNLP["THUNLP\nNLP and Social Humanities\nComputing Lab, Tsinghua"]
    end

    HAN & ZHA & MA & TU & GUO --> THUNLP
    LIU & SUN --> THUNLP
```

Individual lexicon files in `data/` also carry per-file contributor credits recorded in [README.md:41-131](), listing the specific people responsible for each domain.

Sources: [README.md:148-152]()

---

## Repository File Reference

| File | Role |
|---|---|
| `LICENSE` | Full MIT license text |
| `README.md` | Citation requirements, contributor list, contact info |
| `data/THUOCL_*.txt` | The lexicon data files themselves (the licensed content) |

Sources: [LICENSE:1-21](), [README.md:1-152]()