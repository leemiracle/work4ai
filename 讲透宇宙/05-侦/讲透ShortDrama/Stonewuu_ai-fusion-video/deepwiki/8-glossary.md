<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- README.md
- README_EN.md
- ai-fusion-video-web/app/globals.css
- ai-fusion-video-web/components/dashboard/assistant/assistant-brand-icon.tsx
- ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx
- ai-fusion-video-web/components/dashboard/assistant/composer.tsx
- ai-fusion-video-web/components/dashboard/assistant/conversation-navigation.tsx
- ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx
- ai-fusion-video-web/components/dashboard/assistant/launcher.tsx
- ai-fusion-video-web/components/dashboard/assistant/title-bar.tsx
- ai-fusion-video-web/components/dashboard/shared/ai-task-display.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentConversation.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentMessage.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/enums/ai/AgentRuntimeErrorCode.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentConversationMapper.java
- ai-fusion-video/src/main/resources/application.yaml
- docker-compose.build.yml
- docker-compose.yml

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, domain concepts, Chinese UI labels, and architectural abbreviations used across the 融光 (AI Fusion Video) codebase (`ai-fusion-video` backend and `ai-fusion-video-web` frontend). It serves as a technical reference mapping natural language domain ideas to concrete classes, configuration properties, and database entities.

---

## 1. Core Domain Concepts & Entities

The platform structures video production hierarchically around projects, scripts, storyboards, and reusable assets.

| Term | UI Label (CN) | Definition & Code Pointer |
| :--- | :--- | :--- |
| **融光 (AI Fusion Video)** | 融光 | The overarching product name for the Agent-driven video creation platform [README.md:9-11](). |
| **Project** | 项目 | The top-level container for a creative work, encapsulating scripts, storyboards, assets, and generation configurations (`com.stonewu.fusion.entity.Project`) [README_EN.md:61-62](). |
| **Script** | 剧本 | The structured literary content of a project, organized into Episodes (分集) and Scenes (场次) (`com.stonewu.fusion.entity.Script`) [README.md:67-68](). |
| **Storyboard** | 分镜 | A visual breakdown of script scenes into individual shots, tracking text prompts, parameters, and generated media (`com.stonewu.fusion.entity.Storyboard`) [README.md:67-68](). |
| **Storyboard Item** | 分镜条目 | An individual shot or frame entry within a storyboard sequence, driving concrete task generation. |
| **Frame Reference** | 帧参考 | The mechanism of passing reference images or preceding keyframes into downstream generation pipelines (`com.stonewu.fusion.service.generation.strategy.impl.OpenAiImageStrategy.java:48-48]`). |
| **Asset** | 资产 | Reusable production elements categorized into types such as Characters (角色), Scenes (场景), and Props (道具) (`com.stonewu.fusion.entity.Asset`) [README.md:79-80](). |
| **Asset Item** | 子资产 | Specific variations, angles, or reference image bindings belonging to a parent Asset (`com.stonewu.fusion.entity.AssetItem`). |

**Sources:** [README.md:67-80](), [README_EN.md:61-62]()

---

## 2. AgentScope & Durable Runtime Concepts

The platform utilizes AgentScope v2 for multi-agent reasoning, durable event journals, tool execution, and workspace integration.

| Term | Definition & Code Pointer |
| :--- | :--- |
| **AgentScope** | The multi-agent runtime framework backing conversation, tool calling, and sub-agent delegation (`fusion.agentscope.v2` configuration namespace) [ai-fusion-video/src/main/resources/application.yaml:69-82](). |
| **Run Journal** | The durable persistence architecture recording agent execution state (`AgentRun`, `AgentEvent`, and `MySqlAgentEventJournal`) [ai-fusion-video/src/main/resources/application.yaml:75-78](). |
| **Harness Lease** | A concurrency control lock (`execution.owner-lease`) preventing split-brain executions across distributed worker instances [ai-fusion-video/src/main/resources/application.yaml:84-85](). |
| **Projection Key** | The identifier used to project raw `AgentEvent` streams into conversational message state (`afv_agent_state`) [ai-fusion-video/src/main/resources/application.yaml:76-78](). |
| **Skill** | Modular capabilities defined via `SKILL.md` bundles, imported through `AgentSkillImportService` from classpath or user storage [ai-fusion-video/src/main/resources/application.yaml:89-96](). |
| **MCP (Model Context Protocol)** | Standardized protocol support for external tool integration via `mcp.servers` registry [ai-fusion-video/src/main/resources/application.yaml:97-100](). |

