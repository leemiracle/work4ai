<!-- source: DeepWiki mcp.deepwiki.com · repo vmallet/ida-plugins · page 3 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.html](index.html)
- [main.js](main.js)

</details>



This document covers the dual presentation system that enables users to discover and explore the IDA Pro plugin catalog. The system provides both a static documentation interface and an interactive web interface, each serving different user needs and discovery patterns. For information about the underlying data structures that power these interfaces, see [Plugin Data Structure](#2.1). For details about the build tools that generate these interfaces, see [Build and Processing Tools](#4).

## Overview

The ida-plugins repository implements a sophisticated dual-interface architecture where users can access the same plugin catalog through two distinct presentation layers:

- **Static Documentation Interface**: Traditional README.md-based plugin listing embedded in the GitHub repository
- **Interactive Web Interface**: Dynamic GitHub Pages site with filtering, sorting, and real-time statistics

Both interfaces are generated from the same authoritative data source (`data.js`) but serve complementary user workflows and discovery patterns.

### User Interface Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        DataJS["data.js<br/>tabledata array<br/>618 plugin records"]
    end
    
    subgraph "Static Interface"
        README["README.md<br/>Static plugin list<br/>GitHub repository view"]
        Template["README-template.md<br/>Documentation template"]
    end
    
    subgraph "Interactive Interface"  
        IndexHTML["index.html<br/>Web page structure"]
        MainJS["main.js<br/>Tabulator configuration<br/>Filter logic"]
        TabulatorLib["Tabulator library<br/>Interactive table widget"]
    end
    
    subgraph "User Access Points"
        GitHubRepo["GitHub Repository<br/>vmallet/ida-plugins"]
        GitHubPages["GitHub Pages<br/>vmallet.github.io/ida-plugins"]
    end
    
    DataJS --> README
    DataJS --> MainJS
    Template --> README
    IndexHTML --> MainJS
    MainJS --> TabulatorLib
    
    README --> GitHubRepo
    IndexHTML --> GitHubPages
    MainJS --> GitHubPages
    TabulatorLib --> GitHubPages
    
    GitHubRepo -.->|"[Go to interactive list]"| GitHubPages
```

**Interface Cross-Referencing**
```mermaid
journey
    title Plugin Discovery User Journey
    section Repository Discovery
      Browse GitHub repo: 5: User
      Read static README: 4: User
      Find interactive link: 5: User
    section Interactive Exploration
      Access GitHub Pages: 5: User, System
      Apply filters: 5: User
      Sort by criteria: 4: User
      View real-time stats: 3: User
    section Plugin Selection
      Click plugin link: 5: User
      Visit external repository: 3: User, External
```

Sources: [README.md:1-13](), [index.html:85-87](), [main.js:2-19]()

## Interface Components and Data Flow

The two interfaces share a common data foundation but implement different presentation strategies optimized for their respective contexts.

### Data Binding Architecture

```mermaid
graph LR
    subgraph "Core Data"
        TableData["tabledata variable<br/>JavaScript array<br/>Plugin metadata objects"]
    end
    
    subgraph "Static Generation"
        GenReadme["gen_readme.py<br/>Template processor"]
        ReadmeOutput["README.md<br/>Markdown list format"]
    end
    
    subgraph "Interactive Loading"
        MainJSLoad["main.js:3<br/>data:tabledata"]
        TabulatorTable["Tabulator instance<br/>Dynamic table rendering"]
        FilterSystem["customFilter function<br/>Real-time filtering"]
    end
    
    TableData --> GenReadme
    TableData --> MainJSLoad
    GenReadme --> ReadmeOutput
    MainJSLoad --> TabulatorTable
    TabulatorTable --> FilterSystem
```

**Interactive Interface Component Hierarchy**
```mermaid
graph TB
    subgraph "HTML Structure"
        IndexHTML["index.html"]
        PageTitle["h1.title<br/>'The Interactive IDA Plugin List'"]
        FiltersDiv["div.section<br/>Filter controls"]
        StatsDiv["div#stats<br/>Real-time statistics"]
        TableDiv["div#plugin-table<br/>Tabulator container"]
    end
    
    subgraph "JavaScript Layer"
        MainJS["main.js"]
        TabulatorConfig["Tabulator configuration<br/>columns, formatters"]
        FilterArrays["src[], cats[]<br/>Active filter values"]
        UpdateFunctions["updateFilter()<br/>updateStats()"]
    end
    
    subgraph "External Libraries"
        TabulatorJS["tabulator.min.js<br/>Table rendering engine"]
        MomentJS["moment.min.js<br/>Date formatting"]
        JQuery["jquery-3.6.0.slim.min.js<br/>DOM manipulation"]
    end
    
    IndexHTML --> MainJS
    FiltersDiv --> FilterArrays
    TableDiv --> TabulatorConfig
    StatsDiv --> UpdateFunctions
    
    MainJS --> TabulatorJS
    MainJS --> MomentJS
    MainJS --> JQuery
```

Sources: [index.html:84-190](), [main.js:2-19](), [main.js:20-34]()

## Interface Feature Comparison

| Feature | Static Interface | Interactive Interface |
|---------|-----------------|----------------------|
| **Data Source** | `README.md` generated from `tabledata` | Direct `tabledata` consumption |
| **Filtering** | Browser text search only | Multi-dimensional filters |
| **Sorting** | Fixed alphabetical order | Dynamic column sorting |
| **Statistics** | Fixed count display | Real-time filtered statistics |
| **Updates** | Requires repository rebuild | Instant client-side updates |
| **Accessibility** | Full GitHub integration | Standalone web application |

### Static Interface Structure

The static interface presents plugins as a structured Markdown list within the repository's README.md file:

```mermaid
graph TB
    subgraph "README.md Structure"
        Header["# Interactive IDA Plugin List<br/>Repository introduction"]
        InteractiveLink["**[Go to interactive list]**<br/>Cross-reference to GitHub Pages"]
        ContributeSection["## Contribute!<br/>Community guidelines"]
        PluginSection["## Plugins<br/>618 plugins"]
        PluginEntries["* [plugin-name](url): description<br/>_Updated: date &nbsp;&nbsp; Language: lang_"]
    end
    
    subgraph "Template System"
        ReadmeTemplate["README-template.md<br/>Static content template"]
        GenReadmePy["gen_readme.py<br/>Plugin list injection"]
    end
    
    ReadmeTemplate --> Header
    ReadmeTemplate --> InteractiveLink
    ReadmeTemplate --> ContributeSection
    GenReadmePy --> PluginSection
    GenReadmePy --> PluginEntries
```

Sources: [README.md:1-18](), [README.md:13-16]()

### Interactive Interface Components

The interactive interface implements a sophisticated filtering and display system using modern web technologies:

**Filter System Architecture**
```mermaid
graph TB
    subgraph "Filter Controls"
        SrcCheckboxes["src_checkboxes[]<br/>#src-cpp, #src-py"]
        CatsCheckboxes["cats_checkboxes[]<br/>#cats-collab, #cats-debug, etc."]
    end
    
    subgraph "Filter Logic"
        GetCheckedValues["getCheckedValues()<br/>Extract selected values"]
        CustomFilter["customFilter(data)<br/>Row filtering logic"]
        UpdateFilter["updateFilter()<br/>Apply filters to table"]
    end
    
    subgraph "Table Response"
        SetFilter["table.setFilter(customFilter)"]
        DataFiltered["table.on('dataFiltered')<br/>Update statistics"]
        TableRedraw["table.redraw()<br/>Refresh display"]
    end
    
    SrcCheckboxes --> GetCheckedValues
    CatsCheckboxes --> GetCheckedValues
    GetCheckedValues --> UpdateFilter
    UpdateFilter --> CustomFilter
    CustomFilter --> SetFilter
    SetFilter --> DataFiltered
    DataFiltered --> TableRedraw
```

**Statistics System**
```mermaid
graph LR
    subgraph "Data Processing"
        BuildStats["buildStats(rows)<br/>Count languages/categories"]
        DefaultDict["DefaultDict class<br/>Auto-initializing counters"]
    end
    
    subgraph "Statistics Display"
        PluginCount["#plugin-count<br/>Total filtered plugins"]
        StatsLanguages["#stats-languages<br/>Language breakdown"]
        StatsCategories["#stats-categories<br/>Category breakdown"]
    end
    
    subgraph "Update Triggers"
        DataFilteredEvent["table.on('dataFiltered')<br/>Filter change event"]
        UpdateStatsCall["updateStats(rows)<br/>Refresh statistics"]
    end
    
    BuildStats --> DefaultDict
    DataFilteredEvent --> UpdateStatsCall
    UpdateStatsCall --> BuildStats
    BuildStats --> PluginCount
    BuildStats --> StatsLanguages  
    BuildStats --> StatsCategories
```

Sources: [main.js:20-55](), [main.js:121-146](), [main.js:168-175](), [index.html:98-177]()

---

