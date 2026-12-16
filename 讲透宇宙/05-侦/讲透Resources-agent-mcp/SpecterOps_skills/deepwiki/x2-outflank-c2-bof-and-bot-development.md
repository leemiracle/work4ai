<!-- source: DeepWiki mcp.deepwiki.com · repo SpecterOps/skills · extra page Outflank C2 BOF and Bot Development · fetched 2026-11-16 -->

# Outflank C2 BOF and Bot Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-examples.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-examples.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md)
- [plugins/c2-outflankc2/skills/oc2-bot-development/SKILL.md](plugins/c2-outflankc2/skills/oc2-bot-development/SKILL.md)
- [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md](plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md)
- [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md](plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md)

</details>



## Purpose and Scope

This page provides a deep technical dive into Outflank C2 (OC2) Beacon Object File (BOF) script development, event-driven bot creation, runtime APIs, and the evolution of the OC2 Software Development Kit (SDK) architecture from Version 2 to Version 3. It details wrapper packaging, lifecycle hooks, argument serialization (TLV encoding and `bof_pack`), manifest configurations, artifact management, and bot automation subsystems.

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:1-40](), [plugins/c2-outflankc2/skills/oc2-bot-development/SKILL.md:1-27]()

---

## 1. OC2 BOF Script Architecture Overview

Outflank C2 Python wrappers expose compiled Beacon Object Files as command primitives inside the OC2 server framework. OC2 wrapper development spans two distinct major versions:
- **Version 2**: Relies on the legacy `BaseBOFTask` class framework, scanning local directories (`shared/bofs`) for `*_bof.s1.py` scripts and managing execution hooks internally [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:18](), [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:1-24]().
- **Version 3**: Implements an asynchronous, application-based command provider architecture utilizing `oc2_sdk_python`, the `@command` decorator, structured manifest definitions (`manifest.json`), and explicit REST artifact interactions (`upsert_artifact`, `schedule_task`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:19](), [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:1-81]().

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:1-40]()

---

## 2. Version 2 BOF Architecture (`BaseBOFTask`)

### Packaging and Discovery

Version 2 BOF wrappers are discovered by scanning the `shared/bofs` directory structure for files adhering to the `_bof.s1.py` naming convention (e.g., `sample_bof.s1.py`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:1-8](). A command named `sample` automatically resolves architecture-specific object files such as `sample.x86.o`, `sample.x64.o`, or `sample.arm64.o` from the task base path [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:1-8](). 

### Lifecycle Hooks and Execution Flow

The `BaseBOFTask` base class executes validation and encoding hooks in a strict, predefined sequence:

```mermaid
graph TD
    A["split_arguments"] --> B["rewrite_arguments"]
    B --> C["validate_arguments"]
    C --> D["validate_binary_content"]
    D --> E["validate_files"]
    E --> F["_encode_arguments_bof"]
    F --> G["BaseBOFTask.run"]
    G --> H["exec_bof"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
        G
        H
    end
```
*Figure 1: Version 2 `BaseBOFTask` execution and hook pipeline.*

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-24]()

| Hook Method | Purpose |
|---|---|
| `split_arguments()` | Customizes tokenization or preserves single paths [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-13]() |
| `rewrite_arguments()` | Normalizes operator input prior to validation [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-14]() |
| `validate_arguments()` | Performs local semantic or cross-field validation [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-15]() |
| `validate_binary_content()` | Validates BOF binary size limits and COFF headers [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-16]() |
| `validate_files()` | Validates uploaded task files [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-17]() |
| `_encode_arguments_bof()` | Returns typed argument tuples `(BOFArgumentEncoding, value)` in ABI order [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-18]() |
| `run()` | Enforces target restrictions and schedules the execution command [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-23]() |

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:1-24]()

### Runtime Enums and Constructors

The `BaseBOFTask` constructor accepts configuration arguments such as `name`, `base_binary_name`, `base_binary_path`, `min_privilege`, `supported_architectures`, `supported_os`, and `bof_type` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:1-16](). Key enumeration classes include:
- `ImplantArch`: `INTEL_X86`, `INTEL_X64`, `ARM64` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:18-20]()
- `ImplantOSType`: `WINDOWS`, `MAC_OS`, `LINUX` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:18-21]()
- `ImplantPrivilege`: `UNTRUSTED`, `LOW`, `MEDIUM`, `HIGH`, `SYSTEM`, `PROTECTED_PROCESS` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:18-22]()
- `BOFType`: `DEFAULT` (`exec_bof`), `DEFAULT_NON_THREADED` (`exec_bof_non_threaded`), `ASYNC` (`exec_bof_async`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:18-24,41-54]()

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:1-62]()

---

## 3. Version 3 BOF Architecture (`@command` & SDK)

### Application Layout and Manifest Configuration

Version 3 command providers are packaged as standalone applications containing a `pyproject.toml`, `uv.lock`, a `manifest.json` file, and provider scripts [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:1-46](). The `manifest.json` declares runtime properties (`uv-python`), minimum API versions (`_metadata.min_api_version`), and artifact declarations (`artifacts[]` with type `"bof"`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:47-81]().

Unlike V2, V3 does not discover commands via directory scanning; instead, application command providers connect to OC2 and register decorated handlers via `app.command_provider.add_commands_from_module(...)` prior to calling `Application.run()` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:85-87]().

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:1-115]()

### Command Decorator and Runtime API

