# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ledger.1](doc/ledger.1)
- [doc/ledger3.texi](doc/ledger3.texi)
- [src/global.cc](src/global.cc)
- [src/journal.cc](src/journal.cc)
- [src/journal.h](src/journal.h)
- [src/main.cc](src/main.cc)
- [src/precmd.cc](src/precmd.cc)
- [src/pyinterp.cc](src/pyinterp.cc)
- [src/pyinterp.h](src/pyinterp.h)
- [src/session.cc](src/session.cc)
- [src/session.h](src/session.h)
- [src/system.hh.in](src/system.hh.in)
- [src/utils.cc](src/utils.cc)
- [src/utils.h](src/utils.h)

</details>



Ledger is a powerful command-line accounting system that provides double-entry accounting capabilities through a text-based interface. Unlike traditional accounting software with graphical interfaces, Ledger is designed to be a "fat-free" tool that processes journal entries stored in plain text files, offering flexibility, scriptability, and excellent integration with version control systems.

This overview explains the purpose, architecture, and key components of the Ledger codebase, providing a foundation for understanding how the system functions.

## Core Philosophy and Approach

Ledger's fundamental philosophy is reflected in this excerpt from the documentation:

> "What it does offer is a double-entry accounting journal with all the flexibility and muscle of its modern day cousins, without any of the fat. Think of it as the Bran Muffin of accounting tools."

Ledger achieves this by:
- Using plain text files as the primary data source
- Offering a command-line interface for all operations
- Never modifying input files (reports only)
- Supporting multiple currencies and commodities
- Providing powerful reporting capabilities

