<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/first-trace.md](docs/first-trace.md)
- [docs/index.md](docs/index.md)
- [scripts/build_offline_skill_prompt.py](scripts/build_offline_skill_prompt.py)
- [tests/test_agent_setup_prompt.py](tests/test_agent_setup_prompt.py)
- [tests/test_build_offline_skill_prompt.py](tests/test_build_offline_skill_prompt.py)

</details>



This page provides a high-level overview of how to get started with Logfire, covering installation, initial configuration, and sending your first trace. For detailed instructions and advanced topics, please refer to the linked child pages.

## Installation and Packages

Logfire is distributed as a Python package that includes both the SDK for instrumenting your applications and a Command Line Interface (CLI) for authentication and project management.

The core `logfire` package provides the full SDK with OpenTelemetry integration. There is also a `logfire-api` package, which acts as a lightweight shim. This dual-package architecture allows libraries to depend on `logfire-api` without forcing end-users to install the full `logfire` SDK, providing no-op implementations if the full SDK is not present.

To install the Logfire SDK, you can use `pip` or `uv`:

```bash
pip install logfire
# or
uv add logfire
```

For details on installation, supported Python versions, and minimal install smoke tests, see [Installation and Packages](#2.1).

Sources: [docs/first-trace.md:38-48](), [docs/index.md:24-32]()

## First Trace and Onboarding Checklist

Sending your first trace is a quick way to verify your Logfire setup. A trace represents a complete operation, such as a request or a job, composed of nested spans. A span is a single operation within that trace.

### Sending Your First Trace

After installation, you'll typically:
1. Authenticate your local environment with Logfire using `logfire auth`.
2. Configure the Logfire SDK in your application using `logfire.configure()`.
3. Use `logfire.span()` and `logfire.info()` to create a basic trace.

Here's a minimal Python example:

```python
import logfire

logfire.configure()

with logfire.span('greeting'):
    logfire.info('Hello, {name}!', name='world')
```

Running this script will send a trace to your Logfire project, which you can then view in the Logfire Live view.

### Onboarding Checklist

Once you've sent your first trace, consider the following steps to fully leverage Logfire:
- **Manual Tracing:** Use `logfire.span()` and logging methods for custom instrumentation.
- **Auto-Tracing:** Explore automatic instrumentation for web frameworks, databases, HTTP clients, and other libraries.
- **Metrics:** Start collecting application metrics alongside traces and logs.
- **Integrations:** Utilize Logfire's extensive integrations for popular frameworks and libraries.

For a detailed walkthrough on sending your first trace, an onboarding checklist, and example projects, see [First Trace and Onboarding Checklist](#2.2).

Sources: [docs/first-trace.md:6-8](), [docs/first-trace.md:51-62](), [docs/first-trace.md:146-162]()

## Authentication and Project Management

Before sending data, your application needs to authenticate with the Logfire platform and specify which project to send data to.

### Authentication Flow

The `logfire auth` command guides you through a browser-based authentication process, linking your local CLI to your Logfire account. This stores credentials locally, allowing the SDK to send data to your projects.

```mermaid
graph TD
    A[User runs "logfire auth"] --> B{Opens Browser for Login};
    B --> C[User Logs In/Signs Up on Logfire Platform];
    C --> D{Logfire Platform Authenticates User};
    D --> E[Authentication Token Sent to CLI];
    E --> F[CLI Stores Credentials Locally];
    F --> G[SDK Uses Stored Credentials to Send Data];
```
Title: Logfire Authentication Flow

### Project Selection

Logfire organizes your telemetry data into projects. You can create and select projects via the CLI or the web UI. When you run your application for the first time after authentication, the CLI will prompt you to select or create a project.

For more details on authentication, project management, and write tokens, refer to the [Configuration System](#4) page.

Sources: [docs/first-trace.md:40-45](), [docs/first-trace.md:65-68]()

---

