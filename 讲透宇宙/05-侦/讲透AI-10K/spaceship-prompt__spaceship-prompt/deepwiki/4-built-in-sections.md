<!-- source: DeepWiki mcp.deepwiki.com · repo spaceship-prompt/spaceship-prompt · page 4 Built-in Sections · fetched 2026-11-19 -->

# Built-in Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE.md](LICENSE.md)
- [package.json](package.json)
- [sections/aws.zsh](sections/aws.zsh)
- [sections/battery.zsh](sections/battery.zsh)
- [sections/conda.zsh](sections/conda.zsh)
- [spaceship.zsh](spaceship.zsh)

</details>



Spaceship Prompt comes with a comprehensive set of built-in sections that display information about your environment, tools, and current status. These modular components are the core building blocks of your prompt, providing valuable context while you work. This page documents all the standard sections included with Spaceship Prompt, their configuration options, and how they work together.

For information about creating your own custom sections, see [Creating Custom Sections](#5).

## Section Architecture

Each section in Spaceship is an independent module that checks specific conditions, gathers relevant data, and formats it for display in your prompt. Sections are processed according to the order defined in your configuration.

```mermaid
flowchart TD
    A["SPACESHIP_PROMPT_ORDER"] --> B["Section Loading"]
    B --> C["Section Cache"]
    
    subgraph "Section Execution Flow"
        K["Section Function"] --> L{"Enabled?"}
        L -->|Yes| M{"Relevant?"}
        M -->|Yes| N["Execute & Get Data"]
        N --> O["Format with Colors/Symbols"]
        O --> P["Return to Prompt"]
        L -->|No| Q["Return Empty"]
        M -->|No| Q
    end
    
    subgraph "Core Sections"
        D["User"] --> J{"spaceship::section"}
        E["Directory"] --> J
        F["Git"] --> J
        G["Node.js"] --> J
        H["Docker"] --> J
        I["...Others"] --> J
    end
    
    J --> R["Rendered Prompt"]
    P --> J
```

Sources: [spaceship.zsh:40-103](), [sections/battery.zsh:30-109]()

### Section Signature

Each built-in section follows a common structure:

1. **Configuration variables** - Default settings with a prefix matching the section name
2. **Section function** - Core logic that determines when and how to display the section
3. **Output formatting** - Using the `spaceship::section` function to render the output

```mermaid
classDiagram
    class "Section Module" {
        SPACESHIP_SECTION_SHOW
        SPACESHIP_SECTION_ASYNC
        SPACESHIP_SECTION_PREFIX
        SPACESHIP_SECTION_SUFFIX
        SPACESHIP_SECTION_SYMBOL
        SPACESHIP_SECTION_COLOR
        spaceship_section() function
    }
    
    note for "Section Module" "Each section follows the same standard pattern\nAllowing for consistent configuration and behavior"
```

Sources: [sections/battery.zsh:1-42](), [sections/aws.zsh:1-38](), [sections/conda.zsh:1-42]()

## Default Section Order

Spaceship includes a default set of sections in a specific order. This order can be customized by defining your own `SPACESHIP_PROMPT_ORDER` array. Here's the default order as defined in the core configuration:

| Position | Section | Description |
|----------|---------|-------------|
| 1 | time | Timestamp display |
| 2 | user | Current username |
| 3 | dir | Current directory |
| 4 | host | Hostname information |
| 5 | git | Git branch, status, and commit |
| ... | ... | ... |
| 51 | char | Prompt character |

The complete list includes over 50 potential sections (see [spaceship.zsh:42-102]() for the full order).

Sources: [spaceship.zsh:41-103]()

## Section Categories

Built-in sections can be grouped into several logical categories:

### User Interface Sections

These sections display basic information about your terminal session:

| Section | Description |
|---------|-------------|
| time | Shows current timestamp |
| user | Displays username |
| dir | Shows current directory |
| host | Shows hostname |
| line_sep | Adds a line break in the prompt |
| char | The prompt character |
| jobs | Background jobs indicator |
| exit_code | Displays exit code of last command |
| exec_time | Shows execution time of last command |
| sudo | Indicates sudo credentials |

Sources: [spaceship.zsh:43-46](), [spaceship.zsh:95-101]()

### Version Control Sections

Sections related to version control systems:

| Section | Description |
|---------|-------------|
| git | Git information (branch, status, commit) |
| hg | Mercurial information |

Sources: [spaceship.zsh:47-48]()

### Programming Language Sections

These sections display version information for programming language environments:

| Section | Description |
|---------|-------------|
| node | Node.js version |
| bun | Bun version |
| deno | Deno version |
| ruby | Ruby version |
| python | Python version |
| red | Red language version |
| elm | Elm version |
| elixir | Elixir version |
| swift | Swift version |
| golang | Go version |
| perl | Perl version |
| php | PHP version |
| rust | Rust version |
| haskell | Haskell version |
| scala | Scala version |
| kotlin | Kotlin version |
| java | Java version |
| lua | Lua version |
| dart | Dart version |
| julia | Julia version |
| crystal | Crystal version |
| dotnet | .NET version |
| ocaml | OCaml version |
| vlang | V language version |
| zig | Zig version |
| purescript | PureScript version |
| erlang | Erlang version |
| gleam | Gleam version |

Sources: [spaceship.zsh:50-72](), [spaceship.zsh:80-86]()

### Cloud and Container Sections

These sections provide information about cloud platforms and containerization:

| Section | Description |
|---------|-------------|
| docker | Docker status |
| docker_compose | Docker Compose status |
| aws | AWS profile |
| gcloud | Google Cloud Platform configuration |
| azure | Azure information |
| kubectl | Kubernetes context |
| terraform | Terraform workspace |
| pulumi | Pulumi stack |
| ibmcloud | IBM Cloud CLI |

Sources: [spaceship.zsh:72-77](), [spaceship.zsh:87-91]()

### Environment Sections

Sections related to development environments:

| Section | Description |
|---------|-------------|
| venv | Python virtualenv |
| conda | Conda environment |
| uv | UV Python environment |
| package | Package version from package.json and similar files |
| xcode | Xcode version |
| nix_shell | Nix Shell information |
| gnu_screen | GNU Screen session |

Sources: [spaceship.zsh:77-80](), [spaceship.zsh:49](), [spaceship.zsh:58](), [spaceship.zsh:92-93]()

## Common Configuration Options

All sections support a set of common configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| SPACESHIP_SECTION_SHOW | Whether to display the section | true |
| SPACESHIP_SECTION_ASYNC | Whether to render the section asynchronously | varies by section |
| SPACESHIP_SECTION_PREFIX | Text displayed before the section | "via " |
| SPACESHIP_SECTION_SUFFIX | Text displayed after the section | " " |
| SPACESHIP_SECTION_SYMBOL | Symbol displayed at the beginning of the section | varies by section |
| SPACESHIP_SECTION_COLOR | Color of the section | varies by section |

*(Replace "SECTION" with the uppercase section name, e.g., "BATTERY", "AWS", etc.)*

Sources: [sections/battery.zsh:8-25](), [sections/aws.zsh:9-16](), [sections/conda.zsh:9-17]()

## Section Execution Logic

When Spaceship renders the prompt, each section follows this flow:

1. Check if the section is enabled (`SPACESHIP_SECTION_SHOW`)
2. Check if the corresponding tool/language/feature is available
3. Gather relevant data if conditions are met
4. Format the output with the configured color, prefix, suffix, and symbol
5. Return the formatted section to be included in the prompt

```mermaid
flowchart LR
    A["Section Function"] --> B{"SHOW == true?"}
    B -->|No| C["Return nothing"]
    B -->|Yes| D{"Tool/Context\nAvailable?"}
    D -->|No| C
    D -->|Yes| E["Gather Data"]
    E --> F["Format with\nspaceship::section"]
    F --> G["Return Formatted\nOutput"]
```

Sources: [sections/battery.zsh:36-108](), [sections/aws.zsh:23-38](), [sections/conda.zsh:24-42]()

## Asynchronous Rendering

Many sections support asynchronous rendering to keep your prompt responsive even when gathering data might be slow (like Git status in large repositories). Sections that support this have a `SPACESHIP_SECTION_ASYNC` option.

```mermaid
sequenceDiagram
    participant Prompt as "Prompt Rendering"
    participant Section as "Section Function"
    participant Async as "Async Worker"
    participant Cache as "Section Cache"
    
    Prompt->>Section: Call section
    alt SECTION_ASYNC == true
        Section->>Async: Delegate to async worker
        Async->>Cache: Store result
        Section-->>Prompt: Return initial/cached value
        Async-->>Prompt: Trigger redraw when complete
    else SECTION_ASYNC == false
        Section->>Prompt: Return synchronous value
    end
```

Sources: [spaceship.zsh:112](), [sections/battery.zsh:19](), [sections/aws.zsh:12](), [sections/conda.zsh:12]()

## Using Sections Effectively

Here are some tips for using built-in sections effectively:

1. **Customize the order**: Rearrange sections in `SPACESHIP_PROMPT_ORDER` to prioritize what's important to you
2. **Toggle sections**: Disable sections you don't need by setting `SPACESHIP_SECTION_SHOW=false`
3. **Adjust async behavior**: For slow sections, ensure `SPACESHIP_SECTION_ASYNC=true` to maintain prompt responsiveness
4. **Customize appearance**: Each section has its own color, symbol, prefix, and suffix that can be customized

## Recent Additions

Based on the changelog, some recently added sections include:

- Gleam (v4.17.0)
- Red (v4.15.0)
- Git commit (v4.16.0)
- Lua (v4.5.0)
- Dart (v4.6.0)
- Crystal (v4.5.0)
- Deno (v4.5.0)

Sources: [CHANGELOG.md:14-23](), [CHANGELOG.md:49-50](), [CHANGELOG.md:269-270](), [CHANGELOG.md:292-293]()

## Example Section Implementation

To understand how sections work internally, here's a simplified view of the battery section implementation:

1. Configuration variables define appearance and behavior:
```
SPACESHIP_BATTERY_SHOW="true"
SPACESHIP_BATTERY_ASYNC="true"
SPACESHIP_BATTERY_SYMBOL_CHARGING="⇡"
```

2. The section function checks conditions and formats output:
```
spaceship_battery() {
  [[ $SPACESHIP_BATTERY_SHOW == false ]] && return
  
  # Check battery status
  # Format output
  
  spaceship::section \
    --color "$battery_color" \
    --prefix "$SPACESHIP_BATTERY_PREFIX" \
    --suffix "$SPACESHIP_BATTERY_SUFFIX" \
    --symbol "$battery_symbol" \
    "$battery_percent%%"
}
```

Sources: [sections/battery.zsh:18-108]()

By understanding the built-in sections and their configuration options, you can create a highly customized and informative prompt that provides the information you need at a glance.

---

