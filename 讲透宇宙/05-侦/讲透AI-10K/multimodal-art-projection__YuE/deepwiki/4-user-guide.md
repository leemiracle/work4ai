<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/YuE · page 4 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)

</details>



This page serves as a high-level practical guide for users operating the YuE2 system. It covers command-line execution, Python API integration, generation modes, prompt engineering principles, and score editing workflows. 

For deep technical details, parameter configurations, and comprehensive code walkthroughs, please refer to the child pages:
- [CLI and Python API](#4.1)
- [Generation Modes (cot: full / melody / off)](#4.2)
- [Prompt Engineering: Style and Lyrics](#4.3)
- [Examples and Score Editing](#4.4)

Sources: [README.md:74-95](), [skills/yue2-music/SKILL.md:11-30]()

---

## 4.1. CLI and Python API

YuE2 exposes both a command-line interface via console scripts and a structured Python API centered around `YuE2Pipeline` [README.md:79-86](). Users can initiate generation tasks directly using JSON request files or integrate pipeline stages programmatically within Python scripts.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLIReq["CLI Request JSON\n(e.g., song.json)"]
        PyCode["Python Script API\n(YuE2Pipeline)"]
    end
    
    subgraph "CodeEntitySpace"
        CLIEntry["src/yue2/cli.py\n(yue2 console script)"]
        PipelineClass["src/yue2/pipeline.py\n(YuE2Pipeline.from_pretrained)"]
        SongReq["src/yue2/protocol.py\n(SongRequest / GenerationConfig)"]
    end
    
    CLIReq --> CLIEntry
    PyCode --> PipelineClass
    CLIEntry --> SongReq
    PipelineClass --> SongReq
```

For complete documentation on subcommands, the `doctor` utility, request JSON fields, and advanced pipeline orchestration, see [CLI and Python API](#4.1).

Sources: [README.md:77-86](), [skills/yue2-music/SKILL.md:61-75]()

---

## 4.2. Generation Modes (cot: full / melody / off)

YuE2 supports distinct chain-of-thought (CoT) and direct generation modes to handle symbolic planning, melody conditioning, and unguided rendering [README.md:88-94](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ModeFull["Editable Melody & Chords\n(cot=full)"]
        ModeMelody["Melody Conditioned\n(cot=melody)"]
        ModeOff["Direct Generation\n(cot=off)"]
    end
    
    subgraph "CodeEntitySpace"
        PlanStage["YuE2Pipeline.plan()\n(modeling_yue2.py)"]
        SemStage["YuE2Pipeline.generate_semantic()\n(sampling.py)"]
        SynthStage["YuE2Pipeline.synthesize()\n(nar.py flow matching)"]
    end
    
    ModeFull --> PlanStage
    ModeMelody --> SemStage
    ModeOff --> SynthStage
```

For guidelines on selecting generation modes, adjusting guidance scales, and handling configuration parameters, see [Generation Modes (cot: full / melody / off)](#4.2).

Sources: [README.md:88-96](), [skills/yue2-music/SKILL.md:13-21]()

---

## 4.3. Prompt Engineering: Style and Lyrics

Effective music generation relies on well-structured style prompts and properly tagged lyric sections [README.md:210-233](). Style prompts describe genre, instruments, mood, gender, and timbre, while lyrics utilize section headers like `[verse]` and `[chorus]` separated by double newlines [README.md:222-233]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StylePrompt["Style Tags\n(genre, instrumentation, timbre)"]
        LyricsText["Structured Lyrics\n([verse], [chorus], [bridge])"]
    end
    
    subgraph "CodeEntitySpace"
        TokenTokenizer["src/yue2/tokenizer.py\n(YuE2TextTokenizer)"]
        ProtoValidation["src/yue2/protocol.py\n(SongRequest schema)"]
    end
    
    StylePrompt --> TokenTokenizer
    LyricsText --> TokenTokenizer
    TokenTokenizer --> ProtoValidation
```

For detailed prompt construction templates, constraints, and adherence to request schemas, see [Prompt Engineering: Style and Lyrics](#4.3).

Sources: [README.md:210-233](), [skills/yue2-music/SKILL.md:55-60]()

---

## 4.4. Examples and Score Editing

The `examples/` directory provides sample files such as `song.json`, `score.abc`, `melody.abc`, and `score-jazz.abc` that demonstrate end-to-end usage [README.md:81](). Users can inspect ABC notation files, perform zero-shot covers using `SheetSage2`, and execute score-editing workflows [README.md:97-116]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ABCScore["Editable ABC Score\n(score.abc / melody.abc)"]
        CoverAudio["Source Recording\n(reference.wav)"]
    end
    
    subgraph "CodeEntitySpace"
        ABCTools["skills/yue2-music/scripts/abc_tools.py\n(inspect / compare / strip-chords)"]
        TranscribeScript["skills/yue2-music/scripts/transcribe.py\n(SheetSage2 integration)"]
        GenScript["examples/generate.py\n(Pipeline execution)"]
    end
    
    ABCScore --> ABCTools
    CoverAudio --> TranscribeScript
    TranscribeScript --> GenScript
    ABCTools --> GenScript
```

For workflows covering ABC modifications, chord stripping, audio transcription, and zero-shot covers, see [Examples and Score Editing](#4.4).

Sources: [README.md:97-118](), [skills/yue2-music/SKILL.md:76-128]()

---

