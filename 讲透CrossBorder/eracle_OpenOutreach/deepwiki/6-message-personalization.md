<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · page 6 Message Personalization · fetched 2026-11-17 -->

# Message Personalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/template-variables.md](docs/template-variables.md)
- [docs/templating.md](docs/templating.md)
- [linkedin/agents/follow_up.py](linkedin/agents/follow_up.py)
- [linkedin/browser/session.py](linkedin/browser/session.py)
- [linkedin/setup/self_profile.py](linkedin/setup/self_profile.py)
- [linkedin/templates/prompts/follow_up_agent.j2](linkedin/templates/prompts/follow_up_agent.j2)

</details>



**Purpose:** This document explains the two-stage message rendering system used for follow-up messages and LLM-based profile qualification. OpenOutreach uses Jinja2 templates combined with LLM post-processing to generate personalized outreach messages for LinkedIn contacts.

**Scope:** Covers the template structure, available variables, the agentic decision flow, and AI-powered content generation. For the overall messaging workflow and when messages are sent, see [Follow-up Messaging](#4.2.5). For LLM configuration and API setup, see [Configuration](#2.2).

---

## Overview

OpenOutreach personalizes messages through a structured agentic pipeline rather than static templates. The system uses a **ReAct agent** pattern to handle conversations:

1. **Context Assembly** — Gathering profile data, campaign objectives, and conversation history.
2. **LLM Decision** — An LLM (via `pydantic-ai`) decides whether to send a message, wait, or close the deal.
3. **Structured Output** — The LLM returns a `FollowUpDecision` object containing the message text and timing.

This approach moves beyond simple string interpolation to "human-in-the-loop" style automation where the AI understands the nuance of the conversation.

**Sources:** [linkedin/agents/follow_up.py:1-6](), [docs/templating.md:3-15]()

---

## Two-Stage Rendering Flow

The following diagram shows the message generation pipeline from raw LinkedIn data to a final decision by the `FollowUpLane`:

```mermaid
flowchart TD
    Lead["Lead/Contact Data<br/>(Django CRM)"] --> Sync["sync_conversation()<br/>linkedin/db/chat.py"]
    Sync --> Summary["Deal.chat_summary<br/>(Facts via mem0)"]
    
    Summary --> Agent["run_follow_up_agent()<br/>linkedin/agents/follow_up.py"]
    
    Campaign["Campaign Model<br/>product_docs<br/>objective<br/>booking_link"] --> Agent
    
    subgraph "Agent Internal Flow"
        Agent --> Jinja["_render_system_prompt()<br/>Stage 1: Jinja2"]
        Jinja --> SysPrompt["System Prompt<br/>follow_up_agent.j2"]
        SysPrompt --> LLM["Stage 2: Pydantic AI Agent<br/>temperature=0.7"]
    end
    
    LLM --> Decision["FollowUpDecision<br/>(action, message, follow_up_hours)"]
    
    Decision --> Execute["FollowUpLane<br/>linkedin/lanes/follow_up.py"]
```

**Call Sequence:**

1. The `FollowUpLane` identifies a lead due for contact and calls `run_follow_up_agent(session, deal)` in [linkedin/agents/follow_up.py:163-164]().
2. The agent syncs the latest messages and renders a system prompt using `follow_up_agent.j2` in [linkedin/agents/follow_up.py:170-178]().
3. The LLM processes the prompt with a `temperature` of `0.7` and returns a structured `FollowUpDecision` in [linkedin/agents/follow_up.py:180-185]().
4. If the action is `send_message`, the content is transmitted via LinkedIn.

**Sources:** [linkedin/agents/follow_up.py:163-190](), [docs/templating.md:9-19]()

---

## Template System

### Jinja2 Structure

Follow-up logic is guided by a system prompt template. Unlike simple message templates, this prompt defines the "personality" and "strategy" of the agent (e.g., using the "Mom Test" method).

**Path:** `linkedin/templates/prompts/follow_up_agent.j2`  
**Variables:** Injected via `_render_system_prompt()` in `linkedin/agents/follow_up.py`.

**Sources:** [linkedin/agents/follow_up.py:136-141](), [linkedin/templates/prompts/follow_up_agent.j2:1-31]()

---

### Available Template Variables

The agent template receives specific named variables to maintain a compact context window. It does not receive the entire raw profile JSON.

| Variable | Type | Description | Example |
|----------|------|-------------|---------|
| `self_name` | `str` | Name of the sender (authenticated user) | `"Jane Doe"` |
| `product_docs` | `str` | Product/service context from Campaign | `"SaaS for recruiters..."` |
| `campaign_objective` | `str` | The goal of the outreach | `"Book a demo"` |
| `booking_link` | `str` | Calendar link for meeting invites | `"https://cal.com/..."` |
| `profile_summary` | `str` | Bulleted facts about the lead's profile | `"- VP at Acme"` |
| `chat_summary` | `str` | Summary of previous conversation facts | `"- Asked about pricing"` |
| `recent_messages` | `str` | Last 6 messages verbatim with timestamps | `"Me (2d ago): Hi!"` |

**Sources:** [linkedin/agents/follow_up.py:148-160](), [docs/template-variables.md:6-20]()

---

### Strategy: The Mom Test

The default template [linkedin/templates/prompts/follow_up_agent.j2:31-54]() instructs the agent to follow "The Mom Test" methodology:
- **Discovery Mode:** Focus on the lead's problems and workflows without pitching.
- **Pitching Mode:** Transition only when a concrete problem or signal is revealed.
- **Constraints:** The agent is strictly forbidden from claiming it sent emails or made calls outside of the LinkedIn thread [linkedin/templates/prompts/follow_up_agent.j2:81-92]().

---

## AI-Powered Content Generation

### LLM Processing Stage

The system uses `pydantic-ai` to ensure the LLM output conforms to a strict schema. This prevents the "hallucination" of message formats and ensures the daemon can programmatically handle the next steps.

**Decision Schema:**
The `FollowUpDecision` class defines the allowed actions: `send_message`, `mark_completed`, or `wait` [linkedin/agents/follow_up.py:23-42]().

**LLM Configuration:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | `0.7` | Provides natural variation in message phrasing |
| `timeout` | `60s` | Standard API timeout |
| `model` | `get_llm_model()` | Uses `AI_MODEL` from environment variables |

**Sources:** [linkedin/agents/follow_up.py:23-42](), [linkedin/agents/follow_up.py:183]()

---

### Contextual Memory (mem0)

Instead of passing the entire message history (which could exceed token limits), OpenOutreach uses a summarization strategy:
1. **Verbatim Window:** The last 6 messages are provided exactly as written to preserve tone [linkedin/agents/follow_up.py:57]().
2. **Fact Extraction:** Older interactions are distilled into a `chat_summary` (facts list) stored in the `Deal` model [linkedin/agents/follow_up.py:104-109]().

**Sources:** [linkedin/agents/follow_up.py:122-133](), [linkedin/agents/follow_up.py:173-178]()

---

## LLM-Based Profile Qualification

The LLM infrastructure is also utilized for profile qualification when the Bayesian model (Machine Learning) has low confidence.

### qualify_profile_llm() Function

**Purpose:** Classifies a profile as "qualified" or "disqualified" based on the campaign's `product_docs`.

**Logic:**
- If the Bayesian model's uncertainty is high (entropy > 0.3), the system triggers an LLM call.
- The LLM receives the concatenated profile text and the campaign objective.
- It returns a structured `QualificationDecision` containing a boolean and a reason.

For more details on the transition between ML and LLM qualification, see [AI-Powered Content Generation](#6.2).

---

## Data Flow: From Voyager to Template

The following diagram bridges the gap between the LinkedIn API (Voyager) and the variables used in the personalization templates:

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        API["PlaywrightLinkedinAPI<br/>get_profile()"]
        Model["Lead Model<br/>(Django)"]
        AgentFunc["_render_system_prompt()"]
    end

    subgraph "Natural Language Space"
        RawJSON["Voyager JSON Response"]
        Facts["Profile Facts<br/>(Bulleted List)"]
        Prompt["Final System Prompt"]
    end

    API -- "returns" --> RawJSON
    RawJSON -- "stored in" --> Model
    Model -- "processed by" --> Facts
    Facts -- "injected into" --> AgentFunc
    AgentFunc -- "outputs" --> Prompt
```

**Sources:** [linkedin/setup/self_profile.py:24-41](), [linkedin/agents/follow_up.py:136-160](), [docs/template-variables.md:22-46]()

---

## Summary of Personalization Stages

| Stage | Logic Component | Responsibility |
|-------|-----------------|----------------|
| **1. Data Retrieval** | `sync_conversation` | Fetch latest DMs and update `chat_summary`. |
| **2. Prompt Prep** | `Jinja2` | Combine campaign settings with profile facts. |
| **3. Intelligence** | `LLM (temperature 0.7)` | Decide on the next conversational step and write text. |
| **4. Scheduling** | `FollowUpDecision` | Determine how many hours to wait before the next check. |

For detailed implementation of the template variables, see [Template System](#6.1). For details on the LLM processing and structured output, see [AI-Powered Content Generation](#6.2).

---

