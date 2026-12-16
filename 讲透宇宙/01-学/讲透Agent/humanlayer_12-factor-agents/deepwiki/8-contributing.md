<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/12-factor-agents · page 8 Contributing · fetched 2026-11-13 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [hack/contributors_markdown/.python-version](hack/contributors_markdown/.python-version)
- [hack/contributors_markdown/README.md](hack/contributors_markdown/README.md)
- [hack/contributors_markdown/contributors_markdown.py](hack/contributors_markdown/contributors_markdown.py)
- [hack/contributors_markdown/pyproject.toml](hack/contributors_markdown/pyproject.toml)
- [hack/contributors_markdown/uv.lock](hack/contributors_markdown/uv.lock)
- [img/1a0-small-focused-agents.png](img/1a0-small-focused-agents.png)
- [img/1b0-trigger-from-anywhere.png](img/1b0-trigger-from-anywhere.png)
- [img/1c0-stateless-reducer.png](img/1c0-stateless-reducer.png)
- [img/1c5-agent-foldl.png](img/1c5-agent-foldl.png)

</details>



This page provides information about contributing to the 12-Factor Agents project, including methodology development, documentation improvements, workshop content, and development tooling enhancements. For information about the project's license terms, see [License](#8.2). For recognition of current contributors, see [Contributors](#8.1).

## Contribution Types

The 12-Factor Agents project welcomes several types of contributions across different areas of the methodology, educational content, and tooling ecosystem.

### Core Methodology Contributions
Contributions to the fundamental 12-factor principles and their documentation, including refinements to factor definitions and theoretical foundations.

### Development Tooling Contributions
Enhancements to the development tools that support building 12-factor agents, including the `walkthroughgen` CLI system and specialized scripts like the `contributors_markdown.py` tool [hack/contributors_markdown/contributors_markdown.py:1-18]().

### Workshop and Educational Content
Improvements to workshop materials and tutorials that help developers learn and apply the 12-factor methodology.

### Implementation Example Contributions
Code contributions to reference implementations demonstrating 12-factor agent patterns, including BAML integrations, Thread management systems, and human-in-the-loop workflows.

## Contribution Architecture

The diagram below shows the key contribution areas and their relationship to the codebase structure:

```mermaid
graph TB
    subgraph "Contribution Areas"
        DOC["Documentation<br/>README.md"]
        TOOLS["Development Tools<br/>walkthroughgen/"]
        HACK["Utility Scripts<br/>hack/contributors_markdown/"]
        WORKSHOPS["Workshop Content<br/>workshops/"]
        BAML["BAML Definitions<br/>baml_src/"]
    end
    
    subgraph "Contribution Process"
        FORK["Fork Repository"]
        BRANCH["Create Feature Branch"]
        DEVELOP["Make Changes"]
        TEST["Test Changes"]
        PR["Submit Pull Request"]
    end
    
    subgraph "Core System Components"
        CONTRIB_TOOL["contributors_markdown.py<br/>hack/contributors_markdown/"]
        BAML_SRC["BAML Functions<br/>baml_src/"]
        WORKSHOP_PY["Python Workshops<br/>workshops/2025-07-16/"]
        WORKSHOP_TS["TypeScript Workshops<br/>workshops/2025-05/"]
    end
    
    FORK --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> TEST
    TEST --> PR
    
    DOC --> DEVELOP
    TOOLS --> DEVELOP
    HACK --> DEVELOP
    WORKSHOPS --> DEVELOP
    BAML --> DEVELOP
    
    HACK --> CONTRIB_TOOL
    BAML --> BAML_SRC
    WORKSHOPS --> WORKSHOP_PY
    WORKSHOPS --> WORKSHOP_TS
```

Sources: [hack/contributors_markdown/contributors_markdown.py:1-18](), [hack/contributors_markdown/pyproject.toml:1-9]()

## Development Environment Setup

Setting up a development environment requires Node.js for the development tooling and Python for utility scripts and workshop implementations.

### Prerequisites
- Node.js 18+ and npm/yarn/bun for tooling.
- Python 3.13+ for utility scripts [hack/contributors_markdown/.python-version:1-1]().
- `uv` or `pip` for Python dependency management [hack/contributors_markdown/uv.lock:1-5]().

### Project Setup
Clone the repository and set up dependencies:

```bash
git clone https://github.com/humanlayer/12-factor-agents.git
cd 12-factor-agents
```

### Utility Script Development
To work with the contributor grid generator:
```bash
cd hack/contributors_markdown
# Install dependencies (requests)
pip install -r requirements.txt 
```

Sources: [hack/contributors_markdown/pyproject.toml:6-9](), [hack/contributors_markdown/contributors_markdown.py:27-28]()

## Contributor Recognition

Contributors are recognized through an automated process using the `contributors_markdown.py` script. This tool fetches data from the GitHub REST API [hack/contributors_markdown/contributors_markdown.py:29-30]() and generates a Markdown grid of linked avatar images [hack/contributors_markdown/contributors_markdown.py:54-72]().

### Contributor Tool Execution
The script requires a GitHub repository in `owner/name` format and a Personal Access Token [hack/contributors_markdown/contributors_markdown.py:76-80]().

```bash
python contributors_markdown.py --repo humanlayer/12-factor-agents --token YOUR_TOKEN --output CONTRIBUTORS.md
```

For details, see [Contributors](#8.1).

## License and Legal Information

All contributions to the 12-Factor Agents project are subject to the **Apache License 2.0** [LICENSE:1-3](). By submitting contributions, you agree to license your work under these terms.

### Key License Points
- **Contribution Definition**: Any work of authorship intentionally submitted for inclusion [LICENSE:49-61]().
- **Grant of Rights**: Each contributor grants a perpetual, worldwide, royalty-free copyright and patent license [LICENSE:63-88]().
- **Redistribution**: You must provide a copy of the license and retain all attribution notices [LICENSE:90-112]().

For the full legal text, see [License](#8.2).

## Contribution Mapping

The following diagram bridges the natural language contribution tasks to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Natural Language Task"
        T1["Update Contributor List"]
        T2["Change License Terms"]
        T3["Update Dependencies"]
    end

    subgraph "Code Entity Space"
        E1["hack/contributors_markdown/contributors_markdown.py"]
        E2["LICENSE"]
        E3["hack/contributors_markdown/pyproject.toml"]
        E4["fetch_contributors()"]
        E5["build_markdown()"]
    end

    T1 -- "Executed by" --> E1
    E1 -- "Uses function" --> E4
    E1 -- "Uses function" --> E5
    T2 -- "Defined in" --> E2
    T3 -- "Configured in" --> E3
```

Sources: [LICENSE:1-5](), [hack/contributors_markdown/contributors_markdown.py:32-34](), [hack/contributors_markdown/contributors_markdown.py:54-55](), [hack/contributors_markdown/pyproject.toml:1-9]()

---

