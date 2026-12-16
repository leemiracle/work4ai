<!-- source: DeepWiki mcp.deepwiki.com · repo ZhiqingXiao/rl-book · page 5 Errata · fetched 2026-11-13 -->

# Errata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.html](en2024/code/Acrobot-v1_EligibilityTraceAC_torch.html)
- [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb](en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb)
- [en2024/errata.md](en2024/errata.md)
- [zh2019/errata/201908.html](zh2019/errata/201908.html)
- [zh2019/errata/201911.html](zh2019/errata/201911.html)
- [zh2019/errata/201912.html](zh2019/errata/201912.html)
- [zh2019/errata/202009.html](zh2019/errata/202009.html)
- [zh2019/errata/202011.html](zh2019/errata/202011.html)
- [zh2019/errata/202101.html](zh2019/errata/202101.html)
- [zh2019/errata/202110.html](zh2019/errata/202110.html)
- [zh2023/errata.md](zh2023/errata.md)

</details>



This page documents the errata system for all book editions in the `ZhiqingXiao/rl-book` repository. It covers how correction records are organized per edition, the file formats used, how locations within the book are referenced, and a summary of the categories of errors corrected. For information about the book editions themselves (zh2019, en2022, en2023, zh2023, en2024), see [Book Editions](#1.1). For reference materials bundled alongside each edition, see [Reference Materials](#4).

---

## Errata File Organization

The repository uses different organizational strategies for errata depending on the edition. The Chinese 2019 edition (`zh2019`) uses one HTML file per printing. The Chinese 2023 and English 2024 editions use a single Markdown file each, scoped to specific printings as they accumulate corrections.

**Errata file locations by edition:**

| Edition | File(s) | Format | Scope |
|---|---|---|---|
| zh2019 | `zh2019/errata/YYYYMM.html` | HTML | One file per printing |
| zh2023 | `zh2023/errata.md` | Markdown | Cumulative, first printing (2023-07) |
| en2024 | `en2024/errata.md` | Markdown | Cumulative |

### zh2019: Per-Printing HTML Files

The `zh2019/errata/` directory contains one HTML file per printing, named by the printing date in `YYYYMM` format:

| File | Printing |
|---|---|
| `zh2019/errata/201908.html` | August 2019 |
| `zh2019/errata/201911.html` | November 2019 |
| `zh2019/errata/202009.html` | September 2020 |
| `zh2019/errata/202011.html` | November 2020 |
| `zh2019/errata/202101.html` | January 2021 |
| `zh2019/errata/202110.html` | October 2021 |

Each file is a standalone rendered HTML document (exported from a Typora Markdown editor). Readers identify their printing from the book's copyright page and look up the corresponding file.

Sources: [zh2019/errata/201908.html:1-10](), [zh2019/errata/201911.html:1-10](), [zh2019/errata/202009.html:1-10](), [zh2019/errata/202101.html:1-10](), [zh2019/errata/202110.html:1-10]()

### zh2023: Single Markdown File

`zh2023/errata.md` is scoped to the first printing (July 2023, first edition). The file header explicitly states this and provides the line-counting rule used throughout:

> 行数计算方法：行数从1开始数起，正文和通栏数学表达式均算，图表、算法不算。

In English: line numbers start at 1 and count body text and full-width block math expressions. Figures, tables, and algorithm pseudocode blocks are **not** counted.

Sources: [zh2023/errata.md:1-6]()

### en2024: Single Markdown File

`en2024/errata.md` is titled "Corrigendum" and uses section/page/line references as headings. It follows a consistent two-part format per entry: the erroneous text followed by the corrected replacement, separated by a `#### $\Downarrow$` marker.

Sources: [en2024/errata.md:1-10]()

---

## Entry Format

**Diagram: en2024/errata.md entry structure**

```mermaid
graph TD
    H2["## Location Header\n(Section / Page / Block)"]
    ERR["Erroneous text or code block"]
    SEP["#### ⇓"]
    FIX["Corrected text or code block"]
    H2 --> ERR --> SEP --> FIX
```

Sources: [en2024/errata.md:4-11]()

For `zh2023/errata.md`, the separator is `#### 改为` ("Change to").

**Example location headers from `en2024/errata.md`:**

```
## Section 1.6.3, Page 17, Code 1.2, Line 1 and Line 23
## Section 2.2.3, Page 43, Example 2.9, First block math
## Page 151, Code 5.5, Line 32
## Page 267, Code 8.6
```

Location references follow the pattern: `Section X.Y.Z` → `Page N` → specific location (named block, line number, paragraph, bullet point, or block math ordinal).

Sources: [en2024/errata.md:4-212]()

---

## Categories of Corrections

Errors fall into three categories: mathematical formula errors, code snippet errors, and textual errors.

**Diagram: Errata corrections mapped to source locations**

```mermaid
graph LR
    subgraph "en2024/errata.md"
        E1["Section 1.6.3 p.17\nCode 1.2 Line 1,23\nCloseFormAgent → ClosedFormAgent"]
        E2["Page 151 Code 5.5 Line 32\nv=reward+gamma*q.max()\n→ v=q[next_state].max()"]
        E3["Page 267 Code 8.6\noutput_size=self.action_n\n→ output_size=1"]
        E4["Page 268 Code 8.6\ntorch.as_tensor(state,...)\n→ torch.as_tensor(next_state,...)"]
        E5["Section 2.3 p.50\nimport concept\n→ important concept"]
        E6["Section 2.3.1 p.51\nsum from tau=1\n→ sum from tau=0"]
    end

    CAT_CODE["Code Errors"]
    CAT_MATH["Formula Errors"]
    CAT_TEXT["Textual Errors"]

    E1 --> CAT_CODE
    E2 --> CAT_CODE
    E3 --> CAT_CODE
    E4 --> CAT_CODE
    E5 --> CAT_TEXT
    E6 --> CAT_MATH
```

Sources: [en2024/errata.md:4-212]()

### Mathematical Formula Errors

These are the most numerous category. Common sub-types:

| Sub-type | Example (en2024) |
|---|---|
| Wrong summation index | $\sum_{\tau=1}$ → $\sum_{\tau=0}$ (Section 2.3.1, p.51) |
| Wrong variable | $\mathsfit{a}^{(0)}$ → $\mathsfit{s}^{(0)}$ (p.183) |
| Swapped labels | $q^{(0)}$ ↔ $q^{(1)}$ swap (p.154) |
| Wrong coefficient | $\frac{6}{11}$ → $-10$ (p.67) |
| Wrong matrix column | matrix had 5 columns, corrected to 6 (p.184) |
| Operator error | $\gamma$ factor dropped (p.186) |
| Wrong inequality | $\leq$ → $>$ (zh2023 p.363) |

Sources: [en2024/errata.md:35-178](), [zh2023/errata.md:15-100]()

### Code Snippet Errors

These affect executable code in the book's code listings. All code-level errors in `en2024/errata.md` that were confirmed in the repository appear in the `zh2023/errata.md` as well (same bugs, different page numbers). Identified errors:

**Diagram: Code errors in errata mapped to agent class and method**

```mermaid
graph TD
    subgraph "EligibilityTraceAC (Code 8.6)"
        CE1["critic_net output_size\nen2024 p.267 / zh2023 p.224\noutput_size=self.action_n\n→ output_size=1"]
        CE2["next_state_tensor\nen2024 p.268 / zh2023 p.225\ntorch.as_tensor(state,...)\n→ torch.as_tensor(next_state,...)"]
    end

    subgraph "QLearning (Code 5.5)"
        CE3["v assignment\nen2024 p.151\nv = reward + gamma * q[next_state].max()\n→ v = self.q[next_state].max()"]
    end

    subgraph "Code 1.2"
        CE4["Class name typo\nen2024 p.17\nCloseFormAgent → ClosedFormAgent"]
    end
```

Sources: [en2024/errata.md:129-210](), [zh2023/errata.md:351-378]()

**Specific code corrections in `en2024/errata.md`:**

1. **`CloseFormAgent` → `ClosedFormAgent`** — class name typo in Code 1.2, Line 1 and Line 23 [en2024/errata.md:4-11]()

2. **Q-Learning target computation** — Code 5.5, Line 32: the `v` target erroneously included `reward` and `terminated` terms that should not be there in this specific line [en2024/errata.md:129-136]()

3. **Critic network output size** — Code 8.6 (EligibilityTraceAC, PyTorch): `output_size=self.action_n` corrected to `output_size=1` because the critic outputs a scalar state value, not per-action values [en2024/errata.md:181-195]()

4. **Wrong variable in `next_state_tensor`** — Code 8.6 (EligibilityTraceAC, PyTorch): `torch.as_tensor(state, ...)` corrected to `torch.as_tensor(next_state, ...)` [en2024/errata.md:197-210]()

The critic output size bug and next_state variable bug also appear in `zh2023/errata.md` at pages 224–225 [zh2023/errata.md:351-378]().

### Textual Errors

Relatively rare in both editions. Example from `en2024/errata.md`:

- Section 2.3, Page 50: "import concept" → "important concept" [en2024/errata.md:27-33]()

The `zh2023/errata.md` contains additional text-level corrections such as terminology consistency ("累计概率" → "累积概率", i.e., "cumulative probability" spelling variant) and factual word changes in algorithm step descriptions [zh2023/errata.md:661-668]().

---

## Correspondence Between Editions

The `zh2023` and `en2024` editions share a common origin and thus many of the same corrections appear in both files — at different page numbers. The code-level corrections are identical.

**Diagram: Cross-edition errata correspondence**

```mermaid
graph LR
    subgraph "zh2023/errata.md"
        ZH_C1["p.224 Code 8-6\ncritic output_size=1"]
        ZH_C2["p.225 Code 8-6\nnext_state_tensor fix"]
    end
    subgraph "en2024/errata.md"
        EN_C1["p.267 Code 8.6\ncritic output_size=1"]
        EN_C2["p.268 Code 8.6\nnext_state_tensor fix"]
    end

    ZH_C1 -. "same bug" .-> EN_C1
    ZH_C2 -. "same bug" .-> EN_C2
```

Sources: [zh2023/errata.md:351-378](), [en2024/errata.md:181-210]()

---

## Summary: Errata by Edition

| Edition | File(s) | Format | Line ref. convention | Number of entries (approx.) |
|---|---|---|---|---|
| zh2019 | `zh2019/errata/YYYYMM.html` (6 files) | HTML per printing | Not standardized | Varies per printing |
| zh2023 | `zh2023/errata.md` | Markdown | Body lines + full-width math; no figures/tables/algos | ~80+ |
| en2024 | `en2024/errata.md` | Markdown | Section/page/block/line | ~20 |

The zh2019 HTML files are generated exports and are not designed for programmatic parsing. The zh2023 and en2024 Markdown files follow a consistent heading-per-entry structure suitable for sequential reading.

Sources: [zh2019/errata/201908.html:1-5](), [zh2023/errata.md:1-6](), [en2024/errata.md:1-4](), [README.md:89-90]()