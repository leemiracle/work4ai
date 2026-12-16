<!-- source: DeepWiki mcp.deepwiki.com · repo georgezouq/awesome-ai-in-finance · page 8 Contributing to the Repository · fetched 2026-11-12 -->

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [contributing.md](contributing.md)

</details>



This page explains the technical process for contributing new resources to the awesome-ai-in-finance repository. The repository is a curated meta-system that organizes external AI/ML resources for financial applications rather than containing executable code.

## Purpose and Scope

The awesome-ai-in-finance repository maintains a curated list of 200+ external resources across 8 major categories: Agents, LLMs, Papers, Courses & Books, Strategies & Research, Data Sources, Research Tools, Trading Systems, TA Libraries, and Exchange APIs. Contributions expand this catalog with new relevant resources.

The contribution process involves editing [README.md:1-277]() (English resources) or [chinese.md]() (Chinese resources) through GitHub's web interface and submitting pull requests following the guidelines in [contributing.md:1-21]().

Sources: [README.md:1-6](), [README.md:8-29](), [contributing.md:1-6]()

## Contribution Workflow

Title: GitHub Web-Based Contribution Process
```mermaid
flowchart TB
    START["1. Create GitHub Account"] --> ACCESS["2. Navigate to Repository<br/>github.com/georgezouq/awesome-ai-in-finance"]
    ACCESS --> CHOOSE{Choose Target File}
    CHOOSE -->|English Resources| EDIT_EN["3. Click README.md<br/>Line 1-277"]
    CHOOSE -->|Chinese Resources| EDIT_CN["3. Click chinese.md"]
    EDIT_EN --> EDIT_BTN["4. Click Edit Icon<br/>Top-right of file viewer"]
    EDIT_CN --> EDIT_BTN
    EDIT_BTN --> MODIFY["5. Edit in Browser<br/>Add resource entry<br/>under appropriate section"]
    MODIFY --> PROPOSE["6. Write commit message<br/>Click 'Propose file change'"]
    PROPOSE --> PR["7. Submit Pull Request"]
    PR --> REVIEW["8. Maintainer Review"]
    REVIEW -->|Changes Requested| AMEND["9. Update PR<br/>See contributing.md:16-20"]
    AMEND --> REVIEW
    REVIEW -->|Approved| MERGE["10. Merged to Main Branch"]
```

Sources: [contributing.md:7-14](), [contributing.md:16-20]()

## README.md Category Structure

The main file [README.md:1-277]() contains a table of contents [README.md:8-29]() followed by resource sections. New contributions must be added under the appropriate category heading.

Title: README.md Section Hierarchy
```mermaid
graph TD
    TOC["Contents Section<br/>README.md:8-29"] --> CAT1["Agents<br/>README.md:31-35<br/>3 projects"]
    TOC --> CAT2["LLMs<br/>README.md:37-49<br/>10 resources"]
    TOC --> CAT3["Papers<br/>README.md:51-63<br/>20+ papers"]
    TOC --> CAT4["Courses & Books<br/>README.md:65-78<br/>10+ educational resources"]
    TOC --> CAT5["Strategies & Research<br/>README.md:80-158"]
    TOC --> CAT6["Data Sources<br/>README.md:160-176"]
    TOC --> CAT7["Research Tools<br/>README.md:178-187"]
    TOC --> CAT8["Trading System<br/>README.md:189-223"]
    TOC --> CAT9["TA Lib<br/>README.md:225-230"]
    TOC --> CAT10["Exchange API<br/>README.md:232-239"]
    
    CAT5 --> SUB1["Time Series Data<br/>README.md:82-101<br/>15+ projects"]
    CAT5 --> SUB2["Portfolio Management<br/>README.md:103-109<br/>10+ projects"]
    CAT5 --> SUB3["High Frequency Trading<br/>README.md:111-115<br/>5+ projects"]
    CAT5 --> SUB4["Event Drive<br/>README.md:117-120"]
    CAT5 --> SUB5["Crypto Currencies Strategies<br/>README.md:122-130"]
    CAT5 --> SUB6["Technical Analysis<br/>README.md:132-146"]
    CAT5 --> SUB7["Lottery & Gamble<br/>README.md:148-150"]
    CAT5 --> SUB8["Arbitrage<br/>README.md:152-158"]
```

