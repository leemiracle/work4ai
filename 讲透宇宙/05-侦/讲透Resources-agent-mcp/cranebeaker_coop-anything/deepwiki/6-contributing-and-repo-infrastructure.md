<!-- source: DeepWiki mcp.deepwiki.com · repo cranebeaker/coop-anything · page 6 Contributing and Repo Infrastructure · fetched 2026-11-16 -->

# Contributing and Repo Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/coop-contribute/SKILL.md](.agents/skills/coop-contribute/SKILL.md)
- [.claude/skills/coop-contribute/SKILL.md](.claude/skills/coop-contribute/SKILL.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page outlines the repository infrastructure and procedures governing how contributions—from both human contributors and automated AI agents—are structured, submitted, validated, and reviewed within `coop-anything`. 

As a parent page, this document provides a high-level overview of the contribution lifecycle. Detailed guidelines, templates, and automated review processes are documented in its child pages:
- For branch conventions, draft PR procedures, and write-up templates, see [Contribution Workflow and Templates](#6.1).
- For automated CI checks, directory validation, and review skills, see [Triage of Incoming Contributions](#6.2).

---

## 6.1 Contribution Workflow and Templates

Contributions typically follow a strict sequence involving directory updates in `data/directory.yaml`, execution of `tools/build_directory.py`, and game documentation via templates like `templates/game.md` [CONTRIBUTING.md:1-25](). Whether initiated manually by humans or automatically by agents via `.agents/skills/coop-contribute/SKILL.md` [,.claude/skills/coop-contribute/SKILL.md:1-15](), all submissions must adhere to the formatting, safety, and scoping ground rules defined in the repository.

For comprehensive details on branch naming strategies (`game/<game-slug>`), issue templates for claiming games, the pull request template (`.github/PULL_REQUEST_TEMPLATE.md`), and game write-up requirements, see [Contribution Workflow and Templates](#6.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      A["Contributor Submission"]
      B["Game Write-up Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      C["data/directory.yaml"] --> D["tools/build_directory.py"]
      D --> E["DIRECTORY.md"]
      F["templates/game.md"] --> G["games/game-slug/README.md"]
      H[".github/PULL_REQUEST_TEMPLATE.md"] --> I["gh pr create --draft"]
    end

    A --> C
    A --> F
    B --> F
    E --> I
    G --> I

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Data flow mapping contribution artifacts from user intent to code entity paths.*

Sources: [CONTRIBUTING.md:1-25](), [.claude/skills/coop-contribute/SKILL.md:1-15](), [.agents/skills/coop-contribute/SKILL.md:1-15](), [.github/PULL_REQUEST_TEMPLATE.md:1-19]()

---

## 6.2 Triage of Incoming Contributions

Validating contributions requires a combination of automated static checks, directory schema enforcement, and agent-assisted triage. Pull requests are scrutinized against strict safety requirements—specifically ensuring no game assets, ROMs, or private user credentials are committed to the repository [CONTRIBUTING.md:16-22](). 

For full details on how incoming contributions are processed, validated via continuous integration checks, and reviewed using the triage skill configurations, see [Triage of Incoming Contributions](#6.2).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      J["Incoming Pull Request"]
      K["Automated Validation Check"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      J --> L[".github/PULL_REQUEST_TEMPLATE.md"]
      L --> M["tools/build_directory.py"]
      M --> N["data/directory.yaml"]
      N --> O["CodeRabbit Configuration"]
    end

    K --> M
    O --> P["Merge or Request Changes"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Review pipeline linking pull request validation steps to repository verification tools.*

Sources: [CONTRIBUTING.md:1-25](), [.github/PULL_REQUEST_TEMPLATE.md:1-19]()

---

