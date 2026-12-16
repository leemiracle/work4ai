<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · page 11 AI Skills System · fetched 2026-11-22 -->

# AI Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [docs/guides/authentication.mdx](docs/guides/authentication.mdx)
- [docs/packages/cli.mdx](docs/packages/cli.mdx)
- [gemini-extension.json](gemini-extension.json)
- [packages/cli/src/capture/captureAttempt.ts](packages/cli/src/capture/captureAttempt.ts)
- [packages/cli/src/capture/contentExtractor.test.ts](packages/cli/src/capture/contentExtractor.test.ts)
- [packages/cli/src/commands/coreSkillContent.test.ts](packages/cli/src/commands/coreSkillContent.test.ts)
- [packages/cli/src/commands/skills.test.ts](packages/cli/src/commands/skills.test.ts)
- [packages/cli/src/commands/skills.ts](packages/cli/src/commands/skills.ts)
- [packages/cli/src/utils/dotEnv.test.ts](packages/cli/src/utils/dotEnv.test.ts)
- [packages/cli/src/utils/dotEnv.ts](packages/cli/src/utils/dotEnv.ts)
- [packages/cli/src/utils/skillsManifest.test.ts](packages/cli/src/utils/skillsManifest.test.ts)
- [packages/cli/src/utils/skillsManifest.ts](packages/cli/src/utils/skillsManifest.ts)
- [packages/cli/src/utils/skillsUpdateCheck.test.ts](packages/cli/src/utils/skillsUpdateCheck.test.ts)
- [packages/cli/src/utils/skillsUpdateCheck.ts](packages/cli/src/utils/skillsUpdateCheck.ts)
- [plugin.json](plugin.json)
- [skills-manifest.json](skills-manifest.json)
- [skills/hyperframes-cli/SKILL.md](skills/hyperframes-cli/SKILL.md)
- [skills/hyperframes-cli/references/lint-validate-inspect.md](skills/hyperframes-cli/references/lint-validate-inspect.md)
- [skills/hyperframes-cli/references/preview-render.md](skills/hyperframes-cli/references/preview-render.md)
- [skills/media-use/audio/scripts/lib/heygen.mjs](skills/media-use/audio/scripts/lib/heygen.mjs)
- [skills/media-use/audio/scripts/lib/heygen.test.mjs](skills/media-use/audio/scripts/lib/heygen.test.mjs)
- [skills/media-use/audio/scripts/lib/tts.mjs](skills/media-use/audio/scripts/lib/tts.mjs)
- [skills/media-use/audio/scripts/lib/tts.test.mjs](skills/media-use/audio/scripts/lib/tts.test.mjs)

</details>



## Purpose and scope

HyperFrames’ AI skills system provides framework-specific guidance to coding agents (such as Claude Code, Cursor, and Gemini) that create or edit videos [plugin.json:4-4](). Skills translate a natural-language request into HyperFrames conventions for composition structure, animation, media handling, and the CLI work loop. The core `/hyperframes` skill serves as the primary entry point, routing requests to specialized domain skills and creation workflows [skills/hyperframes/SKILL.md:8-14]().

This page provides a high-level overview of how skills are organized, installed via `hyperframes skills` [packages/cli/src/commands/skills.ts:34-39](), and mapped to agent integrations `.claude` and `.agents` plugin mirrors. As a parent page, it introduces the subsystem and links to child pages for detailed guidance.

Sources: [plugin.json:4-4](), [skills/hyperframes/SKILL.md:8-14](), [packages/cli/src/commands/skills.ts:34-39]()

## Skills directory and distribution

The repository houses agent guidance inside the `skills/` directory, which maintains structured `SKILL.md` documents, rule references, and blueprint scripts [skills/hyperframes-cli/SKILL.md:6-7](). The published skill set is indexed in `skills-manifest.json`, tracking hashes and file counts for modules like `figma`, `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, and `media-use` [skills-manifest.json:3-39]().

Skills can be installed globally or per-project using the CLI command suite [packages/cli/src/commands/skills.ts:34-39](). The `hyperframes skills` command manages core and on-demand installations, leveraging tools like `skills@1.5.13` under the hood to populate agent stores like `~/.claude/skills` and `~/.agents/skills` [packages/cli/src/commands/skills.ts:126-147]().

| Layer | Role | Code / Path |
|---|---|---|
| `skills/` | Skill source instructions and references for agent behavior | [skills/hyperframes-cli/SKILL.md:6-7]() |
| `skills-manifest.json` | Published skill metadata, version hashes, and file counts | [skills-manifest.json:1-41]() |
| `hyperframes skills` | CLI command suite for checking, updating, and adding skills | [packages/cli/src/commands/skills.ts:34-39]() |
| Plugin configuration | Agent manifest definitions for cross-platform integration | [plugin.json:1-14](), [gemini-extension.json:1-5]() |

Sources: [skills-manifest.json:1-41](), [packages/cli/src/commands/skills.ts:34-39](), [plugin.json:1-14](), [gemini-extension.json:1-5]()

## How skills bridge requests to code

Skills connect natural-language intent directly to codebase entities, ensuring that prompts result in valid HyperFrames DOM contracts, runtime bindings, and validation checks. For example, a request for a timed visual element maps to `class=clip` with `data-start` and `data-duration` attributes [skills/hyperframes/SKILL.md:18-23]().

Diagram: Natural Language to Composition Entities
```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    request[""Create a 10-second video""]
    timed[""Add a timed title""]
    motion[""Fade in the title""]
    inspect[""Check the result""]
  end
  subgraph CodeEntitySpace["Code Entity Space"]
    root[""data-duration on root composition""]
    clip[""class=clip with data-start and data-duration""]
    timeline[""window.__timelines[data-composition-id]""]
    gate[""npx hyperframes check --json""]
  end
  request --> root
  timed --> clip
  motion --> timeline
  inspect --> gate