**Sources:** [ai-fusion-video/src/main/resources/application.yaml:69-100]()

### Data Flow: Natural Language to Durable Agent Execution

The following diagram bridges natural language inputs in the UI to the underlying AgentScope kernel classes and MySQL/Redis persistence entities.

Title: Agent Execution and Durable Journal Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Frontend)"
        A["User Chat Input (AiChatReqVO)"] -- "POST /api/ai-assistant/stream" --> B["AssistantDockSlot & AssistantWindow"]
    end

    subgraph "Code Entity Space (Backend)"
        B -- "SSE Stream" --> C["AiAssistantController"]
        C --> D["AgentScopeAssistantService"]
        D --> E["ReActAgent Kernel"]
        
        subgraph "Durable Execution Core"
            E --> F["StreamingEventHook"]
            F --> G["MySqlAgentEventJournal"]
            G --> H["AgentRun Entity & AgentEvent Entity"]
            G --> I["afv_agent_state Projection Table"]
        end
        
        I -- "Redis Outbox & Signal" --> J["AiStreamRedisService"]
    end
    
    J -- "Real-Time Push" --> K["StreamThink & MessageTimeline UI"]
```
**Sources:** [ai-fusion-video/src/main/resources/application.yaml:69-100](), [ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx:83-120]()

---

## 3. Media Generation & ComfyUI Integration

| Term | UI Label (CN) | Definition & Code Pointer |
| :--- | :--- | :--- |
| **ComfyUI Binding** | ComfyUI 绑定 | The mapping structure binding workflow JSON inputs/outputs to project media parameters (`ComfyUiWorkflowService`) [ai-fusion-video/src/main/resources/application.yaml:39-43](). |
| **ImageGenerationStrategy** | 图片生成策略 | Interface abstracting text-to-image or image-to-image provider implementations (`OpenAiImageStrategy`, DashScope, etc.) [ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/strategy/impl/OpenAiImageStrategy.java:53-53](). |
| **VideoTask** | 视频任务 | Background entity representing asynchronous video generation jobs processed via queue and FFmpeg composition [README.md:121-121](). |
| **MediaStorageService** | 媒体存储服务 | Unified facade managing storage strategies across local disks (`app.storage.local-base-path`) and S3 object stores [ai-fusion-video/src/main/resources/application.yaml:58-59](). |

**Sources:** [README.md:121-121](), [ai-fusion-video/src/main/resources/application.yaml:39-59]()

---

## 4. Infrastructure & Multi-Tenancy

| Term | Definition & Code Pointer |
| :--- | :--- |
| **OwnerScope** | Security construct defining resource tenancy, mapping entities to a specific `Team` (`TeamService.OwnerScope`) [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-40](). |
| **Team** | The primary multi-tenancy grouping entity (`com.stonewu.fusion.entity.team.Team`) [README.md:75-75](). |
| **System Init** | One-time bootstrap procedure establishing the first administrator account (`SystemInitController`) [README.md:82-82](). |

### Security & Tenancy Mapping

Title: Security and OwnerScope Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        U["User Account"] -- "Belongs to" --> T["Team Tenant"]
        T -- "Is Owner of" --> P["Project Resource"]
    end

    subgraph "Code Entity Space"
        U_C["User Entity"] --- TM["TeamMember Mapper"]
        TM --- T_C["Team Entity"]
        T_C --- OS["OwnerScope (Team Scope)"]
        OS --- P_C["Project Entity (owner_id / team_id)"]
        
        subgraph "Spring Security Context"
            SEC["SecurityUserDetails"] -- "getCurrentTeamId()" --> T_C
        end
    end
```
**Sources:** [README.md:75-82](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-40]()

---

## 5. Abbreviations & Chinese UI Labels

| Abbreviation / Label | Meaning | Context & Usage |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Real-time streaming protocol used for agent chat responses and task progress updates [README.md:80-80](). |
| **VO / ReqVO** | Value Object / Request Value Object | Data Transfer Objects separating API payloads from database persistence entities. |
| **MCP** | Model Context Protocol | External tool integration protocol (`mcp.servers`) [ai-fusion-video/src/main/resources/application.yaml:97-100](). |
| **API 配置** | API Configuration | Settings page section for managing AI provider keys, base URLs, and model capabilities [README.md:91-92](). |
| **分镜制作** | Storyboard Production | UI module for breaking down scripts into shots and reference panels [README_EN.md:71-72](). |

**Sources:** [README.md:80-92](), [README_EN.md:71-72](), [ai-fusion-video/src/main/resources/application.yaml:97-100]()