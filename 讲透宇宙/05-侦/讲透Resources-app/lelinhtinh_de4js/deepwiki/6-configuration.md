<!-- source: DeepWiki mcp.deepwiki.com · repo lelinhtinh/de4js · page 6 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_config.yml](_config.yml)
- [_data/methods.yml](_data/methods.yml)
- [_data/options.yml](_data/options.yml)
- [worker/format.js](worker/format.js)

</details>



This document covers all configuration mechanisms in the de4js system, including Jekyll site configuration, deobfuscation method definitions, processing options, and how these configurations flow through the application. For information about the build system configuration, see [Build System](#5.1). For development environment configuration, see [Development Environment](#5.2).

## Configuration Architecture

The de4js system uses a multi-layered configuration approach with Jekyll data files for runtime options and YAML configuration for site-level settings.

### Configuration File Hierarchy

```mermaid
graph TD
    SiteConfig["_config.yml<br/>Site & Build Configuration"]
    MethodsData["_data/methods.yml<br/>Deobfuscation Methods"]
    OptionsData["_data/options.yml<br/>Processing Options"]
    
    subgraph "Runtime Usage"
        MainJS["main.js<br/>UI Controller"]
        FormatWorker["worker/format.js<br/>Format Worker"]
        DecodeWorker["worker/decode.js<br/>Decode Worker"]
    end
    
    SiteConfig --> MainJS
    MethodsData --> MainJS
    OptionsData --> MainJS
    OptionsData --> FormatWorker
    MethodsData --> DecodeWorker
```

Sources: [_config.yml:1-33](), [_data/methods.yml:1-29](), [_data/options.yml:1-22](), [worker/format.js:12-63]()

## Site Configuration

The primary site configuration is managed through Jekyll's `_config.yml`, which defines metadata, theme settings, and build parameters.

### Core Site Metadata

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | de4js | Application identifier |
| `title` | de4js | Display title |
| `description` | JavaScript Deobfuscator and Unpacker | SEO description |
| `version` | 1.12.0 | Current version |
| `author` | Zzbaivong | Primary author |
| `baseurl` | /de4js | GitHub Pages path |

### Build Configuration

The Jekyll configuration includes several build-specific settings:

```yaml
# Theme and styling
theme: jekyll-theme-hacker
sass:
  style: compressed

# Analytics
google_analytics: UA-106940288-1

# Build exclusions
exclude: [
  "Gemfile", "Gemfile.lock", "node_modules",
  "package.json", "package-lock.json",
  "Dockerfile", "docker-compose.yml"
]
```

Sources: [_config.yml:1-33]()

## Deobfuscation Methods Configuration

The available deobfuscation methods are defined in `_data/methods.yml` as a list of key-value pairs that map internal method identifiers to user-facing display names.

### Method Registry

```mermaid
graph LR
    subgraph "Method Categories"
        BasicMethods["evalencode<br/>arrayencode<br/>obfuscatorio"]
        EncodingMethods["jsfuck<br/>jjencode<br/>aaencode<br/>urlencode"]
        PackerMethods["p_a_c_k_e_r<br/>javascriptobfuscator<br/>myobfuscate"]
        AdvancedMethods["wiseeval<br/>wisefunction<br/>cleansource"]
    end
    
    MethodsYML["_data/methods.yml"] --> BasicMethods
    MethodsYML --> EncodingMethods  
    MethodsYML --> PackerMethods
    MethodsYML --> AdvancedMethods
```

### Method Definitions

| Key | Display Name | Category |
|-----|--------------|----------|
| `evalencode` | Eval | Basic |
| `arrayencode` | Array | Basic |
| `obfuscatorio` | Obfuscator IO | Basic |
| `jsfuck` | JSFuck | Encoding |
| `jjencode` | JJencode | Encoding |
| `aaencode` | AAencode | Encoding |
| `urlencode` | URLencode | Encoding |
| `p_a_c_k_e_r` | Packer | Packer |
| `javascriptobfuscator` | JS Obfuscator | Packer |
| `wiseeval` | Wise Eval | Advanced |
| `cleansource` | Clean Source | Advanced |

Sources: [_data/methods.yml:1-29]()

## Processing Options Configuration

User interface options are defined in `_data/options.yml` with default states and display names.

### Option Definitions

| Key | Display Name | Default | Purpose |
|-----|--------------|---------|---------|
| `lineNumbers` | Line numbers | false | Show line numbers in output |
| `formatCode` | Format Code | true | Apply code beautification |
| `_unescape` | Unescape strings | false | Process escaped string literals |
| `methodChain` | Recover object-path | true | Reconstruct property access chains |
| `calc` | Execute expression | false | Evaluate mathematical expressions |
| `strMerge` | Merge strings | true | Combine string concatenations |
| `removeGrouping` | Remove grouping | false | Remove unnecessary parentheses |

### Option Usage Flow

```mermaid
graph TD
    OptionsYML["_data/options.yml<br/>Option Definitions"]
    UIControls["UI Checkboxes<br/>User Interface"]
    OptionsObject["options Object<br/>Runtime State"]
    
    subgraph "Worker Processing"
        FormatWorker["worker/format.js"]
        DecodeWorker["worker/decode.js"]
    end
    
    OptionsYML --> UIControls
    UIControls --> OptionsObject
    OptionsObject --> FormatWorker
    OptionsObject --> DecodeWorker
    
    subgraph "Format Worker Logic"
        FormatCodeCheck["options.formatCode<br/>Line 16"]
        LineNumbersCheck["options.lineNumbers<br/>Line 50"]
    end
    
    FormatWorker --> FormatCodeCheck
    FormatWorker --> LineNumbersCheck
```

Sources: [_data/options.yml:1-22](), [worker/format.js:16](), [worker/format.js:50]()

## Configuration Usage in Workers

The format worker demonstrates how configuration options control processing behavior.

### Format Code Option

The `formatCode` option controls whether code beautification is applied:

```javascript
if (!options.formatCode) {
  self.postMessage({
    result: source,
    highlight: true,
  });
  return;
}
```

When enabled, the worker imports and applies `js-beautify` with predefined settings [worker/format.js:28-33]().

### Line Numbers Option

The `lineNumbers` option controls output formatting in the syntax highlighting phase:

```javascript
if (options.lineNumbers) {
  source = source.split('\n');
  source = source.join('</code><code>');
  source = `<code>${source}</code>`;
}
```

Sources: [worker/format.js:16-22](), [worker/format.js:50-54]()

## Configuration Data Flow

```mermaid
graph TB
    subgraph "Configuration Sources"
        JekyllConfig["_config.yml<br/>Site Configuration"]
        MethodsConfig["_data/methods.yml<br/>Method Registry"]
        OptionsConfig["_data/options.yml<br/>Option Defaults"]
    end
    
    subgraph "Jekyll Processing"
        JekyllBuild["Jekyll Build Process"]
        DataAccess["{{ site.data }} Liquid Tags"]
    end
    
    subgraph "Client Runtime"
        UIGeneration["Dynamic UI Generation"]
        OptionState["Runtime Option State"]
        WorkerMessages["Worker Message Passing"]
    end
    
    subgraph "Processing Workers"
        FormatOptions["Format Worker Options"]
        DecodeOptions["Decode Worker Options"]
    end
    
    JekyllConfig --> JekyllBuild
    MethodsConfig --> DataAccess
    OptionsConfig --> DataAccess
    
    JekyllBuild --> UIGeneration
    DataAccess --> UIGeneration
    
    UIGeneration --> OptionState
    OptionState --> WorkerMessages
    
    WorkerMessages --> FormatOptions
    WorkerMessages --> DecodeOptions
```

Sources: [_config.yml:1-33](), [_data/methods.yml:1-29](), [_data/options.yml:1-22](), [worker/format.js:12-14]()

## Customization Guidelines

### Adding New Deobfuscation Methods

To add a new deobfuscation method:

1. Add an entry to `_data/methods.yml` with a unique key and display name
2. Implement the corresponding algorithm in the appropriate library file
3. Register the method in the decode worker's method dispatcher

### Modifying Processing Options

To add new processing options:

1. Define the option in `_data/options.yml` with key, name, and default state
2. Update the UI generation code to create corresponding form controls
3. Implement option handling in the relevant worker files
4. Update option passing between main thread and workers

### Site Configuration Changes

Site-level configuration changes in `_config.yml` require:

1. Updating the configuration file with new values
2. Rebuilding the Jekyll site to apply changes
3. Verifying that liquid template variables reference the correct configuration keys

Sources: [_data/methods.yml:1-29](), [_data/options.yml:1-22](), [_config.yml:1-33]()

---

