<!-- source: DeepWiki mcp.deepwiki.com · repo tlaplus/tlaplus · page 4 TLA+ Toolbox · fetched 2026-11-19 -->

# TLA+ Toolbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [general/docs/changelogs/ch1_8_0.md](general/docs/changelogs/ch1_8_0.md)
- [general/docs/changelogs/gh-1_8_0.jq](general/docs/changelogs/gh-1_8_0.jq)
- [general/docs/done.txt](general/docs/done.txt)
- [general/docs/roadmap.txt](general/docs/roadmap.txt)
- [general/docs/todo.txt](general/docs/todo.txt)
- [pom.xml](pom.xml)
- [toolbox/org.lamport.tla.toolbox.doc/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.doc/META-INF/MANIFEST.MF)
- [toolbox/org.lamport.tla.toolbox.doc/pom.xml](toolbox/org.lamport.tla.toolbox.doc/pom.xml)
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml](toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml)
- [toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml](toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml)
- [toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip](toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip)
- [toolbox/org.lamport.tla.toolbox.p2repository/category.xml](toolbox/org.lamport.tla.toolbox.p2repository/category.xml)
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target](toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target)
- [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product](toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product)
- [toolbox/org.lamport.tla.toolbox.product.product/pom.xml](toolbox/org.lamport.tla.toolbox.product.product/pom.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/plugin.xml](toolbox/org.lamport.tla.toolbox.product.standalone/plugin.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java)
- [toolbox/org.lamport.tla.toolbox.product.uitest/pom.xml](toolbox/org.lamport.tla.toolbox.product.uitest/pom.xml)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java)
- [toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF)

</details>



The TLA+ Toolbox is an Integrated Development Environment (IDE) built on the Eclipse Rich Client Platform (RCP) designed to support the development, analysis, and verification of TLA+ specifications. It tightly integrates core TLA+ tools—namely, the SANY parser, TLC model checker, PlusCal algorithm translator, and TLATeX typesetter—into a cohesive and user-friendly interface.

This page provides a high-level overview of the Toolbox, its key architectural aspects, and main functional components. Detailed technical explanations and implementation specifics are available in dedicated child pages.

## Overview

The Toolbox simplifies TLA+ toolchain usage by embedding command-line tools within an Eclipse-based GUI, facilitating editing, model configuration, and execution flow management. The Toolbox codebase is structured as a Maven multi-module project located primarily in the `toolbox/` directory, which houses all IDE-specific components, while core tools TLC and SANY reside under `tlatools/` [pom.xml:30-68]().

The diagram below shows the interaction between the Toolbox and core TLA+ tools in code terms:

```mermaid
graph TD
    User["User"]
    ToolboxApp["org.lamport.tla.toolbox (Base)"]
    Editor["org.lamport.tla.toolbox.editor.basic"]
    TLCUI["org.lamport.tla.toolbox.tool.tlc.ui"]
    TLCCore["tlatools/org.lamport.tlatools (TLC core)"]
    SANY["tlatools/org.lamport.tlatools (SANY parser)"]
    PlusCal["toolbox/org.lamport.tla.toolbox.editor.basic/PlusCal translator"]

    User --> ToolboxApp
    ToolboxApp --> Editor
    ToolboxApp --> TLCUI
    TLCUI --> TLCCore
    Editor --> SANY
    Editor --> PlusCal
```

Sources:  
- `pom.xml:30-68`  
- `toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:4-44`  
- `general/docs/roadmap.txt:32-36`

## Toolbox Architecture

The Toolbox is built atop Eclipse RCP, leveraging its extensible plugin system, window management, and update infrastructure.

Key architectural highlights include:

- **Eclipse RCP Foundation:** The core application lifecycle and UI framework are managed through standard Eclipse RCP classes, notably `ApplicationWorkbenchWindowAdvisor` which configures the main window size, status line, and registers listeners for drag-and-drop support [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java:22-99]().  
- **Target Platform:** Dependencies and Eclipse bundle versions are pinned via the `TLAToolbox.target` target platform definition file. This file also declares inclusion of key third-party features like PDF4Eclipse and the JustJ JRE bundle to ensure a consistent runtime environment [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:3-53]().  
- **Welcome Screen:** The `ToolboxIntroPart` class implements a customized introductory screen displayed on startup, including branding and a deprecated maintenance warning to inform users of the Toolbox status [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java:81-255]().  
- **Automatic Updates:** Toolbox supports automatic update checking and installation using Eclipse's p2 update mechanism, configured through preference pages and update site URLs hosted by INRIA and GitHub [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:94-97]().  
- **Bundled JRE:** To ensure platform consistency, a Java Runtime Environment is bundled via the JustJ project, eliminating dependencies on user-installed JREs and simplifying launch configuration [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:49-50]().

