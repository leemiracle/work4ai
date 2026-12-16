<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/cli · page 9 Glossary · fetched 2026-12-14 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [SDK.md](SDK.md)
- [skill/SKILL.md](skill/SKILL.md)
- [src/args.ts](src/args.ts)
- [src/auth/setup.ts](src/auth/setup.ts)
- [src/commands/auth/login.ts](src/commands/auth/login.ts)
- [src/commands/help.ts](src/commands/help.ts)
- [src/commands/image/generate.ts](src/commands/image/generate.ts)
- [src/commands/music/generate.ts](src/commands/music/generate.ts)
- [src/commands/speech/synthesize.ts](src/commands/speech/synthesize.ts)
- [src/commands/text/chat.ts](src/commands/text/chat.ts)
- [src/commands/video/generate.ts](src/commands/video/generate.ts)
- [src/errors/codes.ts](src/errors/codes.ts)
- [src/main.ts](src/main.ts)
- [src/registry.ts](src/registry.ts)
- [src/types/api.ts](src/types/api.ts)
- [test/args.test.ts](test/args.test.ts)

</details>



This page defines codebase-specific terminology, architectural concepts, and domain jargon used throughout the `mmx-cli` project. It serves as a reference for onboarding engineers to understand how natural language concepts map to internal code entities.

## Core Concepts & Jargon

### Command Path
A `CommandPath` is an array of strings representing the hierarchical route to a specific command. For example, `mmx video generate` results in a path of `['video', 'generate']`.
*   **Implementation**: Resolved via `scanCommandPath` in `src/args.ts` and matched against the `CommandNode` trie in `src/registry.ts`.
*   **Code Pointer**: [src/registry.ts:72-81](), [src/registry.ts:48-58](), [src/args.ts:44-44]()

### Resource
The top-level grouping in the CLI grammar (e.g., `text`, `image`, `video`, `speech`, `music`). In the `CommandRegistry`, these are the first-level children of the `root` node.
*   **Code Pointer**: [src/registry.ts:40-46]()

### Skill
A set of metadata and instructions (located in `skill/SKILL.md`) that allows AI agents (like Cursor, Claude Code, or OpenClaw) to discover and use the CLI as a tool. It defines required flags like `--non-interactive` and `--quiet` for agentic use.
*   **Code Pointer**: [skill/SKILL.md:1-42]()

### Base Response (`base_resp`)
A standard envelope returned by MiniMax APIs containing `status_code` and `status_msg`. The CLI treats a non-zero `status_code` as an application-level error even if the HTTP status is 200.
*   **Code Pointer**: [src/types/api.ts:305-308]()

---

## Architectural Mapping

The following diagram bridges the gap between the user's natural language command and the internal classes/functions that handle the request.

### Command Execution Lifecycle
"How a string in the terminal becomes an API request."

```mermaid
graph TD
    User["User Input: 'mmx text chat'"] --> Main["main() in src/main.ts"]
    Main --> Scanner["scanCommandPath() in src/args.ts"]
    Scanner --> Registry["CommandRegistry.resolve() in src/registry.ts"]
    Registry --> Node["CommandNode (text -> chat)"]
    Node --> Def["defineCommand() in src/commands/text/chat.ts"]
    Def --> Parser["parseFlags() in src/args.ts"]
    Parser --> Execute["command.run() / execute()"]
    Execute --> Req["requestJson() in src/client/http.ts"]
    Req --> Endpoint["chatEndpoint() in src/client/endpoints.ts"]
```
**Sources**: [src/main.ts:44-84](), [src/registry.ts:72-128](), [src/commands/text/chat.ts:156-179](), [src/command.ts:31-41]()

---

