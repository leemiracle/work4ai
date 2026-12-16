<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-eclipse · page 2 Plug-in Architecture · fetched 2026-11-16 -->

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