```
Sources: [skills/hyperframes/SKILL.md:18-23](), [skills/hyperframes/SKILL.md:43-48]()

Similarly, creation workflows map high-level editorial directives onto specific CLI orchestration commands (`npx hyperframes init`, `npx hyperframes check`, and `npx hyperframes render`) [skills/hyperframes-cli/SKILL.md:20-29]().

Diagram: Agent Workflow to CLI Entities
```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    brief[""Make a product intro""]
    source[""Use this website as source""]
    review[""Let me review before delivery""]
  end
  subgraph CodeEntitySpace["Code Entity Space"]
    entry[""/hyperframes skill""]
    scaffold[""npx hyperframes init""]
    capture[""npx hyperframes capture URL --json""]
    check[""npx hyperframes check --json""]
    preview[""npx hyperframes preview""]
    render[""npx hyperframes render""]
  end
  brief --> entry
  entry --> scaffold
  source --> capture
  entry --> check
  review --> preview
  preview --> render
```
Sources: [skills/hyperframes/SKILL.md:10-12](), [skills/hyperframes-cli/SKILL.md:20-29]()

## Skill families

The skill catalog is categorized into core composition standards, specialized workflows, and asset integration modules. Each family provides targeted guardrails and scripts for coding agents:

- **Core Composition and Animation**: Teaches HTML composition structure, data attributes, frame adapters, GSAP timeline usage, and deterministic rendering rules.
- **Creation Workflow Skills**: Guides end-to-end video generation tasks such as `product-launch-video`, `slideshow`, `talking-head-recut`, and `motion-graphics`.
- **Website Capture Skill**: Instructs agents on executing two-pass Puppeteer website captures, parsing content, downloading assets, and generating storyboards.
- **Media, Audio, Creative and Figma Skills**: Manages LUTs, voice/TTS integration, background music registries, and Figma-to-HTML conversion workflows.

For detailed documentation on each domain, see the child pages:
- [Core Composition and Animation Skills](#11.1)
- [Creation Workflow Skills](#11.2)
- [Website Capture Skill](#11.3)
- [Media, Audio, Creative and Figma Skills](#11.4)

Sources: [skills-manifest.json:3-39](), [skills/hyperframes/SKILL.md:1-48]()

## Agent workflow and validation

Skills enforce a strict verification loop before any video rendering takes place. Agents are instructed to run static analysis, inspect layout/contrast via headless browser checks, and present a live preview before outputting final video artifacts [skills/hyperframes-cli/SKILL.md:35-44]().

Diagram: Agent Validation and Render Loop
```mermaid
flowchart LR
  request[""User request""] --> route[""/hyperframes""]
  route --> author[""Author composition""]
  author --> lint[""npx hyperframes lint""]
  lint --> check[""npx hyperframes check --json""]
  check --> snapshot[""npx hyperframes snapshot""]
  snapshot --> preview[""npx hyperframes preview""]
  preview --> decision[""User approval""]
  decision --> render[""npx hyperframes render""]
```
Sources: [skills/hyperframes/SKILL.md:43-48](), [skills/hyperframes-cli/SKILL.md:35-44](), [skills/hyperframes-cli/references/lint-validate-inspect.md:3-4]()

## Installation and maintenance

The CLI supports managing skills via `npx hyperframes skills` [packages/cli/src/commands/skills.ts:34-39](). By default, updates refresh the core package set (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`), while external domain skills can be pulled on demand. Background checks warn agents and users when installed skill versions lag behind the active CLI release [docs/packages/cli.mdx:74-83]().

Sources: [docs/packages/cli.mdx:74-83](), [packages/cli/src/commands/skills.ts:34-39]()

## Child pages

- [Core Composition and Animation Skills](#11.1) — references, rules, blueprints, adapters, and analysis scripts for core runtime behavior.
- [Creation Workflow Skills](#11.2) — workflow scripts and sub-agents for specific video production verticals.
- [Website Capture Skill](#11.3) — two-pass Puppeteer capture, asset downloaders, and DESIGN.md storyboard generation.
- [Media, Audio, Creative and Figma Skills](#11.4) — resolution rules, LUTs, TTS pipelines, and Figma-to-HyperFrames integration.

Sources: [docs/packages/cli.mdx:7-37](), [skills/hyperframes/SKILL.md:1-48]()

---

