<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [build.properties](build.properties)
- [build.xml](build.xml)
- [cicd_scripts/format_release_info.php](cicd_scripts/format_release_info.php)
- [cicd_scripts/update_changelog.php](cicd_scripts/update_changelog.php)
- [lib/ddsreader.jar](lib/ddsreader.jar)
- [libsrc/ddsreader/build.xml](libsrc/ddsreader/build.xml)
- [libsrc/ddsreader/nbproject/build-impl.xml](libsrc/ddsreader/nbproject/build-impl.xml)
- [libsrc/ddsreader/nbproject/genfiles.properties](libsrc/ddsreader/nbproject/genfiles.properties)
- [libsrc/ddsreader/nbproject/project.properties](libsrc/ddsreader/nbproject/project.properties)
- [libsrc/ddsreader/nbproject/project.xml](libsrc/ddsreader/nbproject/project.xml)
- [libsrc/ddsreader/src/net/npe/dds/DDSReader.java](libsrc/ddsreader/src/net/npe/dds/DDSReader.java)
- [libsrc/ffdec_cli/build.properties](libsrc/ffdec_cli/build.properties)
- [libsrc/ffdec_cli/build.xml](libsrc/ffdec_cli/build.xml)
- [libsrc/ffdec_cli/nbproject/project.xml](libsrc/ffdec_cli/nbproject/project.xml)
- [libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java](libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java)
- [libsrc/ffdec_lib/build.properties](libsrc/ffdec_lib/build.properties)
- [libsrc/ffdec_lib/build.xml](libsrc/ffdec_lib/build.xml)
- [libsrc/ffdec_lib/lib/ddsreader.jar](libsrc/ffdec_lib/lib/ddsreader.jar)
- [libsrc/ffdec_lib/nbproject/ide-file-targets.xml](libsrc/ffdec_lib/nbproject/ide-file-targets.xml)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportScriptTask.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportScriptTask.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToExeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToExeExporter.java)
- [nbproject/ide-file-targets.xml](nbproject/ide-file-targets.xml)
- [nbproject/ide-targets.xml](nbproject/ide-targets.xml)

</details>



This document provides high-level information for developers contributing to JPEXS Free Flash Decompiler (FFDec). It outlines project structure, configuration files, and the overarching development lifecycle. For deep dives into specific subsystems, refer to the child pages covering the build system, packaging, and testing infrastructure.

## Project Architecture and Components

The FFDec codebase is partitioned into a main GUI application, a core decompilation library (`ffdec_lib`), and a command-line interface project (`ffdec_cli`). These components are orchestrated by Apache Ant build scripts (`build.xml`, `libsrc/ffdec_lib/build.xml`, and `libsrc/ffdec_cli/build.xml`) [build.xml:1-126](), [libsrc/ffdec_lib/build.xml:1-51](), [libsrc/ffdec_cli/build.xml:1-42]().

```mermaid
graph TD
    subgraph "Build System Space"
        BuildXML["build.xml"]
        LibBuild["libsrc/ffdec_lib/build.xml"]
        CliBuild["libsrc/ffdec_cli/build.xml"]
    end
    
    subgraph "Code Entity Space"
        MainClass["com.jpexs.decompiler.flash.gui.Main"]
        CLIClass["com.jpexs.decompiler.flash.cli.CommandlineInterface.java"]
        CoreLib["libsrc/ffdec_lib/src/"]
    end
    
    BuildXML --> LibBuild
    BuildXML --> CliBuild
    LibBuild --> CoreLib
    MainClass --> CoreLib
    CLIClass --> CoreLib
```
Sources: [build.xml:1-126](), [libsrc/ffdec_lib/build.xml:1-51](), [libsrc/ffdec_cli/build.xml:1-42](), [build.properties:16]()

## Build System and CI/CD Overview

The build system relies on Apache Ant targets configured via `build.properties` and `build.xml`. Continuous integration is managed through GitHub Actions workflows [build.xml:1-55](), [build.properties:1-30](), [.github/workflows/build.yml:1-56](). Build-time utilities such as `ChangelogUpdater` and `update_changelog.php` dynamically compute version metadata and format release logs during pipeline execution [.github/workflows/build.yml:104-114](), [cicd_scripts/update_changelog.php:1-45]().

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        Workflow[".github/workflows/build.yml"] --> Script["cicd_scripts/update_changelog.php"]
    end
    
    subgraph "Java Build Tools"
        Script --> Updater["com.jpexs.build.ChangelogUpdater"]
        Updater --> Ant["build.xml"]
        Ant --> TestTask["org.testng.TestNGAntTask"]
    end
```
Sources: [.github/workflows/build.yml:1-114](), [cicd_scripts/update_changelog.php:1-45](), [build.xml:1-25]()

For details on Ant properties, antlib tasks, NetBeans project configurations, GitHub Actions jobs, and build-time code generators, see [Build System and CI/CD](#7.1).

Sources: [build.xml:1-126](), [.github/workflows/build.yml:1-114](), [build.properties:1-35]()

## Packaging and Distribution Overview

Packaging workflows bundle compiled JARs, launcher scripts, configuration properties, and runtime dependencies into platform-specific artifacts [build.properties:50-56](), [build.xml:180-270](). Installation scripts target Windows installers via NSIS, Debian packages via `ant_deb_task`, and macOS application bundles [build.xml:17-25](), [.gitignore:18-24]().

For details on NSIS installer scripts, WiX/MSI configurations, Debian/macOS bundles, launcher scripts (`ffdec.sh` / `ffdec.bat`), graphics resources, and code sign utilities (`altsigner`), see [Packaging and Distribution](#7.2).

Sources: [build.xml:17-25](), [build.properties:50-56](), [.gitignore:18-24]()

## Testing Infrastructure Overview

The testing framework uses TestNG integrated with JaCoCo for code coverage analysis [build.xml:19-23](), [libsrc/ffdec_lib/build.xml:112-147](). Test suites reside in `ffdec_lib/test` and `test/`, utilizing `testdata` fixtures to validate decompilation, recompilation, P-code assembly, and asset export correctness [build.properties:89-91](), [.gitignore:26-27]().

For details on TestNG suites, test fixtures, execution pipelines, `AS3Generator`, and Flash player validation tests, see [Testing Infrastructure](#7.3).

Sources: [build.xml:19-23](), [libsrc/ffdec_lib/build.xml:112-147](), [build.properties:89-91]()

## Development Workflow and Guidelines

Developers should branch from `dev`, implement features or bug fixes adhering to the project's Checkstyle rules (`checkstyle.xml`), execute local test suites, and submit pull requests [build.xml:83-95](), [.github/workflows/build.yml:5-11](), [README.md:78-94]().

Sources: [build.xml:83-95](), [.github/workflows/build.yml:5-11]()

---

