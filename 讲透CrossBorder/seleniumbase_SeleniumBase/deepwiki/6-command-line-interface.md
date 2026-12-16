<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 6 Command-Line Interface · fetched 2026-11-17 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [help_docs/webdriver_installation.md](help_docs/webdriver_installation.md)
- [seleniumbase/console_scripts/ReadMe.md](seleniumbase/console_scripts/ReadMe.md)
- [seleniumbase/console_scripts/run.py](seleniumbase/console_scripts/run.py)
- [seleniumbase/console_scripts/sb_install.py](seleniumbase/console_scripts/sb_install.py)
- [seleniumbase/console_scripts/sb_mkchart.py](seleniumbase/console_scripts/sb_mkchart.py)
- [seleniumbase/console_scripts/sb_mkdir.py](seleniumbase/console_scripts/sb_mkdir.py)
- [seleniumbase/console_scripts/sb_mkfile.py](seleniumbase/console_scripts/sb_mkfile.py)
- [seleniumbase/console_scripts/sb_mkpres.py](seleniumbase/console_scripts/sb_mkpres.py)
- [seleniumbase/console_scripts/sb_mkrec.py](seleniumbase/console_scripts/sb_mkrec.py)
- [seleniumbase/console_scripts/sb_recorder.py](seleniumbase/console_scripts/sb_recorder.py)

</details>



The SeleniumBase Command-Line Interface (CLI) provides a comprehensive suite of utilities for managing webdrivers, scaffolding test projects, generating test code, and controlling test execution infrastructure. The CLI is accessible through two equivalent entry points: `seleniumbase` and `sbase` (abbreviated form), which dispatch to specialized command modules through a central routing mechanism.

