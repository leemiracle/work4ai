<!-- source: DeepWiki mcp.deepwiki.com · repo spaceship-prompt/spaceship-prompt · page 5 Creating Custom Sections · fetched 2026-11-19 -->

# Creating Custom Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/homebrew.yml](.github/workflows/homebrew.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [docs/advanced/creating-section.md](docs/advanced/creating-section.md)
- [docs/api/section.md](docs/api/section.md)
- [docs/registry.md](docs/registry.md)
- [package.json](package.json)
- [sections/dir.zsh](sections/dir.zsh)
- [sections/exec_time.zsh](sections/exec_time.zsh)
- [sections/sudo.zsh](sections/sudo.zsh)
- [spaceship.zsh](spaceship.zsh)

</details>



This page explains how to create custom sections for Spaceship Prompt. Custom sections allow you to extend Spaceship's functionality by displaying additional information in your terminal prompt that isn't covered by the built-in sections. For information about using existing sections, see the [Built-in Sections](#4) documentation.

## What are Sections?

Sections are modular components that display specific information in your prompt. Each section is responsible for gathering and formatting a particular piece of information, like the current directory, git status, or programming language version.

```mermaid
flowchart LR
    A["User's Terminal"] --> B["Spaceship Prompt"]
    B --> C["Section Loading"]
    C --> D["Section Execution"]
    D --> E["Prompt Rendering"]
    
    subgraph "Section Components"
        F["Configuration Variables"] --> G["Section Function"]
        G --> H["Content Gathering"]
        H --> I["Formatting"]
    end
    
    D --- F
```

Sources: [spaceship.zsh:41-103](), [lib/section.zsh]()

## Section Architecture

Each section in Spaceship follows a consistent architecture pattern that makes them modular and configurable.

```mermaid
flowchart TD
    A["spaceship_sectionname()"] --> B{"SHOW option\nenabled?"}
    B -->|"Yes"| C{"Dependencies\navailable?"}
    B -->|"No"| Z["Return empty"]
    C -->|"Yes"| D{"Context\nrelevant?"}
    C -->|"No"| Z
    D -->|"Yes"| E["Gather data"]
    D -->|"No"| Z
    E --> F["Format with colors/symbols"]
    F --> G["Return formatted section"]
    G --> H["spaceship::section"]
    
    subgraph "Configuration"
        I["SPACESHIP_SECTIONNAME_SHOW"]
        J["SPACESHIP_SECTIONNAME_PREFIX"]
        K["SPACESHIP_SECTIONNAME_SUFFIX"]
        L["SPACESHIP_SECTIONNAME_SYMBOL"]
        M["SPACESHIP_SECTIONNAME_COLOR"]
        N["SPACESHIP_SECTIONNAME_ASYNC"]
    end
    
    H --> O["Final Rendered Section"]
```

Sources: [docs/advanced/creating-section.md:57-125](), [sections/sudo.zsh](), [sections/dir.zsh]()

## Creating Your Own Section

### Section Structure

A typical section consists of:

1. **Documentation header**: Comments describing what the section shows
2. **Configuration variables**: Default options that can be customized
3. **Section function**: The main function containing the section's logic

### Step-by-Step Guide

#### 1. Name your section

Choose a descriptive name for your section. The function name should be prefixed with `spaceship_` (e.g., `spaceship_myframework`).

#### 2. Define configuration options

Configuration variables follow a naming convention:

```
SPACESHIP_SECTIONNAME_OPTION
```

Essential configuration options include:

| Option | Description | Example |
|--------|-------------|---------|
| SHOW | Whether to show the section | `SPACESHIP_MYFRAMEWORK_SHOW="${SPACESHIP_MYFRAMEWORK_SHOW=true}"` |
| ASYNC | Whether to render asynchronously | `SPACESHIP_MYFRAMEWORK_ASYNC="${SPACESHIP_MYFRAMEWORK_ASYNC=true}"` |
| PREFIX | Text to display before the section | `SPACESHIP_MYFRAMEWORK_PREFIX="${SPACESHIP_MYFRAMEWORK_PREFIX="$SPACESHIP_PROMPT_DEFAULT_PREFIX"}"` |
| SUFFIX | Text to display after the section | `SPACESHIP_MYFRAMEWORK_SUFFIX="${SPACESHIP_MYFRAMEWORK_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"}"` |
| SYMBOL | Icon or character to represent the section | `SPACESHIP_MYFRAMEWORK_SYMBOL="${SPACESHIP_MYFRAMEWORK_SYMBOL="🔧 "}"` |
| COLOR | Color for the section content | `SPACESHIP_MYFRAMEWORK_COLOR="${SPACESHIP_MYFRAMEWORK_COLOR="blue"}"` |

Sources: [docs/advanced/creating-section.md:67-86](), [sections/sudo.zsh:10-16]()

#### 3. Create the section function

The basic structure of a section function:

```zsh
spaceship_myframework() {
  # 1. Check if the section should be shown
  [[ $SPACESHIP_MYFRAMEWORK_SHOW == false ]] && return

  # 2. Check if required tools are available
  spaceship::exists myframework || return

  # 3. Check if context is relevant (in directory with specific files)
  [[ -f myframework.config ]] || return

  # 4. Get version or status information
  local myframework_version="$(myframework --version)"

  # 5. Format and return section using spaceship::section
  spaceship::section::v4 \
    --color "$SPACESHIP_MYFRAMEWORK_COLOR" \
    --prefix "$SPACESHIP_MYFRAMEWORK_PREFIX" \
    --suffix "$SPACESHIP_MYFRAMEWORK_SUFFIX" \
    --symbol "$SPACESHIP_MYFRAMEWORK_SYMBOL" \
    "$myframework_version"
}
```

Sources: [docs/advanced/creating-section.md:92-124](), [sections/exec_time.zsh]()

### Checking Context Relevance

A section should only appear when relevant. Common ways to check context:

1. **Command availability**: Use `spaceship::exists tool_name` to check if a required command is installed
2. **File existence**: Check for configuration or project files
3. **Environment variables**: Look for environment variables set by the tool

#### Searching Up Directory Tree

To find relevant files up the directory tree, use the `spaceship::upsearch` utility:

```zsh
local myframework_project="$(spaceship::upsearch myframework.config)"
[[ -n "$myframework_project" ]] || return
```

Sources: [docs/advanced/creating-section.md:104-109]()

## Synchronous vs Asynchronous Sections

Sections can be rendered synchronously or asynchronously:

- **Synchronous**: Simple and fast operations (checking environment variables, file existence)
- **Asynchronous**: Slower operations (API calls, large git repositories, remote status checks)

To make a section asynchronous, add an `ASYNC` configuration option:

```zsh
SPACESHIP_MYFRAMEWORK_ASYNC="${SPACESHIP_MYFRAMEWORK_ASYNC=true}"
```

When a section is marked as async and global async is enabled (`SPACESHIP_PROMPT_ASYNC=true`), Spaceship will render it in the background without blocking the prompt.

```mermaid
flowchart LR
    A["Section Function"] --> B{"ASYNC\nenabled?"}
    B -->|"Yes"| C["Queue for\nBackground Processing"]
    B -->|"No"| D["Process\nSynchronously"]
    C --> E["Worker\nProcess"]
    E --> F["Cache\nResult"]
    F --> G["Trigger\nPrompt Redraw"]
    D --> H["Return\nResult"]
    
    subgraph "Async Processing"
        C
        E
        F
        G
    end
```

Sources: [spaceship.zsh:112](), [docs/advanced/creating-section.md:25-29]()

## Section API

Spaceship provides a specific API for creating sections:

### `spaceship::section::v4`

The recommended way to create a section is to use the `spaceship::section::v4` function:

```zsh
spaceship::section::v4 \
  --color "$SPACESHIP_SECTION_COLOR" \
  --prefix "$SPACESHIP_SECTION_PREFIX" \
  --suffix "$SPACESHIP_SECTION_SUFFIX" \
  --symbol "$SPACESHIP_SECTION_SYMBOL" \
  "$content"
```

This function takes section parameters (color, prefix, suffix, symbol) and content and transforms them into a data tuple that Spaceship can render.

Sources: [docs/api/section.md:32-49]()

## Best Practices for Custom Sections

When creating custom sections, follow these guidelines:

1. **Keep it minimal**: Show only what's necessary and valuable
2. **Make it fast**: Optimize for performance, especially for frequently changing data
3. **Context awareness**: Show the section only when relevant
4. **Follow naming conventions**: Maintain consistency with existing sections
5. **Be configurable**: Allow users to customize the appearance and behavior

Sources: [docs/advanced/creating-section.md:7-29](), [CONTRIBUTING.md:7-16]()

## Testing Your Section

You can test your section using the Spaceship testing framework:

1. Add your section to a file
2. Source it in your `.zshrc`
3. Add your section to `SPACESHIP_PROMPT_ORDER` or `SPACESHIP_RPROMPT_ORDER` arrays
4. Restart your shell or reload your configuration

For more formal testing, Spaceship uses `shunit2` for testing sections:

```zsh
make tests
```

Sources: [CONTRIBUTING.md:56-62]()

## Sharing Your Section

Once you've created a custom section, you can share it with the community:

1. Create a repository for your section (you can use the [section template](https://github.com/spaceship-prompt/spaceship-section))
2. Add documentation explaining what your section displays and how to configure it
3. Share it in the Spaceship Prompt [Discussions forum](https://github.com/spaceship-prompt/spaceship-prompt/discussions)
4. Add your section to the [Sections Registry](https://github.com/spaceship-prompt/spaceship-prompt/blob/master/docs/registry/external.json)

Sources: [docs/advanced/creating-section.md:129-136](), [docs/registry.md]()

## Example Custom Section

Here's a complete example of a custom section that displays the status of a fictional tool called "foobar":

```zsh
# foobar.zsh

#
# Foobar
#
# Foobar is a supa-dupa cool tool for making your development easier.
# Link: https://www.foobar.xyz

# ------------------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------------------

SPACESHIP_FOOBAR_SHOW="${SPACESHIP_FOOBAR_SHOW=true}"
SPACESHIP_FOOBAR_ASYNC="${SPACESHIP_FOOBAR_ASYNC=true}"
SPACESHIP_FOOBAR_PREFIX="${SPACESHIP_FOOBAR_PREFIX="$SPACESHIP_PROMPT_DEFAULT_PREFIX"}"
SPACESHIP_FOOBAR_SUFFIX="${SPACESHIP_FOOBAR_SUFFIX="$SPACESHIP_PROMPT_DEFAULT_SUFFIX"}"
SPACESHIP_FOOBAR_SYMBOL="${SPACESHIP_FOOBAR_SYMBOL="🍷 "}"
SPACESHIP_FOOBAR_COLOR="${SPACESHIP_FOOBAR_COLOR="white"}"

# ------------------------------------------------------------------------------
# Section
# ------------------------------------------------------------------------------

# Show foobar status
spaceship_foobar() {
  # If SPACESHIP_FOOBAR_SHOW is false, don't show foobar section
  [[ $SPACESHIP_FOOBAR_SHOW == false ]] && return

  # Check if foobar command is available for execution
  spaceship::exists foobar || return

  # Show foobar section only when there are foobar-specific files in current working directory
  local is_foobar_context="$(spaceship::upsearch foobar.conf)"
  [[ -n "$is_foobar_context" || -n *.foo(#qN^/) || -n *.bar(#qN^/) ]] || return

  local foobar_version="$(foobar --version)"

  # Display foobar section
  spaceship::section::v4 \
    --color "$SPACESHIP_FOOBAR_COLOR" \
    --prefix "$SPACESHIP_FOOBAR_PREFIX" \
    --suffix "$SPACESHIP_FOOBAR_SUFFIX" \
    --symbol "$SPACESHIP_FOOBAR_SYMBOL" \
    "$foobar_version"
}
```

Sources: [docs/advanced/creating-section.md:67-124]()

## Conclusion

Creating custom sections for Spaceship Prompt allows you to extend its functionality and display information that matters to your specific workflow. By following the patterns and conventions outlined in this guide, you can create sections that integrate seamlessly with the existing Spaceship ecosystem.

Remember to keep your sections minimal, fast, and relevant to maintain the overall performance and aesthetics of Spaceship Prompt.

---