Commands are defined using the `@command` decorator alongside `CommandSupport` metadata specifying operating systems and architectures [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:1-16](). 

```python
@command(
    name="env",
    description="List environment variables.",
    support=[CommandSupport(OperatingSystem.WINDOWS, Architecture.INTEL_X64)],
)
async def env(ctx: CommandContext) -> None:
    ...
```
*(Reference implementation structure)* [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-examples.md:29-46]()

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:1-24]()

### Argument Packing and TLV Serialization

Argument packing is handled explicitly via `bof_pack` or `bof_pack_for_task` from `oc2_sdk_python.bof` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:25-32](). The serialized payload consists of an 8-byte message header followed by ordered Type-Length-Value (TLV) structures:
- Message type (2-byte LE, value `7`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:33-36]()
- Message version (2-byte LE, value `1`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:33-37]()
- Total message length (4-byte LE) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:33-38]()
- Repeated TLV records: Encoding type (4-byte LE), Value length (4-byte LE), Value bytes [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:39-43]()

| Encoding | Code | Python Value | Wire Format |
|---|---:|---|---|
| `WSTR` | `10` | `str` | NUL-terminated UTF-16LE [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-49]() |
| `STR` | `20` | `str` | NUL-terminated UTF-8 [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-50]() |
| `BUFFER` | `30` | `bytes` | Unchanged bytes (subject to 4-byte rule) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-51]() |
| `INT` | `40` | `int` | Signed 32-bit little-endian [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-52]() |
| `SHORT` | `50` | `int` | Signed 16-bit little-endian [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-53]() |

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:25-58]()

### Binary Resolution and Execution Opcodes

To execute a BOF in V3, providers read the manifest artifact via `read_manifest_artifact`, register it using `upsert_artifact`, and schedule an implant task via `ctx.schedule_task` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:86-97](). Supported execution opcodes include:
- `exec_bof`: Default execution mode running in a new thread with exception handling [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:103-107]()
- `exec_bof_async`: Long-running execution mode controllable via `cancel` and task UIDs [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:103-108]()

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:82-111]()

---

## 4. Version 2 to Version 3 Porting Cookbook

When migrating V2 BOF scripts (`*_bof.s1.py`) to V3 applications, automatic class reuse is unsupported [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:1-6](). Wrappers must be refactored into asynchronous command providers utilizing `@command` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:7-9]().

### Hook and API Mapping Summary

| V2 Concept | V3 Equivalent |
|---|---|
| `class X(BaseBOFTask)` | `@command` decorator + `async def` handler [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-33]() |
| Constructor base binary properties | Manifest `artifacts[]` entries and `read_manifest_artifact` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-34]() |
| `supported_architectures` / `supported_os` | Explicit `CommandSupport` OS/architecture pairings [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-35]() |
| `min_privilege` | Explicit runtime check via `ImplantsApi` and integrity levels [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-36]() |
| `_encode_arguments_bof()` tuples | `bof_pack()` or `bof_pack_for_task()` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-44]() |
| `BOFType.DEFAULT` | `ctx.schedule_task(name="exec_bof")` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-46]() |
| `BOFType.ASYNC` | `ctx.schedule_task(name="exec_bof_async")` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-48]() |
| `rewrite_response()` | `await ctx.wait_for_task_response(...)` followed by parsing [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-52]() |

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:29-56]()

---

## 5. Outflank C2 Event-Driven Bot Development

### Bot Model and Discovery

OC2 supports event-driven automation bots written in Python [plugins/c2-outflankc2/skills/oc2-bot-development/SKILL.md:8-10](). The bot engine discovers bots by scanning Python files under `shared/bots/on`, instantiating classes derived from `BaseBot` (excluding classes starting with `Base`) [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md:1-6](). 

Bots operate outside database transactions; mutating an `Implant` or `BaseTask` in-memory object only modifies local state, requiring explicit OC2 services for persistence [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md:7-9]().

Sources: [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md:1-10]()

### Bot Runtime Architecture

```mermaid
graph TD
    A["OC2ServerEvent"] --> B["BaseBot"]
    B --> C["on_new_implant"]
    B --> D["on_implant_checkin"]
    B --> E["on_task_request"]
    B --> F["on_task_response"]
    
    C --> G["ImplantService"]
    D --> G
    E --> H["TaskService"]
    F --> H
    
    C --> I["ChannelService"]
    D --> I

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
        G
        H
        I
    end
```
*Figure 2: Bot event propagation and service delegation architecture.*

Sources: [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:1-44]()

### Runtime Services and Accessors

Bots interact with the OC2 server through core service singletons:
- **`TaskService`**: Schedules tasks against implants via `TaskService().schedule_task(implant_uid=uid, task=task)` [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:16-23]()
- **`ImplantService`**: Resolves implant objects via `ImplantService().get_by_uid(uid)` or `ImplantService().get_all_implants()` [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:24-32]()
- **`ChannelService`**: Manages network tunnels and redirection channels (`PORT_FORWARD`, `REV_PORT_FORWARD`, `LINK`, `SOCKS`) via `ChannelService.create_channel(...)` and `ChannelService.delete_channel(...)` [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:33-49]()

Typed task classes (e.g., `SleepTask`, `NoteTask`, `LsTask`, `ExitTask`, `ExecBOFTask`) are imported from `outflank_stage1.task.tasks`, while untyped server commands utilize `GenericTask` [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:50-71]().

Sources: [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:1-135]()

---

