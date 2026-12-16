<!-- source: DeepWiki mcp.deepwiki.com · repo vmallet/ida-plugins · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data.js](data.js)
- [index.html](index.html)

</details>



## Purpose and Scope

The ida-plugins repository is an interactive catalog system for IDA Pro plugins that provides dual presentation interfaces: a dynamic, searchable web application and a static documentation format. The system manages metadata for 618 plugins with features including filtering, sorting, statistics, and community-driven maintenance through GitHub workflows.

This document covers the overall system architecture, data flow, and component relationships. For detailed information about the plugin data structure and schema, see [Plugin Data Structure](#2.1). For build tool specifics, see [Build and Processing Tools](#4).

## System Architecture

The system implements a **dual-interface architecture** where a single data source (`tabledata`) serves both interactive and static presentation needs.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        tabledata["tabledata<br/>(data.js:1)"]
    end
    
    subgraph "Interactive Frontend"
        indexhtml["index.html"]
        mainjs["main.js"]
        tabulator["Tabulator Library"]
    end
    
    subgraph "Static Documentation"
        readmemd["README.md"]
        template["README-template.md"]
    end
    
    subgraph "Build Tools"
        jsstore["jsstore.py"]
        genreadme["gen_readme.py"]
        readmetojs["readme_to_js.py"]
    end
    
    tabledata --> mainjs
    tabledata --> genreadme
    template --> genreadme
    genreadme --> readmemd
    readmemd --> readmetojs
    readmetojs --> tabledata
    
    indexhtml --> mainjs
    mainjs --> tabulator
    jsstore --> genreadme
    jsstore --> readmetojs
```

**Data Flow and Processing Pipeline**

The system processes plugin information through multiple transformation stages, enabling bidirectional conversion between JavaScript and Markdown formats.

```mermaid
flowchart LR
    subgraph "Input"
        community["Community<br/>Contributions"]
        manual["Manual<br/>Updates"]
    end
    
    subgraph "Core Data"
        tabledata_var["tabledata variable<br/>(data.js:1)"]
    end
    
    subgraph "Processing"
        jsstore_load["jsstore.load()<br/>(jsstore.py)"]
        template_engine["Template Processing<br/>(gen_readme.py)"]
        markdown_parser["Markdown Parser<br/>(readme_to_js.py)"]
    end
    
    subgraph "Output Interfaces"
        web_app["Interactive Web App<br/>(index.html + main.js)"]
        static_doc["Static Documentation<br/>(README.md)"]
    end
    
    community --> tabledata_var
    manual --> tabledata_var
    tabledata_var --> jsstore_load
    jsstore_load --> template_engine
    template_engine --> static_doc
    static_doc --> markdown_parser
    markdown_parser --> tabledata_var
    tabledata_var --> web_app
```

Sources: [data.js:1-1700](), [index.html:1-201](), [main.js](), [gen_readme.py](), [readme_to_js.py](), [jsstore.py]()

## Data Management System

The system centers around a JavaScript array called `tabledata` that contains plugin metadata objects. Each plugin entry includes properties for name, URL, source language, categories, last update date, IDA version compatibility, and description.

```mermaid
graph TB
    subgraph "Data Storage"
        tabledata_array["tabledata[]<br/>(data.js:1)"]
    end
    
    subgraph "Data Processing"
        jsstore_class["jsstore.py<br/>load()/save() methods"]
        demjson_lib["demjson library<br/>JS parsing"]
    end
    
    subgraph "Data Validation"
        schema_validation["Plugin Schema<br/>Validation"]
        metadata_checks["Metadata<br/>Consistency"]
    end
    
    tabledata_array --> jsstore_class
    jsstore_class --> demjson_lib
    jsstore_class --> schema_validation
    schema_validation --> metadata_checks
```

The `jsstore.py` utility provides the bridge between JavaScript and Python environments, enabling automated processing while maintaining data integrity. It uses the `demjson` library for robust JavaScript object parsing.

Sources: [data.js:1-1700](), [jsstore.py]()

## User Interface Layer

### Interactive Web Application

The frontend uses the Tabulator library to provide advanced table functionality including real-time filtering, sorting, and statistics calculation.

```mermaid
graph TB
    subgraph "UI Components"
        filter_controls["Filter Controls<br/>(index.html:98-177)"]
        stats_display["Statistics Display<br/>(index.html:180-188)"]
        plugin_table["Plugin Table<br/>(index.html:190)"]
    end
    
    subgraph "JavaScript Logic"
        main_js["main.js<br/>Application Logic"]
        tabulator_init["Tabulator Initialization"]
        event_handlers["Event Handlers"]
    end
    
    subgraph "External Libraries"
        tabulator_lib["tabulator.min.js"]
        jquery_lib["jquery-3.6.0.slim.min.js"]
        moment_lib["moment.min.js"]
    end
    
    filter_controls --> main_js
    stats_display --> main_js
    plugin_table --> tabulator_init
    main_js --> tabulator_lib
    main_js --> jquery_lib
    main_js --> moment_lib
    tabulator_init --> event_handlers
```

The system supports category-based filtering (debug, decomp, deobf, dev, int, loader, proc, trace, ui) and source language filtering (C++, Python) through checkbox controls.

Sources: [index.html:98-177](), [index.html:180-188](), [main.js]()

### Static Documentation Generation

The static documentation system uses a template-based approach to generate the final `README.md` from plugin data.

```mermaid
graph LR
    subgraph "Template System"
        readme_template["README-template.md"]
        placeholder_markers["Placeholder Markers"]
    end
    
    subgraph "Generation Process"
        gen_readme_script["gen_readme.py"]
        data_injection["Data Injection"]
        markdown_output["Markdown Output"]
    end
    
    readme_template --> gen_readme_script
    placeholder_markers --> data_injection
    gen_readme_script --> data_injection
    data_injection --> markdown_output
    markdown_output --> README_md["README.md<br/>(lines 14-1700)"]
```

The generation process maintains the dual-interface paradigm by ensuring both presentation methods display identical plugin information with appropriate formatting for each medium.

Sources: [README.md:1-1700](), [README-template.md](), [gen_readme.py]()

## Build and Deployment Pipeline

The system supports GitHub Pages deployment and includes automated workflows for maintaining consistency between data formats.

### Bidirectional Format Conversion

```mermaid
graph TB
    subgraph "JavaScript Format"
        js_tabledata["tabledata array<br/>(data.js)"]
    end
    
    subgraph "Markdown Format"
        md_plugin_list["Plugin List<br/>(README.md)"]
    end
    
    subgraph "Conversion Tools"
        js_to_md["gen_readme.py<br/>JS → Markdown"]
        md_to_js["readme_to_js.py<br/>Markdown → JS"]
        jsstore_bridge["jsstore.py<br/>Format Bridge"]
    end
    
    js_tabledata --> js_to_md
    js_to_md --> md_plugin_list
    md_plugin_list --> md_to_js
    md_to_js --> js_tabledata
    jsstore_bridge --> js_to_md
    jsstore_bridge --> md_to_js
```

This bidirectional capability enables flexible maintenance workflows where updates can be made in either format and synchronized to the other.

Sources: [gen_readme.py](), [readme_to_js.py](), [jsstore.py]()

## External Dependencies and Integration

The system integrates several external libraries and services:

- **Tabulator**: Interactive table functionality with sorting, filtering, and pagination
- **jQuery**: DOM manipulation and event handling
- **Moment.js**: Date formatting and manipulation
- **GitHub Pages**: Static hosting for the interactive interface
- **GitHub API**: Community contribution workflow through pull requests

The CSS theming system includes support for both light and dark modes using `prefers-color-scheme` media queries, with custom overrides for the midnight theme.

Sources: [index.html:6-8](), [index.html:68-80](), [index.html:192-196]()

---

