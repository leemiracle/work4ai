<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Email Sequences · fetched 2026-11-19 -->

# Email Sequences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/__pycache__/package_skills.cpython-312.pyc](scripts/__pycache__/package_skills.cpython-312.pyc)
- [skills/cro/SKILL.md](skills/cro/SKILL.md)
- [skills/emails/SKILL.md](skills/emails/SKILL.md)
- [skills/prospecting/references/enrichment-playbook.md](skills/prospecting/references/enrichment-playbook.md)
- [skills/schema/SKILL.md](skills/schema/SKILL.md)
- [skills/schema/evals/evals.json](skills/schema/evals/evals.json)
- [skills/schema/references/schema-examples.md](skills/schema/references/schema-examples.md)

</details>



## Overview

The `emails` skill provides structured guidance for designing, implementing, and optimizing automated email campaigns. This skill covers lifecycle email sequences (welcome, nurture, re-engagement, onboarding), transactional emails, campaign emails, and win-back sequences [skills/emails/SKILL.md:3-39]().

### Skill Positioning in Marketing Stack

Email sequences coordinate with multiple other marketing capabilities:
- **Activation stage**: Works with `onboarding` and `signup` to support in-app activation and user flows [skills/emails/SKILL.md:3](), [skills/cro/SKILL.md:3]().
- **Retention stage**: Supports retention and churn prevention via dunning and win-back workflows [skills/emails/SKILL.md:190-204]().
- **Copywriting**: Interfaces with copy guidelines to ensure adherence to tone and avoidance of AI tells [skills/emails/SKILL.md:3]().

**Sources**: [skills/emails/SKILL.md:1-6](), [skills/emails/SKILL.md:3](), [skills/cro/SKILL.md:3]()

### Email Sequence Role in Customer Lifecycle

Title: Email Sequence Lifecycle Integration
```mermaid
graph TB
    subgraph "Activation Stage"
        Signup["User Signup"] --> Welcome["welcome-sequence<br/>emails skill<br/>lines 126-138"]
        Welcome --> Onboard["onboarding-sequence<br/>emails skill<br/>lines 164-177"]
        Onboard --> InApp["in-app onboarding<br/>Product activation"]
    end
    
    subgraph "Retention Stage"
        InApp --> Usage["usage-emails<br/>emails skill<br/>lines 205-209"]
        InApp --> Retention["retention-emails<br/>emails skill<br/>lines 190-198"]
        Retention --> Churn["churn prevention<br/>Cancel flows & dunning"]
    end
    
    subgraph "Win-Back Stage"
        Churn --> WinBack["re-engagement-sequence<br/>emails skill<br/>lines 153-163"]
        WinBack --> Nurture["lead-nurture-sequence<br/>emails skill<br/>lines 139-152"]
    end
    
    subgraph "Email Delivery Infrastructure"
        Resend["resend CLI<br/>tools/integrations/resend.md"]
        Kit["kit.js CLI<br/>tools/clis/kit.js"]
        Mailchimp["mailchimp.js CLI<br/>tools/clis/mailchimp.js"]
    end
    
    Welcome -.->|"Transactional delivery"| Resend
    Onboard -.->|"Behavior triggers"| Kit
    Retention -.->|"Marketing campaigns"| Mailchimp
```

**Sources**: [skills/emails/SKILL.md:126-209]()

---

## File Structure

The skill is defined in a single markdown file with YAML metadata:

```
skills/emails/SKILL.md
```

### Metadata

| Field | Value |
|-------|-------|
| `name` | `emails` |
| `description` | When the user wants to create or optimize an email sequence, drip campaign, automated email flow, or lifecycle email program... |
| `metadata.version` | `2.1.4` |

**Sources**: [skills/emails/SKILL.md:1-6]()

---

## Trigger Conditions and Invocation

The skill activates when user input matches trigger keywords defined in the YAML front matter [skills/emails/SKILL.md:3]().

### Trigger Keywords

| Trigger Phrase | Example User Input | Matched Intent |
|----------------|-------------------|----------------|
| `email sequence` | "Create a welcome email sequence" | Sequence design from scratch |
| `drip campaign` | "Build a drip campaign for leads" | Lead nurture automation |
| `nurture sequence` | "Set up a nurture sequence" | Educational email series |
| `onboarding emails` | "Design onboarding emails" | Post-signup activation |
| `email automation` | "Help with email automation" | General automation setup |
| `lifecycle emails` | "Audit our lifecycle emails" | Full program review |

**Sources**: [skills/emails/SKILL.md:3]()

---

## Content Structure

The skill file is organized into functional sections that guide sequence design and reference routing.

### Reference Routing Table

The skill routes users to specific reference files based on intent [skills/emails/SKILL.md:16-21]():
- **Flow Design & Templates**: `references/sequence-templates.md` [skills/emails/SKILL.md:18]()
- **Lifecycle Auditing**: `references/email-types.md` [skills/emails/SKILL.md:19]()
- **Copy & Personalization**: `references/copy-guidelines.md` [skills/emails/SKILL.md:20]()

