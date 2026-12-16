<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · page 7 Development Tools · fetched 2026-11-17 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/mpremote.rst](docs/reference/mpremote.rst)
- [docs/reference/packages.rst](docs/reference/packages.rst)
- [docs/reference/pyboard.py.rst](docs/reference/pyboard.py.rst)
- [examples/network/http_server_simplistic.py](examples/network/http_server_simplistic.py)
- [ports/stm32/mboot/mboot.py](ports/stm32/mboot/mboot.py)
- [tools/mpremote/README.md](tools/mpremote/README.md)
- [tools/mpremote/mpremote/commands.py](tools/mpremote/mpremote/commands.py)
- [tools/mpremote/mpremote/console.py](tools/mpremote/mpremote/console.py)
- [tools/mpremote/mpremote/main.py](tools/mpremote/mpremote/main.py)
- [tools/mpremote/mpremote/mip.py](tools/mpremote/mpremote/mip.py)
- [tools/mpremote/mpremote/mp_errno.py](tools/mpremote/mpremote/mp_errno.py)
- [tools/mpremote/mpremote/repl.py](tools/mpremote/mpremote/repl.py)
- [tools/mpremote/mpremote/transport.py](tools/mpremote/mpremote/transport.py)
- [tools/mpremote/mpremote/transport_serial.py](tools/mpremote/mpremote/transport_serial.py)
- [tools/mpremote/tests/README.md](tools/mpremote/tests/README.md)
- [tools/mpremote/tests/_test_mount_readinto_array.py](tools/mpremote/tests/_test_mount_readinto_array.py)
- [tools/mpremote/tests/_test_mount_write_array.py](tools/mpremote/tests/_test_mount_write_array.py)
- [tools/mpremote/tests/run-mpremote-tests.sh](tools/mpremote/tests/run-mpremote-tests.sh)
- [tools/mpremote/tests/test_errno.sh](tools/mpremote/tests/test_errno.sh)
- [tools/mpremote/tests/test_eval_exec_run.sh](tools/mpremote/tests/test_eval_exec_run.sh)
- [tools/mpremote/tests/test_eval_exec_run.sh.exp](tools/mpremote/tests/test_eval_exec_run.sh.exp)
- [tools/mpremote/tests/test_filesystem.sh](tools/mpremote/tests/test_filesystem.sh)
- [tools/mpremote/tests/test_filesystem.sh.exp](tools/mpremote/tests/test_filesystem.sh.exp)
- [tools/mpremote/tests/test_fs_tree.sh](tools/mpremote/tests/test_fs_tree.sh)
- [tools/mpremote/tests/test_fs_tree.sh.exp](tools/mpremote/tests/test_fs_tree.sh.exp)
- [tools/mpremote/tests/test_mip_local_install.sh](tools/mpremote/tests/test_mip_local_install.sh)
- [tools/mpremote/tests/test_mip_local_install.sh.exp](tools/mpremote/tests/test_mip_local_install.sh.exp)
- [tools/mpremote/tests/test_mount.sh](tools/mpremote/tests/test_mount.sh)
- [tools/mpremote/tests/test_mount.sh.exp](tools/mpremote/tests/test_mount.sh.exp)
- [tools/mpremote/tests/test_recursive_cp.sh](tools/mpremote/tests/test_recursive_cp.sh)
- [tools/mpremote/tests/test_recursive_cp.sh.exp](tools/mpremote/tests/test_recursive_cp.sh.exp)
- [tools/mpremote/tests/test_resume.sh](tools/mpremote/tests/test_resume.sh)
- [tools/mpremote/tests/test_resume.sh.exp](tools/mpremote/tests/test_resume.sh.exp)
- [tools/mpremote/tests/test_unicode.sh](tools/mpremote/tests/test_unicode.sh)
- [tools/mpremote/tests/test_unicode.sh.exp](tools/mpremote/tests/test_unicode.sh.exp)
- [tools/pyboard.py](tools/pyboard.py)

</details>



This page documents the utilities and infrastructure provided by MicroPython for interacting with devices, managing code, testing, cross-compilation, and building documentation. These tools bridge the gap between host-side development and execution on target hardware.

