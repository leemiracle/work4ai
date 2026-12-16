<!-- source: DeepWiki mcp.deepwiki.com · repo jarrodwatts/claude-hud · page 6 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [commands/configure.md](commands/configure.md)
- [dist/config.d.ts](dist/config.d.ts)
- [dist/config.d.ts.map](dist/config.d.ts.map)
- [dist/config.js](dist/config.js)
- [dist/config.js.map](dist/config.js.map)
- [src/config.ts](src/config.ts)
- [tests/config.test.js](tests/config.test.js)
- [tests/render.test.js](tests/render.test.js)

</details>



The Claude HUD plugin provides extensive configuration options to customize its display and behavior. This page offers a high-level overview of how the HUD's configuration system works, including its schema, default values, the loading and merging of configuration files, and the interactive `/claude-hud:configure` command. Detailed information on each of these aspects is provided in dedicated child pages.

## Configuration Schema and Options

The HUD's appearance and functionality are controlled by a `HudConfig` object, which defines various settings such as layout, element ordering, display flags, thresholds, and color schemes. This schema is rigorously defined in TypeScript, ensuring type safety and clarity. Key configurable aspects include:

*   **Layout**: `lineLayout` (`compact` or `expanded`), `elementOrder` for arranging display elements, and `projectLineOrder` for segments within the first line.
*   **Display Flags**: Numerous `display.show*` flags to toggle visibility of specific information like model name, project path, context bar, usage, tools, agents, and todos.
*   **Thresholds**: Customizable `contextWarningThreshold`, `contextCriticalThreshold`, `usageThreshold`, etc., which influence color changes based on resource usage.
*   **Version Control**: Settings for `gitStatus` and `jjStatus` to control how Git and Jujutsu repository information is displayed, including dirty state, ahead/behind counts, and file statistics.
*   **Colors and Formatting**: `colors` object for overriding default ANSI colors, and various formatting options like `modelFormat`, `effortFormat`, and `timeFormat`.

