<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · page 7 Prompts, Skills and Knowledge Base · fetched 2026-11-17 -->

# Prompts, Skills and Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/sales_methodology.md](skills/sales_methodology.md)
- [skills/selling_to_startups.md](skills/selling_to_startups.md)

</details>



## Purpose and Scope

The Sellbird prompt, skill, and knowledge base subsystem decouples agent behavior and sales methodology from core execution logic. Instead of hardcoding sales heuristics, prompt templates, and product battle cards into Python source code, Sellbird leverages editable Markdown documents stored in `skills/` and `prompts/`. 

During runtime initialization and heartbeat loops, the execution engine dynamically loads, concatenates, and injects these markdown files into the LLM context. This architecture allows operators to tune agent persona, objection handling, and prospecting tactics instantly without recompiling or restarting the core application.

For deep details on specific markdown files, see [Skills Library](#7.1) and [Prompt Templates and Trainer](#7.2).

Sources: `skills/README.md:1-8`

---

## 7.1 Skills Library

Sellbird's behavioral directives are codified as discrete Markdown files within the `skills/` directory. Each specialized agent (Scout, Writer, Handler, Sender, and LinkedIn integration) calls `brain.load_skills_for_agent("agent_name")` during its execution lifecycle to assemble a customized contextual prompt.

### Architecture and Agent Mapping

Built-in skills govern specific operational domains:
- **Prospecting and Qualification**: `prospecting_tactics.md`, `lead_qualification.md`, `account_navigation.md` [skills/README.md:30-32]()
- **Messaging and Methodology**: `signal_playbook.md`, `email_frameworks.md`, `sales_methodology.md`, `offer_strategy.md` [skills/README.md:34-37]()
- **Engagement and Niche Handling**: `objection_handling.md`, `linkedin_outreach.md`, `selling_to_startups.md` [skills/README.md:33,38-39]()

Conditional skill injection applies specialized knowledge, such as loading `selling_to_startups.md` exclusively for prospects flagged with YC backing, accelerator participation, or recent funding rounds [skills/README.md:24-27]().

For detailed breakdowns of all markdown files, rule structures, and methodology frameworks, see [Skills Library](#7.1).

Sources: `skills/README.md:1-53`, `skills/sales_methodology.md:1-151`

---

## 7.2 Prompt Templates and Trainer

Complementing the static skills library, the system maintains dynamic prompt templates under `prompts/` and supports automated product knowledge generation via the `sellbird train <url>` command [skills/README.md:41-47](). 

### Auto-Generated Knowledge

The `sellbird train` utility scrapes target URLs and competitor sites to generate localized markdown artifacts:
- **`product_knowledge.md`**: Core features, quantifiable benefits, pricing tiers, use cases, and buyer pain points [skills/README.md:45]().
- **`competitive_intel.md`**: Automated battle cards for competitor differentiation and migration pathways [skills/README.md:46]().

These auto-generated files integrate directly into the agent context alongside foundational skills, ensuring generated copy accurately reflects current product positioning.

For details on template structures, prompt injection defenses, and the training command interface, see [Prompt Templates and Trainer](#7.2).

Sources: `skills/README.md:41-47`

---

## Natural Language to Code Entity Space

### Diagram 1: Skill & Prompt Injection Pipeline

This diagram maps natural language documentation and markdown storage spaces to the underlying Python code entities responsible for compilation and injection.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SK1["prospecting_tactics.md"]
        SK2["sales_methodology.md"]
        SK3["selling_to_startups.md"]
        PR1["prompts/base_prompt.md"]
    end

    subgraph "Code Entity Space"
        BR["sellbird/brain.py:load_skills_for_agent"]
        AG["sellbird/agents/writer.py:WriterAgent"]
        SC["sellbird/agents/scout.py:ScoutAgent"]
        LLM["sellbird/brain.py:LLMClient"]
    end

    SK1 -->|"Concatenated"| BR
    SK2 -->|"Concatenated"| BR
    SK3 -->|"Conditional Injection"| BR
    PR1 -->|"Template Loading"| BR
    BR -->|"Assembled Context"| AG
    BR -->|"Assembled Context"| SC
    AG -->|"Prompt Payload"| LLM
    SC -->|"Prompt Payload"| LLM
```

Sources: `skills/README.md:5-8`, `skills/README.md:52`

---

### Diagram 2: Methodology Enforcement and Agent Execution

This diagram bridges high-level sales philosophy and ethical constraints with the runtime validation layers enforced by agent execution loops.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AM["sales_methodology.md:EthicalGuidelines"]
        OF["offer_strategy.md:EngagementLadder"]
        OB["objection_handling.md:LAARFFramework"]
    end

    subgraph "Code Entity Space"
        GP["sellbird/compliance/gate.py:GateService"]
        AL["sellbird/agents/handler.py:HandlerAgent"]
        DB["sellbird/state/db.py:StateDatabase"]
        SP["sellbird/compliance/suppressions.py:SuppressionManager"]
    end

    AM -->|"Hard Rule Enforcement"| GP
    GP -->|"Pre-send Validation"| AL
    AL -->|"Intent Classification"| DB
    OB -->|"Reply Strategy"| AL
    OF -->|"Meeting Booking Flow"| AL
    AL -->|"Opt-out Trigger"| SP
```

Sources: `skills/sales_methodology.md:135-150`, `skills/sales_methodology.md:58-75`

---

