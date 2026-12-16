<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · page 2 CLI Reference · fetched 2026-11-22 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/authentication.mdx](docs/guides/authentication.mdx)
- [docs/packages/cli.mdx](docs/packages/cli.mdx)
- [packages/cli/src/capture/captureAttempt.ts](packages/cli/src/capture/captureAttempt.ts)
- [packages/cli/src/capture/contentExtractor.test.ts](packages/cli/src/capture/contentExtractor.test.ts)
- [packages/cli/src/cli.lifecycle.test.ts](packages/cli/src/cli.lifecycle.test.ts)
- [packages/cli/src/cli.ts](packages/cli/src/cli.ts)
- [packages/cli/src/cli.workspaceBuildGate.test.ts](packages/cli/src/cli.workspaceBuildGate.test.ts)
- [packages/cli/src/cliDispatchTestUtils.ts](packages/cli/src/cliDispatchTestUtils.ts)
- [packages/cli/src/commands/coreSkillContent.test.ts](packages/cli/src/commands/coreSkillContent.test.ts)
- [packages/cli/src/help.ts](packages/cli/src/help.ts)
- [packages/cli/src/utils/commandResult.ts](packages/cli/src/utils/commandResult.ts)
- [packages/cli/src/utils/dotEnv.test.ts](packages/cli/src/utils/dotEnv.test.ts)
- [packages/cli/src/utils/dotEnv.ts](packages/cli/src/utils/dotEnv.ts)
- [packages/cli/src/utils/jsonError.test.ts](packages/cli/src/utils/jsonError.test.ts)
- [packages/cli/src/utils/jsonError.ts](packages/cli/src/utils/jsonError.ts)
- [packages/cli/src/utils/render-success-state.test.ts](packages/cli/src/utils/render-success-state.test.ts)
- [packages/cli/src/utils/render-success-state.ts](packages/cli/src/utils/render-success-state.ts)
- [packages/cli/src/utils/workspaceBuildCheck.test.ts](packages/cli/src/utils/workspaceBuildCheck.test.ts)
- [packages/cli/src/utils/workspaceBuildCheck.ts](packages/cli/src/utils/workspaceBuildCheck.ts)
- [skills-manifest.json](skills-manifest.json)
- [skills/hyperframes-cli/SKILL.md](skills/hyperframes-cli/SKILL.md)
- [skills/hyperframes-cli/references/lint-validate-inspect.md](skills/hyperframes-cli/references/lint-validate-inspect.md)
- [skills/hyperframes-cli/references/preview-render.md](skills/hyperframes-cli/references/preview-render.md)
- [skills/media-use/audio/scripts/lib/heygen.mjs](skills/media-use/audio/scripts/lib/heygen.mjs)
- [skills/media-use/audio/scripts/lib/heygen.test.mjs](skills/media-use/audio/scripts/lib/heygen.test.mjs)
- [skills/media-use/audio/scripts/lib/tts.mjs](skills/media-use/audio/scripts/lib/tts.mjs)
- [skills/media-use/audio/scripts/lib/tts.test.mjs](skills/media-use/audio/scripts/lib/tts.test.mjs)

</details>



The `hyperframes` CLI is the command-line entry point for creating, previewing, checking, and rendering HyperFrames projects. This page provides a high-level map of the command suite, its loading model, and the shared conventions relevant to scripts and agents. For detailed workflows and command behavior, see the child pages linked below. [docs/packages/cli.mdx:1-13]()

Sources: [docs/packages/cli.mdx:1-13]()

## Command Architecture and Lazy Loading

The CLI uses `citty` to run commands. It checks root-level version requests before loading heavier modules, and maps command names to dynamic import functions so command modules can be loaded on demand. The entry point also loads permitted project `.env` settings before command handling proceeds. [packages/cli/src/cli.ts:50-85](), [packages/cli/src/cli.ts:141-157]()

### Subcommand Registry Overview

The root help groups commands by task. This table summarizes those groups; the child pages cover their areas in more detail. [packages/cli/src/help.ts:19-124]()

| Command group | Representative commands | Role |
|:---|:---|:---|
| Getting started | `init`, `add`, `capture`, `catalog`, `preview`, `render` | Create projects, use registry items, preview, and render. |
| Project | `lint`, `check`, `snapshot`, `keyframes`, `timeline`, `history` | Inspect, check, and work with project content. |
| Tooling | `benchmark`, `browser`, `doctor`, `clean`, `upgrade`, `update` | Manage the local environment and CLI upkeep. |
| Deploy | `cloud`, `lambda`, `cloudrun` | Access hosted and cloud rendering options. |
| AI & integrations | `skills`, `transcribe`, `models`, `tts`, `remove-background` | Work with AI-assisted and media workflows. |
| Account and settings | `auth`, `feedback`, `telemetry` | Manage credentials and CLI settings. |

