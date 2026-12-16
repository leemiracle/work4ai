<!-- source: DeepWiki mcp.deepwiki.com · repo Superalgos/Superalgos · page 7 Documentation and Education · fetched 2026-11-12 -->

# Documentation and Education

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/Exports.code-workspace](.vscode/Exports.code-workspace)
- [Exports/Docs/ExportDocumentationApp.js](Exports/Docs/ExportDocumentationApp.js)
- [Exports/Docs/Scripts/DocumentationDesignSpace.js](Exports/Docs/Scripts/DocumentationDesignSpace.js)
- [Exports/Docs/Scripts/DocumentationExporter.js](Exports/Docs/Scripts/DocumentationExporter.js)
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js](Exports/Docs/Scripts/DocumentationGenerationUtilities.js)
- [Exports/Docs/Scripts/DocumentationPageGlobals.js](Exports/Docs/Scripts/DocumentationPageGlobals.js)
- [Exports/Docs/Scripts/Logger.js](Exports/Docs/Scripts/Logger.js)
- [Exports/Docs/Scripts/SchemaGeneration.js](Exports/Docs/Scripts/SchemaGeneration.js)
- [Exports/Docs/Scripts/SearchEngine.js](Exports/Docs/Scripts/SearchEngine.js)
- [Exports/Docs/css/docs-static.css](Exports/Docs/css/docs-static.css)
- [Exports/Docs/index_base.html](Exports/Docs/index_base.html)
- [Exports/Docs/js/action-scripts.js](Exports/Docs/js/action-scripts.js)
- [Exports/Docs/js/search.js](Exports/Docs/js/search.js)
- [Exports/Docs/site-index.json](Exports/Docs/site-index.json)
- [Platform/WebServer/css/docs.css](Platform/WebServer/css/docs.css)
- [Platform/WebServer/locales/en/translation.json](Platform/WebServer/locales/en/translation.json)
- [Projects/Education/UI/Spaces/Docs-Space/MainSearchPage.js](Projects/Education/UI/Spaces/Docs-Space/MainSearchPage.js)
- [Projects/Education/UI/Spaces/Docs-Space/NavigationElements.js](Projects/Education/UI/Spaces/Docs-Space/NavigationElements.js)
- [Projects/Education/UI/Spaces/Docs-Space/SearchEngine.js](Projects/Education/UI/Spaces/Docs-Space/SearchEngine.js)
- [Projects/Education/UI/Spaces/Docs-Space/SearchResultsPage.js](Projects/Education/UI/Spaces/Docs-Space/SearchResultsPage.js)
- [Projects/Foundations/Icons/Arrow/arrow-orange-down.png](Projects/Foundations/Icons/Arrow/arrow-orange-down.png)
- [Projects/Foundations/Schemas/App-Schema/scripts-library.json](Projects/Foundations/Schemas/App-Schema/scripts-library.json)
- [Projects/Foundations/Schemas/App-Schema/sensor-bot-instance.json](Projects/Foundations/Schemas/App-Schema/sensor-bot-instance.json)
- [Projects/Foundations/Schemas/App-Schema/shapes.json](Projects/Foundations/Schemas/App-Schema/shapes.json)
- [Projects/Foundations/Schemas/App-Schema/signals-provider.json](Projects/Foundations/Schemas/App-Schema/signals-provider.json)
- [Projects/Foundations/Schemas/App-Schema/signals-providers.json](Projects/Foundations/Schemas/App-Schema/signals-providers.json)
- [Projects/Foundations/Schemas/App-Schema/situation.json](Projects/Foundations/Schemas/App-Schema/situation.json)
- [Projects/Foundations/Schemas/App-Schema/target-size-in-base-asset.json](Projects/Foundations/Schemas/App-Schema/target-size-in-base-asset.json)
- [Projects/Foundations/Schemas/App-Schema/task-manager.json](Projects/Foundations/Schemas/App-Schema/task-manager.json)
- [Projects/Foundations/Schemas/App-Schema/task.json](Projects/Foundations/Schemas/App-Schema/task.json)
- [Projects/Foundations/Schemas/App-Schema/template-script.json](Projects/Foundations/Schemas/App-Schema/template-script.json)
- [Projects/Foundations/Schemas/App-Schema/testing-trading-tasks.json](Projects/Foundations/Schemas/App-Schema/testing-trading-tasks.json)
- [Projects/Foundations/Schemas/App-Schema/text.json](Projects/Foundations/Schemas/App-Schema/text.json)
- [Projects/Foundations/Schemas/App-Schema/time-frame.json](Projects/Foundations/Schemas/App-Schema/time-frame.json)
- [Projects/Foundations/Schemas/App-Schema/time-machine.json](Projects/Foundations/Schemas/App-Schema/time-machine.json)
- [Projects/Foundations/Schemas/App-Schema/time-range.json](Projects/Foundations/Schemas/App-Schema/time-range.json)
- [Projects/Foundations/Schemas/App-Schema/timeline-chart.json](Projects/Foundations/Schemas/App-Schema/timeline-chart.json)
- [Projects/Foundations/Schemas/App-Schema/trading-bot-instance.json](Projects/Foundations/Schemas/App-Schema/trading-bot-instance.json)
- [Projects/Foundations/Schemas/App-Schema/trading-mine-products.json](Projects/Foundations/Schemas/App-Schema/trading-mine-products.json)
- [Projects/Foundations/Schemas/App-Schema/trading-mine-tasks.json](Projects/Foundations/Schemas/App-Schema/trading-mine-tasks.json)
- [Projects/Foundations/Schemas/App-Schema/trading-mines-data.json](Projects/Foundations/Schemas/App-Schema/trading-mines-data.json)
- [Projects/Foundations/Schemas/App-Schema/trading-process-instance.json](Projects/Foundations/Schemas/App-Schema/trading-process-instance.json)
- [Projects/Foundations/Schemas/App-Schema/trading-session-reference.json](Projects/Foundations/Schemas/App-Schema/trading-session-reference.json)
- [Projects/Foundations/Schemas/App-Schema/trading.json](Projects/Foundations/Schemas/App-Schema/trading.json)
- [Projects/Foundations/Schemas/App-Schema/twitter-bot.json](Projects/Foundations/Schemas/App-Schema/twitter-bot.json)
- [Projects/Foundations/Schemas/App-Schema/user-account.json](Projects/Foundations/Schemas/App-Schema/user-account.json)
- [Projects/Foundations/Schemas/App-Schema/user-defined-parameters.json](Projects/Foundations/Schemas/App-Schema/user-defined-parameters.json)
- [Projects/Social-Trading/Icons/social-trading-bot-reference.png](Projects/Social-Trading/Icons/social-trading-bot-reference.png)
- [Projects/Social-Trading/Schemas/App-Schema/social-trading-bot-reference.json](Projects/Social-Trading/Schemas/App-Schema/social-trading-bot-reference.json)
- [export-docs.js](export-docs.js)

