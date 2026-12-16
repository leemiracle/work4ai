<!-- source: DeepWiki mcp.deepwiki.com · repo beehive-lab/mambo · page 4 Plugin API · fetched 2026-11-16 -->

# Plugin Axpi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/helpers.c](api/helpers.c)
- [api/helpers.h](api/helpers.h)
- [api/internal.c](api/internal.c)
- [api/plugin_support.c](api/plugin_support.c)
- [api/plugin_support.h](api/plugin_support.h)
- [scanner_common.h](scanner_common.h)

</details>



## Purpose and Scope
The MAMBO plugin interface (`PLUGINS_NEW`) provides a dynamic binary instrumentation (DBI) framework for intercepting application execution, analyzing instructions, handling system calls and virtual memory operations, and emitting custom machine code into the DBM code cache. This page outlines the plugin architecture, context management, code emission helpers, and instruction analysis utilities. 

For deep technical details, refer to the child pages:
- [mambo_context and Callback Registration](#4.1)
- [Code Emission Helpers](#4.2)
- [Instruction Analysis Utilities](#4.3)

Sources: `api/plugin_support.h:21-51`, `api/plugin_support.c:34-118`

---

## 1. Plugin Architecture and Context Management
Plugins are initialized via `mambo_register_plugin()`, which allocates an entry in `global_data.plugins` and returns a `mambo_context` struct `[api/plugin_support.c:37-49]()`. The `mambo_context` structure encapsulates thread metadata, event types (`mambo_cb_idx`), and operation-specific contexts such as `struct code_ctx`, `struct syscall_ctx`, and `struct vm_ctx` `[api/plugin_support.h:31-98]`.

Callbacks are registered using specific registration functions corresponding to `mambo_cb_idx` states (e.g., `mambo_register_pre_basic_block_cb`, `mambo_register_pre_syscall_cb`) `[api/plugin_support.h:152-215]`. During runtime execution, MAMBO delivers these callbacks via internal dispatchers like `mambo_deliver_callbacks` and `mambo_deliver_callbacks_code` `[api/internal.c:76-99]()`.

```mermaid
graph TD
  UserPlugin["User Plugin"] -->|Calls| mambo_register_plugin["mambo_register_plugin()"]
  mambo_register_plugin -->|Allocates| mambo_context["mambo_context"]
  UserPlugin -->|Registers CB| __mambo_register_cb["__mambo_register_cb()"]
  __mambo_register_cb -->|Stores in| global_data["global_data.plugins"]
  Engine["DBM Engine Scan/Dispatch"] -->|Triggers| mambo_deliver_callbacks_code["mambo_deliver_callbacks_code()"]
  mambo_deliver_callbacks_code -->|Invokes| RegisteredCallback["mambo_callback"]
```
*Figure 1: Plugin registration and callback invocation flow.*

For details, see [mambo_context and Callback Registration](#4.1).

Sources: `api/plugin_support.h:31-123`, `api/plugin_support.c:37-118`, `api/internal.c:28-99`

---

## 2. Code Emission Helpers
When writing instrumentation inside callbacks, plugins emit native instructions into the code cache using architecture-independent helper functions declared in `api/helpers.h` and implemented in `api/helpers.c`. These helpers abstract register pushing/popping (`emit_push`, `emit_pop`), constant loading (`emit_set_reg`), function calls (`emit_fcall`, `emit_safe_fcall`), arithmetic operations (`emit_add_sub`), and control flow branches (`emit_branch`, `emit_branch_cond`) `[api/helpers.h:41-71]()`.

```mermaid
graph TD
  PluginCallback["Plugin Callback"] -->|Calls API Helper| emit_fcall["emit_fcall()"]
  emit_fcall -->|Encodes ISA-specific inst| EncodeLayer["pie/ Encoder Layer"]
  EncodeLayer -->|Writes to Cache| code_ctx["ctx->code.write_p"]
```
*Figure 2: Code emission pipeline from plugin callbacks to the code cache.*

For details, see [Code Emission Helpers](#4.2).

Sources: `api/helpers.h:24-112`, `api/helpers.c:41-155`

---

## 3. Instruction Analysis Utilities
During instruction scanning (e.g., `PRE_INST_C` or `POST_INST_C` callbacks), plugins can inspect the current instruction context. MAMBO provides helper routines to query instruction properties, calculate memory addresses for load/store instructions (`mambo_calc_ld_st_addr`), determine operand widths, and decode branch targets `[api/helpers.h:55]`, `[api/plugin_support.c:184-231]`.

For details, see [Instruction Analysis Utilities](#4.3).

Sources: `api/plugin_support.h:31-51`, `api/plugin_support.c:184-231`, `api/helpers.h:55`

---

