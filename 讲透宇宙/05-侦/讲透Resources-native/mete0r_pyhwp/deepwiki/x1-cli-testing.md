<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page CLI Testing · fetched 2026-11-16 -->

# CLI Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildout.cfg](buildout.cfg)
- [misc/test-cli.in](misc/test-cli.in)
- [misc/test-cli.py](misc/test-cli.py)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document covers the command-line interface (CLI) testing infrastructure in pyhwp. CLI testing validates the behavior of user-facing command-line tools such as `hwp5proc`, `hwp5odt`, `hwp5html`, and `hwp5txt` through automated shell-based test execution.

For information about testing other components, see:
- Unit testing of Python modules: [7.4.1](#7.4.1)
- XSLT stylesheet testing: [7.4.3](#7.4.3)
- Multi-environment test orchestration: [7.4.4](#7.4.4)

## CLI Testing Architecture

The CLI testing system uses the `clitest` utility to execute shell-based test scenarios defined in `hwp5_cli_tests.sh`. This approach validates the end-to-end behavior of command-line tools as users would interact with them.

```mermaid
graph TB
    subgraph "Test Orchestration"
        TOX["tox testenv"]
        TOXINI["tox.ini.in:18"]
    end
    
    subgraph "Test Execution Wrapper"
        TESTCLIPY["misc/test-cli.py"]
        SHCHECK["Check /bin/sh exists"]
        SYSTEMCALL["os.system()"]
    end
    
    subgraph "Test Definition"
        TESTSUITE["pyhwp-tests/hwp5_cli_tests.sh"]
        TESTCASES["Shell Test Cases"]
    end
    
    subgraph "CLI Testing Tool"
        CLITEST["clitest tool<br/>v0.3.0"]
        SHELLEXEC["Execute Commands"]
        VALIDATE["Validate Output"]
    end
    
    subgraph "Command-Line Tools Under Test"
        HWP5PROC["hwp5proc"]
        HWP5ODT["hwp5odt"]
        HWP5HTML["hwp5html"]
        HWP5TXT["hwp5txt"]
        OTHER["Other CLI Tools"]
    end
    
    TOX --> TOXINI
    TOXINI --> TESTCLIPY
    TESTCLIPY --> SHCHECK
    SHCHECK -->|"exists"| SYSTEMCALL
    SHCHECK -->|"missing"| SKIP["Skip Tests"]
    SYSTEMCALL --> TESTSUITE
    TESTSUITE --> CLITEST
    CLITEST --> SHELLEXEC
    SHELLEXEC --> HWP5PROC
    SHELLEXEC --> HWP5ODT
    SHELLEXEC --> HWP5HTML
    SHELLEXEC --> HWP5TXT
    SHELLEXEC --> OTHER
    SHELLEXEC --> VALIDATE
```

**Diagram: CLI Testing Execution Flow**

Sources: [tox.ini.in:18](), [misc/test-cli.py:1-31](), [buildout.cfg:14-19]()

## The clitest Tool

The pyhwp project uses `clitest` by Aurelio Jargas for CLI testing. This lightweight tool executes commands embedded in shell scripts and validates their output against expected results.

### clitest Integration

The `clitest` executable is downloaded and installed during buildout configuration:

| Component | Details |
|-----------|---------|
| **Tool** | clitest by aureliojargas |
| **Version** | 0.3.0 |
| **Source** | https://raw.githubusercontent.com/aureliojargas/clitest/0.3.0/clitest |
| **Installation Method** | hexagonit.recipe.download via buildout |
| **Destination** | `${buildout:bin-directory}` |
| **Permissions** | 0700 (executable) |
| **Download Mode** | download-only (single file) |

The buildout configuration specifies:

```
[clitest]
recipe = hexagonit.recipe.download
url = https://raw.githubusercontent.com/aureliojargas/clitest/0.3.0/clitest
download-only = true
mode = 0700
destination = ${buildout:bin-directory}
```

This ensures the `clitest` tool is available in the buildout bin directory for test execution.

Sources: [buildout.cfg:14-19]()

## Test Suite Structure

### Test Definition File

CLI test cases are defined in `pyhwp-tests/hwp5_cli_tests.sh`. This shell script contains executable test scenarios that validate command-line tool behavior through actual invocations.

### Test Case Format

The `clitest` tool interprets special comment markers in shell scripts to define test cases:
- Commands to execute
- Expected output patterns
- Exit code validation
- Error message matching

Tests validate:
- Command syntax and argument parsing
- Output format correctness
- Error handling and error messages
- File I/O operations
- Format conversion accuracy
- Metadata extraction

### Commands Under Test

The test suite validates all major command-line tools:

| Tool | Primary Functions Tested |
|------|--------------------------|
| **hwp5proc** | Metadata extraction, stream operations, record parsing |
| **hwp5odt** | ODT/FODT conversion, style handling |
| **hwp5html** | HTML/XHTML generation, CSS output |
| **hwp5txt** | Plain text extraction |

Sources: [misc/test-cli.in:1-4](), [misc/test-cli.py:17-19]()

## Test Execution

### Python Wrapper Script

The `misc/test-cli.py` script provides platform-aware test execution:

```mermaid
graph TB
    START["test-cli.py main()"]
    LOGGING["logging.basicConfig(level=INFO)"]
    CHECKSH["os.path.exists('/bin/sh')"]
    SKIPTEST["Log warning<br/>Skip tests<br/>Return 0"]
    BUILDCMD["cmd = ['/bin/sh', shscript]"]
    EXECUTE["os.system(cmd)"]
    CHECKRET["ret == 0?"]
    SUCCESS["Return 0"]
    FAILURE["Raise SystemExit(-1)"]
    
    START --> LOGGING
    LOGGING --> CHECKSH
    CHECKSH -->|"Not Found"| SKIPTEST
    CHECKSH -->|"Found"| BUILDCMD
    BUILDCMD --> EXECUTE
    EXECUTE --> CHECKRET
    CHECKRET -->|"Yes"| SUCCESS
    CHECKRET -->|"No"| FAILURE
```

**Diagram: test-cli.py Execution Logic**

Key implementation details:

**Platform Compatibility Check:**
```python
if not os.path.exists('/bin/sh'):
    logger.warning('/bin/sh: not-found')
    logger.warning('skipping test-cli')
    return 0
```

This gracefully handles platforms without POSIX shell support (e.g., Windows).

**Test Script Location:**
```python
d = 'pyhwp-tests'
shscript = os.path.join(d, 'hwp5_cli_tests.sh')
```

**Shell Invocation:**
```python
cmd = ['/bin/sh', shscript]
cmd = ' '.join(cmd)
ret = os.system(cmd)
```

**Exit Code Handling:**
```python
if ret != 0:
    raise SystemExit(-1)
```

Sources: [misc/test-cli.py:1-31]()

### Buildout Script Template

The buildout system generates a wrapper script `misc/test-cli.in` that:
- Sets `PATH` to include buildout bin directory (where `clitest` is installed)
- Sources the test suite shell script

```
#!/bin/sh
PATH=${buildout:bin-directory}:$PATH
. ${buildout:directory}/pyhwp-tests/hwp5_cli_tests.sh
```

This ensures the test environment has access to both the `clitest` tool and the pyhwp command-line utilities.

Sources: [misc/test-cli.in:1-4]()

## Integration with Tox

### Tox Configuration

CLI tests execute as part of the tox test suite for each Python environment:

```
[testenv]
commands=
    ...
    {envpython} {toxinidir}/misc/test-cli.py
    ...
```

This placement in the tox command sequence ensures:
1. CLI tests run after unit tests complete
2. All dependencies are installed (`nose`, `coverage`, etc.)
3. The Python environment is properly configured
4. Tests execute in an isolated temporary directory

### Execution Order

```mermaid
graph LR
    CLEANUP["cleanup-pyc.py"]
    MKDIR["mkdir.py"]
    INSTALLDEPS["Install Dependencies"]
    UNITTEST["Unit Tests<br/>nosetests"]
    CLITEST["CLI Tests<br/>test-cli.py"]
    XSLTTEST["XSLT Tests<br/>xsltest"]
    
    CLEANUP --> MKDIR
    MKDIR --> INSTALLDEPS
    INSTALLDEPS --> UNITTEST
    UNITTEST --> CLITEST
    CLITEST --> XSLTTEST
```

**Diagram: Tox Command Execution Sequence**

Sources: [tox.ini.in:1-21]()

## Development Workflow

### Running CLI Tests Manually

Developers can execute CLI tests independently:

**Option 1: Direct Python Execution**
```bash
python misc/test-cli.py
```

**Option 2: Through Buildout Script**
```bash
./bin/test-cli
```

**Option 3: Via Tox (Recommended)**
```bash
tox -e py38
```

### Test Output

The test execution provides:
- **Info-level logging** of test invocation
- **Exit code reporting** (0 for success, non-zero for failure)
- **Platform warnings** when `/bin/sh` is unavailable
- **Command output** from the shell script execution

Logging configuration in `test-cli.py`:

```python
logger = logging.getLogger('test-cli')
logging.basicConfig(level=logging.INFO)
```

Log messages during execution:
- `logger.info('running: %s', cmd)` - Command being executed
- `logger.info('exit with %d', ret)` - Exit code
- `logger.warning('/bin/sh: not-found')` - Platform compatibility warning

Sources: [misc/test-cli.py:1-31]()

## Platform Support

### Supported Platforms

CLI tests execute on POSIX-compliant platforms:
- Linux distributions
- macOS
- BSD variants
- Other Unix-like systems with `/bin/sh`

### Unsupported Platforms

Windows and other platforms without `/bin/sh` skip CLI tests:
- Tests log a warning but don't fail the build
- Exit code 0 allows tox to continue
- Other test types (unit, XSLT) still execute

This design ensures cross-platform compatibility while maintaining comprehensive testing on POSIX systems.

Sources: [misc/test-cli.py:12-15]()

## Continuous Integration

### Travis CI Integration

CLI tests execute automatically on Travis CI for each:
- Python version in the build matrix
- Commit and pull request
- Branch push

The `.travis.yml` configuration invokes tox, which includes CLI tests in its test suite. Since Travis CI provides Linux environments, `/bin/sh` is available and tests execute normally.

### Test Result Reporting

CLI test results contribute to the overall tox exit code:
- **Success (exit 0)**: All CLI commands behave as expected
- **Failure (exit -1)**: At least one CLI test failed or returned unexpected output

This ensures CI builds fail if command-line tool behavior regresses.

Sources: [tox.ini.in:18](), [misc/test-cli.py:24-26]()

## Summary

The CLI testing infrastructure provides:

| Feature | Implementation |
|---------|----------------|
| **Test Tool** | clitest v0.3.0 |
| **Test Definition** | pyhwp-tests/hwp5_cli_tests.sh |
| **Wrapper Script** | misc/test-cli.py |
| **Integration** | Tox testenv command |
| **Platform Support** | POSIX-compliant systems |
| **CI Execution** | Automatic via Travis CI |

This architecture ensures command-line tools maintain correct behavior across supported Python versions and platforms, validating the user-facing interface that most pyhwp users interact with.

---

