<!-- source: DeepWiki mcp.deepwiki.com · repo RasaHQ/rasa · page 9 Documentation · fetched 2026-11-13 -->

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/automatic-pr-update.yml](.github/workflows/automatic-pr-update.yml)
- [.github/workflows/ci-docs-tests.yml](.github/workflows/ci-docs-tests.yml)
- [.github/workflows/ci-github-actions.yml](.github/workflows/ci-github-actions.yml)
- [.github/workflows/ci-model-regression-on-schedule.yml](.github/workflows/ci-model-regression-on-schedule.yml)
- [.github/workflows/ci-model-regression.yml](.github/workflows/ci-model-regression.yml)
- [.github/workflows/continous-integration.yml](.github/workflows/continous-integration.yml)
- [.github/workflows/dependabot-batch-updater.yml](.github/workflows/dependabot-batch-updater.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/nightly_release.yml](.github/workflows/nightly_release.yml)
- [.github/workflows/rasa-install-cron-check.yml](.github/workflows/rasa-install-cron-check.yml)
- [.github/workflows/security-scans.yml](.github/workflows/security-scans.yml)
- [.github/workflows/spellcheck.yml](.github/workflows/spellcheck.yml)
- [.typo-ci.yml](.typo-ci.yml)
- [Makefile](Makefile)
- [docs/docs/command-line-interface.mdx](docs/docs/command-line-interface.mdx)
- [docs/docs/components.mdx](docs/docs/components.mdx)
- [docs/docs/default-actions.mdx](docs/docs/default-actions.mdx)
- [docs/docs/domain.mdx](docs/docs/domain.mdx)
- [docs/docs/forms.mdx](docs/docs/forms.mdx)
- [docs/docs/generating-nlu-data.mdx](docs/docs/generating-nlu-data.mdx)
- [docs/docs/introduction.mdx](docs/docs/introduction.mdx)
- [docs/docs/migration-guide.mdx](docs/docs/migration-guide.mdx)
- [docs/docs/nlu-training-data.mdx](docs/docs/nlu-training-data.mdx)
- [docs/docs/policies.mdx](docs/docs/policies.mdx)
- [docs/docs/rasa-pro.mdx](docs/docs/rasa-pro.mdx)
- [docs/docs/training-data-format.mdx](docs/docs/training-data-format.mdx)
- [docs/sidebars.js](docs/sidebars.js)
- [rasa/nlu/extractors/entity_synonyms.py](rasa/nlu/extractors/entity_synonyms.py)
- [scripts/prepare_nightly_release.py](scripts/prepare_nightly_release.py)
- [tests/nlu/extractors/test_entity_synonyms.py](tests/nlu/extractors/test_entity_synonyms.py)

</details>



This page describes the documentation system used in the Rasa project, including its architecture, build process, tools, and contribution workflows.

## Overview

The Rasa documentation system consists of a modern documentation platform built with Docusaurus 2.0. Documentation content is written in MDX (Markdown with JSX) format, which allows embedding React components within Markdown content for enhanced interactivity. The system provides a comprehensive framework for creating, maintaining, and publishing technical documentation about the Rasa conversational AI framework.