**Sources**: [skills/emails/SKILL.md:12-21]()

---

## Sequence Templates and Strategy

The skill defines primary sequence types, lengths, and timing parameters [skills/emails/SKILL.md:78-179]().

### Sequence Types Overview

| Sequence Type | Length | Duration / Timing | Primary Goal |
|--------------|-------|----------------|--------------|
| **Welcome Sequence** | 5-7 emails | 12-14 days | Activate, build trust, convert [skills/emails/SKILL.md:126-138]() |
| **Lead Nurture Sequence** | 6-8 emails | 2-3 weeks | Build trust, demonstrate expertise, convert [skills/emails/SKILL.md:139-152]() |
| **Re-Engagement Sequence** | 3-4 emails | 2 weeks (30-60 day trigger) | Win back or clean list [skills/emails/SKILL.md:153-163]() |
| **Onboarding Sequence** | 5-7 emails | 14 days | Activate, drive to aha moment, upgrade [skills/emails/SKILL.md:164-177]() |

**Sources**: [skills/emails/SKILL.md:124-179]()

---

### Welcome Sequence Flow

Title: Welcome Sequence Logic
```mermaid
graph LR
    Trigger["Signup Event"]
    
    Trigger --> E1["Email 1: Welcome + Value<br/>Immediate"]
    E1 --> E2["Email 2: Quick Win<br/>Day 1-2"]
    E2 --> E3["Email 3: Story/Why<br/>Day 3-4"]
    E3 --> E4["Email 4: Social Proof<br/>Day 5-6"]
    E4 --> E5["Email 5: Overcome Objection<br/>Day 7-8"]
    E5 --> E6["Email 6: Core Feature<br/>Day 9-11"]
    E6 --> E7["Email 7: Conversion<br/>Day 12-14"]
```

**Template Structure** (defined at [skills/emails/SKILL.md:130-137]()):
1. **Welcome + deliver promised value**: Immediate delivery of lead magnet or access.
2. **Quick win**: Helping the user achieve a small success quickly.
3. **Story/Why**: Building brand connection.
4. **Social proof**: Case studies or testimonials.
5. **Overcome objection**: Addressing common hurdles.
6. **Core feature highlight**: Primary value deep-dive.
7. **Conversion**: Final push for the primary goal.

**Sources**: [skills/emails/SKILL.md:126-138]()

---

## Core Principles

The skill enforces four foundational principles governing email design [skills/emails/SKILL.md:54-75]().

| Principle | Definition | Application Rules |
|-----------|-----------|------------------|
| **One Email, One Job** | Each email serves a single purpose | One main CTA per email; avoid cramming multiple calls to action. |
| **Value Before Ask** | Lead with usefulness | Build trust through content before asking for a sale. |
| **Relevance Over Volume** | Quality trumps quantity | Fewer, better emails; segment for audience relevance. |
| **Clear Path Forward** | Every email advances the relationship | Make next steps obvious with actionable links. |

**Sources**: [skills/emails/SKILL.md:54-75]()

---

## Implementation via CLI Tools and Code Entities

Execution of email distribution and campaign management leverages zero-dependency CLI wrappers.

### Natural Language to Code Entity Mapping

Title: Natural Language Space to Code Entity Space - Email Operations
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLReq["'Subscribe lead to nurture sequence in Kit'"]
    end

    subgraph "Code Entity Space"
        subgraph "kit.js"
            MainKit["main()"]
            SeqSub["sequences subscribe"]
            KitAPI["api() helper function"]
        end
        
        subgraph "mailchimp.js"
            MainMC["main()"]
            CampCreate["campaigns create"]
            MCAPI["api() helper function"]
        end
    end

    NLReq --> MainKit
    MainKit --> SeqSub
    SeqSub --> KitAPI
    
    NLReq --> MainMC
    MainMC --> CampCreate
    CampCreate --> MCAPI
```

**Sources**: [tools/clis/kit.js:1-153](), [tools/clis/mailchimp.js:1-174]()

---

## Context Gathering and Agent Execution Flow

When generating sequences, agents prioritize product marketing context and assess requirements systematically.

Title: Context-Gathering and Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant Agent as "AI Agent"
    participant Context as ".agents/product-marketing.md"
    participant SKILL as "skills/emails/SKILL.md"
    
    User->>Agent: "Create a welcome sequence"
    Agent->>Context: Read positioning, ICP, and Learnings ledger [skills/emails/SKILL.md:24-28]
    Context-->>Agent: Context loaded
    
    Agent->>SKILL: Load skill (trigger: 'welcome sequence') [skills/emails/SKILL.md:3]
    
    Agent->>User: Request missing sequence type, audience, and goals [skills/emails/SKILL.md:29-51]
    User->>Agent: Provide specifics
    
    Agent->>SKILL: Apply Sequence Strategy & Templates [skills/emails/SKILL.md:78-179]
    Agent->>User: Deliver generated sequence
```

**Sources**: [skills/emails/SKILL.md:22-51](), [skills/emails/SKILL.md:78-179]()

---

