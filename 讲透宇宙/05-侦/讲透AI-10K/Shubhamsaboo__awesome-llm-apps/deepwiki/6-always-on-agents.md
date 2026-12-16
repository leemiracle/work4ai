<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 6 Always-On Agents · fetched 2026-11-19 -->

# Always-On Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [always_on_agents/always_on_hn_briefing_agent/README.md](always_on_agents/always_on_hn_briefing_agent/README.md)
- [always_on_agents/always_on_hn_briefing_agent/__init__.py](always_on_agents/always_on_hn_briefing_agent/__init__.py)
- [always_on_agents/always_on_hn_briefing_agent/agent.py](always_on_agents/always_on_hn_briefing_agent/agent.py)
- [always_on_agents/always_on_hn_briefing_agent/assets/always-on-hn-briefing-agent.png](always_on_agents/always_on_hn_briefing_agent/assets/always-on-hn-briefing-agent.png)
- [always_on_agents/always_on_hn_briefing_agent/delivery.py](always_on_agents/always_on_hn_briefing_agent/delivery.py)
- [always_on_agents/always_on_hn_briefing_agent/requirements.txt](always_on_agents/always_on_hn_briefing_agent/requirements.txt)
- [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py](always_on_agents/always_on_hn_briefing_agent/scheduler_api.py)
- [always_on_agents/always_on_hn_briefing_agent/scout.py](always_on_agents/always_on_hn_briefing_agent/scout.py)
- [always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml](always_on_agents/always_on_hn_briefing_agent/tests/eval/eval_config.yaml)
- [always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py](always_on_agents/always_on_hn_briefing_agent/tests/unit/test_scheduler_api.py)
- [always_on_agents/release_radar_agent/README.md](always_on_agents/release_radar_agent/README.md)
- [always_on_agents/release_radar_agent/__init__.py](always_on_agents/release_radar_agent/__init__.py)
- [always_on_agents/release_radar_agent/agent.py](always_on_agents/release_radar_agent/agent.py)
- [always_on_agents/release_radar_agent/delivery.py](always_on_agents/release_radar_agent/delivery.py)
- [always_on_agents/release_radar_agent/radar.py](always_on_agents/release_radar_agent/radar.py)
- [always_on_agents/release_radar_agent/ranker.py](always_on_agents/release_radar_agent/ranker.py)
- [always_on_agents/release_radar_agent/requirements.txt](always_on_agents/release_radar_agent/requirements.txt)
- [always_on_agents/release_radar_agent/scheduler_api.py](always_on_agents/release_radar_agent/scheduler_api.py)
- [always_on_agents/release_radar_agent/tests/eval/eval_config.yaml](always_on_agents/release_radar_agent/tests/eval/eval_config.yaml)
- [always_on_agents/release_radar_agent/tests/unit/test_radar.py](always_on_agents/release_radar_agent/tests/unit/test_radar.py)
- [voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py](voice_ai_agents/customer_support_voice_agent/customer_support_voice_agent.py)

</details>



Always-On Agents are background-running, scheduled systems designed to operate continuously without direct user intervention. Unlike interactive chat agents, these systems are typically triggered by time-based events (cron jobs) or external signals to perform repetitive monitoring, analysis, and delivery tasks.

In this codebase, always-on agents are implemented using the **Google Agent Development Kit (ADK)** for their core logic and **FastAPI** to provide HTTP and Pub/Sub hooks for cloud-native scheduling.

## Core Architecture

The always-on agents follow a standardized "Scout and Deliver" pattern. They scan external data sources (GitHub, Hacker News), rank the findings based on engineering relevance, and deliver structured briefs via email or webhooks.

### Always-On Agent Execution Flow
The following diagram illustrates how the scheduler interacts with the code entities to produce a briefing.

