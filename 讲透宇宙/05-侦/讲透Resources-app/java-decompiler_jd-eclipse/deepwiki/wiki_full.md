# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [settings.gradle](settings.gradle)

</details>



JD-Eclipse is a Java decompiler plug-in for the Eclipse platform that allows developers to inspect Java source code for compiled `.class` files directly within the IDE, even when original source attachments are missing [README.md:1-13](). It integrates the `jd-core` decompilation library into Eclipse via custom editors, source mappers, and preference subsystems.

For details on end-user installation, feature configuration, and build distribution zips, see [Installation and Usage](#1.1). For an in-depth walkthrough of the workspace structure, multi-project Gradle configuration, and Eclipse project metadata, see [Repository Layout and Eclipse Project Metadata](#1.2).

## System Architecture and Code Mapping

The following diagram bridges the natural language concepts of JD-Eclipse components to their corresponding Eclipse plug-in subprojects and Java types within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Plugin["JD-Eclipse Plug-in"]
        Feature["Update Site Feature"]
        Site["Update Site Repository"]
        Editor["Decompiler Editor"]
        Mapper["Source Mapper"]
    end

    subgraph "Code Entity Space"
        SubPlugin["org.jd.ide.eclipse.plugin [settings.gradle:1-1]()"]
        SubFeature["org.jd.ide.eclipse.feature [settings.gradle:1-1]()"]
        SubSite["org.jd.ide.eclipse.site"]
        ClassEditor["JDClassFileEditor"]
        ClassMapper["JDSourceMapper"]
    end

    Plugin --> SubPlugin
    Feature --> SubFeature
    Site --> SubSite
    Editor --> ClassEditor
    Mapper --> ClassMapper
```

Sources: [settings.gradle:1](), [README.md:1-13]()

## Repository Layout and Subprojects

The repository is structured as a multi-project Gradle build composed of three core subprojects defined in `settings.gradle` [settings.gradle:1]():

- `org.jd.ide.eclipse.plugin`: The core OSGi plug-in bundle containing the Eclipse integration logic, UI editors, preference pages, and `jd-core` bindings.
- `org.jd.ide.eclipse.feature`: The Eclipse feature project grouping the plug-in bundle for distribution.
- `org.jd.ide.eclipse.site`: The update site project used to assemble the installable archive.

Additionally, non-code resources such as website imagery, icons, and distribution assets are located in the repository root and website directories [README.md:5-53]().

Sources: [settings.gradle:1](), [README.md:1-53]()

## Licensing and Attribution

JD-Eclipse is open-source software released under the GNU General Public License v3 (GPLv3) [README.md:47-48](), [LICENSE:1-3](). It relies upon the Java Decompiler ecosystem components including `JD-Core`, `JD-Common`, and `JD-Common-IDE` [NOTICE:1-7]().

Sources: [README.md:47-48](), [LICENSE:1-3](), [NOTICE:1-7]()

## Child Pages

- [Installation and Usage](#1.1) — End-user guide covering distribution archive generation, Eclipse installation, unsigned jar warnings, file associations, and uninstallation.
- [Repository Layout and Eclipse Project Metadata](#1.2) — Detailed breakdown of the multi-project structure, Gradle configuration, and Eclipse metadata files (`.project`, `.classpath`, `build.properties`).

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [org.jd.ide.eclipse.site/site.xml](org.jd.ide.eclipse.site/site.xml)
- [src/website/img/install_anyway.png](src/website/img/install_anyway.png)
- [src/website/img/jd-eclipse.png](src/website/img/jd-eclipse.png)

</details>



## Purpose and Scope

This document serves as the end-user and administrator guide for building, installing, configuring, and uninstalling the JD-Eclipse plug-in. JD-Eclipse integrates the JD-Core decompiler into the Eclipse platform, allowing developers to inspect Java bytecode as readable source code directly within the IDE. This guide covers local compilation via Gradle, feature deployment through Eclipse's update mechanism, security handling for unsigned OSGi bundles, editor file association rules, and clean uninstallation procedures.

Sources: [`README.md:1-13`](), [`org.jd.ide.eclipse.site/site.xml:1-7`]()

---

## Building the Distribution Zip

JD-Eclipse uses a Gradle-based build system to compile the source code, assemble the OSGi plug-in and feature projects, and package them into an installable Eclipse update site archive (`.zip`).

To build the distribution package from source:
1. Clone the repository and navigate to the root directory `[README.md:17-18]()`.
2. Execute the Gradle build wrapper command `[README.md:19-19]()`:
   ```bash
   ./gradlew build
   ```
3. The build process compiles the subprojects (`org.jd.ide.eclipse.plugin`, `org.jd.ide.eclipse.feature`, and `org.jd.ide.eclipse.site`) and generates the final update site archive at `build/distributions/jd-eclipse-x.y.z.zip` `[README.md:21-21]()`.

```mermaid
title "Gradle Distribution Build Pipeline"
graph TD
    Repo["GitHubRepository"] -->|Clone| RootDir["jd-eclipse"]
    RootDir -->|Execute| Wrapper["gradlew build"]
    Wrapper -->|Compile & Package| SiteProject["org.jd.ide.eclipse.site"]
    SiteProject -->|Generate ZIP| DistZip["build/distributions/jd-eclipse-x.y.z.zip"]

    subgraph "Build Artifacts"
        SiteProject
        DistZip
    end
```
Sources: [`README.md:15-21`](), [`org.jd.ide.eclipse.site/site.xml:1-7`]()

---

## Installing via Eclipse

Once the update site zip is built or obtained, it can be installed into an Eclipse IDE instance using the standard software installation workflow.

1. Launch **Eclipse** `[README.md:25-25]()`.
2. Navigate to the top menu and select **Help > Install New Software...** `[README.md:26-26]()`.
3. Drag and drop the generated `jd-eclipse-x.y.z.zip` file directly onto the Eclipse installation dialog window `[README.md:27-27]()`.
4. In the available software view, check **Java Decompiler Eclipse Plug-in** `[README.md:28-28]()`.
5. Click **Next** and accept the terms to proceed with the installation `[README.md:29-29]()`.

```mermaid
title "Eclipse Plug-in Installation Flow"
graph TD
    Start["Launch Eclipse"] --> Menu["Help > Install New Software"]
    Menu --> DragDrop["Drag and drop jd-eclipse-x.y.z.zip"]
    DragDrop --> SelectFeature["Select Java Decompiler Eclipse Plug-in"]
    SelectFeature --> UnsignedWarning["Handle Unsigned-Jar Warning"]
    UnsignedWarning --> Complete["Complete Installation & Restart"]
```
Sources: [`README.md:23-30`](), [`org.jd.ide.eclipse.site/site.xml:1-7`]()

---

## Unsigned-Jar Warning and Security Prompt

Because the `org.jd.ide.eclipse.plugin` bundle JAR is not cryptographically signed with a commercial certificate authority, Eclipse displays a security warning during the installation process `[README.md:30-30]()`.

- **Warning Dialog**: A security prompt appears stating that *"org.jd.ide.eclipse.plugin_x.y.z.jar is unsigned"* `[README.md:30-30]()`.
- **Resolution**: Click the **Install anyway** button to bypass the warning and allow Eclipse to load the unsigned bundle `[README.md:30-30]`.

Sources: [`README.md:30-32`](), [`src/website/img/install_anyway.png:1-18`]()

---

## File Associations Configuration

JD-Eclipse registers custom editors to handle compiled Java binaries. To ensure that classes without underlying source attachments are automatically routed to the decompiler, file associations must be verified:

1. Go to **Window > Preferences > General > Editors > File Associations** `[README.md:35-35]()`.
2. Verify the following bindings:
   - `*.class`: The default Eclipse **Class File Viewer** is selected by default `[README.md:36-36]()`.
   - `*.class without source`: The **JD Class File Viewer** is selected by default to trigger decompilation `[README.md:37-37]`.

Sources: [`README.md:34-38`]()

---

## Uninstallation Procedure

To completely remove JD-Eclipse from an Eclipse installation:

1. Open Eclipse and navigate to **Help > About Eclipse > Installation Details** `[README.md:43-43]()`.
2. Locate and select **JD-Eclipse Plug-in** from the installed software list `[README.md:44-44]()`.
3. Click the **Uninstall...** button and complete the wizard prompts, then restart Eclipse when requested `[README.md:45-45]()`.

Sources: [`README.md:42-46`]()

---

# Page: Repository Layout and Eclipse Project Metadata

# Repository Layout and Eclipse Project Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.project](.project)
- [org.jd.ide.eclipse.feature/.classpath](org.jd.ide.eclipse.feature/.classpath)
- [org.jd.ide.eclipse.feature/.project](org.jd.ide.eclipse.feature/.project)
- [org.jd.ide.eclipse.plugin/.classpath](org.jd.ide.eclipse.plugin/.classpath)
- [org.jd.ide.eclipse.plugin/.project](org.jd.ide.eclipse.plugin/.project)
- [org.jd.ide.eclipse.site/.project](org.jd.ide.eclipse.site/.project)
- [settings.gradle](settings.gradle)

</details>



This page provides a technical walkthrough of the `jd-eclipse` repository structure, root configurations, Gradle multi-project bindings, and Eclipse Plugin Development Environment (PDE) / Java Development Tools (JDT) metadata files (`.project` and `.classpath`) for the plugin, feature, and site projects, as well as version control rules defined in `.gitignore`.

---

## Root Project and Gradle Multi-Project Structure

The repository acts as a multi-project container for the JD-Eclipse decompiler integration. At the root level, `.project` defines the parent Eclipse project metadata container named `jd-eclipse` with empty build specs and natures [.project:1-9](). 

The Gradle build system coordinates the subprojects through `settings.gradle`, which explicitly includes the plug-in module and the feature module [settings.gradle:1](). 

```mermaid
graph TD
    RootProject["jd-eclipse (.project)"] --> SettingsGradle["settings.gradle"]
    SettingsGradle --> PluginProject["org.jd.ide.eclipse.plugin"]
    SettingsGradle --> FeatureProject["org.jd.ide.eclipse.feature"]
    RootProject -.-> SiteProject["jd.ide.eclipse.site"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: Project Structure and Gradle Integration linking root container to subprojects.*

Sources: [.project:1-9](), [settings.gradle:1](), [org.jd.ide.eclipse.site/.project:1-17]()

---

## Plug-in Project Metadata (`org.jd.ide.eclipse.plugin`)

The core functionality of JD-Eclipse resides in the `org.jd.ide.eclipse.plugin` directory. Eclipse recognizes this directory as a PDE plug-in project via its `.project` and `.classpath` configuration files.

### Project Description (`.project`)
The plug-in's `.project` file configures two primary project natures: `org.eclipse.pde.PluginNature` for OSGi/Eclipse bundle handling and `org.eclipse.jdt.core.javanature` for Java compilation [org.jd.ide.eclipse.plugin/.project:6-9](). Its build specification executes three builders in sequence:
1. `org.eclipse.jdt.core.javabuilder`: Compiles Java source files from `src/` [org.jd.ide.eclipse.plugin/.project:11-14]().
2. `org.eclipse.pde.ManifestBuilder`: Validates `MANIFEST.MF` and plugin dependencies [org.jd.ide.eclipse.plugin/.project:15-18]().
3. `org.eclipse.pde.SchemaBuilder`: Processes extension-point schema files [org.jd.ide.eclipse.plugin/.project:19-22]().

### Classpath Configuration (`.classpath`)
The `.classpath` file establishes the Java build path for the bundle [org.jd.ide.eclipse.plugin/.classpath:1-8]():
* `JavaSE-1.8` execution environment container [org.jd.ide.eclipse.plugin/.classpath:3]().
* PDE required plugins container (`org.eclipse.pde.core.requiredPlugins`) [org.jd.ide.eclipse.plugin/.classpath:4]().
* Source folder `src` [org.jd.ide.eclipse.plugin/.classpath:5]().
* Exported library reference to the bundled decompiler engine `lib/jd-core-1.0.7.jar` [org.jd.ide.eclipse.plugin/.classpath:6]().
* Output directory `bin` [org.jd.ide.eclipse.plugin/.classpath:7]().

```mermaid
graph TD
    PluginProjectMeta["org.jd.ide.eclipse.plugin/.project"] --> PluginNature["org.eclipse.pde.PluginNature"]
    PluginProjectMeta --> JavaNature["org.eclipse.jdt.core.javanature"]
    PluginProjectMeta --> ManifestBuilder["org.eclipse.pde.ManifestBuilder"]
    PluginProjectMeta --> SchemaBuilder["org.eclipse.pde.SchemaBuilder"]
    
    PluginClasspath["org.jd.ide.eclipse.plugin/.classpath"] --> JRE["JavaSE-1.8 JRE_CONTAINER"]
    PluginClasspath --> PDEPlugins["org.eclipse.pde.core.requiredPlugins"]
    PluginClasspath --> SrcDir["src path"]
    PluginClasspath --> LibJar["lib/jd-core-1.0.7.jar"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: PDE Nature and Builder Architecture for `org.jd.ide.eclipse.plugin`.*

Sources: [org.jd.ide.eclipse.plugin/.project:1-25](), [org.jd.ide.eclipse.plugin/.classpath:1-8]()

---

## Feature and Update Site Project Metadata

Packaging and distribution are handled by two additional Eclipse-specific projects: `org.jd.ide.eclipse.feature` and `org.jd.ide.eclipse.site`.

### Feature Project (`org.jd.ide.eclipse.feature`)
* **`.project`**: Defines the `org.eclipse.pde.FeatureNature` and `org.eclipse.jdt.core.javanature`, running `org.eclipse.pde.FeatureBuilder` alongside the Java builder [org.jd.ide.eclipse.feature/.project:1-21]().
* **`.classpath`**: Maps the standard JRE container and targets output to `bin` [org.jd.ide.eclipse.feature/.classpath:1-5]().

### Update Site Project (`org.jd.ide.eclipse.site`)
* **`.project`**: Registers the `org.eclipse.pde.UpdateSiteNature` paired with `org.eclipse.pde.UpdateSiteBuilder` to structure update site metadata (`site.xml`) [org.jd.ide.eclipse.site/.project:1-17]().

Sources: [org.jd.ide.eclipse.feature/.project:1-21](), [org.jd.ide.eclipse.feature/.classpath:1-5](), [org.jd.ide.eclipse.site/.project:1-17]()

---

## Version Control Exclusions (`.gitignore`)

The root `.gitignore` file enforces exclusion rules to keep build artifacts, IDE-specific local states, and compiled classes out of version control [.gitignore:1-26](). 

Key exclusion groups include:
* **Java & Build Outputs**: `*.class`, `*.jar`, `bin/`, `target/`, `build/` [.gitignore:2-3,10,18,22]().
* **Eclipse Metadata**: `.settings/` [.gitignore:9]().
* **Gradle Internal State**: `.gradle/`, while explicitly preserving wrapper scripts via `!gradle/wrapper/*` [.gitignore:21-23]().
* **Debugging and OS Artifacts**: `debug*`, `.DS_Store`, `*.bak` [.gitignore:6,14,26]().

Sources: [.gitignore:1-26]()

---

# Page: Plug-in Architecture

# Plug-In Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [org.jd.ide.eclipse.plugin/plugin.xml](org.jd.ide.eclipse.plugin/plugin.xml)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java)

</details>



The `org.jd.ide.eclipse.plugin` bundle serves as the core integration layer between the Eclipse platform and the `jd-core` decompilation library. It orchestrates the plug-in life cycle, registers custom file editors and extension points, hooks into Eclipse startup events, manages user preferences, and translates Eclipse runtime class loading requests into decompiled Java source code.

```mermaid
graph TD
    subgraph "Eclipse IDE"
        A["JavaDecompilerPlugin"] -->|Activates| B["SetupClassFileAssociationRunnable"]
        C["JDStartupClass"] -->|Early Startup| A
        D["JDClassFileEditor"] -->|Replaces/Extends| E["SourceMapper"]
    end
    subgraph "JD-Eclipse Core Components"
        E -->|Uses| F["JDSourceMapper"]
        F -->|Delegates to| G["jd-core Decompiler"]
        G -->|Renders via| H["StringBuilderPrinter"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:28-65`, `org.jd.ide.eclipse.plugin/plugin.xml:3-32`*

---

## Plug-in Lifecycle and Extension Points

The plug-in is initialized through the OSGi bundle activator `JavaDecompilerPlugin`, which manages plugin-level state, global identifiers (`PLUGIN_ID`, `VERSION_JD_ECLIPSE`, `VERSION_JD_CORE`), and preference constants [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:30-41](). During bundle startup (`start()`), it executes an asynchronous or synchronous UI runnable (`SetupClassFileAssociationRunnable`) to configure file editor associations for `.class` and `.class without source` extensions [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:58-65,85-127]().

Extensions are declared declaratively in `plugin.xml`, binding early startup routines, preference pages, preference initializers, and the custom class file editor [org.jd.ide.eclipse.plugin/plugin.xml:4-32](). 

For full technical details on bundle lifecycle states, activation triggers, and manifest wiring, see [Plug-in Lifecycle and Extension Points](#2.1).

*Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:28-127`, `org.jd.ide.eclipse.plugin/plugin.xml:3-32`*

---

## Decompilation Pipeline

When a user opens a compiled Java class file within Eclipse, the request flows through a specialized pipeline consisting of the editor layer, source mapping extensions, the `jd-core` decompiler engine, and source printers. 

```mermaid
graph LR
    subgraph "Code Entity Space"
        JC["JDClassFileEditor"] -->|Requests Source| SM["JDSourceMapper"]
        SM -->|Parses Bytecode| JD["jd-core Decompiler"]
        JD -->|Outputs Text| PR["StringBuilderPrinter"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `org.jd.ide.eclipse.plugin/plugin.xml:22-31`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:28-42`*

For detailed breakdowns of how classes are located, loaded, and transformed into human-readable source code, see [Decompilation Pipeline](#2.2).

*Sources: `org.jd.ide.eclipse.plugin/plugin.xml:22-31`*

---

## Preferences Subsystem

The plug-in maintains user-configurable options for decompilation behavior through Eclipse's preference store infrastructure. Defined directly within `JavaDecompilerPlugin`, these preference keys control features such as unicode character escaping (`PREF_ESCAPE_UNICODE_CHARACTERS`), line number realignment (`PREF_REALIGN_LINE_NUMBERS`), line number visibility (`PREF_SHOW_LINE_NUMBERS`), and metadata comments (`PREF_SHOW_METADATA`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:38-41]().

For detailed information on default values, preference initialization, and how the source mapper consumes these settings, see [Preferences Subsystem](#2.3).

*Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:37-42`*

---

# Page: Plug-in Lifecycle and Extension Points

# Plug-in Lifecycle and Extension Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [org.jd.ide.eclipse.plugin/META-INF/MANIFEST.MF](org.jd.ide.eclipse.plugin/META-INF/MANIFEST.MF)
- [org.jd.ide.eclipse.plugin/about.ini](org.jd.ide.eclipse.plugin/about.ini)
- [org.jd.ide.eclipse.plugin/plugin.xml](org.jd.ide.eclipse.plugin/plugin.xml)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/startup/JDStartupClass.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/startup/JDStartupClass.java)

</details>



## Purpose and Scope
This page details the structural wiring and lifecycle management of the `jd-eclipse` plug-in (`org.jd.ide.eclipse.plugin`). It examines how the `JavaDecompilerPlugin` OSGi activator handles bundle initialization and shutdown, how file associations are dynamically managed at startup via `SetupClassFileAssociationRunnable`, how `JDStartupClass` integrates with Eclipse's early startup mechanism, and how `plugin.xml` and `MANIFEST.MF` declare extension points for editors, preference pages, and initializers.

---

## 1. Plug-in Activator and Lifecycle (`JavaDecompilerPlugin`)

The main entry point for the plug-in's lifecycle is `org.jd.ide.eclipse.JavaDecompilerPlugin`, which extends Eclipse's `AbstractUIPlugin` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:28](). It manages the global plug-in singleton instance, defines core configuration constants, and coordinates bundle activation and deactivation phases.

### Constants and Configuration Keys
The activator defines identifiers, version strings, and preference store keys used throughout the plug-in:
* **Plugin and Editor Identifiers:** `PLUGIN_ID` (`"jd.ide.eclipse"`) and `EDITOR_ID` (`"jd.ide.eclipse.editors.JDClassFileEditor"`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:30-31]().
* **Version Metadata:** `VERSION_JD_ECLIPSE` (`"2.0.0"`) and `VERSION_JD_CORE` (`"1.0.7"`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:34-35]().
* **Preference Keys:** Constants mapping to user configurations such as `PREF_ESCAPE_UNICODE_CHARACTERS`, `PREF_REALIGN_LINE_NUMBERS`, `PREF_SHOW_LINE_NUMBERS`, and `PREF_SHOW_METADATA` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:38-41]().

### Lifecycle Hooks: `start` and `stop`
When the OSGi container activates the bundle, `start(BundleContext context)` is invoked [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:59](). It registers the shared plug-in instance and dispatches an asynchronous or synchronous SWT task to configure class file associations:
```java
@Override
public void start(BundleContext context) throws Exception {
    super.start(context);
    plugin = this;

    // Setup ".class" file associations
    Display.getDefault().syncExec(new SetupClassFileAssociationRunnable());
}
```
*[org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:58-65]*

Upon shutdown, `stop(BundleContext context)` saves current plug-in preferences and nullifies the singleton reference [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:70-75]().

```mermaid
graph TD
    A["OSGi Container"] -->|"start(BundleContext)"| B["JavaDecompilerPlugin.start()"]
    B --> C["Assign plugin = this"]
    C --> D["Display.getDefault().syncExec()"]
    D --> E["SetupClassFileAssociationRunnable.run()"]
    F["OSGi Container"] -->|"stop(BundleContext)"| G["JavaDecompilerPlugin.stop()"]
    G --> H["plugin.savePluginPreferences()"]
    H --> I["Assign plugin = null"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:58-75]*

---

## 2. Dynamic File Association Management

To ensure that the decompiler integrates smoothly with the Eclipse Workbench without permanently hijacking standard Eclipse JDT class file handling where source is present, `JavaDecompilerPlugin` utilizes an internal `SetupClassFileAssociationRunnable` class [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:85]().

### Association Logic Flow
1. Accesses the workbench `EditorRegistry` via `WorkbenchPlugin.getDefault().getEditorRegistry()` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:87]().
2. Scans file editor mappings for `class` and `class without source` extensions [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:94-102]().
3. Removes `JDClassFileEditor` from the standard `.class` extension mapping to allow the default Eclipse class file viewer to function normally when source is available [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:106-109]().
4. Assigns `JDClassFileEditor` as the default editor for the `class without source` extension [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:112]().
5. Restores the standard Eclipse class file editor (`JavaUI.ID_CF_EDITOR`) as the default for `.class` files, saving the updated registry associations [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:117-125]().

```mermaid
sequenceDiagram
    participant W as "Workbench"
    participant A as "JavaDecompilerPlugin"
    participant R as "SetupClassFileAssociationRunnable"
    participant ER as "EditorRegistry"
    
    W->>A: start(BundleContext)
    A->>R: syncExec(...)
    R->>ER: getEditorRegistry()
    ER-->>R: fileEditorMappings
    R->>ER: removeEditor(EDITOR_ID) on .class
    R->>ER: setDefaultEditor(.class without source, EDITOR_ID)
    R->>ER: setDefaultEditor(.class, JavaUI.ID_CF_EDITOR)
    R->>ER: saveAssociations()
```
*Sources: [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java:85-127]*

---

## 3. Plug-in Manifest and Extension Declarations

The plug-in's integration points with the Eclipse IDE are declared across `MANIFEST.MF` and `plugin.xml`.

### OSGi Bundle Configuration (`MANIFEST.MF`)
The bundle defines its runtime dependencies, exported packages, and embedded libraries:
* **Activator:** Declared via `Bundle-Activator: org.jd.ide.eclipse.JavaDecompilerPlugin` [org.jd.ide.eclipse.plugin/META-INF/MANIFEST.MF:16]().
* **Classpath:** Includes `lib/jd-core-1.0.7.jar` alongside the root classpath (`.`) [org.jd.ide.eclipse.plugin/META-INF/MANIFEST.MF:18]().
* **Required Bundles:** Depends on core Eclipse UI and JDT components including `org.eclipse.ui`, `org.eclipse.ui.editors`, `org.eclipse.jdt.ui`, and `org.eclipse.jdt.core` [org.jd.ide.eclipse.plugin/META-INF/MANIFEST.MF:7-14]().
* **Exported Packages:** Exposes packages for core decompiler utilities, editors, preferences, startup, loaders, and printers [org.jd.ide.eclipse.plugin/META-INF/MANIFEST.MF:19-25]().

### Extension Points (`plugin.xml`)
The `plugin.xml` file registers four primary extension points with the Eclipse platform:
1. **Startup Extension (`org.eclipse.ui.startup`):** Registers `org.jd.ide.eclipse.startup.JDStartupClass` for early workbench startup handling [org.jd.ide.eclipse.plugin/plugin.xml:4-7]().
2. **Preference Pages (`org.eclipse.ui.preferencePages`):** Adds the `Decompiler` preference page under the Java preference category, backed by `org.jd.ide.eclipse.preferences.PreferencePage` [org.jd.ide.eclipse.plugin/plugin.xml:8-16]().
3. **Preference Initializer (`org.eclipse.core.runtime.preferences`):** Registers `org.jd.ide.eclipse.preferences.PreferenceInitializer` to set default preference values [org.jd.ide.eclipse.plugin/plugin.xml:17-20]().
4. **Editors (`org.eclipse.ui.editors`):** Declares `org.jd.ide.eclipse.editors.JDClassFileEditor` with extension `class`, icon `icons/jd_16.png`, and display name `JD Class File Viewer` [org.jd.ide.eclipse.plugin/plugin.xml:21-32]().

```mermaid
graph TD
    subgraph Manifest ["MANIFEST.MF"]
        MF1["Bundle-Activator: JavaDecompilerPlugin"]
        MF2["Bundle-ClassPath: lib/jd-core-1.0.7.jar"]
    end

    subgraph PluginXML ["plugin.xml"]
        P1["org.eclipse.ui.startup -> JDStartupClass"]
        P2["org.eclipse.ui.preferencePages -> PreferencePage"]
        P3["org.eclipse.core.runtime.preferences -> PreferenceInitializer"]
        P4["org.eclipse.ui.editors -> JDClassFileEditor"]
    end

    Manifest --> PluginXML
```
*Sources: [org.jd.ide.eclipse.plugin/META-INF/MANIFEST.MF:1-25](), [org.jd.ide.eclipse.plugin/plugin.xml:1-33]*

---

## 4. Early Startup Hook (`JDStartupClass`)

`org.jd.ide.eclipse.startup.JDStartupClass` implements the Eclipse `IStartup` interface [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/startup/JDStartupClass.java:18](). 

```java
public class JDStartupClass implements IStartup {
	public void earlyStartup() {}
}
```
*[org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/startup/JDStartupClass.java:18-20]*

By implementing `IStartup` and declaring the `org.eclipse.ui.startup` extension in `plugin.xml`, `JDStartupClass` guarantees that the plug-in bundle is loaded and initialized early during workbench startup (if lazy loading policies permit or when explicit early activation is triggered), ensuring preference initializers and editor bindings are established before the user opens any class files.

```mermaid
graph TD
    A["Eclipse Workbench Initialization"] --> B["IStartup Extension Point"]
    B --> C["JDStartupClass.earlyStartup()"]
    C --> D["Bundle Activation & Context Setup"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: [org.jd.ide.eclipse.plugin/plugin.xml:4-7](), [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/startup/JDStartupClass.java:18-20]*

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java)

</details>



## Purpose and Scope
This page provides an overview of the decompilation pipeline within JD-Eclipse, which is responsible for intercepting class file viewing requests in Eclipse and rendering decompiled Java source code using the `jd-core` library. 

For technical details, see the child pages:
- [JDClassFileEditor and JDSourceMapper](#2.2.1)
- [Loaders and Printers](#2.2.2)

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:41-171`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:27-163`

---

## Pipeline Architecture Overview
When a user opens a `.class` file without an attached source in Eclipse, the standard Eclipse Class File Viewer is replaced by `JDClassFileEditor`. This editor initializes a `JDSourceMapper` instance to locate and decompile the bytecode via `jd-core`.

```mermaid
graph TD
    A["User opens .class file"] --> B["JDClassFileEditor"]
    B --> C["JDSourceMapper"]
    C --> D["jd-core Decompiler"]
    D --> E["Loaders and Printers"]
    E --> F["Rendered Source Output"]

    subgraph "Code Entity Space"
        B_CODE["JDClassFileEditor.doSetInput()"]
        C_CODE["JDSourceMapper.findSource()"]
        D_CODE["ClassFileToJavaSourceDecompiler"]
        E_CODE["ZipLoader / DirectoryLoader & LineNumberStringBuilderPrinter"]
    end
```
Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:58-75`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:52-83`

---

## Component Interaction
The following diagram maps the high-level system components to their concrete code entities in the plugin codebase:

```mermaid
graph LR
    subgraph "Editor Layer"
        Editor["JDClassFileEditor"]
        Mapper["JDSourceMapper"]
    end
    subgraph "Decompiler Layer"
        Decompiler["ClassFileToJavaSourceDecompiler"]
        LoaderAPI["Loader API"]
        PrinterAPI["Printer API"]
    end
    subgraph "Implementations"
        Zip["ZipLoader"]
        Dir["DirectoryLoader"]
        Printer["LineNumberStringBuilderPrinter"]
    end

    Editor -->|setupSourceMapper| Mapper
    Mapper -->|decompile| Decompiler
    Decompiler --> LoaderAPI
    Decompiler --> PrinterAPI
    LoaderAPI --> Zip
    LoaderAPI --> Dir
    PrinterAPI --> Printer
```
Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:95-151`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:91-162`

---

## 1. JDClassFileEditor and JDSourceMapper
`JDClassFileEditor` extends Eclipse's internal `ClassFileEditor` to override input handling (`[org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:58-75]()`). It cleans up default buffers and configures `JDSourceMapper` (`[org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:77-151]()`), which extends Eclipse's `SourceMapper` (`[org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:35-50]()`). 

For full details on the `findSource` fallback mechanism, decompile configuration options, and metadata footer generation, see [JDClassFileEditor and JDSourceMapper](#2.2.1).

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:41-171`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:27-163`

---

## 2. Loaders and Printers
To retrieve bytecode and render output, the decompilation process relies on `jd-core` SPI implementations (`[org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:104-126]()`). Classpath entries are traversed using `ZipLoader` for archives and `DirectoryLoader` for file systems, while `LineNumberStringBuilderPrinter` formats the resulting source code and handles line numbers.

For full details on loader implementations, source rendering, line-number realignment, and unicode escaping, see [Loaders and Printers](#2.2.2).

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:16-20`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:104-126`

---

# Page: JDClassFileEditor and JDSourceMapper

# JDClassFileEditor and JDSourceMapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java)

</details>



This leaf wiki page covers the implementation details of `JDClassFileEditor` and `JDSourceMapper` within the `org.jd.ide.eclipse.plugin` project. These classes replace Eclipse's native Class File Viewer and hook into the Eclipse Java Development Tools (JDT) source mapping infrastructure to drive the JD-Core decompilation pipeline.

---

## Purpose and Scope

When an end-user opens a `.class` file lacking attached source code in Eclipse, `JDClassFileEditor` intercepts the editor input lifecycle, sets up a custom `JDSourceMapper` instance, and cleans up standard JDT buffers. `JDSourceMapper` extends Eclipse's internal `SourceMapper` to locate class bytes, query the preference store for decompilation settings, delegate execution to `ClassFileToJavaSourceDecompiler`, configure loaders and printers, and optionally append a metadata footer containing file locations, compiler versions, and JD-Core version identifiers.

---

## 1. `JDClassFileEditor`: Replacing the Class File Viewer

`JDClassFileEditor` inherits from `org.eclipse.jdt.internal.ui.javaeditor.ClassFileEditor` and implements `IPropertyChangeListener` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:49](). It registers itself as a listener on the plug-in's preference store upon instantiation [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:50-55] and unregisters upon disposal [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:158-160].

### Editor Input Lifecycle and Buffer Cleanup

When an editor input is assigned via `doSetInput(IEditorInput input)`, the editor checks whether the input is an instance of `IFileEditorInput` or `IClassFileEditorInput` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:58-72]. It cleans up any existing JDT internal buffers and initializes the source mapper before delegating to `super.doSetInput(input)` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:74].

Buffer cleanup uses reflection to invoke `removeBuffer` on Eclipse's singleton `BufferManager`, preventing stale binary buffers from overriding decompiled output [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:77-92].

```mermaid
sequenceDiagram
    title "Editor Input and Source Mapper Setup"
    participant EclipseUI as "Eclipse UI"
    participant JDClassFileEditor as "JDClassFileEditor"
    participant BufferManager as "BufferManager"
    participant PackageFragmentRoot as "PackageFragmentRoot"
    participant JDSourceMapper as "JDSourceMapper"

    EclipseUI->>JDClassFileEditor: doSetInput(IEditorInput input)
    JDClassFileEditor->>JDClassFileEditor: cleanupBuffer(IClassFile file)
    JDClassFileEditor->>BufferManager: getBuffer(file)
    BufferManager-->>JDClassFileEditor: IBuffer buffer
    JDClassFileEditor->>BufferManager: removeBuffer(buffer) [reflection]
    JDClassFileEditor->>JDClassFileEditor: setupSourceMapper(IClassFile file)
    JDClassFileEditor->>PackageFragmentRoot: getPath() / getSourceAttachmentPath()
    PackageFragmentRoot-->>JDClassFileEditor: basePath, sourcePath, rootPath
    JDClassFileEditor->>JDSourceMapper: new JDSourceMapper(baseFile, sourcePath, sourceRootPath, options)
    PackageFragmentRoot->>PackageFragmentRoot: setSourceMapper(JDSourceMapper)
    JDClassFileEditor->>EclipseUI: super.doSetInput(input)
```
*Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java`*

---

## 2. `JDSourceMapper`: Source Resolution and Decompilation

`JDSourceMapper` extends `org.eclipse.jdt.internal.core.SourceMapper` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:35] to intercept calls requesting source code for binary types.

### `findSource` Fallback over `rootPaths`

When Eclipse requests source via `findSource(String javaSourcePath)`, `JDSourceMapper` inspects the parent container's `rootPaths` collection [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:54-67]:
1. If `rootPaths` is `null`, it falls back to `super.findSource(javaSourcePath)` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:58-59].
2. If `rootPaths` contains entries, it iterates over each path, prepending it to `javaSourcePath` until source is found [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:60-67].
3. If standard mapping fails and the path ends with `.java`, it extracts the internal type name and invokes `decompile(this.basePath.getAbsolutePath(), internalTypeName)` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:69-80].

### Configuration Options and Decompilation Flow

The `decompile` method retrieves user preferences from `JavaDecompilerPlugin` and sets up the appropriate loader (`ZipLoader` for `.jar`/`.zip` containers or `DirectoryLoader` for file system folders) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:91-118].

```mermaid
graph TD
    sublink["JDSourceMapper.findSource()"] --> checkNull{"rootPaths == null?"}
    checkNull -- Yes --> superFind["super.findSource(javaSourcePath)"]
    checkNull -- No --> iterRoots["Iterate rootPaths"]
    iterRoots --> prependPath["super.findSource(rootPath + / + javaSourcePath)"]
    
    superFind --> found{"Source Found?"}
    prependPath --> found
    
    found -- Yes --> returnSource["Return char[] source"]
    found -- No --> checkSuffix{"Ends with .java?"}
    
    checkSuffix -- Yes --> extractName["Extract internalTypeName"]
    extractName --> decompileCall["decompile(basePath, internalTypeName)"]
    decompileCall --> loadPrefs["Load Preferences: realign, unicode, lines, metadata"]
    loadPrefs --> initLoader{"base.isFile()?"}
    
    initLoader -- Yes --> zipLoader["ZipLoader(base)"]
    initLoader -- No --> dirLoader["DirectoryLoader(base)"]
    
    zipLoader --> runDecompile["DECOMPILER.decompile(loader, printer, internalTypeName, configuration)"]
    dirLoader --> runDecompile
    
    runDecompile --> appendMeta{"showMetaData == true?"}
    appendMeta -- Yes --> addMetadata["Append Location, Compiler Version, JD-Core Version"]
    appendMeta -- No --> returnChars["Return char[] from printer"]
    addMetadata --> returnChars
```
*Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java`*

---

## 3. Metadata Footer Generation

When `showMetaData` is enabled in preferences, `JDSourceMapper` appends a comment block to the end of the decompiled source buffer [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:131-159]. This footer includes:
- **Location**: Absolute path to the class file container or directory, with `\u` escape sequences sanitized to prevent parser errors [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:133-137].
- **Java Compiler Version**: Mapped major and minor class file version numbers (e.g., mapping major versions like `52` to Java `8`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:138-154].
- **JD-Core Version**: The underlying decompiler version string obtained from `JavaDecompilerPlugin.VERSION_JD_CORE` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:155-158].

---

## Summary of Key Classes

| Class Name | Package | Role |
| :--- | :--- | :--- |
| `JDClassFileEditor` | `org.jd.ide.eclipse.editors` | Replaces Eclipse `ClassFileEditor`, manages buffer lifecycle, and instantiates `JDSourceMapper` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:31-49]. |
| `JDSourceMapper` | `org.jd.ide.eclipse.editors` | Extends JDT `SourceMapper` to handle class file fallback search, preference configuration, and JD-Core invocation [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:35]. |
| `ClassFileToJavaSourceDecompiler` | `org.jd.core.v1` | Core JD library decompiler engine invoked by `JDSourceMapper` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:40]. |
| `LineNumberStringBuilderPrinter` | `org.jd.ide.eclipse.util.printer` | Printer implementation receiving token streams and formatting lines [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:44]. |

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java`

---

# Page: Loaders and Printers

# Loaders and Printers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java)

</details>



This section details the implementations of `jd-core`'s `Loader` and `Printer` APIs within JD-Eclipse. These components form the boundary between Eclipse's classpath representations (ZIP/JAR archives and directories) and `jd-core`'s decompilation pipeline, as well as the mechanism for rendering decompiled tokens into formatted Java source strings with optional line numbers, unicode escaping, and line realignment.

---

## Classpath Loaders (`ZipLoader` and `DirectoryLoader`)

`jd-core` defines a lightweight `Loader` interface to retrieve raw byte arrays of `.class` files using internal type names (e.g., `java/lang/String`). JD-Eclipse provides two concrete implementations located in `org.jd.ide.eclipse.util.loader`: `DirectoryLoader` and `ZipLoader`.

### `DirectoryLoader`
`DirectoryLoader` resolves internal type names against a file system directory root. 
- **Initialization:** Accepts a `File` root directory [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java:21-23]().
- **Existence Check (`canLoad`):** Verifies if `new File(root, internalName + ".class")` exists on disk [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java:44-47]().
- **Loading (`load`):** Opens a `FileInputStream` on the resolved `.class` file, streams its contents into a `ByteArrayOutputStream`, and returns the raw `byte[]` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java:26-42]().

### `ZipLoader`
`ZipLoader` loads and caches entries from ZIP or JAR archives.
- **Initialization:** Reads the entire ZIP input stream upon construction, iterating through `ZipEntry` items and storing non-directory entries into a internal `HashMap<String, byte[]>` keyed by zip entry names [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java:21-50]().
- **Existence Check (`canLoad`):** Queries the in-memory map using `internalName + ".class"` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java:57-60]().
- **Loading (`load`):** Retrieves the pre-cached byte array directly from the map [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java:52-55]().

### Diagram: Loader Architecture and Flow

```mermaid
graph TD
    JDSourceMapper["JDSourceMapper"] -->|requests internalName| LoaderAPI["org.jd.core.v1.api.loader.Loader"]
    LoaderAPI -->|implemented by| DirectoryLoader["DirectoryLoader"]
    LoaderAPI -->|implemented by| ZipLoader["ZipLoader"]
    
    DirectoryLoader -->|reads file system| FileSys["File System (.class)"]
    ZipLoader -->|parses zip stream| ZipArchive["ZIP / JAR Archive"]
    
    subgraph NaturalLanguageSpace
        DirectoryLoader -->|FileSystemPath| FileSys
        ZipLoader -->|ArchiveCache| ZipArchive
    end
```

Sources:
- `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java:18-48`
- `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java:21-61`

---

## Source Printers (`StringBuilderPrinter` and `LineNumberStringBuilderPrinter`)

`jd-core` outputs decompiled source through the `Printer` API. JD-Eclipse implements this API using `StringBuilderPrinter` and its subclass `LineNumberStringBuilderPrinter`, located in `org.jd.ide.eclipse.util.printer`.

### `StringBuilderPrinter`
`StringBuilderPrinter` accumulates decompiled tokens into a `StringBuilder` buffer (`stringBuffer`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:16]().
- **Unicode & Control Character Escaping:** The `escape(String s)` method inspects strings for non-ASCII characters (`> 127`) and control characters (`< 32`), converting them into Java unicode (`\uXXXX`) or octal escape sequences (`\0XX`), while preserving tabs and standard characters [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:32-65]().
- **Token Rendering:** Implements callbacks for keywords (`printKeyword`), numeric constants (`printNumericConstant`), string constants (`printStringConstant`), declarations (`printDeclaration`), and references (`printReference`), routing string values through the escape filter or appending directly [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:78-84]().
- **Indentation & Formatting:** Tracks indentation level (`indent()`, `unindent()`) and appends tabs and newlines (`startLine`, `endLine`, `extraLine`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:86-92]().

### `LineNumberStringBuilderPrinter`
`LineNumberStringBuilderPrinter` extends `StringBuilderPrinter` to support source line numbering and bytecode line realignment [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:10]().
- **Line Number Prefixing:** When `showLineNumbers` is enabled, calculates digit padding and prefixes lines with comment blocks containing original line numbers (e.g., `/* 123 */`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:41-87]().
- **Unknown Line Numbers:** Handles `UNKNOWN_LINE_NUMBER` by emitting padded whitespace placeholders [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:74-76]().
- **Line Realignment:** Overrides `extraLine(int count)` to emit extra blank lines and line number markers when `realignmentLineNumber` is active, matching original bytecode line distributions [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:93-105]().

### Diagram: Printer Hierarchy and Rendering Flow

```mermaid
graph TD
    JDCoreDecompiler["jd-core Decompiler"] -->|calls Printer API| StringBuilderPrinter["StringBuilderPrinter"]
    StringBuilderPrinter -->|extends| LineNumberStringBuilderPrinter["LineNumberStringBuilderPrinter"]
    
    StringBuilderPrinter -->|escapes unicode/control chars| Escape["escape(String s)"]
    StringBuilderPrinter -->|appends to buffer| StringBuffer["stringBuffer (StringBuilder)"]
    
    LineNumberStringBuilderPrinter -->|injects line prefixes| LinePrefix["/* lineNumber */"]
    LineNumberStringBuilderPrinter -->|realigns lines| Realignment["extraLine(int count)"]
    
    subgraph CodeEntitySpace
        StringBuilderPrinter -->|renders tokens| StringBuffer
        LineNumberStringBuilderPrinter -->|formats numbers| LinePrefix
    end
```

Sources:
- `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:12-95`
- `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:10-106`

---

# Page: Preferences Subsystem

# Preferences Subname

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/JavaDecompilerPlugin.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/preferences/PreferenceInitializer.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/preferences/PreferenceInitializer.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/preferences/PreferencePage.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/preferences/PreferencePage.java)

</details>



## Purpose and Scope
This page documents section 2.3 of the JD-Eclipse wiki, covering the **Preferences Subsystem**. It details the user preference page configuration, default initialization values, option definitions, and how consumer classes such as `JDSourceMapper` access and apply these settings during bytecode decompilation.

---

## Preference Keys and Options Overview

The plug-in defines four configuration preferences in `JavaDecompilerPlugin` [org.jd.ide.eclipse.JavaDecompilerPlugin:37-41](). These keys control unicode character escaping, line number realignment, line number visibility, and metadata footers in the decompiled output:

| Preference Key Constant | Property Name | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `JavaDecompilerPlugin.PREF_ESCAPE_UNICODE_CHARACTERS` | `jd.ide.eclipse.prefs.EscapeUnicodeCharacters` | `false` | Escapes non-ASCII unicode characters in strings and identifiers using Java unicode notation (`\uXXXX`). |
| `JavaDecompilerPlugin.PREF_REALIGN_LINE_NUMBERS` | `jd.ide.eclipse.prefs.RealignLineNumbers` | `true` | Attempts to realign generated bytecode line numbers with original line table attributes where possible. |
| `JavaDecompilerPlugin.PREF_SHOW_LINE_NUMBERS` | `jd.ide.eclipse.prefs.ShowLineNumbers` | `true` | Displays original line numbers as line prefixes or comments in the rendered source editor. |
| `JavaDecompilerPlugin.PREF_SHOW_METADATA` | `jd.ide.eclipse.prefs.ShowMetadata` | `true` | Appends metadata information (such as decompiler version, timestamp, and input file information) at the footer of decompiled files. |

Sources:
- `org.jd.ide.eclipse.JavaDecompilerPlugin` [org.jd.ide.eclipse.JavaDecompilerPlugin:37-41]()
- `org.jd.ide.eclipse.preferences.PreferenceInitializer` [org.jd.ide.eclipse.preferences.PreferenceInitializer:26-31]()

---

## Preference Initialization and UI Page

### PreferenceInitializer
The `PreferenceInitializer` class extends `AbstractPreferenceInitializer` and populates the default values into the plug-in's `IPreferenceStore` when the bundle is first loaded [org.jd.ide.eclipse.preferences.PreferenceInitializer:21-31]().

```java
public class PreferenceInitializer extends AbstractPreferenceInitializer {
	public void initializeDefaultPreferences() {
		IPreferenceStore store = JavaDecompilerPlugin.getDefault().getPreferenceStore();
		store.setDefault(JavaDecompilerPlugin.PREF_ESCAPE_UNICODE_CHARACTERS, false);
		store.setDefault(JavaDecompilerPlugin.PREF_REALIGN_LINE_NUMBERS, true);
		store.setDefault(JavaDecompilerPlugin.PREF_SHOW_LINE_NUMBERS, true);
		store.setDefault(JavaDecompilerPlugin.PREF_SHOW_METADILER, true); // (ShowMetadata)
	}
}
```

### PreferencePage
The `PreferencePage` extends JFace's `FieldEditorPreferencePage` and implements `IWorkbenchPreferencePage` [org.jd.ide.eclipse.preferences.PreferencePage:26](). It binds the preference keys to user-facing boolean toggles via `BooleanFieldEditor` [org.jd.ide.eclipse.preferences.PreferencePage:43-54]().

```java
public class PreferencePage extends FieldEditorPreferencePage implements IWorkbenchPreferencePage {
	public PreferencePage() {
		super(SWT.NONE);
		setDescription("JD-Eclipse preference page");
	}

	public void createFieldEditors() {
		Composite fieldEditorParent = getFieldEditorParent();
		new Label(fieldEditorParent, SWT.NONE);

		addField(new BooleanFieldEditor(
			JavaDecompilerPlugin.PREF_ESCAPE_UNICODE_CHARACTERS, 
			"Escape unicode characters", fieldEditorParent));
		addField(new BooleanFieldEditor(
			JavaDecompilerPlugin.PREF_REALIGN_LINE_NUMBERS, 
			"Realign line numbers", fieldEditorParent));
		addField(new BooleanFieldEditor(
			JavaDecompilerPlugin.PREF_SHOW_LINE_NUMBERS, 
			"Show original line numbers", fieldEditorParent));
		addField(new BooleanFieldEditor(
			JavaDecompilerPlugin.PREF_SHOW_METADATA, 
			"Show metadata", fieldEditorParent));
	}

	public void init(IWorkbench workbench) {
		setPreferenceStore(JavaDecompilerPlugin.getDefault().getPreferenceStore());		
	}
}
```

Sources:
- `org.jd.ide.eclipse.preferences.PreferenceInitializer` [org.jd.ide.eclipse.preferences.PreferenceInitializer:21-31]()
- `org.jd.ide.eclipse.preferences.PreferencePage` [org.jd.ide.eclipse.preferences.PreferencePage:26-62]()

---

## Architecture and Data Flow

The following diagram illustrates how user preferences flow from the Eclipse preference store through the preference page UI, default initializers, and into the decompiler core and editor components.

```mermaid
graph TD
    subgraph "Natural Language Space (UI & Configuration)"
        A["PreferenceInitializer"] -->|initializeDefaultPreferences| B["IPreferenceStore"]
        C["PreferencePage"] -->|reads/writes| B
        D["User via Eclipse Preferences Dialog"] -->|modifies| C
    end

    subgraph "Code Entity Space (Decompilation Pipeline)"
        B -->|getBoolean| E["JavaDecompilerPlugin"]
        E -->|supplies flags| F["JDSourceMapper"]
        F -->|configures| G["org.jd.core.v1.api.loader.Loader"]
        F -->|configures| H["org.jd.core.v1.api.printer.Printer"]
    end

    classDef default stroke:#000,fill:#fff;
```

Sources:
- `org.jd.ide.eclipse.JavaDecompilerPlugin` [org.jd.ide.eclipse.JavaDecompilerPlugin:37-41]()
- `org.jd.ide.eclipse.preferences.PreferenceInitializer` [org.jd.ide.eclipse.preferences.PreferenceInitializer:21-31]()
- `org.jd.ide.eclipse.preferences.PreferencePage` [org.jd.ide.eclipse.preferences.PreferencePage:26-62]()

---

## Consumer Integration: JDSourceMapper

Consumers such as `JDSourceMapper` query the plug-in preference store during decompilation requests to configure printers and loaders with the active options. 

```mermaid
sequenceDiagram
    participant Editor as JDClassFileEditor
    participant Mapper as JDSourceMapper
    participant Store as IPreferenceStore
    participant Core as jd-core Engine

    Editor->>Mapper: findSource(type)
    Mapper->>Store: getBoolean(PREF_ESCAPE_UNICODE_CHARACTERS)
    Mapper->>Store: getBoolean(PREF_REALIGN_LINE_NUMBERS)
    Mapper->>Store: getBoolean(PREF_SHOW_LINE_NUMBERS)
    Mapper->>Store: getBoolean(PREF_SHOW_METADATA)
    Store-->>Mapper: returns active configuration booleans
    Mapper->>Core: decompile(loader, printer, internalTypeName, preferences)
    Core-->>Mapper: rendered source code string
    Mapper-->>Editor: IStorageEditorInput with source
```

Sources:
- `org.jd.ide.eclipse.JavaDecompilerPlugin` [org.jd.ide.eclipse.JavaDecompilerPlugin:37-41]()
- `org.jd.ide.eclipse.preferences.PreferenceInitializer` [org.jd.ide.eclipse.preferences.PreferenceInitializer:21-31]()

---

# Page: Build and Packaging

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [settings.gradle](settings.gradle)

</details>



The purpose of this section is to provide a high-level overview of the Gradle-based build infrastructure used by JD-Eclipse. The build system coordinates multi-project compilation, resolves dependencies, and bundles the plug-in, feature, and update-site metadata into a single installable archive (`distZip`) suitable for deployment or local Eclipse installation.

```mermaid
graph TD
  RootBuild["Root Build Configuration"] --> RootBuildScript["build.gradle"]
  RootBuildScript --> DistPlugin["Distribution Plugin"]
  ProjectSettings["Multi-Project Setup"] --> SettingsFile["settings.gradle"]
  SettingsFile --> PluginSub["org.jd.ide.eclipse.plugin"]
  SettingsFile --> FeatureSub["org.jd.ide.eclipse.feature"]

  classDef default stroke:#333,fill:none;
```
Sources: `[build.gradle:1-38](), [settings.gradle:1]()`

---

## Gradle Build Scripts

The build orchestration relies on a root-level `[build.gradle:1-38]()` file that applies the distribution plugin, establishes subproject evaluation ordering, and defines the `distZip` archive structure. Subprojects such as `org.jd.ide.eclipse.plugin` and `org.jd.ide.eclipse.feature` are registered via `[settings.gradle:1]()`. 

For details on root distribution configuration, path flattening logic, task dependency ordering, and per-project properties, see [Gradle Build Scripts](#3.1).

```mermaid
graph TD
  DistTask["distZip Task"] --> JarDepends["subprojects.tasks['jar']"]
  JarDepends --> FeatureLibs["org.jd.ide.eclipse.feature/build/libs"]
  JarDepends --> PluginLibs["org.jd.ide.eclipse.plugin/build/libs"]
  FeatureLibs --> FeaturesDir["into('features')"]
  PluginLibs --> PluginsDir["into('plugins')"]
  Metadata["site.xml, LICENSE, NOTICE, README.md"] --> RootFiles["Distribution Root"]

  classDef default stroke:#333,fill:none;
```
Sources: `[build.gradle:12-37]()`

---

## Gradle Wrapper

To ensure consistent builds across different development environments without requiring a pre-installed Gradle runtime, the repository provides the standard Gradle Wrapper binaries and configuration files. 

For details on bootstrap scripts (`gradlew` and `gradlew.bat`), `gradle-wrapper.jar` execution via `GradleWrapperMain`, and distribution version resolution specified in `gradle-wrapper.properties` (targeting Gradle 5.2.1), see [Gradle Wrapper](#3.2).

Sources: `[build.gradle:1-38]()`

---

## Feature and Update Site

Eclipse plug-ins are packaged and distributed using Eclipse update-site conventions. The root distribution task bundles compiled component libraries into standardized `features/` and `plugins/` directories alongside the site descriptor `site.xml` and legal files (`LICENSE`, `NOTICE`, `README.md`) [[build.gradle:23-37]()].

For details on `org.jd.ide.eclipse.feature/feature.xml` definitions, `org.jd.ide.eclipse.site/site.xml` metadata structures, and directory assembly rules, see [Feature and Update Site](#3.3).

Sources: `[build.gradle:23-37]()`

---

# Page: Gradle Build Scripts

# Gradle Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [org.jd.ide.eclipse.feature/build.gradle](org.jd.ide.eclipse.feature/build.gradle)
- [org.jd.ide.eclipse.feature/build.properties](org.jd.ide.eclipse.feature/build.properties)
- [org.jd.ide.eclipse.plugin/build.gradle](org.jd.ide.eclipse.plugin/build.gradle)
- [org.jd.ide.eclipse.plugin/build.properties](org.jd.ide.eclipse.plugin/build.properties)

</details>



## Purpose and Scope

This page details the Gradle build infrastructure for the `jd-eclipse` project. It covers the root `build.gradle` configuration that orchestrates multi-project evaluation, the distribution archive (`distZip`) task, and path-flattening transformations. Furthermore, it examines the per-project build files (`org.jd.ide.eclipse.plugin/build.gradle`, `org.jd.ide.eclipse.feature/build.gradle`) and their corresponding Eclipse PDE metadata files (`build.properties`), focusing on dependency management, compilation targets, and update-site packaging.

---

## 1. Root Distribution and Multi-Project Orchestration

The root configuration governs project versioning across all modules and establishes task dependencies and ordering for the entire multi-project build [build.gradle:1-38](). 

### Subproject Evaluation Order
To ensure that dependent projects can locate build outputs and resources from upstream modules during evaluation, the root build iterates over all subprojects and establishes an explicit evaluation dependency [build.gradle:8-10]().

```mermaid
graph TD
    subgraph "Gradle Root Project"
        A["subprojects.each"] --> B["evaluationDependsOn(subproject.path)"]
    end
    B --> C["org.jd.ide.eclipse.plugin"]
    B --> D["org.jd.ide.eclipse.feature"]
    C --> E["org.jd.ide.eclipse.site"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Subproject evaluation dependency binding in root `build.gradle`.*

Sources: `[build.gradle:8-10]()`

### Distribution and `distZip` Configuration
The root project applies the `distribution` plugin [build.gradle:1]() to package the update site layout. The `distZip` task depends on the `jar` tasks of all subprojects completing successfully [build.gradle:12-15]().

A critical aspect of the distribution packaging is path flattening via the `eachFile` closure [build.gradle:17-20](). When Gradle builds the archive, relative paths containing top-level directory identifiers are stripped or adjusted so that the resulting zip extracts cleanly into an Eclipse update site layout containing `features/`, `plugins/`, and metadata files (`site.xml`, `LICENSE`, `NOTICE`, `README.md`) [build.gradle:17-37]().

```mermaid
graph TD
    subgraph "Root Build Distribution Flow"
        Z["distZip task [build.gradle:13]()"] --> D["dependsOn subprojects.tasks['jar'] [build.gradle:15]()"]
        D --> F["eachFile { file -> ... } [build.gradle:17]()"]
        F --> P["file.setPath(path.substring(path.indexOf('/')+1)) [build.gradle:19]()"]
        P --> M["main contents mapping [build.gradle:23-36]()"]
        M --> F_DIR["into('features') / into('plugins') [build.gradle:25,30]()"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Distribution zip flattening and contents assembly.*

Sources: `[build.gradle:12-38]()`

---

## 2. Plug-in Build Script and Dependency Scope

The plug-in subproject build script (`org.jd.ide.eclipse.plugin/build.gradle`) applies the `java` plugin and configures dependencies required for both compilation against Eclipse APIs and integration with the `jd-core` decompiler library [org.jd.ide.eclipse.plugin/build.gradle:1-53]().

### Configuration and Dependencies
Because Eclipse plug-in dependencies are provided by the host Eclipse runtime at execution time, a custom `provided` configuration is introduced [org.jd.ide.eclipse.plugin/build.gradle:7-10](). The `compile` configuration extends `provided` [org.jd.ide.eclipse.plugin/build.gradle:9]().

```mermaid
graph TD
    subgraph "Plugin Dependency Resolution"
        CFG["configurations { provided; compile.extendsFrom provided } [build.gradle:7-10]()"] --> DEPS["dependencies block [build.gradle:12-38]()"]
        DEPS --> JD["compile 'org.jd:jd-core:1.0.7' [build.gradle:13]()"]
        DEPS --> ECLIPSE["provided 'org.eclipse.jdt:...', 'org.eclipse.platform:...' [build.gradle:15-38]()"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Dependency scopes for `org.jd.ide.eclipse.plugin`.*

Sources: `[org.jd.ide.eclipse.plugin/build.gradle:1-53]()`

### Java Compilation and Jar Packaging
The `compileJava` task enforces Java 1.8 compatibility for sources located in `src` [org.jd.ide.eclipse.plugin/build.gradle:55-59](). 

The `jar` task packs the compiled classes along with resources (`icons/`, `about.ini`, `plugin.xml`) and embeds the runtime dependencies (such as `jd-core`) into a `lib/` directory inside the generated bundle [org.jd.ide.eclipse.plugin/build.gradle:61-74](). A post-build task (`copyDependencies`) ensures runtime libraries are mirrored locally [org.jd.ide.eclipse.plugin/build.gradle:76-81]().

Sources: `[org.jd.ide.eclipse.plugin/build.gradle:55-81]()`

---

## 3. Feature Build Script and Eclipse Metadata

The feature project build script (`org.jd.ide.eclipse.feature/build.gradle`) packages the Eclipse feature descriptor (`feature.xml`) into a structured distribution jar [org.jd.ide.eclipse.feature/build.gradle:1-6]().

```groovy
apply plugin: 'java'

jar {
    from 'feature.xml'
    archiveName baseName + '_' + version + '.' + extension
}
```
*Listing 1: Feature build script configuration.*

Sources: `[org.jd.ide.eclipse.feature/build.gradle:1-6]()`

To support Eclipse PDE toolchains, `org.jd.ide.eclipse.feature/build.properties` defines the binary inclusions [org.jd.ide.eclipse.feature/build.properties:1]().
```properties
bin.includes = feature.xml
```
Sources: `[org.jd.ide.eclipse.feature/build.properties:1]()`

---

## 4. Plug-in Eclipse Properties

The plug-in project includes a `build.properties` file that defines bundle contents for Eclipse PDE consumers and PDE-based builders [org.jd.ide.eclipse.plugin/build.properties:1-9]().

```properties
bin.includes = META-INF/,\
               plugin.xml,\
               icons/,\
               about.ini,\
               lib/jd-core-1.0.7.jar,\
               .
source.. = src/
jars.compile.order = .
```
*Listing 2: Plug-in build properties.*

This file identifies META-INF, descriptors, icons, UI configuration files, and packaged library dependencies (`lib/jd-core-1.0.7.jar`) as mandatory binary inclusion artifacts.

Sources: `[org.jd.ide.eclipse.plugin/build.properties:1-9]()`

---

# Page: Gradle Wrapper

# Gradle Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)

</details>



The Gradle Wrapper provides a standardized, self-contained mechanism for building the JD-Eclipse project without requiring a pre-installed Gradle distribution on the host machine. It guarantees that a consistent Gradle version (`5.2.1`) is used across all development and build environments by bootstrapping the required binaries automatically.

Sources: `gradle/wrapper/gradle-wrapper.properties:1-7` [gradle/wrapper/gradle-wrapper.properties:1-6](), `gradlew:1-165` [gradlew:1-164](), `gradlew.bat:1-91` [gradlew.bat:1-90]()

---

## Bootstrap Scripts (`gradlew` and `gradlew.bat`)

The entry points for running builds are the shell script `gradlew` for UN*X environments (Linux, macOS, Cygwin, MSYS) and the batch script `gradlew.bat` for Windows environments.

Both scripts perform the following initialization phases:
1. **Environment Setup**: Determine the application base directory (`APP_HOME`) relative to the script location [gradlew:50-66] [gradlew.bat:14-18]().
2. **Class Path Resolution**: Point the Java class path directly to the wrapper archive `gradle/wrapper/gradle-wrapper.jar` [gradlew:68] [gradlew.bat:72]().
3. **Java Detection**: Locate the Java runtime environment by checking `JAVA_HOME` first, falling back to the system `PATH` command `java` [gradlew:70-90] [gradlew.bat:20-46]().
4. **JVM Execution**: Invoke `org.gradle.wrapper.GradleWrapperMain` using the resolved Java executable, passing system properties, JVM options, and all command-line arguments [gradlew:157-164] [gradlew.bat:75]().

### Diagram: Bootstrap Execution Flow

```mermaid
graph TD
    UserCmd["User Command ./gradlew or gradlew.bat"] --> UnixScript["gradlew (Bash)"]
    UserCmd --> WinScript["gradlew.bat (Windows)"]
    
    UnixScript --> FindJavaUnix["Locate java via JAVA_HOME or PATH"]
    WinScript --> FindJavaWin["Locate java.exe via JAVA_HOME or PATH"]
    
    FindJavaUnix --> ExecJava["Execute JVM"]
    FindJavaWin --> ExecJava
    
    ExecJava --> ClassPath["Set -classpath gradle/wrapper/gradle-wrapper.jar"]
    ClassPath --> MainClass["Invoke org.gradle.wrapper.GradleWrapperMain"]
    MainClass --> DownloadDist["Resolve & Download Gradle 5.2.1"]

    subgraph "Code Entity Space"
        UnixScript
        WinScript
        MainClass
    end
```
*Sources: `gradlew:1-165` [gradlew:1-164](), `gradlew.bat:1-91` [gradlew.bat:90]()*

---

## Distribution Resolution and Properties (`gradle-wrapper.properties`)

The configuration file `gradle/wrapper/gradle-wrapper.properties` defines how and where the Gradle distribution is downloaded, unpacked, and stored. 

The configuration specifies the following parameters:
- `distributionBase` / `zipStoreBase`: Root directory type, set to `GRADLE_USER_HOME` [gradle/wrapper/gradle-wrapper.properties:2-4]().
- `distributionPath` / `zipStorePath`: Relative path within the base directory, set to `wrapper/dists` [gradle/wrapper/gradle-wrapper.properties:3-5]().
- `distributionURL`: The exact remote archive location pointing to Gradle `5.2.1` binary distribution (`https://services.gradle.org/distributions/gradle-5.2.1-bin.zip`) [gradle/wrapper/gradle-wrapper.properties:6]().

### Diagram: Wrapper Property Resolution

```mermaid
graph LR
    Props["gradle-wrapper.properties"] -->| "distributionUrl" | URL["Gradle 5.2.1 Binary ZIP"]
    Props -->| "distributionBase & distributionPath" | PathAssm["org.gradle.wrapper.PathAssembler"]
    URL --> PathAssm
    PathAssm --> LocalDist["Local GRADLE_USER_HOME/wrapper/dists"]

    subgraph "Code Entity Space"
        Props
        PathAssm
    end
```
*Sources: `gradle/wrapper/gradle-wrapper.properties:1-7` [gradle/wrapper/gradle-wrapper.properties:1-6]()*

---

## Core Wrapper Architecture (`gradle-wrapper.jar`)

The archive `gradle/wrapper/gradle-wrapper.jar` contains the compiled Java classes responsible for parsing configuration properties, checking local cache directories, downloading the distribution if missing, verifying files, and launching the underlying Gradle engine.

Key classes packaged inside `org.gradle.wrapper`:
- `GradleWrapperMain`: The primary entry point containing the `main(String[] args)` method invoked by `gradlew` and `gradlew.bat`.
- `WrapperConfiguration`: Represents the data structure populated from `gradle-wrapper.properties`.
- `PathAssembler`: Resolves local file system paths for storing the downloaded zip and unpacked distribution based on `WrapperConfiguration`.
- `Download`: Handles HTTP/HTTPS downloads with progress logging and proxy support.
- `SystemPropertiesHandler`: Parses system properties specified in configuration files.
- `Logger`: Manages console output during the wrapper execution phase.

Sources: `gradle/wrapper/gradle-wrapper.jar` [gradle/wrapper/gradle-wrapper.jar:1-48]()

---

# Page: Feature and Update Site

# Feature and Update Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [org.jd.ide.eclipse.feature/feature.xml](org.jd.ide.eclipse.feature/feature.xml)
- [org.jd.ide.eclipse.site/site.xml](org.jd.ide.eclipse.site/site.xml)

</details>



This section covers the configuration and layout of the Eclipse feature descriptor (`feature.xml`), the update-site descriptor (`site.xml`), and how the Gradle distribution tasks bundle these metadata files along with the compiled plug-in and feature archives into an installable update site zip structure.

## Feature Configuration (`feature.xml`)

The Eclipse feature project `org.jd.ide.eclipse.feature` defines a grouping of plug-ins and other resources that can be installed together into an Eclipse instance. Its structure is defined in `org.jd.ide.eclipse.feature/feature.xml` [org.jd.ide.eclipse.feature/feature.xml:1-90]().

Key metadata attributes defined in the feature XML include:
- **Feature ID and Version**: Identified as `org.jd.ide.eclipse.feature` with version `2.0.0` [org.jd.ide.eclipse.feature/feature.xml:3-5]().
- **Provider and Label**: Labeled as `JD-Eclipse Plug-in` under the provider `Java Decompiler` [org.jd.ide.eclipse.feature/feature.xml:4-6]().
- **Included Plug-ins**: Declares a dependency on the core plug-in `org.jd.ide.eclipse.plugin` with version `2.0.0` and `unpack="false"` indicating the bundle is packaged as a JAR rather than an exploded directory [org.jd.ide.eclipse.feature/feature.xml:83-88]().
- **Licensing and Copyright**: Embeds the full GNU General Public License v3 terms and copyright notice (`Copyright (c) 2008, 2019 Emmanuel Dupuy`) [org.jd.ide.eclipse.feature/feature.xml:13-81]().

```mermaid
graph TD
    sublink["org.jd.ide.eclipse.feature/feature.xml"] -->|Defines Feature| feat["org.jd.ide.eclipse.feature (v2.0.0)"]
    feat -->|Includes Plugin| plug["org.jd.ide.eclipse.plugin (v2.0.0, unpack=false)"]

    style sublink fill:none,stroke:#000,stroke-width:1px
    style feat fill:none,stroke:#000,stroke-width:1px
    style plug fill:none,stroke:#000,stroke-width:1px
```
*Sources: [org.jd.ide.eclipse.feature/feature.xml:1-90]()*

---

## Update-Site Descriptor (`site.xml`)

The update site structure is driven by `org.jd.ide.eclipse.site/site.xml` [org.jd.ide.eclipse.site/site.xml:1-7](). This file acts as an index for Eclipse's provisioning mechanism when users add the update site via *Help > Install New Software*.

- **Feature Pointer**: Points to the packaged feature archive `features/org.jd.ide.eclipse.feature_2.0.0.jar` with ID `org.jd.ide.eclipse.feature` and version `2.0.0` [org.jd.ide.eclipse.site/site.xml:3]().
- **Category Association**: Assigns the feature to the `JD-Eclipse` category [org.jd.ide.eclipse.site/site.xml:4]().
- **Category Definition**: Defines the category label `Java Decompiler Eclipse Plug-in` under category name `JD-Eclipse` [org.jd.ide.eclipse.site/site.xml:6]().

```mermaid
graph TD
    sxml["org.jd.ide.eclipse.site/site.xml"] -->|References Feature| fjar["features/org.jd.ide.eclipse.feature_2.0.0.jar"]
    sxml -->|Defines Category| cat["JD-Eclipse: Java Decompiler Eclipse Plug-in"]
    fjar -->|Categorized Under| cat

    style sxml fill:none,stroke:#000,stroke-width:1px
    style fjar fill:none,stroke:#000,stroke-width:1px
    style cat fill:none,stroke:#000,stroke-width:1px
```
*Sources: [org.jd.ide.eclipse.site/site.xml:1-7]()*

---

## Distribution Assembly via Gradle

The root `build.gradle` configures the `distribution` plugin to aggregate the build outputs of subprojects and assemble them into a flat directory structure compatible with Eclipse update sites [build.gradle:1-38]().

### Assembly Rules
1. **Task Dependencies**: The `distZip` task ensures all subproject `jar` tasks are executed prior to packaging [build.gradle:13-15]().
2. **Path Flattening**: The `eachFile` rule strips leading path components from relative file paths so that artifacts sit directly within the distribution root [build.gradle:16-20]().
3. **Directory Layout**: 
   - Feature JARs are gathered from `org.jd.ide.eclipse.feature/build/libs` into `features/` [build.gradle:25-29]().
   - Plug-in JARs are gathered from `org.jd.ide.eclipse.plugin/build/libs` into `plugins/` [build.gradle:30-34]().
   - Metadata files (`site.xml`, `LICENSE`, `NOTICE`, `README.md`) are copied to the root of the distribution [build.gradle:35]().

```mermaid
graph TD
    sub["subprojects.tasks['jar']"] -->|Produces Jars| dist["distZip"]
    dist -->|Flattens Path via eachFile| fileRule["file.setPath(...)"]
    
    fileRule -->|into features/| fLib["org.jd.ide.eclipse.feature/build/libs"]
    fileRule -->|into plugins/| pLib["org.jd.ide.eclipse.plugin/build/libs"]
    fileRule -->|into root| rootMeta["site.xml, LICENSE, NOTICE, README.md"]

    style sub fill:none,stroke:#000,stroke-width:1px
    style dist fill:none,stroke:#000,stroke-width:1px
    style fileRule fill:none,stroke:#000,stroke-width:1px
    style fLib fill:none,stroke:#000,stroke-width:1px
    style pLib fill:none,stroke:#000,stroke-width:1px
    style rootMeta fill:none,stroke:#000,stroke-width:1px
```
*Sources: [build.gradle:1-38]()*

### Update Site Directory Layout

| Path in Zip / Update Site | Source File | Description |
|---------------------------|-------------|-------------|
| `site.xml` | `org.jd.ide.eclipse.site/site.xml` [build.gradle:35]() | Eclipse update site catalog descriptor |
| `LICENSE` | `LICENSE` [build.gradle:35]() | GPLv3 license text |
| `NOTICE` | `NOTICE` [build.gradle:35]() | Attribution and copyright notice |
| `README.md` | `README.md` [build.gradle:35]() | Project readme documentation |
| `features/org.jd.ide.eclipse.feature_2.0.0.jar` | `org.jd.ide.eclipse.feature/build/libs/...` [build.gradle:26-28]() | Packaged feature archive |
| `plugins/org.jd.ide.eclipse.plugin_2.0.0.jar` | `org.jd.ide.eclipse.plugin/build/libs/...` [build.gradle:31-33]() | Packaged plug-in OSGi bundle |

Sources: [build.gradle:1-38](), [org.jd.ide.eclipse.feature/feature.xml:1-90](), [org.jd.ide.eclipse.site/site.xml:1-7]()

---

# Page: Assets, Website and Legal

# Assets, Website and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/website/img/install_anyway.png](src/website/img/install_anyway.png)
- [src/website/img/jd-eclipse.png](src/website/img/jd-eclipse.png)

</details>



## Purpose and Scope

This section provides a high-level overview of the non-code resources associated with the `jd-eclipse` codebase. This encompasses visual assets such as plug-in branding icons and website illustrations (including installation walkthroughs and logos), as well as legal governance files like the GNU General Public License (`LICENSE`) and source code attribution headers. 

As a parent page, this document outlines the organization of non-code resources. For comprehensive technical breakdowns, see the child pages:
- For plug-in icon bindings and website image assets, see [Icons and Website Images](#4.1).
- For licensing terms, GPLv3 compliance, and copyright headers, see [Licensing and Attribution](#4.2).

---

## Plug-In Icons and Website Graphics

The user-facing presentation of `jd-eclipse` relies on a set of static graphic assets. Within the Eclipse plug-in project, small-form bitmaps (`jd_16.png` and `jd_32.png`) provide visual identification inside the Eclipse runtime environment, referenced by descriptors such as `plugin.xml` and `about.ini`. 

Additionally, the project repository maintains a set of website and documentation assets under `src/website/img/`. These include branding banners like `src/website/img/jd-eclipse.png` and user-guide captures like `src/website/img/install_anyway.png`, which illustrates the Eclipse unsigned-plug-in security warning during manual update-site installations.

```mermaid
graph TD
    A["User Interface Branding"] --> B["plugin.xml"]
    A --> C["about.ini"]
    B --> D["jd_16.png"]
    B --> E["jd_32.png"]
    C --> E
    F["Documentation Website"] --> G["src/website/img/jd-eclipse.png"]
    F --> H["src/website/img/install_anyway.png"]
```
*Figure 4.1: Mapping between visual asset files and Eclipse configuration references.*

Sources: `src/website/img/jd-eclipse.png:1-202` [src/website/img/jd-eclipse.png](), `src/website/img/install_anyway.png:1-18` [src/website/img/install_anyway.png]()

For details, see [Icons and Website Images](#4.1).

---

## Licensing, Copyrights, and Attribution

`jd-eclipse` is distributed as free open-source software governed by the GNU General Public License Version 3 (GPLv3). The root `LICENSE` file outlines the fundamental copyleft terms, user freedoms, and warranty disclaimers associated with the software distribution. 

Code attribution is maintained through standard copyright notices and header blocks embedded across the Java source files within `org.jd.ide.eclipse.plugin`, ensuring compliance with upstream dependencies and third-party code integration standards.

```mermaid
graph TD
    L["Legal Framework"] --> M["LICENSE"]
    L --> N["Source Code Attribution"]
    M --> O["GPLv3 Terms and Conditions"]
    N --> P["Per-File Copyright Headers"]
    P --> Q["org.jd.ide.eclipse.plugin Classes"]
```
*Figure 4.2: Legal governance structure mapping the root license to source code compliance.*

Sources: `LICENSE:1-139` [LICENSE]()

For details, see [Licensing and Attribution](#4.2).

---

# Page: Icons and Website Images

# Icons and Website Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [org.jd.ide.eclipse.plugin/icons/jd_16.png](org.jd.ide.eclipse.plugin/icons/jd_16.png)
- [org.jd.ide.eclipse.plugin/icons/jd_32.png](org.jd.ide.eclipse.plugin/icons/jd_32.png)
- [src/website/img/btn_donate_euro.gif](src/website/img/btn_donate_euro.gif)
- [src/website/img/btn_donate_usd.gif](src/website/img/btn_donate_usd.gif)
- [src/website/img/install_anyway.png](src/website/img/install_anyway.png)
- [src/website/img/jd-eclipse.png](src/website/img/jd-eclipse.png)

</details>



## Purpose and Scope
This page documents the visual and graphical assets managed within the JD-Eclipse codebase. These assets are divided into two main categories: run-time plug-in icons embedded within the Eclipse OSGi bundle for UI branding, and website/documentation images stored under the repository's web directory used for project presentation, installation instructions, and user contributions.

---

## 1. Plug-in Icons (`jd_16.png` and `jd_32.png`)
The run-time iconography of the JD-Eclipse plug-in consists of two Portable Network Graphics (PNG) files residing in the `org.jd.ide.eclipse.plugin/icons/` directory:
- `jd_16.png`: A 16x16 pixel icon used for view descriptors, preference page headers, and compact toolbar or menu items.
- `jd_32.png`: A 32x32 pixel icon used for about dialogs, feature branding, and high-resolution Eclipse extension point presentations.

These files are bundled directly into the root of the `org.jd.ide.eclipse.plugin` bundle during the Gradle build process and are referenced by Eclipse runtime configuration descriptors such as `plugin.xml` and `about.ini`.

```mermaid
graph TD
    subgraph "Plug-in Icons"
        A["jd_16.png"]
        B["jd_32.png"]
    end
    subgraph "Metadata Consumers"
        C["plugin.xml"]
        D["about.ini"]
    end
    A --> C
    B --> D
```

Sources: 
- `org.jd.ide.eclipse.plugin/icons/jd_16.png:1-5`
- `org.jd.ide.eclipse.plugin/icons/jd_32.png:1-7`

---

## 2. Website and Documentation Assets (`src/website/img/`)
The repository maintains a collection of web assets under `src/website/img/` that support project hosting, documentation, and user guidance. These include application screenshots, installation warning documentation, and financial contribution buttons.

### Key Image Files
- `jd-eclipse.png`: A primary high-resolution screenshot illustrating the decompiler user interface displaying source code mapped from a compiled `.class` file [src/website/img/jd-eclipse.png:1-3]().
- `install_anyway.png`: A diagnostic screenshot capturing the Eclipse software installation prompt when encountering unsigned or self-signed update site jars, instructing users to proceed by clicking "Install anyway" [src/website/img/install_anyway.png:1-4]().
- `btn_donate_usd.gif`: A graphical button linking to PayPal or alternative donation gateways in United States Dollars (USD) [src/website/img/btn_donate_usd.gif:1-3]().
- `btn_donate_euro.gif`: A graphical button supporting contributions in Euros (EUR) [src/website/img/btn_donate_euro.gif:1-3]().

```mermaid
graph TD
    subgraph "Website Source Assets"
        W1["jd-eclipse.png"]
        W2["install_anyway.png"]
        W3["btn_donate_usd.gif"]
        W4["btn_donate_euro.gif"]
    end
    subgraph "Documentation Context"
        P1["Project Home Page"]
        P2["Installation Guide"]
        P3["Donation / Support Page"]
    end
    W1 --> P1
    W2 --> P2
    W3 --> P3
    W4 --> P3
```

Sources:
- `src/website/img/jd-eclipse.png:1-3`
- `src/website/img/install_anyway.png:1-4`
- `src/website/img/btn_donate_usd.gif:1-3`
- `src/website/img/btn_donate_euro.gif:1-3`

---

# Page: Licensing and Attribution

# Licensing and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [org.jd.ide.eclipse.plugin/about.ini](org.jd.ide.eclipse.plugin/about.ini)

</details>



This section details the legal framework, licensing terms, third-party component attributions, and copyright notices governing the JD-Eclipse codebase. JD-Eclipse is distributed under the terms of the GNU General Public License version 3 (GPLv3), with explicit attributions for core runtime components and eclipse integration elements.

Sources: [`LICENSE`]() [1-139](), [`NOTICE`]() [1-8](), [`org.jd.ide.eclipse.plugin/about.ini`]() [1-8]()

---

## GNU General Public License v3 (GPLv3) Terms

The primary license governing JD-Eclipse is the GNU General Public License version 3, dated 29 June 2007 (`[LICENSE:1-3]()`). The license guarantees users the legal freedom to share, modify, and distribute the software under copyleft terms. 

Key conditions enforced by the GPLv3 terms within the project include:
* **Source Availability**: Any distribution of binary or bundled plug-in update sites (`[org.jd.ide.eclipse.site/site.xml]()`) must be accompanied by or provide access to the Corresponding Source (`[LICENSE:135-139]()`).
* **Derivative Works**: Modifications to `JD-Eclipse` or its integrated libraries (`JD-Core`, `JD-Common`, `JD-Common-IDE`) must also be licensed under the GPLv3, preserving user freedoms across all derived binaries (`[LICENSE:85-91]`).
* **Warranty Disclaimer**: The software is provided without warranty of any kind, explicit or implied (`[LICENSE:45-49]`).

```mermaid
graph TD
    Root["Root Repository"] --> LicenseFile["LICENSE"]
    LicenseFile --> GPLv3["GNU General Public License v3"]
    GPLv3 --> UserFreedoms["User Freedoms: Copy, Modify, Distribute"]
    GPLv3 --> Copyleft["Copyleft Mandate for Derivative Works"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1: GPLv3 Legal Framework Mapping*

Sources: [`LICENSE`]() [1-139]()

---

## Component Attributions (`NOTICE`)

The `NOTICE` file accompanying the distribution enumerates the core libraries utilized by the JD-Eclipse plug-in. All listed libraries are released under the GPLv3 license, aligning with the overall project architecture:

* **JD-Core Java Release**: The core decompilation engine responsible for byte-code analysis and AST generation (`[NOTICE:7]()`).
* **JD-Common Java Release**: Shared utility and type-resolution routines (`[NOTICE:6]()`).
* **JD-Common-IDE Java Release**: IDE-specific bridges and integration helpers (`[NOTICE:5]()`).

```mermaid
graph TD
    NoticeFile["NOTICE"] --> JDEclipse["JD-Eclipse Plug-in"]
    JDEclipse --> JDCore["JD-Core Java Release"]
    JDEclipse --> JDCommon["JD-Common Java Release"]
    JDEclipse --> JDCommonIDE["JD-Common-IDE Java Release"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 2: Component Attribution Structure in `NOTICE`*

Sources: [`NOTICE`]() [1-8]()

---

## Eclipse About Box and Metadata (`about.ini`)

Eclipse IDE plug-ins expose licensing, version, and copyright information via an `about.ini` file located at the root of the plug-in project (`[org.jd.ide.eclipse.plugin/about.ini]()`). This configuration binds graphical assets to runtime metadata displayed when a user opens **Help > About Eclipse IDE > JD-Eclipse**.

The configuration file defines:
* **Feature Image**: `featureImage=icons/jd_32.png` (`[org.jd.ide.eclipse.plugin/about.ini:1]()`)
* **About Text**: Includes website references (`http://java-decompiler.github.io`), issue tracker links (`https://github.com/java-decompiler/jd-eclipse/issues`), and the explicit copyright statement (`Copyright (c) 2008, 2019 Emmanuel Dupuy`) (`[org.jd.ide.eclipse.plugin/about.ini:2-7]()`).

```mermaid
graph TD
    AboutIni["org.jd.ide.eclipse.plugin/about.ini"] --> FeatImg["featureImage = icons/jd_32.png"]
    AboutIni --> AboutTxt["aboutText = Metadata & Copyright"]
    AboutTxt --> Author["Copyright (c) 2008, 2019 Emmanuel Dupuy"]
    AboutTxt --> Web["Web site: http://java-decompiler.github.io"]
    AboutTxt --> Issues["Issues: GitHub Issue Tracker"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 3: Eclipse About Box Data Mapping*

Sources: [`org.jd.ide.eclipse.plugin/about.ini`]() [1-8]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)
- [org.jd.ide.eclipse.plugin/plugin.xml](org.jd.ide.eclipse.plugin/plugin.xml)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java)

</details>



This page defines technical terms, architectural components, classes, and build mechanisms specific to JD-Eclipse and its integration with the Eclipse platform. It serves as a reference for the codebase, architecture, and extension points.

---

## Term Definitions

### Class File Viewer
Eclipse's built-in text editor component responsible for rendering binary Java `.class` files. JD-Eclipse registers its own custom editor extension (`org.jd.ide.eclipse.editors.JDClassFileEditor`) under the name `"JD Class File Viewer"`, replacing or augmenting the default Eclipse viewer via file association settings `README.md:34-38`, `org.jd.ide.eclipse.plugin/plugin.xml:22-31`.

Sources: `README.md:34-38`, `org.jd.ide.eclipse.plugin/plugin.xml:22-31`

### distZip
A Gradle distribution task defined in the root `build.gradle` configuration. It depends on subproject jar generation, flattens internal directory paths by removing root directory prefixes, and packages the final update-site ZIP distribution containing features, plugins, and metadata files `build.gradle:1-38`.

Sources: `build.gradle:1-38`

### Early Startup
An Eclipse platform extension mechanism (`org.eclipse.ui.startup`) that triggers code execution immediately upon workbench initialization. JD-Eclipse uses the `org.jd.ide.eclipse.startup.JDStartupClass` implementation to initialize core components early [org.jd.ide.eclipse.plugin/plugin.xml:4-7]().

Sources: `org.jd.ide.eclipse.plugin/plugin.xml:4-7`

### Feature
An Eclipse packaging unit that groups a set of OSGi bundles (plug-ins) together for distribution and installation. Defined by `org.jd.ide.eclipse.feature` in the build structure and assembled into the `features/` directory during distribution packaging [build.gradle:25-29]().

Sources: `build.gradle:25-29`

### Internal Type Name
The internal binary representation of a Java class name using forward slashes instead of dots (e.g., `java/lang/String`). This format is passed directly from Eclipse's mapping mechanisms into the decompiler pipeline [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:70-74]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:70-74`

### JD-Core
The underlying Java decompiler library (`org.jd.core.v1.ClassFileToJavaSourceDecompiler`) that parses bytecode via a `Loader` API and writes source text to a `Printer` implementation [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:15-40]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:15-40`

### Loader
A JD-Core API interface (`org.jd.core.v1.api.loader.Loader`) implemented by `ZipLoader` and `DirectoryLoader` to load class files from JAR/ZIP archives or directory paths on the classpath [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:16-19]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:16-19`

### OSGi Bundle
The modular runtime component architecture used by Eclipse. JD-Eclipse's core plug-in project `org.jd.ide.eclipse.plugin` is packaged as an OSGi bundle and placed in the `plugins/` directory of the distribution [build.gradle:30-34]().

Sources: `build.gradle:30-34`

### Preference Store
The Eclipse configuration repository (`IPreferenceStore`) used to persist and retrieve user choices such as line number realignment and unicode escaping options [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:24-96](). Default values are initialized via `PreferenceInitializer` [org.jd.ide.eclipse.plugin/plugin.xml:18-20]().

Sources: `org.jd.ide.eclipse.plugin/plugin.xml:18-20`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:24-96`

### Printer
A JD-Core output component. `LineNumberStringBuilderPrinter` accumulates decompiled source text, manages line numbers, handles unicode escaping, and tracks bytecode version metadata [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:20-44]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:20-44`

### realignLineNumbers
A configuration toggle (`PREF_REALIGN_LINE_NUMBERS`) that instructs the decompiler and printer to attempt matching bytecode line numbers with original source line numbers where possible [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:95-101]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:95-101`

### SourceMapper
An Eclipse JDT internal base class (`org.eclipse.jdt.internal.core.SourceMapper`) that JD-Eclipse extends via `JDSourceMapper` to intercept class lookup requests and fallback to bytecode decompilation when source attachments are missing [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:23-48]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:23-48`

### Update Site
An Eclipse repository format defined by an XML descriptor (`org.jd.ide.eclipse.site/site.xml`) that groups features and plugins together so Eclipse's update manager can download and install them [build.gradle:35-35]().

Sources: `build.gradle:35-35`

---

## Concept-to-Code Mapping Diagrams

### Architecture Term to Code Entity Mapping

```mermaid
graph TD
    JDCore["\"JD-Core Engine\""] --> DecompilerClass["org.jd.core.v1.ClassFileToJavaSourceDecompiler"]
    SourceMapperTerm["\"SourceMapper Extension\""] --> JDSourceMapperClass["org.jd.ide.eclipse.editors.JDSourceMapper"]
    LoaderTerm["\"Bytecode Loader\""] --> ZipLoaderClass["org.jd.ide.eclipse.util.loader.ZipLoader"]
    LoaderTerm --> DirLoaderClass["org.jd.ide.eclipse.util.loader.DirectoryLoader"]
    PrinterTerm["\"Source Printer\""] --> PrinterClass["org.jd.ide.eclipse.util.printer.LineNumberStringBuilderPrinter"]
    StartupTerm["\"Early Startup Hook\""] --> StartupClass["org.jd.ide.eclipse.startup.JDStartupClass"]

    style JDCore fill:#fff,stroke:#333,stroke-width:2px
    style DecompilerClass fill:#fff,stroke:#333,stroke-width:2px
    style SourceMapperTerm fill:#fff,stroke:#333,stroke-width:2px
    style JDSourceMapperClass fill:#fff,stroke:#333,stroke-width:2px
    style LoaderTerm fill:#fff,stroke:#333,stroke-width:2px
    style ZipLoaderClass fill:#fff,stroke:#333,stroke-width:2px
    style DirLoaderClass fill:#fff,stroke:#333,stroke-width:2px
    style PrinterTerm fill:#fff,stroke:#333,stroke-width:2px
    style PrinterClass fill:#fff,stroke:#333,stroke-width:2px
    style StartupTerm fill:#fff,stroke:#333,stroke-width:2px
    style StartupClass fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `org.jd.ide.eclipse.plugin/plugin.xml:4-7`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:15-44`

### Build and Packaging Term to Gradle Task Mapping

```mermaid
graph TD
    DistZipTerm["\"distZip Distribution Task\""] --> GradleDistBlock["build.gradle: distributions { distZip { ... } }"]
    FeatureTerm["\"Eclipse Feature\""] --> FeatureProject["org.jd.ide.eclipse.feature"]
    BundleTerm["\"OSGi Bundle Plugin\""] --> PluginProject["org.jd.ide.eclipse.plugin"]
    UpdateSiteTerm["\"Update Site XML\""] --> SiteXML["org.jd.ide.eclipse.site/site.xml"]

    style DistZipTerm fill:#fff,stroke:#333,stroke-width:2px
    style GradleDistBlock fill:#fff,stroke:#333,stroke-width:2px
    style FeatureTerm fill:#fff,stroke:#333,stroke-width:2px
    style FeatureProject fill:#fff,stroke:#333,stroke-width:2px
    style BundleTerm fill:#fff,stroke:#333,stroke-width:2px
    style PluginProject fill:#fff,stroke:#333,stroke-width:2px
    style UpdateSiteTerm fill:#fff,stroke:#333,stroke-width:2px
    style SiteXML fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `build.gradle:1-38`