<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · page 2 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page describes the contribution process for the [packing-box/awesome-executable-packing](https://github.com/packing-box/awesome-executable-packing) repository. It covers the rules for formatting entries, writing commit messages, placing entries in the correct location, and responding to maintainer review. For information about what content is already in the list, see the Overview page. For license terms that apply to submitted content, see the License page.

---

## Code of Conduct

All contributors must abide by the project's Contributor Covenant Code of Conduct, defined in [CODE-OF-CONDUCT.md:1-76]().

Key expectations include:

| Expected Behavior | Unacceptable Behavior |
|---|---|
| Using welcoming and inclusive language [CODE-OF-CONDUCT.md:17]() | Harassment or personal attacks [CODE-OF-CONDUCT.md:27-28]() |
| Being respectful of differing viewpoints [CODE-OF-CONDUCT.md:18]() | Sexualized language or imagery [CODE-OF-CONDUCT.md:25-26]() |
| Gracefully accepting constructive criticism [CODE-OF-CONDUCT.md:19]() | Publishing others' private information [CODE-OF-CONDUCT.md:29-30]() |
| Focusing on what is best for the community [CODE-OF-CONDUCT.md:20]() | Trolling or derogatory comments [CODE-OF-CONDUCT.md:27]() |

Violations may be reported to the project team at `alexandre.dhondt@gmail.com` [CODE-OF-CONDUCT.md:57-58](). All reports are kept confidential and will result in an appropriate response [CODE-OF-CONDUCT.md:60-61]().

Sources: [CODE-OF-CONDUCT.md:1-76]()

---

## Contribution Workflow

**Contribution Lifecycle (mapped to `CONTRIBUTING.md` rules)**

```mermaid
flowchart TD
    A["Contributor identifies\na resource to add"] --> B["Check README.md for duplicates\n(rule: no duplication)"]
    B --> C{"Already listed?"}
    C -- "Yes" --> D["Discard — do not open PR"]
    C -- "No" --> E["Determine correct section:\nLiterature / Datasets / Packers / Tools"]
    E --> F["Format the entry:\n[Item Name](homepage link)\ndescription on next line"]
    F --> G["Insert alphabetically\nwithin the section"]
    G --> H["Write commit message:\nAdd [section]: [slugified-name]"]
    H --> I["Open Pull Request"]
    I --> J{"Maintainer review"}
    J -- "Changes requested" --> K["Edit existing PR\n(do not open a new one)"]
    K --> J
    J -- "Approved" --> L["Merged into README.md\nunder CC0 1.0 license"]
```

Sources: [CONTRIBUTING.md:7-27]()

---

## Pull Request Rules

The following rules apply to every pull request. They are defined in [CONTRIBUTING.md:7-21]().

| Rule | Detail |
|---|---|
| One commit per suggestion | Preferred; keeps history clean [CONTRIBUTING.md:9]() |
| Multiple commits allowed per PR | A single PR may bundle multiple suggestions [CONTRIBUTING.md:16]() |
| No duplicates | Do not add a tool or resource already listed; put them where they make the most sense [CONTRIBUTING.md:19]() |
| Alphabetical ordering | Each section is alphabetically sorted; new entries must maintain that order [CONTRIBUTING.md:17]() |
| License agreement | Submitting a PR means you agree to release your contribution under the project LICENSE [CONTRIBUTING.md:20]() |

---

## Entry Format

**Entry Format Structure (from `CONTRIBUTING.md`)**

```mermaid
flowchart LR
    subgraph "README.md entry structure"
        NAME["[Item Name](homepage link)"]
        NEWLINE["<newline>"]
        DESC["description text"]
        NAME --> NEWLINE
        NEWLINE --> DESC
    end
```

Each entry in `README.md` follows this exact structure:

```
[Item Name](homepage link)
description
```

- **Item Name**: The canonical name of the tool, packer, paper, or dataset.
- **Homepage link**: A direct URL to the item's primary page (project site, paper, repository).
- **Description**: A plain-text explanation of what the item is or does, on the line immediately following the link.

Sources: [CONTRIBUTING.md:18]()

---

## Commit Message Convention

**Commit Message Format (from `CONTRIBUTING.md`)**

```mermaid
flowchart LR
    MSG["Commit message"]
    MSG --> PREFIX["\"Add\""]
    PREFIX --> SECTION["[section]:\ne.g. bibliography, packer, tool"]
    SECTION --> SLUG["[slugified-name-or-description]\ne.g. generic-unpacking-techniques"]
```

The format is:

```
Add [section]: [slugified-name-or-description]
```

**Examples** (taken directly from [CONTRIBUTING.md:11-14]()):

| Section | Example Commit Message |
|---|---|
| Literature (bibliography) | `Add bibliography: generic-unpacking-techniques` |
| Packers | `Add packer: yoda-protector` |
| Tools | `Add tool: pypackerdetect` |

The `[section]` token should match the category in `README.md` where the entry is being added. The `[slugified-name-or-description]` is the item name converted to lowercase with hyphens replacing spaces and special characters.

Sources: [CONTRIBUTING.md:10-14]()

---

## Placement: Alphabetical Ordering

Every section in `README.md` maintains strict alphabetical ordering of its entries [CONTRIBUTING.md:17](). When adding a new entry:

1. Identify the correct top-level section (Literature, Datasets, Packers, Tools).
2. Identify the correct sub-section if applicable (e.g., "After 2010" vs. "Before 2000" for packers).
3. Locate the alphabetically correct position within that sub-section.
4. Insert the entry without disturbing the ordering of surrounding entries.

**Section placement reference**

```mermaid
flowchart TD
    README["README.md"]
    README --> LIT["Literature"]
    README --> DATA["Datasets"]
    README --> PACK["Packers"]
    README --> TOOLS["Tools"]

    LIT --> DOC["Documentation\n(alphabetical)"]
    LIT --> SCI["Scientific Research\n(alphabetical)"]

    PACK --> PA["After 2010\n(alphabetical)"]
    PACK --> PB["Between 2000 and 2010\n(alphabetical)"]
    PACK --> PC["Before 2000\n(alphabetical)"]

    TOOLS --> T_ALL["Single list\n(alphabetical)"]
    DATA --> D_ALL["Single list\n(alphabetical)"]
```

Sources: [CONTRIBUTING.md:17](), [CONTRIBUTING.md:19]()

---

## Updating an Open Pull Request

If a maintainer requests changes to an existing PR, **edit the existing PR rather than opening a new one** [CONTRIBUTING.md:27]().

Steps to update a PR:
1. Make the requested changes locally.
2. Update the existing PR branch (e.g., using `git commit --amend` and `git push --force`).
3. The maintainer will re-review the same PR after changes are pushed.

Sources: [CONTRIBUTING.md:25-27]()

---

## Summary Checklist

Before submitting a PR, verify all of the following:

- [ ] The entry does not already exist anywhere in `README.md` [CONTRIBUTING.md:19]()
- [ ] The entry follows the format: `[Item Name](homepage link)` + description on next line [CONTRIBUTING.md:18]()
- [ ] The entry is placed in the alphabetically correct position within the correct section [CONTRIBUTING.md:17]()
- [ ] Each commit message follows `Add [section]: [slugified-name]` [CONTRIBUTING.md:10]()
- [ ] You agree to release the submission under the project LICENSE [CONTRIBUTING.md:20]()
- [ ] You have read and agreed to the Code of Conduct in `CODE-OF-CONDUCT.md` [CONTRIBUTING.md:3]()

Sources: [CONTRIBUTING.md:1-29](), [CODE-OF-CONDUCT.md:1-76]()

---

