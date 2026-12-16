<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 15 Testing Guide · fetched 2026-11-13 -->

# Testing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/docs/TESTING.md](strands-py/docs/TESTING.md)
- [strands-ts/docs/TESTING.md](strands-ts/docs/TESTING.md)
- [strands-ts/eslint.config.js](strands-ts/eslint.config.js)
- [strands-ts/src/__fixtures__/agent-helpers.ts](strands-ts/src/__fixtures__/agent-helpers.ts)
- [strands-ts/src/vended-tools/bash/bash.ts](strands-ts/src/vended-tools/bash/bash.ts)

</details>



The Strands Agents SDK employs a multi-layered testing strategy across its monorepo to ensure reliability across TypeScript, Python, and WebAssembly environments. The strategy spans unit tests for core logic, integration tests for model providers and sandboxes, and package-level smoke tests to verify distribution integrity.

### Cross-Language Testing Strategy

The monorepo architecture necessitates language-specific test runners and patterns, unified by a shared set of architectural expectations (such as the ReAct loop behavior).

| Layer | TypeScript (`strands-ts`) | Python (`strands-py`) |
| :--- | :--- | :--- |
| **Unit Testing** | Vitest | Pytest |
| **Async Handling** | Native Promises / `async/await` | `pytest-asyncio` |
| **Environment** | Node.js & Chromium (via Vitest) | Hatch environments |
| **Mocking** | `MockMessageModel`, `MockHookProvider` [strands-ts/docs/TESTING.md:13-17]() | `MockedModelProvider`, `MockHookProvider` [strands-py/docs/TESTING.md:27-28]() |
| **CI Integration** | GitHub Actions (NPM Pack check) | GitHub Actions (CloudWatch Metrics) |

### Test Infrastructure Mapping

The following diagram bridges natural language testing concepts to specific code entities used to implement them across the SDK.

**Testing Entity Mapping**
```mermaid
graph TD
    subgraph "TypeScript (Vitest)"
        TS_Agent["Agent [strands-ts/src/agent/index.ts]"]
        TS_MockModel["MockMessageModel [strands-ts/src/__fixtures__/mock-message-model.ts]"]
        TS_HookFix["MockHookProvider [strands-ts/src/__fixtures__/mock-hook-provider.ts]"]
    end

    subgraph "Python (Pytest)"
        PY_Agent["Agent [strands-py/src/strands/agent/agent.py]"]
        PY_MockModel["MockedModelProvider [strands-py/tests/fixtures/mocked_model_provider.py]"]
        PY_EventLoop["event_loop_cycle [strands-py/src/strands/event_loop/event_loop.py]"]
    end

    TS_Agent --> TS_MockModel
    TS_Agent --> TS_HookFix
    PY_Agent --> PY_EventLoop
    PY_EventLoop --> PY_MockModel
```
Sources: [strands-ts/src/__fixtures__/mock-message-model.ts:8-15](), [strands-ts/src/__fixtures__/mock-hook-provider.ts:10-15](), [strands-py/src/strands/agent/agent.py:111-152](), [strands-py/tests/fixtures/mocked_model_provider.py:10-25](), [strands-py/src/strands/event_loop/event_loop.py:179-184]().

### TypeScript Testing Patterns

The TypeScript SDK uses **Vitest** for its test runner. Tests are co-located with source files in `__tests__` directories [strands-ts/docs/TESTING.md:35-44](). The SDK supports multi-environment testing, where file naming determines if a test runs in Node.js, the browser, or both [strands-ts/docs/TESTING.md:56-64]().

Key patterns include:
*   **Mocking Model Providers**: Using `MockMessageModel` to simulate LLM content blocks and auto-generate stream events [strands-ts/docs/TESTING.md:13]().
*   **Agent Assertions**: Using `expectAgentResult()` to verify stop reasons, message text, and cycle counts [strands-ts/docs/TESTING.md:22]().
*   **Telemetry Mocking**: `MockSpan` and `MockMeter` allow for precise assertions on OpenTelemetry traces and metrics produced during execution [strands-ts/docs/TESTING.md:25-27]().
*   **Selective Testing**: The `run-selective-ts.sh` script uses Vitest's module-graph tracer to run only integration tests affected by specific code changes, falling back to full suites for structural changes like `package.json` updates [test-infra/scripts/run-selective-ts.sh:79-97]().