Sources: [packages/cli/src/help.ts:19-124]()

**From user intent to CLI code entities**

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    IntentInit["\"Start a project\""]
    IntentReview["\"Find project problems\""]
    IntentDeploy["\"Render in the cloud\""]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    HelpGroups["\"GROUPS in packages/cli/src/help.ts\""]
    InitName["\"init\""]
    CheckName["\"check\""]
    CloudName["\"cloud\""]
    CommandLoaders["\"commandLoaders in packages/cli/src/cli.ts\""]
    CittyRunner["\"runCommand from citty\""]
  end

  IntentInit --> HelpGroups
  IntentReview --> HelpGroups
  IntentDeploy --> HelpGroups
  HelpGroups --> InitName
  HelpGroups --> CheckName
  HelpGroups --> CloudName
  InitName --> CommandLoaders
  CheckName --> CommandLoaders
  CloudName --> CommandLoaders
  CommandLoaders --> CittyRunner
```

Sources: [packages/cli/src/help.ts:19-124](), [packages/cli/src/cli.ts:84-85](), [packages/cli/src/cli.ts:141-157]()

## Agent-Friendly Design

Most commands accept `--json`; the CLI reference describes a `_meta` envelope for update information and machine-readable JSON errors. The installed CLI version is authoritative for accepted commands and flags: use `hyperframes help <command>` or `hyperframes <command> --help` to check its current usage. [docs/packages/cli.mdx:7-13](), [docs/packages/cli.mdx:46-69](), [docs/packages/cli.mdx:99-102]()

The entry point also handles piped-output `EPIPE` events rather than treating every closed output pipe as an uncaught crash. The `hyperframes-cli` skill describes using JSON output and non-zero failures in agent workflows. [packages/cli/src/cli.ts:3-24](), [skills/hyperframes-cli/SKILL.md:10-14]()

Sources: [docs/packages/cli.mdx:7-13](), [docs/packages/cli.mdx:46-69](), [docs/packages/cli.mdx:99-102](), [packages/cli/src/cli.ts:3-24](), [skills/hyperframes-cli/SKILL.md:10-14]()

## Project Configuration

At startup, the CLI loads project `.env` values through `loadProjectDotEnv` and then yields received provider keys where applicable. The loader limits project `.env` imports to an allowlist of provider and CLI settings; it does not overwrite environment values already set. [packages/cli/src/cli.ts:71-78](), [packages/cli/src/utils/dotEnv.ts:6-24](), [packages/cli/src/utils/dotEnv.ts:84-106]()

This project-level environment handling is separate from the CLI’s user configuration and credentials. The detailed child pages cover relevant command-specific options and configuration behavior. [packages/cli/src/cli.ts:71-78]()

Sources: [packages/cli/src/cli.ts:71-78](), [packages/cli/src/utils/dotEnv.ts:6-24](), [packages/cli/src/utils/dotEnv.ts:84-106]()

## Command Flow at a Glance

Root help presents commands in user-facing groups, while `commandLoaders` maps command names to dynamic imports. The CLI then delegates command execution to `runCommand` from `citty`. [packages/cli/src/help.ts:19-124](), [packages/cli/src/cli.ts:84-85](), [packages/cli/src/cli.ts:141-157]()

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    RequestPreview["\"Preview a composition\""]
    RequestValidate["\"Check project quality\""]
    RequestRender["\"Create a video file\""]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    PreviewCommand["\"preview\""]
    CheckCommand["\"check\""]
    RenderCommand["\"render\""]
    LoaderMap["\"commandLoaders\""]
    Citty["\"runCommand\""]
  end

  RequestPreview --> PreviewCommand
  RequestValidate --> CheckCommand
  RequestRender --> RenderCommand
  PreviewCommand --> LoaderMap
  CheckCommand --> LoaderMap
  RenderCommand --> LoaderMap
  LoaderMap --> Citty
```

Sources: [packages/cli/src/help.ts:19-124](), [packages/cli/src/cli.ts:84-85](), [packages/cli/src/cli.ts:141-157]()

## Detailed Command References

These child pages cover the CLI by workflow area:

- **[Project Initialization and Scaffolding](#2.1)** — `hyperframes init` and `hyperframes add`, including project setup and registry installs.
- **[Preview Server and Studio Launch](#2.2)** — `hyperframes preview` and `play`.
- **[Rendering Command](#2.3)** — `hyperframes render` and its rendering modes and options.
- **[AI and Media Commands](#2.4)** — AI and media workflows, including transcription, speech, and media processing.
- **[Diagnostics, Validation and Check Gate](#2.5)** — `check`, linting, snapshots, and related diagnostic commands.
- **[Telemetry, Canary and Update System](#2.6)** — Telemetry, update checks, and related lifecycle behavior.

Sources: [packages/cli/src/help.ts:19-124](), [packages/cli/src/cli.ts:145-157]()

---

