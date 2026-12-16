<!-- source: DeepWiki mcp.deepwiki.com · repo jjbott/RocketLeagueReplayParser · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [RocketLeagueReplayParser/Replay.cs](RocketLeagueReplayParser/Replay.cs)
- [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj](RocketLeagueReplayParser/RocketLeagueReplayParser.csproj)

</details>



## Purpose and Scope

`RocketLeagueReplayParser` is a cross-platform .NET library and companion command-line interface (CLI) designed to parse binary Rocket League replay files (`.replay`) into structured C# objects [README.md:1-6](). These objects can be inspected programmatically or serialized into JSON format [README.md:1-2](). The solution targets .NET Standard 2.0 and .NET Framework 4.6.2 [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-3]().

This page provides a high-level overview of the library architecture, the replay file structure at a glance, and links to detailed child pages.

For details on NuGet installation, building the solution, and basic code usage like `Replay.Deserialize`, see [Getting Started](#1.1).
For details on the command-line utility execution flow, flag options (`--fileoutput`, `--d`, `--raw`), and publishing scripts, see [Console Application (CLI)](#1.2).

Sources: [README.md:1-6](), [RocketLeagueReplayParser/RocketLeagueReplayParser.csproj:1-3]()

---

## High-Level Architecture

The repository is organized around a core parser library (`RocketLeagueReplayParser`), a front-end CLI application (`RocketLeagueReplayParser.Console`), and a test suite. The orchestration of deserialization starts in `Replay`, which coordinates header parsing, metadata extraction, class hierarchy resolution, and network stream decoding [RocketLeagueReplayParser/Replay.cs:10-160]().

Diagram: System Component Architecture
```mermaid
graph TD
    CLI["RocketLeagueReplayParser.Console"] --> Lib["RocketLeagueReplayParser Library"]
    Tests["Test Suite"] --> Lib
    Lib --> ReplayCls["Replay (Replay.cs)"]
    ReplayCls --> PropDict["PropertyDictionary (Property.cs)"]
    ReplayCls --> NetStream["Network Stream (BitReader.cs)"]
    ReplayCls --> ClassNet["ClassNetCache (ClassNetCache.cs)"]
```
Sources: [RocketLeagueReplayParser/Replay.cs:10-160]()

---

## Replay File Format at a Glance

A Rocket League replay file is split into distinct binary sections processed sequentially by `Replay.Deserialize` [RocketLeagueReplayParser/Replay.cs:63-160](). 

1. **Part 1 (Header & Metadata)**: Contains length descriptors, CRCs, engine and licensee versions, and a `PropertyDictionary` holding game metadata (match time, maps, player names, team sizes) [RocketLeagueReplayParser/Replay.cs:43-61]().
2. **Part 2 (Body & Network Stream)**: Contains levels, keyframes, the compressed network stream payload (`NetworkStream`), debug strings, tick marks, package lists, object strings, name tables, class indexes, and net cache structures [RocketLeagueReplayParser/Replay.cs:67-152]().

Diagram: Replay Deserialization Flow
```mermaid
graph TD
    Stream["Binary Stream"] --> DeserializeHeader["Replay.DeserializeHeader()"]
    DeserializeHeader --> Part1["Part 1: Header & Properties"]
    DeserializeHeader --> Part2["Part 2: Body & Metadata"]
    Part2 --> Levels["Levels & KeyFrames"]
    Part2 --> NetStream["Compressed NetworkStream"]
    Part2 --> NameTables["Objects & Names Arrays"]
    Part2 --> ClassNetCache["ClassNetCache Hierarchies"]
```
Sources: [RocketLeagueReplayParser/Replay.cs:43-152]()

---

## Child Pages

- [Getting Started](#1.1) — Installing the NuGet package, building the solution, and using `Replay.Deserialize` and `JsonSerializer` from code.
- [Console Application (CLI)](#1.2) — `RocketLeagueReplayParser.Console`: `Program.cs` execution flow, `Options.cs` flags (`--fileoutput`, `--d`, `--raw`), and release publishing scripts.

---