For detailed architectural design, module interactions, and UI framework internals, see [Toolbox Architecture](#4.1).

Sources:  
- `toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java:22-99`  
- `toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:3-53`  
- `toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:94-97`  
- `toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java:81-255`

## TLA+ Editor

The TLA+ Editor is specialized for `.tla` files, providing rich editing capabilities tailored to the TLA+ language syntax and semantics.

Important features include:

- **Syntax Highlighting and Parsing:** Implemented as part of the `org.lamport.tla.toolbox.editor.basic` plugin, it leverages incremental parsing via the `ModuleParserLauncher` to underline syntax errors and manage parse state [pom.xml:40]().  
- **Navigation and Hyperlinks:** The `TLAHyperlinkDetector` enables navigation to definitions and operator declarations within modules and imported files, facilitating code comprehension and exploration [general/docs/roadmap.txt:140-142]().  
- **Open Declaration and Usage:** Actions like `OpenDeclarationAction` and `ShowUsesHandler` provide quick and contextual access to operator declarations and their usage locations within the project.  
- **Unicode Conversion:** The editor supports rendering of Unicode symbols, improving readability of mathematical operators in the spec files.  
- **PlusCal Integration:** The editor also integrates the PlusCal-to-TLA+ translator, providing syntax support and translation capabilities for embedded PlusCal algorithms [general/docs/roadmap.txt:123-125]().  

For comprehensive details on editor components, parsing, and customizations, see [TLA+ Editor](#4.2).

Sources:  
- `pom.xml:40`  
- `general/docs/roadmap.txt:140-142,123-125`

## Model Editor and Configuration

The Model Editor handles the creation and management of TLC "models," which instantiate and parameterize a TLA+ specification for model checking or simulation.

Key components include:

- **Multi-Page Interface:** The editor itself is composed of multiple pages—`MainModelPage`, `AdvancedModelPage`, and `ResultPage`—which collectively present model constants, TLC options, and verification results [general/docs/roadmap.txt:21-25]().  
- **Assignment Objects and Wizards:** The user can create and edit assignments such as constant instantiations and definition overrides. Wizards assist in constructing these assignments and validating their correctness before launching TLC.  
- **Validation:** Upon changes, the model editor triggers validation checks to ensure the model is consistent with the current spec and its constants have assigned values [general/docs/roadmap.txt:27-30]().  
- **Execution Integration:** TLC is launched as an external process encapsulated by `TLCProcessJob`, which manages lifecycle, output streaming, and error parsing [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java:1-1]().  

For in-depth discussion of model editing widgets, validation logic, and launch coordination, see [Model Editor and Configuration](#4.3).

Sources:  
- `general/docs/roadmap.txt:21-25,27-30`  
- `toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java:1-1`

## Specification Lifecycle Management

The Toolbox supports a managed lifecycle for TLA+ specifications, tracking their state from creation through parsing, checking, and execution.

Highlights:

- **Extension Point:** The `SpecLifecycleParticipant` interface provides hooks for components to respond to spec lifecycle events (open, close, parse) [general/docs/roadmap.txt:32-36]().  
- **Change Detection:** File changes are monitored using `IResourceDeltaVisitor`, which triggers reparsing and UI updates when the underlying spec files are modified externally [general/docs/roadmap.txt:40-42]().  
- **Status Reporting:** The `ParseStatusContributionItem` updates the workbench status bar to show parse success or failure, integrating with error markers and views [general/docs/roadmap.txt:46-48]().  
- **Preference Management:** Constants and preferences for the spec lifecycle and parsing process are defined by `IXPreferenceConstants`, ensuring consistent configuration and saved settings across sessions [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:42-42]().  

For comprehensive workflows and extension usage, see [Specification Lifecycle Management](#4.4).

Sources:  
- `general/docs/roadmap.txt:32-42,46-48`  
- `toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:42-42`

## Build and Release System

The Toolbox build and release infrastructure is based on a hybrid Maven + Tycho system that produces Eclipse plug-in products, with additional Ant scripts used for standalone tooling.

Architecture overview:

```mermaid
graph LR
    Maven["Apache Maven (with Tycho)"]
    ProductConfig["Product Configuration (standalone.product)"]
    P2Repo["P2 Update Repository"]
    PlatformZips["Platform ZIP Distributions (.zip, .tar.gz)"]
    
    Maven --> ProductConfig
    ProductConfig --> PlatformZips
    Maven --> P2Repo
```

- **Multi-Platform Support:** The build produces platform-specific binaries for Windows, Linux, and macOS, using Eclipse product export wizards and Tycho packaging [general/docs/microsoft-release.txt:99-104]().  
- **Automatic Signing and Notarization:** The CI pipeline executes signing of Windows and Linux binaries (using Comodo certificates) and macOS notarization for distribution security [pom.xml:147-171](), [general/docs/microsoft-release.txt:77-109]().  
- **Release Artifacts:** Packed archives and update-site p2 repositories are generated for public distribution through GitHub Releases and INRIA servers.  
- **Testing Integration:** Includes JUnit test suites and RCPTT UI tests executed via Maven and Ant to validate build health and UI functionality.

For extensive build details and instructions, see [Build and Release System](#5).

Sources:  
- `pom.xml:147-171`  
- `general/docs/microsoft-release.txt:77-109`  

---

This page provides a structured, conceptual view of the TLA+ Toolbox as an IDE and integrated environment. For focused deep dives, please consult the following child pages:

- [Toolbox Architecture](#4.1)  
- [TLA+ Editor](#4.2)  
- [Model Editor and Configuration](#4.3)  
- [Specification Lifecycle Management](#4.4)

---

