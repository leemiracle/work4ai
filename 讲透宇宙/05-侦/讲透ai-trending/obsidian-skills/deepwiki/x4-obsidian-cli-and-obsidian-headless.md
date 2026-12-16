<!-- source: DeepWiki mcp.deepwiki.com · repo obsidianmd/obsidian-skills · extra page obsidian-cli and obsidian-headless · fetched 2026-12-07 -->

# obsidian-cli and obsidian-headless

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/obsidian/skills/obsidian-cli/SKILL.md](plugins/obsidian/skills/obsidian-cli/SKILL.md)
- [plugins/obsidian/skills/obsidian-headless/SKILL.md](plugins/obsidian/skills/obsidian-headless/SKILL.md)

</details>



## Purpose and Scope

This page details the implementation, syntax, and operational patterns for the tool-backed skills `obsidian-cli` and `obsidian-headless` [plugins/obsidian/skills/obsidian-cli/SKILL.md:1-142] [plugins/obsidian/skills/obsidian-headless/SKILL.md:1-80] located in the `obsidian-skills` repository. 

- **`obsidian-cli`**: Integrates with a running Obsidian desktop application via its local control socket to perform file mutations, vault searches, note reads, and plugin/theme development tasks (such as DOM inspection and plugin reloading).
- **`obsidian-headless` (`ob`)**: Provides a Node.js-based headless execution layer for Obsidian Sync and Obsidian Publish, enabling server, container, and CI/CD automation without requiring the graphical desktop app.

Sources: [plugins/obsidian/skills/obsidian-cli/SKILL.md:1-141](), [plugins/obsidian/skills/obsidian-headless/SKILL.md:1-79]()

---

## Obsidian Desktop CLI (`obsidian`)

The `obsidian` command-line interface communicates directly with a running instance of the Obsidian desktop application [plugins/obsidian/skills/obsidian-cli/SKILL.md:8-12]. 

### Environment and Execution Constraints
- **Availability & Installation**: Ships natively with the Obsidian installer [plugins/obsidian/skills/obsidian-cli/SKILL.md:12]. It must not be confused with the unrelated npm package `obsidian-cli` [plugins/obsidian/skills/obsidian-cli/SKILL.md:12].
- **WSL Considerations**: On Windows Subsystem for Linux (WSL), execution must target `Obsidian.com` rather than `Obsidian.exe` to ensure output is correctly captured through the console wrapper [plugins/obsidian/skills/obsidian-cli/SKILL.md:14].
- **Exit Status Semantics**: The CLI invariably returns an exit status code of `0` even when a command fails; consumers must parse the standard output streams to verify success [plugins/obsidian/skills/obsidian-cli/SKILL.md:16].

### Syntax and Parameter Rules
- **Parameters vs. Flags**: Parameters accept values using `=` (e.g., `obsidian create name="Note"`) [plugins/obsidian/skills/obsidian-cli/SKILL.md:26-30]. Flags operate as boolean switches without values (e.g., `overwrite`, `open`) [plugins/obsidian/skills/obsidian-cli/SKILL.md:32-36].
- **String Escaping**: Within the `content=` parameter, escape sequences like `\n` and `\t` are aggressively interpolated without a robust escape mechanism, making it unsuitable for raw binary data or backslash-heavy payloads (like LaTeX `\theta` or Windows paths) exceeding 4 KB [plugins/obsidian/skills/obsidian-cli/SKILL.md:42].
- **File Targeting**: Supports `file=<name>` (resolved like wikilinks) and `path=<path>` (exact path from the vault root) [plugins/obsidian/skills/obsidian-cli/SKILL.md:46-52].
- **Output Modifier Ordering**: Format flags (`--json`, `--md`, `--tsv`, `--csv`) and action flags (`--copy`) must be positioned immediately **after** the command name, failing with lookup errors if placed before commands or prior to `vault=` specifications [plugins/obsidian/skills/obsidian-cli/SKILL.md:86-93].

```mermaid
title "Natural Language Space to Code Entity Space: Vault Query & Modification"
graph TD
    UserRequest[""User asks to search vault and copy output""] --> CLI[""obsidian CLI Binary""]
    CLI --> ParseTarget[""vault=My Vault""]
    CLI --> ParseCmd[""search query=TODO""]
    CLI --> ParseMod[""--copy""]
    ParseTarget --> Socket[""Obsidian Local Desktop Socket""]
    ParseCmd --> Socket
    ParseMod --> Socket
    Socket --> AppContext[""App Running Instance""]
    
    style UserRequest fill:none,stroke:#000,stroke-width:1px
    style CLI fill:none,stroke:#000,stroke-width:1px
    style Socket fill:none,stroke:#000,stroke-width:1px
    style AppContext fill:none,stroke:#000,stroke-width:1px
```

Sources: [plugins/obsidian/skills/obsidian-cli/SKILL.md:8-93]()

---

## Plugin Development and Debugging Commands