## Technical Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events. Used for streaming text generation via `parseSSE`. | [src/client/stream.ts:1-10](), [src/commands/text/chat.ts:4]() |
| **Thinking Block** | A specific content block type (`thinking`) used by models to output internal reasoning before the final answer. | [src/types/api.ts:5]() |
| **Region** | The geographic API endpoint target (`global` vs `cn`). | [src/config/schema.ts:1-4]() |
| **Auto-Forwarding** | Registry logic that resolves `mmx quota` to `mmx quota show` if it's the only child. | [src/registry.ts:87-93]() |
| **Dual Region Probe** | The process in `detectRegion` that checks both `api.minimax.io` and `api.minimaxi.com` to validate an API key. | [src/commands/auth/login.ts:140-143](), [src/config/detect-region.ts:1-10]() |
| **SEF Mode** | Start-End Frame interpolation in video generation, enabled by providing both `--first-frame` and `--last-frame`. | [src/commands/video/generate.ts:24-24](), [src/commands/video/generate.ts:96-105]() |
| **S2V Mode** | Subject-to-Video generation for character consistency, enabled by `--subject-image`. | [src/commands/video/generate.ts:25-25](), [src/commands/video/generate.ts:108-110]() |

---

## Data Flow: Authentication & Configuration

This diagram maps the relationship between configuration files and the internal `Config` object used by the HTTP client.

### Configuration Resolution
"How the CLI decides which API Key and Region to use."

```mermaid
graph LR
    subgraph Filesystem["Filesystem (~/.mmx/)"]
        C[("ConfigFile in config.json")]
        K[("OAuthCredentials in credentials.json")]
    end

    subgraph Logic["src/config/loader.ts"]
        Load["loadConfig()"]
        Read["readConfigFile()"]
    end

    subgraph Runtime["src/auth/setup.ts"]
        Ensure["ensureAuth()"]
        ConfigObj["Config Object"]
    end

    C --> Read
    Read --> Load
    K --> Ensure
    Load --> ConfigObj
    ConfigObj --> Ensure
    Ensure --> AuthHeader["Authorization: Bearer ..."]
```
**Sources**: [src/config/loader.ts:35-50](), [src/auth/setup.ts:27-62](), [src/commands/auth/login.ts:157-162](), [src/auth/credentials.ts:1-15]()

---

## Command Registry Structure

The `CommandRegistry` uses a Trie (Prefix Tree) to store and resolve commands.

*   **`CommandNode`**: A recursive interface containing an optional `Command` object and a `Map` of child nodes. [src/registry.ts:34-37]()
*   **Alias-only Group**: A resolution logic where if multiple subcommands point to the same implementation (e.g., `search query` and `search web`), the registry resolves them identically. [src/registry.ts:98-105]()
*   **Help Rendering**: The registry includes private helpers `bold`, `accent`, and `dim` that use ANSI escape codes (e.g., `\x1b[1m`) only when `out.isTTY` is true. [src/registry.ts:136-138]()

**Sources**: [src/registry.ts:39-128]()

---

## AI Generation Definitions

*   **Subject Reference**: A parameter used in Image and Video generation to maintain consistency (e.g., character consistency). [src/types/api.ts:158-163](), [src/commands/image/generate.ts:106-129]()
*   **Lyrics Optimizer**: A boolean flag in music generation that triggers the model to auto-generate or refine lyrics based on the prompt. [src/types/api.ts:212](), [src/commands/music/generate.ts:25-25]()
*   **Thinking Indicator**: A terminal UI component (spinner) that animates while the model is in the "thinking" phase of a chat response. It uses Braille characters and HSL-to-RGB color shifting. [src/commands/text/chat.ts:45-90]()
*   **AIGC Watermark**: A digital watermark embedded in generated images, video, or music to identify them as AI-generated content for provenance. [src/types/api.ts:156](), [src/types/api.ts:224](), [src/commands/image/generate.ts:29-29]()
*   **Hex Output**: A transfer format where audio data is returned as a hex-encoded string in the JSON response, which the CLI then decodes and saves as a binary file. [src/commands/speech/synthesize.ts:70-70](), [src/output/audio.ts:1-15]()

**Sources**: [src/types/api.ts:1-309](), [src/commands/text/chat.ts:25-90](), [src/commands/video/generate.ts:15-31](), [src/commands/music/generate.ts:16-47]()