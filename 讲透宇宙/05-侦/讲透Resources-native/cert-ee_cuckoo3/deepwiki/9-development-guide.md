<!-- source: DeepWiki mcp.deepwiki.com · repo cert-ee/cuckoo3 · page 9 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [processing/cuckoo/processing/abtracts.py](processing/cuckoo/processing/abtracts.py)
- [processing/cuckoo/processing/cfgextr/__init__.py](processing/cuckoo/processing/cfgextr/__init__.py)
- [processing/cuckoo/processing/cfgextr/cfgextr.py](processing/cuckoo/processing/cfgextr/cfgextr.py)
- [processing/cuckoo/processing/cfgextr/emotet.py](processing/cuckoo/processing/cfgextr/emotet.py)
- [processing/cuckoo/processing/post/cfgextr.py](processing/cuckoo/processing/post/cfgextr.py)
- [processing/cuckoo/processing/signatures/pattern.py](processing/cuckoo/processing/signatures/pattern.py)
- [web/cuckoo/web/clientsrc/docs/ui-kit/list.md](web/cuckoo/web/clientsrc/docs/ui-kit/list.md)
- [web/cuckoo/web/clientsrc/sass/_box.sass](web/cuckoo/web/clientsrc/sass/_box.sass)
- [web/cuckoo/web/clientsrc/sass/_column.sass](web/cuckoo/web/clientsrc/sass/_column.sass)
- [web/cuckoo/web/clientsrc/sass/_form.sass](web/cuckoo/web/clientsrc/sass/_form.sass)
- [web/cuckoo/web/clientsrc/sass/_helpers.sass](web/cuckoo/web/clientsrc/sass/_helpers.sass)
- [web/cuckoo/web/clientsrc/sass/_list.sass](web/cuckoo/web/clientsrc/sass/_list.sass)
- [web/cuckoo/web/clientsrc/sass/_table.sass](web/cuckoo/web/clientsrc/sass/_table.sass)
- [web/cuckoo/web/clientsrc/sass/_typography.sass](web/cuckoo/web/clientsrc/sass/_typography.sass)
- [web/cuckoo/web/static/css/ui.css](web/cuckoo/web/static/css/ui.css)

</details>



This guide covers development practices, code organization, and extension points for contributors to Cuckoo3. It focuses on the codebase structure, development workflows, and how to extend core functionality through custom processors, extractors, and UI components.

