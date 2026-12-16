<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 12 Agent Integration · fetched 2026-11-19 -->

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.claude/launch.json](.claude/launch.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [AGENTS.md](AGENTS.md)
- [VERSION](VERSION)
- [skills/cad-viewer/SKILL.md](skills/cad-viewer/SKILL.md)

</details>



The **text-to-cad** harness is designed to function as a high-fidelity interface between LLM coding agents (such as Claude Code, OpenAI Codex, Cursor, or Windsurf) and a CAD kernel [.claude-plugin/marketplace.json:9-12](). By providing structured rule files, explicit CLI tools, and a visual feedback loop, the system enables agents to perform iterative geometry generation and refinement [AGENTS.md:1-4]().

### The Agent Interaction Loop

The integration follows a strict "Edit → Regenerate → Validate → Inspect" loop. Agents do not directly manipulate binary CAD files; instead, they modify Python source files that define geometry using the `build123d` library, then invoke the harness to materialize artifacts [AGENTS.md:74-76]().

#### Loop Stages
1.  **Edit**: The agent modifies a `.py` source file in the `models/` directory or a robot description source file [AGENTS.md:74-85]().
2.  **Regenerate**: The agent calls a CLI tool (e.g., `gen_step_part` or `gen_urdf`) to update STEP, GLB, and topology data [skills/cad-viewer/SKILL.md:72-76]().
3.  **Validate**: The agent parses the CLI output (summaries, validation errors) to ensure the model is structurally sound.
4.  **Inspect**: The agent uses the CAD Explorer viewer or the `snapshot` tool for visual verification [skills/cad-viewer/SKILL.md:2-3]().

**Agent Interaction Pipeline**
"Bridging Natural Language to Code Entity Space"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User Prompt"]
        B["LLM Agent (Claude/Codex/Cursor)"]
    end

    subgraph "Code_Entity_Space"
        C["Python Source (gen_step)"]
        D["CLI: gen_step_part"]
        E["CLI: gen_urdf"]
        I["CLI: download_step_part"]
    end

    subgraph "Artifact_Space"
        F[".part.step/topology.json"]
        G["model.glb"]
        H["robot.urdf"]
    end

    A --> B
    B -- "Edits" --> C
    B -- "Invokes" --> D
    B -- "Invokes" --> E
    B -- "Invokes" --> I
    D -- "Produces" --> F
    D -- "Produces" --> G
    E -- "Produces" --> H
    F & G & H -- "Visual Feedback" --> B
```
Sources: [AGENTS.md:1-4](), [AGENTS.md:74-76](), [skills/cad-viewer/SKILL.md:2-3]()

### Agent-Facing Rule Files (`SKILL.md`)

The harness uses `SKILL.md` files located in each skill directory to provide context and constraints to the agent [AGENTS.md:64-66](). These files act as "system prompts" that define the provenance and runtime rules for the specific domain [skills/cad-viewer/SKILL.md:8-13]().

Key constraints defined in these files include:
*   **Self-Containment**: Each skill must be independent at runtime and not import code from siblings [AGENTS.md:74-81]().
*   **Path Handling**: Always using absolute paths when building viewer URLs to ensure consistency across different agent working directories [skills/cad-viewer/SKILL.md:41-43]().
*   **Artifact Layout**: Writing all generated artifacts under the `models/` directory [AGENTS.md:84-86]().

### Interface Definitions (`plugin.json`)

Formal interface definitions, such as those found in `.claude-plugin/plugin.json` or `.codex-plugin/plugin.json`, define how agents should discover and use the packaged skills [.claude-plugin/plugin.json:1-4](). These files provide:
*   **Capabilities**: Defines the plugin as having "Write" and "Interactive" capabilities [.codex-plugin/plugin.json:29-32]().
*   **Default Prompts**: Suggested starting points like "Create a CAD model and open it in CAD Viewer" or "Slice a mesh into printer-ready G-code" [.codex-plugin/plugin.json:34-38]().

### Geometry-Aware Edits with `@cad[...]`

A core feature of the integration is the `@cad[...]` reference system. This allows agents to bridge the gap between abstract code and concrete geometry by referencing specific occurrences, faces, edges, or vertices.

1.  **Selection**: A user or agent selects a feature in the CAD Viewer.
2.  **Reference Generation**: The viewer generates a stable token based on the topology of the artifact.
3.  **Inspection**: The agent uses the `cadref` tool to resolve this token into geometric facts (e.g., planes, facts, or positioning).
4.  **Refinement**: The agent uses these facts to write precise code, such as mating two parts based on identified faces.

**Reference Resolution Flow**
"Mapping CAD References to Code Entities"
```mermaid
graph LR
    subgraph "Viewer_Frontend"
        P["GPU Pick Result"]
        T["@cad[...] Token"]
    end

    subgraph "Harness_Tooling"
        I["CLI: cadref inspect"]
        G["Geometry Facts (JSON)"]
    end

    subgraph "Code_Entity_Space"
        S["Python Source (gen_step)"]
    end

    P -- "Map to Topology" --> T
    T -- "Input to" --> I
    I -- "Extracts" --> G
    G -- "Informs Edit" --> S
```
Sources: [skills/cad-viewer/SKILL.md:15-16](), [AGENTS.md:48-56]()

### Interface Definitions

The integration is formalized through CLI interfaces that provide machine-readable feedback and visual review links [skills/cad-viewer/SKILL.md:63-66]().

| Tool | Input | Key Output Artifacts | Purpose |
| :--- | :--- | :--- | :--- |
| `gen_step_part` | `.py` source | STEP, GLB, Topology | Generate a single CAD part. |
| `cadref` | `@cad[...]` | Geometry Facts | Extract dimensions and planes from artifacts. |
| `snapshot` | `.step` / `.py` | PNG/GIF | Fast visual verification. |
| `gen_urdf` | `.py` source | URDF | Generate robot description files. |

### Recommended Edit Loop

To maintain consistency, agents are instructed to follow a strict order of operations:
1.  **Branch**: Always branch from `develop` for new work [AGENTS.md:8-9]().
2.  **Edit Source**: Modify the source target of symlinks in the `develop` layout [AGENTS.md:10-11]().
3.  **Regenerate**: Run the appropriate generation CLI tool to refresh artifacts.
4.  **Launch Viewer**: Use `npm run start` within the `cad-viewer` skill to get a review link [skills/cad-viewer/SKILL.md:20-22]().
5.  **Verify**: Confirm file existence before returning links to the user [skills/cad-viewer/SKILL.md:70-77]().

Sources: [AGENTS.md:1-123](), [skills/cad-viewer/SKILL.md:1-91](), [.codex-plugin/plugin.json:1-41]()

---

