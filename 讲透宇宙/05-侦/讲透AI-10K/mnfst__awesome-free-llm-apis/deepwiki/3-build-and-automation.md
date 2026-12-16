<!-- source: DeepWiki mcp.deepwiki.com · repo mnfst/awesome-free-llm-apis · page 3 Build and Automation · fetched 2026-11-19 -->

# Build and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/generate-readme.yml](.github/workflows/generate-readme.yml)
- [scripts/generate-readme.js](scripts/generate-readme.js)

</details>



The build and automation subsystem maintains synchronization between the canonical data source (`data.json`) and the rendered public catalog (`README.md`). By decoupling data entry from markdown presentation, the repository guarantees that manual updates to metadata are deterministically formatted and automatically committed without human formatting errors. 

For full details on the generation pipeline, see [generate-readme.js Generator](#3.1). For details on the continuous integration pipeline, see [GitHub Actions Workflow](#3.2).

```mermaid
graph TD
    DataJSON["data.json"] -->|read| Script["scripts/generate-readme.js"]
    Script -->|alignTable| Tables["Markdown Tables"]
    Script -->|buildProviderSection| Sections["Provider Sections"]
    Tables --> Assembler["Document Assembler"]
    Sections --> Assembler
    Assembler -->|write| ReadmeMD["README.md"]

    subgraph CodeEntitySpace
        Script
        Tables
        Sections
        Assembler
    end

    subgraph DataSpace
        DataJSON
        ReadmeMD
    end
```
Sources: [scripts/generate-readme.js:8-128](), [.github/workflows/generate-readme.yml:18-19]()

---

## 3.1 generate-readme.js Generator

The generation script acts as the primary compilation engine, transforming raw structured JSON into a formatted, human-readable markdown document. It loads the root dataset, processes provider entities by category (`provider_api` and `inference_provider`), compiles glossary definitions, and structures footnotes before outputting the final file [scripts/generate-readme.js:8-128]().

For detailed information on the parsing pipeline, table alignment algorithms, and template injection steps, refer to [generate-readme.js Generator](#3.1).

Sources: [scripts/generate-readme.js:1-129]()

---

## 3.2 GitHub Actions Workflow

To prevent drift between the source data and documentation, a GitHub Actions workflow executes automatically whenever modifications are merged into `data.json` on the default branch [.github/workflows/generate-readme.yml:3-6](). The workflow provisions a Node.js runtime environment, runs the generation script, and commits any resulting diffs back to the repository using a bot identity [.github/workflows/generate-readme.yml:10-26]().

```mermaid
graph TD
    Trigger["on:push:data.json"] -->|checkout| Runner["ubuntu-latest"]
    Runner -->|setup-node| NodeSetup["Node.js v20"]
    NodeSetup -->|run| GenScript["scripts/generate-readme.js"]
    GenScript -->|git add| GitDiff["README.md diff"]
    GitDiff -->|git commit| GitPush["Push to main"]

    subgraph CodeEntitySpace
        GenScript
    end

    subgraph WorkflowSpace
        Trigger
        Runner
        NodeSetup
        GitDiff
        GitPush
    end
```
Sources: [.github/workflows/generate-readme.yml:1-26]()

For detailed trigger configurations, permission sets, and git commit mechanics, refer to [GitHub Actions Workflow](#3.2).

---

