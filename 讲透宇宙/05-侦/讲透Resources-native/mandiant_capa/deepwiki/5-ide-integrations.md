<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/capa · page 5 IDE Integrations · fetched 2026-11-16 -->

# IDE Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/ida/plugin/cache.py](capa/ida/plugin/cache.py)
- [capa/ida/plugin/form.py](capa/ida/plugin/form.py)
- [capa/ida/plugin/hooks.py](capa/ida/plugin/hooks.py)
- [capa/ida/plugin/item.py](capa/ida/plugin/item.py)
- [capa/ida/plugin/model.py](capa/ida/plugin/model.py)
- [capa/ida/plugin/proxy.py](capa/ida/plugin/proxy.py)
- [capa/ida/plugin/view.py](capa/ida/plugin/view.py)

</details>



This document provides an overview of the available IDE integrations for capa. These integrations enable analysts to use capa's capability detection directly within popular reverse engineering environments, enhancing the analysis workflow by combining capa's rule-based detection with the powerful feature sets of modern disassemblers.

## Overview

Capa offers integration with several popular reverse engineering platforms:

- IDA Pro (most feature-rich integration)
- Binary Ninja
- Ghidra

These integrations allow analysts to:
- Run capa analyses directly within their preferred IDE
- Navigate between detected capabilities and the corresponding code in the disassembly view
- Visualize matches in context of the binary
- Generate new capa rules based on selected functions or features (IDA Pro)

```mermaid
flowchart TD
    subgraph "IDE Integrations"
        idap["IDA Pro Plugin"]
        bnp["Binary Ninja Plugin"]
        ghp["Ghidra Plugin"]
    end
    
    subgraph "Core capa"
        engine["capa Engine"]
        rules["Rule System"]
        features["Feature Extraction"]
    end
    
    engine --- idap
    engine --- bnp
    engine --- ghp
    
    rules --- idap
    rules --- bnp
    rules --- ghp
    
    features --- idap
    features --- bnp
    features --- ghp
```

Sources: [capa/ida/plugin/form.py:183-1597](), [capa/ida/plugin/model.py:50-723]()

## Architecture Overview

IDE integrations follow a common pattern while adapting to each IDE's plugin interface:

```mermaid
classDiagram
    class FeatureExtractor {
        <<interface>>
        extract_features()
    }
    
    class ResultDocument {
        meta
        rules
        matches
    }
    
    class PluginInterface {
        <<interface>>
        analyze()
        display_results()
        navigate_to_match()
    }
    
    class IDESpecificAPI {
        <<interface>>
        get_functions()
        get_basic_blocks()
        get_instructions()
    }
    
    PluginInterface --> FeatureExtractor: uses
    PluginInterface --> ResultDocument: displays
    FeatureExtractor --> IDESpecificAPI: adapts to
```

The key components in each integration are:

1. **Feature Extractor**: Adapts to the IDE's API to extract features from the binary
2. **UI Components**: Custom interfaces for displaying and navigating results
3. **Plugin Entry Point**: Hooks into the IDE's plugin system
4. **Result Renderer**: Displays capa results in the IDE's interface

Sources: [capa/ida/plugin/form.py:183-1597](), [capa/ida/plugin/extractor.py](), [capa/ida/plugin/model.py:50-723]()

## IDA Pro Plugin

The IDA Pro plugin is the most mature integration, providing extensive capabilities for analysis and rule generation.

### Plugin Components

```mermaid
classDiagram
    class CapaExplorerForm {
        +OnCreate()
        +analyze_program()
        +load_capa_rules()
        +load_view_tabs()
        +render_capa_doc_statement_node()
    }
    
    class CapaExplorerDataModel {
        +reset()
        +clear()
        +render_capa_doc()
        +render_capa_doc_by_function()
        +render_capa_doc_by_program()
    }
    
    class CapaExplorerFeatureExtractor {
        +extract_global_features()
        +extract_file_features()
        +extract_function_features()
        +extract_basic_block_features()
        +extract_insn_features()
    }
    
    class CapaExplorerQtreeView {
        +reset_ui()
        +display_results()
        +navigate_to_match()
    }
    
    class CapaExplorerRulegenEditor {
        +update_preview()
        +load_features_from_yaml()
        +get_features()
    }
    
    class CapaExplorerRulegenPreview {
        +load_preview_meta()
        +reset_view()
    }
    
    class CapaExplorerRulegenFeatures {
        +filter_items_by_ea()
        +update_items()
    }
    
    class CapaExplorerIdaHooks {
        +hook()
        +unhook()
        +screen_ea_changed()
    }
    
    CapaExplorerForm --> CapaExplorerDataModel
    CapaExplorerForm --> CapaExplorerFeatureExtractor
    CapaExplorerForm --> CapaExplorerQtreeView
    CapaExplorerForm --> CapaExplorerRulegenEditor
    CapaExplorerForm --> CapaExplorerRulegenPreview
    CapaExplorerForm --> CapaExplorerRulegenFeatures
    CapaExplorerForm --> CapaExplorerIdaHooks
```

Sources: [capa/ida/plugin/form.py:183-234](), [capa/ida/plugin/model.py:50-60](), [capa/ida/plugin/view.py:178-811]()

### User Interface

The IDA Pro plugin provides a dual-tabbed interface:

```mermaid
flowchart TD
    subgraph "capa Explorer"
        tab["Tab Widget"]
        tab --> analysis["Program Analysis Tab"]
        tab --> rulegen["Rule Generator Tab"]
        
        analysis --> tree["Results Tree View"]
        analysis --> search["Search Bar"]
        analysis --> limit["Limit Results by Function"]
        analysis --> show["Show Results by Function"]
        
        rulegen --> features["Features List"]
        rulegen --> editor["Rule Editor"]
        rulegen --> preview["Rule Preview"]
        rulegen --> limit2["Limit Features by EA"]
        
        buttons["Button Controls"]
        buttons --> analyze["Analyze"]
        buttons --> reset["Reset"]
        buttons --> settings["Settings"]
        buttons --> save["Save"]
        
        status["Status Label"]
    end
```

Sources: [capa/ida/plugin/form.py:306-403](), [capa/ida/plugin/form.py:404-485]()

#### Program Analysis Tab

The Program Analysis tab displays capa rule matches in a hierarchical tree view. Users can:

- View capability detections organized by rule or by function
- Search for specific rule matches
- Limit results to the current function
- Navigate to the relevant code in the disassembly view
- Double-click matches to jump to their location in IDA

#### Rule Generator Tab

The Rule Generator tab allows users to create new capa rules based on selected functions. Users can:

- Select features from the current function
- Edit the rule structure
- Preview the generated YAML rule
- Save the rule for future use

Sources: [capa/ida/plugin/form.py:404-485](), [capa/ida/plugin/view.py:178-215](), [capa/ida/plugin/view.py:314-683]()

### Data Model

The data model is based on a hierarchical tree structure:

```mermaid
classDiagram
    class CapaExplorerDataModel {
        +COLUMN_INDEX_RULE_INFORMATION
        +COLUMN_INDEX_VIRTUAL_ADDRESS
        +COLUMN_INDEX_DETAILS
        +render_capa_doc()
        +render_capa_doc_match()
    }
    
    class CapaExplorerDataItem {
        +data()
        +parent()
        +child()
        +childCount()
        +isChecked()
    }
    
    class CapaExplorerRuleItem {
        +source
    }
    
    class CapaExplorerFunctionItem {
        +location
    }
    
    class CapaExplorerFeatureItem {
        +display
    }
    
    CapaExplorerDataItem <|-- CapaExplorerRuleItem
    CapaExplorerDataItem <|-- CapaExplorerFunctionItem
    CapaExplorerDataItem <|-- CapaExplorerFeatureItem
    CapaExplorerDataModel --> CapaExplorerDataItem
```

The model supports filtering and searching through proxy models:

- `CapaExplorerRangeProxyModel`: Filters results by address range
- `CapaExplorerSearchProxyModel`: Filters results by search term

Sources: [capa/ida/plugin/model.py:50-723](), [capa/ida/plugin/item.py:43-389](), [capa/ida/plugin/proxy.py:21-233]()

### Analysis Workflow

The typical workflow for using the IDA Pro plugin is:

1. Load a binary in IDA Pro
2. Launch the capa explorer plugin
3. Configure rule directory in settings (first-time use)
4. Click "Analyze" to run capa against the binary
5. Navigate through detected capabilities in the tree view
6. Optionally create new rules using the Rule Generator tab

Sources: [capa/ida/plugin/form.py:672-882](), [capa/ida/plugin/form.py:894-920]()

### Feature Extraction

The IDA Pro plugin extracts features using IDA's API through the `CapaExplorerFeatureExtractor` class. It extracts:

- Global features (file properties, etc.)
- File features
- Function features
- Basic block features
- Instruction features

The extracted features are then matched against capa rules to identify capabilities.

Sources: [capa/ida/plugin/form.py:739-744](), [capa/ida/plugin/form.py:775-788]()

### Rule Generation

The Rule Generator feature enables analysts to create new capa rules based on features extracted from a selected function:

```mermaid
flowchart TD
    select["Select Function"] --> extract["Extract Features"]
    extract --> display["Display Features in UI"]
    display --> select_features["Select Relevant Features"]
    select_features --> edit["Edit Rule Metadata"]
    edit --> preview["Preview YAML Rule"]
    preview --> save["Save Rule to File"]
```

Sources: [capa/ida/plugin/view.py:178-808](), [capa/ida/plugin/view.py:810-1056](), [capa/ida/plugin/form.py:404-485]()

### Caching

The plugin implements caching mechanisms to improve performance:

- `CapaRuleGenFeatureCache`: Caches extracted features for rule generation
- IDB caching: Stores analysis results in the IDA database for quick retrieval

Sources: [capa/ida/plugin/cache.py:30-236](), [capa/ida/plugin/form.py:690-726]()

## Binary Ninja Integration

The Binary Ninja integration provides capa functionality within the Binary Ninja environment. While less extensive than the IDA Pro plugin, it allows analysts to:

- Run capa analysis on binaries loaded in Binary Ninja
- View capabilities detected by capa
- Navigate to the corresponding code in Binary Ninja's view

Sources: Integration referenced in diagrams but details not in the provided code files.

## Ghidra Integration

The Ghidra integration allows using capa within the Ghidra software reverse engineering framework. Features include:

- Running capa analysis on binaries loaded in Ghidra
- Viewing capability results
- Navigating between capabilities and Ghidra's disassembly view

Sources: Integration referenced in diagrams but details not in the provided code files.

## Summary

Capa's IDE integrations significantly enhance its usability by embedding capability detection directly into the reverse engineering workflow. The IDA Pro plugin offers the most comprehensive integration with features for analysis, navigation, and rule generation, while the Binary Ninja and Ghidra integrations provide core functionality adapted to their respective environments.

These integrations allow analysts to leverage capa's capability detection without leaving their preferred reverse engineering environment, streamlining the analysis process and improving efficiency.

---

