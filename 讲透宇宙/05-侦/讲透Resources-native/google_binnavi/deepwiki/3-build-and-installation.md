<!-- source: DeepWiki mcp.deepwiki.com · repo google/binnavi · page 3 Build and Installation · fetched 2026-11-16 -->

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [build.xml](build.xml)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [lib/com/google/security/zynamics/binnavi/yfileswrap-obfuscated/6.1/yfileswrap-obfuscated-6.1.jar](lib/com/google/security/zynamics/binnavi/yfileswrap-obfuscated/6.1/yfileswrap-obfuscated-6.1.jar)
- [lib/com/google/security/zynamics/binnavi/yfileswrap-obfuscated/6.1/yfileswrap-obfuscated-6.1.pom](lib/com/google/security/zynamics/binnavi/yfileswrap-obfuscated/6.1/yfileswrap-obfuscated-6.1.pom)
- [lib/com/google/security/zynamics/binnavi/yfileswrap-obfuscated/maven-metadata-local.xml](lib/com/google/security/zynamics/binnavi/yfileswrap-obfuscated/maven-metadata-local.xml)
- [pom.xml](pom.xml)
- [src/main/java/com/google/security/zynamics/binnavi/Resources/Constants.java](src/main/java/com/google/security/zynamics/binnavi/Resources/Constants.java)
- [wixsrc/Exporters.wxs](wixsrc/Exporters.wxs)
- [wixsrc/Setup-en-us.wxl](wixsrc/Setup-en-us.wxl)
- [wixsrc/Setup.wxs](wixsrc/Setup.wxs)

</details>



