<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The `1688-shopkeeper` is a specialized AI-agent skill designed to bridge the gap between the 1688 wholesale marketplace and downstream e-commerce platforms like Douyin, Pinduoduo, Xiaohongshu, and Taobao. It functions as an automated "shop manager" that allows users to source products, analyze market trends, and publish listings directly via natural language or CLI commands.

As part of the **OpenClaw** ecosystem, it provides a unified interface for AI agents to perform complex e-commerce operations that typically require manual effort in multiple dashboards [SKILL.md:1-8]().

## Core Value Proposition

- **Sourcing & Selection**: Search for high-quality sources on 1688 with platform-specific filters (e.g., "dropshipping-friendly").
- **Automated Publishing (铺货)**: One-click synchronization of product data to bound downstream retail stores [README.md:9-12]().
- **Market Intelligence**: Real-time access to business opportunity hotlists and industry trend analysis [SKILL.md:43-45]().
- **Operational Automation**: Generation of daily shop performance reports and AI-driven selection suggestions [SKILL.md:6-7]().

## System Context

The following diagram illustrates how `1688-shopkeeper` bridges the user's natural language intent with the 1688 API and downstream store platforms.

**Bridge: Intent to Execution**
```mermaid
graph TD
    User["User Intent (Natural Language)"] --> Agent["AI Agent (Claw/OpenClaw)"]
    Agent -- "Executes Command" --> CLI["cli.py (Entrypoint)"]
    
    subgraph "1688-shopkeeper Skill"
        CLI --> Discovery["_discover_capabilities()"]
        Discovery --> Capabilities["Capabilities (search, publish, etc.)"]
        Capabilities --> HTTP["_http.py (api_post)"]
        HTTP --> Auth["_auth.py (HMAC Signing)"]
    end
    
    Auth -- "Signed Request" --> Gateway["1688 API Gateway"]
    Gateway --> Sourcing["1688 Sourcing API"]
    Gateway --> Downstream["Downstream Platforms (Douyin/PDD/etc.)"]
```
Sources: [cli.py:1-50](), [SKILL.md:13-27](), [scripts/_http.py:1-20](), [scripts/_auth.py:1-15]()

## Key Code Entities

The codebase is structured around a central CLI that dynamically loads "capabilities". Each capability represents a specific business domain.

| Code Entity | Role | File Path |
|:---|:---|:---|
| `cli.py` | The unified entrypoint for all operations. | [cli.py:1-10]() |
| `scripts/_auth.py` | Handles HMAC-SHA256 request signing using the `ALI_1688_AK`. | [scripts/_auth.py:1-10]() |
| `scripts/_http.py` | Low-level HTTP client with retry logic and error mapping. | [scripts/_http.py:1-15]() |
| `capabilities/` | Directory containing modular logic for search, publish, and reports. | [scripts/capabilities/]() |
| `openclaw.json` | Local configuration file for storing the Access Key (AK). | [scripts/_const.py:10-20]() |

**Code Entity Map: Request Lifecycle**
```mermaid
graph LR
    subgraph "Input Layer"
        CMD["cli.py"]
    end

    subgraph "Logic Layer"
        SERVICE["capabilities/.../service.py"]
        OUT["_output.py"]
    end

    subgraph "Infrastructure Layer"
        HTTP["_http.py:api_post"]
        AUTH["_auth.py:sign_request"]
        CONST["_const.py:CHANNEL_MAP"]
    end

    CMD --> SERVICE
    SERVICE --> HTTP
    HTTP --> AUTH
    HTTP --> CONST
    SERVICE --> OUT
```
Sources: [cli.py:15-30](), [scripts/_http.py:10-40](), [scripts/_auth.py:20-50](), [scripts/_const.py:1-30]()

## Wiki Section Map

### [Getting Started](#1.1)
Step-by-step guide for new users. Covers environment prerequisites (Python 3), installation via Git, and the critical process of obtaining an Access Key (AK) from the **1688 AI App** to link your identity [README.md:15-31]().

### [System Architecture](#1.2)
Explains the technical design of the skill. This includes how `cli.py` uses dynamic discovery to route commands, the standard JSON output contract (`success`, `markdown`, `data`), and the security model governing "Read" vs "Write" operations [SKILL.md:29-59]().

### [Core Infrastructure](#2)
Deep dive into the shared utilities that power all capabilities, such as the HMAC signing pipeline in `_auth.py`, the retry logic in `_http.py`, and the global constants (like `CHANNEL_MAP`) defined in `_const.py`.

### [CLI Entrypoint & Capability System](#3)
Detailed documentation for every available command:
- **Sourcing**: `search`, `prod_detail`.
- **Operations**: `shops`, `publish`.
- **Insights**: `opportunities`, `trend`, `shop_daily`.
- **Maintenance**: `configure`, `check`.

### [Data Contracts & Inter-Capability Communication](#4)
Explains how data flows between commands—for example, how a `data_id` from a `search` result is passed to the `publish` command to initiate a listing [SKILL.md:37-38]().

### [E-commerce Operations Guide](#5)
A knowledge base for the AI agent (and developers) regarding operational best practices, including pricing strategies, platform selection (Douyin vs. Pinduoduo), and fulfillment logistics [SKILL.md:97-110]().

---
**Sources:**
- [SKILL.md:1-111]()
- [README.md:1-89]()
- [cli.py:1-10]()
- [scripts/_const.py:1-30]()

---