For information about driver management, see [Driver Management Commands](#6.1). For project scaffolding and templates, see [Project and File Generation Commands](#6.2). For the integrated test recorder, see [Test Recording Commands](#6.3). For other utilities, see [Utility Commands](#6.4).

## CLI Architecture and Dispatcher Pattern

The CLI system uses a centralized dispatcher architecture where the `run.py` module routes commands to their respective implementation modules based on the command name.

### Entry Points and Command Flow

```mermaid
graph TB
    USER["User Terminal"]
    EP1["seleniumbase"]
    EP2["sbase"]
    DISP["run.py<br/>Main Dispatcher"]
    
    subgraph "Command Routing"
        PARSE["Argument Parser<br/>sys.argv analysis"]
        HELP["Help System<br/>show_*_usage()"]
        VALIDATE["Validation<br/>invalid_run_command()"]
    end
    
    subgraph "Command Modules"
        INSTALL["sb_install.py<br/>Driver downloads"]
        MKDIR["sb_mkdir.py<br/>Project scaffolding"]
        MKFILE["sb_mkfile.py<br/>Test generation"]
        MKREC["sb_mkrec.py<br/>Recorder generation"]
        RECORDER["sb_recorder.py<br/>Recorder App"]
        TRANS["translator.py<br/>Language conversion"]
        OTHER["Other modules..."]
    end
    
    USER --> EP1
    USER --> EP2
    EP1 --> DISP
    EP2 --> DISP
    
    DISP --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> HELP
    
    PARSE -->|"get/install"| INSTALL
    PARSE -->|"mkdir"| MKDIR
    PARSE -->|"mkfile"| MKFILE
    PARSE -->|"mkrec/codegen"| MKREC
    PARSE -->|"recorder"| RECORDER
    PARSE -->|"translate"| TRANS
    PARSE -->|"methods/options/etc"| OTHER
```

Sources: [seleniumbase/console_scripts/run.py:1-40](), [seleniumbase/console_scripts/ReadMe.md:1-49]()

### Dispatcher Implementation

The dispatcher in `run.py` operates through a main entry point that examines `sys.argv` to determine which command to execute. When no valid command is provided or `--help` is requested, it displays the full command listing via `show_basic_usage()`.

```mermaid
graph LR
    START["run.py main()"]
    CHECK{"Command<br/>recognized?"}
    LOGO["show_basic_usage()<br/>Display logo + commands"]
    ROUTE["Route to<br/>command module"]
    HELP["show_*_usage()<br/>Command-specific help"]
    
    START --> CHECK
    CHECK -->|"No / --help"| LOGO
    CHECK -->|"Valid command"| ROUTE
    CHECK -->|"help [CMD]"| HELP
    
    LOGO --> EXIT["System exit"]
    ROUTE --> EXEC["Execute command"]
    HELP --> EXIT
```

Sources: [seleniumbase/console_scripts/run.py:50-128]()

## Command Categories and Organization

The CLI commands are organized into functional categories based on their purpose within the test automation workflow.

### Command Category Structure

| Category | Commands | Primary Purpose |
|----------|----------|----------------|
| **Driver Management** | `get`, `install` | Download and manage webdrivers (`chromedriver`, `geckodriver`, `edgedriver`, `cft`, `chs`) |
| **Project Setup** | `mkdir` | Create new test project directories with configuration files and boilerplate |
| **Test Generation** | `mkfile`, `mkrec`, `codegen`, `recorder`, `record` | Generate test files from templates or browser recordings |
| **Code Transformation** | `translate`, `convert`, `extract-objects`, `inject-objects`, `objectify`, `revert-objects` | Convert test code between languages and patterns |
| **Utilities** | `methods`, `options`, `behave-options`, `print` | Display reference information and syntax-highlighted code |
| **Presentation** | `mkpres`, `mkchart` | Generate presentation and chart test files |
| **Security** | `encrypt`, `obfuscate`, `decrypt`, `unobfuscate` | Password encryption/decryption tools |
| **Test Execution** | `commander`, `gui`, `behave-gui`, `caseplans` | GUI interfaces for test selection and execution |
| **Infrastructure** | `proxy`, `download server`, `grid-hub`, `grid-node` | Network proxy and Selenium Grid management |

Sources: [seleniumbase/console_scripts/ReadMe.md:15-49](), [seleniumbase/console_scripts/run.py:64-102]()

## Common CLI Patterns

All CLI command modules follow consistent patterns for argument processing, validation, and user feedback.

### Standard Command Structure

```mermaid
graph TD
    ENTRY["Command module main()"]
    PARSE["Parse sys.argv<br/>Extract arguments"]
    VALID{"Arguments<br/>valid?"}
    HELP["invalid_run_command()<br/>Show usage"]
    EXEC["Execute command<br/>logic"]
    COLOR["Apply colorama<br/>formatting"]
    OUT["Output results"]
    
    ENTRY --> PARSE
    PARSE --> VALID
    VALID -->|"No"| HELP
    VALID -->|"Yes"| EXEC
    HELP --> EXIT["sys.exit()"]
    EXEC --> COLOR
    COLOR --> OUT
```

Sources: [seleniumbase/console_scripts/sb_install.py:79-116](), [seleniumbase/console_scripts/sb_mkfile.py:49-90](), [seleniumbase/console_scripts/sb_mkdir.py:28-50]()

### Help System Implementation

Every command provides context-sensitive help through an `invalid_run_command()` function that displays usage syntax, available options, and examples. The help is triggered by invalid arguments, explicit help requests (`-h`, `--help`), or missing required parameters.

Sources: [seleniumbase/console_scripts/sb_mkfile.py:48-89](), [seleniumbase/console_scripts/sb_mkdir.py:27-49](), [seleniumbase/console_scripts/sb_mkrec.py:38-62]()

## Command Summary

### Driver Management
Documented in [Driver Management Commands](#6.1), the `get` and `install` commands handle the retrieval of browser drivers to the `seleniumbase/drivers/` directory.
- **Key Files:** [seleniumbase/console_scripts/sb_install.py:1-38](), [help_docs/webdriver_installation.md:1-31]()

### Project and File Generation
Documented in [Project and File Generation Commands](#6.2), these commands scaffold projects (`mkdir`) and individual test files (`mkfile`).
- **mkdir:** Creates directories with `pytest.ini`, `requirements.txt`, and sample tests [seleniumbase/console_scripts/sb_mkdir.py:111-188]().
- **mkfile:** Generates boilerplate code for various syntax formats (BaseCase, pytest fixture, etc.) and languages [seleniumbase/console_scripts/sb_mkfile.py:1-42]().

### Test Recording
Documented in [Test Recording Commands](#6.3), these commands invoke the SeleniumBase Recorder to generate code from manual browser interactions.
- **mkrec/codegen:** Creates a new test file and launches the recorder [seleniumbase/console_scripts/sb_mkrec.py:1-31]().
- **recorder:** Launches the Desktop Recorder App [seleniumbase/console_scripts/sb_recorder.py:1-17]().

### Utility Commands
Documented in [Utility Commands](#6.4), these provide supporting features like proxy servers, translation, and grid management.
- **proxy:** Starts a basic proxy server [seleniumbase/console_scripts/run.py:35-36]().
- **translate:** Converts tests to other languages [seleniumbase/console_scripts/run.py:28]().
- **grid-hub/node:** Manages Selenium Grid infrastructure [seleniumbase/console_scripts/run.py:38-39]().

---