For information about the actual content of Rasa documentation, see the [Concepts](#6) section of the wiki.

## Documentation Architecture

```mermaid
flowchart TD
    subgraph "Content Sources"
        MDX["MDX Files\n(docs/*.mdx)"]
        YAML["YAML Examples\n(Training Data)"]
        CODE["Code Examples\n(Python)"]
        CLI["CLI Commands\n(rasa --help)"]
    end
    
    subgraph "Build System"
        SCRIPTS["Pre-build Scripts\n(package.json)"]
        PLUGINS["Custom Plugins\n(program_output.js)"]
        DOCUSAURUS["Docusaurus Engine\n(docusaurus.config.js)"]
    end
    
    subgraph "Output"
        STATIC["Static Website\n(HTML/CSS/JS)"]
        SEARCH["Search Index\n(Algolia)"]
        VERSIONED["Versioned Docs\n(2.x, 3.x)"]
    end
    
    MDX --> SCRIPTS
    YAML --> SCRIPTS
    CODE --> SCRIPTS
    CLI --> SCRIPTS
    
    SCRIPTS --> DOCUSAURUS
    PLUGINS --> DOCUSAURUS
    
    DOCUSAURUS --> STATIC
    DOCUSAURUS --> SEARCH
    DOCUSAURUS --> VERSIONED
```

Sources: `docs/package.json`, `docs/docusaurus.config.js`, `docs/plugins/program_output.js`

## Documentation Build Process

The documentation build process is orchestrated by scripts defined in `package.json` and involves multiple stages:

### Pre-build Stage

Before Docusaurus processes the content, several preparatory scripts run:

1. **Copy MD Files**: `yarn copy-md-files` copies Markdown files from various locations
2. **Compile Variables**: `yarn variables` processes variable references
3. **Program Outputs**: `yarn program-outputs` executes CLI commands and captures outputs
4. **Include Sources**: `yarn included-sources` includes code snippets from the codebase
5. **API Documentation**: `yarn autodoc` generates API documentation from docstrings
6. **Telemetry Reference**: `yarn telemetry` compiles telemetry information

### Build and Deployment Stage

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Scripts as "Build Scripts"
    participant Docusaurus as "Docusaurus"
    participant Netlify as "Netlify"

    Dev->>Scripts: yarn pre-build
    Scripts->>Scripts: Process all sources
    
    Dev->>Docusaurus: yarn build
    Docusaurus->>Docusaurus: Transform MDX to HTML/JS
    Docusaurus->>Docusaurus: Apply plugins & theme
    Docusaurus->>Docusaurus: Bundle assets
    
    Dev->>Netlify: yarn deploy
    Netlify->>Netlify: Publish to production
```

Sources: `docs/package.json`, `docs/plugins/program_output.js`, `docs/docusaurus.config.js`

## Documentation Structure

Rasa's documentation is organized into several main sections, defined in `sidebars.js`:

| Section | Description | Key Files |
|---------|-------------|-----------|
| Introduction | Overview of Rasa | `introduction.mdx` |
| Installation | Setup instructions | `installation/*.mdx` |
| Building Assistants | Core concepts and patterns | `*.mdx` |
| Deploying Assistants | Deployment guides | `deploy/*.mdx` |
| Monitoring | Analytics and telemetry | `monitoring/*.mdx` |
| Concepts | Key components explained | `components.mdx`, `policies.mdx`, etc. |
| APIs | API reference | `http-api.mdx` |
| Reference | Technical reference | `reference/*.mdx` |
| Change Log | Version changes | `migration-guide.mdx`, `changelog.mdx` |

Sources: `docs/sidebars.js`

## From Natural Language to Code Implementation

Rasa's documentation bridges the gap between conversational AI concepts and their technical implementations:

```mermaid
flowchart LR
    subgraph "Natural Language Concepts"
        INTENT["Intent Recognition"]
        ENTITY["Entity Extraction"]
        SLOT["Slot Filling"]
        RESPONSE["Response Generation"]
    end
    
    subgraph "Code Implementation"
        NLU["NLU Pipeline\nDIETClassifier\nEntitySynonymMapper"]
        DOMAIN["Domain Definition\nslots, responses"]
        POLICY["Policies\nTEDPolicy\nRulePolicy"]
        ACTION["Action Execution\nDefaultAction"]
    end
    
    INTENT --> NLU
    ENTITY --> NLU
    SLOT --> DOMAIN
    RESPONSE --> ACTION
    
    NLU --> POLICY
    DOMAIN --> POLICY
    POLICY --> ACTION
    DOMAIN --> ACTION
```

Sources: `docs/docs/domain.mdx`, `docs/docs/policies.mdx`, `docs/docs/components.mdx`, `rasa/nlu/extractors/entity_synonyms.py`, `docs/docs/default-actions.mdx`

## Documentation File Format

Documentation files are written in MDX format with YAML frontmatter metadata:

```yaml
---
id: documentation          # Unique identifier
sidebar_label: Documentation  # Label in sidebar
title: Documentation       # Page title (browser tab)
abstract: Guide to the Rasa documentation system  # Summary at top of page
---
```

Example from `docs/docs/migration-guide.mdx`:

```
---
id: migration-guide
sidebar_label: Version Migration Guide
title: Version Migration Guide
description: |
  Information about changes between major versions of chatbot framework Rasa Core
  and how you can migrate from one version to another.
---
```

Sources: `docs/docs/migration-guide.mdx`, `docs/docs/policies.mdx`, `docs/docs/components.mdx`

## Custom Documentation Features

### Program Output Plugin

One of the key custom features is the `program_output.js` plugin that allows embedding CLI command outputs directly in documentation. When you write:

```
```text [rasa --help]
```
```

The plugin executes `rasa --help` during the build process and replaces the placeholder with the actual command output.

The plugin works by:
1. Scanning MDX files for the specific syntax pattern
2. Executing the specified command
3. Capturing the command output
4. Replacing the placeholder with the captured output

Sources: `docs/plugins/program_output.js`

### Other Custom Components

The documentation uses custom React components from `@rasahq/docusaurus-theme-tabula` for enhanced functionality:

- Tabs for presenting alternative options
- Collapsible sections
- Code snippet highlighting
- Callouts and admonitions

Sources: `docs/docusaurus.config.js`, `docs/package.json`

## Documentation Quality Assurance

Several tools ensure documentation quality:

1. **Typo-CI**: Configured in `.typo-ci.yml`, checks for spelling errors with language-specific dictionaries and configurable exclusions
2. **remark-lint**: Validates Markdown formatting
3. **remark-validate-links**: Ensures links are valid
4. **mdx-lint**: Checks MDX syntax

Sources: `.typo-ci.yml`, `docs/package.json`

## Documentation Versioning

Rasa maintains documentation for multiple versions:

```mermaid
flowchart TD
    CURRENT["Current/Main\n(Unreleased)"]
    V3["Version 3.x\n(/versioned_docs/version-3.x)"]
    V2["Version 2.x\n(/versioned_docs/version-2.x)"]
    LEGACY["Legacy 1.x\n(external site)"]
    
    CURRENT --> V3
    V3 --> V2
    V2 --> LEGACY
```

When a new version is released, the current documentation is frozen and becomes the documentation for that version. The versioning is managed through Docusaurus's versioning feature, which creates separate directories for each version.

Sources: `docs/docusaurus.config.js`

## Contributing to Documentation

### Setting Up the Documentation Environment

To contribute to Rasa documentation:

1. Clone the repository
2. Install dependencies:
   ```bash
   cd docs
   yarn install
   ```
3. Run pre-build scripts:
   ```bash
   yarn pre-build
   ```
4. Start the development server:
   ```bash
   yarn develop
   ```

This will start a local development server at http://localhost:3000 where you can preview your changes.

Sources: `docs/package.json`

### Documentation Build Commands

Key commands for working with the documentation:

| Command | Description |
|---------|-------------|
| `yarn pre-build` | Run all pre-processing scripts |
| `yarn start` | Start local development server |
| `yarn build` | Build production documentation |
| `yarn deploy` | Deploy to production |
| `yarn clean` | Clean generated files |
| `yarn mdx-lint` | Check MDX formatting |

Sources: `docs/package.json`

### Documentation Workflow

The typical workflow for documentation changes:

1. Create a branch for your changes
2. Make edits to the relevant MDX files
3. Preview changes locally using `yarn start`
4. Submit a pull request
5. Address review feedback

## Best Practices for Documentation Contributors

When contributing to Rasa documentation:

1. **Follow the Format**: Use the established MDX structure with proper frontmatter
2. **Be Precise**: Use clear, technical language appropriate for developers
3. **Include Examples**: Provide working code examples that users can copy
4. **Use Diagrams**: Illustrate complex concepts with diagrams
5. **Cross-Reference**: Link to related documentation where appropriate
6. **Stay Current**: Update documentation when APIs or behaviors change

For entity examples in NLU documentation, follow the pattern used in `docs/docs/nlu-training-data.mdx`.

Sources: `docs/docs/migration-guide.mdx`, `docs/docs/generating-nlu-data.mdx`, `docs/docs/nlu-training-data.mdx`

## Conclusion

Rasa's documentation system is a sophisticated setup designed to provide comprehensive, accessible information about the framework. By understanding its architecture and tooling, contributors can effectively maintain and improve the documentation. The combination of Docusaurus, custom plugins, and automated build processes ensures that documentation remains accurate, accessible, and up-to-date.