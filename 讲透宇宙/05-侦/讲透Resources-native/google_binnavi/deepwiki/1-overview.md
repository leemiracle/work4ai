<!-- source: DeepWiki mcp.deepwiki.com · repo google/binnavi · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [build.xml](build.xml)
- [pom.xml](pom.xml)
- [src/main/java/com/google/security/zynamics/binnavi/Resources/Constants.java](src/main/java/com/google/security/zynamics/binnavi/Resources/Constants.java)
- [wixsrc/Exporters.wxs](wixsrc/Exporters.wxs)
- [wixsrc/Setup-en-us.wxl](wixsrc/Setup-en-us.wxl)
- [wixsrc/Setup.wxs](wixsrc/Setup.wxs)

</details>



BinNavi is a binary analysis IDE designed for inspecting, navigating, editing, and annotating control-flow-graphs of disassembled code. It enables users to analyze executable callgraphs, collect and combine execution traces, and collaborate with other analysts through a shared database system.

For detailed information about the system architecture, see [System Architecture](#2). For build and installation instructions, see [Build and Installation](#3).

Sources: [README.md:5-10](), [src/main/java/com/google/security/zynamics/binnavi/Resources/Constants.java:28-35]()

## Purpose and Capabilities

BinNavi provides a comprehensive platform for reverse engineering and binary analysis with the following key capabilities:

- Visualization and navigation of disassembled code through a graph-based interface
- Editing and annotation of control-flow-graphs
- Collection and analysis of execution traces
- Collaboration among analysts via a shared PostgreSQL database
- Binary instrumentation through debugging clients

The system requires a PostgreSQL database for storing disassemblies, comments, and traces. It interfaces with disassemblers like IDA Pro, which export disassembled code to the database for BinNavi to analyze.

Sources: [README.md:5-10](), [README.md:87-93]()

## System Components

### High-level System Architecture

```mermaid
graph TD
    subgraph "BinNavi Application"
        CMain["com.google.security.zynamics.binnavi.CMain"] --> BinNaviCore["BinNavi Core"]
        BinNaviCore --> Database["Database System"]
        BinNaviCore --> GUI["Graph Visualization (ZyGraph)"]
        BinNaviCore --> REIL["REIL Translation System"]
        BinNaviCore --> Debug["Debug Client System"]
    end
    
    subgraph "External Dependencies"
        PostgreSQL[("PostgreSQL Database")]
        yFiles["yFiles Graph Library"]
        IDA["IDA Pro"]
        DynamoRIO["DynamoRIO"]
    end
    
    Database <--> PostgreSQL
    GUI --> yFiles
    BinNaviCore <--> IDA
    Debug <--> DynamoRIO
    
    subgraph "Data Flow"
        IDA -- "BinExport Plugin" --> PostgreSQL
        PostgreSQL -- "Modules/Functions" --> BinNaviCore
        BinNaviCore -- "Analysis" --> GUI
    end
```

BinNavi consists of four main subsystems working together:

1. **Database System**: Manages interaction with the PostgreSQL database, storing and retrieving disassembled code, comments, and analysis results. For details, see [Database System](#4).

2. **GUI System (ZyGraph)**: Provides graph visualization capabilities using the commercial yFiles library, allowing users to interact with control-flow graphs and callgraphs. For details, see [GUI System (ZyGraph)](#5).

3. **REIL Translation System**: Converts architecture-specific instructions to Reverse Engineering Intermediate Language for architecture-independent analysis. For details, see [REIL Translation System](#6).

4. **Debug Client System**: Enables dynamic analysis through debugging and instrumentation. For details, see [Debug Client System](#7).

Sources: [README.md:87-93](), [build.xml:179-236]()

### Package and Component Structure

```mermaid
graph TD
    subgraph "Project Organization"
        BinNaviApp["BinNavi Application (binnavi-all.jar)"]
        
        subgraph "Core Libraries"
            ZyLib["ZyLib (zylib.jar)"]
            REIL["REIL (reil.jar)"]
            BinNaviCore["BinNavi Core (binnavi.jar)"]
        end
        
        subgraph "yFiles Integration"
            YFilesWrap["yFiles Wrapper (yfileswrap-obfuscated.jar)"]
            YFilesPackages["com.google.security.zynamics.*.yfileswrap"]
        end
        
        subgraph "IDA Integration"
            BinExport["IDA BinExport Plugin (zynamics_binexport_9.plw/p64)"]
        end
    end
    
    ZyLib --> BinNaviApp
    REIL --> BinNaviApp
    BinNaviCore --> BinNaviApp
    YFilesWrap --> BinNaviApp
    
    BinExport -- "Exports to" --> PostgreSQL[("PostgreSQL Database")]
    PostgreSQL -- "Imports from" --> BinNaviApp
    
    YFilesPackages --> YFilesWrap
```

The BinNavi codebase is organized into several Java packages:

- `com.google.security.zynamics.binnavi`: Main application code
- `com.google.security.zynamics.zylib`: Utility library used by BinNavi
- `com.google.security.zynamics.reil`: REIL translation system
- `com.google.security.zynamics.common`: Common utilities
- `*.yfileswrap`: Packages containing code that interfaces with yFiles (pre-built and obfuscated)

Sources: [README.md:29-39](), [build.xml:125-132](), [build.xml:222-237]()

## REIL Translation System

The REIL (Reverse Engineering Intermediate Language) Translation System is a key component of BinNavi that converts architecture-specific assembly instructions into a simplified, architecture-independent representation for analysis.

```mermaid
graph TD
    subgraph "REIL Translation System"
        Translators["Instruction Translators"] --> REILInstr["REIL Instructions"]
        REILInstr --> Interpreter["REIL Interpreter"]
        
        subgraph "Architecture-Specific Translators"
            X86Trans["x86 Translators"]
            ARMTrans["ARM Translators"]
            MIPSTrans["MIPS Translators"]
            PPCTrans["PowerPC Translators"]
        end
        
        X86Trans --> Translators
        ARMTrans --> Translators
        MIPSTrans --> Translators
        PPCTrans --> Translators
    end
    
    subgraph "x86 Translators Example"
        AndTrans["AndTranslator"]
        RorTrans["RorTranslator"]
        BsfBsrTrans["BsfBsrTranslatorCommon"]
        SubTrans["SubTranslator"]
    end
    
    X86Trans --- AndTrans
    X86Trans --- RorTrans
    X86Trans --- BsfBsrTrans
    X86Trans --- SubTrans
    
    Interpreter --> Analysis["Analysis Results"]
```

The REIL system supports multiple architectures (x86, ARM, MIPS, PowerPC) and provides a foundation for architecture-independent code analysis. For more detailed information on specific translator implementations, see [REIL Translation System](#6).

Sources: [build.xml:159-177]()

## Database System

BinNavi uses a PostgreSQL database to store all disassembled code, analysis results, and user annotations.

```mermaid
graph TD
    subgraph "Database System"
        SQLAPI["SQL Provider API"]
        PostgreSQLProvider["PostgreSQL Provider"]
        Functions["PostgreSQL Functions"]
        DataModel["Data Model"]
    end
    
    Functions --> DBFuncs["PostgreSQLDatabaseFunctions"]
    Functions --> SectionFuncs["PostgreSQLSectionFunctions"]
    Functions --> CommentFuncs["PostgreSQLCommentFunctions"]
    Functions --> ImportFuncs["PostgreSQLDataImporter"]
    
    PostgreSQLProvider --> Functions
    SQLAPI --> PostgreSQLProvider
    
    subgraph "Data Objects"
        Module["Module"]
        Project["Project"]
        Function["Function"]
        Instruction["Instruction"]
        Section["Section"]
        Comment["Comment"]
    end
    
    DataModel --> Module
    DataModel --> Project
    DataModel --> Function
    DataModel --> Instruction
    DataModel --> Section
    DataModel --> Comment
    
    Functions <--> DataModel
```

The Database System handles:
- Storage and retrieval of disassembled code
- User-added annotations and comments
- Project organization and management
- Module and function metadata

For details on the database schema and operations, see [Database System](#4).

Sources: [README.md:87-93](), [pom.xml:77-80]()

## Build System

BinNavi uses a combination of Maven and Ant for its build process:

```mermaid
graph TD
    subgraph "Build System"
        Maven["Maven"] --> Dependencies["Dependency Management"]
        Ant["Ant"] --> BuildTargets["Build Targets"]
        
        BuildTargets --> YFilesWrap["build-yfiles-wrapper-jar"]
        BuildTargets --> ZylibJar["build-zylib-jar"]
        BuildTargets --> ReilJar["build-reil-jar"]
        BuildTargets --> BinNaviJar["build-binnavi-jar"]
        BuildTargets --> BinNaviFatJar["build-binnavi-fat-jar"]
        
        ZylibJar --> ReilJar
        ReilJar --> BinNaviJar
        BinNaviJar --> BinNaviFatJar
        YFilesWrap --> BinNaviFatJar
        Dependencies --> BinNaviFatJar
    end
    
    subgraph "yFiles Integration"
        YFilesJars["y.jar, ysvg.jar"]
        Proguard["ProGuard Obfuscation"]
        YFilesSource["yfileswrap Source"]
        
        YFilesJars --> YFilesWrap
        YFilesSource --> YFilesWrap
        YFilesWrap --> Proguard
        Proguard --> ObfuscatedJar["yfileswrap-obfuscated.jar"]
    end
    
    ObfuscatedJar --> Dependencies
```

The build process handles several key aspects:

1. **Commercial yFiles Integration**: BinNavi uses the commercial yFiles library for graph visualization. To comply with licensing requirements, code that interfaces with yFiles is separated into `yfileswrap` packages and obfuscated.

2. **Component Structure**: The project is built in layers:
   - `zylib.jar`: Core utilities
   - `reil.jar`: REIL translation system (depends on zylib)
   - `binnavi.jar`: Main application (depends on zylib and reil)
   - `binnavi-all.jar`: Self-contained JAR with all dependencies

3. **Build Commands**:
   ```
   mvn dependency:copy-dependencies
   ant build-binnavi-fat-jar
   ```

Sources: [README.md:73-92](), [.travis.yml:6-8](), [build.xml:5-238]()

## Dependencies

BinNavi relies on several external components and libraries:

| Dependency | Version | Purpose |
|------------|---------|---------|
| PostgreSQL | 9.4+ | Database for storing disassemblies |
| yFiles | - | Commercial graph visualization library |
| Java | 11+ | Runtime environment |
| IDA Pro | - | Disassembler (for initial export) |
| DynamoRIO | - | Dynamic binary instrumentation |
| Guava | 18.0 | Google core libraries |
| JIDE OSS | 3.6.9 | UI components |
| Batik | 1.12 | SVG handling |
| Jython | 2.5.3 | Python scripting support |

Sources: [pom.xml:34-116](), [build.xml:16-58](), [README.md:114-124]()

## IDA Pro Integration

BinNavi includes a plugin for IDA Pro called BinExport that exports disassembled code from IDA into the PostgreSQL database format that BinNavi requires. When running BinNavi, users can configure the path to IDA and install the plugin if needed.

Sources: [README.md:114-126](), [wixsrc/Exporters.wxs:25-33]()

## Development Status

As of 2020, the BinNavi project is no longer under active development, as noted in the project README.

Sources: [README.md:12]()

---

