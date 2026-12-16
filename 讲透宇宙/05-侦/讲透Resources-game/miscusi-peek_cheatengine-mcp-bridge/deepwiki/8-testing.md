<!-- source: DeepWiki mcp.deepwiki.com · repo miscusi-peek/cheatengine-mcp-bridge · page 8 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/requirements.txt](MCP_Server/requirements.txt)
- [MCP_Server/test_mcp.py](MCP_Server/test_mcp.py)

</details>



This page documents the standalone test suite for the MCP bridge: `MCP_Server/test_mcp.py`. It covers the wire-level test client, the test framework classes, the validator library, the full list of test categories, and how to run and interpret results.

This suite tests the Lua bridge directly over the named pipe — it does **not** go through the Python MCP server or an AI agent. For documentation of the Python server itself, see page [4](#4). For the Lua bridge being tested, see page [5](#5).

---

## Overview

`test_mcp.py` is a self-contained Python script that connects directly to the named pipe `\\.\pipe\CE_MCP_Bridge_v99` and exercises all command handlers registered in `ce_mcp_bridge.lua`. It validates not just success/failure but the correctness of returned data fields.

**What it tests:**
- All 43 MCP commands grouped into 9 categories
- Wire-protocol correctness (JSON-RPC 2.0 framing)
- Response field presence and type
- Data correctness (e.g., MZ header bytes, MD5 hash length, architecture values)
- Conditional DBVM tests that skip gracefully when the driver is absent

**What it requires:**
- Windows (uses `win32file`, `win32pipe` from `pywin32`)
- `ce_mcp_bridge.lua` loaded and running inside Cheat Engine
- A process attached to Cheat Engine

---

## Architecture: Test Client vs. Normal Client

The test client implements the same wire protocol as `mcp_cheatengine.py` but connects to the pipe independently. This lets the suite validate the Lua bridge in isolation.

**Diagram: Test client vs. production client pipe connection**

```mermaid
flowchart LR
    subgraph "Production Path"
        AI["AI Agent"]
        PY["mcp_cheatengine.py"]
        AI -->|"stdio JSON-RPC"| PY
    end

    subgraph "Test Path"
        TEST["test_mcp.py\nMCPTestClient"]
    end

    subgraph "Lua Bridge"
        PIPE["Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99"]
        LUA["ce_mcp_bridge.lua\ncommandHandlers"]
        PIPE --> LUA
    end

    PY -->|"length-prefixed JSON-RPC"| PIPE
    TEST -->|"same wire format"| PIPE
```

Sources: [MCP_Server/test_mcp.py:24-75]()

---

## Wire Protocol Used by the Test Client

`MCPTestClient` implements the same length-prefixed JSON-RPC 2.0 format used by the production Python server.

**Message format (send):**

```
[ 4-byte little-endian length ][ UTF-8 JSON payload ]
```

**JSON payload structure:**

```json
{
  "jsonrpc": "2.0",
  "method": "ping",
  "params": {},
  "id": 1
}
```

**Response structure:**

```json
{
  "jsonrpc": "2.0",
  "result": { "success": true, ... },
  "id": 1
}
```

The `send_command` method increments `self.request_id` for each call, packs the 4-byte header with `struct.pack('<I', len(data))`, writes header + payload in one `WriteFile` call, then reads the 4-byte response header followed by the response body.

Sources: [MCP_Server/test_mcp.py:51-71]()

---

## Core Classes

### `MCPTestClient`

Handles connection and message I/O to the named pipe.

| Method | Description |
|---|---|
| `connect()` | Opens `\\.\pipe\CE_MCP_Bridge_v99` using `win32file.CreateFile`. Returns `bool`. |
| `send_command(method, params)` | Serializes JSON-RPC, writes to pipe, reads and deserializes response. Returns the full response `dict`. |
| `close()` | Calls `win32file.CloseHandle` on the pipe handle. |

Sources: [MCP_Server/test_mcp.py:31-75]()

---

### `TestResult`

A simple namespace holding three string constants used as result tags.

| Constant | Value | Meaning |
|---|---|---|
| `PASSED` | `"PASSED"` | All validators returned `True` |
| `FAILED` | `"FAILED"` | Command error, protocol error, or at least one validator failed |
| `SKIPPED` | `"SKIPPED"` | `skip_reason` was set; no command was sent |

Sources: [MCP_Server/test_mcp.py:26-29]()

---

### `TestCase`

Represents one test. Constructed with a human-readable name, the command method name, optional params, a list of validator callables, and an optional `skip_reason`.

**Constructor parameters:**

| Parameter | Type | Purpose |
|---|---|---|
| `name` | `str` | Display label in output |
| `method` | `str` | JSON-RPC method name (e.g., `"ping"`) |
| `params` | `dict` | Parameters sent with the command |
| `validators` | `list[Callable]` | Ordered list of validator factory results |
| `skip_reason` | `str \| None` | If set, test is skipped without sending |

**`run(client)` logic:**

```mermaid
flowchart TD
    A["run(client) called"]
    B{"skip_reason set?"}
    C["Mark SKIPPED, return"]
    D["client.send_command(method, params)"]
    E{"protocol-level\nerror in response?"}
    F["Mark FAILED (protocol error)"]
    G{"response.success == False?"}
    H["Mark FAILED (command error)"]
    I["Run each validator(response)"]
    J{"Any validator\nreturned False?"}
    K["Mark FAILED, list errors"]
    L["Mark PASSED"]

    A --> B
    B -->|"yes"| C
    B -->|"no"| D
    D --> E
    E -->|"yes"| F
    E -->|"no"| G
    G -->|"yes"| H
    G -->|"no"| I
    I --> J
    J -->|"yes"| K
    J -->|"no"| L
```

Sources: [MCP_Server/test_mcp.py:108-185]()

---

## Validator Functions

Validators are factory functions that each return a `(bool, str)` tuple-returning callable. They are passed the parsed `result` dict from the response.

**Diagram: Validator factory → callable → (valid, message)**

```mermaid
flowchart LR
    subgraph "Factory call (test definition time)"
        F1["has_field(\"version\", str)"]
        F2["field_equals(\"success\", True)"]
        F3["field_in_range(\"size\", 1, 15)"]
        F4["field_is_hex_address(\"address\")"]
        F5["array_not_empty(\"modules\")"]
        F6["mz_header_check()"]
        F7["arch_is_valid()"]
        F8["version_check(\"11.4\")"]
    end

    subgraph "Callable returned"
        V["validator(response_dict)\nreturns (bool, str)"]
    end

    F1 --> V
    F2 --> V
    F3 --> V
    F4 --> V
    F5 --> V
    F6 --> V
    F7 --> V
    F8 --> V
```

### Validator Reference

| Factory | What it checks |
|---|---|
| `has_field(field, field_type?)` | Field exists in response; optionally checks `isinstance(value, field_type)` |
| `field_equals(field, expected)` | `response[field] == expected` |
| `field_in_range(field, min_val, max_val)` | Numeric field satisfies `min_val <= value <= max_val` |
| `field_is_hex_address(field)` | Field is a string starting with `0x` that parses as hex |
| `array_not_empty(field)` | Field is a `list` with at least one element |
| `array_min_length(field, min_len)` | Field is a `list` with `len >= min_len` |
| `bytes_match_pattern(bytes_field, data_field)` | `bytes` array equals byte values parsed from a hex string like `"4D 5A 90 00"` |
| `mz_header_check()` | First two bytes of `response["bytes"]` are `0x4D, 0x5A` (`MZ`) |
| `arch_is_valid()` | `response["arch"]` is `"x86"` or `"x64"` |
| `version_check(expected_prefix)` | `response["version"]` starts with the given prefix |

Lambda validators are also used inline for one-off checks (e.g., verifying MD5 hash length is exactly 32 characters).

Sources: [MCP_Server/test_mcp.py:192-302]()

---

## Test Categories

The `main()` function runs tests in 9 sequential categories. Earlier categories inform the address values used in later ones — in particular, the module base address is resolved from `enum_modules` before memory reading tests run, and the entry point is resolved from the PE header before disassembly tests run.

**Diagram: Test execution flow and data dependencies**

```mermaid
flowchart TD
    subgraph "Category 1: Basic & Utility"
        C1["ping\nget_process_info\nevaluate_lua (x3)"]
    end

    subgraph "Category 2: Memory Scanning"
        C2["scan_all\nget_scan_results\naob_scan\nsearch_string"]
    end

    subgraph "Address Resolution"
        AR["enum_modules\n→ module_base\nread_integer(+0x3C, +0x28)\n→ entry_point"]
    end

    subgraph "Category 3: Memory Reading"
        C3["read_memory\nread_integer (byte/word/dword)\nread_string"]
    end

    subgraph "Category 4: Disassembly & Analysis"
        C4["disassemble\nget_instruction_info\nfind_function_boundaries\nanalyze_function"]
    end

    subgraph "Category 5: Reference Finding"
        C5["find_references\nfind_call_references"]
    end

    subgraph "Category 6: Breakpoints"
        C6["list_breakpoints\nclear_all_breakpoints"]
    end

    subgraph "Category 7: Modules"
        C7["enum_modules\nget_symbol_address\nget_memory_regions"]
    end

    subgraph "Category 8: High-Level"
        C8["get_thread_list\nenum_memory_regions_full\ndissect_structure\nread_pointer_chain\nauto_assemble\nget_rtti_classname\nget_address_info\nchecksum_memory\ngenerate_signature (SKIPPED)"]
    end

    subgraph "Category 9: DBVM"
        C9["get_physical_address\nstart_dbvm_watch (conditional)\nstop_dbvm_watch (conditional)"]
    end

    C1 --> AR
    C2 --> AR
    AR -->|"module_base"| C3
    AR -->|"entry_point"| C4
    AR -->|"entry_point"| C5
    C4 --> C5
    C5 --> C6
    C6 --> C7
    C7 --> C8
    C8 --> C9
```

Sources: [MCP_Server/test_mcp.py:309-896]()

---

### Category Detail Table

| # | Category | Tests | Notable Validators |
|---|---|---|---|
| 1 | Basic & Utility | `ping`, `get_process_info`, `evaluate_lua` (×3) | `version_check("11.4")`, exact result `"4"` for `2+2`, `"true"/"false"` for `targetIs64Bit()` |
| 2 | Memory Scanning | `scan_all`, `get_scan_results`, `aob_scan`, `search_string` | `field_in_range("count", 1, 100000000)`, `array_not_empty("results")` |
| 3 | Memory Reading | `read_memory`, `read_integer` (byte/word/dword), `read_string` | `mz_header_check()`, `field_equals("value", 0x4D)`, `bytes_match_pattern` |
| 4 | Disassembly & Analysis | `disassemble`, `get_instruction_info`, `find_function_boundaries`, `analyze_function` | `field_in_range("size", 1, 15)`, each instruction has `address`/`bytes`/`instruction` |
| 5 | Reference Finding | `find_references`, `find_call_references` | `arch_is_valid()`, `has_field("references", list)` |
| 6 | Breakpoints | `list_breakpoints`, `clear_all_breakpoints` | `has_field("breakpoints", list)`, `has_field("removed", int)` |
| 7 | Modules | `enum_modules`, `get_symbol_address`, `get_memory_regions` | `has_field("modules", list)`, `has_field("regions", list)` |
| 8 | High-Level | `get_thread_list`, `enum_memory_regions_full`, `dissect_structure`, `read_pointer_chain`, `auto_assemble`, `get_rtti_classname`, `get_address_info`, `checksum_memory`, `generate_signature` | MD5 is 32 chars, `field_is_hex_address("final_address")`, `has_field("found", bool)` |
| 9 | DBVM | `get_physical_address`, `start_dbvm_watch`, `stop_dbvm_watch` | `"physical_address"` present on success; DBVM tests skip if `get_physical_address` fails |

Sources: [MCP_Server/test_mcp.py:319-897]()

---

## Skipped Tests and Conditional Execution

Two mechanisms produce `SKIPPED` results:

1. **Static skip** — `generate_signature` is always skipped because `getUniqueAOB()` in the Lua bridge scans all memory and can block for several minutes. Its `TestCase` is constructed with `skip_reason="getUniqueAOB scans all memory (blocking, can take minutes)"`. [MCP_Server/test_mcp.py:807-811]()

2. **Dynamic skip** — DBVM watch tests (`start_dbvm_watch`, `stop_dbvm_watch`) are skipped if `get_physical_address` fails. The result of that test determines whether `dbvm_available` is `True`, and the two watch `TestCase` objects are constructed with either live validators or a `skip_reason` accordingly. [MCP_Server/test_mcp.py:843-896]()

When DBVM is present, `stop_dbvm_watch` is always executed regardless of whether `start_dbvm_watch` passed, to ensure cleanup. [MCP_Server/test_mcp.py:869-878]()

---

## Address Resolution Strategy

Rather than using hardcoded addresses, the test suite resolves real addresses at runtime:

1. **`module_base`**: Calls `enum_modules` and takes the address of the first module returned. Falls back to `0x400000` if no modules are found. [MCP_Server/test_mcp.py:452-468]()

2. **`entry_point`**: Reads the PE header to find the true code entry point:
   - Read `dword` at `module_base + 0x3C` → `pe_offset`
   - Read `dword` at `module_base + pe_offset + 0x28` → `entry_rva`
   - `entry_point = module_base + entry_rva`
   - Falls back to `module_base + 0x1000` if PE parsing fails. [MCP_Server/test_mcp.py:556-569]()

This ensures disassembly and analysis tests operate on actual executable code rather than PE header data, which is not valid x86/x64.

---

## Running the Tests

**Prerequisites:**
- Cheat Engine is open with `ce_mcp_bridge.lua` loaded (Execute Script → Run)
- A target process is attached in Cheat Engine
- Python environment with `pywin32 >= 306` installed

**Command:**

```
python MCP_Server/test_mcp.py
```

The script exits with code `0` if all non-skipped tests pass, or `1` if any test fails. [MCP_Server/test_mcp.py:958-960]()

---

## Reading the Output

Each test prints a separator block showing its name, the (truncated) response JSON, and its result symbol.

| Symbol | Meaning |
|---|---|
| `✓ PASSED` | All validators passed |
| `✗ FAILED` | Protocol error, command error, or validator failure |
| `⊘ SKIPPED` | `skip_reason` was set |

Validation failures print each failed validator's message prefixed with `- `.

The summary at the end groups results by category:

```
Basic & Utility: 5/5 passed
Scanning: 4/4 passed
Memory Reading: 5/5 passed
Disassembly: 4/4 passed
References: 2/2 passed
Breakpoints: 2/2 passed
Modules: 3/3 passed
High-Level: 8/9 passed (1 skipped)
DBVM: 1/3 passed (2 skipped)

TOTAL: 34 passed, 0 failed, 3 skipped (of 37)
PASS RATE: 100% (excluding skipped)
```

The final line is one of three outcomes based on the `failed` count: `🎉 ALL TESTS PASSED`, `✅ MOSTLY PASSED` (1–2 failures), or `⚠ N test(s) failed`. [MCP_Server/test_mcp.py:900-952]()

---

## Helper Utilities

Three standalone validation helper functions are defined outside the validator factory system for use in custom inline lambdas:

| Function | Signature | Purpose |
|---|---|---|
| `validate_hex_address` | `(value: str) -> bool` | Checks `0x` prefix and parsability as hex |
| `validate_bytes_match_data` | `(bytes_array: list, data_string: str) -> bool` | Parses space-separated hex string and compares element-by-element |
| `validate_integer_in_range` | `(value: int, min_val: int, max_val: int) -> bool` | Bounds check with `isinstance` guard |

Sources: [MCP_Server/test_mcp.py:82-101]()

---