</details>



The Documentation and Education system in Superalgos provides robust infrastructure for generating, managing, and delivering technical documentation as well as educational materials. This system transforms schema definitions into structured, searchable, and stylized HTML documentation while supporting multi-language content, interactive tutorials, and educational resources.

For information about the tutorial system specifically, see [Tutorial and Workspace System](#7.2).

## Documentation System Architecture

The Documentation and Education system follows a well-defined architecture that processes schema definitions from various projects and transforms them into consumable documentation.

```mermaid
flowchart TD
    subgraph "Schema Definitions"
        AppSchema["App Schema"]
        DocsNodeSchema["Docs Node Schema"]
        DocsConceptSchema["Docs Concept Schema"]
        DocsTopicSchema["Docs Topic Schema"]
        DocsTutorialSchema["Docs Tutorial Schema"]
        DocsReviewSchema["Docs Review Schema"]
        DocsBookSchema["Docs Book Schema"]
    end

    subgraph "Generation Process"
        SchemaLoading["Schema Loading\nconvertProjectsToSchemas()"]
        DocExporter["Documentation Exporter\ndocumentationExporter"]
        HTMLRenderer["HTML Rendering\nrender()"]
        AssetHandling["Asset Handling\ncopyProjectAssets()"]
        SearchIndexing["Search Indexing\nsetUpSearchEngine()"]
    end

    subgraph "Output"
        HTMLDocs["HTML Documentation"]
        SearchIndex["Search Index Files"]
        Assets["Images & Icons"]
        CSS["Styling"]
        JS["JavaScript"]
    end

    SchemaDefinitions --> SchemaLoading
    SchemaLoading --> DocExporter
    DocExporter --> HTMLRenderer
    HTMLRenderer --> HTMLDocs
    DocExporter --> AssetHandling
    AssetHandling --> Assets
    SchemaLoading --> SearchIndexing
    SearchIndexing --> SearchIndex
    
    CSSFiles["CSS Files\ndocs.css, docs-static.css"] --> CSS
    JSFiles["JS Files\nsearch.js, action-scripts.js"] --> JS
    
    CSS --> HTMLDocs
    JS --> HTMLDocs
```

Sources:
- [export-docs.js:29-278]()
- [Exports/Docs/Scripts/DocumentationExporter.js:1-639]()
- [Exports/Docs/ExportDocumentationApp.js:1-87]()
- [Exports/Docs/Scripts/SchemaGeneration.js:1-54]()

## Schema to Document Transformation

The system utilizes various schema types to transform structured definitions into comprehensive documentation.

```mermaid
flowchart LR
    subgraph "SchemasByProject" 
        ProjectSchemas["Project Schemas Map"]
    end

    subgraph "SchemaTypes" 
        A["App-Schema"]
        N["Node"]
        C["Concept"]
        T["Topic"]
        TU["Tutorial"]
        R["Review"]
        B["Book"]
    end

    subgraph "DocumentationExporter"
        Initialize["initialize()"]
        Render["render()"]
        BuildHTML["buildHtmlPage()"]
        Write["write()"]
        Finalize["finalize()"]
    end

    ProjectSchemas --> Initialize
    SchemaTypes --> Initialize
    Initialize --> Render
    Render --> BuildHTML
    BuildHTML --> Write
    Write --> Finalize

    subgraph "Output Files" 
        HTML["HTML Pages"]
        Assets["Images & Icons"]
        IndexPages["Index Pages"]
    end

    Write --> HTML
    Write --> IndexPages
```

Sources:
- [Exports/Docs/Scripts/DocumentationExporter.js:46-648]()
- [Exports/Docs/ExportDocumentationApp.js:10-52]()
- [Exports/Docs/Scripts/SchemaGeneration.js:6-49]()

## Documentation Rendering Process

The system processes schema documents through a series of steps to generate HTML documentation with proper styling, navigation, and interactive elements.

### Rendering Components and Flow

```mermaid
sequenceDiagram
    participant ED as ExportDocumentation
    participant Schema as SchemaLoader
    participant Exporter as DocExporter
    participant DesignSpace as DesignSpace
    participant Utilities as DocUtilities
    participant Search as SearchEngine
    
    ED->>Schema: convertProjectsToSchemas()
    Schema-->>ED: Schema objects
    ED->>DesignSpace: initialize()
    DesignSpace-->>ED: Loaded icons
    
    loop For each project and category
        ED->>Exporter: initialize()
        ED->>Exporter: render()
        Exporter->>Schema: Get schema document
        Schema-->>Exporter: Schema document
        Exporter->>Exporter: buildHtmlPage()
        Exporter->>Utilities: addToolTips(), parseTable(), etc.
        Utilities-->>Exporter: Processed HTML content
        Exporter->>Exporter: add navigation & TOC
        Exporter-->>ED: Rendered document
        ED->>Exporter: write()
        Exporter-->>ED: File path
        ED->>Exporter: finalize()
    end
    
    ED->>DesignSpace: copyWebServerData()
    ED->>DesignSpace: copyCustomJsScripts()
    ED->>DesignSpace: copyCustomCssScripts()
    ED->>Search: setUpSearchEngine()
```

Sources:
- [Exports/Docs/Scripts/DocumentationExporter.js:46-190]()
- [export-docs.js:29-174]()
- [Exports/Docs/ExportDocumentationApp.js:10-44]()

### Page Structure Generation

When rendering documentation, each document is processed through multiple stages to create a complete HTML page with proper structure:

1. Initialization - Setting up the document object
2. Schema document retrieval - Getting the appropriate schema for the current document
3. HTML page building - Converting schema to HTML
4. Definition table addition - Adding definition and associated icons
5. Content generation - Processing paragraphs based on their style
6. Navigation elements - Adding topic/tutorial navigation if appropriate
7. Search functionality - Including search capability
8. Final HTML assembly and output

Sources:
- [Exports/Docs/Scripts/DocumentationExporter.js:67-102]()
- [Exports/Docs/Scripts/DocumentationExporter.js:190-577]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:1-189]()

