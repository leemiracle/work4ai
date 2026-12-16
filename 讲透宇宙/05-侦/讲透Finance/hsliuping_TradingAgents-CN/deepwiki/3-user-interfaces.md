<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 3 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/Layout/SidebarMenu.vue](frontend/src/components/Layout/SidebarMenu.vue)
- [frontend/src/views/Settings/index.vue](frontend/src/views/Settings/index.vue)

</details>



## Purpose and Scope
This document provides a high-level overview of the user interface surfaces in TradingAgents-CN, covering the Command Line Interface (CLI), the Vue 3 production single-page application (SPA), the FastAPI backend communication layer, real-time progress tracking, and the intelligent assistant interface.

As a parent page, this document summarizes the interaction layers and links to dedicated child pages for detailed technical specifications.

Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-175](), [frontend/src/views/Settings/index.vue:1-188]()

---

## System Architecture Overview
The user interface architecture bridges end-users and administrators to the core multi-agent workflow and data services. It consists of the terminal CLI (`cli/main.py`), data initialization scripts, and a modern Vue 3 frontend communicating with a FastAPI backend.

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI and Data Inits"]
        VueApp["Vue 3 Frontend SPA"]
    end
    
    subgraph "Backend Services"
        FastAPI["FastAPI Backend"]
        Tracker["Progress Tracker"]
    end
    
    subgraph "Core Engine and State"
        Redis["Redis State and Queue"]
        Engine["Core Workflow Engine"]
    end
    
    CLI --> Engine
    VueApp --> FastAPI
    FastAPI --> Engine
    Engine --> Tracker
    Tracker --> Redis
```
Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-50](), [frontend/src/views/Settings/index.vue:1-105]()

---

## 3.1. Command Line Interface
The Command Line Interface provides terminal-driven automation, interactive analysis prompts, and data initialization utilities (`tushare_init`, `akshare_init`, `baostock_init`). It uses the Rich library for formatted output and logging control.

For details, see [Command Line Interface](#3.1).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-175]()

---

## 3.2. Frontend Application Structure
The Vue 3 frontend application layout is organized around a router, Pinia stores, API clients, and reusable Element Plus components (such as `SidebarMenu.vue`). View modules under `frontend/src/views/` (including dashboard, analysis, screening, paper trading, and `Settings/index.vue`) provide a comprehensive dashboard experience, replacing legacy prototyping interfaces.

For details, see [Frontend Application Structure](#3.2).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-175](), [frontend/src/views/Settings/index.vue:1-188]()

---

## 3.3. Vue Frontend with FastAPI Backend
Communication between the Vue frontend and the FastAPI backend (`app/main.py`) relies on REST endpoints, CORS configurations, auth cookies, and Server-Sent Events (SSE) streaming. Development proxies facilitate seamless local development.

For details, see [Vue Frontend with FastAPI Backend](#3.3).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-50]()

---

## 3.4. Progress Tracking and Monitoring
Real-time progress tracking is managed via `app/services/progress/tracker.py`, backed by Redis state and reflected in task center and queue management views in the frontend.

For details, see [Progress Tracking and Monitoring](#3.4).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:78-82]()

---

## 3.5. Intelligent Assistant Interface
The intelligent assistant interface (`Assistant/index.vue`, `AssistantChat.vue`, `ResearchFlow.vue`) provides chat-based interaction, thread management, stock scope context injection, and real-time responses via SSE streaming.

For details, see [Intelligent Assistant Interface](#3.5).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:43-46]()

---