The `obsidian-cli` skill provides specialized hooks for theme and plugin development workflows inside the active Obsidian application context [plugins/obsidian/skills/obsidian-cli/SKILL.md:95-97].

| Command Pattern | Action Performed | Code Reference |
|-----------------|------------------|----------------|
| `obsidian dev:debug on` | Enables global console capture for developer workflows | [plugins/obsidian/skills/obsidian-cli/SKILL.md:99]() |
| `obsidian plugin:reload id=<plugin-id>` | Reloads a specified plugin to pick up code modifications | [plugins/obsidian/skills/obsidian-cli/SKILL.md:103]() |
| `obsidian dev:errors` | Captures and prints runtime plugin errors | [plugins/obsidian/skills/obsidian-cli/SKILL.md:107]() |
| `obsidian dev:screenshot` | Captures application viewport and outputs file path | [plugins/obsidian/skills/obsidian-cli/SKILL.md:111]() |
| `obsidian dev:dom selector=<sel> text` | Inspects DOM elements matching a CSS selector | [plugins/obsidian/skills/obsidian-cli/SKILL.md:112]() |
| `obsidian dev:console level=error` | Filters and inspects console output logs | [plugins/obsidian/skills/obsidian-cli/SKILL.md:116]() |
| `obsidian eval code=<JS>` | Executes raw JavaScript in the Obsidian `app` context | [plugins/obsidian/skills/obsidian-cli/SKILL.md:126]() |

Sources: [plugins/obsidian/skills/obsidian-cli/SKILL.md:95-141]()

---

## Obsidian Headless (`ob`)

The `obsidian-headless` skill exposes the `ob` command-line tool, enabling remote server, headless container, and CI/CD operations for Obsidian Sync and Publish without running the desktop interface [plugins/obsidian/skills/obsidian-headless/SKILL.md:6-8].

### Requirements & Authentication
- **Runtime Dependency**: Requires Node.js version 22 or later [plugins/obsidian/skills/obsidian-headless/SKILL.md:14].
- **Subscription Model**: Both Obsidian Sync and Obsidian Publish require an active subscription tier tied to the authenticated user account [plugins/obsidian/skills/obsidian-headless/SKILL.md:16].
- **Session Management**: `ob login` prompts interactively for credentials and 2FA tokens; automated scripts should leverage pre-established auth configurations rather than passing passwords via CLI flags [plugins/obsidian/skills/obsidian-headless/SKILL.md:20-22].

### Sync Subsystem Execution
Headless sync manipulates local vault files against remote encrypted or standard vaults [plugins/obsidian/skills/obsidian-headless/SKILL.md:28-46]. 

- **Conflict Warning**: Concurrent execution of desktop Sync and headless `ob sync` on the same physical vault path is unsupported and causes data corruption or sync conflicts [plugins/obsidian/skills/obsidian-headless/SKILL.md:30].
- **Key Commands**:
  - `ob sync-setup --vault <name> --path <dir>`: Links a local directory to a remote vault [plugins/obsidian/skills/obsidian-headless/SKILL.md:35].
  - `ob sync --path <dir>`: Performs a single-pass synchronization cycle [plugins/obsidian/skills/obsidian-headless/SKILL.md:36].
  - `ob sync --path <dir> --continuous`: Runs a long-lived synchronization daemon watching file alterations [plugins/obsidian/skills/obsidian-headless/SKILL.md:37].

### Publish Subsystem Execution
Headless publishing facilitates static export and deployment of markdown notes to Obsidian Publish sites [plugins/obsidian/skills/obsidian-headless/SKILL.md:63-79].

- **Property Filtering**: By default, `ob publish` strictly limits publication to files containing the frontmatter property `publish: true` [plugins/obsidian/skills/obsidian-headless/SKILL.md:70].
- **Safety Checks**: The `--dry-run` flag should always precede production deployments to review affected site assets prior to executing `ob publish --yes` [plugins/obsidian/skills/obsidian-headless/SKILL.md:66-70].

```mermaid
title "Natural Language Space to Code Entity Space: Headless Synchronization Pipeline"
graph TD
    Intent[""User wants continuous headless sync on server""] --> ObBin[""Node.js Binary ob""]
    ObBin --> Setup[""ob sync-setup --vault Research --path /var/vaults""]
    ObBin --> Daemon[""ob sync --path /var/vaults --continuous""]
    Setup --> RemoteAPI[""Obsidian Remote Sync API""]
    Daemon --> RemoteAPI
    Daemon --> LocalFS[""Local File System /var/vaults""]
    
    style Intent fill:none,stroke:#000,stroke-width:1px
    style ObBin fill:none,stroke:#000,stroke-width:1px
    style Daemon fill:none,stroke:#000,stroke-width:1px
    style RemoteAPI fill:none,stroke:#000,stroke-width:1px
    style LocalFS fill:none,stroke:#000,stroke-width:1px
```

Sources: [plugins/obsidian/skills/obsidian-headless/SKILL.md:6-79]()

---