## Design Elements and Assets Management

The documentation system handles icons, images, and other visual assets for inclusion in documentation pages. The `DocumentationDesignSpace` module manages these elements.

```mermaid
flowchart TD
    subgraph "Asset Management"
        Init["initialize()"]
        LoadIcons["retrieveIcons()"]
        BuildMap["buildIconByProjectAndTypeMap()"]
        CopyAssets["copyProjectAssets()"]
        CopyWebServer["copyWebServerData()"]
        CopyJS["copyCustomJsScripts()"]
        CopyCSS["copyCustomCssScripts()"]
        CopyFavicon["copyFavicon()"]
    end

    subgraph "Icon Retrieval"
        GetByName["getIconByProjectAndName()"]
        GetByType["getIconByProjectAndType()"]
        GetByExternal["getIconByExternalSource()"]
    end

    subgraph "Asset Storage"
        ProjectIcons["PROJECT_ICONS Map"]
        ByName["byName Map"]
        ByType["byType Map"]
    end

    Init --> LoadIcons
    LoadIcons --> BuildMap
    Init --> ProjectIcons
    ProjectIcons --> ByName
    ProjectIcons --> ByType
    
    GetByName --> ByName
    GetByType --> ByType
    GetByExternal --> ByName
    
    CopyAssets --> FileCopy["copyFile(), copyDir()"]
    CopyWebServer --> FileCopy
    CopyJS --> FileCopy
    CopyCSS --> FileCopy
    CopyFavicon --> FileCopy
```

