<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 10 Testing & CI · fetched 2026-11-16 -->

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [AudioTest/Package.resolved](AudioTest/Package.resolved)
- [AudioTest/Package.swift](AudioTest/Package.swift)
- [AudioTest/Sources/AudioTest/main.swift](AudioTest/Sources/AudioTest/main.swift)

</details>



The PhoneClaw testing infrastructure is designed to ensure the reliability of on-device LLM orchestration, tool execution, and multimodal processing. Given the complexity of local inference, the system utilizes a multi-layered approach: a high-level CLI harness for model evaluation, a standalone package for audio pipeline validation, and pre-commit hooks that enforce bilingual skill synchronization and regression testing.

### System Overview

The testing stack bridges the gap between high-level agent logic and low-level model performance. It ensures that changes to the `AgentEngine` or `PromptBuilder` do not degrade the model's ability to route intents or follow tool-calling protocols.

#### Testing Components Association
Title: Testing Infrastructure Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Scenarios (JSON)"]
        B["Bilingual Skills (SKILL.md)"]
    end

    subgraph "Code Entity Space"
        C["PhoneClawCLI"]
        D["check-skill-sync.sh"]
        E["AudioTest"]
        F["pre-commit hook"]
    end

    subgraph "Execution & Validation"
        G["run.sh test"]
        H["MLXLocalLLMService"]
        I["Gemma4Model"]
    end

    F -->|invokes| G
    F -->|invokes| D
    G -->|loads| A
    G -->|drives| C
    C -->|initializes| H
    E -->|validates| I
    D -->|validates| B
```
Sources: [.githooks/pre-commit:1-96](), [AudioTest/Sources/AudioTest/main.swift:10-194]()

---

### PhoneClawCLI Test Harness

The `PhoneClawCLI` serves as the primary evaluation harness for the agent's intelligence. It is used in CI and local development to run "Scenarios"—structured test cases that verify routing accuracy and multi-turn conversation logic.

*   **Model Evaluation**: The harness supports testing both the `e2b` (standard) and `e4b` (enhanced) models.
*   **Success Detection**: A successful test run must result in an `ALL GREEN` status, indicating that all routing and conversation expectations were met.
*   **CI Integration**: The `.githooks/pre-commit` script automatically triggers this harness if changes are detected in guarded paths like `Agent/`, `Skills/`, or `Tools/`.

For details, see [PhoneClawCLI Test Harness](#10.1).

Sources: [.githooks/pre-commit:30-60](), [.githooks/pre-commit:78-84]()

---

### AudioTest Package & Download Scripts

For specialized multimodal validation, PhoneClaw includes standalone tools that bypass the full application overhead.

*   **AudioTest**: A standalone macOS CLI package (`AudioTest/Package.swift`) used to verify the `Gemma 4` model's audio processing capabilities. It tests the path from raw MP3/PCM data through the MLX `Gemma4Model` tower to text output.
*   **Download Validation**: A suite of Swift scripts in the `scripts/` directory validates the robustness of the `ResumableAssetDownloader` and ensures the integrity of the `LiveDownloadStore`.

For details, see [AudioTest Package & Download Scripts](#10.2).

#### Audio Pipeline Test Flow
Title: AudioTest Execution Flow
```mermaid
sequenceDiagram
    participant CLI as "AudioTest (main.swift)"
    participant AV as "AVAudioFile"
    participant REG as "Gemma4Registration"
    participant MLX as "MLXLocalLLMService"

    CLI->>AV: decodeToMonoFloat(url:)
    AV-->>CLI: [Float] PCM Samples
    CLI->>REG: setAudioCapabilityEnabled(true)
    CLI->>MLX: loadContainer(from: modelPath)
    CLI->>MLX: generate(input: prepared)
    MLX-->>CLI: Text Output (Transcribed/Described)
```
Sources: [AudioTest/Sources/AudioTest/main.swift:47-77](), [AudioTest/Sources/AudioTest/main.swift:127-142](), [AudioTest/Sources/AudioTest/main.swift:167-180]()

---

### Pre-commit Pipeline

The repository uses a strict pre-commit hook to maintain code quality and documentation synchronization.

| Check Type | Script / Tool | Trigger Condition | Override Variable |
| :--- | :--- | :--- | :--- |
| **Skill Sync** | `check-skill-sync.sh` | Any staged `.md` change | `PHONECLAW_SKIP_SKILL_SYNC` |
| **Model Harness** | `PhoneClawCLI` | Changes in `Agent/`, `LLM/`, `Tools/`, etc. | `PHONECLAW_SKIP_HARNESS` |

The `pre-commit` hook ensures that if the Chinese version of a skill is updated, the English version (and its anchor SHA) is also updated to match, preventing documentation drift.

Sources: [.githooks/pre-commit:19-28](), [.githooks/pre-commit:32-45]()

---

### Test Fixtures & Golden Corpus

The system relies on a "Golden Corpus" of expected behaviors:
1.  **Scenarios**: JSON files defining user prompts and the expected `route` or `tool_call`.
2.  **Audio Fixtures**: Sample audio files used by `AudioTest` to verify that the `Gemma4Processor` correctly perceives audio tokens.
3.  **Skill Anchors**: `translation-source-sha256` markers in `SKILL.en.md` files that link English translations to specific versions of the Chinese source.

Sources: [.githooks/pre-commit:20-22](), [AudioTest/Sources/AudioTest/main.swift:86-103]()

---

