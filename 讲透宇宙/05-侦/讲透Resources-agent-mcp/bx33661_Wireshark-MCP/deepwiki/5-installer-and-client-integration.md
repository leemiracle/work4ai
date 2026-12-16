<!-- source: DeepWiki mcp.deepwiki.com · repo bx33661/Wireshark-MCP · page 5 Installer and Client Integration · fetched 2026-11-16 -->

# Installer and Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wireshark_mcp/installer/__init__.py](src/wireshark_mcp/installer/__init__.py)
- [src/wireshark_mcp/installer/_clients.py](src/wireshark_mcp/installer/_clients.py)
- [src/wireshark_mcp/installer/_doctor.py](src/wireshark_mcp/installer/_doctor.py)
- [src/wireshark_mcp/installer/_orchestrator.py](src/wireshark_mcp/installer/_orchestrator.py)
- [src/wireshark_mcp/installer/_writer.py](src/wireshark_mcp/installer/_writer.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_files.py](tests/test_files.py)
- [tests/test_installer.py](tests/test_installer.py)

</details>



The `wireshark_mcp.installer` subsystem provides an automated pipeline for integrating the Wireshark MCP server with various AI clients (e.g., Claude Desktop, Cursor, VS Code). It handles platform-specific path detection, configuration generation, and diagnostic health checks to ensure the `tshark` toolchain is correctly exposed to the Model Context Protocol (MCP) ecosystem.

### System Overview

The installer is orchestrated by `install_mcp_servers` [src/wireshark_mcp/installer/_orchestrator.py:25-37](), which manages the lifecycle of client configurations. It leverages a registry of known MCP clients to detect existing installations and write the necessary server connection parameters (command, arguments, and environment variables).

#### Integration Workflow
The following diagram illustrates the relationship between the CLI entry point, the detection logic, and the final configuration of MCP clients.

**Installer Dispatch Logic**
```mermaid
graph TD
    CLI["CLI (wireshark-mcp)"] -- "run_install()" --> ORCH["_orchestrator.py"]
    ORCH -- "get_client_configs()" --> REG["_clients.py (Registry)"]
    ORCH -- "generate_mcp_config()" --> GEN["_config_gen.py"]
    ORCH -- "print_install_doctor()" --> DOC["_doctor.py"]
    
    GEN -- "detect tools" --> DET["_detection.py"]
    ORCH -- "Atomic Write" --> WRITER["_writer.py"]
    
    WRITER -- "Update" --> Claude["Claude Desktop Config"]
    WRITER -- "Update" --> IDEs["IDE Configs (Cursor/VSCode/Zed)"]
```
Sources: [src/wireshark_mcp/installer/_orchestrator.py:1-22](), [src/wireshark_mcp/installer/_clients.py:1-10]()

---

### Client Registry and Configuration Writing

The system supports a wide array of MCP-compatible clients by mapping them to specific filesystem paths based on the host operating system (`darwin`, `linux`, `win32`).

- **Detection**: The `get_client_configs` function [src/wireshark_mcp/installer/_clients.py:20-21]() returns a dictionary of client names and their expected configuration file locations.
- **Nesting Logic**: Different clients use different JSON structures. For example, VS Code and Zed use a nested `{"mcp": {"servers": ...}}` structure, while Claude Desktop uses a flat `mcpServers` key [src/wireshark_mcp/installer/_writer.py:57-82]().
- **Atomic Operations**: To prevent configuration corruption, the `_write_json_config` [src/wireshark_mcp/installer/_writer.py:30-42]() and `_write_text_config` functions perform atomic writes using temporary files and `os.replace`.

For details on supported clients and path mapping, see [Client Registry and Configuration Writing](#5.1).

**Sources:** [src/wireshark_mcp/installer/_clients.py:11-15](), [src/wireshark_mcp/installer/_writer.py:30-42]()

---

### Doctor Diagnostics

The "Doctor" tool provides a comprehensive health check for the environment. It is invoked via `wireshark-mcp doctor` and executed by `print_install_doctor` [src/wireshark_mcp/installer/_doctor.py:52-54]().

- **Toolchain Verification**: It checks for the presence of required binaries (`tshark`), recommended binaries (`capinfos`, `mergecap`), and optional tools (`editcap`, `dumpcap`, `text2pcap`) [src/wireshark_mcp/installer/_doctor.py:65-74]().
- **Environment Variables**: It reports on the status of variables like `WIRESHARK_MCP_TSHARK_PATH` which can be used to override default binary detection.
- **Client Status**: It provides a summary of which MCP clients are currently "Configured", "Detected", or "Missing" [src/wireshark_mcp/installer/_doctor.py:85-94]().

For details on diagnostic checks and output formats, see [Doctor Diagnostics](#5.2).

**Sources:** [src/wireshark_mcp/installer/_doctor.py:18-49](), [src/wireshark_mcp/installer/_detection.py:14-24]()

---

### Configuration Generation

The `generate_mcp_config` function [src/wireshark_mcp/installer/_config_gen.py:13]() (referenced in [src/wireshark_mcp/installer/__init__.py:13]()) creates the standard JSON object required by most MCP clients.

| Field | Description | Source |
| :--- | :--- | :--- |
| `command` | The absolute path to the Python executable. | `_get_python_executable` |
| `args` | List containing `["-u", "-m", "wireshark_mcp.server"]`. | `generate_mcp_config` |
| `env` | Dictionary containing `PATH` and toolchain overrides. | `_collect_runtime_env` |

**Code Entity Mapping**
```mermaid
classDiagram
    class InstallerOrchestrator {
        +install_mcp_servers()
        +run_install()
    }
    class ConfigGenerator {
        +generate_mcp_config()
        +SERVER_NAME
    }
    class Doctor {
        +print_install_doctor()
        +_build_doctor_payload()
    }
    class Writer {
        +_write_json_config()
        +_get_mcp_servers_dict()
    }
    
    InstallerOrchestrator --> ConfigGenerator : "creates entry"
    InstallerOrchestrator --> Writer : "persists config"
    InstallerOrchestrator --> Doctor : "diagnoses"
```
Sources: [src/wireshark_mcp/installer/_orchestrator.py:25-156](), [src/wireshark_mcp/installer/_config_gen.py:9-14](), [src/wireshark_mcp/installer/_doctor.py:18-54]()

---

