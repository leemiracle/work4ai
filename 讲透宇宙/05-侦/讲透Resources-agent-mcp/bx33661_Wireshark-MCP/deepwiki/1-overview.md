<!-- source: DeepWiki mcp.deepwiki.com · repo bx33661/Wireshark-MCP · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [pyproject.toml](pyproject.toml)
- [src/wireshark_mcp/__init__.py](src/wireshark_mcp/__init__.py)
- [uv.lock](uv.lock)

</details>



Wireshark MCP is a Model Context Protocol (MCP) server that provides a structured, high-level interface for AI assistants to perform network packet analysis using the Wireshark toolsuite. It bridges the gap between natural language queries and the complex command-line arguments of `tshark` and its associated utilities [README.md:40-42]().

The system allows users to interact with `.pcap` files using plain English, which the AI translates into specific tool calls—such as extracting DNS queries or detecting beaconing behavior—backed by real-time execution of Wireshark binaries [README.md:44-48]().

### System Purpose and Scope

Wireshark MCP exists to:
1.  **Lower the barrier to entry** for packet analysis by automating the selection of display filters and field names [README.md:95-96]().
2.  **Standardize AI interactions** with network data through a curated catalog of 51 specialized tools [README.md:81-83]().
3.  **Optimize context usage** by providing a tiered "profile" system (Full, Analysis, Core) to manage the token overhead of tool definitions [README.md:103-109]().
4.  **Ensure safety** by explicitly annotating tools as read-only or destructive (file-writing), allowing clients to enforce permission boundaries [README.md:123-124]().

### System Architecture Overview

The codebase is organized into three primary layers: the **Transport/Server Layer** (handling MCP protocol communication), the **Application/Registry Layer** (managing tool logic and profiles), and the **Client/Binary Layer** (interfacing with the OS-level Wireshark suite).

#### Code-to-System Mapping: End-to-End Flow

The following diagram illustrates how a user request flows from an MCP Client through the Python codebase to the underlying system binaries.

**User Request Execution Flow**
```mermaid
graph TD
    subgraph "MCP Client Space"
        A["MCP Client (e.g., Claude Desktop)"]
    end

    subgraph "Python Application Layer"
        B["wireshark_mcp.server:main"] -- "Initializes" --> C["WiresharkMCP (FastMCP)"]
        C -- "Uses" --> D["ToolRegistry"]
        D -- "Dispatches to" --> E["WiresharkSuiteClient (TSharkClient)"]
    end

    subgraph "Binary Layer"
        E -- "Spawns Async Subprocess" --> F["tshark"]
        E -- "Optional" --> G["capinfos / editcap / mergecap"]
    end

    A -- "JSON-RPC (stdio/sse)" --> B
```
Sources: [src/wireshark_mcp/server.py:53-53](), [README.md:42-42](), [README.md:97-97]()

### Key Subsystems

#### 1. The TShark Client Layer
This layer provides an asynchronous Python wrapper around the Wireshark command-line interface. It uses a mixin-based architecture to organize functionality across packet extraction, statistics, and file operations.
*   **Core Entity:** `WiresharkSuiteClient` (often aliased as `TSharkClient`).
*   **Key Features:** Path sandboxing, binary allowlisting, and an LRU result cache to minimize redundant subprocess calls.
*   **Details:** For more information, see [Architecture Overview](#1.2).

#### 2. MCP Server and Application Layer
The server utilizes the `mcp` Python SDK to expose tools, resources, and prompts to AI models. It manages the "Tool Profile" system, which determines the subset of tools advertised to the client based on the environment and performance needs.
*   **Core Entity:** `WiresharkMCP` (subclass of `FastMCP`).
*   **Key Features:** Dynamic tool registration via `ToolRegistry`, output truncation via `WIRESHARK_MCP_MAX_RESULT_CHARS`, and profile-based filtering (`full`, `analysis`, `core`).
*   **Details:** For more information, see [Architecture Overview](#1.2).

#### 3. Tool Catalog
The system exposes 51 tools categorized by their analytical purpose. This includes a polymorphic `wireshark_analyze_protocol` tool that handles 20+ different protocols (e.g., TLS, MQTT, Modbus) through specialized internal handlers.
*   **Categories:** Entry/Workflow, Packet Analysis, Data Extraction, Statistics, Security/Anomaly, Protocol Analysis, Forensics, and File Ops.
*   **Details:** See the functional breakdown in [README.md:83-93]().

#### Code-to-System Mapping: Component Relationships

This diagram maps the high-level subsystems to the specific Python modules and classes that implement them.

**System Component Mapping**
```mermaid
graph LR
    subgraph "Server Entry"
        S1["wireshark_mcp.server"]
    end

    subgraph "Registry & Profiles"
        R1["ToolRegistry"]
        R2["wireshark_mcp.profiles"]
    end

    subgraph "Analysis Engine"
        T1["WiresharkSuiteClient"]
        T2["_packets.py"]
        T3["_stats.py"]
        T4["_anomaly.py"]
    end

    S1 --> R1
    R1 --> R2
    R1 --> T1
    T1 -- "Inherits" --> T2
    T1 -- "Inherits" --> T3
    T1 -- "Inherits" --> T4
```
Sources: [pyproject.toml:53-53](), [README.md:81-95]()

### Installation and Environment
Wireshark MCP requires Python 3.10+ and a working installation of Wireshark/tshark on the system `PATH` [README.md:54-54](). It includes a CLI for automated configuration of various MCP clients and a diagnostic "doctor" tool to verify the environment.

*   **Entrypoints:** `wireshark-mcp install`, `wireshark-mcp doctor`, and `wireshark-mcp serve` [README.md:58-63]().
*   **Details:** For installation steps and client configuration, see [Getting Started](#1.1).

### Further Reading
*   [Getting Started](#1.1) — Detailed installation and CLI usage.
*   [Architecture Overview](#1.2) — Deep dive into the internal class hierarchy and execution lifecycle.

---