Sources:
- [Exports/Docs/Scripts/DocumentationDesignSpace.js:11-298]()
- [export-docs.js:151-154]()

## Search Functionality

The Documentation and Education system includes a powerful search engine that indexes content and provides search capabilities across all documentation.

### Search Indexing and Query Process

```mermaid
flowchart TD
    subgraph "Search Engine Setup"
        InitSearch["setUpSearchEngine()"]
        ProcessSchemas["Process Schema Types"]
        ExtractText["extractTextContentFromSchemaDocs()"]
        WriteIndex["Write search.json files"]
        UpdateJS["updateSearchJsWithProjectFiles()"]
    end

    subgraph "Client-Side Search"
        FlexSearch["FlexSearch Document Index"]
        DocumentSearch["documentIndex.search()"]
        RenderResults["renderSearchResults()"]
        BuildHTML["buildHTML()"]
    end

    InitSearch --> ProcessSchemas
    ProcessSchemas --> ExtractText
    ExtractText --> WriteIndex
    WriteIndex --> UpdateJS
    
    FlexSearch --> DocumentSearch
    DocumentSearch --> RenderResults
    RenderResults --> BuildHTML
```

Sources:
- [Exports/Docs/Scripts/SearchEngine.js:1-123]()
- [Exports/Docs/js/search.js:1-313]()
- [Projects/Education/UI/Spaces/Docs-Space/SearchEngine.js:1-310]()
- [Projects/Education/UI/Spaces/Docs-Space/SearchResultsPage.js:1-182]()

## Multi-Language Support

The Documentation and Education system includes robust support for translations, allowing documentation to be presented in multiple languages.

```mermaid
flowchart TD
    subgraph "Translation Structure"
        Definition["Definition Object\n{text, translations[]}"]
        Paragraph["Paragraph Object\n{style, text, translations[]}"]
        Translation["Translation Object\n{language, text, updated}"]
    end

    subgraph "Language Processing"
        GetText["getTextBasedOnLanguage()"]
        SetText["setTextBasedOnLanguage()"]
        AddWarning["addWarningIfTranslationIsOutdated()"]
        ToggleLang["toggleTranlationGroups()"]
    end

    subgraph "UI Components"
        TransGroup["Translation Group <div>"]
        LangSelector["Language Selector"]
        TransOptions["Translation Options"]
    end

    Definition --> Translation
    Paragraph --> Translation
    
    GetText --> Definition
    GetText --> Paragraph
    SetText --> Definition
    SetText --> Paragraph
    AddWarning --> Translation
    
    TransGroup --> GetText
    LangSelector --> ToggleLang
    ToggleLang --> TransGroup
    TransOptions --> ToggleLang
```

Sources:
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js:127-198]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:10-24]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:141-170]()
- [Exports/Docs/js/action-scripts.js:15-68]()

## Command-Line Export Tool

The Documentation and Education system includes a command-line tool for exporting documentation, which is essential for generating static documentation websites.

The main export tool processes all projects and schema types to create a complete documentation website with search capability and styling.