For details, see [TypeScript Testing Patterns](#15.1).

Sources: [strands-ts/docs/TESTING.md:7-75](), [test-infra/scripts/run-selective-ts.sh:79-97]()

### Python Testing Patterns

The Python SDK utilizes **Pytest** and **Hatch**. Unit tests mirror the `src/strands/` structure exactly under `tests/strands/` [strands-py/docs/TESTING.md:9](). The SDK uses `pytest-asyncio` in strict mode for testing the async agent loop [strands-py/docs/TESTING.md:39-42]().

Key patterns include:
*   **Fixture Reuse**: Shared fixtures like `MockedModelProvider` and `MockHookProvider` are stored in `tests/fixtures/` to avoid hand-rolling mocks [strands-py/docs/TESTING.md:21-35]().
*   **Assertion Scannability**: Using `tru_<noun>` and `exp_<noun>` variable prefixes to make arrange/assert pairs easily readable [strands-py/docs/TESTING.md:51-56]().
*   **Moto Integration**: The `moto_mock_aws` fixture is used to ensure unit tests never hit real AWS services [strands-py/docs/TESTING.md:35]().

For details, see [Python Testing Patterns](#15.2).

Sources: [strands-py/docs/TESTING.md:7-82]()

### Integration & Infrastructure Testing

Integration tests live in separate directories (`test/integ/` for TS and `tests_integ/` for Python) and typically require real provider credentials [strands-ts/docs/TESTING.md:48-54](), [strands-py/docs/TESTING.md:10]().

**Infrastructure Test Mapping**
```mermaid
graph TD
    subgraph "AWS CDK Constructs"
        Role["IntegTestRole [test-infra/lib/constructs/integ-test-role.ts]"]
        KB["BedrockKnowledgeBaseTestResources [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts]"]
        SSH["SshEc2TestResources [test-infra/lib/constructs/ssh-ec2-test-resources.ts]"]
    end

    subgraph "Test Features"
        DirectIngest["Direct Ingestion Tests"]
        SSHSandbox["SSH Sandbox Tests"]
    end

    Role --> DirectIngest
    KB --> DirectIngest
    SSH --> SSHSandbox
```
Sources: [test-infra/lib/constructs/integ-test-role.ts:27-30](), [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts:40-60](), [test-infra/lib/constructs/ssh-ec2-test-resources.ts:24-32]().

Integration infrastructure is managed via AWS CDK in the `test-infra/` package. This includes:
*   **IntegTestRole**: A shared identity for integration tests that assumes permissions for Bedrock models and knowledge bases [test-infra/lib/constructs/integ-test-role.ts:96-133]().
*   **Knowledge Base Resources**: Sets up `AWS::Bedrock::KnowledgeBase` with S3 Vectors for testing direct ingestion APIs [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts:72-93]().
*   **SSH Resources**: Provisions isolated `T4G.NANO` EC2 instances for validating the SSH sandbox via SSM port-forwarding [test-infra/lib/constructs/ssh-ec2-test-resources.ts:59-74]().

**Integration Pipeline Flow**
```mermaid
graph LR
    subgraph "Verification Stages"
        Unit["Unit Tests (Mocked Models)"]
        Integ["Integ Tests (Bedrock/Anthropic/S3)"]
        Smoke["Smoke Tests (NPM Pack/CJS)"]
    end

    Unit --> Integ
    Integ --> Smoke
```
Sources: [strands-ts/docs/TESTING.md:48-54](), [strands-py/docs/TESTING.md:10]().

Sources:
- [strands-ts/docs/TESTING.md:7-75]()
- [strands-py/docs/TESTING.md:7-82]()
- [test-infra/lib/constructs/integ-test-role.ts:27-133]()
- [test-infra/scripts/run-selective-ts.sh:79-127]()
- [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts:40-155]()
- [test-infra/lib/constructs/ssh-ec2-test-resources.ts:24-74]()

---

