<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · extra page Browser Automation and Web Tools · fetched 2026-11-13 -->

# Browser Automation and Data Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/browser.rs](crates/jcode-app-core/src/tool/browser.rs)
- [crates/jcode-app-core/src/tool/browser_fast.rs](crates/jcode-app-core/src/tool/browser_fast.rs)
- [crates/jcode-app-core/src/tool/browser_fast_actions.rs](crates/jcode-app-core/src/tool/browser_fast_actions.rs)
- [crates/jcode-app-core/src/tool/browser_fast_live_tests.rs](crates/jcode-app-core/src/tool/browser_fast_live_tests.rs)
- [crates/jcode-app-core/src/tool/browser_fast_tests.rs](crates/jcode-app-core/src/tool/browser_fast_tests.rs)
- [crates/jcode-app-core/src/tool/browser_jev.rs](crates/jcode-app-core/src/tool/browser_jev.rs)
- [crates/jcode-app-core/src/tool/browser_live_1743_tests.rs](crates/jcode-app-core/src/tool/browser_live_1743_tests.rs)
- [crates/jcode-app-core/src/tool/browser_session_tests.rs](crates/jcode-app-core/src/tool/browser_session_tests.rs)
- [crates/jcode-app-core/src/tool/browser_tests.rs](crates/jcode-app-core/src/tool/browser_tests.rs)
- [crates/jcode-app-core/src/tool/browser_user_browser_tests.rs](crates/jcode-app-core/src/tool/browser_user_browser_tests.rs)
- [crates/jcode-base/examples/voice_intent_latency.rs](crates/jcode-base/examples/voice_intent_latency.rs)
- [crates/jcode-base/src/browser.rs](crates/jcode-base/src/browser.rs)
- [crates/jcode-base/src/browser_session.rs](crates/jcode-base/src/browser_session.rs)
- [crates/jcode-base/src/browser_tests.rs](crates/jcode-base/src/browser_tests.rs)
- [crates/jcode-base/src/browser_update.rs](crates/jcode-base/src/browser_update.rs)
- [crates/jcode-base/src/jev.rs](crates/jcode-base/src/jev.rs)
- [crates/jcode-base/src/jev/laya.rs](crates/jcode-base/src/jev/laya.rs)
- [crates/jcode-base/src/jev/transport_tests.rs](crates/jcode-base/src/jev/transport_tests.rs)
- [crates/jcode-base/src/subscription_notice.rs](crates/jcode-base/src/subscription_notice.rs)
- [crates/jcode-base/src/voice_intent.rs](crates/jcode-base/src/voice_intent.rs)
- [crates/jcode-provider-openrouter-runtime/src/issue_1056_tests.rs](crates/jcode-provider-openrouter-runtime/src/issue_1056_tests.rs)
- [crates/jcode-tui-markdown/src/markdown_latex_image_tests.rs](crates/jcode-tui-markdown/src/markdown_latex_image_tests.rs)
- [docs/BROWSER_FAST_AGENT.md](docs/BROWSER_FAST_AGENT.md)
- [docs/browser-task-handoff-verification.md](docs/browser-task-handoff-verification.md)
- [docs/browser-task-handoff.md](docs/browser-task-handoff.md)
- [scripts/browser_handoff_fixture.py](scripts/browser_handoff_fixture.py)
- [scripts/test_browser_handoff_live.py](scripts/test_browser_handoff_live.py)

</details>



## Purpose and Scope
This page details the browser automation and web tooling architecture within `jcode`, focusing on the Firefox Agent Bridge integration, target browser detection, direct tool actions via `BrowserTool`, and autonomous multi-step browser task delegation through `browser_fast` and `browser_jev`. These subsystems enable `jcode` agents to inspect pages, execute scripts, interact with DOM elements, and hand off complex workflows to the typed Jev decision transport.

---

## 1. Browser Detection and Target Resolution
`jcode` scans the host environment to detect installed web browsers (Firefox, Google Chrome, Chromium, Microsoft Edge, Brave, and Safari) and resolves a target browser instance for execution. 

Target selection is governed by `detect_target_browser()` and `resolve_target_browser()`, which check environment overrides (`JCODE_BROWSER`), saved preferences in storage, and system default browser registrations (`crates/jcode-base/src/browser.rs:130-174]`).

```mermaid
graph TD
    subgraph Natural Language Space
        A["Detect default or requested browser"]
    end
    subgraph Code Entity Space
        B["detect_target_browser()"] --> C["JCODE_BROWSER env check"]
        C --> D["saved_browser_preference()"]
        D --> E["browser_detect::system_default_browser_id()"]
        E --> F["resolve_detection()"]
        F --> G["BrowserDetection struct"]
    end
    A --> B
```
*Sources: [crates/jcode-base/src/browser.rs:130-174](), [crates/jcode-base/src/browser_detect.rs]()*

Sources: [crates/jcode-base/src/browser.rs:130-174](), [crates/jcode-base/src/browser_detect.rs]()

---

## 2. Firefox Agent Bridge Integration and Binary Management
The bridge architecture relies on the `firefox_agent_bridge` native host and browser extensions. Path management and asset unpacking are handled in `crates/jcode-base/src/browser.rs`.

