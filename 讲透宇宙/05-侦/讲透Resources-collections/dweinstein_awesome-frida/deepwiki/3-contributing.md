<!-- source: DeepWiki mcp.deepwiki.com · repo dweinstein/awesome-frida · page 3 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page covers the process for submitting additions and improvements to the `awesome-frida` repository. It explains the pull request workflow, formatting rules, placement conventions, and deprecation criteria sourced from [CONTRIBUTING.md]() and the `Contributions` section of [README.md](). For information about the content structure of the list itself, see the [Resource Catalog](#2). For license terms governing contributions, see [License](#4).

---

## Overview

The `awesome-frida` list is maintained via GitHub pull requests. Contributions are reviewed against a defined set of formatting and quality guidelines before merging. The primary file being edited in any contribution is `README.md`.

**Contribution Diagram: Files and Workflow**

```mermaid
flowchart TD
    CONTRIB["Contributor"]
    GH["GitHub Account\n(required)"]
    PR["Pull Request\nagainst README.md"]
    REVIEW["Maintainer Review"]
    MERGE["Merged into README.md"]
    AMEND["Amend / Update PR"]

    CONTRIB --> GH
    GH --> PR
    PR --> REVIEW
    REVIEW -->|"approved"| MERGE
    REVIEW -->|"changes requested"| AMEND
    AMEND --> REVIEW
```

Sources: [CONTRIBUTING.md:36-51]()

---

## Submitting a Pull Request

The step-by-step process for adding an entry, as described in `CONTRIBUTING.md`:

| Step | Action |
|------|--------|
| 1 | Go to the repository on GitHub |
| 2 | Open `README.md` |
| 3 | Click the edit (pencil) icon to open the in-browser editor |
| 4 | Make your changes following the formatting guidelines below |
| 5 | Click **"Propose file change"** with a clear description of the reason |
| 6 | Submit the pull request |

Alternatively, contact the maintainer directly at `@insitusec` on Twitter.

> **One pull request per suggestion.** Do not bundle multiple unrelated additions into a single PR.

Sources: [CONTRIBUTING.md:36-46](), [README.md:153]()

---

## Formatting Requirements

All entries added to `README.md` must conform to the following rules defined in `CONTRIBUTING.md`:

| Requirement | Detail |
|-------------|--------|
| **Link format** | `[List Name](link)` — name in Title Case, followed by ` - ` and a short description |
| **Title casing** | Use [AP-style title casing](http://titlecapitalization.com) |
| **Placement** | Append to the bottom of the relevant existing category section |
| **Description** | Must be succinct and accurate |
| **No duplicates** | Search existing entries before submitting |
| **Spelling/grammar** | Proofread before submitting |
| **Trailing whitespace** | Editor must strip trailing whitespace |
| **Commit message** | Must include a link to the repository being added |
| **PR title** | Must be descriptive |

**Example of a correctly formatted entry** (as used throughout `README.md`):

```
* [frida-push](https://github.com/AndroidTamer/frida-push) - Automatically `adb push` the correct frida-server matching your current frida installation.
```

Sources: [CONTRIBUTING.md:14-27](), [README.md:42]()

---

## Placement Rules

New entries go at the **bottom of the relevant category** in `README.md`. The category anchors defined in `README.md` are:

```mermaid
graph LR
    README["README.md"]

    README --> A1["&lt;a name=libraries /&gt;\n## Libraries"]
    README --> A2["&lt;a name=projects /&gt;\n## Projects"]
    README --> A3["&lt;a name=talks-and-papers /&gt;\n## Talks &amp; Papers"]
    README --> A4["&lt;a name=frida-powered-by /&gt;\n## Powered by Frida"]
    README --> A5["&lt;a name=videos /&gt;\n## Videos"]
    README --> A6["&lt;a name=blogs /&gt;\n## Blog posts"]
    README --> A7["&lt;a name=community /&gt;\n## Community"]
    README --> A8["&lt;a name=contributions /&gt;\n## Contributions"]
```

New categories are acceptable if the existing taxonomy does not fit. If proposing a new category, include it in the PR description with a justification.

Sources: [README.md:16-24](), [README.md:26-161](), [CONTRIBUTING.md:22]()

---

## Deprecation Criteria

The `Contributions` section of `README.md` defines when an existing entry should be flagged for deprecation or removal:

| Criterion | Description |
|-----------|-------------|
| **Explicit abandonment** | Repository owner has stated the project is no longer maintained |
| **Inactivity** | No commits for 2–3 years |

Deprecated entries in the current list are struck through using `~~` Markdown syntax rather than removed outright. For example:

```
* ~~[Lobotomy](https://github.com/LifeForm-Labs/lobotomy)~~[Lobotomy Fork](...) - Android Reverse Engineering Framework
```

Sources: [README.md:155-160](), [README.md:91](), [README.md:119]()

---

## Updating a Pull Request

If a maintainer requests changes to a submitted PR (e.g., for formatting or guideline violations), the contributor must amend the existing PR rather than open a new one. The `CONTRIBUTING.md` links to an external guide on amending commits for this purpose.

**Common reasons a PR may be sent back:**

- Spelling or grammar errors
- Incorrect link format (missing ` - ` separator, wrong casing)
- Entry placed in the wrong category
- Entry is a duplicate of an existing listing
- Commit message does not contain a link to the added repository

Sources: [CONTRIBUTING.md:47-51]()

---

## Contributor Code of Conduct

Participation in this project requires agreement to the Contributor Code of Conduct. The `CONTRIBUTING.md` file references a `code-of-conduct.md` file at the root of the repository.

> "Please note that this project is released with a Contributor Code of Conduct. By participating in this project you agree to abide by its terms."

Sources: [CONTRIBUTING.md:1-3]()

---

## Contribution Flow Summary

```mermaid
flowchart TD
    START["Have a resource to add?"]
    SEARCH["Search README.md\nfor duplicates"]
    DUPLICATE{"Duplicate\nfound?"}
    STOP["Do not submit"]
    FORMAT["Format entry:\n[Name](link) - description\nTitle Case, AP style"]
    CATEGORY{"Existing\ncategory fits?"}
    NEWCAT["Propose new category\nin PR description"]
    PLACE["Append to bottom\nof category in README.md"]
    COMMIT["Write commit message\nincluding repo link"]
    PR["Open Pull Request\nwith descriptive title"]
    REVIEW["Maintainer reviews\nagainst CONTRIBUTING.md"]
    OK{"Approved?"}
    AMEND["Amend PR\nper feedback"]
    MERGE["Merged into README.md"]

    START --> SEARCH
    SEARCH --> DUPLICATE
    DUPLICATE -->|"yes"| STOP
    DUPLICATE -->|"no"| FORMAT
    FORMAT --> CATEGORY
    CATEGORY -->|"yes"| PLACE
    CATEGORY -->|"no"| NEWCAT
    NEWCAT --> PLACE
    PLACE --> COMMIT
    COMMIT --> PR
    PR --> REVIEW
    REVIEW --> OK
    OK -->|"yes"| MERGE
    OK -->|"no"| AMEND
    AMEND --> PR
```

Sources: [CONTRIBUTING.md:14-51](), [README.md:150-160]()

---

