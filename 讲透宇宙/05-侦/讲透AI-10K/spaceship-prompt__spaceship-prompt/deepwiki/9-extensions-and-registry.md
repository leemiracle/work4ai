<!-- source: DeepWiki mcp.deepwiki.com · repo spaceship-prompt/spaceship-prompt · page 9 Extensions and Registry · fetched 2026-11-19 -->

# Extensions and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/homebrew.yml](.github/workflows/homebrew.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/advanced/creating-section.md](docs/advanced/creating-section.md)
- [docs/api/section.md](docs/api/section.md)
- [docs/registry.md](docs/registry.md)
- [docs/registry/external.json](docs/registry/external.json)
- [docs/registry/schema.json](docs/registry/schema.json)
- [docs/sections/azure.md](docs/sections/azure.md)
- [sections/azure.zsh](sections/azure.zsh)
- [tests/azure.test.zsh](tests/azure.test.zsh)

</details>



This page documents the extension system for Spaceship Prompt and the registry mechanism that catalogs both built-in and community-contributed sections. For information about creating individual custom sections, see [Creating Custom Sections](#5).

## Extension System Overview

Spaceship Prompt is built on a modular architecture where functionality is organized into "sections" - individual components that display specific information in your prompt. While Spaceship comes with many built-in sections, its true power lies in extensibility.

```mermaid
flowchart TD
    subgraph "Spaceship Core"
        A["spaceship.zsh"] --> B["Rendering Engine"]
        A --> C["Configuration System"]
        A --> D["Section Manager"]
    end
    
    subgraph "Section Types"
        E["Built-in Sections"] -.-> D
        F["External Sections"] -.-> D
    end
    
    subgraph "Registry System"
        G["Internal Registry"]
        H["External Registry"]
    end
    
    E --> G
    F --> H
    
    I["User Terminal"] --> A
    J["Section Output"] --> I
    
    D --> J
```

The extension system allows you to:

1. Use community-created sections
2. Create custom sections for your specific needs 
3. Share your sections with the community

Sources: [CONTRIBUTING.md:27-42](), [docs/advanced/creating-section.md:1-137]()

## Registry System Architecture

The Registry is a catalog of all available sections for Spaceship Prompt, divided into built-in (internal) sections and community-contributed (external) sections.

```mermaid
flowchart LR
    subgraph "Registry System"
        A["Registry Schema\n(schema.json)"] --> B["Validation"]
        
        subgraph "Section Catalogs"
            C["Internal Registry\n(Built-in Sections)"]
            D["External Registry\n(Community Sections)"]
        end
        
        B --> C
        B --> D
    end
    
    subgraph "Web Interface"
        E["Registry Page\n(docs/registry.md)"] --> F["Search & Browse"]
    end
    
    C --> E
    D --> E
    
    G["User"] --> F
    H["Contributors"] --> I["PR to External Registry"]
    I --> D
```

The registry system consists of:

1. **Schema Definition**: JSON schema that defines the structure of registry entries
2. **Internal Registry**: Catalog of built-in sections
3. **External Registry**: Catalog of community-contributed sections
4. **Web Interface**: Search interface for browsing available sections

Sources: [docs/registry/schema.json:1-30](), [docs/registry/external.json:1-75](), [docs/registry.md:1-19]()

## External Sections Registry

The external registry maintains a list of community-contributed sections available for installation. Each entry contains metadata about the section:

| Field | Description |
|-------|-------------|
| `name` | Section identifier (e.g., "ip", "flutter") |
| `url` | GitHub repository URL |
| `description` | Brief explanation of the section's purpose |

Currently, the external registry includes sections for:

- Development technologies (Flutter, React, Vue, Ember)
- Build tools (Maven, Gradle)
- System information (IP address, network namespace)
- Cloud services (Confluent Cloud)
- And more

Sources: [docs/registry/external.json:1-75]()

## Creating and Registering Custom Sections

### Section Development Guidelines

When creating a custom section, follow these guidelines to maintain Spaceship's philosophy:

1. **Show only necessary information** - Keep sections minimal and relevant
2. **Focus on speed** - Use async rendering for heavy operations
3. **Follow naming conventions** - Use `SPACESHIP_SECTION_<OPTION>[_PROPERTY]` pattern
4. **Provide configuration options** - Make sections customizable

### Section Structure Example

A typical section follows this structure:

```zsh
# Configuration variables
SPACESHIP_MYSECTION_SHOW="${SPACESHIP_MYSECTION_SHOW=true}"
SPACESHIP_MYSECTION_ASYNC="${SPACESHIP_MYSECTION_ASYNC=true}"
SPACESHIP_MYSECTION_PREFIX="${SPACESHIP_MYSECTION_PREFIX="$SPACESHIP_PROMPT_DEFAULT_PREFIX"}"
SPACESHIP_MYSECTION_SUFFIX="${SPACESHIP_MYSECTION_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"}"
SPACESHIP_MYSECTION_SYMBOL="${SPACESHIP_MYSECTION_SYMBOL="🚀 "}"
SPACESHIP_MYSECTION_COLOR="${SPACESHIP_MYSECTION_COLOR="blue"}"

# Section function
spaceship_mysection() {
  # Show section only when conditions are met
  [[ $SPACESHIP_MYSECTION_SHOW == false ]] && return
  
  # Check if required tools exist
  spaceship::exists required_tool || return
  
  # Check context relevance (files, env vars, etc)
  # ...
  
  # Get and process data
  local section_data="value"
  
  # Display section using the section API
  spaceship::section::v4 \
    --color "$SPACESHIP_MYSECTION_COLOR" \
    --prefix "$SPACESHIP_MYSECTION_PREFIX" \
    --suffix "$SPACESHIP_MYSECTION_SUFFIX" \
    --symbol "$SPACESHIP_MYSECTION_SYMBOL" \
    "$section_data"
}
```

The section function is built using the [`spaceship::section::v4`]() API, which takes parameters for formatting and the content to display.

Sources: [docs/advanced/creating-section.md:59-125](), [docs/api/section.md:32-49](), [sections/azure.zsh:1-42]()

### Using the Section Template

The simplest way to create a new section is to use the official section template repository:

1. Use the [spaceship-section](https://github.com/spaceship-prompt/spaceship-section) template
2. Implement your section logic following the guidelines
3. Test your section thoroughly

For a real-world example, see the Azure section implementation:

Sources: [sections/azure.zsh:1-42](), [tests/azure.test.zsh:1-62](), [docs/sections/azure.md:1-19]()

### Adding to the Registry

Once your section is ready, you can add it to the external registry:

1. Create a GitHub repository for your section
2. Add an entry to the `docs/registry/external.json` file via pull request
3. The entry must follow the schema defined in `docs/registry/schema.json`

Example registry entry:
```json
{
  "name": "mysection",
  "url": "https://github.com/username/spaceship-mysection",
  "description": "A section for Spaceship prompt to show useful information."
}
```

Sources: [docs/registry/external.json:3-73](), [docs/registry/schema.json:8-28](), [CONTRIBUTING.md:40]()

## Installing and Using External Sections

External sections can be installed using various methods, depending on your Zsh plugin manager:

```mermaid
flowchart LR
    subgraph "Installation Methods"
        A["Git Clone"] 
        B["Plugin Manager"]
        C["npm"]
    end
    
    D["External Section Repository"] --> A
    D --> B
    D --> C
    
    A --> E["source section.zsh"]
    B --> F["Load Plugin"]
    C --> G["Global Installation"]
    
    E --> H["Section Available"]
    F --> H
    G --> H
    
    H --> I["Add to SPACESHIP_PROMPT_ORDER"]
```

To use an installed external section:

1. Install the section using your preferred method
2. Add the section to your `SPACESHIP_PROMPT_ORDER` in your `.zshrc` file
3. Configure section options as needed

Sources: [docs/advanced/creating-section.md:131-137]()

## Contributing to the Registry

The Spaceship community encourages contributions to the external registry. To add your section:

1. Ensure your section follows the guidelines in the [Creating Custom Sections](#5) page
2. Make your repository public on GitHub
3. Submit a pull request with your entry to `docs/registry/external.json`
4. Optionally, share your section in the [Spaceship discussions forum](https://github.com/spaceship-prompt/spaceship-prompt/discussions)

The maintainers will review your submission and merge it if it meets the quality standards.

Sources: [CONTRIBUTING.md:22-42](), [docs/advanced/creating-section.md:131-137](), [docs/registry.md:7]()

## Registry Search Interface

Spaceship provides a web interface for browsing and searching both internal and external sections. This interface is available on the [Spaceship documentation website](https://spaceship-prompt.sh/registry/).

The search interface allows you to:

1. Search sections by name, description, or type
2. Find installation instructions for each section
3. Discover new functionality for your prompt

Sources: [docs/registry.md:1-19]()