```mermaid
graph TD
    subgraph Natural Language Space
        A["Manage bridge host binaries and XPI extensions"]
    end
    subgraph Code Entity Space
        B["storage::jcode_dir()"] --> C["browser_dir()"]
        C --> D["browser_binary_path()"]
        C --> E["host_binary_path()"]
        C --> F["xpi_path()"]
        C --> G["setup_marker_path()"]
        E --> H["FirefoxBridgeProvider"]
    end
    A --> B
```
*Sources: [crates/jcode-base/src/browser.rs:50-92](), [crates/jcode-app-core/src/tool/browser.rs:158-164]()*

- **Directory Layout**: Binaries, extension archives (`.xpi`), and setup markers are placed under `~/.jcode/browser/` (`browser_dir()`), containing `browser` executables and `firefox-agent-bridge-host` binaries [crates/jcode-base/src/browser.rs:58-92]().
- **WebSocket Transport**: The native host communicates with extensions and exposes automation hooks.
- **Health Probing**: `BrowserStatus` evaluates binary installation, extension setup completion, version compatibility, and active response pings across mandatory action probes (`evaluate`, `listFrames`, `scroll`, `uploadFile`) [crates/jcode-base/src/browser.rs:19-48]().

Sources: [crates/jcode-base/src/browser.rs:19-92](), [crates/jcode-app-core/src/tool/browser.rs:158-192]()

---

## 3. Browser Tool Interface and Direct Actions
The `BrowserTool` struct exposes browser capabilities to the LLM agent via a structured tool schema, implementing the `Tool` trait and dispatching actions through the `BrowserProvider` trait [crates/jcode-app-core/src/tool/browser.rs:14-156]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Execute direct browser command"]
    end
    subgraph Code Entity Space
        B["BrowserTool::execute"] --> C{"action == handoff?"}
        C -- Yes --> D["browser_fast::handoff"]
        C -- No --> E["FirefoxBridgeProvider::execute"]
        E --> F["bridge_request"]
        F --> G["WebSocket / Native Host RPC"]
    end
    A --> B
```
*Sources: [crates/jcode-app-core/src/tool/browser.rs:14-156](), [crates/jcode-app-core/src/tool/browser_fast.rs:60-83]()*

- **Input Parsing**: `BrowserInput` deserializes parameters such as `action`, `goal`, `tab_id`, `frame_id`, `selector`, `text`, `script`, and `candidates` [crates/jcode-app-core/src/tool/browser.rs:37-110]().
- **Primitive Mapping**: High-level actions map to bridge RPC commands. For instance, `snapshot` maps to `getContent` with annotated formatting, `eval` maps to `evaluate`, and `interactables` maps to `getInteractables` [crates/jcode-app-core/src/tool/browser_tests.rs:80-168]().

Sources: [crates/jcode-app-core/src/tool/browser.rs:37-156](), [crates/jcode-app-core/src/tool/browser_tests.rs:80-168]()

---

## 4. Fast Browser Agent and Task Handoff (`browser_fast` & `browser_jev`)
When an agent invokes `browser(action="handoff")`, execution transfers to the autonomous fast browser agent (`browser_fast.rs`), which executes an iterative observation, decision, and execution loop [crates/jcode-app-core/src/tool/browser_fast.rs:60-83]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Autonomous browser task execution"]
    end
    subgraph Code Entity Space
        B["browser_fast::run"] --> C["Observe Page State & DOM"]
        C --> D["JevTransport::decide"]
        D --> E{"Choice == done / hand_back?"}
        E -- No --> F["Execute Selected Action"]
        F --> G["Append Result & Trace"]
        G --> C
        E -- Yes --> H["Return Final ToolOutput"]
    end
    A --> B
```
*Sources: [crates/jcode-app-core/src/tool/browser_fast.rs:60-83](), [crates/jcode-app-core/src/tool/browser_jev.rs:11-25]()*

- **Subscription-First Decisions**: `JevTransport` leverages the typed Decisions API (`typesafe/jev-1.13`) rather than unstructured chat completions. Jev selects from an authoritative catalog of offered action IDs (`a0`, `a1`, ..., `done`, `hand_back`) without generating arbitrary executable script payloads [crates/jcode-app-core/src/tool/browser_jev.rs:11-97]().
- **Credential Redirection & Security**: `redact_credentials()` sanitizes sensitive tokens (bearer tokens, API keys, JWTs, password fields) from output payloads prior to logging or returning trace data [crates/jcode-app-core/src/tool/browser_fast.rs:89-146]().
- **History Compaction**: To fit serialized request budgets (`MAX_REQUEST`), the transport omits older page snapshots while retaining recent results and compaction notices [crates/jcode-app-core/src/tool/browser_jev.rs:111-151]().

Sources: [crates/jcode-app-core/src/tool/browser_fast.rs:60-146](), [crates/jcode-app-core/src/tool/browser_jev.rs:11-151]()

---

## 5. Verification and Safety Boundaries
Handoff executions enforce rigorous safety and error handling mechanisms:

- **Confidence Thresholds**: Actions falling below required confidence thresholds trigger read-only observations or scroll exploration rather than risky mutations [docs/browser-task-handoff.md:33-37]().
- **Capability Assistance**: If required scripts or text parameters are missing, Jev requests help (`requested_help=script` or `text`), prompting the main agent to supply exact candidates before resuming [docs/browser-task-handoff.md:43-46]().
- **Live Harness Validation**: Acceptance scripts (`scripts/test_browser_handoff_live.py`) execute regression tests against isolated loopback fixtures to verify multi-step search, nested scrolling, and login handoffs [scripts/test_browser_handoff_live.py:98-131]().

Sources: [docs/browser-task-handoff.md:22-67](), [scripts/test_browser_handoff_live.py:1-136]()

---

