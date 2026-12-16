<!-- source: DeepWiki mcp.deepwiki.com · repo cmu-sei/pharos · page 5 Other Analysis Tools · fetched 2026-11-16 -->

# Other Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [scripts/build_prereqs.bash](scripts/build_prereqs.bash)
- [tools/apianalyzer/CMakeLists.txt](tools/apianalyzer/CMakeLists.txt)
- [tools/fn2yara/fn2yara.cpp](tools/fn2yara/fn2yara.cpp)

</details>



This page documents the collection of specialized binary analysis tools provided by Pharos beyond the primary OOAnalyzer system. These tools focus on specific analysis tasks such as signature generation, API usage analysis, execution path analysis, and function call parameter analysis. For information about the object-oriented analysis features, see [Object-Oriented Analysis](#4).

```mermaid
graph TD
    libpharos["libpharos Core Library"] --> Fn2Yara["Fn2Yara"]
    libpharos --> APIAnalyzer["APIAnalyzer"]
    libpharos --> PathAnalyzer["PathAnalyzer"]
    libpharos --> CallAnalyzer["CallAnalyzer"]
    
    Fn2Yara --> YARASignatures["YARA Signatures<br>for Binary Matching"]
    APIAnalyzer --> ApiPatterns["API Usage Pattern<br>Analysis"]
    PathAnalyzer --> ExecutionPaths["Execution Path<br>Analysis"]
    CallAnalyzer --> FunctionParams["Function Call<br>Parameter Analysis"]
```

*Diagram: Pharos Analysis Tools Overview*

Sources: [tools/fn2yara/fn2yara.cpp:1-689](), [tools/apianalyzer/CMakeLists.txt:1-41](), [CMakeLists.txt:121-124]()

## Fn2Yara

Fn2Yara is a tool designed to automatically generate YARA signatures from binary executables. It helps analysts find similarities between binaries by creating position-independent signatures for functions that can be matched across different compilations or variants of the same code.

### Key Features

- Automatically generates YARA rules from functions in binary files
- Makes signatures position-independent by identifying and wildcarding address references
- Allows customization of rule generation parameters
- Can operate in comparison mode to generate a single rule that matches all instruction blocks
- Supports filtering functions based on instruction count and other criteria

### Workflow

```mermaid
flowchart LR
    BinaryExecutable["Binary Executable"] --> FunctionExtraction["Function Extraction"]
    FunctionExtraction --> BlockAnalysis["Instruction Block Analysis"]
    BlockAnalysis --> PICGeneration["Position-Independent<br>Code Generation"]
    PICGeneration --> YARACreation["YARA Rule Creation"]
    YARACreation --> YARAFile["YARA Signature File"]
```

*Diagram: Fn2Yara Workflow*

Sources: [tools/fn2yara/fn2yara.cpp:404-636]()

### Command Line Options

| Option | Description |
|--------|-------------|
| `--output-filename`, `-o` | Output filename (defaults to input filename with .yara suffix) |
| `--min-instructions`, `-m` | Minimum number of instructions for a block to be included (default: 5) |
| `--max-string-bytes`, `-M` | Maximum size for a YARA string in bytes (default: 10000) |
| `--basic-blocks`, `-B` | Split rules strictly by basic blocks |
| `--comparison`, `-c` | Output a single rule that matches all instruction blocks |
| `--threshold`, `-T` | Percentage threshold for matches in a rule (default: 100.0%) |
| `--prefix`, `-p` | Prefix for rule names |
| `--address-only`, `-a` | Only output addresses of candidate functions |
| `--include-thunks` | Include thunks in output |

Sources: [tools/fn2yara/fn2yara.cpp:27-56]()

### Implementation Details

Fn2Yara works by:

1. Analyzing each function in the binary using the `FnToYaraAnalyzer` class
2. Identifying blocks of contiguous instructions
3. Identifying and wildcarding memory addresses in the instruction bytes
4. Generating YARA-compatible strings representing the byte patterns
5. Creating rules with appropriate conditions based on user settings

The tool has two methods for making signatures position-independent:
1. The original method searches for integer constants that might be addresses
2. A newer method examines the AST structure of instructions to more precisely identify address operands

Sources: [tools/fn2yara/fn2yara.cpp:59-637]()

## APIAnalyzer

APIAnalyzer is a tool for identifying and analyzing API usage patterns in binaries. It helps analysts understand how a program interacts with external libraries and the operating system.

### Components

```mermaid
graph TD
    APIAnalyzer["APIAnalyzer"] --> APIDict["API Dictionary<br>Lookup"]
    APIAnalyzer --> APIGraphGen["API Graph<br>Generator"]
    APIDict --> SignatureMatching["Signature<br>Matching"]
    APIGraphGen --> CallSequenceAnalysis["Call Sequence<br>Analysis"]
    SignatureMatching --> PatternIdentification["Pattern<br>Identification"]
    CallSequenceAnalysis --> GraphVisualization["Graph<br>Visualization"]
```

*Diagram: APIAnalyzer Components*

Sources: [tools/apianalyzer/CMakeLists.txt:1-41]()

### Key Features

- Identifies API calls in binary code
- Maps relationships between API calls
- Generates API call graphs
- Matches against known API usage patterns
- Supports custom signature definitions via JSON

The APIAnalyzer system includes several components:
- `apianalyzer`: The main analysis tool
- `apigraphgen`: Utility for generating API call graphs
- `sig.json`: Signature definitions for known API patterns

Sources: [tools/apianalyzer/CMakeLists.txt:1-41]()

## PathAnalyzer

PathAnalyzer is a tool for analyzing execution paths through binary code. It helps identify possible execution flows and understand program behavior under different conditions.

### Capabilities

```mermaid
flowchart TD
    BinaryInput["Binary Input"] --> PathAnalyzer["PathAnalyzer"]
    PathAnalyzer --> ControlFlow["Control Flow<br>Analysis"]
    PathAnalyzer --> SymbolicExecution["Symbolic<br>Execution"]
    ControlFlow --> PathExtraction["Path<br>Extraction"]
    SymbolicExecution --> ConstraintAnalysis["Constraint<br>Analysis"]
    PathExtraction --> PathGraph["Path Graph"]
    ConstraintAnalysis --> FeasibilityAnalysis["Path Feasibility<br>Analysis"]
```

*Diagram: PathAnalyzer Workflow*

Sources: [CMakeLists.txt:121-124]()

PathAnalyzer leverages the symbolic execution capabilities in the libpharos core library to:
- Trace possible execution paths through a binary
- Identify branch conditions and their dependencies
- Analyze path feasibility based on constraints
- Help understand complex control flows in the absence of source code

## CallAnalyzer

CallAnalyzer is a specialized tool for analyzing function call parameters and return values in binary code. It helps understand data flow between functions and API usage patterns.

### Features

```mermaid
flowchart TD
    BinaryInput["Binary Input"] --> CallAnalyzer["CallAnalyzer"]
    CallAnalyzer --> FunctionIdentification["Function<br>Identification"]
    CallAnalyzer --> CallSiteAnalysis["Call Site<br>Analysis"]
    FunctionIdentification --> ParameterExtraction["Parameter<br>Extraction"]
    CallSiteAnalysis --> ArgumentAnalysis["Argument Value<br>Analysis"]
    ParameterExtraction --> CallingConvention["Calling Convention<br>Determination"]
    ArgumentAnalysis --> DataFlowAnalysis["Data Flow<br>Analysis"]
```

*Diagram: CallAnalyzer Capabilities*

Sources: [CMakeLists.txt:121-124]()

CallAnalyzer focuses on:
- Identifying function call sites in the binary
- Recovering function parameter count and types
- Analyzing parameter values at call sites
- Tracking how values flow between function calls
- Helping understand the semantics of functions without source code

## Building and Running the Tools

All analysis tools are built as part of the standard Pharos build process. You can build and install them using:

```
$ mkdir build
$ cd build
$ cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
$ make
$ sudo make install
```

After installation, the tools are available in the bin directory of your installation path.

Sources: [INSTALL.md:67-325](), [Dockerfile:1-25](), [scripts/build_prereqs.bash:1-77]()

## Common Options

All Pharos tools share a common set of options for configuration, including:

- **Input file specification**: Path to the binary file to analyze
- **Verbosity control**: Options to control the level of logging detail
- **Threading options**: Control of parallel execution
- **Output format control**: Options for formatting the analysis results

For more information on building and installing these tools, see the [Build and Installation](#2) section of the documentation.

---

