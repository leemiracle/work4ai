<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/open-computer-use · page 5 Testing and Quality · fetched 2026-11-18 -->

# Testing and Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/QUALITY_SCORE.md](docs/QUALITY_SCORE.md)
- [docs/RELIABILITY.md](docs/RELIABILITY.md)
- [docs/SECURITY.md](docs/SECURITY.md)
- [docs/exec-plans/active/20260417-official-tool-alignment.md](docs/exec-plans/active/20260417-official-tool-alignment.md)
- [docs/histories/2026-04/20260421-1624-document-official-computer-use-sender-auth.md](docs/histories/2026-04/20260421-1624-document-official-computer-use-sender-auth.md)
- [docs/histories/2026-05/20260507-1534-shrink-denylist-to-password-managers.md](docs/histories/2026-05/20260507-1534-shrink-denylist-to-password-managers.md)
- [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift](packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift)
- [scripts/ci.sh](scripts/ci.sh)

</details>



This page provides a high-level overview of the testing strategy and quality standards for the Open Computer Use project. The system employs a multi-layered approach to ensure reliability across macOS, Windows, and Linux runtimes, ranging from standard unit tests to end-to-end smoke suites using a dedicated fixture application.

## Testing Strategy Overview

The testing architecture is designed to validate the 9 core Computer Use tools while managing the complexities of GUI automation and system permissions.

| Component | Purpose | Key Entities |
| :--- | :--- | :--- |
| **Unit Tests** | Logic verification for CLI parsing and image processing. | `OpenComputerUseKitTests` [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift:6-127]() |
| **Smoke Suite** | End-to-end tool validation against a controlled GUI environment. | `OpenComputerUseSmokeSuite` [docs/ARCHITECTURE.md:11-12]() |
| **Fixture App** | A predictable GUI target for automation testing. | `OpenComputerUseFixture` [docs/ARCHITECTURE.md:9-10]() |
| **Platform CI** | Cross-platform build and basic test verification. | `scripts/ci.sh` [scripts/ci.sh:1-30]() |

### Quality to Code Mapping

The following diagram illustrates how quality concepts map to specific code entities and scripts within the repository.

**Quality System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["End-to-End Validation"]
        B["Permission Diagnostics"]
        C["Tool Logic Tests"]
        D["Cross-Platform Gate"]
    end

    subgraph "Code Entity Space"
        A1["OpenComputerUseSmokeSuite"]
        A2["run-tool-smoke-tests.sh"]
        B1["open-computer-use doctor"]
        C1["OpenComputerUseKitTests.swift"]
        D1["scripts/ci.sh"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    C --> C1
    D --> D1
```
Sources: [docs/ARCHITECTURE.md:11-12](), [docs/RELIABILITY.md:5-12](), [scripts/ci.sh:1-30]()

## Smoke Suite and Fixture App

The primary method for verifying the 9-tool surface is the **Smoke Suite**. It operates by launching the `OpenComputerUseFixture` app and executing a sequence of JSON-RPC calls via a real MCP client.

*   **Fixture Application**: Provides a low-risk environment for clicking, typing, and dragging without affecting the user's actual desktop state [docs/ARCHITECTURE.md:9-10]().
*   **Sequence Execution**: The suite tests the full tool lifecycle, including app discovery, indexed clicking, coordinate-based actions, and `set_value` [docs/ARCHITECTURE.md:67-68]().
*   **Visual Cursor Verification**: Includes assertions for the software cursor motion model, ensuring it anchors correctly and exhibits the expected "wobble" during idle states [docs/ARCHITECTURE.md:12-12]().

For details, see [Smoke Suite and Fixture App](#5.1).

## Reliability and Safety Policies

Quality is measured through a structured **QUALITY_SCORE** matrix that evaluates product surface, runtime stability, and observability [docs/QUALITY_SCORE.md:12-21]().

### Reliability Baseline
The project maintains a strict "minimum verification line" that includes:
1.  Successful `swift build` and `swift test` [docs/RELIABILITY.md:5-6]().
2.  Passing the end-to-end smoke tests via `run-tool-smoke-tests.sh` [docs/RELIABILITY.md:7-7]().
3.  Successful Go test execution for Linux and Windows runtimes [scripts/ci.sh:19-28]().

### Security and Safety
The system implements a `AppSafetyPolicy` that includes a denylist for password managers (e.g., 1Password, Bitwarden) to prevent automated interaction with sensitive credentials [docs/SECURITY.md:19-21](). Additionally, the macOS runtime utilizes a proxy mechanism to ensure all automation occurs within the security context of the `.app` bundle rather than the terminal [docs/ARCHITECTURE.md:42-43]().

**Safety and Reliability Pipeline**
```mermaid
graph LR
    subgraph "Safety Checks"
        P1["AppSafetyPolicy"]
        P2["Bundle Denylist"]
    end

    subgraph "Reliability Checks"
        R1["doctor command"]
        R2["snapshot command"]
        R3["Smoke Suite"]
    end

    subgraph "Core Service"
        S1["ComputerUseService"]
    end

    P1 --> S1
    P2 --> S1
    S1 --> R1
    S1 --> R2
    S1 --> R3
```
Sources: [docs/SECURITY.md:19-21](), [docs/RELIABILITY.md:10-12](), [docs/ARCHITECTURE.md:63-63]()

For details, see [Reliability, Security, and Safety Policies](#5.2).

## Diagnostic Tools

The project provides built-in CLI commands for local troubleshooting:
*   `open-computer-use doctor`: Verifies system permissions and triggers the onboarding UI if necessary [docs/RELIABILITY.md:23-23]().
*   `open-computer-use snapshot <app>`: Captures the current AX tree and screenshot to diagnose transport or rendering issues [docs/RELIABILITY.md:25-25]().
*   `open-computer-use list-apps`: Confirms app discovery and Spotlight metadata availability [docs/RELIABILITY.md:24-24]().

Sources: [packages/OpenComputerUseKit/Tests/OpenComputerUseKitTests/OpenComputerUseKitTests.swift:6-127](), [docs/ARCHITECTURE.md:1-73](), [docs/RELIABILITY.md:1-36](), [docs/QUALITY_SCORE.md:1-21](), [docs/SECURITY.md:1-40](), [docs/exec-plans/active/20260417-official-tool-alignment.md:1-81](), [scripts/ci.sh:1-31](), [docs/histories/2026-05/20260507-1534-shrink-denylist-to-password-managers.md:1-30](), [docs/histories/2026-04/20260421-1624-document-official-computer-use-sender-auth.md:1-34]()

---

