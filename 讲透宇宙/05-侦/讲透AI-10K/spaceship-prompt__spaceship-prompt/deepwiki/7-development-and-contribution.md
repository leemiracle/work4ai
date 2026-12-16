<!-- source: DeepWiki mcp.deepwiki.com · repo spaceship-prompt/spaceship-prompt · page 7 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/homebrew.yml](.github/workflows/homebrew.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/advanced/creating-section.md](docs/advanced/creating-section.md)
- [docs/api/section.md](docs/api/section.md)
- [docs/registry.md](docs/registry.md)

</details>



This page explains how to contribute to the Spaceship Prompt project, covering the development workflow, contribution process, guidelines, and best practices. For specific information about the testing framework, see [Testing Framework](#7.1), and for details about the CI/CD process, see [CI/CD Pipeline](#7.2).

## Philosophy

Spaceship Prompt follows a well-defined philosophy that guides all development decisions:

| Principle | Description |
|-----------|-------------|
| **Show only what's needed** | The prompt should not be overloaded, showing only what the user needs at the moment |
| **Work out of the box** | Should work immediately after installation without additional configuration |
| **Be configurable** | While working without configuration, provide an easy-to-use interface for customization |
| **Maintain performance** | Changes should be made with performance in mind to keep the prompt fast and responsive |

Sources: [CONTRIBUTING.md:7-14]()

## Architecture Overview

The project begins in `spaceship.zsh`, which sources files from the `lib` folder, registers Zsh hooks, and initiates section loading. Sections are the modular components that display information in the prompt.

### Contribution and Architecture Flow

```mermaid
flowchart TD
    A["spaceship.zsh"] --> B["lib/"]
    A --> C["sections/"]
    
    B --> D["spaceship::prompt"]
    B --> E["spaceship::section"]
    B --> F["spaceship::async"]
    
    C --> G["git.zsh"]
    C --> H["node.zsh"]
    C --> I["...other sections"]
    
    J["Contributors"] --> K["1. Fork & Clone"]
    K --> L["2. Update Submodules"]
    L --> M["3. Make Changes"]
    M --> N["4. Test (make tests)"]
    N --> O["5. Submit PR"]
    
    M --> P["Section Development"]
    M --> Q["Core Enhancements"]
    M --> R["Documentation"]
    
    P --> C
    Q --> B
    R --> S["docs/"]
```

Sources: [CONTRIBUTING.md:16-20](), [CONTRIBUTING.md:44-54]()

## Development Setup

To set up a development environment for Spaceship Prompt, follow these steps:

1. **Fork** the repository on GitHub
2. **Clone** your fork: `git clone https://github.com/YOUR-USERNAME/spaceship-prompt.git`
3. **Update submodules**: `git submodule update --init --recursive`
4. **Make changes** (create a new branch for your changes)
5. **Test** your changes: `make tests`
6. **Add and commit** your changes
7. **Push** to your remote fork
8. **Open a pull request** targeting the `master` branch

Sources: [CONTRIBUTING.md:44-54]()

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Repository"
    participant Remote as "Fork on GitHub"
    participant Upstream as "spaceship-prompt Repo"
    participant CI as "GitHub Actions"
    
    Dev->>Upstream: Fork repository
    Dev->>Local: git clone
    Dev->>Local: git submodule update
    Dev->>Local: Create branch
    Dev->>Local: Make changes
    Dev->>Local: Run make tests
    Dev->>Local: git add & commit
    Dev->>Remote: git push
    Dev->>Upstream: Create Pull Request
    Upstream->>CI: Trigger Actions
    CI->>Upstream: Report test results
    Upstream->>Dev: Review feedback
    Upstream->>Upstream: Merge PR
```

Sources: [CONTRIBUTING.md:44-54](), [.github/PULL_REQUEST_TEMPLATE.md:1-13]()

## Section Development

Sections are the core components of Spaceship Prompt. Each section is responsible for displaying specific information in the prompt, such as git status, current directory, or programming language version.

### Section Checklist

When creating a new section, follow this checklist:

- [ ] Add a section to `sections` folder
- [ ] Include the section in prompt order options in `spaceship.zsh` file
- [ ] Add tests for the section in `tests` folder
- [ ] Add documentation in `docs/sections` folder
  - [ ] Include a reference in `mkdocs.yml` file
  - [ ] Include a reference in `config/prompt.md` file
- [ ] Add the section to the registry in `docs/registry/internal.json`

Sources: [CONTRIBUTING.md:22-42]()

### Section Development Process

```mermaid
flowchart TD
    A["Create section file"] --> B["Define SPACESHIP_* options"]
    B --> C["Implement spaceship_* function"]
    C --> D["Test section functionality"]
    D --> E["Add documentation"]
    E --> F["Add to registry"]
    
    G["Section Structure"] --> H["Configuration Variables"]
    G --> I["spaceship_sectionname() Function"]
    I --> J["Check if section should show"]
    J --> K["Get section data"]
    K --> L["Format with spaceship::section"]
```

Sources: [docs/advanced/creating-section.md:68-125](), [CONTRIBUTING.md:32-42]()

### Section Structure Example

A typical section follows this structure:

```zsh
# Configuration variables
SPACESHIP_SECTION_SHOW="${SPACESHIP_SECTION_SHOW=true}"
SPACESHIP_SECTION_PREFIX="${SPACESHIP_SECTION_PREFIX="$SPACESHIP_PROMPT_DEFAULT_PREFIX"}"
SPACESHIP_SECTION_SUFFIX="${SPACESHIP_SECTION_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"}"
SPACESHIP_SECTION_SYMBOL="${SPACESHIP_SECTION_SYMBOL="🚀 "}"
SPACESHIP_SECTION_COLOR="${SPACESHIP_SECTION_COLOR="blue"}"

