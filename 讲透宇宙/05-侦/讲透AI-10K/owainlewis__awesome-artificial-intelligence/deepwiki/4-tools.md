<!-- source: DeepWiki mcp.deepwiki.com · repo owainlewis/awesome-artificial-intelligence · page 4 Tools · fetched 2026-11-19 -->

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the **Tools** section of the `awesome-artificial-intelligence` README ([README.md:97-134]()). It introduces the three sub-categories of tools curated in the list — Foundation Models, Developer Tools, and Multimedia Tools — and provides an overview of how they relate to one another.

This page does not cover AI Engineering frameworks (agent orchestration, RAG pipelines, evals). Those resources are documented in the AI Engineering section; see [AI Engineering](#2.2). For learning resources structured as courses, see [Courses](#3).

---

## Overview

The Tools section ([README.md:97-99]()) is positioned as a practical reference for practitioners who are actively building and deploying AI applications. It is deliberately selective — a small, high-signal list rather than an exhaustive catalog.

The section is divided into three named sub-sections in the source document:

| Sub-section heading | Emoji marker | Sub-page |
|---|---|---|
| `Models` | 💬 | [Foundation Models](#4.1) |
| `Code & Developer Tools` | 👨‍💻 | [Developer Tools](#4.2) |
| `Multimedia AI Tools` | 🎨 | [Multimedia Tools](#4.3) |

Sources: [README.md:97-134]()

---

## Sub-category Structure

**Tools taxonomy diagram**

```mermaid
graph TD
    TOOLS["⚡ Tools\n(README.md lines 97-134)"]

    TOOLS --> MODELS["💬 Models\n(README.md:101-109)"]
    TOOLS --> DEVTOOLS["👨‍💻 Code and Developer Tools\n(README.md:111-114)"]
    TOOLS --> MULTIMEDIA["🎨 Multimedia AI Tools\n(README.md:116-134)"]

    MODELS --> M1["ChatGPT"]
    MODELS --> M2["Claude"]
    MODELS --> M3["Gemini"]
    MODELS --> M4["Perplexity"]
    MODELS --> M5["Cohere"]
    MODELS --> M6["Mistral"]
    MODELS --> M7["Qwen"]
    MODELS --> M8["DeepSeek"]

    DEVTOOLS --> D1["Claude Code"]
    DEVTOOLS --> D2["GitHub Copilot"]
    DEVTOOLS --> D3["Cursor"]

    MULTIMEDIA --> IMG["🖼 Image\n(README.md:118-124)"]
    MULTIMEDIA --> VID["🎥 Video\n(README.md:125-128)"]
    MULTIMEDIA --> AUD["🎙 Audio\n(README.md:130-134)"]

    IMG --> I1["ChatGPT-4o Image Generation"]
    IMG --> I2["Midjourney"]
    IMG --> I3["Adobe Firefly"]
    IMG --> I4["Ideogram"]
    IMG --> I5["Flux"]

    VID --> V1["Kling"]
    VID --> V2["Google Veo 3"]
    VID --> V3["Runway"]

    AUD --> A1["ElevenLabs"]
    AUD --> A2["Suno"]
    AUD --> A3["Aiva"]
```

Sources: [README.md:97-134]()

---

## Relationship to the Broader README

The Tools section is one of four top-level branches in the README. The diagram below maps how each tool sub-category relates to the broader document structure and to the AI Engineering layer described in the Core Resources section.

**README section map with Tools highlighted**

```mermaid
graph LR
    ROOT["README.md\nAwesome Artificial Intelligence"]

    ROOT --> CORE["🏛 Core Resources\n(README.md:11-66)"]
    ROOT --> COURSES["🎓 Courses\n(README.md:69-87)"]
    ROOT --> NEWS["📰 Newsletters\n(README.md:90-95)"]
    ROOT --> TOOLS["⚡ Tools\n(README.md:97-134)"]

    CORE --> AIENG["🏗 AI Engineering\n(Frameworks, RAG, Evals)"]

    TOOLS --> MODELS["💬 Models\n(Foundation model APIs)"]
    TOOLS --> DEV["👨‍💻 Code and Dev Tools\n(IDE tooling, assistants)"]
    TOOLS --> MEDIA["🎨 Multimedia AI\n(Image, Video, Audio)"]

    AIENG -. "model calls" .-> MODELS
```

Sources: [README.md:1-135]()

---

## Sub-category Summaries

### Foundation Models ([README.md:101-109]())

Eight frontier model providers are listed. Each entry identifies the model's **primary differentiated use case** as editorially assessed in the README. These are consumer-facing or API-accessible products, not open-weight model weights.

| Model | Provider | Noted Strength |
|---|---|---|
| ChatGPT | OpenAI | General coding and reasoning |
| Claude | Anthropic | Long-context analysis, structured thinking |
| Gemini | Google | Google ecosystem integration |
| Perplexity | Perplexity AI | Quick research with live citations |
| Cohere | Cohere | Enterprise LLMs, RAG APIs |
| Mistral | Mistral AI | Lightweight, high-performance open-weight models |
| Qwen | Alibaba | Multilingual, Chinese-first applications |
| DeepSeek | DeepSeek | Cost-optimized large models, competitive reasoning |

Full documentation: [Foundation Models](#4.1)

Sources: [README.md:101-109]()

---

### Developer Tools ([README.md:111-114]())

Three tools are listed under `Code & Developer Tools`. All three are AI-augmented coding environments or IDE extensions:

| Tool | Described Function |
|---|---|
| Claude Code | IDE extensions with long-context code edits |
| GitHub Copilot | In-IDE code completion, chat, and refactors |
| Cursor | LLM-powered IDE for multi-file edits and codebase-aware chat |

Full documentation: [Developer Tools](#4.2)

Sources: [README.md:111-114]()

---

### Multimedia Tools ([README.md:116-134]())

The multimedia sub-section is further divided into three media type categories. Eleven tools are listed across the three types.

| Media Type | Count | Section in README |
|---|---|---|
| Image | 5 | [README.md:118-124]() |
| Video | 3 | [README.md:125-128]() |
| Audio | 3 | [README.md:130-134]() |

Full documentation: [Multimedia Tools](#4.3)

Sources: [README.md:116-134]()

---