Sources: [README.md:8-29](), [README.md:31-158]()

## Contribution Requirements

### Resource Quality Criteria

Contributors should ensure resources meet these standards before submission:

| Criterion | Description | Verification |
|-----------|-------------|--------------|
| Relevance | Must relate to AI/ML applications in financial markets, trading, or quantitative analysis | Aligns with repository purpose [README.md:3-4]() |
| Technical Merit | Should provide concrete implementation (code), academic research (papers), or educational value (courses) | Contains actionable content, not just descriptions |
| Documentation | Must have clear README, paper abstract, or course description explaining what it does | Can be understood without deep investigation |
| Accessibility | Must be publicly accessible via GitHub, academic publication, or open platform | Not behind paywall or private repositories |
| Uniqueness | Should not duplicate existing entries in the list | Search [README.md:1-277]() for similar resources |

Sources: [README.md:3-4](), [contributing.md:12]()

## Repository File Structure

The repository contains documentation files and configuration. Contributors primarily edit the main documentation files.

Title: Repository Files and Their Roles
```mermaid
graph TB
    ROOT["Repository Root<br/>awesome-ai-in-finance"] --> PRIMARY["Primary Files"]
    ROOT --> METADATA["Metadata Files"]
    
    PRIMARY --> README["README.md<br/>Lines: 277<br/>Importance: 123.38<br/>English resources catalog"]
    PRIMARY --> CHINESE["chinese.md<br/>Importance: 10.67<br/>Chinese resources catalog"]
    
    METADATA --> CONTRIB["contributing.md<br/>Lines: 21<br/>This contribution guide"]
    METADATA --> LICENSE["LICENSE<br/>CC0 1.0 Universal"]
    METADATA --> GITIGNORE[".gitignore<br/>IDE exclusions"]
    
    README --> SECTIONS["8 Major Categories<br/>200+ External Links"]
    CHINESE --> CN_SECTIONS["4 Major Categories<br/>15+ Resources"]
    
    CONTRIB --> RULES["Contribution Rules<br/>Line 3-14: Process<br/>Line 16-20: Updates"]
```

Sources: [README.md:1-277](), [contributing.md:1-21]()

## Detailed Submission Process

### Initial Submission

Follow these steps outlined in [contributing.md:3-14]():

1. **Create GitHub account** - Register at github.com/join if needed [contributing.md:7]()
2. **Navigate to repository** - Visit github.com/georgezouq/awesome-ai-in-finance [contributing.md:9]()
3. **Open target file** - Click on README.md or chinese.md [contributing.md:10]()
4. **Enter edit mode** - Click the pencil icon in the top-right corner [contributing.md:11]()
5. **Add your entry** - Follow the format guidelines (see Resource Entry Format below) [contributing.md:12]()
6. **Write commit message** - Explain what resource you're adding and why [contributing.md:13]()
7. **Propose changes** - Click "Propose file change" button [contributing.md:13]()
8. **Create pull request** - Submit the PR through GitHub interface [contributing.md:14]()

### Pull Request Updates

If maintainers request changes [contributing.md:16-18]():

1. Review the maintainer's feedback on your pull request
2. Follow the amendment guide: github.com/RichardLitt/knowledge/blob/master/github/amending-a-commit-guide.md [contributing.md:20]()
3. Make necessary corrections (typically spelling errors or guideline compliance issues [contributing.md:18]())
4. Push updates to the same branch - GitHub automatically updates the PR
5. Respond to maintainer comments confirming changes made

Sources: [contributing.md:3-20]()

## Resource Format

Title: Resource Entry Structure
```mermaid
graph LR
    A["Resource Entry"] --> B["Importance Marker"]
    A --> C["Resource Name"]
    A --> D["Link"]
    A --> E["Description"]

    B --> B1["🌟 High Impact"]
    B --> B2["🌟🌟 Very High Impact"]
    B --> B3["🌟🌟🌟 Critical"]

    subgraph "Example Format"
        F["- 🌟 [ResourceName](link) - Description"]
    end
```

Sources: [README.md:32-36](), [README.md:76-79]()

### Example Entries

```
- 🌟🌟 [MarS](link) - A Financial Market Simulation Engine
- [PIXIU](link) - An open-source financial LLM
```

Sources: [README.md:33-35]()

---