# Section function
spaceship_section() {
  # Return if section shouldn't be shown
  [[ $SPACESHIP_SECTION_SHOW == false ]] && return
  
  # Check if command exists
  spaceship::exists command_name || return
  
  # Check for relevant files or context
  [[ -f package.json || -d node_modules ]] || return
  
  # Get data
  local section_data="$(command_to_get_data)"
  
  # Display section using spaceship::section API
  spaceship::section::v4 \
    --color "$SPACESHIP_SECTION_COLOR" \
    --prefix "$SPACESHIP_SECTION_PREFIX" \
    --suffix "$SPACESHIP_SECTION_SUFFIX" \
    --symbol "$SPACESHIP_SECTION_SYMBOL" \
    "$section_data"
}
```

Sources: [docs/advanced/creating-section.md:68-125](), [docs/api/section.md:1-107]()

## Section Design Guidelines

When creating a section, follow these guidelines:

1. **Don't clutter the prompt**:
   - Good: `🚀 v1.2.3`
   - Bad: `🚀 spaceship#c3BhY2VzaGlw`

2. **Show only valuable information**:
   - Include information that changes frequently and is contextually relevant
   - Avoid showing settled project versions or framework details

3. **Ensure performance**:
   - Use async rendering for heavy operations
   - Keep lightweight checks synchronous

4. **Follow naming conventions**:
   - Use pattern: `SPACESHIP_SECTION_<OPTION>[_PROPERTY]`
   - Keep unique parts at the end: `SPACESHIP_GIT_STATUS_COLOR_BEHIND` (good)
   - Not: `SPACESHIP_GIT_STATUS_BEHIND_COLOR` (bad)

Sources: [docs/advanced/creating-section.md:9-45]()

## Testing

Spaceship uses `shunit2` for testing. Each section should have corresponding tests in the `tests` folder.

### Running Tests

To run all tests:

```zsh
make tests
```

Sources: [CONTRIBUTING.md:56-62]()

### Testing Structure

```mermaid
flowchart TD
    A["Section Code (sections/xyz.zsh)"] --> B["Test File (tests/xyz.test.zsh)"]
    B --> C["setUp() and tearDown()"]
    C --> D["test_* Functions"]
    D --> E["shunit2 Assertions"]
    
    F["make tests"] --> G["Run All Tests"]
    G --> H["Report Results"]
    
    I["Example Test Structure"] --> J["test_section_exists()"]
    I --> K["test_section_format()"]
    I --> L["test_section_options()"]
```

Sources: [CONTRIBUTING.md:56-62]()

## Documentation

The documentation website is built using mkdocs-material. Contributing to documentation is an important part of the project.

### Setting Up Documentation Environment

```zsh
# Install website dependencies
pip3 install -r requirements.txt

# Start a documentation server
make docs
```

Sources: [CONTRIBUTING.md:64-76]()

### Documentation Structure

```mermaid
flowchart TD
    A["docs/"] --> B["mkdocs.yml"]
    A --> C["sections/"]
    A --> D["advanced/"]
    A --> E["api/"]
    A --> F["registry/"]
    
    G["Doc Contribution Flow"] --> H["Write Markdown"]
    H --> I["Update mkdocs.yml"]
    I --> J["Test locally with make docs"]
    J --> K["Submit in PR"]
```

Sources: [CONTRIBUTING.md:64-76](), [docs/registry.md:1-19]()

### Translations

Translations are managed through Crowdin. Do not edit translation files manually. To contribute to translations, visit the Spaceship Crowdin page:

[https://translate.spaceship-prompt.sh/](https://translate.spaceship-prompt.sh/)

Sources: [CONTRIBUTING.md:78-82]()

## Registry System

Spaceship maintains a registry of sections to make it easy for users to discover both built-in and custom sections.

```mermaid
flowchart TD
    A["Registry System"] --> B["internal.json"]
    A --> C["external.json"]
    
    D["New Section"] --> E["Add to Registry"]
    E -->|"Built-in"| B
    E -->|"Custom"| C
    
    F["docs/registry/internal.json"] --> G["Built-in Sections"]
    H["docs/registry/external.json"] --> I["Custom Sections"]
```

Sources: [docs/registry.md:1-19](), [CONTRIBUTING.md:40](), [docs/advanced/creating-section.md:129-137]()

## Release Process

Spaceship follows semantic versioning using conventional commits and semantic-release for automated versioning.

### Release Workflow

```mermaid
flowchart TD
    A["Merge to master"] --> B["semantic-release"]
    B --> C["Analyze Commits"]
    C --> D["Determine Version"]
    D --> E["Generate Changelog"]
    E --> F["Create GitHub Release"]
    F --> G["Trigger Homebrew Update"]
    
    H["Conventional Commits"] --> I["feat: New feature (MINOR)"]
    H --> J["fix: Bug fix (PATCH)"]
    H --> K["BREAKING CHANGE: Major change (MAJOR)"]
```

Sources: [CONTRIBUTING.md:88-89](), [.github/workflows/homebrew.yml:1-22]()

## For Maintainers

Notes for maintainers of Spaceship Prompt:

- Version, changelog and release notes are generated automatically based on commit history
- The repository uses semantic versioning with conventional commits
- Issues and PRs must be replied to within 24 hours (at least acknowledge receipt)
- Every issue and PR should have a label
- Issues containing questions should be moved to discussions

Sources: [CONTRIBUTING.md:84-93]()

## Sharing Custom Sections

Once you've created a custom section, you can share it with the community:

1. Open a discussion topic in the GitHub repository
2. Add your section to the registry by contributing to `docs/registry/external.json`

Sources: [docs/advanced/creating-section.md:129-137]()

---

