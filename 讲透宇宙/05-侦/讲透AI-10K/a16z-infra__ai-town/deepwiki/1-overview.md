<!-- source: DeepWiki mcp.deepwiki.com · repo a16z-infra/ai-town · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



AI Town is a virtual town where AI characters live, chat, and socialize. It serves as a deployable starter kit for easily building and customizing simulated environments where AI agents interact autonomously with each other and with human players. This document provides a high-level introduction to the AI Town system, its purpose, key features, and overall architecture.

Sources: [README.md:9-20]()

## Purpose and Goals

AI Town was inspired by the research paper [_Generative Agents: Interactive Simulacra of Human Behavior_](https://arxiv.org/pdf/2304.03442.pdf) and aims to:

1. Provide a platform with a strong foundation that is meant to be extended
2. Support shared global state, transactions, and a simulation engine
3. Be scalable from simple projects to multiplayer games
4. Make a JavaScript/TypeScript framework available for simulators (as most in this space are written in Python)

Sources: [README.md:11-20]()

## Key Features

AI Town includes the following key features:

- **Autonomous AI Agents**: Characters with unique personalities, memories, and behaviors
- **Interactive Environment**: A game world where agents and players can move around and interact
- **Conversation System**: Natural language interactions between agents and players
- **Memory System**: Agents remember past interactions and use them to inform future decisions
- **Customizable World**: Easily modify characters, map layouts, and agent behaviors

Sources: [README.md:9-20](), [README.md:260-310]()

## System Architecture

AI Town is built using the following technology stack:

| Component | Technology |
|-----------|------------|
| Game Engine, Database, Vector Search | [Convex](https://convex.dev/) |
| Auth (Optional) | [Clerk](https://clerk.com/) |
| Default Chat Model | `llama3` |
| Default Embeddings Model | `mxbai-embed-large` |
| Local Inference | [Ollama](https://github.com/jmorganca/ollama) |
| Cloud LLM Options | [Together.ai](https://together.ai/), [OpenAI](https://platform.openai.com/) |
| Background Music Generation | [Replicate](https://replicate.com/) using [MusicGen](https://huggingface.co/spaces/facebook/MusicGen) |
| Frontend Rendering | [PixiJS](https://pixijs.com/) |

Sources: [README.md:32-42]()

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "Frontend"
        UI["UI Components
        (React)"]
        GameRender["Game Rendering
        (PixiJS)"]
        ClientState["Client State"]
    end

    subgraph "Backend (Convex)"
        GameEngine["Game Engine"]
        DB["Database"]
        VectorDB["Vector Search"]
        SimulationEngine["Simulation Engine"]
    end

    subgraph "Agent System"
        AgentBehavior["Agent Behavior System"]
        MemorySystem["Agent Memory System"]
        ConvoSystem["Conversation System"]
    end

    subgraph "LLM Integration"
        LLMConfig["LLM Configuration
        (Ollama/OpenAI/Together.ai)"]
        Embeddings["Embeddings"]
    end

    UI <--> ClientState
    GameRender <--> ClientState
    ClientState <--> GameEngine
    GameEngine <--> DB
    GameEngine <--> SimulationEngine
    SimulationEngine <--> AgentBehavior
    AgentBehavior <--> MemorySystem
    MemorySystem <--> VectorDB
    AgentBehavior <--> ConvoSystem
    MemorySystem <--> Embeddings
    ConvoSystem <--> LLMConfig
    Embeddings <--> LLMConfig
```

Sources: [README.md:32-42](), [package.json:1-65]()

### Detailed Component Relationships

```mermaid
flowchart LR
    subgraph "Game System"
        direction TB
        GameEngine["convex/game.ts:
        Game Engine"]
        WorldState["convex/schema.ts:
        World State"]
        InputProc["convex/input.ts:
        Input Processing"]
    end

    subgraph "Agent System"
        direction TB
        AgentLogic["convex/agent.ts:
        Agent Logic"]
        Memory["convex/memory.ts:
        Memory System"]
        Conversation["convex/conversation.ts:
        Conversation System"]
    end

    subgraph "LLM Integration"
        direction TB
        LLMUtil["convex/util/llm.ts:
        LLM Configuration"]
        EmbeddingGen["convex/embedding.ts:
        Embedding Generation"]
    end

    subgraph "Frontend"
        direction TB
        GameComp["src/components/Game.tsx:
        Game Component"]
        UIComps["src/components/UI/:
        UI Components"]
        FrontendState["src/state/:
        Frontend State"]
    end

    GameEngine <--> WorldState
    WorldState <--> InputProc
    AgentLogic --> Memory
    AgentLogic --> Conversation
    Memory <--> EmbeddingGen
    Conversation <--> LLMUtil
    EmbeddingGen <--> LLMUtil
    GameComp <--> FrontendState
    UIComps <--> FrontendState
    FrontendState <--> GameEngine
    AgentLogic <--> GameEngine
```

Sources: [README.md:32-42](), [package.json:1-65]()

## Deployment Options

AI Town offers several deployment options:

1. **Standard Convex Setup**: Develop locally or in the cloud with a Convex account (free)
2. **Docker Compose**: Self-contained setup using Docker Compose
3. **Pinokio**: One-click install via a community fork
4. **Fly.io**: Deployment to Fly.io cloud platform

Sources: [README.md:58-77](), [docker-compose.yml:1-54](), [Dockerfile:1-49]()

## LLM Configuration Options

AI Town supports multiple LLM providers:

1. **Ollama (Default)**: Run models locally
   - Default chat model: `llama3`
   - Default embedding model: `mxbai-embed-large`

2. **OpenAI**: Cloud-based LLM access
   - Requires `OPENAI_API_KEY`
   - Configurable models via `OPENAI_CHAT_MODEL` and `OPENAI_EMBEDDING_MODEL`

3. **Together.ai**: Alternative cloud LLM provider
   - Requires `TOGETHER_API_KEY`
   - Configurable models via `TOGETHER_CHAT_MODEL` and `TOGETHER_EMBEDDING_MODEL`

4. **Other OpenAI-compatible APIs**: Support for Anthropic, Groq, Azure, etc.
   - Configurable via environment variables

Sources: [README.md:170-258]()

## Customization Options

AI Town can be customized in various ways:

1. **Characters and Stories**: Modify character descriptions and attributes in `data/characters.ts`
2. **Spritesheets**: Update character appearances and animations
3. **Background Environment**: Modify the game map using Tiled and the conversion script
4. **Background Music**: Generate music with Replicate by adjusting prompts in `convex/music.ts`

Sources: [README.md:260-323]()

## How to Use This Documentation

This overview provides a general introduction to AI Town. For more detailed information on specific components, refer to the following documentation pages:

- For system architecture details, see [System Architecture](#1.1)
- For installation and setup instructions, see [Installation and Setup](#1.2)
- For backend system details, see [Backend System](#2)
- For agent system details, see [Agent System](#3)
- For LLM integration details, see [LLM Integration](#4)
- For frontend system details, see [Frontend System](#5)

Sources: [README.md:22-31]()

---

