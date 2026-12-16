<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MEAnalyzer · page 7 License · fetched 2026-11-16 -->

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the license terms that govern the distribution and use of ME Analyzer. It covers copyright ownership, redistribution conditions, the patent license grant, and the warranty disclaimer. For information about the software components covered by this license, see the overview at [Overview](#1).

---

## Summary

ME Analyzer is distributed under a **BSD-style license with a patent grant**. The full terms are stated in [LICENSE:1-19]().

| Property | Value |
|---|---|
| Copyright holder | Plato Mavropoulos |
| Copyright years | 2019–2025 |
| License type | BSD-style (2-clause) with patent grant |
| Warranty | None — provided "AS IS" |

---

## Copyright Notice

[LICENSE:1]()

```
Copyright (c) 2019-2025 Plato Mavropoulos
```

The copyright covers all files in the repository, including `MEA.py`, `MEA.dat`, `Huffman.dat`, and `FileTable.dat`. See [Supporting Data Files](#4) for the roles those files play in the tool.

Sources: [LICENSE:1]()

---

## Redistribution Conditions

Two conditions must be met when redistributing this software.

**Condition 1 — Source form** [LICENSE:5]():
The copyright notice, the list of conditions, and the disclaimer must be retained in all source code redistributions.

**Condition 2 — Binary form** [LICENSE:7]():
The copyright notice, the list of conditions, and the disclaimer must be reproduced in the documentation and/or other materials that accompany binary redistributions.

**Redistribution Conditions Diagram:**

```mermaid
flowchart TD
    R["Redistribution"]
    R --> S["Source form"]
    R --> B["Binary form"]
    S --> SC["Retain copyright notice\nin source files"]
    S --> SL["Retain list of conditions\nin source files"]
    S --> SD["Retain disclaimer\nin source files"]
    B --> BD["Reproduce copyright notice\nin accompanying documentation"]
    B --> BL["Reproduce list of conditions\nin accompanying documentation"]
    B --> BDD["Reproduce disclaimer\nin accompanying documentation"]
```

Sources: [LICENSE:3-7]()

---

## Patent License Grant

[LICENSE:9-13]()

Each copyright holder and contributor grants a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** patent license to recipients of the software.

The grant covers the following activities:

| Permitted activity | Scope |
|---|---|
| Make | Full |
| Have made | Full |
| Use | Full |
| Offer to sell | Full |
| Sell | Full |
| Import | Full |
| Transfer | Full |

The patent license is **limited in scope**. It applies only to patent claims that are *necessarily infringed* by:

- **(a)** A contributor's own Contribution(s) alone, in source or binary form; **or**
- **(b)** The combination of a Contribution with the existing work to which it was added, where that combination causes a necessary infringement — but only if the infringement arises from the addition.

The patent license does **not** extend to other combinations that merely include a Contribution.

**Patent License Scope Diagram:**

```mermaid
flowchart TD
    PL["Patent license grant\n(perpetual, worldwide, royalty-free)"]
    PL --> A["(a) Contribution alone\nnecessarily infringes claim"]
    PL --> B["(b) Contribution + existing work\nnecessarily infringes claim\nand infringement caused by the addition"]
    A --> G["Grant applies"]
    B --> G
    PL --> X["Other combinations\nincluding the Contribution"]
    X --> NG["Grant does NOT apply"]
```

Sources: [LICENSE:9-13]()

---

## No Implicit Rights

[LICENSE:15]()

Except as stated explicitly above, **no rights or licenses** are granted by any copyright holder or contributor — whether expressly, by implication, by estoppel, or otherwise.

---

## Disclaimer of Warranties and Liability

[LICENSE:17-19]()

The software is provided **"AS IS"**. The following warranties and liabilities are explicitly disclaimed:

| Disclaimed item | Category |
|---|---|
| Warranty of merchantability | Implied warranty |
| Warranty of fitness for a particular purpose | Implied warranty |
| Liability for direct damages | Consequential |
| Liability for indirect damages | Consequential |
| Liability for incidental damages | Consequential |
| Liability for special damages | Consequential |
| Liability for exemplary damages | Consequential |
| Liability for loss of use, data, or profits | Consequential |
| Liability for business interruption | Consequential |

This disclaimer applies regardless of the theory of liability — contract, strict liability, or tort (including negligence) — and applies even if the copyright holders have been advised of the possibility of such damages.

Sources: [LICENSE:17-19]()

---

## Coverage of Repository Files

The following diagram maps the license file to the repository components it governs.

**Repository Components Governed by LICENSE:**

```mermaid
graph TD
    LICENSE["LICENSE\n(BSD-style + patent grant)"]
    LICENSE --> MEApy["MEA.py\nMain analysis script"]
    LICENSE --> MEAdat["MEA.dat\nFirmware identity database"]
    LICENSE --> Huffman["Huffman.dat\nDecompression tables"]
    LICENSE --> FileTable["FileTable.dat\nCSE file structure data"]
    LICENSE --> Changelog["Changelog.txt\nVersion history"]
    LICENSE --> README["README.md\nUsage documentation"]
```

Sources: [LICENSE:1-19]()