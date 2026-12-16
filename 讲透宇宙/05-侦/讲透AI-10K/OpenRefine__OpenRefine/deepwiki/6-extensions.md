<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · page 6 Extensions · fetched 2026-11-19 -->

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/pom.xml](benchmark/pom.xml)
- [extensions/database/pom.xml](extensions/database/pom.xml)
- [extensions/jython/module/MOD-INF/controller.js](extensions/jython/module/MOD-INF/controller.js)
- [extensions/jython/module/MOD-INF/module.properties](extensions/jython/module/MOD-INF/module.properties)
- [extensions/jython/pom.xml](extensions/jython/pom.xml)
- [extensions/pc-axis/pom.xml](extensions/pc-axis/pom.xml)
- [extensions/pom.xml](extensions/pom.xml)
- [main/pom.xml](main/pom.xml)
- [main/webapp/WEB-INF/butterfly.properties](main/webapp/WEB-INF/butterfly.properties)
- [main/webapp/WEB-INF/modules.properties](main/webapp/WEB-INF/modules.properties)
- [main/webapp/modules/core/MOD-INF/module.properties](main/webapp/modules/core/MOD-INF/module.properties)
- [packaging/pom.xml](packaging/pom.xml)
- [pom.xml](pom.xml)
- [server/pom.xml](server/pom.xml)

</details>



This document provides a high-level overview of OpenRefine's extension system and its bundled extensions. OpenRefine utilizes a modular architecture built on top of the Butterfly framework, enabling developers to plug in custom data importers, exporters, expression languages, and integration services without modifying core classes [main/webapp/WEB-INF/modules.properties:1-8]().

For deep technical details on specific child topics, refer to the following child pages:
- [Extension Architecture](#6.1)
- [Wikibase Extension](#6.2)
- [Database Extension](#6.3)
- [Other Extensions](#6.4)

---

## Extension System Overview

OpenRefine extensions reside inside the `extensions/` directory [pom.xml:64-67]() and are automatically discovered and initialized during application startup. Each extension package configures its module metadata through `module.properties` [extensions/jython/module/MOD-INF/module.properties:1-4]() and initializes its runtime hooks via `controller.js` [extensions/jython/module/MOD-INF/controller.js:34-52]().

Diagram: Extension Lifecycle and Configuration Integration
```mermaid
graph TB
    subgraph "Natural Language Space"
        ExtensionFolder["Extension Directory Folder"]
        ExtensionConfig["Extension Properties File"]
    end

    subgraph "Code Entity Space"
        ModINF["MOD-INF/"]
        PropFile["module.properties"]
        Controller["controller.js init()"]
        Servlet["com.google.refine.RefineServlet"]
    end

    ExtensionFolder --> ModINF
    ExtensionConfig --> PropFile
    ModINF --> Controller
    Controller --> Servlet
```
Sources: `extensions/jython/module/MOD-INF/module.properties`, `extensions/jython/module/MOD-INF/controller.js`, `main/webapp/WEB-INF/modules.properties`

For details on how extensions are structured, built via Maven, and registered with core registries, see [Extension Architecture](#6.1).

---

## Bundled Extensions Overview

OpenRefine bundles several primary extensions providing advanced reconciliation, database integration, alternative scripting engines, and statistical data import.

Diagram: Bundled Extension Implementations
```mermaid
graph LR
    subgraph "Natural Language Space"
        PythonLang["Python Expression Language"]
        DatabaseConn["SQL Database Connector"]
        StatisticalData["PC-Axis Statistical Importer"]
    end

    subgraph "Code Entity Space"
        JythonModule["extensions/jython/module/MOD-INF/controller.js"]
        DatabaseModule["extensions/database/pom.xml"]
        PCAxisModule["extensions/pc-axis/pom.xml"]
    end

    PythonLang --> JythonModule
    DatabaseConn --> DatabaseModule
    StatisticalData --> PCAxisModule
```
Sources: `extensions/jython/module/MOD-INF/controller.js`, `extensions/database/pom.xml`, `extensions/pc-axis/pom.xml`

### Wikibase Extension
The Wikibase extension adds schema alignment, quality assurance scrutinizers, edit batch processing, media uploads, and QuickStatements export capabilities targeting Wikidata and custom Wikibase installations. For details, see [Wikibase Extension](#6.2).
Sources: `extensions/pom.xml:20-26`

### Database Extension
The Database extension manages connections to SQL databases (MySQL, MariaDB, PostgreSQL, and SQLite) and provides dedicated import controllers, saved connection profiles, and database exporters [extensions/database/pom.xml:1-179](). For details, see [Database Extension](#6.3).
Sources: `extensions/database/pom.xml:1-179`

### Jython and PC-Axis Extensions
OpenRefine also bundles specialized integrations including the Jython extension for Python-based expression evaluation [extensions/jython/module/MOD-INF/controller.js:34-52]() and the PC-Axis importer for statistical datasets [extensions/pc-axis/pom.xml:1-94](). For details, see [Other Extensions](#6.4).
Sources: `extensions/jython/pom.xml:1-105`, `extensions/pc-axis/pom.xml:1-94`

---