"Always-On Agent Workflow"
```mermaid
graph TD
    subgraph "External Triggers"
        A["Cloud Scheduler"] -- "HTTP POST" --> B["scheduler_api.py"]
        C["Pub/Sub Push"] -- "JSON Envelope" --> B
    end

    subgraph "Logic Layer"
        B --> D["run_scheduled_scout / run_scheduled_radar"]
        D --> E["Scout/Radar Logic"]
        E --> F["Ranker/Signal Processing"]
    end

    subgraph "Delivery Layer"
        F --> G["delivery.py"]
        G --> H["Gmail API"]
        G --> I["Webhook (Slack/Jira/etc)"]
    end

    style B stroke-width:2px
    style D stroke-width:2px
```
Sources: [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:102-116](), [always_on_agents/release_radar_agent/scheduler_api.py:109-122]()

## Key Implementations

The repository currently features two primary always-on implementations focused on engineering intelligence.

### Hacker News Briefing Agent
The **Hacker News Briefing Agent** (AgentScout) monitors Hacker News for high-signal stories specifically related to AI agents, MCP, and LLM applications. It uses a ranking algorithm to score stories by relevance, points, and comments, filtering out noise to provide a concise daily summary.

- **Endpoints**: Provides `/agent-scout/trigger` and `/agent-scout/pubsub` for integration with automated schedulers [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:93-116]().
- **Delivery**: Supports multipart email (Text/HTML) via Gmail OAuth or JSON payloads to custom webhooks [always_on_agents/always_on_hn_briefing_agent/delivery.py:24-48]().

For details, see [Hacker News Briefing Agent](#6.1).

### Release Radar Agent
The **Release Radar Agent** is a dependency monitoring system that tracks GitHub releases for libraries defined in `requirements.txt` or `package.json`. It focuses on "Impact Ranking," highlighting breaking changes, security fixes, and major upgrades while ignoring routine patch noise.

- **Manifest Parsing**: Automatically extracts dependency names and versions from standard manifest files [always_on_agents/release_radar_agent/radar.py:128-138]().
- **Signal Filtering**: Uses a ranker to classify release notes into categories like `breaking change`, `security fix`, or `major version` [always_on_agents/release_radar_agent/delivery.py:93-118]().

For details, see [Release Radar Agent](#6.2).

## Implementation Patterns

### Scheduler API Integration
Both agents utilize a `scheduler_api.py` file that exposes a FastAPI `app`. This allows the agents to be deployed as lightweight containers (e.g., on Google Cloud Run) and triggered via simple HTTP requests.

| Feature | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Dry Run Guard** | `dry_run` flag | Prevents accidental delivery during testing [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:51-64]() |
| **Pub/Sub Support** | `pubsub_trigger` | Decodes base64 envelopes from message queues [always_on_agents/release_radar_agent/scheduler_api.py:109-122]() |
| **Delivery Logic** | `send_brief` | Handles provider selection (Gmail vs Webhook) [always_on_agents/always_on_hn_briefing_agent/delivery.py:24-48]() |

### Data Flow: From Code to Delivery
This diagram maps the internal Python classes and functions to the delivery output.

"Natural Language to Code Mapping"
```mermaid
graph LR
    subgraph "Code Entity Space"
        DP["Dependency (Class)"]
        RC["ReleaseCandidate (Class)"]
        RB["render_brief (Function)"]
        SG["send_gmail (Function)"]
    end

    subgraph "Natural Language Space"
        M["'requirements.txt'"] -- "parsed into" --> DP
        GR["'GitHub Release'"] -- "mapped to" --> RC
        RC -- "formatted by" --> RB
        RB -- "emailed via" --> SG
        SG -- "Subject:" --> SBJ["'Release Radar Briefing'"]
    end
```
Sources: [always_on_agents/release_radar_agent/radar.py:36-58](), [always_on_agents/release_radar_agent/delivery.py:58-71](), [always_on_agents/release_radar_agent/delivery.py:201-212]()

Sources:
- [always_on_agents/always_on_hn_briefing_agent/README.md:1-27]()
- [always_on_agents/release_radar_agent/README.md:1-27]()
- [always_on_agents/always_on_hn_briefing_agent/scheduler_api.py:23-50]()
- [always_on_agents/release_radar_agent/radar.py:16-28]()

---

