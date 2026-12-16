<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/YuE · page 5 Agent Skill: yue2-music · fetched 2026-11-19 -->

# Agent Skill: yue2-music

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/yue2-music/SKILL.md](skills/yue2-music/SKILL.md)
- [skills/yue2-music/agents/openai.yaml](skills/yue2-music/agents/openai.yaml)

</details>



The `yue2-music` agent package (`skills/yue2-music/SKILL.md`) defines a structured, reproducible contract for generating, covering, transcribing, and editing songs using YuE2 and supporting tools like SheetSage2 and MERT-v2 [skills/yue2-music/SKILL.md:1-4](). It bridges natural language prompts and human musical intent into concrete, verifiable artifacts including symbolic ABC notation, semantic token plans, and 48 kHz stereo audio [skills/yue2-music/SKILL.md:6-30]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLReq[""Musical Request / Style & Lyrics""]
        NLEdit[""Editing Instructions & Invariants""]
    end

    subgraph "Code Entity Space"
        Skill[""skills/yue2-music/SKILL.md""]
        RunScript[""scripts/run_yue2.py""]
        TransScript[""scripts/transcribe.py""]
        ToolsScript[""scripts/abc_tools.py""]
        Common[""scripts/common.py""]
    end

    NLReq --> Skill
    NLEdit --> Skill
    Skill -->|"Generation & Planning"| RunScript
    Skill -->|"Transcription"| TransScript
    Skill -->|"Symbolic Inspection/Editing"| ToolsScript
    RunScript --> Common
    TransScript --> Common
    ToolsScript --> Common
```
Sources: [skills/yue2-music/SKILL.md:1-128]()

---

## 5.1 Skill Scripts

The agent skill package includes a robust suite of Python command-line interfaces under `skills/yue2-music/scripts/` that encapsulate dataflows for running YuE2 generation modes, transcribing audio with SheetSage2, manipulating ABC notation, and evaluating audio outputs [skills/yue2-music/SKILL.md:60-122](). These scripts handle request parsing, asset resolution, subprocess orchestration, and artifact saving.

For detailed documentation on the CLI surfaces, argument parameters, and internal dataflow of individual scripts such as `run_yue2.py`, `transcribe.py`, `abc_tools.py`, `listen.py`, and `common.py`, see [Skill Scripts](#5.1).

Sources: [skills/yue2-music/SKILL.md:60-122]()

---

## 5.2 Skill References and Workflows

To ensure reproducible music generation and reliable agentic editing, the package maintains an extensive collection of reference documentation under `skills/yue2-music/references/` [skills/yue2-music/SKILL.md:35-104](). These guides cover model setup requirements, generation workflows (`cot="full"`, `cot="melody"`, `cot="off"`), zero-shot audio covers, advanced ABC editing rules, and listening evaluation protocols.

For deep dives into environment setup, generation modes, edit manifests, invariant checking, and evaluation guidelines, see [Skill References and Workflows](#5.2).

Sources: [skills/yue2-music/SKILL.md:35-104]()

---

## 5.3 Instrumental Sub-Skill

The package bundles a dedicated instrumental sub-skill under `skills/yue2-music/instrumental/` governed by its own `SKILL.md` contract [skills/yue2-music/SKILL.md:16-22]() and MIT licensing terms [skills/yue2-music/SKILL.md:56](). It specializes in text-to-instrumental generation, automated "Vocal-to-Ins" score retracking, and zero-shot instrumental covers from audio or ABC sources.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InsReq[""Instrumental Style / Prompt""]
        CoverReq[""Audio / ABC Reference""]
    end

    subgraph "Code Entity Space"
        InstSkill[""skills/yue2-music/instrumental/SKILL.md""]
        InstPy[""instrumental.py pipeline""]
        CompileScript[""compile_score.py""]
        InstScript[""instrumentalize.py""]
        TransCover[""transcribe_cover.py""]
    end

    InsReq --> InstSkill
    CoverReq --> InstSkill
    InstSkill -->|"Run Pipeline"| InstPy
    InstPy --> CompileScript
    InstPy --> InstScript
    InstPy --> TransCover
```
Sources: [skills/yue2-music/SKILL.md:14-23]()

For comprehensive details on the instrumental contract, the `instrumental.py` execution pipeline, scoring scripts, and event schemas, see [Instrumental Sub-Skill](#5.3).

Sources: [skills/yue2-music/SKILL.md:14-23]()

---

## 5.4 Skill Bundling and Release Verification

To guarantee that agent packages and their assets can be securely distributed and verified across environments, the skill implements a release validation framework comprising bundle manifests, verification scripts, and automated test suites.

For details on `bundle-manifest.json`, `verify_bundle.py`, `test_tools.py`, release JSON validation, and build tooling, see [Skill Bundling and Release Verification](#5.4).

Sources: [skills/yue2-music/SKILL.md:50-70]()

---

