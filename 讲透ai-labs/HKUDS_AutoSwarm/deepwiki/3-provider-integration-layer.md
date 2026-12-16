<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/AutoSwarm · page 3 Provider Integration Layer · fetched 2026-11-19 -->

# Provider Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/native.py](src/autoswarm/native.py)
- [src/autoswarm/providers.py](src/autoswarm/providers.py)
- [src/autoswarm/setup.py](src/autoswarm/setup.py)
- [tests/fixtures/provider.py](tests/fixtures/provider.py)

</details>



The **Provider Integration Layer** is responsible for interfacing AutoSwarm with diverse external AI coding agents (such as Claude Code, Codex, Cursor, OpenCode, and others). It handles agent binary discovery, canonical name resolution, native transport configuration, protocol adapters (such as JSON-RPC, ACP, and HTTP APIs), capability selection, and skill installation. 

As a parent page, this document provides a high-level overview of the provider integration architecture. For deep technical details, consult the following child pages:
- [Provider Discovery and Setup](#3.1)
- [Native Transports and ACP](#3.2)
- [Nanobot Bridge](#3.3)
- [Model and Capability Selection](#3.4)

---

## 3.1. Provider Discovery and Setup

AutoSwarm resolves agent product names through canonical mappings and alias translations defined in `src/autoswarm/providers.py`. When an agent is invoked, `command_for()` checks the system `PATH` and official installation locations (such as `~/.local/bin` or platform-specific AppData folders) to locate executable binaries [src/autoswarm/providers.py:30-69]().

Skill and plugin installation is managed by `src/autoswarm/setup.py`, which packages relocatable skills, writes launcher scripts, and configures host-specific integrations (such as Claude Code hook bindings or OpenCode JS plugin assets) [src/autoswarm/setup.py:1-73](). Probe checks via `skills.py` and `doctor.py` verify that agents are correctly registered and responsive.

For details, see [Provider Discovery and Setup](#3.1).

```mermaid
graph TD
    A["CLI Command"] --> B["autoswarm.providers:canonical"]
    B --> C["autoswarm.providers:command_for"]
    C --> D["autoswarm.setup:install"]
    D --> E["Skill and Plugin Assets"]
```
Sources: `src/autoswarm/providers.py:30-69`, `src/autoswarm/setup.py:1-74`

---

## 3.2. Native Transports and ACP

The `Native` class in `src/autoswarm/native.py` manages bidirectional communication with agents, supporting JSON-RPC bridges, Agent Client Protocol (ACP) clients for agents like Kimi, Hermes, Dsh, and Grok, as well as specialized adapters for Muse and OpenCode [src/autoswarm/native.py:33-64](). Host bindings are coordinated through `wire.py` and `hosts.py`, handling process lifecycle, pipes, and asynchronous control messages.

For details, see [Native Transports and ACP](#3.2).

```mermaid
graph TD
    A["src/autoswarm/native.py:Native"] --> B["src/autoswarm/acp.py:ACP"]
    A --> C["src/autoswarm/muse.py:Muse"]
    A --> D["src/autoswarm/wire.py:WireBridge"]
    D --> E["src/autoswarm/hosts.py:HostBinding"]
```
Sources: `src/autoswarm/native.py:33-64`

---

## 3.3. Nanobot Bridge

The Nanobot integration bridges Python execution environments with agent processes. Handled via `nanobot.py` and `nanobot_bridge.py`, it resolves Python interpreter paths, manages shebang and Windows stub handling, constructs bridge command arguments, and provides SDK fixtures for seamless communication [tests/fixtures/provider.py:1-156]().

For details, see [Nanobot Bridge](#3.3).

```mermaid
graph TD
    A["autoswarm.nanobot"] --> B["autoswarm.nanobot_bridge"]
    B --> C["Interpreter Resolution & Windows Stubs"]
    C --> D["SDK Fixture Execution"]
```
Sources: `tests/fixtures/provider.py:1-156`

---

## 3.4. Model and Capability Selection

Model selection and capability discovery are handled by `models.py` and `selection.py`. Agents self-report their supported models, variants, and capabilities, allowing AutoSwarm to validate user choices, configure effort options, and pass appropriate flags during provider invocation [src/autoswarm/providers.py:108-144]().

For details, see [Model and Capability Selection](#3.4).

```mermaid
graph TD
    A["autoswarm.models"] --> B["autoswarm.selection"]
    B --> C["Model & Effort Resolution"]
    C --> D["autoswarm.providers:invocation"]
```
Sources: `src/autoswarm/providers.py:108-144`

---

