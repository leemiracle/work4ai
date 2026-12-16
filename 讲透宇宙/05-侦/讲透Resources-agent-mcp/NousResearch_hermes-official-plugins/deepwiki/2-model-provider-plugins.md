<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · page 2 Model Provider Plugins · fetched 2026-11-16 -->

# Model Provider Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude-subscription-directsdk/CHANGELOG.md](claude-subscription-directsdk/CHANGELOG.md)
- [claude-subscription-directsdk/README.md](claude-subscription-directsdk/README.md)
- [claude-subscription-directsdk/admission.py](claude-subscription-directsdk/admission.py)
- [claude-subscription-directsdk/directsdk.py](claude-subscription-directsdk/directsdk.py)
- [claude-subscription-directsdk/tests/test_admission_breakpoint.py](claude-subscription-directsdk/tests/test_admission_breakpoint.py)
- [claude-subscription-directsdk/tests/test_admission_gzip.py](claude-subscription-directsdk/tests/test_admission_gzip.py)
- [claude-subscription-directsdk/tests/test_admission_proxy.py](claude-subscription-directsdk/tests/test_admission_proxy.py)
- [claude-subscription-directsdk/tests/test_admission_restoration.py](claude-subscription-directsdk/tests/test_admission_restoration.py)
- [claude-subscription-directsdk/tests/test_admission_stable_context.py](claude-subscription-directsdk/tests/test_admission_stable_context.py)
- [claude-subscription-directsdk/tests/test_admission_tool_streaming.py](claude-subscription-directsdk/tests/test_admission_tool_streaming.py)
- [claude-subscription-directsdk/tests/test_admission_turn_start.py](claude-subscription-directsdk/tests/test_admission_turn_start.py)
- [claude-subscription-directsdk/tests/test_admission_two_marks.py](claude-subscription-directsdk/tests/test_admission_two_marks.py)
- [claude-subscription-directsdk/tests/test_directsdk_fast_return.py](claude-subscription-directsdk/tests/test_directsdk_fast_return.py)
- [claude-subscription-directsdk/tests/test_directsdk_replay_ack.py](claude-subscription-directsdk/tests/test_directsdk_replay_ack.py)
- [claude-subscription-directsdk/tests/test_directsdk_structured_output.py](claude-subscription-directsdk/tests/test_directsdk_structured_output.py)
- [claude-subscription-directsdk/tests/test_directsdk_workspace.py](claude-subscription-directsdk/tests/test_directsdk_workspace.py)

</details>



This page provides an architectural overview of plugins that supply models and routing logic to Hermes Agent, anchored by the `claude-subscription-directsdk` integration. Model provider plugins bridge external inference runtimes, subscription clients, and custom routing policies into the core agent execution loop.

For deep technical specifications, refer to the child pages:
- [Claude Subscription DirectSDK: Transport](#2.1)
- [Advanced Delegation](#2.2)

---

## 2.1 Claude Subscription DirectSDK

The `claude-subscription-directsdk` plugin (`claude-subscription-directsdk-experimental`) drives the official Claude Code CLI executable as a request-scoped model provider using Hermes' native stream-json protocol [claude-subscription-directsdk/README.md:7-13](). It manages process execution pools, handles prompt caching via stable shared workdirs, and runs a request-scoped loopback HTTP admission relay to intercept and secure API calls [claude-subscription-directsdk/directsdk.py:1-38](), [claude-subscription-directsdk/admission.py:1-21]().

The transport layer defines specific exception types to map missing binaries, authentication states, and upstream errors into Hermes' retry and fallback ladders:

```python
class ClaudeCodeMissing(RuntimeError):
    status_code = 503

class ClaudeCodeLoggedOut(RuntimeError):
    status_code = 401

class ClaudeAPIError(RuntimeError):
    def __init__(self, message, status_code=None):
        ...
```
*[claude-subscription-directsdk/directsdk.py:40-56]()

For complete details on the transport architecture, spawning mechanics, stream-json protocol parsing, admission relay, cache breakpoint pinning, model catalog mappings, and test harnesses, see [Claude Subscription DirectSDK: Transport](#2.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Hermes Agent Loop"] --> B["Model Request Selection"]
        B --> C["Claude Subscription Provider"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C --> D["Client directsdk.py:Client"]
        D --> E["Request directsdk.py:Request"]
        E --> F["Admission Relay admission.py:Admission"]
        F --> G["Model Catalog model_catalog.py"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Sources: [claude-subscription-directsdk/directsdk.py:1-68](), [claude-subscription-directsdk/admission.py:1-30]()*

---

## 2.2 Advanced Delegation

Advanced delegation mechanisms allow Hermes to intelligently route tasks across multiple model providers and internal profile targets using `delegate_task`. The routing layer coordinates model mappings, profile-specific configurations, and persistent state stores to manage sub-agent dispatch and specialized execution paths.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        H["Task Delegation Request"] --> I["Profile Routing Selector"]
        I --> J["Model Mapping Resolution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        J --> K["Store Store.py"]
        K --> L["Model Map model_map.py"]
        L --> M["Profile Routes profile_routes.py"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Sources: [README.md:40-42]() (Scoping definitions)*

For details on configuration stores, model maps, profile route definitions, and command-line interfaces, see [Advanced Delegation](#2.2).

---

