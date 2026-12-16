<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · page 6 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/validation.md](docs/validation.md)
- [eval/behavior/behavior_interface/coordinate_contract.py](eval/behavior/behavior_interface/coordinate_contract.py)

</details>



This wiki page provides comprehensive technical definitions for RoboHarness jargon, architectural concepts, and runtime entities. It serves as the definitive reference for terms used across the codebase, documentation, and evaluation scripts, complete with direct code pointers and implementation contexts.

## Purpose and Scope

RoboHarness combines visual prompts, keypoint tracking, and geometric constraints to enable training-free embodied control for LLM agents. Understanding its terminology requires bridging natural language abstractions with concrete code entities in `harness/`, `eval/`, and `BEHAVIOR/`.

---

## Core Jargon Definitions

### Harness V1 and V2
*   **Harness V1**: The plugin-based architecture used for the primary paper results [README.md:33-35](). It injects tools into agent environments like Claude Code or Codex via an MCP (Model Context Protocol) server configuration, managing observation loops and tool executions through `embodied_claude_code` [README.md:59-60]().
*   **Harness V2**: The workspace-as-interface architecture (`--harness v2`) [README.md:36-39](). Instead of remote tool plugins, V2 sets up a local robot workspace containing readable Python scripts, joint manuals, and direct execution environments for agents on R1 Pro and ARX X5 robots [README.md:61]().

### Workspace
*   **Workspace**: A self-contained directory layout assigned to an agent instance, containing robot definitions (`robot_config`), perception logs (`perception/`), tool call histories (`tool_call_history/`), session management (`session.py`), and HTTP/process servers (`serve_robot.py`) [README.md:46-49]().

### Q-score
*   **Q-score**: The official normalized task completion metric computed by the BEHAVIOR evaluation stack [eval/behavior/official_eval_harness/]() [docs/validation.md:10-14](). It reflects progress toward household manipulation goals, ranging from `0.0` (failure) to `1.0` (complete success).

### BEHAVIOR-1K and OmniGibson
*   **BEHAVIOR-1K**: A benchmark suite for household robotics, integrated as a git submodule (`BEHAVIOR/`) pinned to version `v3.9.1` [README.md:65]().
*   **OmniGibson**: The underlying simulation engine providing physics, rendering, and scene definitions managed by `eval/behavior/behavior_interface/` [README.md:63]().

### RTAB-Map SLAM Integration
*   **RTAB-Map**: Real-Time Appearance-Based Mapping integrated via `eval/behavior/rtabmap_slam/` to perform visual SLAM, depth-based point cloud generation, loop closure, and global geometry auditing [README.md:50]().

### Keypoint Tracking and Geometry Localization
*   **Keypoint Tracking**: The mechanism where the agent marks points of interest on a 2D image, which are continuously tracked via optical flow and depth back-projection [README.md:25-31]() in `eval/behavior/behavior_interface/geometry_localization.py`.

### Coordinate Contract
*   **Coordinate Contract**: The strict normalization rule enforcing that all public 2D image coordinates use Qwen3-VL relative scale (`top-left=(0, 0)`, `bottom-right=(1000, 1000)`) [eval/behavior/behavior_interface/coordinate_contract.py:1-6](). The registry boundary automatically translates these relative values to native image pixels using `relative_to_pixel` and `pixel_to_relative` [eval/behavior/behavior_interface/coordinate_contract.py:69-100]().

### Tick Budget and Instance Slots
*   **Tick Budget**: The immutable maximum step limit allocated per task instance (e.g., Challenge 2025 limits defined in `tasks/task*.json`) [docs/validation.md:37-41]().
*   **Instance Slots**: The fixed numbered evaluation instances (specifically IDs `301`, `304`, `306`, `308`, and `310`) required for complete task evaluation and mean-Q verification [docs/validation.md:10-17]().

### Provenance and Validation
*   **Provenance**: The tracking of exact run configurations, scores, output logs, and environment hashes managed by `scripts/report_validation.py` and archived under Hugging Face datasets [README.md:68-69](), [docs/validation.md:26-34]().

Sources: [README.md:23-70](), [docs/validation.md:1-34](), [eval/behavior/behavior_interface/coordinate_contract.py:1-100]()

---

## Natural Language Space to Code Entity Mapping: Agent Harnesses

The following diagram bridges high-level agent harness terms to their specific codebase implementations and module paths.

```mermaid
graph TD
    subgraph Natural_Language["Natural Language Space"]
        V1["V1 Plugin Harness"]
        V2["V2 Workspace Harness"]
        ClaudePlugin["Claude Code Server/Client"]
        WorkspaceInterface["Workspace R1Pro / ARX X5"]
    end

    subgraph Code_Entity["Code Entity Space"]
        HarnessV1["harness/v1/"]
        HarnessV2["harness/v2/"]
        ClaudeCodePkg["harness/v1/claude_code/"]
        WorkspaceSession["harness/v2/session.py"]
        ServerRobot["harness/v2/serve_robot.py"]
    end

    V1 --> HarnessV1
    V2 --> HarnessV2
    ClaudePlugin --> ClaudeCodePkg
    WorkspaceInterface --> WorkspaceSession
    WorkspaceInterface --> ServerRobot
```

Sources: [README.md:42-70](), [README.md:17-41]()

---

## Natural Language Space to Code Entity Mapping: Evaluation Stack & Geometry

The following diagram bridges evaluation concepts, SLAM systems, and geometry contracts to their underlying python modules and classes.

```mermaid
graph TD
    subgraph Natural_Language["Natural Language Space"]
        CoordContract["Coordinate Contract (0..1000)"]
        KeypointTracking["Keypoint Tracking & Localization"]
        RTABMapSLAM["RTAB-Map SLAM Integration"]
        EvaluatorHarness["Official Evaluator Harness"]
    end

    subgraph Code_Entity["Code Entity Space"]
        CoordContractFile["eval/behavior/behavior_interface/coordinate_contract.py"]
        GeometryFile["eval/behavior/behavior_interface/geometry_localization.py"]
        RTABMapPkg["eval/behavior/rtabmap_slam/"]
        OfficialEvalDir["eval/behavior/official_eval_harness/"]
    end

    CoordContract --> CoordContractFile
    KeypointTracking --> GeometryFile
    RTABMapSLAM --> RTABMapPkg
    EvaluatorHarness --> OfficialEvalDir
```

Sources: [README.md:50-65](), [eval/behavior/behavior_interface/coordinate_contract.py:1-15]()