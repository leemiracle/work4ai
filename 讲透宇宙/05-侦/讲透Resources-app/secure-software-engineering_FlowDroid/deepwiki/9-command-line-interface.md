<!-- source: DeepWiki mcp.deepwiki.com · repo secure-software-engineering/FlowDroid · page 9 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [soot-infoflow-android/pom.xml](soot-infoflow-android/pom.xml)
- [soot-infoflow-cmd/pom.xml](soot-infoflow-cmd/pom.xml)
- [soot-infoflow-integration/pom.xml](soot-infoflow-integration/pom.xml)
- [soot-infoflow-summaries/pom.xml](soot-infoflow-summaries/pom.xml)
- [soot-infoflow/pom.xml](soot-infoflow/pom.xml)
- [soot-infoflow/src/soot/jimple/infoflow/solver/executors/InterruptableExecutor.java](soot-infoflow/src/soot/jimple/infoflow/solver/executors/InterruptableExecutor.java)

</details>



## Purpose and Scope

The `soot-infoflow-cmd` module provides a command-line interface for running FlowDroid analyses from the terminal without writing custom Java code. This module serves as a convenient wrapper around the core analysis components, enabling users to analyze Android APK files and Java applications through command-line arguments and configuration files.

For programmatic usage of the FlowDroid API, see the core framework documentation in [Analysis Engine and Configuration](#2.1). For details on Android-specific setup, see [Setup and Orchestration](#5.1).

**Sources:** [soot-infoflow-cmd/pom.xml:1-154]()

## Module Architecture

The command-line module is the top-level user-facing component in FlowDroid's architecture. It integrates all major subsystems into a single executable JAR.

```mermaid
graph TB
    CLI["soot-infoflow-cmd<br/>Command-line Interface"]
    Android["soot-infoflow-android<br/>Android Analysis"]
    Summaries["soot-infoflow-summaries<br/>Method Summaries"]
    Core["soot-infoflow<br/>Core Analysis Engine"]
    
    Main["MainClass<br/>Entry Point"]
    Parser["Apache Commons CLI<br/>Argument Parser"]
    Logger["SLF4J Simple<br/>Console Logger"]
    
    CLI --> Main
    CLI --> Parser
    CLI --> Logger
    
    Main --> Android
    Main --> Summaries
    
    Android --> Core
    Summaries --> Core
    
    style CLI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Main fill:#e8e8e8,stroke:#333,stroke-width:1px
```

**Sources:** [soot-infoflow-cmd/pom.xml:128-153](), [pom.xml:64-70]()

### Dependencies

| Module | Purpose | Version Reference |
|--------|---------|-------------------|
| `soot-infoflow-android` | Android-specific analysis capabilities | `${revision}` |
| `soot-infoflow-summaries` | StubDroid method summary support | `${revision}` |
| `commons-cli` | Command-line argument parsing | `${apache-commons-cli.version}` |
| `slf4j-simple` | Console logging output | `${slf4j.version}` |

The CLI module does not have direct dependencies on `soot-infoflow` core because `soot-infoflow-android` transitively provides it.

**Sources:** [soot-infoflow-cmd/pom.xml:128-152](), [pom.xml:36]()

## Building the Executable JAR

The module is configured to produce an executable JAR with all dependencies bundled, making it easy to distribute and run.

### Maven Build Configuration

```mermaid
flowchart LR
    Source["Source Code<br/>src/"]
    Compile["Maven Compiler"]
    Classes["Compiled Classes<br/>build/classes/"]
    Assembly["Maven Assembly"]
    JAR["soot-infoflow-cmd.jar<br/>(with dependencies)"]
    
    Source --> Compile
    Compile --> Classes
    Classes --> Assembly
    Assembly --> JAR
    
    Manifest["Manifest<br/>MainClass: soot.jimple.infoflow.cmd.MainClass"]
    Assembly --> Manifest
    Manifest --> JAR
```

The build process is configured in [soot-infoflow-cmd/pom.xml:17-101]():

1. **Compilation** - Source directory `src/` is compiled to `build/classes/` 
2. **JAR Packaging** - Maven JAR plugin creates the base JAR with manifest specifying `soot.jimple.infoflow.cmd.MainClass` as the main class
3. **Assembly** - Maven Assembly plugin bundles all dependencies into a single executable JAR named `soot-infoflow-cmd.jar`

### Build Commands

```bash
# Build all FlowDroid modules including CLI
mvn package

# Build only the CLI module with dependencies
mvn package -pl soot-infoflow-cmd

# Skip tests during build
mvn package -DskipTests

# Build and install to local Maven repository
mvn install
```

The assembled JAR file will be located at:
```
soot-infoflow-cmd/target/soot-infoflow-cmd-jar-with-dependencies.jar
```

**Sources:** [soot-infoflow-cmd/pom.xml:17-101](), [soot-infoflow-cmd/pom.xml:34-46](), [soot-infoflow-cmd/pom.xml:76-100]()

## Main Entry Point

The command-line interface is implemented through the `MainClass` class, which serves as the entry point for all CLI operations.

```mermaid
classDiagram
    class MainClass {
        +main(String[] args)
    }
    
    class SetupApplication {
        +calculateSourcesSinksEntrypoints()
        +runInfoflow()
    }
    
    class InfoflowConfiguration {
        +setCallgraphAlgorithm()
        +setAliasingAlgorithm()
        +setCodeEliminationMode()
    }
    
    class InfoflowResults {
        +getResults()
        +isEmpty()
    }
    
    MainClass --> SetupApplication : "orchestrates"
    MainClass --> InfoflowConfiguration : "configures"
    SetupApplication --> InfoflowResults : "produces"
    
    class CommandLineParser {
        <<Apache Commons CLI>>
        +parse(Options, String[])
    }
    
    MainClass --> CommandLineParser : "uses"
```

The `MainClass` class coordinates the following activities:

1. **Argument Parsing** - Uses Apache Commons CLI to parse command-line arguments
2. **Configuration Setup** - Constructs `InfoflowConfiguration` from parsed arguments
3. **Analysis Initialization** - Creates and configures `SetupApplication` for Android analysis
4. **Execution** - Triggers the analysis through `SetupApplication.runInfoflow()`
5. **Result Handling** - Processes and outputs `InfoflowResults` to files or console

**Sources:** [soot-infoflow-cmd/pom.xml:42](), [soot-infoflow-cmd/pom.xml:87](), [soot-infoflow-cmd/pom.xml:140-143]()

## Command-Line Options Structure

Based on the module's dependencies and typical FlowDroid usage patterns, the CLI supports command-line options organized into several categories:

```mermaid
graph TB
    subgraph "Input Options"
        APK["--apk<br/>APK file path"]
        Platform["--platforms<br/>Android platform JARs"]
        Sources["--sourcessinks<br/>Source/sink definitions"]
        Summaries["--summaries<br/>Method summary files"]
    end
    
    subgraph "Analysis Configuration"
        Callgraph["--callgraph<br/>CHA/SPARK/VTA/RTA"]
        Aliasing["--aliasing<br/>Flow-sensitive/PtsBased"]
        Timeout["--timeout<br/>Analysis timeout"]
        Paths["--paths<br/>Path reconstruction"]
    end
    
    subgraph "Output Options"
        Output["--output<br/>Output file path"]
        Format["--format<br/>XML/JSON/Text"]
        Stats["--stats<br/>Statistics output"]
    end
    
    MainClass["MainClass.main()"]
    
    APK --> MainClass
    Platform --> MainClass
    Sources --> MainClass
    Summaries --> MainClass
    Callgraph --> MainClass
    Aliasing --> MainClass
    Timeout --> MainClass
    Paths --> MainClass
    Output --> MainClass
    Format --> MainClass
    Stats --> MainClass
    
    MainClass --> SetupApp["SetupApplication"]
    MainClass --> Config["InfoflowConfiguration"]
```

The Apache Commons CLI library ([soot-infoflow-cmd/pom.xml:140-143]()) provides the parsing framework for these options, supporting both short and long option names, required vs. optional arguments, and automatic help text generation.

**Sources:** [soot-infoflow-cmd/pom.xml:140-143]()

## Analysis Workflow

The CLI orchestrates the complete analysis workflow by coordinating multiple FlowDroid subsystems:

```mermaid
sequenceDiagram
    participant User
    participant MainClass
    participant CommandLineParser
    participant SetupApplication
    participant InfoflowConfiguration
    participant Infoflow
    participant ResultSerializer
    
    User->>MainClass: java -jar soot-infoflow-cmd.jar [options]
    MainClass->>CommandLineParser: parse(args)
    CommandLineParser-->>MainClass: CommandLine object
    
    MainClass->>InfoflowConfiguration: create and configure
    Note over MainClass,InfoflowConfiguration: Set callgraph algorithm<br/>aliasing mode, timeouts, etc.
    
    MainClass->>SetupApplication: new SetupApplication(apkPath, platformPath)
    MainClass->>SetupApplication: setConfig(config)
    MainClass->>SetupApplication: calculateSourcesSinksEntrypoints(sourcesAndSinks)
    
    SetupApplication->>Infoflow: runInfoflow(sourceSinkManager)
    Note over Infoflow: IFDS Analysis<br/>Taint Propagation<br/>Path Building
    Infoflow-->>SetupApplication: InfoflowResults
    
    SetupApplication-->>MainClass: InfoflowResults
    MainClass->>ResultSerializer: serializeResults(results, outputFile)
    ResultSerializer-->>User: Results written to file
```

This sequence demonstrates how the CLI bridges user input to the core analysis engine:

1. **Parsing Phase** - Command-line arguments are parsed into structured options
2. **Configuration Phase** - `InfoflowConfiguration` is constructed with analysis parameters
3. **Setup Phase** - `SetupApplication` is initialized for Android-specific processing
4. **Analysis Phase** - Core taint analysis runs through the IFDS solver
5. **Output Phase** - Results are serialized to the specified output format

**Sources:** [soot-infoflow-cmd/pom.xml:128-143]()

## Integration with Core Components

The CLI module serves as the integration layer between command-line input and FlowDroid's internal components:

```mermaid
graph TB
    subgraph "CLI Layer"
        MainClass["MainClass"]
        ArgParser["Argument Parser<br/>(Commons CLI)"]
    end
    
    subgraph "Android Module"
        SetupApp["SetupApplication<br/>Orchestrator"]
        Manifest["ProcessManifest<br/>Manifest Parser"]
        Callbacks["CallbackAnalyzer<br/>Callback Discovery"]
        SSManager["AndroidSourceSinkManager"]
    end
    
    subgraph "Summaries Module"
        SummaryProvider["IMethodSummaryProvider<br/>EagerSummaryProvider"]
        TaintWrapper["SummaryTaintWrapper"]
    end
    
    subgraph "Core Module"
        Infoflow["Infoflow<br/>Analysis Engine"]
        Config["InfoflowConfiguration"]
        Results["InfoflowResults"]
    end
    
    MainClass --> ArgParser
    ArgParser --> Config
    
    MainClass --> SetupApp
    MainClass --> SummaryProvider
    
    SetupApp --> Manifest
    SetupApp --> Callbacks
    SetupApp --> SSManager
    SetupApp --> Infoflow
    
    SummaryProvider --> TaintWrapper
    TaintWrapper --> Infoflow
    
    Config --> Infoflow
    Infoflow --> Results
    Results --> MainClass
    
    style MainClass fill:#f0f0f0,stroke:#333,stroke-width:2px
```

### Configuration Mapping

The CLI translates command-line arguments to `InfoflowConfiguration` settings:

| CLI Option | Configuration Method | Effect |
|------------|---------------------|--------|
| `--callgraph` | `setCallgraphAlgorithm()` | Selects CHA, SPARK, VTA, or RTA |
| `--aliasing` | `setAliasingAlgorithm()` | Configures alias analysis precision |
| `--timeout` | `setDataFlowTimeout()` | Sets maximum analysis time |
| `--paths` | `setPathConfiguration()` | Enables/disables path reconstruction |
| `--nocallbacks` | Affects callback discovery | Skips Android callback analysis |

### Android Analysis Integration

For Android APK analysis, the CLI primarily interacts with `SetupApplication` ([soot-infoflow-android/pom.xml:1-178]()), which handles:

- **Manifest Parsing** - Extracting components and permissions
- **Callback Discovery** - Finding lifecycle and UI callbacks
- **Entry Point Generation** - Creating synthetic main methods
- **Source/Sink Management** - Loading Android-specific taint specifications

### Summary Integration

When method summaries are specified via command-line options, the CLI configures the `SummaryTaintWrapper` ([soot-infoflow-summaries/pom.xml:1-254]()):

1. Loads XML summary files from specified directories
2. Creates `IMethodSummaryProvider` instance
3. Wraps provider in `SummaryTaintWrapper`
4. Attaches wrapper to `InfoflowConfiguration`

**Sources:** [soot-infoflow-cmd/pom.xml:128-152](), [soot-infoflow-android/pom.xml:129-177](), [soot-infoflow-summaries/pom.xml:178-253]()

## Logging and Output

The CLI module includes `slf4j-simple` as a dependency to provide console output during analysis:

```mermaid
graph LR
    Infoflow["Analysis Engine"]
    Logger["SLF4J Logger"]
    Console["Console Output"]
    
    Config["--loglevel<br/>Command-line option"]
    SimpleLogger["SimpleLogger<br/>Configuration"]
    
    Config --> SimpleLogger
    SimpleLogger --> Logger
    
    Infoflow --> Logger
    Logger --> Console
    
    subgraph "Log Levels"
        ERROR["ERROR"]
        WARN["WARN"]
        INFO["INFO"]
        DEBUG["DEBUG"]
    end
    
    SimpleLogger --> ERROR
    SimpleLogger --> WARN
    SimpleLogger --> INFO
    SimpleLogger --> DEBUG
```

The SLF4J Simple logger ([soot-infoflow-cmd/pom.xml:147-152]()) outputs directly to the console, making it suitable for command-line use where users need immediate feedback on analysis progress.

**Sources:** [soot-infoflow-cmd/pom.xml:147-152](), [pom.xml:30]()

## Executable JAR Usage

The assembled JAR can be executed directly from the command line:

```bash
# Basic Android APK analysis
java -jar soot-infoflow-cmd.jar \
  --apk /path/to/app.apk \
  --platforms /path/to/android/platforms \
  --sourcessinks /path/to/SourcesAndSinks.txt \
  --output results.xml

# Analysis with method summaries
java -jar soot-infoflow-cmd.jar \
  --apk /path/to/app.apk \
  --platforms /path/to/android/platforms \
  --sourcessinks /path/to/SourcesAndSinks.txt \
  --summaries /path/to/summaries/directory \
  --output results.xml

# Analysis with custom configuration
java -jar soot-infoflow-cmd.jar \
  --apk /path/to/app.apk \
  --platforms /path/to/android/platforms \
  --sourcessinks /path/to/SourcesAndSinks.txt \
  --callgraph SPARK \
  --aliasing FlowSensitive \
  --timeout 300 \
  --output results.xml
```

The manifest in the JAR ([soot-infoflow-cmd/pom.xml:39-45]()) specifies `soot.jimple.infoflow.cmd.MainClass` as the entry point, enabling direct execution without specifying the main class.

**Sources:** [soot-infoflow-cmd/pom.xml:34-46](), [soot-infoflow-cmd/pom.xml:84-89]()

## Module Build Outputs

The build process produces multiple artifacts:

| Artifact | Location | Purpose |
|----------|----------|---------|
| Classes JAR | `build/classes/soot-infoflow-cmd-classes.jar` | Compiled classes only |
| Sources JAR | `target/soot-infoflow-cmd-[version]-sources.jar` | Source code archive |
| Javadoc JAR | `target/soot-infoflow-cmd-[version]-javadoc.jar` | API documentation |
| Executable JAR | `target/soot-infoflow-cmd-jar-with-dependencies.jar` | Standalone executable |

The executable JAR with dependencies ([soot-infoflow-cmd/pom.xml:76-100]()) is the primary distribution artifact, containing all required libraries bundled together.

**Sources:** [soot-infoflow-cmd/pom.xml:17-101](), [soot-infoflow-cmd/pom.xml:34-46](), [soot-infoflow-cmd/pom.xml:47-75](), [soot-infoflow-cmd/pom.xml:76-100]()

## Maven Profiles and Deployment

The module supports the `deploy` profile for artifact signing and publishing:

```mermaid
graph TB
    Build["mvn package"]
    Sign["GPG Signing<br/>(deploy profile)"]
    Central["Maven Central"]
    
    Build --> Regular["Regular Build<br/>Local artifacts"]
    Build --> Deploy["mvn package -P deploy"]
    
    Deploy --> Sign
    Sign --> Verify["verify phase"]
    Verify --> Central
    
    subgraph "Artifacts Signed"
        JAR["*.jar"]
        POM["*.pom"]
        Sources["*-sources.jar"]
        Javadoc["*-javadoc.jar"]
    end
    
    Sign --> JAR
    Sign --> POM
    Sign --> Sources
    Sign --> Javadoc
```

When the `deploy` profile is activated ([soot-infoflow-cmd/pom.xml:104-125]()), Maven GPG plugin signs all artifacts during the verify phase, preparing them for publication to Maven Central repository.

**Sources:** [soot-infoflow-cmd/pom.xml:104-125](), [pom.xml:125-163]()