As a parent page, this document provides a high-level overview. For detailed technical information, see the respective child pages:
- Remote Development Tools: [Remote Development Tools](#7.1)
- Testing and CI: [Testing and CI](#7.2)
- Cross-compilation and MPY Tools: [Cross-compilation and MPY Tools](#7.3)
- Documentation System: [Documentation System](#7.4)

```mermaid
graph TD
    subgraph "Development Tools Ecosystem"
        RemoteTools["Remote Development Tools"]
        TestTools["Testing and CI"]
        CrossCompTools["Cross-compilation and MPY Tools"]
        DocTools["Documentation System"]
    end
    
    RemoteTools -->|"mpremote / pyboard.py / mip"| Device["MicroPython Device"]
    TestTools -->|"run-tests.py / ci.sh"| TestExec["Test Suite & Quality Assurance"]
    CrossCompTools -->|"mpy-cross / mpy-tool.py"| Bytecode[".mpy Bytecode Files"]
    DocTools -->|"Sphinx / cpydiff"| Documentation["User & Reference Docs"]
```
Sources: [tools/pyboard.py:1-70,] [tools/mpremote/mpremote/main.py:1-45,] [tools/ci.sh:1-50]()

## Remote Development Tools

MicroPython offers robust host-side tools for communicating with connected devices over serial, network, or process channels (`tools/pyboard.py` and `tools/mpremote/mpremote/main.py`). These utilities handle raw REPL interactions, script execution, file management, and package installation via `mip` (`tools/mpremote/mpremote/mip.py`).

For complete details on device interaction, transport classes (`SerialTransport` in `tools/mpremote/mpremote/transport_serial.py`), mounting local directories, and package management, see [Remote Development Tools](#7.1).

```mermaid
graph TD
    subgraph "Remote Tools Space"
        PyboardScript["Pyboard Class\ntools/pyboard.py"]
        MPRemoteMain["mpremote Main Module\ntools/mpremote/mpremote/main.py"]
        MipModule["mip Package Installer\ntools/mpremote/mpremote/mip.py"]
    end
    
    PyboardScript -->|"Executes via Raw REPL"| TargetDevice["Target Device"]
    MPRemoteMain -->|"Manages Transports"| SerialTrans["SerialTransport\ntools/mpremote/mpremote/transport_serial.py"]
    MPRemoteMain -->|"Integrates"| MipModule
    MipModule -->|"Installs Packages"| TargetDevice
```
Sources: [tools/pyboard.py:28-68,] [tools/mpremote/mpremote/main.py:1-45,] [tools/mpremote/mpremote/mip.py:1-15,] [tools/mpremote/mpremote/transport_serial.py:49-65]()

## Testing and CI

Quality assurance in MicroPython relies on automated test suites and continuous integration pipelines. The primary test runner (`tests/run-tests.py`) discovers and executes tests against the Unix port, target hardware via `pyboard.py` / `mpremote`, or QEMU emulators. Additionally, `tools/ci.sh` coordinates build and test steps across all supported architectures within GitHub Actions workflows.

For detailed documentation on writing tests, running benchmarks, test wiring, and CI configurations, see [Testing and CI](#7.2).

```mermaid
graph TD
    subgraph "Testing & CI Space"
        CIScript["CI Script\ntools/ci.sh"]
        TestRunner["Test Runner\ntests/run-tests.py"]
        Workflows["GitHub Actions\n.github/workflows/"]
    end
    
    Workflows -->|"Invokes"| CIScript
    CIScript -->|"Executes Tests"| TestRunner
    TestRunner -->|"Runs Against"| UnixPort["Unix Port / Target Device"]
```
Sources: [tools/ci.sh:1-100,] [tests/run-tests.py:1-100]()

## Cross-compilation and MPY Tools

To optimize memory usage and execution speed on constrained hardware, MicroPython provides cross-compilation infrastructure. The `mpy-cross` compiler translates Python source files into compact bytecode files (`.mpy`), while utility scripts like `tools/mpy-tool.py` inspect, disassemble, and merge bytecode and native modules.

For examples of compiling native modules (`.mpy`), format versions, and tool usage, see [Cross-compilation and MPY Tools](#7.3).

```mermaid
graph TD
    subgraph "Cross-compilation Space"
        SourcePy["Python Source .py"]
        MPYCross["mpy-cross Compiler"]
        MPYTool["MPY Inspection Tool\ntools/mpy-tool.py"]
        MPYFile["Persistent Code .mpy"]
    end
    
    SourcePy -->|"Compiled by"| MPYCross
    MPYCross -->|"Produces"| MPYFile
    MPYFile -->|"Inspected by"| MPYTool
```
Sources: [tools/ci.sh:126-154,] [py/makeversionhdr.py:1-50]()

## Documentation System

MicroPython's documentation is built using Sphinx (`docs/`), providing comprehensive library references, quick reference guides, and port-specific documentation. The ecosystem also includes helper scripts for tracking CPython compatibility differences (`cpydiff`) and integrating package indices with `micropython-lib`.

For details on the Sphinx document layout, configuration, and writing documentation, see [Documentation System](#7.4).

```mermaid
graph TD
    subgraph "Documentation Space"
        SphinxDocs["Sphinx Documentation\ndocs/"]
        LibraryRef["Library Reference"]
        CpydiffGen["Cpydiff Generator"]
        MicropythonLib["micropython-lib Repository"]
    end
    
    SphinxDocs -->|"Includes"| LibraryRef
    SphinxDocs -->|"Generates"| CpydiffGen
    SphinxDocs -->|"References"| MicropythonLib
```
Sources: [docs/reference/packages.rst:1-50,] [docs/reference/mpremote.rst:1-40]()

---

