<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- assets/pipeline-en.svg
- assets/pipeline-en.webp
- assets/pipeline.svg
- assets/pipeline.webp
- assets/reelbench-first-screen.png

</details>



`shuohao-skills` is a collection of agent skills designed to bridge raw novels and AI short-drama production assets [README.md:9-12](). Tailored for AI coding agents like Claude Code and Codex [README.md:9-12](), the framework converts text into structured television adaptation outlines, character bibles, scene and prop art bibles, screenplays, and fully timed production storyboards [README.md:13-24]().

## Pipeline Topology & Artifact Flow

The production pipeline enforces a strict directional topology: the adaptation outline converges the narrative structure; character, art, and script passes iterate concurrently; and the storyboard acts as a deterministic output layer [README.md:13-15](). Each stage communicates via well-defined JSON artifacts (`outline.json`, `cast.json`, `art.json`, `script.json`, `storyboard.json`) [README.md:43]().

```mermaid
graph TD
    SourceNovel["SourceNovel"] --> NovelOutline["skills/novel-outline/"]
    NovelOutline --> OutlineJson["outline.json"]
    OutlineJson --> NovelCharacters["skills/novel-characters/"]
    OutlineJson --> NovelArt["skills/novel-art/"]
    OutlineJson --> NovelScript["skills/novel-script/"]
    NovelCharacters --> CastJson["cast.json"]
    NovelArt --> ArtJson["art.json"]
    NovelScript --> ScriptJson["script.json"]
    ScriptJson --> NovelStoryboard["skills/novel-storyboard/"]
    NovelStoryboard --> StoryboardJson["storyboard.json"]
    StoryboardJson --> ExportPack["exportPack() / manifest.json"]
```
*Sources: [README.md:13-24](), [README.en.md:16-26]()*

## Repository Layout & Execution Infrastructure

The repository is organized into self-contained skill directories under `skills/`, accompanied by cross-cutting orchestration utilities under `scripts/` [README.md:86-126](). The zero-dependency Node.js environment requires no external `npm install` steps, executing standard library scripts directly against model session quotas [README.md:104-111]().

```mermaid
graph TD
    CliInstall["scripts/install.sh"] --> Symlink["symlinkToClaudeOrCodex"]
    CliReport["scripts/report.mjs"] --> Assembler["renderReportHtml()"]
    Assembler --> ScopePrefix["applyScopePrefix()"]
    Assembler --> ProxyScript["wrapScopingProxy()"]
    Assembler --> RebaseImages["rebaseAssetPaths()"]
    Selftest["scripts/selftest.mjs"] --> ZeroModelAssertions["runDeterministicAssertions()"]
```
*Sources: [README.md:40-57](), [README.md:86-96](), [README.md:121-137]()*

## Child Pages & Navigation

For deeper technical specifications, implementation internals, and operational guides, consult the child pages:
- [Getting Started & Installation](#1.1) — Covers Node >=18 zero-dependency setup, `scripts/install.sh` symlinking into Claude Code and Codex, uninstallation workflows, and per-skill invocation.
- [Pipeline Architecture & Data Contracts](#1.2) — Details directional data flows (`outline` -> `characters`/`art`/`script` -> `storyboard`) and the JSON contracts (`outline.json`, `cast.json`, `art.json`, `script.json`, `storyboard.json`).
- [Skill Directory Convention](#1.3) — Explains the standard layout of `skills/<name>/` (`SKILL.md`, `scripts/`, `references/`, `examples/`, `assets/`) and on-demand agent loading patterns.

*Sources: [README.md:81-126]()*

---

