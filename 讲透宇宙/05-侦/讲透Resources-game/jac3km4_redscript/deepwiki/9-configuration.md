<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · page 9 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/dotfile/Cargo.toml](crates/dotfile/Cargo.toml)
- [crates/dotfile/src/lib.rs](crates/dotfile/src/lib.rs)

</details>



This document describes the REDscript configuration system, which manages project settings through `.redscript` configuration files. The system supports source root specification, code formatting preferences, and tool-specific configuration options. For information about CLI tool usage, see [CLI Tools](#3).

## Configuration File Overview

The REDscript toolchain uses TOML-formatted `.redscript` configuration files to manage project settings. The configuration system is implemented in the `redscript-dotfile` crate and provides a unified way to specify compilation sources, formatting preferences, and tool-specific options.

### Configuration Structure

```mermaid
graph TD
    DotfileStruct["Dotfile"] --> SourceRoots["source_roots: Vec&lt;String&gt;"]
    DotfileStruct --> FormatConfig["format: FormatConfig"]
    DotfileStruct --> ToolsConfig["tools: HashMap&lt;String, Value&gt;"]
    
    SourceRoots --> DefaultRoot["Default: ['.']"]
    SourceRoots --> TemplateExpansion["Environment Variable Templates"]
    
    FormatConfig --> IndentSetting["indent: Option&lt;u16&gt;"]
    FormatConfig --> MaxWidth["max_width: Option&lt;u16&gt;"]
    FormatConfig --> ChainLimits["Chain Limits"]
    
    ChainLimits --> MaxChainFields["max_chain_fields: Option&lt;u8&gt;"]
    ChainLimits --> MaxChainCalls["max_chain_calls: Option&lt;u8&gt;"]
    ChainLimits --> MaxChainOperators["max_chain_operators: Option&lt;u8&gt;"]
    ChainLimits --> MaxChainTotal["max_chain_total: Option&lt;u8&gt;"]
    
    ToolsConfig --> ToolSpecific["Tool-specific settings"]
```

Sources: [crates/dotfile/src/lib.rs:11-20](), [crates/dotfile/src/lib.rs:58-66]()

## Source Root Configuration

Source roots define the directories where REDscript source files are located. The system supports environment variable templating for dynamic path resolution.

### Source Root Resolution Process

```mermaid
flowchart TD
    ConfigFile[".redscript file"] --> ParseSourceRoots["Parse source_roots array"]
    ParseSourceRoots --> CheckTemplate["Check for template variables"]
    
    CheckTemplate -->|"Contains {VAR}"| TemplateProcess["Template processing"]
    CheckTemplate -->|"No templates"| DirectPath["Direct path usage"]
    
    TemplateProcess --> NormalizeSlashes["Normalize backslashes to forward slashes"]
    NormalizeSlashes --> ParseTemplate["Template::parse()"]
    ParseTemplate --> RenderTemplate["template.render() with env vars"]
    RenderTemplate --> PathBufConversion["Convert to PathBuf"]
    
    DirectPath --> PathBufConversion
    PathBufConversion --> ExpandedRoots["Vec&lt;PathBuf&gt; result"]
    
    subgraph "Template Variables"
        EnvVars["Environment Variables"]
        CargoManifest["{CARGO_MANIFEST_DIR}"]
        CustomVars["Custom variables"]
    end
    
    RenderTemplate --> EnvVars
```

The `expanded_source_roots()` method processes source root templates by:

1. Normalizing path separators from backslashes to forward slashes
2. Parsing templates using the `leon` template engine
3. Rendering templates with environment variable substitution
4. Converting results to `PathBuf` instances

Sources: [crates/dotfile/src/lib.rs:23-37](), [crates/dotfile/src/lib.rs:125-152]()

## Format Configuration

The `FormatConfig` structure controls code formatting behavior across the REDscript toolchain. All formatting options are optional, allowing selective customization.

### Format Configuration Options

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `indent` | `Option<u16>` | Number of spaces for indentation | Not specified |
| `max_width` | `Option<u16>` | Maximum line width before wrapping | Not specified |
| `max_chain_fields` | `Option<u8>` | Maximum chained field accesses | Not specified |
| `max_chain_calls` | `Option<u8>` | Maximum chained method calls | Not specified |
| `max_chain_operators` | `Option<u8>` | Maximum chained operators | Not specified |
| `max_chain_total` | `Option<u8>` | Maximum total chain length | Not specified |

Example format configuration:
```toml
[format]
indent = 4
max_width = 100
max_chain_fields = 3
max_chain_calls = 2
```

Sources: [crates/dotfile/src/lib.rs:58-66]()

## Configuration Loading

The configuration system provides automatic discovery and fallback mechanisms for loading `.redscript` files.

### Configuration Loading Flow

```mermaid
flowchart TD
    LoadRequest["load_or_default(path)"] --> BuildPath["path.join('.redscript')"]
    BuildPath --> AttemptRead["fs::read_to_string()"]
    
    AttemptRead -->|"Success"| ParseTOML["toml::from_str()"]
    AttemptRead -->|"NotFound error"| DefaultConfig["Return Dotfile::default()"]
    AttemptRead -->|"Other error"| PropagateError["Return Err(error)"]
    
    ParseTOML -->|"Success"| ReturnConfig["Return parsed Dotfile"]
    ParseTOML -->|"Parse error"| PropagateParseError["Return parse error"]
    
    DefaultConfig --> DefaultValues["Default source_roots: ['.']<br/>Default format: all None<br/>Empty tools map"]
```

The `load_or_default()` method handles configuration loading with these behaviors:

- **File found and valid**: Parses TOML content into `Dotfile` structure
- **File not found**: Returns default configuration with current directory as source root
- **File found but invalid**: Returns parsing error for user correction
- **I/O error**: Propagates the underlying filesystem error

Sources: [crates/dotfile/src/lib.rs:39-45](), [crates/dotfile/src/lib.rs:48-56]()

## Tool-Specific Configuration

The `tools` section provides extensible configuration for different REDscript tools and plugins. This allows tools to store custom settings within the same configuration file.

### Tools Configuration Structure

```mermaid
graph TD
    ToolsMap["tools: HashMap&lt;String, Value&gt;"] --> ToolEntry1["tools.scc"]
    ToolsMap --> ToolEntry2["tools.formatter"]
    ToolsMap --> ToolEntryN["tools.custom_tool"]
    
    ToolEntry1 --> SccSettings["SCC-specific settings"]
    ToolEntry2 --> FormatterExtensions["Extended formatter options"]
    ToolEntryN --> CustomSettings["Custom tool configuration"]
    
    subgraph "Value Types"
        TomlValue["TOML Value enum"]
        StringVal["String values"]
        TableVal["Nested tables"]
        ArrayVal["Array values"]
        NumberVal["Numeric values"]
    end
    
    SccSettings --> TomlValue
    FormatterExtensions --> TomlValue
    CustomSettings --> TomlValue
```

Example tools configuration:
```toml
[tools.whatever]
field = "value"

[tools.whatever.nested]
another_field = "another_value"
```

The tools configuration uses `toml::Value` to support arbitrary TOML structures, enabling flexible tool-specific settings without requiring schema changes to the core configuration system.

Sources: [crates/dotfile/src/lib.rs:19](), [crates/dotfile/src/lib.rs:98-122]()

## Integration with CLI Tools

The configuration system integrates with the CLI toolchain through the `redscript-dotfile` dependency, enabling tools to access project-specific settings.

### CLI Integration Dependencies

```mermaid
graph TD
    RedscriptCLI["redscript-cli"] --> DotfileDep["redscript-dotfile dependency"]
    SccCLI["scc-cli"] --> DotfileDep
    
    DotfileDep --> DotfileLib["Dotfile struct and methods"]
    DotfileLib --> ConfigLoading["Configuration loading"]
    DotfileLib --> SourceRootExpansion["Source root expansion"]
    DotfileLib --> FormatSettings["Format configuration"]
    
    ConfigLoading --> TOMLParsing["TOML parsing with serde"]
    SourceRootExpansion --> TemplateEngine["leon template engine"]
    
    subgraph "External Dependencies"
        SerdeToml["serde + toml crates"]
        LeonTemplate["leon crate"]
        HashbrownMap["hashbrown::HashMap"]
    end
    
    TOMLParsing --> SerdeToml
    TemplateEngine --> LeonTemplate
    DotfileLib --> HashbrownMap
```

The CLI tools use the dotfile system by:

1. Loading configuration from the current working directory or specified path
2. Accessing source roots for compilation input discovery
3. Applying format settings during code formatting operations
4. Reading tool-specific configuration for enhanced functionality

Sources: [crates/cli/Cargo.toml:11](), [crates/dotfile/Cargo.toml:7-12]()