For a comprehensive reference of all available configuration options and their types, see [Config Schema and Options](#6.1).

Sources: [src/config.ts:168-214](), [dist/config.d.ts:77-166]()

## Loading, Validation, and Migration

The HUD configuration is loaded from `config.json` located within the plugin's directory (`~/.claude/plugins/claude-hud/config.json`). Additionally, a per-directory override file, `claude-hud.json`, can be placed directly in the active Claude Code configuration directory (e.g., `~/.claude/claude-hud.json`) to layer settings on top of the main configuration.

The loading process involves:
1.  **Secure File Reading**: Ensuring configuration files are read safely, with limits on file size (`MAX_CONFIG_FILE_BYTES`) and nesting depth (`MAX_CONFIG_NESTING_DEPTH`) to prevent malicious or malformed configurations from causing issues.
2.  **Unsafe Key Filtering**: Preventing prototype pollution by filtering out potentially dangerous keys like `__proto__`, `prototype`, and `constructor` during configuration merging.
3.  **Validation**: Each loaded configuration value is validated against its expected type and range to ensure consistency and prevent errors.
4.  **Merging**: The `mergeConfig` function combines the default configuration (`DEFAULT_CONFIG`) with the user's `config.json` and then applies any `claude-hud.json` overrides. This layering ensures that manual overrides take precedence while preserving defaults for unspecified settings.
5.  **Migration**: The system is designed to handle legacy schema versions, migrating older configurations to the current format to maintain backward compatibility.

For an in-depth look at the internal mechanisms of configuration loading, validation, and migration, refer to [Loading, Validation and Migration](#6.2).

### Configuration Loading and Merging Process

```mermaid
graph TD
    A["Start: HUD Plugin Initialization"] --> B["Get Claude Config Directory (CLAUDE_CONFIG_DIR or ~/.claude)"]
    B --> C["Determine Base Config Path (plugins/claude-hud/config.json)"]
    B --> D["Determine Override Config Path (claude-hud.json)"]
    C --> E["Load Base Config File"]
    D --> F["Load Override Config File (if exists)"]
    E --> G["Validate & Sanitize Base Config"]
    F --> H["Validate & Sanitize Override Config"]
    G --> I["Merge Base Config with DEFAULT_CONFIG"]
    H --> J["Merge Result with Override Config"]
    I --> J
    J --> K["Final HudConfig Object"]
    K --> L["HUD Renders with Final Config"]

    subgraph "Configuration Files"
        C -- "Path: ~/.claude/plugins/claude-hud/config.json" --> E
        D -- "Path: ~/.claude/claude-hud.json" --> F
    end

    subgraph "Validation & Security"
        E -- "MAX_CONFIG_FILE_BYTES, MAX_CONFIG_NESTING_DEPTH" --> G
        F -- "MAX_CONFIG_FILE_BYTES, MAX_CONFIG_NESTING_DEPTH" --> H
        G -- "UNSAFE_CONFIG_KEYS filtering" --> I
        H -- "UNSAFE_CONFIG_KEYS filtering" --> J
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [src/config.ts:1-11](), [src/config.ts:153-169](), [dist/config.js:1-11](), [dist/config.js:153-169](), [tests/config.test.js:4-17]()

## The `/claude-hud:configure` Command

The `/claude-hud:configure` command provides an interactive wizard within Claude Code to guide users through common configuration changes. This command simplifies customization by offering:

*   **Presets**: Users can choose from "Full", "Essential", or "Minimal" presets to quickly set up their HUD.
*   **Language Selection**: Easy switching between English, Simplified Chinese (`zh-Hans`), and Traditional Chinese (`zh-Hant`).
*   **Toggle Elements**: Interactive prompts to enable or disable various HUD elements like tools activity, agent status, todo progress, and Git status.
*   **Custom Line**: An option to add a custom phrase to the HUD.
*   **Preview**: The wizard allows users to preview changes before saving them.

A key feature of the `/claude-hud:configure` command is its ability to **preserve advanced manual settings**. When a user runs the command, it reads the existing configuration, allows changes to guided options, and then writes back the updated configuration while leaving advanced settings (such as `colors.*`, `pathLevels`, `maxWidth`, `elementOrder`, `projectLineOrder`, and various thresholds) untouched if they were manually set. This ensures that users can leverage the interactive wizard without losing their fine-tuned customizations.

For a detailed explanation of the interactive configuration flows and how it handles manual overrides, see [The /configure Command](#6.3).

Sources: [README.md:131-143](), [README.md:155-175](), [README.zh.md:130-142](), [README.zh.md:154-174](), [commands/configure.md:6-18]()

### Interactive Configuration Flow

```mermaid
graph TD
    A["User runs /claude-hud:configure"] --> B{"Config Exists?"}
    B -- "No (New User)" --> C["Flow A: New User"]
    B -- "Yes (Existing Config)" --> D["Flow B: Update Config"]

    subgraph "Flow A: New User"
        C --> C1["Q1: Choose Layout (Expanded/Compact)"]
        C1 --> C2["Q2: Choose Preset (Full/Essential/Minimal)"]
        C2 --> C3["Q3: Choose Language (English/简体中文/繁體中文)"]
        C3 --> C4["Q4: Disable Elements (based on preset)"]
        C4 --> C5["Q5: Enable Elements (based on preset)"]
        C5 --> C6["Q6: Add Custom Line (Optional)"]
        C6 --> E["Generate New Config"]
    end

    subgraph "Flow B: Update Config"
        D --> D1["Q1: Disable Elements (currently enabled)"]
        D1 --> D2["Q2: Enable Elements (currently disabled)"]
        D2 --> D3["Q3: Choose Git Style"]
        D3 --> D4["Q4: Choose Layout/Reset"]
        D4 --> D5["Q5: Choose Language"]
        D5 --> D6["Q6: Add Custom Line (Optional)"]
        D6 --> F["Merge Changes with Existing Config"]
    end

    E --> G["Preserve Advanced Manual Settings"]
    F --> G
    G --> H["Write Updated config.json"]
    H --> I["HUD Reloads with New Config"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [commands/configure.md:42-136](), [commands/configure.md:140-157]()

---