For system configuration and deployment, see [Configuration](#5). For analysis pipeline internals, see [Analysis Pipeline Deep Dive](#6).

## Development Environment Setup

Cuckoo3 follows a modular package structure with multiple installable components. The development installation process uses the provided installation script to set up all packages in editable mode.

```mermaid
graph TD
    InstallScript["install.sh"] --> Dependencies["External Dependencies<br/>• peepdf<br/>• sflock<br/>• roach<br/>• httpreplay"]
    InstallScript --> Packages["Core Packages<br/>• common<br/>• processing<br/>• machineries<br/>• web<br/>• node<br/>• core"]
    Dependencies --> DevEnv["Development Environment"]
    Packages --> DevEnv
```

The installation script installs packages in a specific order to handle dependencies between components. Each package is installed in editable mode using `pip install -e`, allowing for live code changes during development.

**Sources:** [install.sh:1-26]()

## Web Interface Development

### UI Framework Architecture

Cuckoo3 includes a custom SASS-based UI framework that provides consistent styling and components across the web interface. The framework follows a modular approach with separate files for different UI concerns.

```mermaid
graph TD
    SassSource["SASS Source Files<br/>clientsrc/sass/"] --> Compilation["CSS Compilation"]
    Compilation --> UIStyles["ui.css<br/>Compiled Styles"]
    
    Components["UI Components<br/>• _table.sass<br/>• _form.sass<br/>• _box.sass<br/>• _list.sass<br/>• _typography.sass<br/>• _helpers.sass"] --> SassSource
    
    Variables["_var.sass<br/>Design System"] --> Components
    Documentation["UI Kit Docs<br/>clientsrc/docs/ui-kit/"] --> Components
```

The framework includes several key component categories:

| Component | File | Purpose |
|-----------|------|---------|
| Tables | `_table.sass` | Data display with sorting, striping, responsive features |
| Forms | `_form.sass` | Input controls, validation, inline fields |
| Layout | `_box.sass`, `_column.sass` | Container components, grid system |
| Typography | `_typography.sass` | Text styling, code blocks, error states |
| Lists | `_list.sass` | Various list presentations including tree diagrams |
| Utilities | `_helpers.sass` | Spacing, borders, visibility helpers |

**Sources:** [web/cuckoo/web/static/css/ui.css:1-50](), [web/cuckoo/web/clientsrc/sass/_table.sass:1-20](), [web/cuckoo/web/clientsrc/sass/_form.sass:1-30]()

### Component Development Patterns

The UI framework follows consistent patterns for component development:

```mermaid
graph LR
    BaseClass["Base Component Class"] --> Modifiers["Modifier Classes<br/>• .is-*<br/>• .has-*"]
    BaseClass --> States["State Classes<br/>• .is-active<br/>• .is-disabled"]
    BaseClass --> Responsive["Responsive Variants<br/>• Mobile breakpoints<br/>• Adaptive layouts"]
    
    DarkMode["Dark Mode Support<br/>+dark-mode mixin"] --> BaseClass
    ThemeVariables["Theme Variables<br/>$border, $background"] --> DarkMode
```

Components support theming through SASS mixins and variables, with automatic dark mode variants generated using the `+dark-mode` mixin pattern.

**Sources:** [web/cuckoo/web/clientsrc/sass/_helpers.sass:70-85](), [web/cuckoo/web/clientsrc/sass/_box.sass:40-50]()

## Processing Module Development

### Processor Architecture

The processing system follows an abstract base class pattern where custom processors extend the `Processor` class to implement specific analysis functionality.

```mermaid
graph TD
    ProcessorBase["Processor<br/>abtracts.py"] --> ProcessorImpl["Custom Processors<br/>• ProcMemCfgExtract<br/>• Other processors"]
    
    ProcessorContext["ProcessingContext<br/>• Task information<br/>• Logging interface<br/>• Signature tracker"] --> ProcessorImpl
    
    ProcessorImpl --> Lifecycle["Lifecycle Methods<br/>• init_once()<br/>• init()<br/>• start()<br/>• cleanup()"]
    
    ProcessorImpl --> PluginSystem["Plugin Discovery<br/>enumerate_plugins()"]
```

Key processor attributes and methods:

| Attribute/Method | Purpose |
|------------------|---------|
| `KEY` | Unique identifier for processor output |
| `ORDER` | Execution order relative to other processors |
| `PLATFORMS`, `CATEGORY` | Filtering criteria for processor activation |
| `init_once()` | Class-level initialization, plugin discovery |
| `start()` | Main processing logic |

**Sources:** [processing/cuckoo/processing/abtracts.py:5-42]()

### Configuration Extraction Framework

The configuration extraction system provides a specialized framework for extracting malware configurations from memory dumps.

```mermaid
graph TD
    ConfigExtractor["ConfigExtractor<br/>Base Class"] --> FamilyExtractors["Family-Specific Extractors<br/>• Emotet<br/>• Other families"]
    
    ConfigMemdump["ConfigMemdump<br/>Memory dump parser"] --> FamilyExtractors
    ExtractedConfig["ExtractedConfig<br/>Configuration container"] --> FamilyExtractors
    
    FamilyExtractors --> YaraRules["YARA Rules<br/>Pattern matching"]
    FamilyExtractors --> DataTypes["Data Types<br/>• C2<br/>• Key<br/>• ExtractedDataType"]
    
    ExtractedConfigTracker["ExtractedConfigTracker<br/>Aggregates configurations"] --> ProcessingResult["Processing Results"]
```

The extraction framework supports multiple data types for extracted configurations:

| Data Type | Purpose | Key Attributes |
|-----------|---------|----------------|
| `C2` | Command & control servers | `address`, `ip`, `port`, `domain` |
| `Key` | Cryptographic keys | `keytype`, `value` |
| `ExtractedDataType` | Base for custom types | `KEY`, `TYPE`, `to_dict()` |

**Sources:** [processing/cuckoo/processing/cfgextr/cfgextr.py:87-132](), [processing/cuckoo/processing/cfgextr/emotet.py:12-46]()

### Signature Pattern System

The signature system provides pattern matching capabilities for behavioral analysis using hyperscan for performance.

```mermaid
graph TD
    LoadedSignatures["LoadedSignatures<br/>Pattern management"] --> PatternTypes["Pattern Types<br/>• LoadedPattern<br/>• LoadedIndicatorPattern"]
    
    PatternTypes --> HyperscanDB["Hyperscan Database<br/>Compiled patterns"]
    PatternTypes --> TriggerSystem["Trigger System<br/>Pattern grouping"]
    
    TriggerSystem --> SafelistSystem["Safelist System<br/>False positive filtering"]
    TriggerSystem --> IndicatorSystem["Indicator System<br/>Reusable pattern groups"]
    
    YAMLSignatures["YAML Signature Files"] --> LoadedSignatures
```

The pattern system supports complex trigger logic with safelisting and indicator references for building sophisticated detection rules.

**Sources:** [processing/cuckoo/processing/signatures/pattern.py:33-71](), [processing/cuckoo/processing/signatures/pattern.py:253-310]()

## Core Abstractions and Extension Points

### Reporter System

The reporter system provides hooks for processing results at different stages of analysis.

```mermaid
graph TD
    ReporterBase["Reporter<br/>Base class"] --> StageHandlers["Stage Handlers<br/>• report_identification<br/>• report_pre_analysis<br/>• report_post_analysis"]
    
    ProcessingContext["ProcessingContext"] --> StageHandlers
    StageHandlers --> CustomReporters["Custom Reporters<br/>Result storage/forwarding"]
    
    CustomReporters --> ExternalSystems["External Systems<br/>• Elasticsearch<br/>• MISP<br/>• Custom APIs"]
```

Reporters can implement stage-specific handlers to process results at different points in the analysis pipeline.

**Sources:** [processing/cuckoo/processing/abtracts.py:43-91]()

### Event Processing System

The event processing framework handles behavioral events from analysis VMs through specialized consumers.

```mermaid
graph TD
    LogFileTranslator["LogFileTranslator<br/>Log file parsing"] --> EventStream["Normalized Events"]
    EventConsumer["EventConsumer<br/>Event processing"] --> EventStream
    
    EventStream --> ProcessingPipeline["Processing Pipeline<br/>• Filtering<br/>• Aggregation<br/>• Analysis"]
    
    ProcessingPipeline --> SignatureMatching["Signature Matching<br/>Pattern detection"]
    ProcessingPipeline --> BehaviorAnalysis["Behavior Analysis<br/>Activity correlation"]
```

Event consumers specify which event types they handle and implement the `use_event()` method to process individual events.

**Sources:** [processing/cuckoo/processing/abtracts.py:93-156]()

## Development Workflows

### Adding Custom Processors

1. Create a new processor class extending `Processor`
2. Implement required methods (`start()` at minimum)
3. Set class attributes (`KEY`, `ORDER`, etc.)
4. Add to appropriate package directory
5. Processor discovery happens automatically via plugin enumeration

### Extending the UI Framework

1. Create new SASS component files following naming conventions
2. Import into main stylesheet compilation
3. Follow modifier class patterns (`.is-*`, `.has-*`)
4. Include dark mode support using `+dark-mode` mixin
5. Document components in UI kit documentation

### Creating Configuration Extractors

1. Extend `ConfigExtractor` base class
2. Define `FAMILY` attribute and YARA rules
3. Implement `search()` method for pattern detection
4. Use `ExtractedConfig` to store results
5. Handle `UnexpectedDataError` for robust parsing

The modular architecture allows developers to extend functionality without modifying core components, following established patterns for plugin discovery and lifecycle management.

**Sources:** [processing/cuckoo/processing/post/cfgextr.py:21-28](), [processing/cuckoo/processing/cfgextr/emotet.py:47-66]()