This document covers the build process, dependencies, and installation procedures for BinNavi. It explains how to build BinNavi from source code, manage its dependencies, and properly install and configure the application. For information about the database system that BinNavi depends on, see [Database System](#4).

## Overview of the Build System

BinNavi uses a combination of Maven for dependency management and Apache Ant for the actual build process. The codebase is split into multiple components that are built separately and then combined into a single distributable JAR file.

```mermaid
graph TD
    subgraph "Build System Components"
        Maven["Maven (Dependency Management)"]
        Ant["Ant (Build Process)"]
        Gradle["Gradle (Alternative)"]
    end
    
    subgraph "Build Artifacts"
        YFilesWrap["yfileswrap-obfuscated.jar"]
        ZyLib["zylib.jar"]
        REIL["reil.jar"]
        BinNavi["binnavi.jar"]
        FatJar["binnavi-all.jar"]
    end
    
    Maven --> Dependencies
    Dependencies --> YFilesLib["yFiles Library (Commercial)"]
    Dependencies --> OtherDeps["Other Dependencies"]
    
    Ant --> BuildTargets
    
    BuildTargets --> |"Step 1"| YFilesWrap
    BuildTargets --> |"Step 2"| ZyLib
    BuildTargets --> |"Step 3"| REIL
    BuildTargets --> |"Step 4"| BinNavi
    BuildTargets --> |"Step 5"| FatJar
    
    YFilesLib --> YFilesWrap
    YFilesWrap --> ZyLib
    ZyLib --> REIL
    REIL --> BinNavi
    BinNavi --> FatJar
    OtherDeps --> FatJar
    
    Gradle --> GradleJar["build/libs/binnavi.jar"]
```

Sources: [README.md:72-83](), [build.xml:1-238](), [pom.xml:1-142]()

## Component Structure

BinNavi's codebase is divided into several components that are built separately and have specific dependencies between them:

```mermaid
graph TD
    subgraph "Component Architecture"
        zylib["zylib - Utility Library"]
        reil["REIL - Reverse Engineering Intermediate Language"]
        binnavi["BinNavi - Main Application"]
        yfileswrap["yfileswrap - Graph Visualization Interface"]
    end
    
    yfilesLib["yFiles (Commercial Graph Library)"] --> yfileswrap
    
    yfileswrap --> zylib
    yfileswrap --> reil
    yfileswrap --> binnavi
    
    zylib --> reil
    zylib --> binnavi
    reil --> binnavi
```

A key architectural decision in BinNavi is the separation of code that interfaces with the commercial yFiles library. This code is placed in `yfileswrap` subpackages, compiled separately, and obfuscated to comply with the yFiles license agreement.

Sources: [README.md:15-54](), [build.xml:87-131]()

## Dependencies

BinNavi requires several dependencies to build and run properly.

### Required Dependencies

| Dependency | Purpose | Version |
|------------|---------|---------|
| Java JDK | Runtime environment | 11+ |
| Maven | Dependency management | 3.x |
| Ant | Build process | 1.9+ |
| PostgreSQL | Database backend | 9.0+ |
| yFiles | Graph visualization library | * |

*Note: yFiles is a commercial dependency. The repository includes an obfuscated wrapper JAR for yFiles to facilitate development without requiring a license.

### Maven Dependencies

Maven manages the following external dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| JUnit | 4.13.1 | Testing |
| ANTLR | 3.2 | Parsing |
| Batik | 1.12 | SVG handling |
| Guava | 18.0 | Utility library |
| JIDE OSS | 3.6.9 | UI components |
| PostgreSQL Driver | 9.4-1201-jdbc41 | Database connectivity |
| Jython | 2.5.3 | Python scripting |
| yfileswrap-obfuscated | 6.1 | yFiles wrapper (local dependency) |

Sources: [pom.xml:34-116](), [README.md:15-54](), [README.md:72-83]()

## Building BinNavi

### Building with Maven and Ant (Primary Method)

BinNavi uses Maven for dependency management and Ant for the actual build process. The build is orchestrated in stages, with each component being built separately.

**Prerequisites:**
- Java 11 or higher
- Maven 3.x
- Ant 1.9+

**Build Steps:**

1. Clone the repository:
   ```bash
   git clone https://github.com/google/binnavi.git
   cd binnavi
   ```

2. Download dependencies with Maven:
   ```bash
   mvn dependency:copy-dependencies
   ```

3. Build the full BinNavi JAR:
   ```bash
   ant build-binnavi-fat-jar
   ```

This will create `target/binnavi-all.jar`, which includes all dependencies.

If you want to build the components separately, you can use these Ant targets:

```bash
ant build-zylib-jar         # Build zylib.jar
ant build-reil-jar          # Build reil.jar (depends on zylib)
ant build-binnavi-jar       # Build binnavi.jar (depends on zylib and reil)
```

Sources: [README.md:72-83](), [build.xml:134-237](), [.travis.yml:6-8]()

### Building with Gradle (Alternative Method)

BinNavi also supports building with Gradle as an experimental option.

**Prerequisites:**
- Java 11 or higher
- Gradle (wrapper included)

**Build Steps:**

1. Clone the repository:
   ```bash
   git clone https://github.com/google/binnavi.git
   cd binnavi
   ```

2. Build with Gradle:
   - On Linux/macOS:
     ```bash
     ./gradlew clean jar
     ```
   - On Windows:
     ```bash
     gradlew.bat clean jar
     ```

This will produce the JAR file in `build/libs/`.

Sources: [README.md:128-148](), [gradle/wrapper/gradle-wrapper.properties:1-7](), [gradlew:1-165](), [gradlew.bat:1-91]()

## yFiles Integration

BinNavi uses a commercial graph visualization library called yFiles. To handle this dependency while maintaining license compliance, BinNavi implements a special build process for yFiles-related code.

### Rebuilding the yFiles Wrapper (For License Holders Only)

If you have a yFiles license, you can rebuild the wrapper JAR:

1. Copy `y.jar` and `ysvg.jar` to `third_party/java/yfiles`
2. Run the following commands:
   ```bash
   mvn dependency:copy-dependencies
   ant build-yfiles-wrapper-jar
   mvn install:install-file \
       -Dfile=target/yfileswrap-obfuscated.jar \
       -DgroupId=com.google.security.zynamics.binnavi \
       -DartifactId=yfileswrap-obfuscated \
       -Dversion=6.1 \
       -Dpackaging=jar \
       -DlocalRepositoryPath=lib
   ```

The build process:
1. Compiles all Java source files
2. Extracts only the files in the `yfileswrap` subpackages
3. Includes the yFiles JARs
4. Obfuscates everything to protect the yFiles API

Sources: [README.md:57-71](), [build.xml:87-131]()

## Installation

### Database Setup

BinNavi requires a PostgreSQL database to store disassemblies, comments, and traces.

1. Install PostgreSQL 9.0 or later
2. Create a database for BinNavi
3. Configure BinNavi to connect to this database (this is done through the UI when you first run BinNavi)

### Running BinNavi

After building, you can run BinNavi using:

```bash
java -jar target/binnavi-all.jar
```

On first run, you'll need to configure the database connection.

Sources: [README.md:85-93]()

## IDE Integration

### Eclipse Integration

1. Install Eclipse with Java Development Tools
2. Create a new "Java Project From Existing Ant Buildfile" and use the file `build.xml`
3. Select the "javac" task found in target "build-binnavi-jar"
4. Open "Project Properties" and choose "Java build Path" showing the "Source" tab
5. Remove all but one source folder and edit it to have:
   - Linked Folder Location: `PROJECT_LOC/src/main/java`
   - Folder Name: `java`
6. Add `**/yfileswrap/**` to the list of directories to exclude
7. Configure run settings to use `com.google.security.zynamics.binnavi.CMain` as the main class

Sources: [README.md:95-111]()

### IntelliJ Integration with Gradle

1. Generate IntelliJ project files:
   ```bash
   ./gradlew idea    # On Linux/macOS
   gradlew.bat idea  # On Windows
   ```
2. Open IntelliJ
3. Select "Open" from main window
4. Navigate to the project folder
5. If IntelliJ doesn't recognize it as a Gradle project, enable Gradle from the popup

Sources: [README.md:176-199]()

## Windows Installer

BinNavi includes a Windows installer built using Windows Installer XML (WiX).

```mermaid
graph TD
    subgraph "Windows Installer Components"
        WIX["Windows Installer XML (WiX)"]
        SetupWXS["Setup.wxs"]
        VersionInfo["VersionInfo.wxi"]
        Localization["Setup-en-us.wxl"]
        Exporters["Exporters.wxs"]
    end
    
    WIX --> WindowsInstaller["BinNavi Windows Installer"]
    SetupWXS --> WindowsInstaller
    VersionInfo --> WindowsInstaller
    Localization --> WindowsInstaller
    Exporters --> WindowsInstaller
    
    WindowsInstaller --> InstalledComponents
    
    subgraph "Installed Components"
        BinNaviApp["BinNavi Application"]
        IDAPlugins["IDA Pro Plugins"]
        Exporters2["BinExport Plugins"]
        Manual["Documentation"]
        DebugClients["Debug Clients"]
    end
```

The Windows installer:
1. Installs BinNavi application files
2. Installs the IDA Pro BinExport plugin
3. Configures program menu shortcuts
4. Installs documentation and debug clients
5. Checks for required dependencies (Java, PostgreSQL)

Sources: [wixsrc/Setup.wxs:1-434](), [wixsrc/Setup-en-us.wxl:1-54](), [wixsrc/Exporters.wxs:1-52]()

## Versioning

BinNavi uses semantic versioning with the following version components:

| Component | Value | Source |
|-----------|-------|--------|
| Project Name | BinNavi | Constants.java |
| Project Version | 6.0.1 | Constants.java |
| Project Short Version | 6.1 | Constants.java |
| Build Revision | Git revision | Generated during build |

The build process automatically incorporates the Git revision into the build, allowing for precise version tracking.

Sources: [src/main/java/com/google/security/zynamics/binnavi/Resources/Constants.java:20-42]()

## Further Information

- For information about the database system, see [Database System](#4)
- For information about importing data from IDA Pro, see [Data Import/Export](#4.2)
- For information about the core architecture, see [System Architecture](#2)

---