For installation instructions, see [Installation and Build System](#1.1). For command-line usage, see [Command-Line Interface](#1.2).

## System Architecture

### High-Level Component Architecture

```mermaid
graph TD
    CLI["Command Line Interface"] --> GlobalScope
    GlobalScope["global_scope_t"] --> Session
    Session["session_t"] --> Journal
    Session --> Report
    
    Journal["journal_t"] --> Account
    Journal --> Xact
    
    Xact["xact_t/Transaction"] --> Post
    
    Post["post_t/Posting"] --> Account
    Post --> Amount
    
    Amount["amount_t"] --> Commodity
    Amount --> Value
    
    Report["report_t"] --> Filters
    Report --> Format
    Report --> Output
    
    Expression["expr_t/op_t"] -.-> Report
    Expression -.-> Value
    
    Parser["textual.cc"] --> Journal
    
    Value["value_t"] --> Balance
    Balance["balance_t"] --> Amount
    
    subgraph "Core Data Model"
        Journal
        Account["account_t"]
        Xact
        Post
    end
    
    subgraph "Value System"
        Value
        Amount
        Balance
        Commodity["commodity_t"]
    end
    
    subgraph "Reporting System"
        Report
        Filters["filters.cc"]
        Format["format.cc"]
        Output["output.cc"]
    end
```

Sources: [src/main.cc](), [src/session.h](), [src/global.cc](), [src/journal.h](), [src/journal.cc]()

The architecture follows a command-line application pattern where:
1. User input is processed through the CLI
2. The `global_scope_t` manages program state and command execution
3. The `session_t` maintains a journal and reporting context
4. The `journal_t` stores all accounting data
5. Reports are generated based on user queries

### Data Flow Architecture

```mermaid
flowchart LR
    TextFile["Journal Text File"] --> Parser["Parser/textual.cc"]
    Parser --> Journal["journal_t"]
    Journal --> Transactions["Transactions/xact_t"]
    Transactions --> Posts["Postings/post_t"]
    Posts --> Accounts["Accounts/account_t"]
    Posts --> Values["Values/amount_t"]
    
    CommandLine["Command Line Arguments"] --> GlobalScope["global_scope_t"]
    GlobalScope --> CommandExecution["Command Execution"]
    CommandExecution --> Report["report_t"]
    
    Journal --> Report
    Report --> Filters["Filtering"]
    Filters --> Calculation["Calculation"]
    Calculation --> Formatting["Formatting"]
    Formatting --> Output["Output"]
```

Sources: [src/main.cc:57-233](), [src/global.cc:196-297](), [src/session.cc:69-107]()

This flowchart illustrates how data moves through the system, from text file parsing to report generation.

## Core Components

### Command-Line Interface

The entry point in `main.cc` processes command-line arguments and initializes the application. It creates the global scope, which in turn creates the session and report objects.

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant GlobalScope as "global_scope_t"
    participant Session as "session_t"
    participant Journal as "journal_t"
    
    User->>Main: ledger command
    Main->>GlobalScope: Create global scope
    GlobalScope->>Session: Initialize session
    Main->>GlobalScope: Process arguments
    GlobalScope->>Session: Read journal files
    Session->>Journal: Parse data
    GlobalScope->>Journal: Execute query
    Journal->>User: Display results
```

Sources: [src/main.cc:57-233](), [src/global.cc:49-104]()

The main function is relatively straightforward, handling initialization, command processing, and error handling. The real work happens in the global scope and session objects.

### Global Scope (`global_scope_t`)

The global scope manages the overall program state and command execution. It's responsible for:

- Processing command-line arguments
- Reading initialization files
- Creating and managing the session
- Executing commands
- Handling errors

Sources: [src/global.cc:49-104](), [src/global.cc:196-297]()

### Session (`session_t`)

The session manages the user's accounting context, including:

- Journal data and parsing
- Account registration
- Value calculations
- Symbol lookup

```cpp
class session_t : public symbol_scope_t {
public:
  bool flush_on_next_data_file;
  unique_ptr<journal_t> journal;
  parse_context_stack_t parsing_context;
  optional<expr_t> value_expr;
  
  // Methods for reading journal files, handling accounts, etc.
};
```

Sources: [src/session.h:64-195](), [src/session.cc:61-106]()

### Journal (`journal_t`)

The journal is the central data store containing all accounting information:

- Accounts
- Transactions
- Commodities
- Metadata

```cpp
class journal_t : public noncopyable {
public:
  account_t *master; // Root account
  xacts_list xacts; // All transactions
  auto_xacts_list auto_xacts; // Automated transactions
  period_xacts_list period_xacts; // Periodic transactions
  
  // Methods for managing accounting data
};
```

Sources: [src/journal.h:74-203](), [src/journal.cc:45-96]()

### Value System

The value system handles all financial data with multiple classes:

```mermaid
classDiagram
    class value_t {
        "Can hold any type"
        +type()
        +is_type()
        +casted()
        +to_amount()
        +to_string()
    }
    
    class amount_t {
        "quantity"
        "commodity"
        +parse()
        +to_string()
        +operator+()
        +operator-()
    }
    
    class balance_t {
        "map~commodity_t, amount_t~"
        +operator+=()
        +total()
        +strip_annotations()
    }
    
    class commodity_t {
        "symbol"
        "precision"
        +prices
        +add_price()
        +find_price()
    }
    
    class expr_t {
        "expr tree"
        +parse()
        +compile()
        +calc()
    }
    
    class predicate_t {
        "boolean expr"
        +match()
    }
    
    value_t -- amount_t: "can contain"
    value_t -- balance_t: "can contain"
    amount_t -- commodity_t: "references"
    balance_t -- amount_t: "contains map of"
    expr_t <|-- predicate_t: "extends"
    value_t -- expr_t: "evaluated to"
```

Sources: [src/value.h](), [src/amount.h](), [src/balance.h](), [src/commodity.h](), [src/expr.h]()

This system enables Ledger to handle various financial values, calculations, and conversions with support for different currencies and annotations.

## Initialization Process

When Ledger starts, it follows this initialization process:

1. `main()` processes initial command-line options ([src/main.cc:57-78]())
2. A global scope is created ([src/main.cc:102]())
3. A session is initialized within the global scope ([src/global.cc:49-63]())
4. Environment settings are read ([src/global.cc:390-417]())
5. The initialization file is processed ([src/global.cc:110-166]())
6. Command-line arguments are processed ([src/global.cc:420-430]())
7. Journal files are read if needed ([src/session.cc:69-106]())
8. The command is executed ([src/global.cc:196-297]())

Sources: [src/main.cc:57-233](), [src/global.cc:49-104](), [src/session.cc:61-106]()

## Reporting System

Ledger provides various reporting commands through a flexible pipeline architecture:

| Command | Description |
|---------|-------------|
| `balance` | Shows account balances |
| `register` | Lists transactions with running total |
| `print` | Displays transactions in journal format |
| `equity` | Generates closing entries |
| `csv` | Exports data in CSV format |

Reports follow a pipeline approach:

```mermaid
flowchart LR
    Query["User Query"] --> Parsing["Command Parsing"]
    Parsing --> DataSelection["Data Selection"]
    DataSelection --> Filtering["Filtering"]
    Filtering --> Calculation["Calculation"]
    Calculation --> Formatting["Formatting"]
    Formatting --> Output["Output"]
```

Sources: [doc/ledger.1:38-295]()

Each report can be customized through various command-line options, allowing for precise control over what data is displayed and how it's formatted.

## Python Integration

Ledger includes Python bindings through the `pyinterp` module:

```mermaid
flowchart LR
    PythonScript["Python Script"] --> PyInterpreter["Python Interpreter"]
    PyInterpreter --> LedgerModule["Ledger Module"]
    LedgerModule --> Session["session_t"]
    Session --> Journal["journal_t"]
    Journal --> Accounts["Accounts/Transactions"]
```

Sources: [src/pyinterp.h:52-157](), [src/pyinterp.cc:142-191]()

This integration allows Python scripts to access Ledger's functionality programmatically, enabling automated reporting and custom analysis.

## Build System Architecture

Ledger uses a custom build system based on CMake:

```mermaid
flowchart LR
    Developer["Developer"] --> acprep["acprep Tool"]
    acprep --> Options{"Build Options"}
    Options --> CMake["CMake"]
    CMake --> MakeNinja["Make/Ninja"]
    MakeNinja --> Executables["ledger, libledger.so"]
    acprep --> Dependencies["Install Dependencies"]
    
    subgraph "Build Flavors"
        Debug["Debug Build"]
        Optimized["Optimized Build"]
        Coverage["Coverage Build"]
        Profile["Profile Build"]
    end
    
    Options --> BuildFlavors["Build Flavors"]
    
    subgraph "Optional Components"
        Python["Python Support"]
        GPGME["Encryption Support"]
        Docs["Documentation"]
    end
    
    Options --> OptionalComponents["Optional Components"]
```

Sources: [doc/ledger3.texi:389-404]()

The build system provides flexibility for different build configurations and dependencies.

## System Component Integration

```mermaid
graph TB
    CLI["Command Line Interface"] --> GlobalScope["global_scope_t"]
    GlobalScope --> session_t
    
    session_t --> DataAccess
    session_t --> CommandExec
    session_t --> Python["Python Bridge"]
    
    DataAccess --> journal_t
    journal_t --> Parser["textual.cc Parser"]
    journal_t --> DataModel["Core Data Model"]
    journal_t --> QuerySystem["query_t/predicate_t"]
    
    CommandExec --> report_t
    report_t --> ExprSystem["expr_t Expression System"]
    report_t --> FilterSystem["Filters Chain"]
    report_t --> FormatSystem["Format & Output"]
    
    subgraph "Extensibility"
        Python
        Plugins["Plugin System"]
    end
    
    subgraph "Value Management"
        DataModel --> ValueSystem["value_t/amount_t"]
        ValueSystem --> CommoditySystem["commodity_t/Price History"]
    end
```

Sources: [src/global.cc](), [src/session.cc](), [src/journal.cc](), [src/report.cc](), [src/value.h](), [src/expr.h]()

This integration diagram shows how the major subsystems connect and interact, highlighting the modular design of Ledger.

## Command Processing

When a command is executed, it follows this flow:

1. Command and arguments are identified in `global_scope_t::execute_command`
2. The appropriate report options are normalized based on the command
3. A function corresponding to the command is looked up and executed
4. Results are formatted and output according to report options

Sources: [src/global.cc:196-297](), [doc/ledger.1:38-295]()

## Summary

Ledger provides a powerful command-line accounting system with a well-structured architecture that separates data representation, processing, and output formatting. Its plain text journal format offers flexibility and version control compatibility, while its extensive reporting capabilities enable detailed financial analysis.

The modular design allows for extensibility through Python integration and a flexible expression system, making Ledger a versatile tool for various accounting needs.

---

# Page: Installation and Build System

# Installation and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [acprep](acprep)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/LedgerVersion.cmake](doc/LedgerVersion.cmake)
- [doc/apidoc.css](doc/apidoc.css)
- [doc/mainpage.txt](doc/mainpage.txt)
- [flake.nix](flake.nix)
- [lib/Makefile](lib/Makefile)
- [lib/build.sh](lib/build.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ledger.hh.in](src/ledger.hh.in)
- [src/ptree.cc](src/ptree.cc)
- [src/ptree.h](src/ptree.h)
- [src/pyledger.cc](src/pyledger.cc)
- [tools/build.sh](tools/build.sh)
- [tools/excludes](tools/excludes)
- [tools/pre-commit](tools/pre-commit)
- [tools/proof](tools/proof)
- [tools/push](tools/push)

</details>



This page documents the Ledger build system, compilation process, and installation procedures. For information about command-line usage after installation, see [Command-Line Interface](#1.2).

## Overview

Ledger uses a custom build system based on CMake with a Python-based front-end tool called `acprep`. This system manages dependencies, configuration, compilation, and testing within a unified interface.

```mermaid
flowchart TD
    User["User"] -->|"Runs"| acprep["acprep tool"]
    acprep -->|"Installs"| deps["Dependencies"]
    acprep -->|"Configures/Runs"| cmake["CMake"]
    cmake -->|"Generates"| build["Build Files"]
    build -->|"Used by"| make["Make/Ninja"]
    make -->|"Produces"| ledger["Ledger Binary + Library"]
    
    subgraph "Build Options"
        flavor["Build Flavor (debug/opt/etc)"]
        python["Python Support"]
        gpgme["Encryption Support"]
        docs["Documentation"]
    end
    
    acprep -.-> Build Options
```

Sources: [acprep:1-20](), [acprep:221-227](), [CMakeLists.txt:1-66]()

## System Requirements

Ledger requires several dependencies to build successfully:

| Dependency | Min. Version | Description | Required |
|------------|--------------|-------------|----------|
| CMake | 3.16.2 | Build system | Yes |
| Boost | 1.72 | C++ library collection | Yes |
| GMP | 6.1.2 | Arbitrary precision arithmetic | Yes |
| MPFR | 4.0.2 | Multiple-precision floating-point | Yes |
| utfcpp | 3.2.3 | UTF-8 handling | Yes |
| ICU | 63 | Unicode support | No |
| Python | 3.9 | For Python bindings | No |
| Gpgmepp | 1.13.1 | For encrypted journals | No |
| Doxygen | 1.9.5 | For API documentation | No |

Sources: [README.md:59-75](), [CMakeLists.txt:1-6]()

## Getting the Source Code

To get the Ledger source code:

```
git clone git@github.com:ledger/ledger.git
cd ledger
```

Sources: [README.md:28-29]()

## Using the acprep Tool

The `acprep` script provides a unified interface for configuring, building, and testing Ledger.

```mermaid
flowchart LR
    start["Start"] --> dependencies["acprep dependencies"]
    dependencies -->|"Install required libraries"| update["acprep update"]
    update -->|"Configure & Build"| check["acprep check"]
    check -->|"Run tests"| clean["acprep clean"]
    clean -->|"Clean build"| make["make install"]
    make -->|"Install system-wide"| finish["Finish"]
```

Sources: [acprep:97-218](), [acprep:917-964](), [README.md:28-30]()

### Common acprep Commands

| Command | Description |
|---------|-------------|
| `./acprep dependencies` | Install required dependencies |
| `./acprep update` | Update, configure, and build |
| `./acprep make` | Build only |
| `./acprep check` | Run test suite |
| `./acprep clean` | Clean the build directory |
| `./acprep info` | Show configuration information |

Sources: [acprep:322-390](), [acprep:469-478](), [acprep:863-917](), [acprep:992-1013]()

### Build Flavors

Ledger supports different build configurations called "flavors":

| Flavor | Description | CMake Configuration |
|--------|-------------|---------------------|
| debug | Debug build with assertions | CMAKE_BUILD_TYPE=Debug |
| opt | Optimized release build | CMAKE_BUILD_TYPE=Release, NO_ASSERTS=1 |
| gcov | For code coverage analysis | Debug with coverage flags |
| gprof | For performance profiling | Debug with profiling flags |

To specify a flavor, put it before the command:

```
./acprep debug update    # Debug build
./acprep opt update      # Optimized build
```

Sources: [acprep:796-827](), [CMakeLists.txt:50-60]()

### Build Directory Structure

```mermaid
flowchart TD
    source["Source Directory
    (Where you cloned Ledger)"] --> acprep
    
    acprep --> products["Products Directory
    $HOME/Products/ledger or build/ledger"]
    
    products --> flavor["Build Flavor Directory
    (debug, opt, gcov, or gprof)"]
    
    flavor --> bin["Binaries (ledger, libledger.so)"]
    flavor --> docs["Documentation (if enabled)"]
```

Sources: [acprep:364-395]()

## Customizing the Build

The `acprep` tool accepts numerous options to customize the build process.

### Common Options

| Option | Description |
|--------|-------------|
| `--debug` | Show debug messages during build |
| `-j N` | Allow N parallel make jobs |
| `--compiler=CXX` | Specify C++ compiler to use |
| `--ninja` | Use Ninja instead of Make |
| `--python` | Enable Python support |
| `--doxygen` | Build API documentation |
| `--prefix=DIR` | Set installation directory |
| `--boost=SUFFIX` | Set Boost library suffix |
| `--boost-root=DIR` | Set Boost library root |

Example: Building with Python support and Ninja on 4 cores:

```
./acprep --python --ninja -j4 update
```

Sources: [acprep:117-131](), [acprep:268-313](), [acprep:831-874]()

## CMake Build System

Under the hood, `acprep` configures and invokes CMake to generate the build system.

```mermaid
flowchart TD
    acprep["acprep"]-->|"Configures"| cmake["CMake"]
    cmake-->|"Generates"| build["Build Files"]
    build-->|"Uses"| compiler["Compiler (gcc/clang)"]
    compiler-->|"Creates"| binary["Ledger Binary/Library"]
    
    subgraph "CMake Options"
        BUILD_TYPE["CMAKE_BUILD_TYPE"]
        USE_PYTHON["USE_PYTHON"]
        USE_GPGME["USE_GPGME"]
        BUILD_DOCS["BUILD_DOCS"]
        BUILD_LIBRARY["BUILD_LIBRARY"]
    end
    
    acprep-.->CMake Options
```

Sources: [CMakeLists.txt:38-48](), [acprep:822-875](), [src/CMakeLists.txt:196-262]()

### Important CMake Variables

| CMake Variable | Description |
|----------------|-------------|
| CMAKE_BUILD_TYPE | Build type (Debug, Release) |
| USE_PYTHON | Enable Python scripting bridge |
| USE_DOXYGEN | Build reference documentation |
| USE_GPGME | Support encrypted journals |
| BUILD_LIBRARY | Build and install as library |
| BUILD_DOCS | Build and install documentation |

Sources: [CMakeLists.txt:38-48](), [CMakeLists.txt:69-86]()

## Platform-Specific Instructions

### macOS

Ledger can be built on macOS using either Homebrew or MacPorts:

#### Using Homebrew:
```
brew install cmake boost boost-python3 gmp mpfr
./acprep update
```

#### Using MacPorts:
```
sudo port install cmake python37 libiconv zlib gmp mpfr ncurses gettext \
  libedit boost-jam boost +st+python37+icu
./acprep update
```

Sources: [README.md:77-98](), [acprep:486-524]()

### Linux

#### Debian/Ubuntu:
```
sudo apt-get install build-essential cmake doxygen libboost-system-dev \
  libboost-dev python3-dev gettext git libboost-date-time-dev \
  libboost-filesystem-dev libboost-iostreams-dev libboost-python-dev \
  libboost-regex-dev libboost-test-dev libedit-dev libgmp3-dev \
  libmpfr-dev texinfo tzdata
./acprep update
```

#### Fedora:
```
sudo dnf install boost-date-time boost-devel boost-filesystem \
  boost-iostreams boost-python3-devel boost-regex boost-system \
  boost-test cmake doxygen gettext git gmp-devel libedit-devel \
  mpfr-devel python3-devel texinfo tzdata
./acprep update
```

Sources: [README.md:110-142](), [acprep:526-692]()

## Installation

After building, you can install Ledger system-wide:

```
cd build/ledger/debug    # or the directory where your build is located
sudo make install
```

This will install the Ledger binary, library files, and documentation to the appropriate system directories.

Sources: [README.md:160-161](), [src/CMakeLists.txt:218-261]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Missing dependencies | Run `./acprep dependencies` or install manually |
| Build errors | Check CMakeFiles/CMakeError.log |
| Can't find utf8.h | Make sure to run `./acprep update` instead of manual make |
| Boost errors | Specify Boost location with `--boost-root` |
| Segfaults in Python | Ensure Boost Python matches your system Python |

Sources: [INSTALL.md:20-110](), [README.md:42-76]()

### Getting Help

If you encounter problems not covered here:

1. Run `./acprep --debug update` to see detailed debug output
2. Check CMakeFiles/CMakeOutput.log and CMakeFiles/CMakeError.log
3. Ask for help on the Ledger IRC channel (#ledger on Libera Chat)
4. File an issue on GitHub

Sources: [README.md:165-177](), [INSTALL.md:32-35]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ledger.1](doc/ledger.1)
- [doc/ledger3.texi](doc/ledger3.texi)
- [src/global.cc](src/global.cc)
- [src/journal.cc](src/journal.cc)
- [src/journal.h](src/journal.h)
- [src/main.cc](src/main.cc)
- [src/precmd.cc](src/precmd.cc)
- [src/pyinterp.cc](src/pyinterp.cc)
- [src/pyinterp.h](src/pyinterp.h)
- [src/session.cc](src/session.cc)
- [src/session.h](src/session.h)
- [src/system.hh.in](src/system.hh.in)
- [src/utils.cc](src/utils.cc)
- [src/utils.h](src/utils.h)

</details>



The Command-Line Interface (CLI) is the primary method for interacting with Ledger. It processes user commands and options, reads journal files, and produces accounting reports. This document explains how the CLI works, what commands are available, and how to use options to customize Ledger's behavior.

## Architecture Overview

The CLI sits at the top of Ledger's component hierarchy, serving as the entry point for all user interactions.

```mermaid
graph TD
    CLI["Command Line Interface (main.cc)"] --> GlobalScope["global_scope_t"]
    GlobalScope --> Session["session_t"]
    GlobalScope --> Report["report_t"]
    
    Session --> Journal["journal_t"]
    Journal --> Account["account_t"]
    Journal --> Transaction["xact_t"]
    Transaction --> Posting["post_t"]
    
    Report --> Filters["Filters"]
    Report --> Format["Formatting"]
    Report --> Output["Output Generation"]
```

The CLI processes command-line arguments, creates the global scope that manages the session and report components, and handles execution of commands.

Sources: [src/main.cc](), [src/global.cc](), [src/session.cc](), [src/utils.h]()

## Initialization and Command Processing

When you invoke Ledger, it follows this initialization and command processing flow:

```mermaid
flowchart TD
    Start["main() in main.cc"] --> DebugOpts["handle_debug_options()"]
    DebugOpts --> InitEnv["Initialize environment"]
    InitEnv --> CreateScope["Create global_scope_t"]
    CreateScope --> ReadArgs["read_command_arguments()"]
    ReadArgs --> CommandType{"Command type?"}
    CommandType -- "Script (--script)" --> ScriptMode["Execute script"]
    CommandType -- "Single command" --> ExecCommand["execute_command_wrapper()"]
    CommandType -- "No command" --> REPL["Enter REPL mode"]
    
    ExecCommand --> FindCmd["Look up command"]
    FindCmd --> ReadJournal["Read journal files"]
    ReadJournal --> NormalizeOpts["Normalize options"]
    NormalizeOpts --> SetupOutput["Initialize output_stream"]
    SetupOutput --> ExecFunc["Execute command function"]
    ExecFunc --> DisplayResult["Display result"]
    
    ScriptMode --> ReadScriptFile["Read script file"]
    ReadScriptFile --> ProcessLines["Process script lines"]
    ProcessLines --> FindCmd
    
    REPL --> ReadJournalREPL["Read journal files"]
    ReadJournalREPL --> PromptLoop["Interactive command loop"]
    PromptLoop --> ReadCmd["Read user command"]
    ReadCmd --> FindCmd
    ReadCmd -- "quit" --> Exit["Exit program"]
```

Sources: [src/main.cc:56-234](), [src/global.cc:196-296]()

## Command Types

Ledger supports several categories of commands:

### Reporting Commands

These commands generate reports from your journal data:

| Command     | Description                               |
|-------------|-------------------------------------------|
| `balance`   | Show account balances                     |
| `register`  | Show transaction register                 |
| `print`     | Print transactions in journal format      |
| `accounts`  | List accounts                             |
| `payees`    | List payees                               |
| `cleared`   | Show cleared and uncleared balances       |
| `budget`    | Show budget status                        |
| `equity`    | Generate equity transactions              |
| `prices`    | Show commodity prices                     |
| `csv`       | Generate CSV report                       |
| `xml`       | Generate XML report                       |

Sources: [doc/ledger.1:38-300]()

### Pre-Commands

These commands ignore journal data and are useful for debugging and exploration:

| Command    | Description                               |
|------------|-------------------------------------------|
| `parse`    | Parse and display a value expression      |
| `eval`     | Evaluate a value expression               |
| `format`   | Parse and display a format string         |
| `period`   | Parse and display a period expression     |
| `query`    | Parse and display a query expression      |

Sources: [src/precmd.cc:86-207]()

### Internal Commands

These commands manage the session state in REPL mode:

| Command    | Description                               |
|------------|-------------------------------------------|
| `push`     | Push option settings onto a stack         |
| `pop`      | Pop option settings from the stack        |

Sources: [doc/ledger.1:149-162]()

## Option Processing

Ledger supports numerous options to modify command behavior. Options can be specified in several ways:

```mermaid
flowchart LR
    Start["Command Invocation"] --> EnvVars["Environment Variables\n(LEDGER_*)"]
    EnvVars --> InitFile["Initialization File\n(.ledgerrc)"]
    InitFile --> CmdLine["Command-Line Options"]
    CmdLine --> OptionHandling["Option Processing"]
    
    OptionHandling --> GlobalOptions["Global Options\n(--help, --version)"]
    OptionHandling --> SessionOptions["Session Options\n(--file, --price-db)"]
    OptionHandling --> ReportOptions["Report Options\n(--sort, --format)"]
```

Options are processed in this order:
1. Environment variables (via `read_environment_settings()`)
2. Init file (via `read_init()`)
3. Command-line options (via `read_command_arguments()`)

Sources: [src/global.cc:390-430](), [src/session.h:108-194]()

### Common Options

| Option             | Description                             |
|--------------------|-----------------------------------------|
| `--file (-f)`      | Specify the journal file                |
| `--sort (-S)`      | Sort postings by value expression       |
| `--begin (-b)`     | Specify start date                      |
| `--end (-e)`       | Specify end date                        |
| `--price-db`       | Specify price database file             |
| `--init-file (-i)` | Specify initialization file             |
| `--columns`        | Set display width                       |
| `--date-format`    | Set date format                         |
| `--output (-o)`    | Redirect output to file                 |
| `--pager`          | Specify pager program                   |

Sources: [doc/ledger.1:301-1021]()

## REPL Mode

If you run Ledger without specifying a command, it enters REPL (Read-Eval-Print Loop) mode, which allows you to interactively execute multiple commands on the same dataset.

```mermaid
sequenceDiagram
    participant User
    participant REPL["main() REPL loop"]
    participant GlobalScope["global_scope_t"]
    participant Session["session_t"]
    participant Report["report_t"]
    
    User->>REPL: Start Ledger
    REPL->>User: Display version info
    REPL->>Session: read_journal_files()
    REPL->>User: Display prompt "]"
    User->>REPL: Enter command (e.g., "balance")
    REPL->>GlobalScope: execute_command_wrapper()
    GlobalScope->>Report: Generate report
    Report->>User: Display result
    REPL->>User: Display prompt "]"
    User->>REPL: Enter "quit"
    REPL->>User: Exit program
```

In REPL mode:
1. Ledger displays version information
2. It reads journal files once
3. It enters a command loop, displaying a prompt like `] `
4. You can enter commands like `balance`, `register`, etc.
5. You can use `quit` to exit the loop

Sources: [src/main.cc:134-197]()

## Scripts

Ledger can execute scripts containing multiple commands using the `--script` option:

```
$ ledger --script commands.script
```

The script file should contain one command per line. Comments (lines starting with `#`) are ignored.

Sources: [src/global.cc:114-129]()

## Error Handling

Ledger provides detailed error messages when commands fail:

1. **Exception Handling**: In `main()`, exceptions are caught and reported
2. **Error Reporting**: via `global_scope_t::report_error()`
3. **Signal Handling**: SIGINT and SIGPIPE signals are caught and handled

You can use debug options like `--verbose` and `--debug` to get more information about errors.

Sources: [src/main.cc:197-203](), [src/global.cc:180-194]()

## Command-Line Syntax

Ledger's command-line syntax follows this pattern:

```
ledger [options] command [arguments]
```

Where:
- `options` are prefixed with `--` or `-`
- `command` is one of the available commands
- `arguments` are command-specific parameters

Example:
```
ledger -f myjournal.dat --begin 2023/01/01 --end 2023/12/31 register Expenses
```

This command:
1. Uses `myjournal.dat` as the journal file
2. Filters transactions between January 1 and December 31, 2023
3. Generates a register report for all Expenses accounts

Sources: [doc/ledger.1:7-11]()

## Integration with Other Components

```mermaid
classDiagram
    class main {
        +main(argc, argv, envp)
        -handle_debug_options()
    }
    
    class global_scope_t {
        +session_t session
        +report_t report()
        +execute_command()
        +read_command_arguments()
        +read_environment_settings()
        +read_init()
        +look_for_command()
    }
    
    class session_t {
        +journal_t journal
        +read_journal_files()
        +read_journal()
        +lookup_option()
    }
    
    class journal_t {
        +account_t master
        +xacts_list xacts
        +read()
        +add_xact()
        +find_account()
    }
    
    class report_t {
        +output_stream
        +normalize_options()
        +generate_report()
    }
    
    main --> global_scope_t : creates
    global_scope_t --> session_t : contains
    global_scope_t --> report_t : contains
    session_t --> journal_t : owns
```

Sources: [src/main.cc](), [src/global.cc](), [src/session.h](), [src/journal.h]()

## Initialization Files

Ledger reads configuration from an initialization file, which can be:
1. `$XDG_CONFIG_HOME/ledger/ledgerrc` 
2. `$HOME/.config/ledger/ledgerrc`
3. `$HOME/.ledgerrc`
4. `./.ledgerrc`

The init file contains option settings, one per line, using the same syntax as command-line options.

Sources: [src/global.cc:129-166]()

## Python Integration

When built with Python support, Ledger provides a Python interpreter that can be used to extend functionality. The `--python` command and `--import` option allow executing Python code and importing Python modules.

Sources: [src/pyinterp.cc](), [src/pyinterp.h]()

---

# Page: Core Data Model

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ledger.1](doc/ledger.1)
- [doc/ledger3.texi](doc/ledger3.texi)
- [src/account.cc](src/account.cc)
- [src/account.h](src/account.h)
- [src/global.cc](src/global.cc)
- [src/item.cc](src/item.cc)
- [src/item.h](src/item.h)
- [src/journal.cc](src/journal.cc)
- [src/journal.h](src/journal.h)
- [src/post.cc](src/post.cc)
- [src/post.h](src/post.h)
- [src/precmd.cc](src/precmd.cc)
- [src/session.cc](src/session.cc)
- [src/session.h](src/session.h)
- [src/textual.cc](src/textual.cc)
- [src/xact.cc](src/xact.cc)
- [src/xact.h](src/xact.h)

</details>



The Core Data Model represents the fundamental data structures that store and manipulate financial information in Ledger. It implements the double-entry accounting principles through a hierarchy of interconnected C++ classes that model journals, accounts, transactions, and postings.

This page explains the primary data structures in Ledger and how they interact. For information on how these structures are created from text input, see [Parsing System](#3).

## Core Entities and Relationships

The Ledger Core Data Model comprises four primary entity types that form the backbone of the accounting system:

```mermaid
classDiagram
    class "journal_t" {
        account_t* master
        account_t* bucket
        xacts_list xacts
        auto_xacts_list auto_xacts
        period_xacts_list period_xacts
        bool was_loaded
        string value_expr
        read(context)
        add_xact(xact)
        expand_aliases(name)
    }
    
    class "account_t" {
        account_t* parent
        string name
        accounts_map accounts
        posts_list posts
        find_account(name)
        fullname()
        add_post(post)
        remove_post(post)
        self_details
        family_details
    }
    
    class "xact_t" {
        journal_t* journal
        posts_list posts
        string code
        string payee
        add_post(post)
        finalize()
        verify()
    }
    
    class "post_t" {
        xact_t* xact
        account_t* account
        amount_t amount
        optional~amount_t~ cost
        date()
        payee()
        magnitude()
    }
    
    "journal_t" *-- "account_t" : contains
    "journal_t" *-- "xact_t" : contains
    "xact_t" *-- "post_t" : contains
    "account_t" o-- "post_t" : contains
    "post_t" --> "account_t" : references
    "post_t" --> "xact_t" : belongs to
```

Sources: [src/journal.h:72-135](), [src/account.h:58-107](), [src/xact.h:55-133](), [src/post.h:51-109]()

## Class Hierarchy

The Core Data Model follows an inheritance hierarchy that supports shared functionality while allowing for specialization:

```mermaid
classDiagram
    class "scope_t" {
        virtual lookup()
        virtual description()
    }
    
    class "item_t" {
        state_t _state
        optional~date_t~ _date
        optional~date_t~ _date_aux
        optional~string~ note
        optional~position_t~ pos
        optional~string_map~ metadata
        has_tag()
        get_tag()
        set_tag()
    }
    
    class "xact_base_t" {
        journal_t* journal
        posts_list posts
        add_post()
        remove_post()
        finalize()
        verify()
    }
    
    class "xact_t" {
        string code
        string payee
        add_post()
        hash()
    }
    
    class "auto_xact_t" {
        predicate_t predicate
        expr_t::check_expr_list check_exprs
        add_post()
        check_application()
    }
    
    class "period_xact_t" {
        string period_string
        date_interval_t period
        period_xacts_list periods
        post_to_journal()
    }
    
    class "post_t" {
        xact_t* xact
        account_t* account
        amount_t amount
        optional~expr_t~ amount_expr
        optional~amount_t~ cost
        date()
        payee()
    }
    
    scope_t <|-- item_t
    scope_t <|-- account_t
    item_t <|-- xact_base_t
    item_t <|-- post_t
    xact_base_t <|-- xact_t
    xact_base_t <|-- auto_xact_t
    xact_base_t <|-- period_xact_t
```

Sources: [src/item.h:82-193](), [src/xact.h:55-253](), [src/post.h:51-211]()

## Core Components

### Journal (journal_t)

The journal is the central repository of all financial data in Ledger. It acts as the container for accounts, transactions and other financial entities.

Key responsibilities:
- Maintains the master account (root of the account hierarchy)
- Stores all transactions, automated transactions, and periodic transactions
- Manages account aliases and mapping between payees and accounts
- Tracks a set of known payees and tags
- Handles journal reading and parsing

```cpp
class journal_t {
  account_t *         master;          // root of account hierarchy
  account_t *         bucket;          // default account for unbalanced posts
  xacts_list          xacts;           // all regular transactions
  auto_xacts_list     auto_xacts;      // automated transactions
  period_xacts_list   period_xacts;    // periodic transactions
};
```

Sources: [src/journal.h:74-135](), [src/journal.cc:45-83]()

### Accounts (account_t)

Accounts represent the hierarchical structure of financial categories in Ledger. Each account can have child accounts and contains a list of postings.

Key responsibilities:
- Maintains parent-child relationships between accounts
- Tracks postings assigned to the account
- Provides methods for calculating balances
- Supports account name resolution and lookups

```cpp
class account_t {
  account_t *    parent;       // parent account or NULL for root
  string         name;         // name of this account
  accounts_map   accounts;     // child accounts
  posts_list     posts;        // postings to this account
};
```

Sources: [src/account.h:58-107](), [src/account.cc:40-182]()

### Transactions (xact_t)

Transactions represent financial events in Ledger. Each transaction consists of multiple postings and must balance according to double-entry accounting principles.

Key responsibilities:
- Contains multiple postings that must balance to zero
- Connects postings to accounts
- Verifies double-entry accounting integrity
- Stores transaction metadata like payee, date, etc.

```cpp
class xact_t : public xact_base_t {
  optional<string> code;     // transaction code/number
  string           payee;    // payee/description
};
```

Sources: [src/xact.h:91-132](), [src/xact.cc:44-636]()

### Postings (post_t)

Postings are the individual entries within transactions that record the movement of money between accounts.

Key responsibilities:
- Links a transaction to an account
- Stores the amount and optional cost basis
- Maintains posting-specific metadata
- Handles virtual postings and special posting types

```cpp
class post_t : public item_t {
  xact_t *    xact;        // transaction this posting belongs to
  account_t * account;     // account this posting affects
  amount_t    amount;      // amount of the posting
  optional<amount_t> cost; // cost basis information
};
```

Sources: [src/post.h:51-109](), [src/post.cc:43-144]()

## Data Flow and Double-Entry Accounting

The following diagram illustrates how data flows through the Core Data Model, emphasizing the double-entry nature of the accounting system:

```mermaid
flowchart TB
    subgraph "Journal"
        J["journal_t"]
    end
    
    subgraph "Transactions"
        X1["xact_t (Transaction 1)"]
        X2["xact_t (Transaction 2)"]
    end
    
    subgraph "Accounts"
        A1["account_t (Assets:Checking)"]
        A2["account_t (Expenses:Food)"]
        A3["account_t (Income:Salary)"]
    end
    
    subgraph "Postings"
        P1["post_t ($-50)"]
        P2["post_t ($50)"]
        P3["post_t ($1000)"]
        P4["post_t ($-1000)"]
    end
    
    J -->|"contains"| X1
    J -->|"contains"| X2
    J -->|"master account"| A1
    J -->|"master account"| A2
    J -->|"master account"| A3
    
    X1 -->|"contains"| P1
    X1 -->|"contains"| P2
    X2 -->|"contains"| P3
    X2 -->|"contains"| P4
    
    P1 -->|"belongs to"| A1
    P2 -->|"belongs to"| A2
    P3 -->|"belongs to"| A1
    P4 -->|"belongs to"| A3
    
    classDef transaction fill:#f9f,stroke:#333,stroke-width:1px;
    classDef posting fill:#fff,stroke:#333,stroke-width:1px;
    classDef account fill:#fff,stroke:#333,stroke-width:1px;
    
    class X1,X2 transaction;
    class P1,P2,P3,P4 posting;
    class A1,A2,A3 account;
```

The above diagram shows:
1. A journal containing transactions and accounts
2. Each transaction consisting of multiple postings
3. Postings connecting transactions to accounts
4. Double-entry principle: Transaction 1 has matching $-50 and $50 postings, Transaction 2 has matching $1000 and $-1000 postings

Sources: [src/xact.cc:158-423](), [src/post.cc:198-265]()

## Transaction Balancing

One of the most important functions in the Core Data Model is ensuring that transactions balance according to double-entry accounting principles. This is primarily handled in the `finalize()` method of `xact_base_t`.

Key aspects of transaction balancing:
1. Computed balances: If a posting has no amount, Ledger calculates it automatically
2. Cost handling: Ledger can track cost basis and perform currency conversions
3. Balance verification: Every transaction must have debits equal to credits

```mermaid
flowchart TB
    Start["Begin finalize()"] --> Sum["Sum all posting amounts"]
    Sum --> Check{"Is there a null posting?"}
    Check -->|"Yes"| Calculate["Calculate amount needed to balance"]
    Check -->|"No"| Verify["Verify that sum is zero"]
    Calculate --> Add["Add calculated amount to null posting"]
    Add --> Commodities{"Multiple commodities?"}
    Commodities -->|"Yes"| ConversionRate["Determine conversion rate"]
    Commodities -->|"No"| Done["Transaction balanced"]
    ConversionRate --> ApplyConversion["Apply conversion to postings"]
    ApplyConversion --> Done
    Verify --> IsZero{"Is sum zero?"}
    IsZero -->|"No"| Error["Throw balance error"]
    IsZero -->|"Yes"| Done
    Done --> LinkAccounts["Link postings to accounts"]
    LinkAccounts --> End["End finalize()"]
```

Sources: [src/xact.cc:158-423](), [src/xact.cc:425-472]()

## Metadata and Annotations

The Core Data Model provides a robust system for attaching metadata to financial objects and annotating amounts with additional information.

Key metadata features:
1. Notes and tags on transactions and postings
2. Price and date annotations on amounts
3. Cost basis tracking for commodities
4. Inheritance of metadata from transactions to postings

```mermaid
classDiagram
    class "item_t" {
        optional~string~ note
        optional~string_map~ metadata
        has_tag()
        get_tag()
        set_tag()
    }
    
    class "annotation_t" {
        optional~amount_t~ price
        optional~date_t~ date
        optional~string~ tag
        optional~expr_t~ value_expr
        price()
        tag()
        format()
    }
    
    class "amount_t" {
        number_t quantity
        commodity_t* commodity
        annotation_t annotation
        has_annotation()
        strip_annotations()
        price()
    }
    
    item_t <|-- post_t
    item_t <|-- xact_t
    amount_t *-- annotation_t : contains
    post_t *-- amount_t : contains
```

Sources: [src/item.h:82-193](), [src/item.cc:40-108](), [src/post.cc:43-70]()

## Common Operations

### Account Lookup and Creation

When Ledger encounters an account name, it needs to either find an existing account or create a new one. This is handled by the `find_account()` method in `account_t`.

```cpp
// Locating an account "Expenses:Food:Dining"
account_t* acct = journal->find_account("Expenses:Food:Dining", true);
```

The second parameter specifies whether to auto-create the account if it doesn't exist.

Sources: [src/account.cc:52-107](), [src/journal.cc:108-117]()

### Transaction Balancing

After parsing a transaction, Ledger ensures it follows double-entry accounting principles by calling `finalize()`.

```cpp
// Add a posting with a null amount - will be calculated automatically
post_t* post = new post_t(account);
xact->add_post(post);

// Finalize the transaction - calculates missing amounts and verifies balance
xact->finalize();
```

Sources: [src/xact.cc:158-423]()

### Accessing Posting Data

Postings maintain links to both their parent transaction and their account, allowing for bidirectional navigation:

```cpp
post_t* post = /* some posting */;
account_t* account = post->account;   // The account this posting affects
xact_t* xact = post->xact;            // The transaction this posting belongs to
amount_t amount = post->amount;       // The amount of the posting
```

Sources: [src/post.h:51-126]()

## Conclusion

The Core Data Model in Ledger provides a robust foundation for implementing double-entry accounting. By separating concerns into distinct classes (journal, accounts, transactions, and postings), the system achieves flexibility while enforcing accounting integrity.

This data model enables Ledger to support complex financial operations including:
- Hierarchical account structures
- Multi-commodity transactions
- Cost basis tracking
- Automated transactions
- Periodic transactions
- Metadata and tagging

The careful design of these interrelated components ensures that all transactions maintain consistency with double-entry accounting principles, where every debit must have a corresponding credit.

---

# Page: Journal and Transactions

# Journal and Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/grammar.y](doc/grammar.y)
- [src/account.cc](src/account.cc)
- [src/account.h](src/account.h)
- [src/item.cc](src/item.cc)
- [src/item.h](src/item.h)
- [src/post.cc](src/post.cc)
- [src/post.h](src/post.h)
- [src/textual.cc](src/textual.cc)
- [src/xact.cc](src/xact.cc)
- [src/xact.h](src/xact.h)
- [tools/rename.sh](tools/rename.sh)

</details>



This document describes the core data model of Ledger's journal and transaction system. The journal is the central repository for financial data, while transactions represent financial events that move money between accounts. Together they form the foundation of Ledger's double-entry accounting system.

For information about the Value System which handles amounts, commodities, and math operations, see [Value System](#2.2).

## Journal Overview

In Ledger, a journal (`journal_t`) is the primary container for financial data. It holds all transactions, accounts, commodities, and other financial elements. The journal typically corresponds to a text file containing ledger entries, but it's represented in memory as a structured object.

```mermaid
graph TD
    subgraph "Journal"
        Xacts["xact_t (Transactions)"]
        Accounts["account_t (Accounts)"]
        AutoXacts["auto_xact_t (Automated Rules)"]
        PeriodXacts["period_xact_t (Periodic Rules)"]
        Payees["Payee Aliases"]
        Commodities["Commodities"]
    end
    
    Parser["textual.cc Parser"] --> Journal
    Journal --> Report["Report Generation"]
    
    Journal --- Accounts
    Journal --- Xacts
    Journal --- AutoXacts
    Journal --- PeriodXacts
    Journal --- Payees
    Journal --- Commodities
    
    Xacts --- Posts["post_t (Postings)"]
    Posts --- Accounts
```

Sources: 
- [src/textual.cc:244-312]()
- [src/xact.cc:42-157]()

## Transaction Types

Ledger supports three types of transactions, all inheriting from the base class `xact_base_t`:

1. **Regular Transactions (`xact_t`)**: Single financial events with a date, payee, and multiple postings
2. **Automated Transactions (`auto_xact_t`)**: Rules that generate new postings based on matching criteria
3. **Periodic Transactions (`period_xact_t`)**: Recurring transactions that apply to specified time periods

```mermaid
classDiagram
    class item_t {
        +_state: state_t
        +_date: optional~date_t~
        +_date_aux: optional~date_t~
        +note: optional~string~
        +metadata: optional~string_map~
        +has_tag()
        +get_tag()
        +set_tag()
        +date()
    }
    
    class xact_base_t {
        +journal: journal_t*
        +posts: posts_list
        +add_post()
        +remove_post()
        +finalize()
        +verify()
        +magnitude()
    }
    
    class xact_t {
        +code: optional~string~
        +payee: string
        +hash()
    }
    
    class auto_xact_t {
        +predicate: predicate_t
        +check_exprs: optional~expr_t::check_expr_list~
        +extend_xact()
    }
    
    class period_xact_t {
        +period: date_interval_t
        +period_string: string
    }
    
    item_t <|-- xact_base_t
    xact_base_t <|-- xact_t
    xact_base_t <|-- auto_xact_t
    xact_base_t <|-- period_xact_t
```

Sources:
- [src/xact.h:55-230]()
- [src/item.h:82-154]()

## Journal File Structure

A journal file consists of directives and transactions. Transactions are the most common elements and represent financial events. Here's how a typical transaction appears in a journal file:

```
2023-06-15 * "Grocery Store" "Weekly groceries"
    Expenses:Food:Groceries          $85.25
    Liabilities:CreditCard
```

The parser in `textual.cc` reads the journal file and constructs the appropriate data structures. It handles various formats of transactions, accounts, and other directives.

```mermaid
flowchart TD
    File["Journal Text File"] --> Parser["textual.cc Parser"]
    Parser --> JournalObj["journal_t Object"]
    
    subgraph "Parsing Process"
        Read["Read Line"] --> Directive{"Directive Type?"}
        Directive -->|Transaction| ParseXact["Parse Transaction"]
        Directive -->|Automated| ParseAutoXact["Parse Automated Rule"]
        Directive -->|Periodic| ParsePeriodXact["Parse Periodic Rule"]
        Directive -->|Other| ParseOther["Parse Other Directive"]
        
        ParseXact --> AddToJournal["Add to Journal"]
        ParseAutoXact --> AddToJournal
        ParsePeriodXact --> AddToJournal
        ParseOther --> UpdateJournal["Update Journal State"]
    end
```

Sources:
- [src/textual.cc:360-463]()
- [doc/grammar.y:40-221]()

## Transaction Structure

A transaction (`xact_t`) contains:
- A date (required)
- An optional auxiliary/effective date 
- A status (cleared `*`, pending `!`, or uncleared ` `)
- An optional code (in parentheses)
- A payee string
- An optional note (prefixed with `;`)
- A list of postings (at least two in most cases)

Each posting:
- References an account
- Usually contains an amount (but at most one posting can omit the amount, which is calculated)
- May include a price expression (prefixed with `@` or `@@`)
- Can be marked as virtual (using parentheses) or balanced virtual (using square brackets)

```mermaid
graph TD
    Xact["xact_t (Transaction)"] --> Date["Date"]
    Xact --> Status["Status (*, !, or blank)"]
    Xact --> Code["Code (optional)"]
    Xact --> Payee["Payee"]
    Xact --> Note["Note (optional)"]
    Xact --> Posts["Postings"]
    
    Posts --> Post1["post_t #1"]
    Posts --> Post2["post_t #2"]
    Posts --> PostN["post_t #n"]
    
    Post1 --> Account["Account"]
    Post1 --> Amount["Amount"]
    Post1 --> Cost["Cost (optional)"]
    Post1 --> Note2["Note (optional)"]
    
    Account --> Master["Master Account Tree"]
```

Sources:
- [src/xact.h:91-132]()
- [src/post.h:52-268]()
- [doc/grammar.y:110-124]()

## Transaction Processing and Validation

Transactions go through several stages during processing:

1. **Parsing**: The transaction is read from the journal file 
2. **Creation**: A `xact_t` object is instantiated with its postings
3. **Finalization**: The transaction is balanced, and any null amounts are calculated
4. **Verification**: Final checks ensure the transaction is valid and balanced
5. **Addition**: The transaction is added to the journal

The `finalize()` method is particularly important, as it:
- Calculates the total balance for the transaction
- Assigns amounts to any null postings (auto-balances)
- Handles cost conversions and price assignments
- Ensures the transaction balances to zero (double-entry accounting)

```mermaid
sequenceDiagram
    participant Parser as "textual.cc Parser"
    participant Xact as "xact_t"
    participant Post as "post_t"
    participant Account as "account_t"
    participant Journal as "journal_t"
    
    Parser->>Xact: create transaction
    loop for each posting line
        Parser->>Post: create posting
        Post->>Account: reference account
        Xact->>Post: add_post()
    end
    Parser->>Xact: finalize()
    Note over Xact: Balance transaction<br/>Calculate null amounts
    Xact->>Journal: add_xact()
    Journal->>Account: register posts with accounts
```

Sources:
- [src/xact.cc:158-423]()
- [src/textual.cc:728-751]()

## Transaction Balancing

One of Ledger's key features is its ability to automatically balance transactions. Each transaction must have a net balance of zero (following double-entry accounting principles). If one posting has no amount, Ledger calculates it automatically.

```mermaid
graph TD
    subgraph "Transaction Balancing"
        Postings["All Postings"] --> CalculateTotal["Calculate Total"]
        CalculateTotal --> CheckNull["Check for Null Posting"]
        CheckNull --> |"Null Posting Found"| AssignBalance["Assign Balance to Null Posting"]
        CheckNull --> |"No Null Posting"| VerifyZero["Verify Balance = 0"]
        VerifyZero --> |"Balance ≠ 0"| Error["Throw Balance Error"]
        VerifyZero --> |"Balance = 0"| Valid["Transaction Valid"]
        AssignBalance --> Valid
    end
```

When a transaction involves multiple commodities, Ledger may automatically calculate conversion rates based on the transaction's content, creating an implicit price assignment.

Sources:
- [src/xact.cc:158-384]()
- [src/xact.cc:424-472]()

## Automated Transactions

Automated transactions (`auto_xact_t`) are powerful rules that generate new postings when a predicate matches an existing transaction. They're defined in the journal with an `=` character followed by a predicate expression:

```
= expr some.account
    Destination:Account  $1.00
```

When a transaction matches the predicate, the specified postings are added to the transaction. This enables features like automatic categorization, tax calculations, and budget tracking.

```mermaid
flowchart TD
    RegularXact["Regular Transaction"] --> AutoXact["Automated Transaction Rule"]
    AutoXact -->|"Predicate Matches?"| YesPath["Yes"]
    AutoXact -->|"No Match"| NoPath["No Action"]
    YesPath --> GeneratePostings["Generate New Postings"]
    GeneratePostings --> UpdatedXact["Updated Transaction"]
```

Sources:
- [src/xact.cc:597-887]()
- [src/textual.cc:582-680]()

## Periodic Transactions

Periodic transactions (`period_xact_t`) define recurring events that apply to specific time intervals. They're defined with a `~` character followed by a period expression:

```
~ Monthly from 2023/01/01
    Expenses:Rent  $1500
    Assets:Checking
```

During report generation, these rules generate virtual transactions for the specified periods that fall within the report's date range.

Sources:
- [src/xact.h:199-230]()
- [src/textual.cc:682-727]()

## Relationship with Accounts and Postings

Transactions connect to accounts through postings. Each posting references an account and represents a flow of money to or from that account.

```mermaid
graph TD
    Journal["journal_t"] --> Accounts["account_t (tree)"]
    Journal --> Transactions["xact_t (list)"]
    
    Transactions --> Posting1["post_t"]
    Transactions --> Posting2["post_t"]
    
    Posting1 --> Account1["account_t"]
    Posting2 --> Account2["account_t"]
    
    Account1 --> Post1Ref["post_t reference"]
    Account2 --> Post2Ref["post_t reference"]
    
    Posting1 -.-> Post1Ref
    Posting2 -.-> Post2Ref
```

The key aspects of this relationship:

1. Transactions contain postings
2. Postings reference accounts 
3. Accounts maintain references back to postings
4. The journal stores both accounts and transactions

This bidirectional relationship allows efficient querying from both perspectives: "what transactions affected this account?" and "what accounts are involved in this transaction?"

Sources:
- [src/account.h:143-144]()
- [src/post.h:63-68]()
- [src/xact.cc:385-423]()

## Transaction Metadata

Transactions and postings can include metadata through tags. Metadata is attached using special tag syntax:

```
2023-06-15 * "Grocery Store" "Weekly groceries"
    ; :tag1:tag2:
    ; key: value
    Expenses:Food:Groceries          $85.25
    Liabilities:CreditCard
```

This metadata becomes queryable during report generation and can be used to filter and categorize transactions.

Sources:
- [src/item.cc:155-236]()
- [src/post.cc:43-82]()

## Summary

The journal and transaction systems form the foundation of Ledger's accounting model. The journal serves as a container for all financial data, while transactions represent individual financial events that move value between accounts through postings. The parsing and validation logic ensures that all transactions balance according to double-entry accounting principles, while automated and periodic transactions provide powerful automation capabilities.

---

# Page: Value System

# Value System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/amount.cc](src/amount.cc)
- [src/amount.h](src/amount.h)
- [src/balance.cc](src/balance.cc)
- [src/balance.h](src/balance.h)
- [src/commodity.cc](src/commodity.cc)
- [src/commodity.h](src/commodity.h)
- [src/value.cc](src/value.cc)
- [src/value.h](src/value.h)
- [test/regress/2329.test](test/regress/2329.test)
- [test/unit/t_amount.cc](test/unit/t_amount.cc)
- [test/unit/t_balance.cc](test/unit/t_balance.cc)
- [test/unit/t_commodity.cc](test/unit/t_commodity.cc)
- [test/unit/t_expr.cc](test/unit/t_expr.cc)
- [test/unit/t_times.cc](test/unit/t_times.cc)

</details>



The Value System forms the mathematical backbone of Ledger, providing a framework for representing and manipulating financial data with arbitrary precision. This system handles everything from simple integers to complex multi-commodity balances, ensuring accurate calculations regardless of precision requirements or commodity types.

The Value System bridges the gap between the Core Data Model (see [Core Data Model](#2)) and the reporting functions, enabling complex financial calculations while preserving full precision.

## Overview

The Value System consists of four main components that work together to represent financial values:

```mermaid
classDiagram
    class value_t {
        "Dynamic container type"
        +type()
        +is_type()
        +in_place_cast()
        +to_amount()
        +to_string()
    }
    
    class amount_t {
        "Single-commodity value"
        +quantity
        +commodity
        +precision()
        +to_string()
        +operator+()
        +operator-()
    }
    
    class balance_t {
        "Multi-commodity container"
        +amounts_map
        +operator+=()
        +total()
        +strip_annotations()
    }
    
    class commodity_t {
        "Currency or asset type"
        +symbol
        +precision
        +add_price()
        +find_price()
    }
    
    value_t --> amount_t: can contain
    value_t --> balance_t: can contain
    amount_t --> commodity_t: references
    balance_t --> amount_t: contains map of
```

Sources: [src/value.h:61-1187](), [src/amount.h:91-469](), [src/balance.h:65-89](), [src/commodity.h:72-283]()

## The Dynamic Value Type

At the heart of the Value System is `value_t`, a polymorphic type capable of holding different kinds of financial data. It serves as a central container that can dynamically change its behavior based on the type of data it holds.

### Value Types

The `value_t` class can represent the following types:

| Type | Description | Example |
|------|-------------|---------|
| `VOID` | Uninitialized value | `value_t()` |
| `BOOLEAN` | True or false | `value_t(true)` |
| `DATETIME` | Date and time | `value_t(datetime_t)` |
| `DATE` | Date only | `value_t(date_t)` |
| `INTEGER` | Signed integer | `value_t(42L)` |
| `AMOUNT` | Commoditized amount | `value_t("$100.00")` |
| `BALANCE` | Multi-commodity amount | `value_t(balance_t)` |
| `COMMODITY` | Currency or commodity | `value_t(commodity_t)` |
| `STRING` | Text | `value_t("text", true)` |
| `MASK` | Regular expression | `value_t(mask_t)` |
| `SEQUENCE` | Collection of values | `value_t(sequence_t)` |
| `SCOPE` | Variable scope | `value_t(scope_t*)` |
| `ANY` | Arbitrary object | `value_t(any)` |

Sources: [src/value.h:102-116]()

### Value Type Conversion

The `value_t` class provides methods for type checking and conversion:

```mermaid
flowchart TD
    A["Input Value"] --> B["Type Check"]
    B --> C{"is_type()?"}
    C -->|Yes| D["Direct Access via as_*()"]
    C -->|No| E["Type Conversion"]
    E --> F["in_place_cast()"]
    F --> G["to_*() Methods"]
    G --> H["Converted Value"]
```

Values can be converted between types using:
- Automatic conversion via operators
- Explicit conversion using `to_*()` methods
- In-place conversion using `in_place_cast()`

Sources: [src/value.cc:151-263](), [src/value.cc:1191-1404]()

## Amount Type

The `amount_t` class represents a quantity with an associated commodity, such as "$123.45" or "5 AAPL". It provides arbitrary precision mathematics through the GNU Multiple Precision (GMP) library.

### Key Features of Amounts

1. **Arbitrary Precision**: Amounts can have virtually infinite precision for calculations.
2. **Commodity Awareness**: Each amount is associated with a commodity that defines its display characteristics.
3. **Display Formatting**: Amounts are displayed according to their commodity's formatting rules.

```mermaid
classDiagram
    class amount_t {
        "Quantities with commodities"
        +bigint_t* quantity
        +commodity_t* commodity_
        +precision()
        +display_precision()
        +compare()
        +in_place_negate()
        +value()
    }
    
    class bigint_t {
        "Arbitrary precision number"
        +mpq_t val
        +precision_t prec
        +uint_least32_t refc
    }
    
    amount_t --> bigint_t: uses for quantity
    amount_t --> commodity_t: has
```

Sources: [src/amount.h:91-96](), [src/amount.cc:55-96]()

### Amount Operations

Amounts support standard arithmetic operations:

```cpp
amount_t a("$10.00");
amount_t b("$5.00");
amount_t c = a + b;      // $15.00
amount_t d = a - b;      // $5.00
amount_t e = a * 2;      // $20.00
amount_t f = a / 2;      // $5.00
```

Additionally, amounts support several specialized operations:

| Operation | Description | Example |
|-----------|-------------|---------|
| `abs()` | Absolute value | `(-$5.00).abs()` → `$5.00` |
| `in_place_round()` | Rounds to commodity precision | `$10.006.in_place_round()` → `$10.01` |
| `in_place_roundto(n)` | Rounds to n decimal places | `$10.006.in_place_roundto(1)` → `$10.0` |
| `in_place_reduce()` | Converts to basic commodity | `1h.in_place_reduce()` → `3600s` |
| `in_place_unreduce()` | Converts to compact form | `3600s.in_place_unreduce()` → `1h` |

Sources: [src/amount.cc:226-749]()

## Balance Type

The `balance_t` class allows for the representation of multiple amounts with different commodities. Unlike `amount_t`, which can only operate on values with the same commodity, `balance_t` can add, subtract, and otherwise manipulate amounts with different commodities.

```mermaid
flowchart TD
    A["balance_t"] --> B["amounts_map"]
    B --> C["commodity_t* → amount_t pairs"]
    C --> D["$100.00"]
    C --> E["€50.00"]
    C --> F["5 AAPL"]
    
    A --> G["Operations"]
    G --> H["operator+="]
    G --> I["operator-="]
    G --> J["value(datetime)"]
    G --> K["strip_annotations()"]
```

Sources: [src/balance.h:65-89](), [src/balance.cc:42-136]()

### Balance Arithmetic

Balances support the following operations:

1. **Addition**: `balance += amount` or `balance += balance`
2. **Subtraction**: `balance -= amount` or `balance -= balance`
3. **Multiplication**: `balance *= amount` (only with uncommoditized amounts)
4. **Division**: `balance /= amount` (only with uncommoditized amounts)

```cpp
balance_t bal;
bal += amount_t("$10.00");   // bal now contains $10.00
bal += amount_t("€5.00");    // bal now contains $10.00 and €5.00
bal *= 2;                    // bal now contains $20.00 and €10.00
```

Sources: [src/balance.cc:63-189]()

### Balance Valuation

A key feature of balances is the ability to compute the value of multiple commodities at a specific point in time:

```cpp
balance_t portfolio;
portfolio += amount_t("$100.00");
portfolio += amount_t("5 AAPL");

// Get value at a specific date
datetime_t moment = parse_datetime("2023/01/01");
optional<balance_t> valued = portfolio.value(moment);

// Get value in terms of a specific commodity
optional<balance_t> dollars = portfolio.value(moment, &dollar_commodity);
```

Sources: [src/balance.cc:191-207]()

## Commodity System

The `commodity_t` class represents currencies, securities, or other units of measure. It handles formatting, precision settings, and price history.

```mermaid
classDiagram
    class commodity_t {
        "Currency or asset type"
        +string symbol
        +precision_t precision
        +flags_t flags
        +base_t* base
        +add_price()
        +find_price()
        +print()
    }
    
    class annotated_commodity_t {
        "Commodity with annotations"
        +annotation_t details
        +referent()
        +strip_annotations()
    }
    
    class base_t {
        "Shared commodity data"
        +string symbol
        +precision_t precision
        +optional~amount_t~ smaller
        +optional~amount_t~ larger
        +optional~expr_t~ value_expr
    }
    
    commodity_t <|-- annotated_commodity_t: extends
    commodity_t --> base_t: references
```

Sources: [src/commodity.h:72-283](), [src/commodity.cc:42-524]()

### Commodity Properties

Commodities have several key properties:

1. **Symbol**: The identifier for the commodity (e.g., "$", "€", "AAPL")
2. **Precision**: The number of decimal places to display
3. **Formatting Flags**: Control how the commodity is displayed
   - `COMMODITY_STYLE_SUFFIXED`: Symbol appears after the amount
   - `COMMODITY_STYLE_SEPARATED`: Space between amount and symbol
   - `COMMODITY_STYLE_DECIMAL_COMMA`: Use comma as decimal separator
   - `COMMODITY_STYLE_THOUSANDS`: Use thousand separators

Sources: [src/commodity.h:83-97]()

### Price History

Commodities can maintain a history of prices, enabling valuation of amounts at different points in time:

```cpp
// Add a price point
commodity.add_price(datetime_t("2023/01/01"), amount_t("$150.00"));

// Find a price at a specific time
optional<price_point_t> price = commodity.find_price(&dollar_commodity, datetime_t("2023/02/01"));
```

The price history system enables:
- Historical valuation
- Currency conversion
- Portfolio valuation

Sources: [src/commodity.cc:45-219]()

## Implementation Details

### Copy-on-Write Model

Both `value_t` and `amount_t` use a copy-on-write model for efficiency:

```mermaid
flowchart TD
    A["Original Value"] --> B["Reference Counted Storage"]
    C["Copy of Value"] --> B
    
    D["Modify Copy"] --> E{"Is Reference Count > 1?"}
    E -->|Yes| F["Create New Storage"]
    E -->|No| G["Modify Existing Storage"]
    
    F --> H["Apply Changes"]
    G --> H
```

This approach allows for efficient copying of values while ensuring that modifications to one value don't affect others.

Sources: [src/value.h:241-250](), [src/amount.cc:276-340]()

### Value Storage

The internal representation of `value_t` uses a variant type to store different kinds of data:

```cpp
variant<bool,                // BOOLEAN
        datetime_t,          // DATETIME
        date_t,              // DATE
        long,                // INTEGER
        amount_t,            // AMOUNT
        balance_t *,         // BALANCE
        commodity_t const *, // COMMODITY
        string,              // STRING
        mask_t,              // MASK
        sequence_t *,        // SEQUENCE
        scope_t *,           // SCOPE
        boost::any           // ANY
       > data;
```

This allows `value_t` to efficiently store and manage different types of data.

Sources: [src/value.h:132-144]()

### Mathematical Precision

The `amount_t` class uses arbitrary precision arithmetic through the GNU Multiple Precision (GMP) library:

1. **Internal Representation**: Uses `mpq_t` (rational) for full precision
2. **Display Precision**: Controlled by the commodity's precision setting
3. **Extended Precision**: Additional precision is added during division to avoid losing information

This approach ensures accurate financial calculations without precision errors.

Sources: [src/amount.cc:97-235]()

## Integration with Other Systems

The Value System integrates with other parts of Ledger:

```mermaid
flowchart TD
    A["Journal & Transactions"] --> B["Value System"]
    B --> C["Reporting System"]
    B --> D["Expression System"]
    
    subgraph "Value System"
        E["value_t"] --> F["amount_t"]
        E --> G["balance_t"]
        F --> H["commodity_t"]
        G --> F
    end
    
    subgraph "Expression System"
        I["expr_t"] --> J["Calculation"]
        J --> E
    end
```

The Value System provides the mathematical foundation for:
1. **Transactions**: Storing and calculating amounts and balances
2. **Reports**: Formatting and displaying financial data
3. **Expressions**: Evaluating financial expressions and queries

Sources: [src/value.cc:32-40](), [src/amount.cc:226-270]()

---

# Page: Commodity Pool and Annotations

# Commodity Pool and Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/annotate.cc](src/annotate.cc)
- [src/annotate.h](src/annotate.h)
- [src/compare.cc](src/compare.cc)
- [src/compare.h](src/compare.h)
- [src/history.cc](src/history.cc)
- [src/history.h](src/history.h)
- [src/iterators.cc](src/iterators.cc)
- [src/iterators.h](src/iterators.h)
- [src/pool.cc](src/pool.cc)
- [src/pool.h](src/pool.h)
- [test/regress/2069.test](test/regress/2069.test)

</details>



The Commodity Pool and Annotations system in Ledger manages all commodities (currencies, stocks, or other financial instruments) and their metadata. This system provides the foundation for tracking different types of assets, their valuations, historical prices, and associated contextual information.

This page covers how commodities are managed in memory, how they can be annotated with additional information, and how price histories are maintained. For information about the value system and amount calculations, see [Value System](#2.2).

## Core Components

The commodity pool and annotation system consists of three primary components:

```mermaid
graph TD
    A["commodity_pool_t"] --> B["commodity_t/annotated_commodity_t"]
    A --> C["commodity_history_t"]
    B --> D["annotation_t"]
    C --> E["price relationships graph"]
```

Sources: [src/pool.h](), [src/commodity.h](), [src/annotate.h](), [src/history.h]()

### Commodity Pool

The commodity pool (`commodity_pool_t`) functions as the central registry for all commodities in a Ledger session. It maintains collections of both basic and annotated commodities and provides services for creating, finding, and exchanging commodities.

```mermaid
classDiagram
    class commodity_pool_t {
        +commodities_map commodities
        +annotated_commodities_map annotated_commodities
        +commodity_history_t commodity_price_history
        +commodity_t* null_commodity
        +commodity_t* default_commodity
        +bool keep_base
        +create(string symbol) commodity_t*
        +find(string symbol) commodity_t*
        +find_or_create(string symbol) commodity_t*
        +create(string symbol, annotation_t) commodity_t*
        +find_or_create(commodity_t&, annotation_t) commodity_t*
        +exchange(commodity_t&, amount_t&, datetime_t)
        +parse_price_directive(char* line)
    }
```

Sources: [src/pool.h:60-135](), [src/pool.cc:43-101]()

The pool is implemented as a singleton, accessible via `commodity_pool_t::current_pool`. Key members include:

- `commodities`: A map of symbol strings to commodity pointers
- `annotated_commodities`: A map of symbol/annotation pairs to annotated commodity pointers
- `commodity_price_history`: Storage for historical price relationships
- `null_commodity`: Special commodity representing no commodity
- `default_commodity`: Default commodity used when none is specified

### Annotations

Annotations add metadata to commodities, affecting how they're processed in calculations and displayed in reports. 

```mermaid
classDiagram
    class annotation_t {
        +optional~amount_t~ price
        +optional~date_t~ date
        +optional~string~ tag
        +optional~expr_t~ value_expr
        +parse(istream&)
        +print(ostream&)
        +operator<()
        +operator==()
    }
    
    class keep_details_t {
        +bool keep_price
        +bool keep_date
        +bool keep_tag
        +bool only_actuals
        +keep_all()
        +keep_any()
    }
    
    class annotated_commodity_t {
        +annotation_t details
        +commodity_t* ptr
        +commodity_t& referent()
        +find_price()
        +strip_annotations()
        +write_annotations()
    }
    
    annotated_commodity_t "1" --> "1" annotation_t : contains
    annotated_commodity_t --|> commodity_t : extends
```

Sources: [src/annotate.h:52-232](), [src/annotate.cc:42-375]()

The annotation system supports four types of annotations:

1. **Price annotations**: Associated per-unit costs/valuations (`{=$10.00}`)
2. **Date annotations**: Acquisition timestamps (`[2023-01-15]`) 
3. **Tag annotations**: User-defined labels (`(lot1)`)
4. **Value expression annotations**: Custom valuation formulas (`((market_price))`)

Annotation flags control behavior:
- `ANNOTATION_PRICE_CALCULATED`: Price was calculated automatically
- `ANNOTATION_PRICE_FIXATED`: Price is fixed (using `=` in the price annotation)
- `ANNOTATION_DATE_CALCULATED`: Date was calculated automatically
- `ANNOTATION_TAG_CALCULATED`: Tag was calculated automatically

### Price History

The price history subsystem (`commodity_history_t`) maintains historical price relationships between commodities using a graph-based structure.

```mermaid
classDiagram
    class commodity_history_t {
        -commodity_history_impl_t* p_impl
        +add_commodity(commodity_t&)
        +add_price(commodity_t&, datetime_t, amount_t)
        +find_price(commodity_t&, datetime_t)
        +find_price(commodity_t&, commodity_t&, datetime_t)
        +map_prices(function, commodity_t&, datetime_t)
    }
    
    class price_point_t {
        +datetime_t when
        +amount_t price
    }
    
    commodity_history_t -- price_point_t : returns
```

Sources: [src/history.h:55-92](), [src/history.cc:61-580]()

The price history system:
- Stores price relationships in a graph structure (using Boost Graph Library)
- Provides methods to find prices at specific points in time
- Supports finding conversion paths between commodities
- Can identify the shortest/best price conversion path

## Key Operations

### Creating and Finding Commodities

The commodity pool provides several methods for creating and finding commodities:

```mermaid
sequenceDiagram
    participant User as "Code"
    participant Pool as "commodity_pool_t"
    participant Comm as "commodity_t"
    
    User->>Pool: find_or_create("USD")
    Pool->>Pool: find("USD")
    alt Commodity exists
        Pool-->>User: Existing commodity
    else Commodity doesn't exist
        Pool->>Comm: create("USD")
        Pool->>Pool: commodities.insert(...)
        Pool-->>User: New commodity
    end
```

Sources: [src/pool.cc:55-101]()

### Creating Annotated Commodities

The pool creates and manages annotated commodities with special handling:

```mermaid
sequenceDiagram
    participant User as "Code"
    participant Pool as "commodity_pool_t"
    participant AnnComm as "annotated_commodity_t"
    
    User->>Pool: find_or_create(commodity, annotation)
    Pool->>Pool: find(symbol, annotation)
    alt Annotated commodity exists
        Pool-->>User: Existing annotated commodity
    else Annotated commodity doesn't exist
        Pool->>AnnComm: create(commodity, annotation)
        Pool->>Pool: annotated_commodities.insert(...)
        Pool-->>User: New annotated commodity
    end
```

Sources: [src/pool.cc:115-220]()

### Commodity Exchange and Price Recording

The `exchange` method facilitates recording prices and creating annotated commodities:

```mermaid
flowchart TD
    A["exchange(amount, cost, ...)"] --> B["Calculate per-unit cost"]
    B --> C{"Add price to history?"}
    C -->|Yes| D["commodity.add_price()"]
    C -->|No| E["Create annotation"]
    D --> E
    E --> F["Return cost_breakdown_t"]
```

Sources: [src/pool.cc:221-315]()

Key methods:
- `exchange(commodity, per_unit_cost, moment)`: Records a simple price point
- `exchange(amount, cost, ...)`: More complex version that calculates and records prices

The second version returns a `cost_breakdown_t` structure containing:
- `amount`: The original amount with price annotation
- `final_cost`: The total cost
- `basis_cost`: The cost considering existing price annotations

### Finding Prices

The price history system enables finding prices and conversions between commodities:

```mermaid
flowchart LR
    A["find_price(source, target, moment)"] --> B["Dijkstra shortest path on price graph"]
    B --> C["Extract/calculate conversion"]
    C --> D["Return price_point_t"]
```

Sources: [src/history.cc:375-546]()

Key price lookup capabilities:
- Find prices at specific dates
- Find conversion paths between commodities
- Handle direct and indirect price relationships
- Support date ranges for price lookup (`oldest` parameter)

### Stripping Annotations

Annotated commodities can have annotations selectively removed using the `strip_annotations` method:

```mermaid
flowchart LR
    A["strip_annotations(keep_details_t)"] --> B{"Which annotations to keep?"}
    B --> C["Create new commodity with selected annotations"]
    C --> D["Return commodity reference"]
```

Sources: [src/annotate.cc:309-367]()

The `keep_details_t` structure controls which annotations to preserve:
- `keep_price`: Whether to keep price annotations
- `keep_date`: Whether to keep date annotations
- `keep_tag`: Whether to keep tag annotations
- `only_actuals`: Whether to keep only explicit (not calculated) annotations

## Price Graph Structure

The price history uses a graph structure to represent commodity relationships:

```mermaid
graph TD
    USD["USD"] --- EUR["EUR"]
    USD --- BTC["BTC"]
    EUR --- GBP["GBP"]
    BTC --- ETH["ETH"]
    
    classDef commodity stroke:black;
    class USD,EUR,BTC,GBP,ETH commodity;
```

Sources: [src/history.cc:64-97](), [src/history.cc:435-546]()

In this graph:
- Each node is a commodity
- Each edge represents one or more recorded prices
- Edges store a map of timestamps to price points
- The graph is undirected, with prices potentially flowing both ways
- Dijkstra's algorithm finds the shortest/best price conversion path

## Parsing Price Directives

The commodity pool can parse price directives from journal files:

```mermaid
flowchart TD
    A["parse_price_directive(line)"] --> B["Parse date/time fields"]
    B --> C["Parse symbol and price"]
    C --> D["Find or create commodity"]
    D --> E["Add price to commodity"]
    E --> F["Return commodity and price point"]
```

Sources: [src/pool.cc:317-367]()

This handles price history lines in the format:
```
P 2023-01-15 USD 1.08 EUR
```

## Integration with Other Systems

The Commodity Pool and Annotations system interacts with several other parts of Ledger:

```mermaid
flowchart TD
    A["Journal Parsing"] -->|"Creates commodities"| B["Commodity Pool"]
    B -->|"Provides commodity data"| C["Value System"]
    B -->|"Provides price history"| D["Reporting System"]
    E["Expression System"] -->|"Evaluates annotations"| B
    B -->|"Creates annotated values"| F["Amount Calculations"]
    
    style A stroke:black
    style B stroke:black
    style C stroke:black
    style D stroke:black
    style E stroke:black
    style F stroke:black
```

Sources: [src/pool.cc](), [src/annotate.cc](), [src/history.cc]()

## Display and Output

When formatting amounts that contain annotated commodities, the annotations are displayed in standard formats:

- Price annotations: `{=$10.00}` or `{$10.00}` (with `=` for fixated prices)
- Date annotations: `[2023-01-15]`
- Tag annotations: `(lot1)`
- Value expression annotations: `((market_price))`

The `print` method in `annotation_t` handles this formatting:

Sources: [src/annotate.cc:197-217]()

## Common Use Cases

### Price History Recording and Conversion

Ledger uses the commodity pool to record prices from price directives and automatically calculate conversions:

```
P 2023-01-15 EUR 1.08 USD
```

This creates a price relationship that allows amounts to be converted between EUR and USD.

### Lot Tracking with Annotations

Annotations allow tracking specific lots of commodities:

```
2023-01-15 Buy stock
    Assets:Investments    10 AAPL {$150.00} [2023-01-15] (lot1)
    Assets:Cash          -$1500.00
```

This creates an annotated commodity with:
- Price annotation: `{$150.00}`
- Date annotation: `[2023-01-15]`
- Tag annotation: `(lot1)`

### Capital Gains Calculation

When selling an annotated commodity, the price history allows calculating gains:

```
2023-06-15 Sell stock
    Assets:Investments   -10 AAPL {$150.00} [2023-01-15] (lot1)
    Assets:Cash           $1800.00
    Income:Capital Gains
```

The difference between the current value ($1800) and the basis value ($1500) is automatically calculated and assigned to the Income:Capital Gains account.

## Conclusion

The Commodity Pool and Annotations system is a core part of Ledger's financial data model. It provides sophisticated handling of commodities, annotations, and price relationships that enables accurate multi-currency accounting and complex valuation operations.

This system is particularly valuable for:
- Working with multiple currencies and commodities
- Tracking specific lots of investments
- Recording and using historical price information
- Calculating capital gains
- Performing complex valuation calculations

---

# Page: Parsing System

# Parsing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/grammar.y](doc/grammar.y)
- [src/account.cc](src/account.cc)
- [src/account.h](src/account.h)
- [src/item.cc](src/item.cc)
- [src/item.h](src/item.h)
- [src/post.cc](src/post.cc)
- [src/post.h](src/post.h)
- [src/textual.cc](src/textual.cc)
- [src/xact.cc](src/xact.cc)
- [src/xact.h](src/xact.h)
- [tools/rename.sh](tools/rename.sh)

</details>



The Parsing System in Ledger is responsible for reading and interpreting journal files, converting text entries into structured data objects that can be used for reporting and analysis. This system sits between the raw text input and the core data model, serving as the bridge that populates the journal with accounts, transactions, postings, and metadata.

For information about how expressions are evaluated after parsing, see the [Expression System](#3.1).

## Architecture Overview

The Parsing System is built around a recursive descent parser that processes input line-by-line and translates it into the core data structures. It provides flexible syntax handling with support for various directives, transaction formats, and metadata annotations.

```mermaid
flowchart TD
    TextFile["Journal Text File"] --> TextualParser
    TextualParser["`instance_t (in textual.cc)`"] --> ReadLine
    ReadLine["read_line()"] --> ReadNextDirective
    ReadNextDirective["read_next_directive()"] --> DirectiveHandlers
    
    subgraph "Directive Handlers"
        DirectiveHandlers["Line Type Detection"] --> TransactionParser
        DirectiveHandlers --> AccountDirective["account_directive()"]
        DirectiveHandlers --> IncludeDirective["include_directive()"]
        DirectiveHandlers --> CommodityDirective["commodity_directive()"]
        DirectiveHandlers --> AutomatedXact["automated_xact_directive()"]
        DirectiveHandlers --> PeriodXact["period_xact_directive()"]
        DirectiveHandlers --> OptionDirective["option_directive()"]
        DirectiveHandlers --> OtherDirectives["Other Directives..."]
    end
    
    TransactionParser["xact_directive()"] --> ParseXact["parse_xact()"]
    ParseXact --> ParsePosts["parse_posts()"]
    ParsePosts --> ParsePost["parse_post()"]
    
    ParsePost --> JournalAddXact["journal->add_xact()"]
    AccountDirective --> JournalRegisterAccount["journal->register_account()"]
    
    JournalAddXact --> Journal["`journal_t`"]
    JournalRegisterAccount --> Journal
    
    Journal --> DataModel["Core Data Model"]
```

Sources: [src/textual.cc:243-312](), [src/textual.cc:361-463]()

## Parsing Process

The parsing process begins with the `parse()` method, which reads and processes the journal file line by line. Each line is analyzed to determine its type, and then handled by the appropriate directive processor.

### Line Reading

The parser reads lines from the input stream using the `read_line()` method, which handles line length validation, whitespace trimming, and BOM detection.

```mermaid
sequenceDiagram
    participant IA as "instance_t::parse()"
    participant RL as "read_line()"
    participant RND as "read_next_directive()"
    participant DH as "Directive Handlers"
    
    IA->>RL: Read next line
    RL-->>IA: Return line content and length
    IA->>RND: Process line
    RND->>RND: Determine line type
    RND->>DH: Call appropriate handler
    DH-->>IA: Return parsed data structure
```

Sources: [src/textual.cc:314-359]()

### Transaction Parsing

When the parser encounters a line starting with a date (typically digits 0-9), it begins transaction parsing through the `xact_directive()` method:

```mermaid
flowchart TD
    XactDirective["xact_directive()"] --> ParseXact["parse_xact()"]
    ParseXact --> CreateXact["Create xact_t object"]
    CreateXact --> ParsePostings["Parse postings"]
    ParsePostings --> ParsePost["parse_post()"]
    ParsePost --> ProcessAmount["Process amount/expr"]
    ParsePost --> ProcessAccount["Process account"]
    ParsePost --> ProcessMetadata["Process metadata"]
    ParsePostings --> FinalizeXact["xact->finalize()"]
    FinalizeXact --> BalanceCheck["Check balance"]
    BalanceXact["xact_base_t::finalize()"] --> AddToJournal["journal->add_xact()"]
```

Sources: [src/textual.cc:729-751](), [src/xact.cc:158-423]()

## Core Parser Components

### Instance Class

The `instance_t` class forms the backbone of the parsing system. It maintains the current parsing context and provides methods for processing different types of directives.

Key components of `instance_t`:

- **Context Management**: Tracks the current file, line number, and position
- **Directive Handlers**: Contains methods for each directive type
- **Application Stack**: Manages context-specific settings like current account, year, etc.
- **Error Handling**: Provides detailed error reporting

Sources: [src/textual.cc:74-220]()

### Parse Context

The `parse_context_t` and `parse_context_stack_t` structures maintain information about the current parsing state, including:

- File path and location
- Line buffer
- Position tracking
- Error count and messages
- Journal reference

The context stack allows recursive parsing through includes while maintaining the proper context.

Sources: [src/textual.cc:77-96]()

## Journal File Grammar

Ledger's journal file format follows a flexible, human-readable grammar. The parsing system supports this format through specialized handling of different line types.

### Basic Elements

```mermaid
classDiagram
    class Journal {
        Multiple entries
        Multiple directives
        Comments
        Blank lines
    }
    
    class Transaction {
        date
        status (optional)
        code (optional)
        payee (description)
        note (optional)
        multiple postings
    }
    
    class Posting {
        account
        amount (optional)
        cost (optional)
        note (optional)
        metadata (optional)
    }
    
    class Directive {
        Various command modifiers
        Configuration settings
        Special instructions
    }
    
    Journal --> Transaction: contains
    Journal --> Directive: contains
    Transaction --> Posting: contains
```

Sources: [doc/grammar.y:42-64](), [doc/grammar.y:114-126](), [doc/grammar.y:200-207]()

### Directive Types

The parser handles various directives including:

- **Account Directives**: Define account properties and metadata
- **Include Directives**: Include other journal files
- **Commodity Directives**: Define commodity properties and conversions
- **Automated Transactions**: Rules for auto-generating transactions
- **Periodic Transactions**: Recurring transactions
- **Option Directives**: Set program options within the journal

Sources: [src/textual.cc:153-202](), [src/textual.cc:582-842]()

## Data Construction

As the parser processes the input file, it constructs a hierarchical data model with these main entity types:

```mermaid
erDiagram
    JOURNAL ||--o{ ACCOUNT : contains
    JOURNAL ||--o{ TRANSACTION : contains
    TRANSACTION ||--o{ POSTING : contains
    ACCOUNT ||--o{ POSTING : contains
    
    JOURNAL {
        accounts_map accounts
        xacts_list xacts
        auto_xacts_list auto_xacts
        period_xacts_list period_xacts
    }
    
    TRANSACTION {
        date date
        optional_date aux_date
        string payee
        optional_string code
        optional_string note
        posts_list posts
    }
    
    POSTING {
        account_t account
        amount_t amount
        optional_amount cost
        optional_string note
        flags_t flags
    }
    
    ACCOUNT {
        string name
        accounts_map accounts
        posts_list posts
        optional_string note
        depth depth
    }
```

The parser converts text entries to these structured objects, which can then be queried, filtered, and reported on.

Sources: [src/account.h:58-293](), [src/xact.h:55-89](), [src/xact.h:91-132](), [src/post.h:51-263]()

## Special Parsing Features

### Metadata Handling

The parser can extract metadata from notes and tag lines, storing them with their respective items. This metadata is accessible through the expression system.

```mermaid
flowchart TD
    Note["Note/Comment Line"] --> ParseTags["parse_tags()"]
    ParseTags --> CheckTag["Check for metadata tag"]
    CheckTag -- "Tag found" --> ExtractValue["Extract tag value"]
    ExtractValue --> StoreMetadata["Store in item's metadata map"]
    StoreMetadata --> AccessViaExpr["Accessible via tag/meta functions"]
```

Sources: [src/item.cc:153-235]()

### Account Resolution

The parser handles account names hierarchically, resolving full account paths and maintaining the account tree structure:

```mermaid
flowchart TD
    PostingAccount["Account name in posting"] --> FindAccount["find_account()"]
    FindAccount --> CheckExists["Check if account exists"]
    CheckExists -- "Exists" --> ReturnAccount["Return existing account"]
    CheckExists -- "Not found" --> CreateAccount["Create new account"]
    CreateAccount --> ParseSubAccounts["Parse sub-accounts"]
    ParseSubAccounts --> ReturnNewAccount["Return created account"]
```

Sources: [src/account.cc:52-107]()

### Transaction Balancing

A key aspect of the parsing system is transaction balancing, which ensures accounting integrity:

```mermaid
flowchart TB
    ParseTransaction["Parse Transaction"] --> CompleteTransaction["Complete all postings"]
    CompleteTransaction --> Finalize["xact_base_t::finalize()"]
    Finalize --> ComputeBalance["Compute transaction balance"]
    ComputeBalance --> CheckNullPost["Check for null-amount posting"]
    CheckNullPost -- "Has null post" --> AssignBalancingAmount["Assign balancing amount"]
    CheckNullPost -- "No null post" --> CheckBalance["Check if balanced"]
    CheckBalance -- "Not balanced" --> Error["Throw balance_error"]
    CheckBalance -- "Balanced" --> ValidTransaction["Valid transaction"]
    AssignBalancingAmount --> ValidTransaction
```

Sources: [src/xact.cc:158-423]()

## Error Handling

The parsing system provides detailed error messages with context, line numbers, and descriptive explanations. Error handling includes:

- Syntax error detection
- Balance validation
- Circular reference prevention
- Context-sensitive error messages

Sources: [src/textual.cc:243-312]()

## Integration with Other Systems

The parsing system connects to other parts of Ledger:

- **Core Data Model**: Populates the journal, accounts, transactions, and postings
- **Expression System**: Provides context for evaluating expressions
- **Value System**: Handles amounts, costs, and balances
- **Reporting System**: Provides the data structure for report generation

The parser is designed to be flexible and extensible, allowing for future syntax enhancements while maintaining backward compatibility.

---

# Page: Expression System

# Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/expr.cc](src/expr.cc)
- [src/expr.h](src/expr.h)
- [src/op.cc](src/op.cc)
- [src/op.h](src/op.h)
- [src/parser.cc](src/parser.cc)
- [src/parser.h](src/parser.h)
- [src/predicate.h](src/predicate.h)
- [src/query.cc](src/query.cc)
- [src/query.h](src/query.h)
- [src/token.cc](src/token.cc)
- [src/token.h](src/token.h)
- [test/regress/1182_3.test](test/regress/1182_3.test)

</details>



The Expression System in Ledger provides a robust framework for parsing, compiling, and evaluating expressions used throughout the codebase. This system enables mathematical calculations, boolean logic, conditional operations, and function calls that power Ledger's querying, filtering, and reporting capabilities.

## Overview

The Expression System transforms textual expressions (like `account =~ "Expenses" and amount > $100`) into executable operations that produce values. It plays a central role in Ledger by:

- Enabling complex filtering of transactions and postings
- Performing calculations on financial data
- Supporting user-defined expressions in reports
- Providing extension points for custom functionality

Sources: [src/expr.h:31-185](), [src/op.h:32-352]()

## System Architecture

The Expression System follows a classic compiler pipeline pattern:

```mermaid
flowchart LR
    Text["Text Expression"] --> Lexer["Lexical Analysis\n(token_t)"]
    Lexer --> Parser["Syntax Analysis\n(parser_t)"]
    Parser --> ExprTree["Expression Tree\n(op_t nodes)"]
    ExprTree --> Compiler["Compilation\n(expr_t::compile)"]
    Compiler --> CompiledTree["Compiled Expression"]
    CompiledTree --> Evaluator["Evaluation\n(op_t::calc)"]
    Evaluator --> Result["Result Value\n(value_t)"]

    style Text fill:#ddd,stroke:#333,stroke-width:1px
    style Result fill:#ddd,stroke:#333,stroke-width:1px
```

The system consists of several key components:

- **expr_t**: Main expression container class that manages parsing, compilation, and evaluation
- **op_t**: Expression tree node representing operations, values, or identifiers
- **token_t**: Represents lexical tokens in the expression language
- **parser_t**: Constructs an expression tree from tokens
- **value_t**: Holds the result of expression evaluation

Sources: [src/expr.h:49-108](), [src/op.h:50-318](), [src/token.h:48-130](), [src/parser.h:49-121]()

## Expression Tree Structure

Expressions in Ledger are represented as trees of operations and values. The `op_t` class implements these tree nodes:

```mermaid
classDiagram
    class op_t {
        +kind_t kind
        +value_t as_value()
        +string as_ident()
        +func_t as_function()
        +ptr_op_t left()
        +ptr_op_t right()
        +value_t calc()
        +bool print()
        +void dump()
    }
    
    op_t --> "0..1" op_t: left_
    op_t --> "0..1" op_t: right_
    
    class kind_t {
        <<enumeration>>
        +VALUE
        +IDENT
        +FUNCTION
        +SCOPE
        +O_ADD
        +O_SUB
        +O_MUL
        +O_DIV
        +O_NEG
        +O_NOT
        +O_AND
        +O_OR
        +O_EQ
        +O_LT
        +O_GT
        +...
    }
    
    op_t --> kind_t
```

The expression tree is a hierarchical structure where:

- Terminal nodes represent values, identifiers, or functions
- Non-terminal nodes represent operations (unary or binary)
- Evaluation traverses the tree and computes results bottom-up

Sources: [src/op.h:71-123](), [src/op.cc:89-231]()

## Parsing Process

The parsing process converts text into an expression tree:

```mermaid
flowchart TD
    Text["Text Input"] --> Tokenization["Tokenization\n(token_t::next)"]
    Tokenization --> ParserEntry["Parser\n(parse_value_expr)"]
    
    subgraph "Recursive Descent Parser"
        ParserEntry --> AssignExpr["parse_assign_expr"]
        AssignExpr --> LambdaExpr["parse_lambda_expr"]
        LambdaExpr --> CommaExpr["parse_comma_expr"]
        CommaExpr --> QueryColonExpr["parse_querycolon_expr"]
        QueryColonExpr --> OrExpr["parse_or_expr"]
        OrExpr --> AndExpr["parse_and_expr"]
        AndExpr --> LogicExpr["parse_logic_expr"]
        LogicExpr --> AddExpr["parse_add_expr"]
        AddExpr --> MulExpr["parse_mul_expr"]
        MulExpr --> UnaryExpr["parse_unary_expr"]
        UnaryExpr --> DotExpr["parse_dot_expr"]
        DotExpr --> CallExpr["parse_call_expr"]
        CallExpr --> ValueTerm["parse_value_term"]
    end
    
    ValueTerm --> ExprTree["Expression Tree"]
```

The parser follows a recursive descent approach with precedence levels:

1. Tokenizer (`token_t::next`) breaks input into tokens
2. Parser (`parser_t`) builds the syntax tree by consuming tokens
3. Each parsing method handles a specific precedence level
4. Lower-level operations bind more tightly than higher-level ones

Sources: [src/token.cc:141-467](), [src/parser.cc:38-591]()

## Expression Compilation

After parsing, expressions undergo compilation:

```mermaid
flowchart LR
    ParsedExpr["Parsed Expression"] --> Compilation["op_t::compile"]
    Compilation --> SymbolResolution["Symbol Resolution\n(scope lookups)"]
    SymbolResolution --> ConstantFolding["Constant Folding\n(optimize constants)"]
    ConstantFolding --> CompiledExpr["Compiled Expression"]
```

Compilation performs important transformations:

1. **Symbol Resolution**: Identifiers are resolved into their definitions
2. **Scope Binding**: Variables are bound to their appropriate scopes
3. **Constant Folding**: Constant subexpressions are evaluated at compile time
4. **Lambda Processing**: Function parameters are registered in appropriate scopes

Sources: [src/op.cc:89-231](), [src/expr.cc:121-127]()

## Expression Evaluation

Evaluation traverses the compiled expression tree to produce a result:

```mermaid
flowchart TD
    Start["expr_t::calc()"] --> OpCalc["op_t::calc()"]
    
    OpCalc --> ValueNode["VALUE\nReturn constant"]
    OpCalc --> IdentNode["IDENT\nLookup and evaluate"]
    OpCalc --> FunctionNode["FUNCTION\nCall with arguments"]
    OpCalc --> UnaryOp["Unary Operators\n(NOT, NEG, etc.)"]
    OpCalc --> BinaryOp["Binary Operators\n(ADD, SUB, MUL, etc.)"]
    OpCalc --> ControlFlow["Control Flow\n(AND, OR, QUERY, etc.)"]
    
    ValueNode --> Result["value_t result"]
    IdentNode --> Result
    FunctionNode --> Result
    UnaryOp --> Result
    BinaryOp --> Result
    ControlFlow --> Result
```

The evaluation process:

1. Recursively traverses the expression tree
2. Evaluates operands before operations
3. Performs type checking and conversions
4. Returns the result as a `value_t` object

Sources: [src/op.cc:250-428](), [src/expr.cc:129-173]()

## Operators and Expression Types

The Expression System supports a rich set of operators:

| Category | Operators | Description |
|----------|-----------|-------------|
| Arithmetic | `+`, `-`, `*`, `/` | Basic math operations |
| Logical | `and`, `or`, `not`, `&`, `\|`, `!` | Boolean operations |
| Comparison | `==`, `!=`, `<`, `<=`, `>`, `>=` | Value comparisons |
| Pattern Matching | `=~`, `!~` | Regular expression matching |
| Conditional | `?:`, `if-else` | Conditional evaluation |
| Function | `func()`, `->` (lambda) | Function calls, definitions |
| Sequence | `,`, `;` | Expression sequences |
| Assignment | `=` | Variable assignment |
| Access | `.` | Member access |

Sources: [src/op.h:71-123](), [src/parser.cc:177-549](), [src/token.cc:164-454]()

## Integration with Other Systems

The Expression System integrates with several core Ledger components:

```mermaid
flowchart TB
    ExprSystem["Expression System\n(expr_t, op_t)"] --> Value["Value System\n(value_t, amount_t)"]
    ExprSystem --> Query["Query System\n(query_t, predicate_t)"]
    ExprSystem --> Report["Report System\n(report_t, format_t)"]
    
    Query --> Journal["Journal System\n(journal_t, xact_t)"]
    Report --> Journal
    
    Journal --> Filters["Filtering System"]
    Filters --> ExprSystem
```

Key integration points:

1. **Query/Predicate System**: Uses expressions to filter transactions and postings
2. **Value System**: Expressions can calculate with monetary amounts and commodities
3. **Report System**: Expressions control report formatting and calculations
4. **Scope System**: Provides contexts for variable resolution and function invocation

Sources: [src/query.h:48-351](), [src/predicate.h:50-94]()

## Advanced Features

The Expression System includes several advanced capabilities:

### Function Definitions and Calls

Functions can be defined using lambda syntax and called with arguments:

```
define foo(x, y) = x + y * 2
foo(10, 20)  # Returns 50
```

The system handles:
- Parameter binding
- Recursive function calls
- First-class functions

Sources: [src/op.cc:474-535](), [src/op.cc:142-170]()

### Scoping and Symbol Resolution

Expressions maintain lexical scoping with proper variable resolution:

```
x = 10; { y = 20; x + y }  # Returns 30
```

The scoping system includes:
- Global and local scopes
- Symbol tables for variable lookup
- Proper nesting of scopes

Sources: [src/op.cc:235-247](), [src/op.cc:125-141]()

### Error Handling

The Expression System provides detailed error reporting:

- Syntax error detection with line/column information
- Runtime error reporting with expression context
- Type checking and validation

Sources: [src/token.cc:469-535](), [src/expr.cc:129-173]()

## Usage Examples

The Expression System powers many Ledger features:

1. **Transaction Filtering**:
   ```
   ledger bal Expenses and date >= 2023/01/01
   ```

2. **Value Calculations**:
   ```
   ledger equity Assets:Checking - (Liabilities:CreditCard * 0.5)
   ```

3. **Custom Reports**:
   ```
   ledger reg --display "amount > $100" --format "%-30(account) %12(amount)"
   ```

4. **Metadata Queries**:
   ```
   ledger bal expr "has_tag('SecondTag')"
   ```

Sources: [test/regress/1182_3.test:1-14](), [src/query.cc:250-301]()

## Summary

The Expression System is a foundational component of Ledger that provides:

1. A flexible expression language with rich operators
2. A complete parsing, compilation, and evaluation pipeline
3. Integration with filtering, reporting, and calculation systems
4. Support for user-defined functions and variables

This system enables much of Ledger's power and flexibility, allowing users to create sophisticated reports and analyses of their financial data.

---

# Page: Symbol Resolution and Scopes

# Symbol Resolution and Scopes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/expr.cc](src/expr.cc)
- [src/expr.h](src/expr.h)
- [src/global.h](src/global.h)
- [src/op.cc](src/op.cc)
- [src/op.h](src/op.h)
- [src/parser.cc](src/parser.cc)
- [src/parser.h](src/parser.h)
- [src/scope.cc](src/scope.cc)
- [src/scope.h](src/scope.h)
- [src/token.cc](src/token.cc)
- [src/token.h](src/token.h)

</details>



This page documents the symbol resolution and scope mechanisms in Ledger. This system provides the foundation for variable lookups, function definition, and expression evaluation throughout the codebase. For information about the expression parsing and evaluation system itself, see [Expression System](#3.1).

## Overview of the Scope System

The scope system in Ledger establishes a hierarchical context for resolving identifiers (like variable and function names) during expression compilation and evaluation. Scopes can be nested and chained, allowing for lexical closures and proper variable scoping rules.

```mermaid
classDiagram
    class "scope_t" {
        <<abstract>>
        +define(kind_t, string, ptr_op_t)
        +lookup(kind_t, string): ptr_op_t
        +type_context(): type_t
        +type_required(): bool
        +description(): string
    }
    
    class "empty_scope_t" {
        +lookup(kind_t, string): ptr_op_t
    }
    
    class "child_scope_t" {
        +scope_t* parent
        +lookup(kind_t, string): ptr_op_t
    }
    
    class "bind_scope_t" {
        +scope_t& grandchild
        +lookup(kind_t, string): ptr_op_t
    }
    
    class "symbol_scope_t" {
        -symbol_map symbols
        +define(kind_t, string, ptr_op_t)
        +lookup(kind_t, string): ptr_op_t
    }
    
    class "context_scope_t" {
        -value_t::type_t value_type_context
        -bool required
    }
    
    class "call_scope_t" {
        +value_t args
        +resolve(size_t, type_t, bool): value_t&
    }
    
    class "global_scope_t" {
        +session_ptr: shared_ptr~session_t~
        +report_stack: ptr_list~report_t~
        +lookup(kind_t, string): ptr_op_t
    }
    
    "scope_t" <|-- "empty_scope_t"
    "scope_t" <|-- "child_scope_t"
    "child_scope_t" <|-- "bind_scope_t"
    "child_scope_t" <|-- "symbol_scope_t"
    "child_scope_t" <|-- "context_scope_t"
    "context_scope_t" <|-- "call_scope_t"
    "scope_t" <|-- "global_scope_t"
```

Sources: [src/scope.h:89-115](), [src/scope.h:117-133](), [src/scope.h:135-162](), [src/scope.h:164-198](), [src/scope.h:243-275](), [src/global.h:51-180]()

## Symbol Types and Structure

Symbols in Ledger are represented by the `symbol_t` structure and can have different kinds based on their purpose in the system.

```mermaid
classDiagram
    class "symbol_t" {
        +kind_t kind
        +string name
        +expr_t::ptr_op_t definition
        +symbol_t()
        +symbol_t(kind_t, string, ptr_op_t)
    }
    
    class "symbol_t::kind_t" {
        <<enumeration>>
        UNKNOWN
        FUNCTION
        OPTION
        PRECOMMAND
        COMMAND
        DIRECTIVE
        FORMAT
    }
    
    "symbol_t" --> "symbol_t::kind_t"
```

The different symbol kinds have specific purposes:

| Symbol Kind | Purpose |
|-------------|---------|
| `FUNCTION`  | Variables and functions used in expressions |
| `OPTION`    | Command-line options and settings |
| `PRECOMMAND`| Commands processed before standard commands |
| `COMMAND`   | Primary Ledger commands (like balance, register) |
| `DIRECTIVE` | Special directives in journal files |
| `FORMAT`    | Format specifications for reports |

Sources: [src/scope.h:48-85]()

## Symbol Resolution Process

When a symbol needs to be resolved, either during expression compilation or evaluation, Ledger follows a hierarchical lookup process:

```mermaid
flowchart TB
    Start["Symbol Lookup\nstart"] --> IsSymbol{"Is it in current\nsymbol scope?"}
    
    IsSymbol -- "Yes" --> ReturnSymbol["Return definition"]
    IsSymbol -- "No" --> HasParent{"Does scope\nhave parent?"}
    
    HasParent -- "Yes" --> LookupParent["Lookup in parent scope"]
    HasParent -- "No" --> ReturnNull["Return NULL\n(symbol not found)"]
    
    LookupParent --> Start
    
    subgraph "bind_scope_t Special Case"
        BindStart["Symbol Lookup\nin bind_scope_t"] --> LookupGrandchild["First lookup in grandchild scope"]
        LookupGrandchild --> FoundInGrandchild{"Found in\ngrandchild?"}
        FoundInGrandchild -- "Yes" --> ReturnFromGrandchild["Return definition"]
        FoundInGrandchild -- "No" --> LookupBindParent["Lookup in parent scope"]
    end
```

Sources: [src/scope.cc:41-77](), [src/scope.h:192-197]()

## Expression Compilation and Symbol Resolution

During expression compilation, symbols are looked up and resolved where possible:

```mermaid
sequenceDiagram
    participant Expression as "expr_t"
    participant Op as "op_t"
    participant Scope as "scope_t"
    
    Expression->>Op: compile(scope)
    
    alt is identifier (IDENT)
        Op->>Scope: lookup(FUNCTION, ident_name)
        
        alt symbol found
            Scope-->>Op: return definition
            Op->>Op: store definition pointer
        else symbol not found
            Scope-->>Op: return NULL
            Note over Op: leave as IDENT for runtime resolution
        end
    else is function definition (O_LAMBDA)
        Op->>Op: create parameter scope
        Op->>Op: define parameters as PLUGs
        Op->>Op: compile body with parameter scope
    else is binary operation
        Op->>Op: compile left operand
        Op->>Op: compile right operand
    end
    
    Op-->>Expression: return compiled operation tree
```

The crucial part of symbol resolution happens in the `op_t::compile` method, which looks up identifiers in the provided scope:

```cpp
if (is_ident()) {
  ptr_op_t def;
  if (param_scope)
    def = param_scope->lookup(symbol_t::FUNCTION, as_ident());
  if (! def)
    def = scope_ptr->lookup(symbol_t::FUNCTION, as_ident());
  if (def) {
    result = copy(def);
  }
  else if (left()) {
    result = copy();
  }
  else {
    result = this;
  }
}
```

Sources: [src/op.cc:89-231](), [src/op.cc:106-130]()

## Runtime Evaluation and Symbol Resolution

During expression evaluation, the compiled operation tree is traversed and symbols are evaluated:

```mermaid
flowchart TB
    Start["Begin evaluation\nof operation"] --> OpKind{"What kind of\noperation?"}
    
    OpKind -- "IDENT" --> LookupId["Look up identifier\ndefinition"]
    LookupId --> EvalId["Evaluate definition"]
    
    OpKind -- "O_CALL" --> FindFunction["Find function\ndefinition"]
    FindFunction --> CreateCallScope["Create call scope\nwith arguments"]
    CreateCallScope --> CallFunction["Call function"]
    
    OpKind -- "Binary operation" --> EvalLeft["Evaluate left\noperand"]
    EvalLeft --> EvalRight["Evaluate right\noperand"]
    EvalRight --> CombineResults["Combine results"]
    
    EvalId --> Return["Return result"]
    CallFunction --> Return
    CombineResults --> Return
```

For identifiers, the `op_t::calc` method performs the following steps:

1. Check if the identifier already has a definition pointer (from compilation)
2. If not, look up the identifier in the current scope
3. Evaluate the definition and return the result

This is implemented in `lookup_ident` and used in the `IDENT` case of `op_t::calc`:

```cpp
expr_t::ptr_op_t lookup_ident(expr_t::ptr_op_t op, scope_t& scope)
{
  expr_t::ptr_op_t def = op->left();

  // If no definition was pre-compiled for this identifier, look it up
  // in the current scope.
  if (! def || def->kind == expr_t::op_t::PLUG) {
    def = scope.lookup(symbol_t::FUNCTION, op->as_ident());
  }
  if (! def)
    throw_(calc_error, _f("Unknown identifier '%1%'") % op->as_ident());
  return def;
}
```

Sources: [src/op.cc:234-247](), [src/op.cc:250-436](), [src/op.cc:265-280]()

## Function Calls and Scope Binding

Function calls in Ledger use scope binding to create a proper lexical closure:

```mermaid
flowchart TB
    CallExpr["Function call\nexpression"] --> FindFunction["Find function\ndefinition"]
    
    FindFunction --> IsFunctionOrLambda{"Is it a FUNCTION\nor O_LAMBDA?"}
    
    IsFunctionOrLambda -- "FUNCTION" --> CallDirect["Call function directly\nwith call_scope_t"]
    
    IsFunctionOrLambda -- "O_LAMBDA" --> PrepareArgs["Prepare arguments\nin symbol_scope_t"]
    PrepareArgs --> SetupScope["Setup bind_scope_t\ncombining definition scope\nand argument scope"]
    SetupScope --> EvalBody["Evaluate function body\nin combined scope"]
    
    CallDirect --> ReturnResult["Return result"]
    EvalBody --> ReturnResult
```

The key to function calls is the `call_lambda` function, which:

1. Creates a scope for function arguments
2. Defines each parameter with its corresponding argument value
3. Creates a bind scope combining the definition environment and argument scope
4. Evaluates the function body in this combined scope

```cpp
if (func->right()->is_scope()) {
  bind_scope_t outer_scope(scope, *func->right()->as_scope());
  bind_scope_t bound_scope(outer_scope, args_scope);

  return func->right()->left()->calc(bound_scope, locus, depth + 1);
} else {
  return func->right()->calc(args_scope, locus, depth + 1);
}
```

Sources: [src/op.cc:474-518](), [src/op.cc:537-562]()

## Argument Resolution in Call Scopes

When function arguments are provided, they might be expressions that need evaluation. The `call_scope_t` class handles this:

```mermaid
flowchart TB
    GetArg["Request argument\nfrom call_scope_t"] --> IsExpr{"Is argument an\nexpression?"}
    
    IsExpr -- "Yes" --> CreateContextScope["Create context_scope_t\nwith type requirements"]
    CreateContextScope --> EvalExpr["Evaluate expression\nin context scope"]
    EvalExpr --> CheckType{"Does result match\nrequired type?"}
    
    CheckType -- "Yes" --> ReturnValue["Return evaluated value"]
    CheckType -- "No" --> ConvertType["Convert to required type\nif possible"]
    
    IsExpr -- "No" --> ReturnValue
    
    ConvertType --> ReturnValue
```

The `call_scope_t::resolve` method handles this process:

```cpp
value_t& call_scope_t::resolve(const std::size_t index,
                              value_t::type_t context,
                              const bool required)
{
  if (index >= args.size())
    throw_(calc_error, _("Too few arguments to function"));

  value_t& value(args[index]);
  if (value.is_any()) {
    context_scope_t scope(*this, context, required);
    value = as_expr(value)->calc(scope, locus, depth);
    if (required && ! value.is_type(context))
      throw_(calc_error, _f("Expected %1% for argument %2%, but received %3%")
            % value.label(context) % index % value.label());
  }
  return value;
}
```

Sources: [src/scope.cc:79-95](), [src/scope.h:312-323]()

## Scope Searching and Navigation

Ledger provides a generic algorithm for finding scopes of a specific type in the scope hierarchy:

```mermaid
flowchart TB
    Start["search_scope<T>(scope)"] --> IsSameType{"Is scope of type T?"}
    
    IsSameType -- "Yes" --> ReturnScope["Return scope"]
    IsSameType -- "No" --> IsBindScope{"Is scope a bind_scope_t?"}
    
    IsBindScope -- "Yes" --> SearchGrandchild["Search in grandchild"]
    SearchGrandchild --> FoundInGrandchild{"Found in\ngrandchild?"}
    
    FoundInGrandchild -- "Yes" --> ReturnFromGrandchild["Return found scope"]
    FoundInGrandchild -- "No" --> SearchParent["Search in parent"]
    
    IsBindScope -- "No" --> IsChildScope{"Is scope a child_scope_t?"}
    
    IsChildScope -- "Yes" --> SearchParentScope["Search in parent scope"]
    IsChildScope -- "No" --> ReturnNull["Return NULL"]
    
    SearchParent --> ReturnParentResult["Return result"]
    SearchParentScope --> ReturnParentScope["Return result"]
```

This template function allows finding specialized scopes (like a `report_t` scope) within a complex nested scope hierarchy:

```cpp
template <typename T>
T * search_scope(scope_t * ptr, bool prefer_direct_parents = false)
{
  if (T * sought = dynamic_cast<T *>(ptr))
    return sought;

  if (bind_scope_t * scope = dynamic_cast<bind_scope_t *>(ptr)) {
    if (T * sought = search_scope<T>(prefer_direct_parents ?
                                    scope->parent : &scope->grandchild))
      return sought;
    return search_scope<T>(prefer_direct_parents ?
                         &scope->grandchild : scope->parent);
  }
  else if (child_scope_t * child_scope = dynamic_cast<child_scope_t *>(ptr)) {
    return search_scope<T>(child_scope->parent);
  }
  return NULL;
}
```

Sources: [src/scope.h:200-219]()

## The Global Scope

The `global_scope_t` class serves as the root scope for the entire Ledger application:

```mermaid
flowchart TB
    GlobalScope["global_scope_t"] --> SessionPtr["session_ptr\n(session_t)"]
    GlobalScope --> ReportStack["report_stack\n(ptr_list<report_t>)"]
    
    SessionPtr --> Journal["Journal data"]
    ReportStack --> CurrentReport["Current report settings"]
    
    GlobalScope --> OptionDefs["Option definitions"]
    GlobalScope --> CommandDefs["Command definitions"]
    
    OptionDefs --> CLIHandling["Command-line option handling"]
    CommandDefs --> CommandExecution["Command execution"]
```

The global scope provides:
- Access to the session (which contains the journal)
- Access to the current report
- Definitions for command-line options
- Definitions for Ledger commands
- The entry point for symbol resolution

Sources: [src/global.h:51-180]()

## Practical Examples

Here are some examples of how Ledger's scope system works in practice:

### Function Definition and Call

```
define add(x, y) = x + y
add(10, 20)
```

1. During compilation of the definition:
   - An `O_DEFINE` operation is created
   - A parameter scope is set up for `x` and `y`
   - The expression `x + y` is compiled in this parameter scope
   - The function is stored in the current scope as "add"

2. During compilation of the call:
   - "add" is looked up in the scope
   - An `O_CALL` operation is created with the function definition and arguments

3. During evaluation of the call:
   - A call scope is created with the arguments `10` and `20`
   - The function body is evaluated with `x = 10` and `y = 20`
   - The result `30` is returned

### Lexical Scoping Example

```
{
    define x = 10
    define f(y) = x + y  // captures x = 10
    {
        define x = 20
        f(5)  // returns 15, not 25
    }
}
```

1. The outer scope defines `x = 10`
2. The function `f` is compiled in this scope, capturing `x = 10`
3. An inner scope defines a new `x = 20`
4. When `f(5)` is called, it uses the captured value `x = 10`, not the inner `x = 20`
5. This demonstrates lexical closure - functions use the variable bindings from their definition site

## Implementation Details

### Symbol Storage in symbol_scope_t

The `symbol_scope_t` class uses a map to store symbol definitions:

```cpp
class symbol_scope_t : public child_scope_t
{
  typedef std::map<symbol_t, expr_t::ptr_op_t> symbol_map;
  optional<symbol_map> symbols;
  
  // Methods for lookup and define
};
```

When a symbol is defined, it's inserted into this map:

```cpp
void symbol_scope_t::define(const symbol_t::kind_t kind,
                           const string& name, expr_t::ptr_op_t def)
{
  if (! symbols)
    symbols = symbol_map();

  std::pair<symbol_map::iterator, bool> result
    = symbols->insert(symbol_map::value_type(symbol_t(kind, name, def), def));
  // Handle redefinition...
}
```

Sources: [src/scope.h:243-275](), [src/scope.cc:41-63]()

### Identifier Resolution During Evaluation

When an identifier is encountered during evaluation, its definition is looked up and evaluated:

```cpp
case IDENT:
  if (ptr_op_t definition = lookup_ident(this, scope)) {
    // Evaluating an identifier is the same as calling its definition directly
    result = definition->calc(scope, locus, depth + 1);
    check_type_context(scope, result);
  }
  break;
```

The `lookup_ident` function handles the lookup process:

```cpp
expr_t::ptr_op_t lookup_ident(expr_t::ptr_op_t op, scope_t& scope)
{
  expr_t::ptr_op_t def = op->left();

  // If no definition was pre-compiled for this identifier, look it up
  // in the current scope.
  if (! def || def->kind == expr_t::op_t::PLUG) {
    def = scope.lookup(symbol_t::FUNCTION, op->as_ident());
  }
  if (! def)
    throw_(calc_error, _f("Unknown identifier '%1%'") % op->as_ident());
  return def;
}
```

Sources: [src/op.cc:265-280](), [src/op.cc:234-247]()

## Conclusion

The symbol resolution and scope system in Ledger provides a robust foundation for:

1. **Expression evaluation** with variable and function references
2. **Lexical scoping** with proper variable visibility and closures
3. **Function calls** with argument passing and evaluation
4. **Type safety** through context scopes
5. **Command system** extensibility through the global scope

This system is essential for Ledger's expression-based reporting and filtering capabilities, allowing users to write complex financial queries and reports.

Sources: [src/scope.h](), [src/op.cc](), [src/global.h]()

---

# Page: Reporting System

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ledger.1](doc/ledger.1)
- [doc/ledger3.texi](doc/ledger3.texi)
- [src/chain.cc](src/chain.cc)
- [src/filters.cc](src/filters.cc)
- [src/filters.h](src/filters.h)
- [src/global.cc](src/global.cc)
- [src/journal.cc](src/journal.cc)
- [src/journal.h](src/journal.h)
- [src/output.cc](src/output.cc)
- [src/output.h](src/output.h)
- [src/precmd.cc](src/precmd.cc)
- [src/report.cc](src/report.cc)
- [src/report.h](src/report.h)
- [src/session.cc](src/session.cc)
- [src/session.h](src/session.h)
- [src/times.cc](src/times.cc)
- [src/times.h](src/times.h)

</details>



The Reporting System in Ledger transforms journal data into useful financial reports. This document explains the architecture, components, and process of generating reports from a Ledger journal. For information about the Core Data Model that reporting operates on, see [Core Data Model](#2) and for the Expression System that powers report filtering, see [Expression System](#3.1).

## Overview

The Reporting System is responsible for turning raw journal data into meaningful financial reports like balance statements, register listings, and budget comparisons. It provides a flexible pipeline that:

1. Takes raw journal data as input
2. Filters and selects the relevant transactions and postings
3. Processes and transforms the data
4. Formats and outputs the results in user-configurable ways

The system is designed to be highly customizable through command-line options, expressions, format strings, and predicate-based filtering.

Sources: [src/report.h:102-124](). [src/report.cc:52-71]()

## Architecture

The Reporting System consists of several interconnected components that transform journal data into formatted reports.

### System Architecture

```mermaid
flowchart TD
    subgraph "Reporting System"
        Report["report_t"]
        Filters["Filtering System"]
        Format["Formatting System"]
        Output["Output Handlers"]
    end

    Journal["journal_t (Data)"] --> Report
    Report --> Filters
    Filters --> Format
    Format --> Output
    Output --> User["User Interface"]

    Session["session_t"] --> Report
    ExpressionSystem["Expression System"] --> Report
    ExpressionSystem --> Filters

    Report -- "Creates/configures" --> Filters
    Report -- "Creates/configures" --> Format
    Report -- "Creates/configures" --> Output
```

The `report_t` class is the central component that orchestrates the entire reporting process. It maintains the report state and connects all other components.

Sources: [src/report.h:103-104](), [src/filters.h:42-59](), [src/output.h:56-93]()

### Data Flow

```mermaid
flowchart LR
    subgraph "Input"
        Journal["Journal Data"]
        Options["User Options"]
    end

    subgraph "Filtering"
        Select["Selection & Filtering"]
        Process["Data Processing"]
        Group["Grouping & Organizing"]
    end

    subgraph "Output"
        Format["Format Application"]
        Render["Rendering"]
    end

    Journal --> |"journal_posts_iterator"| Select
    Options --> |"Configure"| Select
    Options --> |"Configure"| Process
    Options --> |"Configure"| Format

    Select --> Process
    Process --> Group
    Group --> Format
    Format --> Render
    Render --> FinalOutput["Final Output"]
```

This diagram shows how data flows through the Reporting System from the journal to the final output, with user options influencing each stage.

Sources: [src/report.cc:346-358](), [src/report.cc:459-483](), [src/chain.cc:42-80]()

## Report Generation Process

### Initialization

Reports begin with the creation of a `report_t` object, which is initialized with references to the current session and output stream. Command-line options are parsed and normalized to configure the report behavior.

```mermaid
sequenceDiagram
    participant User
    participant CLI as Command Line Interface
    participant Session as session_t
    participant Report as report_t
    participant Journal as journal_t

    User->>CLI: Issues command (e.g., "balance")
    CLI->>Session: Creates or accesses session
    Session->>Journal: Reads journal data
    CLI->>Report: Creates report object
    Report->>Report: normalize_options()
    Report->>Report: parse_query_args()
```

Sources: [src/report.cc:54-144](), [src/report.cc:272-292]()

### Handler Chain Construction

Reports are generated by constructing a chain of handlers that process each posting or account.

```mermaid
flowchart TD
    subgraph "Handler Chain"
        direction LR
        F1["Filter 1"] --> F2["Filter 2"] --> F3["Filter 3"] --> Output["Output Handler"]
    end

    Inputs["journal_t/Raw Data"] --> F1
    Output --> FinalOutput["Formatted Output"]
```

The chain is constructed in `chain_handlers()`, `chain_post_handlers()`, and related functions.

Sources: [src/chain.cc:42-193](), [src/report.cc:346-385]()

### Data Processing

Once the handler chain is constructed, journal data is passed through it:

1. The `posts_report()`, `accounts_report()`, or `commodities_report()` method is called
2. A data iterator retrieves raw journal data
3. The `pass_down_posts()` or `pass_down_accounts()` function feeds data through the handler chain
4. Each handler in the chain processes the data and passes it to the next handler
5. The final handler formats and outputs the results

Sources: [src/report.cc:346-366](), [src/report.cc:459-483](), [src/filters.cc:38-85]()

## Filtering System

The filtering system processes and transforms postings before they reach the output stage.

### Filter Types

Ledger includes many specialized filters:

| Filter Class | Purpose |
|--------------|---------|
| `post_splitter` | Groups postings by a common attribute |
| `filter_posts` | Selects posts based on a predicate |
| `sort_posts` | Sorts postings by a specified criterion |
| `calc_posts` | Calculates values for postings |
| `truncate_xacts` | Limits output to specified transactions |
| `collapse_posts` | Combines similar postings |
| `display_filter_posts` | Controls display attributes |
| `changed_value_posts` | Handles value changes |

Sources: [src/filters.h:59-103](), [src/filters.cc:43-76](), [src/filters.cc:326-397]()

### Filter Chain Construction

The filter chain is constructed based on command-line options and report type:

```mermaid
flowchart LR
    base["Base Handler"] --> out["Output Handler"]

    subgraph "Optional Filters"
        direction TB
        A["anonymize_posts"] 
        B["filter_posts"]
        C["budget_posts"]
        D["forecast_posts"]
        E["sort_posts"]
        F["calc_posts"]
        G["display_filter_posts"]
    end

    cli["Command-Line Options"] --> |"Determine which\nfilters to include"| chain["chain_handlers()"]
    chain --> |"Constructs filter chain"| Final["Complete Handler Chain"]

    A -.-> Final
    B -.-> Final
    C -.-> Final
    D -.-> Final
    E -.-> Final
    F -.-> Final
    G -.-> Final
```

The `chain_pre_post_handlers()`, `chain_post_handlers()`, and `chain_handlers()` functions dynamically build the filter chain based on report options.

Sources: [src/chain.cc:42-193](), [src/report.cc:346-385]()

## Formatting and Output

The formatting system controls how data is presented to the user.

### Format Strings

Ledger uses format strings to specify how data should be displayed. The `format_t` class parses and interprets these strings, which may contain:

- Static text
- Field references (e.g., `%(date)`, `%(payee)`)
- Value expressions (e.g., `%(quantity(amount))`)
- Conditional formatting (e.g., `%(?cleared TRUE:FALSE)`)
- Justification and width controls (e.g., `%(justify(display_amount, 12))`)

Sources: [src/output.cc:44-73](), [src/output.cc:128-166]()

### Output Handlers

The output handlers take processed data and format it for display:

- `format_posts`: Formats and displays individual postings
- `format_accounts`: Formats and displays account hierarchies

These handlers use the format strings to determine how data should be presented.

```mermaid
flowchart TD
    subgraph "Output Process"
        F["format_t Objects"] --> |"Parse format strings"| H["Output Handlers"]
        H --> |"Apply formats to"| D["Data"]
        D --> |"Produce"| O["Formatted Output"]
    end

    subgraph "Handler Types"
        P["format_posts"]
        A["format_accounts"]
        C["format_commodities"]
    end

    H --- P
    H --- A
    H --- C
```

Sources: [src/output.h:56-93](), [src/output.cc:44-126](), [src/output.cc:128-238]()

## Common Reports

Ledger provides several built-in report types:

| Report | Command | Description | Implementation |
|--------|---------|-------------|----------------|
| Balance | `balance` | Shows account balances | `accounts_report()` |
| Register | `register` | Shows a list of transactions | `posts_report()` |
| Print | `print` | Shows transactions in ledger format | `posts_report()` with special formatting |
| Equity | `equity` | Shows balance sheet | `posts_report()` with equity handling |
| Commodities | `commodities` | Lists used commodities | `commodities_report()` |

Each report type configures the filter chain and output handlers differently to produce the desired results.

Sources: [src/report.cc:346-366](), [src/report.cc:363-385](), [src/report.cc:459-483]()

## Extending the Reporting System

### Custom Reports

New report types can be created by:
1. Defining a new command verb in the command-line interface
2. Configuring a report_t object with appropriate options
3. Calling the appropriate report generation method
4. Specifying custom filters and output formatting

### Custom Formats

Format strings can be customized using the `-F` or `--format` option. For example:

```
ledger register -F "%(date) %(payee) %(amount)\n"
```

### Custom Filtering

Complex filters can be created using value expressions and predicates, for example:

```
ledger register expenses and date>2023/01/01
```

Sources: [src/report.cc:294-324](), [src/filters.cc:326-366]()

## Report Options

The reporting system provides numerous options to customize output:

- Filtering options (`--limit`, `--begin`, `--end`, etc.)
- Formatting options (`--format`, `--date-format`, etc.)
- Calculation options (`--market`, `--exchange`, `--basis`, etc.)
- Display options (`--color`, `--wide`, `--collapse`, etc.)

These options are processed by the `normalize_options()` method in `report_t`.

Sources: [src/report.h:383-370](), [src/report.cc:54-144]()

## Integration with Other Systems

The Reporting System integrates with other parts of Ledger:

```mermaid
flowchart TD
    CLI["Command Line Interface"] --> |"Creates"| Report["report_t"]
    
    Report --> |"Uses"| Session["session_t"]
    Report --> |"Processes"| Journal["journal_t"]
    Report --> |"Leverages"| Expression["Expression System"]
    
    Expression --> |"Powers"| Filters["Filters"]
    Filters --> |"Transforms"| Postings["post_t Objects"]
    
    Postings --> |"Formatted by"| Output["Output Handlers"]
    Output --> |"Produces"| FinalResult["Report Result"]
```

The Reporting System depends on:
- The Session System for journal access
- The Core Data Model for data representation
- The Expression System for filtering and calculations

Sources: [src/report.h:106-118](), [src/report.cc:54-71]()

## Conclusion

The Reporting System in Ledger is a flexible and powerful pipeline for transforming raw journal data into useful financial reports. It provides extensive customization through filters, formats, and expressions, allowing users to create exactly the reports they need for their financial analysis.

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chain.cc](src/chain.cc)
- [src/exprbase.h](src/exprbase.h)
- [src/filters.cc](src/filters.cc)
- [src/filters.h](src/filters.h)
- [src/flags.h](src/flags.h)
- [src/format.cc](src/format.cc)
- [src/format.h](src/format.h)
- [src/option.cc](src/option.cc)
- [src/option.h](src/option.h)
- [src/output.cc](src/output.cc)
- [src/output.h](src/output.h)
- [src/pstream.h](src/pstream.h)
- [src/report.cc](src/report.cc)
- [src/report.h](src/report.h)
- [src/times.cc](src/times.cc)
- [src/times.h](src/times.h)
- [src/wcwidth.c.patch](src/wcwidth.c.patch)
- [src/wcwidth.cc](src/wcwidth.cc)

</details>



This document describes the report generation system in Ledger, which transforms transaction data from the journal into various formatted outputs like balance statements, register reports, and budget tracking. For information about transaction management tools, see [Transaction Management Tools](#4.4).

## Overview of the Report Generation Process

Report generation in Ledger follows a structured pipeline that processes financial data through a series of handlers before producing formatted output. The entire process is coordinated by the `report_t` class, which manages configuration options and orchestrates the flow of data.

```mermaid
flowchart TD
    CMD["Command Line Arguments"] --> REPORT["report_t Object"]
    JOURNAL["Journal Data"] --> ITER["Post/Account Iterators"]
    
    REPORT --> OPTIONS["normalize_options()"]
    OPTIONS --> REPORT_TYPE["Select Report Type"]
    
    REPORT_TYPE --> POSTS["posts_report()"]
    REPORT_TYPE --> ACCOUNTS["accounts_report()"] 
    REPORT_TYPE --> COMMODITIES["commodities_report()"]
    REPORT_TYPE --> GENERATE["generate_report()"]
    REPORT_TYPE --> XACT["xact_report()"]
    
    POSTS --> CHAIN["Handler Chain Setup"]
    ACCOUNTS --> CHAIN
    COMMODITIES --> CHAIN
    GENERATE --> CHAIN
    XACT --> CHAIN
    
    CHAIN --> PRE["Pre-Processing Handlers"]
    PRE --> MAIN["Main Processing Handlers"]
    MAIN --> POST["Post-Processing Handlers"]
    
    ITER --> PRE
    
    POST --> FORMAT["Apply Formatting"]
    FORMAT --> OUTPUT["Output Stream"]
```

Sources: [src/report.cc:364-383](), [src/report.cc:459-483](), [src/report.cc:485-505](), [src/chain.cc:43-106](), [src/chain.cc:108-348]()

## Report Types and Methods

Ledger supports several report types, each implemented by a specific method in the `report_t` class:

| Report Method | Purpose | Key Implementation |
|---------------|---------|-------------------|
| `posts_report()` | Reports focused on individual postings | [src/report.cc:346-362]() |
| `accounts_report()` | Aggregated account reports | [src/report.cc:459-483]() |
| `commodities_report()` | Reports on commodities/currencies | [src/report.cc:485-505]() |
| `generate_report()` | Reports using simulated/generated data | [src/report.cc:364-375]() |
| `xact_report()` | Reports for specific transactions | [src/report.cc:377-385]() |

All these methods follow a similar pattern:
1. Create a handler chain based on the report options
2. Initialize an appropriate iterator
3. Pass the data through the handler chain
4. Flush the handler chain to produce the output

Sources: [src/report.cc:346-505]()

## Handler Chain Architecture

The core of report generation is the handler chain - a series of linked processing objects that transform the data incrementally.

```mermaid
flowchart TD
    subgraph "Handler Chain Construction"
        BASE["Base Handler"] --> CHAIN_PRE["chain_pre_post_handlers()"]
        CHAIN_PRE --> CHAIN_POST["chain_post_handlers()"]
        CHAIN_POST --> FINAL["Final Handler Chain"]
    end
    
    subgraph "Common Pre-Processing Handlers"
        PRE1["anonymize_posts"] 
        PRE2["filter_posts (limit)"]
        PRE3["budget_posts/forecast_posts"]
    end
    
    subgraph "Common Processing Handlers"
        PROC1["display_filter_posts"]
        PROC2["filter_posts (display)"]
        PROC3["changed_value_posts"]
        PROC4["calc_posts"]
        PROC5["filter_posts (only)"]
        PROC6["sort_posts/sort_xacts"]
        PROC7["collapse_posts"]
        PROC8["subtotal_posts"]
    end
    
    subgraph "Common Final Output Handlers"
        OUT1["format_posts"]
        OUT2["format_accounts"]
        OUT3["report_accounts"]
        OUT4["report_payees"]
        OUT5["report_tags"]
        OUT6["report_commodities"]
    end
    
    FINAL --> DATA["Data Flow"]
    DATA --> PRE1
    PRE1 --> PRE2
    PRE2 --> PRE3
    PRE3 --> PROC1
    PROC1 --> PROC2
    PROC2 --> PROC3
    PROC3 --> PROC4
    PROC4 --> PROC5
    PROC5 --> PROC6
    PROC6 --> PROC7
    PROC7 --> PROC8
    PROC8 --> OUT1
    
    OUT1 ----> OUTPUT["Output Stream"]
    OUT2 ----> OUTPUT
    OUT3 ----> OUTPUT
    OUT4 ----> OUTPUT
    OUT5 ----> OUTPUT
    OUT6 ----> OUTPUT
```

Sources: [src/chain.cc:43-106](), [src/chain.cc:108-348](), [src/filters.h:59-845]()

Each handler in the chain receives posts or accounts, processes them according to its specific purpose, and passes them to the next handler. The key functions that construct the handler chain are:

- `chain_pre_post_handlers()`: Sets up pre-processing handlers (anonymization, filtering, budgeting)
- `chain_post_handlers()`: Sets up main processing handlers (calculation, filtering, sorting)

Sources: [src/chain.cc:43-106](), [src/chain.cc:108-348]()

## Post Processing Handlers

Post handlers are the workhorses of the report generation system. Here's an overview of the key handler classes:

| Handler Class | Purpose |
|--------------|---------|
| `post_splitter` | Splits posts into groups based on a specified expression |
| `filter_posts` | Filters posts based on a predicate expression |
| `calc_posts` | Calculates values for posts (running totals, etc.) |
| `sort_posts` | Sorts posts based on an expression |
| `collapse_posts` | Combines multiple posts into a single summarized post |
| `subtotal_posts` | Creates subtotals based on post data |
| `display_filter_posts` | Handles display formatting and adjustments |
| `changed_value_posts` | Handles revaluation of commodities |
| `interval_posts` | Groups posts by time periods |
| `format_posts` | Formats post data according to format strings |

Sources: [src/filters.h:59-845](), [src/output.h:56-93]()

## Data Processing Flow

The following diagram illustrates how data flows through the report generation process:

```mermaid
sequenceDiagram
    participant Journal as "Journal (journal_t)"
    participant Report as "Report (report_t)"
    participant Iterator as "Data Iterator"
    participant Chain as "Handler Chain"
    participant Output as "Output Stream"
    
    Report->>Report: normalize_options()
    Report->>Chain: Build handler chain
    Journal->>Iterator: Create iterator
    
    loop For each post/account
        Iterator->>Chain: pass_down_posts()
        activate Chain
        
        Chain->>Chain: Apply filters
        Chain->>Chain: Calculate values
        Chain->>Chain: Sort/Group
        Chain->>Chain: Format output
        
        Chain->>Output: Write formatted data
        deactivate Chain
    end
    
    Chain->>Chain: flush()
    Chain->>Output: Write final output
```

Sources: [src/report.cc:346-362](), [src/filters.cc:127-131](), [src/output.cc:76-126]()

## Report Options System

Report generation is highly configurable through a comprehensive system of options. These options are defined as member variables in the `report_t` class and are processed by the `normalize_options()` method.

```mermaid
classDiagram
    class report_t {
        +session_t& session
        +output_stream_t output_stream
        +datetime_t terminus
        +uint_least8_t budget_flags
        +option_t~report_t~ format_
        +option_t~report_t~ amount_
        +option_t~report_t~ total_
        +option_t~report_t~ display_amount_
        +option_t~report_t~ display_total_
        +option_t~report_t~ date_format_
        +option_t~report_t~ sort_
        +option_t~report_t~ limit_
        +option_t~report_t~ only_
        +option_t~report_t~ display_
        +option_t~report_t~ group_by_
        +...many more options
        +normalize_options(string verb)
        +posts_report(post_handler_ptr)
        +accounts_report(acct_handler_ptr)
        +commodities_report(post_handler_ptr)
        +generate_report(post_handler_ptr)
        +xact_report(post_handler_ptr, xact_t&)
    }
    
    class option_t~T~ {
        +T* parent
        +string value
        +bool wants_arg
        +bool handled
        +on(string whence)
        +on(string whence, string str)
        +off()
    }
    
    report_t o-- "many" option_t~report_t~ : contains
```

Sources: [src/report.h:103-380](), [src/option.h:54-205](), [src/report.cc:54-269]()

Options can be set through command-line arguments, environment variables, or in Ledger configuration files. The `normalize_options()` method processes these options and sets up the report accordingly.

## Formatting System

Ledger's formatting system converts raw financial data into readable output through the `format_t` class:

```mermaid
classDiagram
    class format_t {
        -element_t* elements
        +parse_format(string fmt)
        +operator()(scope_t& scope)
        +truncate(string, size_t, size_t)
    }
    
    class element_t {
        +enum kind_t {STRING, EXPR}
        +kind_t type
        +size_t min_width
        +size_t max_width
        +variant<string, expr_t> data
        +element_t* next
    }
    
    class format_posts {
        -report_t& report
        -format_t first_line_format
        -format_t next_lines_format
        -format_t between_format
        -format_t prepend_format
        +flush()
        +operator()(post_t& post)
    }
    
    class format_accounts {
        -report_t& report
        -format_t account_line_format
        -format_t total_line_format
        -format_t separator_format
        -format_t prepend_format
        +flush()
        +operator()(account_t& account)
    }
    
    format_t *-- element_t
    format_posts o-- format_t
    format_accounts o-- format_t
```

Sources: [src/format.h:55-289](), [src/output.h:56-138](), [src/format.cc:126-233]()

The formatting system parses format strings with special syntax:
- `%<flags><width>.<precision><type>` for simple formatting directives
- `%(expression)` for complex value expressions
- `%/` for line separators in multi-line formats

Common format handlers include:
- `format_posts`: For formatting transaction postings
- `format_accounts`: For formatting account hierarchies and totals

Sources: [src/output.cc:44-126](), [src/output.cc:128-274]()

## Common Report Types and Their Data Flow

Here's how data flows in some common Ledger reports:

### Balance Report

```mermaid
flowchart LR
    CMD["ledger balance"] --> REPORT["report_t"]
    REPORT --> ACCOUNTS["accounts_report()"]
    ACCOUNTS --> CHAIN["Handler Chain"]
    CHAIN --> ITER["journal_posts_iterator"]
    ITER --> FILTERS["Filters (date, account)"]
    FILTERS --> CALC["calc_posts (calculate totals)"]
    CALC --> DISPLAY["format_accounts"]
    DISPLAY --> FORMAT["Balance Format"]
    FORMAT --> OUTPUT["Output (Account Hierarchy with Totals)"]
```

Sources: [src/report.cc:459-483](), [src/output.cc:128-274]()

### Register Report

```mermaid
flowchart LR
    CMD["ledger register"] --> REPORT["report_t"]
    REPORT --> POSTS["posts_report()"]
    POSTS --> CHAIN["Handler Chain"]
    CHAIN --> ITER["journal_posts_iterator"]
    ITER --> FILTERS["Filters (date, account)"]
    FILTERS --> CALC["calc_posts (calculate totals)"]
    CALC --> DISPLAY["format_posts"]
    DISPLAY --> FORMAT["Register Format"]
    FORMAT --> OUTPUT["Output (Chronological Transaction List)"]
```

Sources: [src/report.cc:346-362](), [src/output.cc:44-126]()

## Report Function Reference

The `report_t` class provides many utility functions for report generation:

| Function | Purpose |
|----------|---------|
| `fn_amount_expr()` | Calculates amount expressions |
| `fn_total_expr()` | Calculates total expressions |
| `fn_display_amount()` | Calculates display amount expressions |
| `fn_display_total()` | Calculates display total expressions |
| `fn_market()` | Handles market value conversions |
| `fn_percent()` | Calculates percentages |
| `fn_format_date()` | Formats dates |
| `fn_justified()` | Handles text justification |
| `fn_scrub()` | Removes annotations |
| `fn_strip()` | Strips annotations from values |

Sources: [src/report.cc:507-996](), [src/report.h:157-206]()

## Summary

The report generation system in Ledger is a sophisticated pipeline that processes financial data through a chain of handlers. This architecture provides great flexibility and power, allowing Ledger to generate a wide variety of reports from the same underlying transaction data.

The key components of the system are:
1. The `report_t` class that coordinates the report generation process
2. The handler chain that processes and transforms data
3. The formatting system that produces readable output
4. The options system that allows customization of reports

Understanding this architecture is essential for customizing reports or extending Ledger's reporting capabilities.

---

# Page: Filtering and Processing

# Filtering and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chain.cc](src/chain.cc)
- [src/filters.cc](src/filters.cc)
- [src/filters.h](src/filters.h)
- [src/output.cc](src/output.cc)
- [src/output.h](src/output.h)
- [src/predicate.h](src/predicate.h)
- [src/query.cc](src/query.cc)
- [src/query.h](src/query.h)
- [src/report.cc](src/report.cc)
- [src/report.h](src/report.h)
- [src/times.cc](src/times.cc)
- [src/times.h](src/times.h)
- [test/regress/1182_3.test](test/regress/1182_3.test)

</details>



## Overview

The filtering and processing system in Ledger is a sophisticated pipeline that transforms raw transaction data into meaningful reports. This page documents how Ledger selects, filters, transforms, and processes posting data as it moves through the reporting pipeline. For information about the final formatting and output of reports, see [Formatting and Output](#4.3).

The filtering and processing system is central to Ledger's reporting capabilities, enabling users to:
- Filter transactions based on various criteria
- Group and organize data in meaningful ways 
- Transform financial data through calculations
- Process data through a configurable chain of operations

Sources: [src/filters.h:42-53](), [src/report.h:102-156]()

## Architecture Overview

```mermaid
flowchart TD
    CLI["Command Line Interface"] --> Report["report_t"]
    Input["Journal Data"] --> PreFilters["Pre-Processing Filters"]
    PreFilters --> CoreFilters["Core Processing Filters"]
    CoreFilters --> PostFilters["Post-Processing Filters"]
    PostFilters --> Output["Formatted Output"]
    
    Report -- "configures" --> PreFilters
    Report -- "configures" --> CoreFilters
    Report -- "configures" --> PostFilters
    
    subgraph "Filter Chain"
        PreFilters
        CoreFilters
        PostFilters
    end
```

The filtering and processing system uses a chain of handler objects that sequentially process posting data. Each filter in the chain performs a specific operation before passing the data to the next filter. This architecture allows for composable and flexible report generation.

Sources: [src/chain.cc:42-107](), [src/chain.cc:108-288](), [src/filters.h:54-103]()

## Key Components

### 1. Handler Classes

```mermaid
classDiagram
    class "item_handler~T~" {
        <<template>>
        +handler: shared_ptr~item_handler~
        +clear()
        +flush()
        +operator()(T&)
    }
    
    class "post_handler_ptr" {
        <<typedef>>
        shared_ptr~item_handler~post_t~~
    }
    
    class "post_splitter" {
        +value_to_posts_map posts_map
        +group_by_expr: expr_t&
        +print_title()
        +flush()
        +operator()(post_t&)
    }
    
    class "filter_posts" {
        +pred: predicate_t
        +context: scope_t&
        +operator()(post_t&)
    }
    
    class "calc_posts" {
        +last_post: post_t*
        +amount_expr: expr_t&
        +calc_running_total: bool
        +operator()(post_t&)
    }
    
    "item_handler~T~" <|-- "post_splitter"
    "item_handler~T~" <|-- "filter_posts"
    "item_handler~T~" <|-- "calc_posts"
```

The foundation of the filtering system is the template class `item_handler<T>`, which provides a common interface for all filters in the chain. Each filter can process an item of type `T` (typically `post_t`) and pass it to the next handler in the chain.

Sources: [src/filters.h:59-103](), [src/filters.h:110-153](), [src/filters.h:325-355]()

### 2. Filter Chain Construction

The filter chain is constructed in two main phases:

1. **Pre-processing filters** - applied before core filtering
2. **Post-processing filters** - applied after core calculations

The `chain_pre_post_handlers` and `chain_post_handlers` functions assemble these chains based on report options.

```mermaid
flowchart LR
    Handler["Base Handler"] --> Anonymize["anonymize_posts"]
    Anonymize --> Primary["filter_posts (primary)"]
    Primary --> Budget["budget_posts/forecast_posts"]
    Budget --> Secondary["filter_posts (secondary)"]
    
    subgraph "chain_pre_post_handlers"
        Anonymize
        Primary
        Budget
        Secondary
    end
    
    Secondary --> Changed["changed_value_posts"]
    Changed --> Calculation["calc_posts"]
    Calculation --> Only["filter_posts (only)"]
    Only --> Sort["sort_posts/sort_xacts"]
    Sort --> Collapse["collapse_posts"]
    Collapse --> Subtotal["subtotal_posts"]
    
    subgraph "chain_post_handlers"
        Changed
        Calculation
        Only
        Sort
        Collapse
        Subtotal
    end
```

Sources: [src/chain.cc:42-107](), [src/chain.cc:108-288]()

## Filter Types

Ledger offers a variety of filter types for different processing needs:

### Selection Filters

- **filter_posts**: Selects posts matching a predicate expression
- **truncate_xacts**: Limits the number of transactions processed
- **related_posts**: Processes posts related to the selected posts

Sources: [src/filters.h:325-355](), [src/filters.cc:327-355](), [src/filters.h:198-233]()

### Transformation Filters

- **calc_posts**: Computes values for posts and maintains running totals
- **changed_value_posts**: Handles revaluation of commodity prices
- **anonymize_posts**: Anonymizes data for privacy

Sources: [src/filters.h:398-427](), [src/filters.cc:293-318](), [src/filters.h:356-396]()

### Organizational Filters

- **sort_posts**/**sort_xacts**: Sorts posts or transactions based on criteria
- **post_splitter**: Splits posts by a grouping expression
- **collapse_posts**: Combines multiple postings into subtotals
- **interval_posts**: Groups posts by time periods

Sources: [src/filters.h:234-323](), [src/filters.h:427-545](), [src/filters.cc:459-471]()

### Display Filters

- **display_filter_posts**: Controls how posts are displayed
- **subtotal_posts**: Generates subtotals for display

Sources: [src/filters.h:536-583](), [src/filters.cc:514-593]()

## Predicate System

The predicate system forms the foundation of Ledger's query capabilities, allowing users to filter postings based on complex criteria.

```mermaid
flowchart TD
    Query["query_t (Command-line query)"] --> Parser["query_t::parser_t"]
    Parser --> Predicate["predicate_t"]
    Predicate --> Expr["expr_t"]
    Expr --> Eval["Expression Evaluation"]
    
    Eval --> |"true/false"| Filter["filter_posts"]
    
    subgraph "Post Filtering"
        Filter
    end
    
    subgraph "Query Parsing"
        Query
        Parser
        Predicate
        Expr
    end
```

### Query Processing

1. User input is parsed through `query_t` to extract query components
2. These components are converted into `predicate_t` expressions
3. When applied to a post, the predicate evaluates to true or false
4. The `filter_posts` handler passes through only posts where the predicate is true

Sources: [src/query.h:48-336](), [src/predicate.h:50-92](), [src/report.cc:294-324]()

## Filter Chain Configuration

The filtering chain is configured through the `report_t` class, which interprets command-line options and report specifications to construct the appropriate chain.

### Common Filter Combinations

Here are typical filter combinations for common report types:

| Report Type | Pre-Filters | Post-Filters |
|-------------|-------------|--------------|
| Balance Report | date filters, account filters | calc_posts, subtotal_posts |
| Register Report | date filters, payee filters | calc_posts, sort_posts |
| Budget Report | budget_posts, date filters | calc_posts, interval_posts |
| Clearing Report | date filters, cleared status filters | calc_posts, changed_value_posts |

Sources: [src/report.cc:346-385](), [src/report.cc:459-483]()

## Post Processing Flow

```mermaid
flowchart TD
    Input["Journal Posts"] --> PF["Pre-Filters"]
    PF --> |"Matched Posts"| CP["calc_posts"]
    CP --> |"With Running Totals"| FP["filter_posts (only)"]
    FP --> |"Final Posts"| sort["sort_posts"]
    sort --> |"Ordered Posts"| Output["Output Format"]
    
    Options["Report Options"] -- "configure" --> PF
    Options -- "configure" --> CP
    Options -- "configure" --> FP
    Options -- "configure" --> sort
```

The post processing flow works as follows:

1. **Pre-filters** select which posts will be considered
2. **calc_posts** computes values and running totals
3. **Additional filters** may filter based on calculated values
4. **Organizational filters** sort and group the results
5. **Output formatting** renders the final output

Sources: [src/report.cc:346-385](), [src/chain.cc:108-177]()

## Expression Evaluation

At the heart of the filtering system is the expression evaluation engine, which computes values for posts based on user-defined expressions.

### Key Expression Types

- **amount_expr**: Computes the displayed amount for a post
- **total_expr**: Calculates running totals
- **display_amount_expr**: Formats the displayed amount
- **display_total_expr**: Formats the running total
- **limit_**: Filters posts based on a predicate
- **only_**: Further filters posts after calculation
- **display_**: Controls which accounts are displayed

Sources: [src/report.h:402-408](), [src/report.h:429-649](), [src/report.cc:293-324]()

## Time-Based Filtering

Ledger provides powerful date-based filtering capabilities through its date interval system:

### Date Processing

1. Date specifications are parsed from command-line options
2. These are converted to date intervals and predicates
3. The predicates filter posts based on their dates

Sources: [src/times.cc:260-286](), [src/report.cc:272-292]()

## Customization Options

The filtering system offers numerous customization options through report options:

- `--limit/-l`: Primary filtering expression
- `--only`: Secondary filtering after calculation
- `--display`: Controls which accounts are displayed
- `--sort`: Sorts the output
- `--pivot`: Transforms the reporting structure
- `--collapse`: Combines related postings
- `--period`: Groups by time period
- `--group-by`: Groups by a custom expression

Sources: [src/report.h:744-749](), [src/report.h:802-807](), [src/report.h:715-720]()

## Performance Considerations

The filtering pipeline is designed to minimize unnecessary computation:

1. Early filters reduce the number of posts that later stages need to process
2. Calculation is performed only when needed
3. Display formatting occurs only for posts that will be shown

When dealing with large journals, choosing efficient filter combinations becomes important for optimal performance.

Sources: [src/filters.cc:293-318](), [src/chain.cc:108-177]()

## Advanced Use Cases

### Commodity Revaluation

The `changed_value_posts` filter handles revaluation of commodities at different points in time, enabling market value reporting:

```
--market   # Enables market value calculations
--revalued # Shows posts reflecting value changes
--gain     # Shows realized and unrealized gains
```

Sources: [src/filters.h:584-646](), [src/filters.cc:595-707]()

### Budget Reporting

The `budget_posts` filter generates virtual postings that represent budgeted amounts, which can then be compared with actual spending:

```
--budget       # Enables budget reporting
--add-budget   # Shows both budgeted and non-budgeted accounts
--unbudgeted   # Shows only non-budgeted accounts
```

Sources: [src/chain.cc:62-84]()

### Time-Series Reports

The `interval_posts` filter enables time-series reporting by grouping posts into time periods:

```
--monthly      # Groups by month
--yearly       # Groups by year
--period=SPEC  # Custom period specification
```

Sources: [src/filters.h:726-885](), [src/chain.cc:228-233]()

## Conclusion

Ledger's filtering and processing system provides a flexible pipeline for transforming raw financial data into meaningful reports. By understanding how these filters work and how they can be chained together, users can create highly customized reports to meet their specific needs.

For information about how filtered and processed data is formatted for output, see [Formatting and Output](#4.3).

---

# Page: Formatting and Output

# Formatting and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chain.cc](src/chain.cc)
- [src/exprbase.h](src/exprbase.h)
- [src/filters.cc](src/filters.cc)
- [src/filters.h](src/filters.h)
- [src/flags.h](src/flags.h)
- [src/format.cc](src/format.cc)
- [src/format.h](src/format.h)
- [src/option.cc](src/option.cc)
- [src/option.h](src/option.h)
- [src/output.cc](src/output.cc)
- [src/output.h](src/output.h)
- [src/pstream.h](src/pstream.h)
- [src/report.cc](src/report.cc)
- [src/report.h](src/report.h)
- [src/times.cc](src/times.cc)
- [src/times.h](src/times.h)
- [src/wcwidth.c.patch](src/wcwidth.c.patch)
- [src/wcwidth.cc](src/wcwidth.cc)

</details>



The Formatting and Output system in Ledger is responsible for transforming internal data structures into human-readable text representations. This module handles the final stage of report generation, where data is formatted according to user-specified templates and written to output streams. For information about how data is filtered and processed before formatting, see [Filtering and Processing](#4.2).

## Overview

The formatting and output system provides:

1. A flexible format string syntax for customizing output appearance
2. Specialized formatters for different types of financial data
3. Handlers for various output formats (plain text, CSV, etc.)
4. Date, time, and numeric value formatting
5. Support for colorized and styled terminal output

```mermaid
flowchart TD
    ReportData["report_t data"] --> FormatString["Format string parsing"]
    FormatString --> ElementList["Element list creation"]
    ElementList --> FormatApplication["Format application to data"]
    FormatApplication --> OutputGeneration["Output generation"]
    OutputGeneration --> OutputStream["Output stream"]

    subgraph "Core Components"
      FormatString
      ElementList
      FormatApplication
    end
```

Sources: [src/format.h:55-193](), [src/format.cc:43-193]()

## Format String Syntax

Ledger uses a powerful format string syntax that combines literals, field references, and expressions:

| Format Element | Description |
|----------------|-------------|
| `%d` | Date (or aux_date if available) |
| `%P` | Transaction payee |
| `%a`, `%A` | Account name |
| `%t` | Formatted amount |
| `%T` | Running total |
| `%X` | Cleared status indicator |
| `%N` | Note text |
| `%(expr)` | Evaluated expression |
| `%{amount-expr}` | Amount expression with commodity formatting |
| `%/` | Format section separator |
| `%$n` | Reference to a previous field |

Format strings can include width specifications, alignment controls, and conditional formatting:

```
%[-][width][.precision]specifier
```

For multi-line formats, the `%/` separator splits the format into sections:
- First section: format for first line
- Second section: format for subsequent lines
- Third section (if present): format for between entries

Sources: [src/format.h:94-217](), [src/format.cc:72-340]()

## Format Parsing System

The format string parser converts user-specified format strings into a linked list of elements that can be efficiently applied to data items:

```mermaid
classDiagram
    class format_t {
        -element_t* elements
        +parse_elements()
        +operator()(scope_t&)
        +operator()(value_t&)
        +truncate()
    }
    
    class element_t {
        +type: STRING|EXPR
        +min_width: size_t
        +max_width: size_t
        +data: variant~string,expr_t~
        +next: element_t*
        +flags: uint8_t
    }
    
    format_t *-- element_t : contains
```

The parsing process:
1. Format string is tokenized and parsed
2. Special characters are interpreted (%, \, etc.)
3. Width and alignment specifications are extracted
4. Field references are mapped to expressions
5. A linked list of elements is created

During application, each element is processed in order, evaluating expressions and formatting values according to specifications.

Sources: [src/format.cc:126-340](), [src/format.h:59-217]()

## Output Handlers

The output system uses a series of specialized handlers for different types of financial data:

```mermaid
classDiagram
    class item_handler~T~ {
        +handler: item_handler_ptr
        +operator()(T&)
        +flush()
        +clear()
    }
    
    class format_posts {
        -report_t& report
        -format_t first_line_format
        -format_t next_lines_format
        -format_t between_format
        -format_t prepend_format
        +operator()(post_t&)
        +flush()
    }
    
    class format_accounts {
        -report_t& report
        -format_t account_line_format
        -format_t total_line_format
        -format_t separator_format
        -format_t prepend_format
        +operator()(account_t&)
        +flush()
    }
    
    class report_accounts {
        -accounts_report_map accounts
        +operator()(post_t&)
        +flush()
    }
    
    class report_payees {
        -map<string,size_t> payees
        +operator()(post_t&)
        +flush()
    }
    
    class report_tags {
        -map<string,size_t> tags
        +operator()(post_t&)
        +flush()
    }
    
    class report_commodities {
        -commodities_report_map commodities
        +operator()(post_t&)
        +flush()
    }

    item_handler~T~ <|-- format_posts : extends
    item_handler~T~ <|-- format_accounts : extends
    item_handler~T~ <|-- report_accounts : extends
    item_handler~T~ <|-- report_payees : extends
    item_handler~T~ <|-- report_tags : extends
    item_handler~T~ <|-- report_commodities : extends
```

Each handler type is responsible for:
1. Collecting data from posts or accounts
2. Formatting the data according to specified formats
3. Writing the formatted output to the output stream

Sources: [src/output.h:56-391](), [src/output.cc:44-416]()

## Format Handlers in Detail

### Format Posts Handler

The `format_posts` handler formats transaction postings and has several components:

- `first_line_format`: Format for the first line of a transaction
- `next_lines_format`: Format for subsequent lines of a transaction
- `between_format`: Format for space between transactions
- `prepend_format`: Optional format for content to prepend to each line

The handler tracks the last transaction and post processed to determine which format to apply to each new post.

Sources: [src/output.h:56-93](), [src/output.cc:44-126]()

### Format Accounts Handler

The `format_accounts` handler formats account hierarchies with:

- `account_line_format`: Format for normal account lines
- `total_line_format`: Format for the final total line
- `separator_format`: Format for the separator before the total
- `prepend_format`: Optional format for content to prepend to each line

It includes logic to handle account hierarchies with proper indentation and total calculation.

Sources: [src/output.h:96-138](), [src/output.cc:128-281]()

## Handler Chain Integration

The formatting system integrates with Ledger's handler chain architecture, allowing multiple handlers to process data before final formatting:

```mermaid
flowchart LR
    Data["Journal Data"] --> FilterHandlers["Filter Handlers"]
    FilterHandlers --> TransformHandlers["Transform Handlers"]
    TransformHandlers --> CalculateHandlers["Calculate Handlers"]
    CalculateHandlers --> FormatHandlers["Format Handlers"]
    FormatHandlers --> OutputStream["Output Stream"]
    
    subgraph "Handler Chain"
        FilterHandlers
        TransformHandlers
        CalculateHandlers
        FormatHandlers
    end
```

Format handlers are typically the last in the chain, receiving already filtered and processed data for final formatting and output.

Sources: [src/chain.cc:42-285](), [src/report.cc:346-385]()

## Date and Time Formatting

Ledger includes specialized date and time formatting capabilities:

- `format_date()`: Formats dates in various styles
- `format_datetime()`: Formats date and time values
- Format types: `FMT_WRITTEN`, `FMT_PRINTED`, `FMT_CUSTOM`

You can configure date format through the `--date-format` option and datetime format through the `--datetime-format` option.

Sources: [src/times.h:102-111](), [src/times.cc:187-236]()

## Value Formatting Functions

The report system provides numerous formatting functions accessible in format expressions:

| Function | Purpose |
|----------|---------|
| `justify()` | Align text with specified width |
| `scrub()` | Clean up values for display |
| `rounded()` | Display rounded values |
| `format_date()` | Format dates |
| `ansify_if()` | Conditional terminal styling |
| `percent()` | Calculate and format percentages |
| `quoted()` | Quote strings |
| `truncated()` | Truncate long strings |

These functions can be used in format expressions to precisely control how values are displayed.

Sources: [src/report.cc:725-797](), [src/report.h:169-184]()

## Output Stream Management

The `output_stream_t` class manages where output is directed, with support for:

- Terminal output (with optional color)
- Pager support (like `less` or user-specified pager)
- File output 
- Output redirection

Options like `--color`, `--pager`, `--no-pager`, and `--output FILE` control the output stream behavior.

Sources: [src/report.cc:58-80](), [src/report.h:108-139]()

## Format Options in Reports

Ledger provides numerous format-related options to customize reports:

```mermaid
flowchart TD
    FormatOpts["Format Options"] --> BasicFmt["Basic Format Options"]
    FormatOpts --> SpecializedFmt["Specialized Format Options"]
    FormatOpts --> StyleOpts["Style Options"]
    
    BasicFmt --> FormatOpt["--format"]
    BasicFmt --> WidthOpts["Width Options"]
    
    SpecializedFmt --> BalanceFmt["--balance-format"]
    SpecializedFmt --> RegisterFmt["--register-format"]
    SpecializedFmt --> BudgetFmt["--budget-format"]
    SpecializedFmt --> CSVFmt["--csv-format"]
    
    StyleOpts --> ColorOpt["--color"]
    StyleOpts --> ColsOpt["--columns"]
    
    WidthOpts --> DateWidth["--date-width"]
    WidthOpts --> PayeeWidth["--payee-width"]
    WidthOpts --> AccountWidth["--account-width"]
    WidthOpts --> AmountWidth["--amount-width"]
```

These options allow fine-grained control over how reports are displayed, from basic formatting to specialized report layouts.

Sources: [src/report.h:384-893](), [src/report.cc:195-270]()

## Report Format Customization Examples

Common report format customizations:

1. Balance report format:
```
%(justify(scrub(display_total), 20, 20 + int(prepend_width), true, color))  %(depth_spacer)%-(ansify_if(partial_account(options.flat), blue if color))
```

2. Register report format:
```
%(justify(format_date(date), int(date_width))) %(justify(truncated(payee, int(payee_width)), int(payee_width))) %(justify(truncated(display_account, int(account_width)), int(account_width))) %(justify(scrub(display_amount), int(amount_width), 3 + int(date_width) + int(payee_width) + int(account_width) + int(amount_width), true, color))
```

3. CSV format:
```
%(quoted(date)),%(quoted(code)),%(quoted(payee)),%(quoted(display_account)),%(quoted(commodity(scrub(display_amount)))),%(quoted(quantity(scrub(display_amount))))
```

Sources: [src/report.h:420-529]()

## Integration with Expression System

The format system integrates tightly with Ledger's expression system, allowing values and calculations to be incorporated into output:

1. Expression elements (`%(expr)`) evaluate the expression and format the result
2. Amount expressions (`%{amount-expr}`) format the result with commodity information
3. The formatting system can access all report variables and functions
4. Format expressions can call helper functions like `justify()`, `scrub()`, etc.

Sources: [src/format.cc:275-320](), [src/report.cc:660-797]()

## Additional Output Features

### Colorized Output

Ledger supports ANSI color codes for terminal output through:
- The `--color` option to enable color
- The `ansify_if()` function for conditional colorization 
- Color references like `red`, `green`, `blue`, etc.

Sources: [src/report.cc:822-837]()

### Report Titles

The formatting system supports report titles for grouped reports:
- `title()` method on format handlers
- Title formatting via `group_title_format_` option
- Support for section titles in group-by reports

Sources: [src/output.cc:87-101](), [src/output.cc:172-186]()

### Unicode Width Handling

The formatting system correctly handles Unicode character widths for proper alignment with:
- `mk_wcwidth()` and related functions to determine character display width
- Support for multi-byte character sets
- Correct alignment of CJK and other wide characters

Sources: [src/wcwidth.cc:1-72]()

## Conclusion

The Formatting and Output system in Ledger provides a flexible and powerful way to transform internal financial data into readable reports. By combining a rich format string syntax with expression evaluation and specialized handlers, it enables highly customizable output formats to suit different reporting needs.

---

# Page: Transaction Management Tools

# Transaction Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/account.cc](src/account.cc)
- [src/account.h](src/account.h)
- [src/convert.cc](src/convert.cc)
- [src/csv.cc](src/csv.cc)
- [src/csv.h](src/csv.h)
- [src/draft.cc](src/draft.cc)
- [src/item.cc](src/item.cc)
- [src/item.h](src/item.h)
- [src/lookup.h](src/lookup.h)
- [src/post.cc](src/post.cc)
- [src/post.h](src/post.h)
- [src/textual.cc](src/textual.cc)
- [src/xact.cc](src/xact.cc)
- [src/xact.h](src/xact.h)

</details>



This page documents the tools available in Ledger for creating, importing, and managing transactions programmatically. These tools help users create new transactions, import transactions from external formats like CSV, and work with transaction data without manually editing ledger files.

For information about querying and reporting on existing transactions, see the [Reporting System](#4) page. For details on the core data model that represents transactions, see [Core Data Model](#2).

## Transaction Data Structure Overview

Before exploring the transaction management tools, it's helpful to understand how transactions are represented in Ledger's data model:

```mermaid
classDiagram
    class xact_base_t {
        +journal_t* journal
        +posts_list posts
        +add_post(post_t*)
        +remove_post(post_t*)
        +finalize()
        +verify()
    }
    
    class xact_t {
        +optional~string~ code
        +string payee
        +string hash(string nonce, hash_type_t)
    }
    
    class post_t {
        +xact_t* xact
        +account_t* account
        +amount_t amount
        +optional~amount_t~ cost
        +optional~expr_t~ amount_expr
        +optional~amount_t~ assigned_amount
    }
    
    class account_t {
        +string name
        +posts_list posts
        +accounts_map accounts
        +add_post(post_t*)
        +remove_post(post_t*)
    }
    
    xact_base_t <|-- xact_t
    xact_t "1" *-- "many" post_t
    post_t "many" o-- "1" account_t
```

Sources: [src/xact.h:55-89], [src/xact.h:91-132], [src/post.h:52-263], [src/account.h:58-305]

## Transaction Creation with `draft_t`

The `draft_t` class implements the "xact" command, which allows creating transactions programmatically based on templates or command arguments.

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> Draft["draft_t"]
    Draft --> ParseArgs["parse_args() - Parse command args"]
    ParseArgs --> Template["xact_template_t - Transaction template"]
    Template --> Insert["insert() - Create transaction"]
    Insert --> FindMatch["Find matching similar transaction"]
    FindMatch --> CreateXact["Create new xact_t"]
    CreateXact --> Journal["Add to journal_t"]
```

Sources: [src/draft.cc:46-232], [src/draft.cc:234-673]

### Transaction Templates

The transaction creation process begins by creating a template from command arguments. A template (`xact_template_t`) consists of:

- Date (defaults to today if not specified)
- Payee/description with optional pattern matching
- From/to account specifications
- Optional amounts and costs
- Optional metadata (code, note)

```
draft_t::xact_template_t
├── date
├── code (optional)
├── note (optional)
├── payee_mask
└── posts[] (from/to postings)
    ├── account_mask
    ├── amount (optional)
    ├── cost (optional)
    └── from flag (true for "from" account)
```

Sources: [src/draft.cc:46-89]

### Creating Transactions from Templates

The `insert()` method does the heavy lifting of creating a transaction:

1. Search for similar existing transactions (if matching payee pattern)
2. Create a new transaction based on the template
3. Fill in missing details (accounts, amounts) from similar transactions
4. Balance the transaction if needed
5. Add the transaction to the journal

This approach makes it easy to create new instances of recurring transactions, with minimal input required.

Sources: [src/draft.cc:234-305]

## CSV Import System

Ledger provides a robust system for importing transactions from CSV files (commonly exported from banks and financial institutions) using the "convert" command.

```mermaid
flowchart TD
    CSVFile["CSV File"] --> CSVReader["csv_reader"]
    CSVReader --> ReadHeader["read_index() - Parse CSV headers"]
    ReadHeader --> IdentifyFields["Map fields to transaction attributes"]
    IdentifyFields --> ReadXact["read_xact() - Parse CSV rows"]
    ReadXact --> CreateXact["Create xact_t and post_t objects"]
    CreateXact --> AccountMapping["Account mapping and payee matching"]
    AccountMapping --> AddToJournal["journal_t::add_xact()"]
```

Sources: [src/csv.cc:43-280], [src/convert.cc:45-138]

### CSV Field Mapping

The `csv_reader` class analyzes CSV headers to determine which fields map to transaction attributes:

| Header Pattern | Maps To |
|----------------|---------|
| `date` | Transaction date |
| `posted( ?date)?` | Auxiliary/effective date |
| `code` | Transaction code |
| `(payee\|desc(ription)?\|title)` | Payee/description |
| `credit\|amount` | Credit amount |
| `debit` | Debit amount |
| `cost` | Cost basis |
| `total` | Balance assertion/assignment |
| `note` | Transaction note |

Headers not matching these patterns are treated as metadata tags.

Sources: [src/csv.h:71-90], [src/csv.cc:98-118]

### Transaction Creation from CSV

For each CSV row, the `read_xact()` method creates a transaction:

1. Create a new `xact_t` with metadata from the CSV row
2. Create the first `post_t` with the amount from the CSV
3. Create a "balancing post" for the opposing account
4. Apply account mappings based on payee
5. Add balance assertions if total fields are present
6. Add tracking metadata (import date, CSV source, UUID)

The resulting transaction is then added to the journal.

Sources: [src/csv.cc:119-280], [src/convert.cc:84-118]

### Account and Payee Mapping

The CSV import system can automatically determine appropriate accounts using:

1. **Payee Mappings**: Map payee patterns to specific accounts
2. **Auto-matching**: Find similar payees from existing transactions

```mermaid
flowchart TD
    CSV["CSV Transaction"] --> Payee["Extract Payee/Description"]
    Payee --> ExplicitMap["Check payee_alias_mappings"]
    ExplicitMap --> |"Match found"| UseMapAccount["Use mapped account"]
    ExplicitMap --> |"No match"| AutoMatch["lookup_probable_account()"]
    AutoMatch --> |"Match found"| UseMatchAccount["Use account from similar transaction"]
    AutoMatch --> |"No match"| UseUnknown["Use Expenses:Unknown"]
```

Sources: [src/csv.cc:240-246], [src/convert.cc:97-105]

## Transaction Parsing

The core of Ledger's transaction handling is the parser in `textual.cc`, which reads transactions from text files in Ledger's native format.

```mermaid
flowchart TD
    File["Journal Text File"] --> Instance["instance_t parser"]
    Instance --> ReadLine["read_line() - Read next text line"]
    ReadLine --> Directive["read_next_directive() - Identify directive"]
    Directive --> |"Date prefix (transaction)"| XactDirective["xact_directive()"]
    XactDirective --> ParseXact["parse_xact() - Create transaction"]
    ParseXact --> ParsePosts["parse_posts() - Parse postings"]
    ParsePosts --> Finalize["finalize() - Balance transaction"]
    Finalize --> Journal["Add to journal_t"]
```

Sources: [src/textual.cc:242-313], [src/textual.cc:361-463], [src/textual.cc:728-751]

### Transaction Finalization

The `finalize()` method in `xact_base_t` performs critical tasks when completing a transaction:

1. Calculate the total balance of all postings
2. Handle null amounts (auto-balancing)
3. Calculate costs and prices for commodities
4. Verify that the transaction balances
5. Link postings to their accounts

If a transaction doesn't balance, an error is thrown with details about the imbalance.

Sources: [src/xact.cc:158-423]

## Automated Transaction Tools

Beyond basic transaction creation, Ledger supports automated transaction processing tools:

### Automated Transactions (`auto_xact_t`)

Automated transactions are rules that generate additional postings when certain conditions are met:

```mermaid
flowchart TD
    Journal["journal_t"] --> AutoXacts["auto_xacts_list"]
    AutoXacts --> |"For each"| AutoXact["auto_xact_t"]
    AutoXact --> |"For each regular transaction"| CheckPredicate["Check predicate against postings"]
    CheckPredicate --> |"Matches"| ExtendXact["extend_xact() - Add generated postings"]
    ExtendXact --> BalanceXact["verify() - Ensure transaction still balances"]
```

These are particularly useful for automatically categorizing transactions based on patterns in payees or accounts.

Sources: [src/xact.cc:682-888], [src/xact.h:134-197]

### Periodic Transactions (`period_xact_t`)

Periodic transactions are automatically generated for specific time periods:

```mermaid
flowchart TD
    Journal["journal_t"] --> PeriodXacts["period_xacts_list"]
    PeriodXacts --> |"For each"| PeriodXact["period_xact_t"]
    PeriodXact --> ParsePeriod["Parse date_interval_t"]
    ParsePeriod --> GenerateXacts["Generate transactions for periods"]
```

These are used for recurring transactions like rent, subscriptions, or regular transfers.

Sources: [src/xact.h:199-230], [src/textual.cc:682-727]

### Transaction Hashing and Deduplication

Ledger provides a robust transaction hashing mechanism to uniquely identify transactions:

```mermaid
flowchart TD
    Xact["xact_t"] --> Hash["hash() method"]
    Hash --> CollectData["Collect transaction data"]
    CollectData --> |"Date, code, payee, postings"| GenerateHash["Generate SHA512 hash"]
    GenerateHash --> UniqueID["Transaction unique ID"]
    UniqueID --> DeduplicateImports["Detect duplicate imports"]
```

This is especially useful during CSV imports to prevent duplicate transactions when reimporting the same data.

Sources: [src/xact.cc:599-636], [src/convert.cc:81-93]

## Integration with the Journal

All transaction management tools ultimately integrate with the journal (`journal_t`), which serves as the central data store:

```mermaid
flowchart LR
    Draft["draft_t\nTransaction creation"] --> Journal["journal_t"]
    CSVReader["csv_reader\nCSV import"] --> Journal
    TextualParser["textual.cc\nText parsing"] --> Journal
    Journal --> Xacts["xacts_list\nRegular transactions"]
    Journal --> AutoXacts["auto_xacts_list\nAutomated transactions"]
    Journal --> PeriodXacts["period_xacts_list\nPeriodic transactions"]
    Journal --> Calculations["Calculations and Reports"]
```

The journal handles:
1. Finalizing transactions (ensuring they balance)
2. Linking postings to accounts
3. Maintaining transaction collections
4. Supporting the reporting system

Sources: [src/xact.cc:728-751], [src/convert.cc:107-118]

## Command Integration

The transaction management tools are exposed through several Ledger commands:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `xact` | Create a new transaction based on previous similar ones | `draft_t` |
| `convert` | Import transactions from CSV files | `convert_command` / `csv_reader` |
| `import` | Parse embedded data formats (called via `import` directive) | `import_directive` |

These commands provide a powerful set of tools for managing transactions without manually editing ledger files.

Sources: [src/draft.cc:234-673], [src/convert.cc:45-138], [src/textual.cc:200-204]

---

# Page: Python Integration

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/demo.py](python/demo.py)
- [src/main.cc](src/main.cc)
- [src/py_account.cc](src/py_account.cc)
- [src/py_amount.cc](src/py_amount.cc)
- [src/py_balance.cc](src/py_balance.cc)
- [src/py_commodity.cc](src/py_commodity.cc)
- [src/py_item.cc](src/py_item.cc)
- [src/py_journal.cc](src/py_journal.cc)
- [src/py_post.cc](src/py_post.cc)
- [src/py_times.cc](src/py_times.cc)
- [src/py_utils.cc](src/py_utils.cc)
- [src/py_value.cc](src/py_value.cc)
- [src/py_xact.cc](src/py_xact.cc)
- [src/pyinterp.cc](src/pyinterp.cc)
- [src/pyinterp.h](src/pyinterp.h)
- [src/pyutils.h](src/pyutils.h)
- [src/system.hh.in](src/system.hh.in)
- [src/utils.cc](src/utils.cc)
- [src/utils.h](src/utils.h)
- [test/python/ValueTest.py](test/python/ValueTest.py)

</details>



This document explains how to use Ledger's Python bindings to access and manipulate Ledger data programmatically. The Python integration allows you to create custom reports, automate tasks, and extend Ledger's functionality using Python scripting.

## Architecture Overview

Ledger's Python integration is built using Boost.Python, which creates a bridge between C++ and Python. The integration allows Python code to access Ledger's core functionality, including journals, accounts, transactions, and commodities.

```mermaid
flowchart TD
    subgraph "Python Environment"
        PyCode["Python Script"]
        LedgerMod["ledger Module"]
    end
    
    subgraph "Ledger Core"
        PyInterp["python_interpreter_t"]
        Session["session_t"]
        Journal["journal_t"]
        Commodities["commodity_pool_t"]
        Accounts["account_t"]
    end
    
    PyCode --> LedgerMod
    LedgerMod --> PyInterp
    PyInterp --> Session
    Session --> Journal
    Journal --> Accounts
    Journal --> Commodities
```

The Python integration is implemented through a set of wrapper classes that expose Ledger's core objects to Python. The main entry point is the `python_interpreter_t` class, which extends Ledger's `session_t` class.

Sources: [src/pyinterp.h:52-155](), [src/pyinterp.cc:42-88]()

## Enabling Python Support

Python support in Ledger is enabled at build time. If Boost.Python is available during compilation, Ledger will build with Python support. You can check if your Ledger build has Python support by looking for the `python` command in the available commands.

The Python integration is conditionally compiled using the `HAVE_BOOST_PYTHON` macro in the codebase.

Sources: [src/main.cc:51-55](), [src/system.hh.in:63-64](), [src/system.hh.in:195-201]()

## Exported Classes

Ledger exports the following classes to Python:

```mermaid
classDiagram
    class Journal {
        +master: Account
        +find_account()
        +query()
    }
    
    class Account {
        +name: string
        +fullname()
        +amount()
        +total()
    }
    
    class Transaction {
        +payee: string
        +code: string
        +posts: list~Posting~
    }
    
    class Posting {
        +account: Account
        +amount: Amount
        +cost: optional~Amount~
    }
    
    class Amount {
        +commodity: Commodity
        +precision: int
        +quantity_string()
    }
    
    class Commodity {
        +symbol: string
        +add_price()
        +find_price()
    }
    
    class Value {
        +type(): ValueType
        +to_amount()
        +to_balance()
    }
    
    Journal --> Account: has
    Transaction --> Posting: has
    Posting --> Account: references
    Posting --> Amount: has
    Amount --> Commodity: references
```

Each of these classes exposes methods and properties that correspond to their C++ counterparts, allowing Python code to interact with Ledger's data model.

Sources: [src/pyinterp.cc:64-83](), [src/py_journal.cc:234-336](), [src/py_account.cc:126-249]()

## Basic Usage

To use Ledger from Python, you first need to import the `ledger` module:

```python
import ledger
```

Here's an example of basic usage:

```python
# Create a commodity
usd = ledger.commodities.find_or_create('$')

# Create an amount
amount = ledger.Amount('$100.00')

# Create a transaction
journal = ledger.Journal()
account = journal.find_account('Assets:Cash', True)

# Query the journal
results = journal.query('from 2023/01/01 to 2023/12/31')
```

Sources: [python/demo.py:10-431]()

## Key Components

### Python Interpreter

The `python_interpreter_t` class serves as the main bridge between Python and Ledger. It extends `session_t` and provides methods for evaluating Python code and managing Python modules.

Key methods include:
- `initialize()`: Initializes the Python interpreter
- `eval()`: Evaluates Python code
- `import_option()`: Imports a Python module

Sources: [src/pyinterp.h:78-152](), [src/pyinterp.cc:142-334]()

### Value Conversions

Ledger includes a comprehensive set of conversion functions to translate between C++ and Python types. These conversions handle:

- Numeric types (boolean, integer)
- String types
- Date and time types
- Custom Ledger types (Amount, Balance, Commodity)

Sources: [src/pyutils.h:47-152](), [src/py_utils.cc:43-210]()

### Python Command

Ledger includes a `python` command that allows you to execute Python code from the command line. This command is implemented in the `python_command` method of `python_interpreter_t`.

```
ledger python script.py
```

Sources: [src/pyinterp.cc:336-379]()

## Accessing Ledger Data

### Working with Journals

The `Journal` class provides access to Ledger's transaction database. Key methods include:

- `find_account(name, auto_create=False)`: Finds or creates an account
- `query(query_string)`: Executes a query against the journal
- `xacts()`: Returns all transactions in the journal

Sources: [src/py_journal.cc:127-223](), [src/py_journal.cc:234-336]()

### Working with Accounts

The `Account` class represents an account in Ledger. Key methods include:

- `fullname()`: Returns the full account name
- `amount()`: Returns the account's amount
- `total()`: Returns the account's total amount (including subaccounts)

Sources: [src/py_account.cc:48-102](), [src/py_account.cc:126-249]()

### Working with Amounts and Values

The `Amount` and `Value` classes represent monetary values in Ledger. `Amount` represents a specific quantity of a commodity, while `Value` can represent various types including amounts, balances, and commodities.

Key methods for `Amount`:
- `commodity`: The amount's commodity
- `precision`: The amount's display precision
- `to_string()`: Converts the amount to a string

Key methods for `Value`:
- `type()`: Returns the value's type
- `to_amount()`, `to_balance()`: Converts to other types
- `simplified()`: Simplifies the value

Sources: [src/py_amount.cc:47-97](), [src/py_amount.cc:108-310](), [src/py_value.cc:47-122](), [src/py_value.cc:127-417]()

## Examples

### Creating a Custom Report

Here's an example of creating a custom report using Python:

```python
import ledger

# Open a journal file
journal = ledger.Journal()
session = ledger.Session()
session.read_journal("/path/to/journal.ledger")

# Query for transactions
posts = journal.query("expenses")

# Generate a custom report
total = ledger.Amount("0")
for post in posts:
    total += post.amount

print(f"Total expenses: {total}")
```

### Adding Custom Commodity Prices

```python
import ledger
from datetime import datetime

# Get the commodity pool
commodities = ledger.commodities

# Find or create commodities
usd = commodities.find_or_create("$")
eur = commodities.find_or_create("€")

# Add a price
commodities.exchange(eur, ledger.Amount("$1.10"), datetime.now())

# Use the price
amount_eur = ledger.Amount("€100")
amount_usd = amount_eur.value(usd)
print(f"{amount_eur} = {amount_usd}")
```

## Internal Implementation

The Python integration uses several key mechanisms internally:

### Boost.Python Exports

Each Ledger class is exported to Python using Boost.Python's `class_` template. For example, the `Amount` class is exported like this:

```cpp
class_< amount_t > ("Amount")
  .def(init<long>())
  .def(init<std::string>())
  .add_property("commodity", ...)
  .def("to_string", &amount_t::to_string)
  // ...
```

Sources: [src/py_amount.cc:108-288]()

### Type Conversions

Ledger implements custom type conversions for handling various types. For example, it includes conversions between Python's date/time types and Ledger's internal representations.

Sources: [src/py_times.cc:46-225](), [src/pyutils.h:58-199]()

### Python Functor

The `python_interpreter_t::functor_t` class allows C++ code to call Python functions. It handles parameter conversion and error handling.

Sources: [src/pyinterp.h:121-142](), [src/pyinterp.cc:524-587]()

## Conclusion

Ledger's Python integration provides a powerful way to extend and customize Ledger using Python. By exposing Ledger's core objects to Python, it allows for the creation of custom reports, automation of tasks, and extension of Ledger's functionality.

Sources: [src/pyinterp.cc:66-89](), [src/main.cc:51-54]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/demo.py](python/demo.py)
- [src/main.cc](src/main.cc)
- [src/py_account.cc](src/py_account.cc)
- [src/py_amount.cc](src/py_amount.cc)
- [src/py_balance.cc](src/py_balance.cc)
- [src/py_commodity.cc](src/py_commodity.cc)
- [src/py_item.cc](src/py_item.cc)
- [src/py_journal.cc](src/py_journal.cc)
- [src/py_post.cc](src/py_post.cc)
- [src/py_times.cc](src/py_times.cc)
- [src/py_utils.cc](src/py_utils.cc)
- [src/py_value.cc](src/py_value.cc)
- [src/py_xact.cc](src/py_xact.cc)
- [src/pyinterp.cc](src/pyinterp.cc)
- [src/pyinterp.h](src/pyinterp.h)
- [src/pyutils.h](src/pyutils.h)
- [src/system.hh.in](src/system.hh.in)
- [src/utils.cc](src/utils.cc)
- [src/utils.h](src/utils.h)
- [test/python/ValueTest.py](test/python/ValueTest.py)

</details>



The Python bindings allow users to interact with Ledger's core functionality through Python scripts. This enables programmatic access to Ledger's journal data structures, commodities, amounts, balances, and reporting capabilities. Python bindings provide a powerful way to create custom reports, perform complex financial analyses, and extend Ledger's functionality using Python's rich ecosystem of libraries.

## Architecture Overview

```mermaid
graph TD
    subgraph "Python Space"
        UserScript["Python User Script"]
        LedgerModule["ledger Python Module"]
    end
    
    subgraph "C++ Bridge"
        BoostPython["Boost.Python Layer"]
        PyInterp["python_interpreter_t"]
    end
    
    subgraph "Ledger Core"
        CoreTypes["Core Data Types"]
        Journal["journal_t"]
        Account["account_t"]
        Value["value_t"]
    end
    
    UserScript -->|"import ledger"| LedgerModule
    LedgerModule -->|"interfaces with"| BoostPython
    BoostPython -->|"wraps"| CoreTypes
    PyInterp -->|"executes Python"| LedgerModule
    PyInterp -->|"accesses"| CoreTypes
    CoreTypes --> Journal
    CoreTypes --> Account
    CoreTypes --> Value
```

Sources: [src/pyinterp.h:42-156](), [src/pyinterp.cc:31-587]()

## Implementation Details

The Python bindings are implemented using Boost.Python, which handles the translation between C++ and Python types. The system consists of several key components:

### Core Classes

```mermaid
classDiagram
    class python_interpreter_t {
        +bool is_initialized
        +main_module
        +modules_map
        +initialize()
        +eval()
        +import_option()
        +lookup()
    }
    
    class python_module_t {
        +string module_name
        +module_object
        +module_globals
        +import_module()
        +lookup()
    }
    
    class session_t {
        +journal
        +report
    }
    
    class scope_t {
        +lookup()
    }
    
    session_t <|-- python_interpreter_t
    scope_t <|-- python_module_t
    python_interpreter_t *-- python_module_t : contains
```

Sources: [src/pyinterp.h:52-152](), [src/pyinterp.cc:108-154]()

### Python Interpreter

The `python_interpreter_t` class is the heart of the Python integration and handles:

1. Initializing the Python interpreter
2. Managing Python modules
3. Evaluating Python code
4. Looking up symbols between Python and Ledger

The `python_module_t` class represents a Python module in the Ledger system and provides access to the module's global namespace.

Sources: [src/pyinterp.h:78-152](), [src/pyinterp.cc:142-190](), [src/pyinterp.cc:384-586]()

### Type Exports

The bindings export various C++ types to Python through a series of export functions:

```mermaid
graph TD
    subgraph "Export Functions"
        Initialize["initialize_for_python()"]
        ExportAccount["export_account()"]
        ExportAmount["export_amount()"]
        ExportBalance["export_balance()"]
        ExportCommodity["export_commodity()"]
        ExportJournal["export_journal()"]
        ExportPost["export_post()"]
        ExportValue["export_value()"]
        ExportXact["export_xact()"]
        ExportTimes["export_times()"]
    end
    
    subgraph "Python Types"
        Account["Account class"]
        Amount["Amount class"]
        Balance["Balance class"]
        Commodity["Commodity class"]
        Journal["Journal class"]
        Post["Posting class"]
        Value["Value class"]
        Xact["Transaction class"]
        DateTime["Date/Time types"]
    end
    
    Initialize --> ExportAccount
    Initialize --> ExportAmount
    Initialize --> ExportBalance
    Initialize --> ExportCommodity
    Initialize --> ExportJournal
    Initialize --> ExportPost
    Initialize --> ExportValue
    Initialize --> ExportXact
    Initialize --> ExportTimes
    
    ExportAccount --> Account
    ExportAmount --> Amount
    ExportBalance --> Balance
    ExportCommodity --> Commodity
    ExportJournal --> Journal
    ExportPost --> Post
    ExportValue --> Value
    ExportXact --> Xact
    ExportTimes --> DateTime
```

Sources: [src/pyinterp.cc:67-83](), [src/py_account.cc:125-283](), [src/py_amount.cc:108-310](), [src/py_balance.cc:129-248](), [src/py_commodity.cc:254-469](), [src/py_journal.cc:234-337](), [src/py_post.cc:77-196](), [src/py_value.cc:127-417](), [src/py_xact.cc:90-165](), [src/py_times.cc:227-246]()

## Core Python Types

The Python bindings expose these key Ledger types:

| Python Type | C++ Type | Purpose |
|-------------|----------|---------|
| `Amount` | `amount_t` | Represents a monetary amount with a commodity |
| `Balance` | `balance_t` | Collection of amounts with different commodities |
| `Commodity` | `commodity_t` | Currency or commodity definition |
| `Value` | `value_t` | Variant type that can hold any value type |
| `Account` | `account_t` | Represents an account in the journal |
| `Journal` | `journal_t` | Contains all transactions and accounts |
| `Transaction` | `xact_t` | Represents a financial transaction |
| `Posting` | `post_t` | Single entry in a transaction |

Sources: [src/py_amount.cc:110-288](), [src/py_balance.cc:130-246](), [src/py_commodity.cc:258-337](), [src/py_value.cc:129-387]()

## Type Conversion

The bindings handle conversions between C++ and Python types automatically:

```mermaid
flowchart LR
    subgraph "C++ Types"
        CppAmount["amount_t"]
        CppBalance["balance_t"]
        CppDate["date_t"]
        CppDateTime["datetime_t"]
        CppValue["value_t"]
        CppString["string"]
    end
    
    subgraph "Python Types"
        PyAmount["Amount"]
        PyBalance["Balance"]
        PyDate["datetime.date"]
        PyDateTime["datetime.datetime"]
        PyValue["Value"]
        PyString["str"]
        PyBool["bool"]
        PyInt["int"]
    end
    
    CppAmount <-->|"conversion"| PyAmount
    CppBalance <-->|"conversion"| PyBalance
    CppDate <-->|"conversion"| PyDate
    CppDateTime <-->|"conversion"| PyDateTime
    CppValue <-->|"conversion"| PyValue
    CppString <-->|"conversion"| PyString
```

Sources: [src/py_utils.cc:43-210](), [src/py_times.cc:46-217](), [src/pyutils.h:46-152]()

## Building with Python Support

To use the Python bindings, Ledger must be compiled with Python support. This is controlled by the `HAVE_BOOST_PYTHON` CMake flag. When enabled, the build system includes the Python binding code and links against Boost.Python and the Python libraries.

Sources: [src/system.hh.in:63-66](), [src/main.cc:51-67]()

## Using the Python Module

After installing Ledger with Python support, you can import the module and use it in your Python scripts:

### Basic Usage Example

```python
import ledger

# Create or find a commodity
comms = ledger.commodities
usd = comms.find_or_create('$')

# Create amounts
amt1 = ledger.Amount('$100.12')
amt2 = ledger.Amount('$50.34')
total = amt1 + amt2

# Read a journal file
journal = ledger.read_journal('/path/to/journal.dat')

# Query transactions
query_result = journal.query('date >= 2023/01/01 and account =~ "Expenses:Food"')

# Process results
for post in query_result:
    print(f"{post.date} {post.amount}")
```

Sources: [python/demo.py:10-103](), [python/demo.py:121-232](), [python/demo.py:325-493]()

### Advanced Features

The Python bindings provide access to Ledger's advanced features:

1. **Query System**: Use Ledger's powerful query language to filter transactions
2. **Amount Manipulation**: Full support for mathematical operations on amounts
3. **Currency Conversion**: Convert between different currencies using exchange rates
4. **Account Hierarchies**: Navigate and manipulate account hierarchies
5. **Custom Reports**: Create custom reports using Python's data analysis tools

Sources: [python/demo.py:217-324](), [python/demo.py:394-562]()

## Value Type System

The Python bindings include Ledger's flexible value system, which can represent different types of data:

```mermaid
graph TD
    Value["Value Type"] --> Boolean["Boolean"]
    Value --> Integer["Integer"]
    Value --> Amount["Amount"]
    Value --> Balance["Balance"]
    Value --> DateTime["DateTime"]
    Value --> Date["Date"]
    Value --> String["String"]
    Value --> Commodity["Commodity"]
    Value --> Sequence["Sequence"]
    Value --> Scope["Scope"]
```

The `Value` type is versatile and can hold any of these data types, with automatic conversion between them in many contexts. This enables flexible expression evaluation and data manipulation in Python scripts.

Sources: [src/py_value.cc:129-143](), [test/python/ValueTest.py:14-176]()

## Integration Points

The Python bindings integrate with Ledger's core architecture at these key points:

1. **Session Management**: Through the `python_interpreter_t` class, which extends `session_t`
2. **Symbol Resolution**: Via the `lookup` methods that bridge Python and Ledger expressions
3. **Command Execution**: Python functions can be called from Ledger commands
4. **Value System**: The value system bridges between Python and Ledger's type systems

Sources: [src/pyinterp.cc:384-463](), [src/pyinterp.cc:524-586]()

## Example: Query and Sum

Here's a complete example showing how to query a journal and sum expenses:

```python
import ledger

# Open a journal
journal = ledger.read_journal('/path/to/journal.dat')

# Query for expenses in a specific category
food_expenses = journal.query('account =~ "Expenses:Food"')

# Sum the expenses
total = ledger.Amount("$0")
for post in food_expenses:
    if post.amount.commodity.symbol == "$":
        total += post.amount

print(f"Total food expenses: {total}")
```

This example demonstrates querying transactions, iterating through the results, and performing calculations with amounts.

Sources: [python/demo.py:394-495]()

## Summary

The Python bindings provide a powerful way to extend and enhance Ledger's functionality through Python. They offer full access to Ledger's core data structures and algorithms, allowing users to create custom reports, automate financial tasks, and integrate Ledger with other Python libraries for visualization, statistical analysis, or web applications.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/CheckBaselineTests.py](test/CheckBaselineTests.py)
- [test/CheckManpage.py](test/CheckManpage.py)
- [test/CheckOptions.py](test/CheckOptions.py)
- [test/CheckTexinfo.py](test/CheckTexinfo.py)
- [test/ConfirmTests.py](test/ConfirmTests.py)
- [test/DocTests.py](test/DocTests.py)
- [test/GenerateTests.py](test/GenerateTests.py)
- [test/LedgerHarness.py](test/LedgerHarness.py)
- [test/RegressTests.py](test/RegressTests.py)
- [test/baseline/opt-average-lot-prices.test](test/baseline/opt-average-lot-prices.test)
- [test/regress/2329.test](test/regress/2329.test)
- [test/unit/t_amount.cc](test/unit/t_amount.cc)
- [test/unit/t_balance.cc](test/unit/t_balance.cc)
- [test/unit/t_commodity.cc](test/unit/t_commodity.cc)
- [test/unit/t_expr.cc](test/unit/t_expr.cc)
- [test/unit/t_times.cc](test/unit/t_times.cc)

</details>



This page documents the testing infrastructure used in the Ledger codebase to validate functionality, ensure correctness, and prevent regressions. The testing framework consists of multiple specialized subsystems, each targeting different aspects of the codebase.

## Overview

Ledger employs a multi-layered testing approach that includes unit tests written in C++, integration tests written in Python, and various specialized testing tools. Together, these systems provide comprehensive coverage of the codebase.

```mermaid
graph TD
    TestFramework["Testing Framework"]
    
    TestFramework --> UnitTests["Unit Tests\n(C++/Boost)"]
    TestFramework --> RegressionTests["Regression Tests\n(Python)"]
    TestFramework --> DocTests["Documentation Tests"]
    TestFramework --> BaselineTests["Baseline Option Tests"]
    TestFramework --> GenerationTests["Random Data Tests"]
    TestFramework --> ConfirmationTests["Report Confirmation Tests"]
    
    UnitTests --> CoreDataStructures["Tests for Core Data Structures"]
    
    RegressionTests --> LedgerHarness["LedgerHarness"]
    DocTests --> LedgerHarness
    BaselineTests --> LedgerHarness
    GenerationTests --> LedgerHarness
    ConfirmationTests --> LedgerHarness
    
    RegressionTests --> TestFiles["Test Files (*.test)"]
    
    LedgerHarness --> ProcessManagement["Process Management"]
    LedgerHarness --> OutputVerification["Output Verification"]
    LedgerHarness --> ResultTracking["Result Tracking"]
```

Sources: 
- [test/LedgerHarness.py:36-162]()
- [test/RegressTests.py:1-228]()
- [test/unit/t_amount.cc:1-935]()

## LedgerHarness - The Testing Foundation

The `LedgerHarness` class serves as the foundation for most Python-based testing, providing functionality to run Ledger commands and verify their output.

```mermaid
classDiagram
    class LedgerHarness {
        +ledger: Path
        +sourcepath: Path
        +skipped: int
        +succeeded: int
        +failed: int
        +verify: bool
        +gmalloc: bool
        +python: bool
        +run(command, verify, gmalloc, columns): Process
        +read(fd): str
        +readlines(fd): List[str]
        +wait(process, msg): bool
        +success(): void
        +skip(): void
        +failure(name): void
        +exit(): void
    }
```

Key methods include:

- `run()` - Executes a Ledger command and returns a process object
- `readlines()` - Reads the output of a process line by line
- `wait()` - Waits for a process to complete and checks its exit code
- `success()`, `failure()`, `skip()` - Track test results
- `exit()` - Prints a summary and exits with an appropriate status code

Example usage from `ConfirmTests.py`:

```python
harness = LedgerHarness(args.ledger, args.sourcepath, args.verify, args.gmalloc, args.python)
p = harness.run('$ledger -f test/input/sample.dat reg')
lines = harness.readlines(p.stdout)
if harness.wait(p):
    harness.success()
else:
    harness.failure()
```

Sources:
- [test/LedgerHarness.py:36-162]()
- [test/ConfirmTests.py:42-90]()

## Unit Testing System

Ledger uses the Boost Test Framework for C++ unit tests, focusing on the core data structures and algorithms.

### Test Structure

Unit tests follow this structure:

1. **Test Fixture Definition** - Sets up and tears down the test environment
2. **Test Suite Declaration** - Groups related tests together
3. **Test Cases** - Individual tests for specific functionality
4. **Assertions** - Verify expected behavior

Example from `t_balance.cc`:

```cpp
// 1. Fixture definition
struct balance_fixture {
  balance_fixture() {
    times_initialize();
    amount_t::initialize();
    // Setup code...
  }
  ~balance_fixture() {
    // Teardown code...
  }
};

// 2. Test suite declaration
BOOST_FIXTURE_TEST_SUITE(balance, balance_fixture)

// 3. Test case
BOOST_AUTO_TEST_CASE(testConstructors) {
  balance_t b0;
  balance_t b1(1.00);
  // Test code...
  
  // 4. Assertions
  BOOST_CHECK_EQUAL(balance_t(), b0);
  BOOST_CHECK_NE(balance_t("0"), b0);
  // More assertions...
}

BOOST_AUTO_TEST_SUITE_END()
```

### Core Data Structures Tested

Unit tests cover fundamental data structures including:

| Data Structure | Purpose | Test File |
|----------------|---------|-----------|
| `amount_t` | Handles monetary amounts | [test/unit/t_amount.cc]() |
| `balance_t` | Manages collections of amounts | [test/unit/t_balance.cc]() |
| `commodity_t` | Represents currencies and commodities | [test/unit/t_commodity.cc]() |
| `expr_t` | Handles expression evaluation | [test/unit/t_expr.cc]() |
| `datetime_t` | Manages dates and times | [test/unit/t_times.cc]() |

Sources:
- [test/unit/t_amount.cc:12-934]()
- [test/unit/t_balance.cc:11-528]()
- [test/unit/t_commodity.cc:12-115]()
- [test/unit/t_expr.cc:14-334]()

## Regression Testing System

The regression testing system (`RegressTests.py`) runs Ledger commands on specific input files and verifies the output matches expected results.

```mermaid
classDiagram
    class RegressFile {
        +filename: Path
        +fd: File
        +transform_line(line): str
        +read_test(): Test
        +run_test(test): void
        +run_tests(): void
    }
    
    class Test {
        +command: str
        +output: List[str]
        +error: List[str]
        +exitcode: int
    }
    
    RegressFile --> Test: creates
    RegressFile --> LedgerHarness: uses
```

### Test File Format

Test files use a special format:

```
test <command>
<expected output lines>
end test
```

Example test file:

```
test bal --flat --no-total Account
         -700.67 NOK  Account:NOK
 $-700.6700000000000  Account:USD
end test
```

### Testing Process

1. The `RegressFile` class reads a test from a `.test` file
2. It extracts the command and expected output
3. It runs the command using `LedgerHarness`
4. It compares the actual output with the expected output
5. It reports success or failure

Sources:
- [test/RegressTests.py:39-197]()
- [test/regress/2329.test:1-84]()

## Documentation Tests

The documentation testing system (`DocTests.py`) ensures examples in the documentation are correct and working.

```mermaid
flowchart TD
    Start["DocTests.main()"]
    ParseDocs["Parse texinfo documentation"]
    FindExamples["Find examples with tokens"]
    ExtractCommands["Extract commands, expected output"]
    RunCommands["Run commands"]
    CompareOutput["Compare actual vs expected output"]
    Report["Report success/failure"]
    
    Start --> ParseDocs
    ParseDocs --> FindExamples
    FindExamples --> ExtractCommands
    ExtractCommands --> RunCommands
    RunCommands --> CompareOutput
    CompareOutput --> Report
```

### Example Identification

Examples in documentation are marked with special tokens:

```
@smallexample @c command:7F2A01C
$ ledger -f sample.dat balance
@end smallexample

@smallexample @c output:7F2A01C
        $-1  Expenses
         $1  Income
--------------------
         $0
@end smallexample
```

The system:
1. Parses the texinfo documentation
2. Extracts examples using pattern matching
3. Runs the commands and compares output
4. Reports success or failure

Sources:
- [test/DocTests.py:16-246]()

## Baseline Option Tests

The baseline testing system (`CheckBaselineTests.py`) verifies that all command-line options have corresponding tests.

### Test Coverage

Baseline tests:
- Are stored in `test/baseline` directory
- Follow naming convention `opt-<option-name>.test`
- Test the behavior of specific command-line options

Example baseline test for the `--average-lot-prices` option:

```
2019-01-01 * Opening balance
    Assets:Investments              1000.00 EUR
    Equity:Opening balance         -1000.00 EUR

2019-03-01 * Bought FOO
    Assets:Investments       2 FOO @ 150.00 EUR
    Assets:Investments              -300.00 EUR

test bal assets:investments --average-lot-prices
          520.00 EUR
  3 FOO {160.00 EUR}  Assets:Investments
end test
```

The system checks that all options documented in the code have corresponding baseline tests.

Sources:
- [test/CheckBaselineTests.py:13-51]()
- [test/baseline/opt-average-lot-prices.test:1-17]()

## Generation Tests

The generation testing system (`GenerateTests.py`) verifies Ledger's ability to generate and process random data.

```mermaid
flowchart TD
    Start["generation_test(seed)"]
    Generate["Run: ledger --seed=N generate"]
    Print["Run: ledger -f - print"]
    BalGen["Run: ledger -f - bal on generated data"]
    BalPrint["Run: ledger -f - bal on printed data"]
    Compare["Compare results"]
    Result["Return success/failure"]
    
    Start --> Generate
    Generate --> Print
    Print --> BalGen
    Print --> BalPrint
    BalGen --> Compare
    BalPrint --> Compare
    Compare --> Result
```

The generation test process:
1. Generate random Ledger data using a specific seed
2. Print the generated data
3. Run balance report on both the generated data and the printed data
4. Compare the results to ensure they match
5. Report success or failure

This testing ensures:
- The generation functionality works correctly
- The print functionality preserves all information
- The balance report works consistently

Sources:
- [test/GenerateTests.py:52-129]()

## Confirmation Tests

The confirmation testing system (`ConfirmTests.py`) ensures that reports are internally consistent.

```mermaid
flowchart TD
    Start["confirm_report(command)"]
    RegReport["Run register report"]
    BalReport["Run balance report"]
    CheckTotals["Check running totals in register"]
    CompareTotal["Compare final register total with balance"]
    Result["Return success/failure"]
    
    Start --> RegReport
    Start --> BalReport
    RegReport --> CheckTotals
    CheckTotals --> CompareTotal
    BalReport --> CompareTotal
    CompareTotal --> Result
```

The confirmation test process:
1. Run a register report and capture the output
2. For each line in the register report, check running totals
3. Run a balance report and capture the output
4. Compare the final total from register with balance report
5. Report success or failure

This testing ensures:
- The register report's running totals are accurate
- The register and balance reports are consistent with each other

Sources:
- [test/ConfirmTests.py:42-90]()

## Running Tests

### Running Regression Tests

```bash
python RegressTests.py -l path/to/ledger -s path/to/sourcepath path/to/testfile
# Or to run tests in parallel:
python RegressTests.py -l path/to/ledger -s path/to/sourcepath -j 4 path/to/testdirectory
```

### Running Documentation Tests

```bash
python DocTests.py -l path/to/ledger -f path/to/texinfo/file
```

### Checking Baseline Tests

```bash
python CheckBaselineTests.py -l path/to/ledger -s path/to/sourcepath
```

### Running Generation Tests

```bash
python GenerateTests.py -l path/to/ledger -s path/to/sourcepath
```

### Running Confirmation Tests

```bash
python ConfirmTests.py -l path/to/ledger -s path/to/sourcepath path/to/testfile
```

## Adding New Tests

### Adding Unit Tests

1. Create a new file in `test/unit` or add to an existing file
2. Define test fixtures if needed
3. Add test cases using `BOOST_AUTO_TEST_CASE`
4. Add assertions using `BOOST_CHECK_*` macros

### Adding Regression Tests

1. Create a new `.test` file
2. Add test commands and expected output following the format:
   ```
   test <command>
   <expected output>
   end test
   ```

### Adding Baseline Tests

1. Create a new file in `test/baseline` named `opt-<option-name>.test`
2. Add test data and tests for the specific option

## Conclusion

Ledger's testing framework provides comprehensive validation across multiple layers of the application. Each testing system targets specific aspects of functionality, ensuring that the codebase remains robust and reliable. For developers, this testing infrastructure provides confidence when making changes and helps maintain the high quality of the Ledger application.

---

# Page: Extensions and Contributions

# Extensions and Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [contrib/non-profit-audit-reports/README](contrib/non-profit-audit-reports/README)
- [contrib/non-profit-audit-reports/bank-reconcilation.plx](contrib/non-profit-audit-reports/bank-reconcilation.plx)
- [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx](contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx)
- [contrib/non-profit-audit-reports/csv2ods.py](contrib/non-profit-audit-reports/csv2ods.py)
- [contrib/non-profit-audit-reports/demo.sh](contrib/non-profit-audit-reports/demo.sh)
- [contrib/non-profit-audit-reports/fund-report.plx](contrib/non-profit-audit-reports/fund-report.plx)
- [contrib/non-profit-audit-reports/general-ledger-report.plx](contrib/non-profit-audit-reports/general-ledger-report.plx)
- [contrib/non-profit-audit-reports/ooolib2/__init__.py](contrib/non-profit-audit-reports/ooolib2/__init__.py)
- [contrib/non-profit-audit-reports/readcsv.py](contrib/non-profit-audit-reports/readcsv.py)
- [contrib/non-profit-audit-reports/summary-reports.plx](contrib/non-profit-audit-reports/summary-reports.plx)
- [contrib/raw/GenerateLatexExpeneseReport.pl](contrib/raw/GenerateLatexExpeneseReport.pl)
- [test/regress/1654.test](test/regress/1654.test)
- [test/regress/25A099C9.dat](test/regress/25A099C9.dat)
- [test/regress/640D3205.test](test/regress/640D3205.test)
- [test/regress/786A3DD0.test](test/regress/786A3DD0.test)
- [test/regress/89233B6D-a.dat](test/regress/89233B6D-a.dat)
- [test/regress/89233B6D-b.dat](test/regress/89233B6D-b.dat)
- [test/regress/89233B6D.test](test/regress/89233B6D.test)
- [test/regress/FDFBA165.test](test/regress/FDFBA165.test)
- [tools/update_copyright_year.sh](tools/update_copyright_year.sh)

</details>



This page documents the community-contributed extensions and tools that work with Ledger CLI. These include specialized reporting scripts, editor integrations, and various utilities that enhance Ledger's functionality. For information about the core Python integration, see [Python Integration](#5).

## Non-Profit Audit Reports

The `contrib/non-profit-audit-reports/` directory contains a collection of Perl and Python scripts designed to help non-profit organizations generate standardized financial reports commonly required for audits and financial oversight.

### Purpose and Overview

These scripts convert Ledger data into formatted reports suitable for accountants, auditors, and board members. They generate:

- Balance sheets
- Income statements
- Expense reports by category
- Restricted fund reports
- Cash receipts and disbursements journals
- Bank reconciliation reports
- General ledger reports with links to supporting documents

The reports are created in both CSV format and OpenDocument Spreadsheet (ODS) format.

### Architecture

The audit reporting system functions as a pipeline that extracts data from Ledger, processes it, and outputs formatted reports.

```mermaid
flowchart TD
    subgraph "Input"
        LedgerFiles["Ledger Journal Files"]
    end
    
    subgraph "Processing Scripts"
        SummaryReports["summary-reports.plx"]
        GeneralLedger["general-ledger-report.plx"]
        CashJournals["cash-receipts-and-disbursments-journals.plx"]
        FundReport["fund-report.plx"]
        BankRecon["bank-reconcilation.plx"]
    end
    
    subgraph "Format Conversion"
        CSV2ODS["csv2ods.py"]
    end
    
    subgraph "Output"
        CSV["CSV Reports"]
        ODS["ODS Spreadsheets"]
        ZIP["Portable ZIP Package"]
    end
    
    LedgerFiles --> Processing Scripts
    SummaryReports --> CSV
    GeneralLedger --> CSV
    CashJournals --> CSV
    FundReport --> CSV
    BankRecon --> CSV
    CSV --> CSV2ODS
    CSV2ODS --> ODS
    ODS --> ZIP
```

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:1-466](), [contrib/non-profit-audit-reports/general-ledger-report.plx:1-224](), [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx:1-204](), [contrib/non-profit-audit-reports/fund-report.plx:1-236](), [contrib/non-profit-audit-reports/bank-reconcilation.plx:1-233](), [contrib/non-profit-audit-reports/csv2ods.py:1-242]()

### Component Details

```mermaid
classDiagram
    class summary_reports {
        Generate balance sheets
        Generate income statements
        Generate expense reports
        Calculate financial totals
    }
    
    class general_ledger_report {
        Generate chart of accounts
        Generate transaction listings
        Link to supporting documents
    }
    
    class cash_journals {
        Generate receipts journal
        Generate disbursements journal
        Group by account
    }
    
    class fund_report {
        Track restricted funds
        Report by fund category
        Calculate fund balances
    }
    
    class bank_reconciliation {
        Match bank statement totals
        Find uncleared transactions
        Generate variance reports
    }
    
    class csv2ods {
        Convert CSV to ODS
        Link to receipt images
        Generate portable package
    }
    
    summary_reports --> csv2ods: output files
    general_ledger_report --> csv2ods: output files
    cash_journals --> csv2ods: output files
    fund_report --> csv2ods: output files
    bank_reconciliation --> csv2ods: output files
```

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:1-466](), [contrib/non-profit-audit-reports/general-ledger-report.plx:1-224](), [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx:1-204](), [contrib/non-profit-audit-reports/fund-report.plx:1-236](), [contrib/non-profit-audit-reports/bank-reconcilation.plx:1-233](), [contrib/non-profit-audit-reports/csv2ods.py:1-242]()

### Key Features

The scripts provide the following capabilities:

1. **Chart of Accounts Generation**
   - Automatically extracts the chart of accounts from Ledger data
   - Organizes accounts hierarchically
   - Maintains standard accounting order (Assets, Liabilities, Income, Expenses)

2. **Balance Sheet Generation**
   - Calculates starting and ending balances
   - Formats assets, liabilities and net assets
   - Performs sanity checks and cross-validation

3. **Income and Expense Reports**
   - Categorizes income by source
   - Groups expenses by functional category
   - Compares period-over-period changes

4. **Restricted Fund Tracking**
   - Tracks fund balances by project or restriction
   - Calculates changes to temporarily restricted net assets
   - Enforces balance verification and integrity checks

5. **Document Linking**
   - Associates transactions with supporting document files
   - Automatically includes scanned receipts in reports
   - Creates hyperlinks between spreadsheet entries and documentation

### Usage Instructions

The following demonstrates basic usage of these scripts:

```bash
# Generate a summary report for a fiscal year
./summary-reports.plx 2022/01/01 2023/01/01 -f ledger.dat

# Generate a general ledger report
./general-ledger-report.plx 2022/01/01 2023/01/01 -f ledger.dat

# Generate fund reports
./fund-report.plx 2022/01/01 2023/01/01 -f ledger.dat > fund-report.csv

# Convert CSV reports to ODS format
./csv2ods.py --csv general-ledger.csv

# Create a complete set of reports with the demo script
./demo.sh
```

Sources: [contrib/non-profit-audit-reports/demo.sh:1-46]()

### Dependencies

The scripts require:

- Ledger CLI (3.0 or higher)
- Perl with Math::BigFloat and Date::Manip modules
- Python (for csv2ods.py)
- ooolib2 Python library (for OpenDocument generation)
- Optional: pycrypto for file verification

These requirements are documented in the README file in the directory.

Sources: [contrib/non-profit-audit-reports/README:1-101]()

## Editor Integration

Ledger provides integration with several text editors to make working with journal files easier. The most extensive support is for Emacs.

### Emacs Integration

Ledger includes a `.dir-locals.el` file that provides Emacs configuration settings for working with the Ledger codebase. This configuration:

- Sets proper tab width and indentation for Ledger's coding style
- Configures sentence spacing
- Sets up GitHub issue linking
- Defines a custom C style for Ledger

```mermaid
graph TD
    subgraph "Emacs Configuration"
        DirLocals[".dir-locals.el"]
        LedgerMode["ledger-mode.el (External)"]
    end
    
    subgraph "Features"
        Indentation["Code Indentation"]
        Syntax["Syntax Highlighting"]
        BugRefs["Bug Reference Links"]
        Completion["Completion"]
        Navigation["Code Navigation"]
    end
    
    DirLocals --> Indentation
    DirLocals --> BugRefs
    LedgerMode --> Syntax
    LedgerMode --> Completion
    LedgerMode --> Navigation
```

Sources: [.dir-locals.el:1-36]()

The most important Emacs integration settings include:

```elisp
;; Tab and indentation settings
(tab-width . 2)
(c-basic-offset . 2)

;; GitHub issue linking
(bug-reference-url-format . "https://github.com/ledger/ledger/issues/%s")
```

Additionally, there is an external `ledger-mode` for Emacs (not included in the repository) that provides:

- Syntax highlighting for Ledger journal files
- Auto-completion of account names
- Context-aware transaction formatting
- Integration with the Ledger binary for reports
- Interactive report viewing within Emacs

### Other Editor Integrations

While not included in the main repository, community-developed integrations exist for other editors:

- Vim: Syntax highlighting and completion plugins
- Visual Studio Code: Ledger extensions providing syntax highlighting
- Sublime Text: Syntax highlighting packages

## LaTeX Expense Report Generator

The `contrib/raw/GenerateLatexExpenseReport.pl` script is a specialized tool for generating professional expense reports in PDF format using LaTeX.

### Overview

This script extracts expense data from a Ledger file, formats it into a structured LaTeX document, and then compiles it into a PDF. It's particularly useful for consultants, freelancers, or organizations that need to generate professional expense reports for clients or internal accounting.

```mermaid
graph TD
    subgraph "Input"
        LedgerData["Ledger Journal"]
        ReceiptImages["Receipt Images"]
    end
    
    subgraph "Processing"
        GenerateLatex["GenerateLatexExpenseReport.pl"]
        LatexCompiler["pdflatex"]
    end
    
    subgraph "Output"
        TexFile["Expense Report .tex"]
        PdfFile["Expense Report PDF"]
    end
    
    LedgerData --> GenerateLatex
    ReceiptImages --> GenerateLatex
    GenerateLatex --> TexFile
    TexFile --> LatexCompiler
    LatexCompiler --> PdfFile
```

Sources: [contrib/raw/GenerateLatexExpeneseReport.pl:1-429]()

### Key Features

1. **Itemized Expense Listings**
   - Chronological listing of all expenses
   - Categorization by expense type
   - Support for notes and explanations

2. **Category Summarization**
   - Totals by expense category
   - Automatic calculation of subtotals

3. **Meals Tracking**
   - Special handling for meal expenses
   - Daily and running totals for meals

4. **Receipt Inclusion**
   - Automatic embedding of scanned receipts
   - Visual verification of expenses

5. **Professional PDF Output**
   - Paginated, professional-looking reports
   - Proper formatting and typography
   - Headers, footers, and reference information

### Usage

```bash
# Basic usage
./GenerateLatexExpeneseReport.pl -e EXPENSECODE

# Options
# -c           Internal report
# -m           Suppress meals
# -v           View PDF on completion
# -a           Anonymous, omit header/footer
# -I           Image directory
# -e           Expense Report Code
```

## Update Copyright Year Tool

The repository also includes a utility script for maintaining copyright notices in the codebase.

The `tools/update_copyright_year.sh` script automatically updates the year in copyright statements throughout the source code. This helps maintainers ensure that copyright notices remain current without manual editing of each file.

```bash
# Update to current year
./tools/update_copyright_year.sh

# Update to specific year
./tools/update_copyright_year.sh 2023
```

Sources: [tools/update_copyright_year.sh:1-41]()

## Contribution Guidelines

While not explicitly documented in the files reviewed, the standard practice for contributing extensions to Ledger is:

1. Fork the repository on GitHub
2. Create a feature branch for your extension
3. Add your code to the appropriate directory, typically under `contrib/`
4. Include documentation and examples
5. Submit a pull request against the main repository

For detailed contribution guidelines, see the main Ledger documentation and GitHub repository.

---

# Page: Non-Profit Audit Reports

# Non-Profit Audit Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [contrib/non-profit-audit-reports/README](contrib/non-profit-audit-reports/README)
- [contrib/non-profit-audit-reports/bank-reconcilation.plx](contrib/non-profit-audit-reports/bank-reconcilation.plx)
- [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx](contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx)
- [contrib/non-profit-audit-reports/csv2ods.py](contrib/non-profit-audit-reports/csv2ods.py)
- [contrib/non-profit-audit-reports/demo.sh](contrib/non-profit-audit-reports/demo.sh)
- [contrib/non-profit-audit-reports/fund-report.plx](contrib/non-profit-audit-reports/fund-report.plx)
- [contrib/non-profit-audit-reports/general-ledger-report.plx](contrib/non-profit-audit-reports/general-ledger-report.plx)
- [contrib/non-profit-audit-reports/ooolib2/__init__.py](contrib/non-profit-audit-reports/ooolib2/__init__.py)
- [contrib/non-profit-audit-reports/readcsv.py](contrib/non-profit-audit-reports/readcsv.py)
- [contrib/non-profit-audit-reports/summary-reports.plx](contrib/non-profit-audit-reports/summary-reports.plx)
- [contrib/raw/GenerateLatexExpeneseReport.pl](contrib/raw/GenerateLatexExpeneseReport.pl)
- [test/regress/1654.test](test/regress/1654.test)
- [test/regress/25A099C9.dat](test/regress/25A099C9.dat)
- [test/regress/640D3205.test](test/regress/640D3205.test)
- [test/regress/786A3DD0.test](test/regress/786A3DD0.test)
- [test/regress/89233B6D-a.dat](test/regress/89233B6D-a.dat)
- [test/regress/89233B6D-b.dat](test/regress/89233B6D-b.dat)
- [test/regress/89233B6D.test](test/regress/89233B6D.test)
- [test/regress/FDFBA165.test](test/regress/FDFBA165.test)
- [tools/update_copyright_year.sh](tools/update_copyright_year.sh)

</details>



## Overview

The Non-Profit Audit Reports system provides a suite of specialized tools for generating accounting reports suited to non-profit organization audits. These scripts leverage Ledger's powerful accounting engine to produce financial reports including balance sheets, income statements, trial balances, general ledgers, cash receipts/disbursements journals, fund reports, and bank reconciliations in formats readily usable by accountants and auditors.

This documentation covers the functionality, interrelationships, and usage of the scripts in the `contrib/non-profit-audit-reports/` directory.

Sources: [contrib/non-profit-audit-reports/README:1-101]()

## System Architecture

### Report Generation Workflow

```mermaid
flowchart TD
    subgraph "Input Data"
        LedgerFile["Ledger Journal File"]
        Dates["Date Range Parameters"]
        BankStatement["Bank Statement Balance"]
    end

    subgraph "Generation Scripts"
        SummaryReports["summary-reports.plx\nBalance Sheet/Income/Trial Balance"]
        GLReport["general-ledger-report.plx\nGeneral Ledger Report"]
        CashJournals["cash-receipts-and-disbursments-journals.plx\nCash Transactions"]
        FundReport["fund-report.plx\nRestricted Fund Report"]
        BankRecon["bank-reconcilation.plx\nBank Reconciliation"]
    end

    subgraph "Output Formats"
        CSVFiles["CSV Reports"]
        TextFiles["Text Reports"]
        ODS["ODS Spreadsheets"]
        PDF["PDF Documents"]
    end

    LedgerFile --> SummaryReports
    LedgerFile --> GLReport
    LedgerFile --> CashJournals
    LedgerFile --> FundReport
    LedgerFile --> BankRecon
    
    Dates --> SummaryReports
    Dates --> GLReport
    Dates --> CashJournals
    Dates --> FundReport
    
    BankStatement --> BankRecon
    
    SummaryReports --> CSVFiles
    GLReport --> CSVFiles
    GLReport --> TextFiles
    CashJournals --> CSVFiles
    FundReport --> CSVFiles
    BankRecon --> CSVFiles
    
    CSVFiles --> CSV2ODS["csv2ods.py"]
    CSV2ODS --> ODS
    ODS --> LibreOffice["LibreOffice Calc"]
    LibreOffice --> PDF
```

Sources: [contrib/non-profit-audit-reports/README:1-101](), [contrib/non-profit-audit-reports/demo.sh:1-46]()

### Component Interaction

```mermaid
classDiagram
    class "Ledger CLI" {
        Executes accounting queries
        Parses financial data
        Supports filtering and formatting
    }
    
    class "summary-reports.plx" {
        Generates end-of-year reports
        Creates balance sheets
        Produces income statements
        Generates trial balances
    }
    
    class "general-ledger-report.plx" {
        Creates detailed transaction logs
        Produces chart of accounts
        Formats for audit presentation
    }
    
    class "cash-receipts-and-disbursments-journals.plx" {
        Tracks cash flows
        Categorizes by receipt/disbursement
        Links to supporting documents
    }
    
    class "fund-report.plx" {
        Tracks restricted funds
        Monitors fund balances
        Reports fund activities
    }
    
    class "bank-reconcilation.plx" {
        Reconciles bank statements
        Identifies outstanding items
        Explains balance differences
    }
    
    class "csv2ods.py" {
        Converts CSV to ODS
        Preserves document links
        Formats for presentation
    }

    "Ledger CLI" <-- "summary-reports.plx" : executes commands
    "Ledger CLI" <-- "general-ledger-report.plx" : executes commands
    "Ledger CLI" <-- "cash-receipts-and-disbursments-journals.plx" : executes commands
    "Ledger CLI" <-- "fund-report.plx" : executes commands
    "Ledger CLI" <-- "bank-reconcilation.plx" : executes commands
    
    "summary-reports.plx" --> "csv2ods.py" : generates CSVs for
    "general-ledger-report.plx" --> "csv2ods.py" : generates CSVs for
    "cash-receipts-and-disbursments-journals.plx" --> "csv2ods.py" : generates CSVs for
    "fund-report.plx" --> "csv2ods.py" : generates CSVs for
    "bank-reconcilation.plx" --> "csv2ods.py" : generates CSVs for
```

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:1-466](), [contrib/non-profit-audit-reports/general-ledger-report.plx:1-225](), [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx:1-204](), [contrib/non-profit-audit-reports/fund-report.plx:1-236](), [contrib/non-profit-audit-reports/bank-reconcilation.plx:1-233](), [contrib/non-profit-audit-reports/csv2ods.py:1-242]()

## Report Types

### Summary Reports

The summary-reports.plx script generates three core financial statements:

1. **Balance Sheet** - A snapshot of the organization's financial position showing assets, liabilities, and net assets
2. **Income Statement** - A summary of income categorized by source
3. **Trial Balance** - A listing of all accounts with beginning balances, changes, and ending balances

```
./summary-reports.plx <START_DATE> <END_DATE> <LEDGER_OPTIONS>
```

The script categorizes accounts into standard financial statement sections:

| Balance Sheet Section | Account Types Included |
|-----------------------|------------------------|
| Assets | Cash, Accounts Receivable, Loans/Fraud Receivable |
| Liabilities | Accounts Payable, Accrued Expenses, Credit Cards, Other Liabilities, Unearned Income |
| Net Assets | Unrestricted Net Assets, Temporarily Restricted Net Assets |

Income is categorized into these groups:

- Interest Income
- Donations
- Book Royalties & Affiliate Programs
- Conference Registration
- Conferences, Related Business Income
- License Compliance
- Trademarks
- Advertising
- Other

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:84-101](), [contrib/non-profit-audit-reports/summary-reports.plx:213-278]()

### General Ledger Report

The general-ledger-report.plx script generates a comprehensive transaction log that's traditionally required by auditors, including:

1. **Chart of Accounts** - A listing of all accounts used
2. **Transaction Details** - All transactions within the specified period, organized by account
3. **Beginning and Ending Balances** - For each balance sheet account

```
./general-ledger-report.plx <BEGIN_DATE> <END_DATE> <OTHER_LEDGER_OPTS>
```

The report includes metadata links to supporting documentation, such as receipts, invoices, and approval forms.

Sources: [contrib/non-profit-audit-reports/general-ledger-report.plx:1-225]()

### Cash Journals

The cash-receipts-and-disbursments-journals.plx script creates two specialized reports:

1. **Cash Receipts Journal** - Lists all transactions where funds enter a cash account
2. **Cash Disbursements Journal** - Lists all transactions where funds leave a cash account

```
./cash-receipts-and-disbursments-journals.plx <BEGIN_DATE> <END_DATE> <OTHER_LEDGER_OPTS>
```

These reports include transaction details and links to supporting documentation.

Sources: [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx:1-204]()

### Fund Report

The fund-report.plx script generates a Restricted Fund Report for tracking separate funds, particularly useful for fiscal sponsors:

```
./fund-report.plx <START_DATE> <END_DATE> <LEDGER_OPTIONS>
```

This report includes:
- Starting balance for each fund
- Income and expenses for each fund during the period
- Ending balance for each fund
- Subtotals for restricted funds vs. general funds

Sources: [contrib/non-profit-audit-reports/fund-report.plx:1-236]()

### Bank Reconciliation

The bank-reconcilation.plx script helps reconcile ledger balances with bank statements:

```
./bank-reconcilation.plx [-d] <TITLE> <ACCOUNT_REGEX> <END_DATE> <START_SEARCH_FROM_DATE> <END_SEARCH_TO_DATE> <BANK_STATEMENT_BALANCE> <LEDGER_OPTIONS>
```

The script:
1. Calculates the difference between ledger and bank statement balances
2. Uses a subset sum algorithm to identify transactions that explain the difference
3. Generates a reconciliation report showing matching transactions

Sources: [contrib/non-profit-audit-reports/bank-reconcilation.plx:1-233]()

## CSV to ODS Conversion

The csv2ods.py script converts CSV reports to OpenDocument Spreadsheet (ODS) format:

```
./csv2ods.py --csv <CSV_FILE> [--ods <ODS_FILE>] [--encoding <ENCODING>] [--single-file-directory <DIR>] [--known-checksum-list <FILE>] [--verbose]
```

Key features:
- Preserves hyperlinks to supporting documentation
- Handles special formatting for currency values
- Creates page breaks between sections
- Supports unicode characters

Sources: [contrib/non-profit-audit-reports/csv2ods.py:1-242]()

## Implementation Details

### Account Categorization

The scripts use a consistent approach for categorizing accounts:

```mermaid
flowchart TD
    Accounts["All Accounts"]
    Assets["Assets"]
    Liabilities["Liabilities"]
    Accrued["Accrued Accounts"]
    Unearned["Unearned Income"]
    Income["Income"]
    Expenses["Expenses"]
    
    Accounts --> Assets
    Accounts --> Liabilities
    Accounts --> Accrued
    Accounts --> Unearned
    Accounts --> Income
    Accounts --> Expenses
    
    AccRec["Accounts Receivable"] --> Accrued
    AccPay["Accounts Payable"] --> Accrued
    LoansRec["Loans Receivable"] --> Accrued
    FraudRec["Fraud Receivable"] --> Accrued
    AccExp["Accrued Expenses"] --> Accrued
    
    RegIncome["Registration Income"] --> Unearned
    OtherUnearned["Other Unearned"] --> Unearned
    
    UnrestNet["Unrestricted\nNet Assets"]
    TempRestNet["Temporarily Restricted\nNet Assets"]
    
    Income --> UnrestNet
    Income --> TempRestNet
    Expenses --> UnrestNet
    Expenses --> TempRestNet
```

A consistent account sorting function is used across reports to ensure presentation consistency:

```perl
sub preferredAccountSorting ($$) {
  if ($_[0] =~ /^Assets/ and $_[1] !~ /^Assets/) {
    return -1;
  } elsif ($_[1] =~ /^Assets/ and $_[0] !~ /^Assets/) {
    return 1;
  }
  # Additional categories follow in a similar pattern
}
```

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:42-74](), [contrib/non-profit-audit-reports/general-ledger-report.plx:88-120]()

### Precision Handling

Financial calculations require precise handling of decimal values. The scripts use Math::BigFloat for this purpose:

```perl
Math::BigFloat->precision(-2);
my $ZERO =  Math::BigFloat->new("0.00");
my $ONE_PENNY =  Math::BigFloat->new("0.01");
my $TWO_CENTS =  Math::BigFloat->new("0.02");
```

A common sanity check is applied to ensure that values balance within 2 cents (to account for potential rounding issues):

```perl
if (abs($funds{$fund}{ending} -
    ($funds{$fund}{starting}
       - $funds{$fund}{Income} - $funds{$fund}{Expenses}))
    > $TWO_CENTS) {
  print "$fund FAILED SANITY CHECK: Ending: $funds{$fund}{ending} \n\n\n";
  warn "$fund FAILED SANITY CHECK";
}
```

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:76-83](), [contrib/non-profit-audit-reports/fund-report.plx:219-226]()

### Document Linking

The reports support linking to supporting documentation for audit purposes. The CSV-to-ODS conversion preserves these links:

```python
def csv2ods(csvname, odsname, encoding='', singleFileDirectory=None, knownChecksums={}, verbose = False):
    # ...
    if (len(val) > 0 and val[0:5] == "link:"):
        val = val[5:]
        linkname = os.path.basename(val) # name is just the last component
        # ... code to handle the link ...
        doc.set_cell_value(col + 1, row, 'link', (linkrel, linkname))
```

Sources: [contrib/non-profit-audit-reports/csv2ods.py:67-170]()

## Usage Example

A demonstration script (`demo.sh`) shows the basic workflow for generating reports:

```bash
# 1. Generate the general ledger report
./general-ledger-report.plx 2011/03/01 2012/03/01 -f non-profit-test-data.ledger

# 2. Convert the CSV to ODS format
./csv2ods.py --verbose --csv general-ledger.csv

# 3. Create a portable ZIP file with the spreadsheet and linked documents
cat MANIFEST | zip -@ general-ledger.zip
```

Sources: [contrib/non-profit-audit-reports/demo.sh:1-46]()

## Common Report Structure

Most reports follow a similar structure and typically include:

1. **Headers** - Title, date range, and organization information
2. **Summary Sections** - Totals by category or account type
3. **Detail Sections** - Individual transaction details
4. **Links to Supporting Documentation** - References to receipts, invoices, etc.

For example, the balance sheet CSV output follows this structure:

```
"BALANCE SHEET"
"Ending","December 31, 2023"

"ASSETS"

"","Cash:","$10,000.00"
"","Accounts Receivable:","$5,000.00"

"","TOTAL ASSETS","$15,000.00"

"LIABILITIES"

"","Accounts Payable:","$2,000.00"
"","Accrued Expenses:","$1,000.00"

"","TOTAL LIABILTIES","$3,000.00"

"NET ASSETS"

"","Unrestricted Net Assets:","$7,000.00"
"","Temporarily Restricted Net Assets:","$5,000.00"

"","TOTAL NET ASSETS","$12,000.00"

"","TOTAL LIABILITIES AND NET ASSETS","$15,000.00"
```

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:156-190]()

## Configuration and Requirements

The scripts have the following requirements:

1. **Ledger CLI** - Primary accounting tool that processes the journal files
2. **Perl Dependencies**:
   - Math::BigFloat - For precise decimal calculations
   - Date::Manip - For date manipulation
   - Data::PowerSet - For bank reconciliation algorithms
3. **Python Dependencies**:
   - ooolib2 - For OpenDocument format support
   - Crypto.Hash (optional) - For file checksums

Common configurations in the scripts:

```perl
my $LEDGER_BIN = "/usr/local/bin/ledger";
```

Sources: [contrib/non-profit-audit-reports/README:26-33](), [contrib/non-profit-audit-reports/summary-reports.plx:32](), [contrib/non-profit-audit-reports/general-ledger-report.plx:31](), [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx:44](), [contrib/non-profit-audit-reports/fund-report.plx:39](), [contrib/non-profit-audit-reports/bank-reconcilation.plx:17]()

## Integration with Ledger

The scripts integrate with Ledger by executing commands with specific parameters and parsing the output. The main interaction patterns are:

1. **Balance queries** - Get account balances at specific points in time
2. **Register queries** - Get transaction details within a date range
3. **Custom formatting** - Use Ledger's format strings to get structured output

Example ledger command construction:

```perl
my(@fullCommand) = ($LEDGER_BIN, @mainLedgerOptions,
                    '-V', '-X', '$', '-S', 'T', '-s', '-d', 'T', 
                    @{$reportFields{$item}{args}});
```

Common Ledger options used:
- `-V` - Market value for commodities
- `-X '$'` - Convert to dollars
- `-S d` - Sort by date
- `-b <date>` - Begin date
- `-e <date>` - End date
- `-F <format>` - Custom output format

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:117-141]()

---

# Page: Editor Integration

# Editor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/grammar.y](doc/grammar.y)
- [doc/ledger.1](doc/ledger.1)
- [doc/ledger3.texi](doc/ledger3.texi)
- [src/global.cc](src/global.cc)
- [src/journal.cc](src/journal.cc)
- [src/journal.h](src/journal.h)
- [src/precmd.cc](src/precmd.cc)
- [src/session.cc](src/session.cc)
- [src/session.h](src/session.h)
- [tools/rename.sh](tools/rename.sh)

</details>



This page documents how Ledger integrates with text editors to provide a more user-friendly interface for working with journal files. The integration features enable syntax highlighting, command execution, and real-time feedback within text editors.

## Overview of Editor Integration

Ledger, as a command-line accounting tool, works primarily with text files. While users can edit these files in any text editor, integration features allow for a more interactive experience when working with ledger data files.

```mermaid
graph TD
    subgraph "User Environment"
        Editor["Text Editor"] -- "Edits" --> JournalFile["Journal Text File"]
        Editor -- "Commands" --> CLI["Ledger CLI"]
        CLI -- "Results" --> Editor
    end
    
    subgraph "Ledger Architecture"
        JournalFile --> Parser["Parser/textual.cc"]
        Parser --> Journal["journal_t"]
        CLI --> GlobalScope["global_scope_t"]
        GlobalScope --> Session["session_t"]
        Session --> Journal
        Session --> Report["report_t"]
        Journal --> Report
        Report --> Output["Output Format"]
    end
    
    subgraph "Editor Integration Features"
        EmacsCmd["emacs Command\n(Lisp Output)"]
        PreCommands["Pre-Commands\n(parse, eval, format)"]
        Grammar["Journal Grammar"]
    end
    
    CLI --> EmacsCmd
    CLI --> PreCommands
    Grammar -.-> Editor
    Output --> Editor
```

Sources: [doc/ledger.1:112-116](), [src/global.cc:267-296](), [src/precmd.cc:86-207]()

## Ledger Commands for Editor Integration

### The `emacs` Command

Ledger provides a dedicated `emacs` command that outputs data in a format specifically designed for Emacs integration:

```
emacs [query]
```

This command outputs posting and transaction data as a series of Lisp forms that can be processed by the Emacs ledger-mode. It's a specialized interface to allow the Emacs editor to consume Ledger data in a structured format.

For example, instead of plain text output that other commands would produce, the `emacs` command generates Lisp expressions that Emacs can parse and use to provide interactive features.

Sources: [doc/ledger.1:112-116]()

### Pre-Commands for Parsing and Evaluation

Ledger provides several "pre-commands" that editors can use to parse and evaluate Ledger expressions:

| Command | Purpose | 
|---------|---------|
| `parse TEXT` | Parses a Ledger expression and displays its structure |
| `eval EXPR` | Evaluates a Ledger expression and returns the result |
| `format TEXT` | Parses a Ledger format string and displays its structure |
| `period TEXT` | Parses a Ledger period expression and displays its structure |
| `query ARGS` | Parses a Ledger query and displays its structure |

These commands are particularly useful for editor plugins that need to analyze expressions before executing them or to provide syntax checking.

```mermaid
sequenceDiagram
    participant "Editor" as "Text Editor"
    participant "Ledger" as "Ledger CLI"
    participant "Scope" as "bound_scope_t"
    
    "Editor"->>+"Ledger": "ledger parse <expression>"
    "Ledger"->>+"Scope": Create context with sample transaction
    "Scope"-->>-"Ledger": Context
    "Ledger"->>+"Ledger": Parse expression into expr_t
    "Ledger"->>+"Ledger": Compile expression with scope
    "Ledger"->>+"Ledger": Calculate expression value
    "Ledger"-->>-"Editor": Expression structure and value
    
    "Editor"->>+"Ledger": "ledger eval <expression>"
    "Ledger"->>+"Ledger": Evaluate expression
    "Ledger"-->>-"Editor": Result
    
    "Editor"->>+"Ledger": "ledger format <format_string>"
    "Ledger"->>+"Ledger": Parse format string into format_t
    "Ledger"-->>-"Editor": Format structure elements
```

Sources: [src/precmd.cc:86-118](), [src/precmd.cc:120-131](), [src/precmd.cc:133-157](), [src/precmd.cc:159-176](), [src/precmd.cc:178-207]()

## Journal File Grammar

Ledger provides a formal grammar for journal files in `doc/grammar.y`. This grammar defines the syntax for all elements in a Ledger journal file, which editors can use to implement syntax highlighting, error checking, and auto-completion.

```mermaid
classDiagram
    Journal --> JournalItem : contains
    JournalItem --> Directive : can be
    JournalItem --> Xact : can be
    JournalItem --> Whitespace : can be
    
    Xact --> PlainXact : type
    Xact --> PeriodicXact : type
    Xact --> AutomatedXact : type
    
    Xact --> Posting : contains
    
    Posting --> Account : references
    Posting --> Amount : optional
    
    Amount --> Quantity : contains
    Amount --> Commodity : contains
    Amount --> Annotation : optional
    
    Directive --> WordDirective : type
    Directive --> CharDirective : type
    
    class Journal {
        collection of items
    }
    class JournalItem {
        directive, xact, whitespace
    }
    class Xact {
        date
        status
        payee
        note
    }
    class Posting {
        account
        amount
        note
    }
    class Account {
        account name
    }
    class Amount {
        quantity
        commodity
    }
```

Sources: [doc/grammar.y:42-46](), [doc/grammar.y:110-112](), [doc/grammar.y:114-128](), [doc/grammar.y:195-201]()

### Key Elements of the Journal Grammar

The grammar defines several important structures that editors need to recognize:

1. **Journal**: A collection of directives and transactions
2. **Transactions (xacts)**: The atomic units of accounting 
3. **Postings**: Movements of commodities between accounts
4. **Accounts**: Financial categories (e.g., Assets, Liabilities, Expenses)
5. **Amounts**: Quantities of commodities
6. **Directives**: Special commands that affect journal processing
7. **Annotations**: Additional information attached to amounts

Understanding this grammar allows editors to provide context-aware features like:

- Syntax highlighting for different elements
- Auto-completion for account names
- Validation of transaction structure
- Automatic formatting of journal entries

Sources: [doc/grammar.y:1-221]()

## Editor-Specific Integration

### Emacs Integration

The most comprehensive integration is with Emacs, facilitated by:

1. The `emacs` command in Ledger, which outputs data in Lisp format
2. Emacs's ledger-mode, which provides a specialized interface for Ledger

The Emacs integration can:
- Execute Ledger commands directly from Emacs
- Display structured reports within Emacs buffers  
- Provide auto-completion for account names
- Balance checking for transactions
- Syntax highlighting for journal files

Sources: [doc/ledger.1:112-116]()

## Implementing Editor Integration

Editors can integrate with Ledger by:

1. **Syntax Highlighting**: Using the grammar to recognize and highlight journal elements
2. **Command Execution**: Running Ledger commands and parsing the results
3. **Expression Validation**: Using pre-commands to validate expressions
4. **Structured Data Access**: Using the `emacs` command for structured data access

The combination of these features enables a seamless workflow where users can edit journal files, run reports, and analyze their financial data all within their text editor.

Sources: [doc/ledger.1:112-116](), [src/precmd.cc:86-207](), [doc/grammar.y:1-221]()

## Conclusion

Ledger's editor integration features enable a more interactive and user-friendly experience when working with journal files. By providing specialized commands and a formal grammar, Ledger allows text editors to become powerful financial management environments.

For more information about Ledger's command-line interface, see [Command-Line Interface](#1.2).