```mermaid
flowchart TD
    EntryPoint["export-docs.js"]
    SetupEnv["Set up environment"]
    LoadProjects["Load project schemas"]
    InitDependencies["Initialize dependencies"]
    InitDesignSpace["Initialize design space"]
    ProcessProject["Process each project"]
    ProcessCategory["Process each category"]
    BuildIndex["Build index page"]
    SetupSearch["Set up search engine"]
    
    EntryPoint --> SetupEnv
    SetupEnv --> LoadProjects
    LoadProjects --> InitDependencies
    InitDependencies --> InitDesignSpace
    InitDesignSpace --> ProcessProject
    ProcessProject --> ProcessCategory
    ProcessCategory --> BuildIndex
    BuildIndex --> SetupSearch
    
    subgraph "Command Line Options"
        LocalDir["--local-directory (-l)"]
        RemoteDir["--remote-directory (-r)"]
        Bots["--bots (-b)"]
        SHTML["--sthml"]
    end
    
    LocalDir --> SetupEnv
    RemoteDir --> SetupEnv
    Bots --> SetupSearch
    SHTML --> ProcessCategory
```

Sources:
- [export-docs.js:1-278]()
- [Exports/Docs/ExportDocumentationApp.js:1-87]()

## HTML Structure and Styling

Documentation pages use a consistent HTML structure with CSS styling to provide a clean, readable interface for documentation content.

### HTML Structure

Each documentation page follows a consistent structure:

1. Document head with title and meta information
2. Navigation bar with search functionality
3. Content area with documentation content
4. Footer with links to community resources

The styling is primarily handled through several CSS files:

- `docs.css` - Main documentation styling
- `docs-static.css` - Static elements styling
- `main.css` - Base site styling
- `font-awasome.css` - Icon styling

Sources:
- [Platform/WebServer/css/docs.css:1-1100]()
- [Exports/Docs/css/docs-static.css:1-209]()
- [Exports/Docs/index_base.html:1-44]()
- [Exports/Docs/Scripts/DocumentationPageGlobals.js:55-134]()

## Documentation Integration with Platform

The Documentation and Education system is integrated with the broader Superalgos platform, providing context-specific documentation and educational resources.

```mermaid
flowchart TD
    subgraph "Platform Components"
        Node["Platform Nodes"]
        Workspace["Workspace"]
        DesignSpace["Design Space"]
        ChartingSpace["Charting Space"]
        DocsSpace["Docs Space"]
    end
    
    subgraph "Documentation System"
        SchemaDoc["Schema Documents"]
        HTMLDoc["HTML Documentation"]
        Search["Search Functionality"]
        Navigation["Navigation System"]
    end
    
    Node --> SchemaDoc
    SchemaDoc --> HTMLDoc
    HTMLDoc --> DocsSpace
    Search --> DocsSpace
    Navigation --> DocsSpace
    
    DocsSpace --> DesignSpace
    DocsSpace --> ChartingSpace
    DocsSpace --> Workspace
```

Sources:
- [Platform/WebServer/locales/en/translation.json:59-65]()
- [.vscode/Exports.code-workspace:1-36]()
- [Projects/Education/UI/Spaces/Docs-Space/NavigationElements.js:1-30]()

## Schema Document Structure

The Documentation and Education system relies on a well-structured schema system for organizing and presenting documentation content. Here's a breakdown of the schema types and their structure:

| Schema Type | Key | Purpose |
|-------------|-----|---------|
| App-Schema | appSchema | Defines platform nodes and UI components |
| Node | docsNodeSchema | Documentation for platform nodes |
| Concept | docsConceptSchema | Conceptual documentation |
| Topic | docsTopicSchema | Topic-based documentation collections |
| Tutorial | docsTutorialSchema | Step-by-step educational content |
| Review | docsReviewSchema | Documentation reviews |
| Book | docsBookSchema | Book-format documentation |

Each schema document contains:
- Type information
- Definition text
- Translation entries
- Paragraphs with styles for formatting
- Additional metadata (topic, tutorial, page numbers, etc.)

Sources:
- [Exports/Docs/Scripts/SchemaGeneration.js:6-49]()
- [Exports/Docs/Scripts/DocumentationExporter.js:1-43]()
- [Exports/Docs/Scripts/DocumentationGenerationUtilities.js:1-33]()

## Conclusion

The Documentation and Education system in Superalgos provides a comprehensive solution for creating, managing, and delivering technical documentation and educational content. Through its schema-based approach, multi-language support, and integration with the platform, it enables effective knowledge sharing and learning for users of all levels.

The modular architecture allows for extensibility and customization, while the command-line export tool enables static documentation generation for web deployment.

Sources:
- [export-docs.js:1-278]()
- [Exports/Docs/Scripts/DocumentationExporter.js:1-648]()
- [Exports/Docs/ExportDocumentationApp.js:1-87]()

---

