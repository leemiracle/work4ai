<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/awesome-diffusion-model-in-rl · page 6 License · fetched 2026-12-07 -->

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms that govern the `awesome-diffusion-model-in-rl` repository. It covers what users are permitted to do with the repository's contents, what conditions they must satisfy, and what warranties are disclaimed. For information about contributing content to the repository, see [Contributing](#5).

---

## License Type

The repository is released under the **Apache License, Version 2.0** (January 2004). The full license text is located in [LICENSE:1-202]().

---

## Scope of the License

The license applies to the entirety of the repository's "Work" as defined in [LICENSE:37-38](): any content — whether in source or object form — made available under the license and indicated by a copyright notice. For this repository, this includes:

- `README.md` — the curated paper list and overview
- `CONTRIBUTING.md` — the contribution guide
- `diffuser.png` and `diffusion.png` — illustration assets
- `LICENSE` itself

It does **not** grant rights to the individual papers, codebases, or third-party works that are *linked* from the repository. Those are governed by their own respective licenses.

---

## Key Definitions

The Apache 2.0 license defines several terms that determine how its conditions apply. The definitions come from [LICENSE:7-64]().

| Term | Definition |
|---|---|
| **License** | The terms and conditions in this document (Sections 1–9) |
| **Licensor** | The copyright owner granting the license (OpenDILab) |
| **You / Your** | Any individual or legal entity exercising the permissions granted |
| **Work** | The repository contents covered by the license |
| **Derivative Works** | Works based on or derived from the Work that involve editorial modification |
| **Contribution** | Any authorship intentionally submitted for inclusion in the Work |
| **Contributor** | The Licensor plus any individual whose Contribution was incorporated |

---

## Permissions

**What you are allowed to do**, per [LICENSE:66-87]():

```
✔  Reproduce the Work
✔  Prepare Derivative Works
✔  Publicly display and perform
✔  Sublicense
✔  Distribute in Source or Object form
✔  Use any patent claims licensable by Contributors that are necessarily
   infringed by their Contributions
```

These rights are granted **perpetually, worldwide, royalty-free, and irrevocably**.

---

## Conditions

When redistributing the Work or Derivative Works, you must satisfy all of the following conditions, defined in [LICENSE:89-128]():

| Condition | Requirement |
|---|---|
| License copy | Provide a copy of the Apache 2.0 license to all recipients |
| Change notices | Modified files must carry prominent notices stating they were changed |
| Retain notices | All copyright, patent, trademark, and attribution notices must be retained |
| NOTICE file | If a `NOTICE` file exists in the Work, it must be included in any Derivative Works |

You may add your own copyright statement and may provide additional or different license terms for your own modifications, as long as overall use complies with the Apache 2.0 conditions.

---

## Restrictions

The following are **not** granted by the license:

| Restriction | Detail |
|---|---|
| **Trademark use** | The license does not grant permission to use the Licensor's trade names, trademarks, or service marks, except for ordinary descriptive attribution ([LICENSE:138-141]()) |
| **Patent litigation** | If you initiate patent litigation alleging the Work infringes a patent, all patent licenses granted to you under this license terminate immediately ([LICENSE:82-87]()) |

---

## Contribution Submissions

Per [LICENSE:130-136](), any Contribution intentionally submitted for inclusion in the Work is automatically under the same Apache 2.0 terms, unless the contributor explicitly states otherwise in writing. This applies to all pull requests submitted through the workflow described in [Contributing](#5).

---

## Warranty and Liability Disclaimers

**Disclaimer of Warranty** ([LICENSE:143-151]()):

> The Work is provided on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied, including without limitation any warranties of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A PARTICULAR PURPOSE.

**Limitation of Liability** ([LICENSE:153-163]()):

> No Contributor shall be liable for any direct, indirect, special, incidental, or consequential damages arising from use of the Work, even if advised of the possibility of such damages.

---

## Summary Diagram

**Apache 2.0 Permission and Condition Structure**

```mermaid
flowchart TD
    L["LICENSE\nApache 2.0"]

    L --> PERMS["Permissions\n(Sections 2-3)"]
    L --> CONDS["Conditions\n(Section 4)"]
    L --> RESTRICT["Restrictions\n(Sections 3, 6)"]
    L --> DISCLAIM["Disclaimers\n(Sections 7-8)"]

    PERMS --> P1["Reproduce"]
    PERMS --> P2["Distribute"]
    PERMS --> P3["Sublicense"]
    PERMS --> P4["Make Derivative Works"]
    PERMS --> P5["Use patent claims\nfrom Contributors"]

    CONDS --> C1["Include copy of LICENSE"]
    CONDS --> C2["Mark modified files"]
    CONDS --> C3["Retain all attribution notices"]
    CONDS --> C4["Carry NOTICE file contents"]

    RESTRICT --> R1["No trademark use"]
    RESTRICT --> R2["Patent license terminates\nif You initiate litigation"]

    DISCLAIM --> D1["No warranty of any kind"]
    DISCLAIM --> D2["No liability for damages"]
```

Sources: [LICENSE:1-202]()

---

## License File Location

```
awesome-diffusion-model-in-rl/
└── LICENSE          ← Apache License 2.0 full text
```

**File map diagram**

```mermaid
graph TD
    REPO["awesome-diffusion-model-in-rl\n(repository root)"]
    REPO --> LF["LICENSE\n(Apache 2.0 full text,\nlines 1-202)"]
    LF --> SEC1["Section 1: Definitions\n(lines 7-64)"]
    LF --> SEC2["Section 2: Copyright Grant\n(lines 66-71)"]
    LF --> SEC3["Section 3: Patent Grant\n(lines 73-87)"]
    LF --> SEC4["Section 4: Redistribution\n(lines 89-128)"]
    LF --> SEC5["Section 5: Contributions\n(lines 130-136)"]
    LF --> SEC6["Section 6: Trademarks\n(lines 138-141)"]
    LF --> SEC7["Section 7: Warranty Disclaimer\n(lines 143-151)"]
    LF --> SEC8["Section 8: Liability Limit\n(lines 153-163)"]
    LF --> SEC9["Section 9: Additional Warranty\n(lines 165-174)"]
```

Sources: [LICENSE:1-202]()