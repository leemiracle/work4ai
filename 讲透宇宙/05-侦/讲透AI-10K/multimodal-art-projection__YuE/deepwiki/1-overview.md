<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/YuE · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)
- [pyproject.toml](pyproject.toml)

</details>



YuE2 is an AR-NAR mixture-of-transformers system that turns style prompts and lyrics into 48 kHz stereo songs via an editable symbolic (ABC) plan [README.md:14-36](). This page provides a high-level overview of the repository layout, system architecture, and core capabilities. 

For detailed technical design, see [System Architecture](#1.1). For licensing information, see [Licensing and Usage Terms](#1.2).

Sources: [README.md:14-36]()

## Purpose and Capabilities

YuE2 bridges symbolic music representation and neural audio generation. Given a style prompt and lyrics, the system generates an editable melody-and-chord plan in ABC notation, predicts semantic tokens autoregressively, generates acoustic latents via flow matching, and decodes them into high-fidelity 48 kHz stereo audio [README.md:31-56]().

Key capabilities include:
- **Symbolic Planning**: Inspect and edit the intermediate composition before rendering [README.md:34-48]().
- **Zero-Shot Covers and Agentic Editing**: Adapt transcribed melodies to new styles or refine songs iteratively through score/lyric edits [README.md:35-48]().
- **Frontier Quality**: High text alignment and audio production quality [README.md:33-39]().

Sources: [README.md:31-56]()

## System Architecture and Repository Layout

The codebase is organized around a modular inference package (`src/yue2`), agent skills (`skills/yue2-music`), examples (`examples/`), documentation (`docs/`), and tests (`tests/`) [README.md:56-129](). 

The generation workflow bridges natural language inputs (`style`, `lyrics`) to code execution entities such as `SongRequest`, `YuE2Pipeline`, `modeling_yue2.py`, `nar.py`, and `modeling_vae.py` [README.md:52-56]().

### Pipeline Dataflow and Code Entities

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        NL1["Style Prompt"]
        NL2["Lyrics Text"]
    end

    subgraph "Code Entity Space"
        REQ["SongRequest (protocol.py)"]
        PIPE["YuE2Pipeline (cli.py)"]
        AR["YuE2Model (modeling_yue2.py)"]
        NAR["FlowMatchingNAR (nar.py)"]
        VAE["YuE2Decoder (modeling_vae.py)"]
    end

    NL1 --> REQ
    NL2 --> REQ
    REQ --> PIPE
    PIPE --> AR
    AR --> NAR
    NAR --> VAE
```
*Figure 1: Mapping natural language generation inputs to core Python classes and modules in `src/yue2` [README.md:52-56]().*

Sources: [README.md:52-56](), [pyproject.toml:33-37]()

### Repository Module Map

```mermaid
graph TD
    subgraph "Repository Root"
        SRC["src/yue2/"]
        SKILLS["skills/yue2-music/"]
        EX["examples/"]
        DOCS["docs/"]
        TST["tests/"]
    end

    subgraph "src/yue2 Modules"
        M_PIPE["pipeline.py"]
        M_PROTO["protocol.py"]
        M_AR["modeling_yue2.py"]
        M_NAR["nar.py"]
        M_VAE["modeling_vae.py"]
        M_CLI["cli.py"]
    end

    SRC --> M_PIPE
    SRC --> M_PROTO
    SRC --> M_AR
    SRC --> M_NAR
    SRC --> M_VAE
    SRC --> M_CLI
```
*Figure 2: Overview of package layout under `src/yue2` [pyproject.toml:33-37]().*

For a detailed breakdown of module interactions, intermediate ABC plans, and decoder stages, see [System Architecture](#1.1).

Sources: [pyproject.toml:33-37](), [README.md:52-56]()

## Licensing and Usage Terms

YuE2 code is distributed under the Apache-2.0 license, governed by `pyproject.toml` and accompanying license files [pyproject.toml:11-12](). Model weights, third-party notices, and asset provenance rules are detailed in project documentation and the `licenses/` directory [pyproject.toml:12]().

For complete legal terms, asset usage guidelines, and third-party disclaimers, see [Licensing and Usage Terms](#1.2).

Sources: [pyproject.toml:11-12]()

---

