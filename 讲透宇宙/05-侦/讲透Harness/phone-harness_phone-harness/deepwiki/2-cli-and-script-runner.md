<!-- source: DeepWiki mcp.deepwiki.com · repo phone-harness/phone-harness · page 2 CLI and Script Runner · fetched 2026-11-13 -->

# CLI and Script Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/run.py](src/phone_harness/run.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope
This page provides an overview of the `phone-harness` command surface and the Python script execution pipeline. The CLI serves as both an interactive control surface for managing devices (Android, iOS mirroring, and cloud sessions) and a secure script runner that executes agent-provided Python snippets with pre-imported device automation helpers. 

For deep technical details, see the respective child pages:
- [Command Dispatch and Script Execution](#2.1)
- [Diagnostics, Skill Output and Updates](#2.2)
- [Telemetry](#2.3)

---

## 2.1 Command Dispatch and Script Execution

The entry point for the command-line interface is defined in `src/phone_harness/run.py`, where `main()` parses arguments, handles subcommand routing, and manages session pinning via `--session SID` or the `PHONE_HARNESS_SESSION` environment variable [src/phone_harness/run.py:30-32, src/phone_harness/run.py:197-212]. When executed without a subcommand, the CLI reads Python code from `stdin`, executing the snippet with device helpers automatically loaded into the global namespace.

Scripts can embed metadata comments at the top (such as `# task:` or `# step:`), which are parsed by `_intents()` to extract task intents for telemetry and auditing [src/phone_harness/run.py:164-180]. Furthermore, individual helper functions are wrapped by `_traced()` to record execution duration, arguments, and failure states up to `_MAX_TRACED_STEPS` [src/phone_harness/run.py:78-109].

```mermaid
graph TD
    A["CLIInvocation"] --> B["run.main()"]
    B --> C{"Command Type"}
    C -->|"--session SID"| D["Pin Cloud Session"]
    C -->| "Subcommand" | E["Route to android/cloud/config"]
    C -->| "Stdin Pipe" | F["Execute Python Script"]
    F --> G["_intents() Parse Task Comments"]
    F --> H["_traced() Helper Execution"]
```
*Diagram 1: Command dispatch and script execution pipeline from CLI invocation to traced helper execution.*

For complete implementation details on subcommand routing, stdin execution, sandboxing, and helper tracing, see [Command Dispatch and Script Execution](#2.1).

Sources: `src/phone_harness/run.py:14-180`, `src/phone_harness/run.py:197-212`, `tests/test_cli.py:22-35`

---

## 2.2 Diagnostics, Skill Output and Updates

The CLI exposes administrative utilities including doctor checks (`--doctor` or `doctor` subcommand) to diagnose connected device states, skill documentation output via `skill` [src/phone_harness/run.py:22-24], and self-upgrade mechanisms via `update` [src/phone_harness/run.py:28]. The skill text is dynamically located via `_skill_text()`, pulling from package resources or the repository root [src/phone_harness/run.py:64-76]. Additionally, daily notification checks (`maybe_notify()`) run non-blockingly on terminal invocations to prompt users for updates [src/phone_harness/run.py:201-206].

```mermaid
graph TD
    A["AdminCommand"] --> B["run.main()"]
    B --> C["admin.py:doctor()"]
    B --> D["run._skill_text()"]
    B --> E["update.py:maybe_notify()"]
    D --> F["SKILL.md Package Resource"]
```
*Diagram 2: Administrative command routing for diagnostics, skill definitions, and updates.*

For details on the doctor check ladder, skill output rendering, and update procedures, see [Diagnostics, Skill Output and Updates](#2.2).

Sources: `src/phone_harness/run.py:22-28`, `src/phone_harness/run.py:64-76`, `src/phone_harness/run.py:201-206`, `tests/test_cli.py:42-115`

---

## 2.3 Telemetry

To help maintainers understand usage patterns without compromising user privacy, the CLI captures lightweight telemetry events via `telemetry.py`. Command-line arguments are sanitized through `_telemetry_argv()` (which strips sensitive flags like `--session` and masks Android pairing codes) [src/phone_harness/run.py:130-143], and command classifications are derived via `_telemetry_command()` [src/phone_harness/run.py:145-158]. Telemetry can be fully disabled via environment variables such as `PHONE_HARNESS_TELEMETRY=0` [tests/test_cli.py:25].

For details on event capture, opt-out controls, PostHog payload structuring, and network tests, see [Telemetry](#2.3).

Sources: `src/phone_harness/run.py:11-13`, `src/phone_harness/run.py:130-158`, `tests/test_cli.py:22-35`

---

