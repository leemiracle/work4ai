<!-- source: DeepWiki mcp.deepwiki.com · repo Leonxlnx/taste-skill · page 6 Repository Tooling & CI · fetched 2026-11-22 -->

# Repository Tooling & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-skills.yml](.github/workflows/check-skills.yml)
- [install.sh](install.sh)

</details>



This page provides a high-level overview of the development and release tooling used within the `taste-skill` repository. It covers the automated verification checks that maintain skill integrity in CI, as well as the local installation scripts used to bridge code checkouts into agent environments. Detailed explanations for each topic are provided in dedicated child pages.

## Tests & CI Workflow

The repository relies on a Continuous Integration workflow defined in `.github/workflows/check-skills.yml` to enforce frontmatter validity, clean text encodings, and syntax correctness [.github/workflows/check-skills.yml:1-33](). This workflow runs automatically on every push and pull request against the main branch [.github/workflows/check-skills.yml:3-6]().

Key validation steps include executing `tests/frontmatter.mjs` to parse and validate `SKILL.md` frontmatter [.github/workflows/check-skills.yml:16-19](), running `tests/text-encoding.mjs` to ensure files maintain clean UTF-8 formatting without double encoding [.github/workflows/check-skills.yml:20-21](), and performing recursive Node `--check` syntax verification across all scripts and assets under `skills/taste-skill/scripts/` and `skills/taste-skill/assets/` [.github/workflows/check-skills.yml:22-33]().

For details, see [Tests & CI Workflow](#6.1).

### CI Workflow Architecture

```mermaid
graph TD
    A["Push to main / PR"] --> B["check-skills.yml"];
    B --> C["Setup Node.js 22"];
    C --> D["tests/frontmatter.mjs"];
    C --> E["tests/text-encoding.mjs"];
    C --> F["Node --check recursive scan"];
    D --> G{"SKILL.md Valid?"};
    E --> H{"UTF-8 Clean?"};
    F --> I{"Syntax OK?"};
    G -- "Yes" --> J["Workflow Success"];
    H -- "Yes" --> J;
    I -- "Yes" --> J;
    G -- "No" --> K["Workflow Failure"];
    H -- "No" --> K;
    I -- "No" --> K;

    subgraph "CI Pipeline"
        B
        C
        D
        E
        F
        G
        H
        I
    end
```
Sources:
- [.github/workflows/check-skills.yml:1-33]()

## install.sh & Local Development

Local development and environment setup are managed via `install.sh`, which symlinks the skill into supported agent skill directories such as Claude Code and Codex [install.sh:1-12](). Instead of copying files, the script establishes symbolic links so that modifications made in the local repository are immediately active [install.sh:4-6]().

The script detects platform specifics—such as Windows environments requiring directory junctions via `mklink //J`—and extracts install names dynamically via `install_name()` from the `SKILL.md` frontmatter [install.sh:19-27,70-77,90-92](). It supports flags like `--claude`, `--codex`, `--all-agents`, `--list`, and `--uninstall` to manage target links cleanly [install.sh:8-13,36-48]().

For details, see [install.sh & Local Development](#6.2).

### Local Symlinking Workflow

```mermaid
graph TD
    A["Developer Checkout"] --> B["install.sh"];
    B --> C["install_name() parses SKILL.md"];
    B --> D["make_link() / Windows Junction"];
    D --> E["~/.claude/skills/taste-skill"];
    D --> F["~/.codex/skills/taste-skill"];
    E --> G["Live symlink to skills/taste-skill/"];
    F --> G;

    subgraph "Local Workspace"
        A
        B
        C
        D
    end

    subgraph "Agent Integration"
        E
        F
        G
    end
```
Sources:
- [install.sh:1-181]()

---

