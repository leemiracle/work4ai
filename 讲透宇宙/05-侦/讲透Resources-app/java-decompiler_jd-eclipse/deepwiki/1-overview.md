<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-eclipse · page 1 Overview · fetched 2026-11-16 -->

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

