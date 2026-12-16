<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 13 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/providers.md](docs/en/configuration/providers.md)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/zh/configuration/providers.md](docs/zh/configuration/providers.md)
- [docs/zh/faq.md](docs/zh/faq.md)

</details>



This page provides a high-level overview of common issues, debugging strategies, error classification, and solutions encountered when installing, configuring, and using Kimi Code CLI. For detailed technical information on error handling and frequently asked questions, refer to the child pages:
- For error classification, exception types, and exit code semantics, see [Error Handling and Exit Codes](#13.1).
- For frequently asked questions regarding providers, proxies, environment quirks, and performance, see [FAQ](#13.2).

## Overview of Troubleshooting Sub-Systems

Troubleshooting in Kimi Code CLI spans multiple layers, from command-line argument parsing and configuration file validation to LLM provider communication and runtime agent loops. When an issue occurs, the system captures diagnostic data via logging utilities `src/kimi_cli/utils/logging.py` and structured exit codes. 

The troubleshooting subsystem bridges natural language user queries and operational failures to specific code entities and diagnostic steps, as illustrated below.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserErrorOrFailure"] --> B["CLIArgumentOrConfigError"]
        A --> C["AuthenticationOrAPIError"]
        A --> D["ToolOrInteractionError"]
    end

    subgraph "CodeEntitySpace"
        B --> E["test_cli_error_output.py"]
        C --> F["ChatProviderError"]
        D --> G["CustomPromptSession"]
    end

    E --> H["ConfigLoadOrArgParseFailure"]
    F --> I["APIConnectionError"]
    G --> J["RuntimeErrorOrCrash"]
```
**Title**: Troubleshooting Sub-System Mapping
**Sources**: [tests/e2e/test_cli_error_output.py](), [src/kimi_cli/utils/logging.py]()

---

## Installation, Upgrade, and Configuration Errors

Common issues during installation often involve Python version compatibility, package caching via `uv`, or platform security mechanisms like macOS Gatekeeper [docs/en/faq.md:125-131](). Configuration files (`config.toml`) and command-line arguments are validated at startup; malformed TOML syntax or conflicting CLI flags (such as combining `--session` and `--continue`) result in immediate termination with descriptive error outputs [tests/e2e/test_cli_error_output.py:114-127]().

For detailed configuration FAQs and setup guidance, see [FAQ](#13.2).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U1["GatekeeperSlowStartup"] --> C1["MacOSSecurityCheck"]
        U2["InvalidAPIKeyOrQuota"] --> C2["LoginWizardFailure"]
    end

    subgraph "CodeEntitySpace"
        C1 --> E1["ui/shell/update.py"]
        C2 --> E2["docs/en/faq.md"]
    end

    E1 --> R1["StartupDelayOrBlockingPrompt"]
    E2 --> R2["ConfigReloadOrUsageCommand"]
```
**Title**: Installation and Configuration Failure Mapping
**Sources**: [docs/en/faq.md:5-23](), [docs/en/faq.md:125-131](), [src/kimi_cli/ui/shell/update.py]()

---

## Error Handling and Exit Codes

Kimi Code CLI classifies runtime failures into distinct exception categories such as `ChatProviderError`, `APIConnectionError`, and `APITimeoutError`. Each error type maps to specific `ExitCode` semantics that dictate how the CLI terminates or recovers (such as handling authentication errors or triggering automatic retries).

For detailed documentation on error classification, exit code definitions, and auth recovery flows, see [Error Handling and Exit Codes](#13.1).

**Sources**: [docs/en/faq.md:5-23]()

---

## Frequently Asked Questions

Users frequently encounter specific platform quirks, such as shell `cd` limitations, image pasting restrictions (`image_in` capability checks), MCP server startup failures, and JSONL format requirements in print/wire modes. 

For comprehensive answers, troubleshooting steps, and configuration solutions for providers, proxies, and operating system specifics, see [FAQ](#13.2).

**Sources**: [docs/en/faq.md:26-122](), [docs/en/configuration/providers.md:107-117]()

---

## Related Child Pages
- [Error Handling and Exit Codes](#13.1)
- [FAQ](#13.2)

---

