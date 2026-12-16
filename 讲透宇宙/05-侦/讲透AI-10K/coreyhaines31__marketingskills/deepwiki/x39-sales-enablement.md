<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Sales Enablement · fetched 2026-11-19 -->

# Sales Enablement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cold-email/SKILL.md](skills/cold-email/SKILL.md)
- [skills/cold-email/references/benchmarks.md](skills/cold-email/references/benchmarks.md)
- [skills/cold-email/references/follow-up-sequences.md](skills/cold-email/references/follow-up-sequences.md)
- [skills/cold-email/references/frameworks.md](skills/cold-email/references/frameworks.md)
- [skills/cold-email/references/multichannel-cadence.md](skills/cold-email/references/multichannel-cadence.md)
- [skills/cold-email/references/personalization.md](skills/cold-email/references/personalization.md)
- [skills/cold-email/references/subject-lines.md](skills/cold-email/references/subject-lines.md)
- [skills/revops/SKILL.md](skills/revops/SKILL.md)
- [skills/revops/references/automation-playbooks.md](skills/revops/references/automation-playbooks.md)
- [skills/revops/references/lifecycle-definitions.md](skills/revops/references/lifecycle-definitions.md)
- [skills/sales-enablement/SKILL.md](skills/sales-enablement/SKILL.md)

</details>



The `sales-enablement` skill is a technical knowledge module designed to generate high-conversion sales collateral, including pitch decks, one-pagers, objection handling frameworks, and demo scripts. It focuses on the transition from marketing-led interest to sales-led closing, providing structured frameworks that ensure consistency across the sales organization.

## Purpose and Scope

The primary goal of this skill is to equip sales representatives with materials they actually use, moving away from generic marketing copy toward situation-specific, outcome-oriented tools.

*   **Pitch Decks**: A 10-12 slide narrative framework focused on the "Story Arc" rather than a feature tour [skills/sales-enablement/SKILL.md:59-71]().
*   **Objection Handling**: A structured "Acknowledge-Reframe-Evidence-Bridge-Follow-up" model for neutralizing sales friction [skills/sales-enablement/SKILL.md:131-140]().
*   **One-Pagers**: Condensed "leave-behind" assets designed for internal champion selling [skills/sales-enablement/SKILL.md:91-105]().
*   **Sales Playbooks**: Comprehensive guides covering discovery, demoing, and closing [skills/sales-enablement/SKILL.md:186-200]().
*   **Cold Call Scripts**: Structured talk tracks for initial outbound phone contact [skills/sales-enablement/SKILL.md:202-202]().
*   **ROI Calculators**: Logic and frameworks for demonstrating quantifiable value [skills/sales-enablement/SKILL.md:150-169]().

**Distinctions:**
*   **vs. Competitor Alternatives**: Use `competitor-alternatives` for public-facing comparison pages and battle cards [skills/sales-enablement/SKILL.md:3-3]().
*   **vs. Cold Email**: Use `cold-email` for initial outbound outreach and sequence prospecting [skills/sales-enablement/SKILL.md:3-3]().
*   **vs. Copywriting**: Use `copywriting` for general website and marketing asset copy [skills/sales-enablement/SKILL.md:3-3]().
*   **vs. Offers**: Use `offers` for the actual core deliverable, bonuses, and guarantees [skills/sales-enablement/SKILL.md:3-3]().

Sources: [skills/sales-enablement/SKILL.md:3-3](), [skills/sales-enablement/SKILL.md:59-71](), [skills/sales-enablement/SKILL.md:91-105](), [skills/sales-enablement/SKILL.md:131-140](), [skills/sales-enablement/SKILL.md:150-169](), [skills/sales-enablement/SKILL.md:186-200](), [skills/sales-enablement/SKILL.md:202-202]()

## System Architecture and Data Flow

The `sales-enablement` skill operates by consuming product context and outputting structured sales assets. It relies heavily on the `product-marketing.md` context file to maintain brand and product consistency.

### Data Integration Flow

The following diagram illustrates how the skill processes input data to generate specific sales outputs.

**Sales Enablement Entity Relationship**
```mermaid
graph TD
    PMC[".agents/product-marketing.md"] --> SE_SKILL["skills/sales-enablement/SKILL.md"]
    USER_INPUT["User Prompt (e.g., 'Create a pitch deck')"] --> SE_SKILL
    
    subgraph "Knowledge Components"
        SE_SKILL --> DECK_FRAME["references/deck-frameworks.md"]
        SE_SKILL --> OBJ_LIB["references/objection-library.md"]
        SE_SKILL --> TEMPLATES["references/one-pager-templates.md"]
        SE_SKILL --> DEMO_TEMPLATES["references/demo-scripts.md"]
        SE_SKILL --> COLD_CALL_SCRIPTS["references/cold-call-scripts.md"]
    end
    
    subgraph "Output Generation"
        SE_SKILL --> PITCH_DECK["12-Slide Pitch Deck"]
        SE_SKILL --> OBJ_DOC["Objection Handling Doc"]
        SE_SKILL --> ROI_CALC["ROI Calculator Logic"]
        SE_SKILL --> DEMO_SCRIPT["Demo Script / Talk Track"]
        SE_SKILL --> COLD_CALL_SCRIPT["Cold Call Script"]
    end
```
Sources: [skills/sales-enablement/SKILL.md:14-17](), [skills/sales-enablement/SKILL.md:87-87](), [skills/sales-enablement/SKILL.md:146-146](), [skills/sales-enablement/SKILL.md:173-173](), [skills/sales-enablement/SKILL.md:202-202]()

## Implementation Details

### Pitch Deck Framework (10-12 Slides)
The skill implements a specific narrative structure designed to build urgency before presenting the solution:
1.  **Current World Problem**: The pain your buyer lives with today [skills/sales-enablement/SKILL.md:61-61]().
2.  **Cost of the Problem**: What inaction costs (time, money, risk) [skills/sales-enablement/SKILL.md:62-62]().
3.  **The Shift Happening**: Market or technology change creating urgency [skills/sales-enablement/SKILL.md:63-63]().
4.  **Your Approach**: How you solve it differently [skills/sales-enablement/SKILL.md:64-64]().
5.  **Product Walkthrough**: 3-4 key workflows, not a feature tour [skills/sales-enablement/SKILL.md:65-65]().
6.  **Proof Points**: Metrics, logos, analyst recognition [skills/sales-enablement/SKILL.md:66-66]().
7.  **Case Study**: One customer story told well [skills/sales-enablement/SKILL.md:67-67]().
8.  **Implementation / Timeline**: How they get from here to live [skills/sales-enablement/SKILL.md:68-68]().
9.  **ROI / Value**: Expected return and payback period [skills/sales-enablement/SKILL.md:69-69]().
10. **Pricing Overview**: Transparent, tiered if applicable [skills/sales-enablement/SKILL.md:70-70]().
11. **Next Steps / CTA**: Clear action with timeline [skills/sales-enablement/SKILL.md:71-71]().

The skill also provides persona-specific customizations for Technical Buyers (emphasizing architecture), Economic Buyers (emphasizing ROI), and Champions (emphasizing internal selling points) [skills/sales-enablement/SKILL.md:86-92]().

Sources: [skills/sales-enablement/SKILL.md:59-71](), [skills/sales-enablement/SKILL.md:86-92]()

### Objection Handling Logic
The system categorizes objections (Price, Timing, Competition, Authority, Status Quo) and applies a response framework [skills/sales-enablement/SKILL.md:120-131]().

**Response Framework Implementation:**
| Component | Description |
| :--- | :--- |
| **Objection Statement** | The exact phrasing used by the prospect [skills/sales-enablement/SKILL.md:135-135](). |
| **Why they say it** | The real concern behind the words [skills/sales-enablement/SKILL.md:136-136](). |
| **Response Approach** | How to acknowledge and redirect the concern [skills/sales-enablement/SKILL.md:137-137](). |
| **Proof Point** | Specific evidence or metrics to address the concern [skills/sales-enablement/SKILL.md:138-138](). |
| **Follow-up Question** | A bridge to keep the conversation moving [skills/sales-enablement/SKILL.md:139-139](). |

Sources: [skills/sales-enablement/SKILL.md:120-140]()

### Demo Script Orchestration
The skill utilizes scene-by-scene templates for different call types, ensuring reps follow a logical progression from discovery to technical deep-dives [skills/sales-enablement/SKILL.md:173-173]().

**Demo Script Workflow**
```mermaid
graph TD
    subgraph "Discovery Call Script"
        SCENE1["Scene 1: Opening (3m)"] --> SCENE2["Scene 2: Situation (7m)"]
        SCENE2 --> SCENE3["Scene 3: Pain (10m)"]
        SCENE3 --> SCENE4["Scene 4: Impact (5m)"]
        SCENE4 --> SCENE5["Scene 5: Buying Process (3m)"]
        SCENE5 --> SCENE6["Scene 6: Close (2m)"]
    end
    
    SCENE6 -- "Handoff" --> DEMO["First Demo Script"]
    
    subgraph "First Demo Script"
        D1["Recap Pain"] --> D2["Workflow 1 (Primary Pain)"]
        D2 --> D3["Workflow 2 (Secondary Pain)"]
        D3 --> D4["Workflow 3 (Differentiator)"]
        D4 --> D5["Proof & Close"]
    end
```
Sources: [skills/sales-enablement/SKILL.md:173-173]()

### Cold Call Script Generation
The skill provides frameworks for cold call scripts, focusing on brevity, value, and handling common responses. These scripts are designed to be concise and direct, aiming to qualify interest quickly.

**Cold Call Script Structure**
```mermaid
graph TD
    A[Opening: "Hi [Name], this is [Your Name] from [Company]. Did I catch you at a bad time?"] --> B{Prospect Response}
    B -- "Yes" --> C[Acknowledge & Offer to Reschedule/Email]
    B -- "No" --> D[Permission-Based Opener: "Great. The reason for my call is [brief value prop]. Do you have 30 seconds for me to explain?"]
    D --> E{Prospect Response}
    E -- "Yes" --> F[Value Proposition: "We help [ICP] achieve [outcome] by [unique mechanism]. For example, [Customer X] saw [result]."]
    F --> G[Qualifying Question: "Does [problem] resonate with you at all?"]
    G --> H{Prospect Response}
    H -- "Yes" --> I[Next Step: "Would it make sense to schedule a quick 15-minute chat to explore this further?"]
    H -- "No" --> J[Handle Objection / Reframe Value]
    J --> I
    E -- "No" --> C
```
Sources: [skills/sales-enablement/SKILL.md:202-202]()

## Revenue Operations (RevOps) Integration

Sales Enablement outputs are designed to be triggered at specific stages of the lead lifecycle managed by the `revops` skill.

**Lead Lifecycle and Enablement Triggers**
```mermaid
graph LR
    subgraph "RevOps Lifecycle Stages"
        SUBSCRIBER["Subscriber"] --> LEAD["Lead"]
        LEAD --> MQL["MQL (Marketing Qualified Lead)"]
        MQL --> SQL["SQL (Sales Qualified Lead)"]
        SQL --> OPPORTUNITY["Opportunity"]
        OPPORTUNITY --> CUSTOMER["Customer"]
        CUSTOMER --> EVANGELIST["Evangelist"]
    end

    subgraph "Enablement Asset Types"
        ONE_PAGER["One-Pager / Leave-Behind"]
        PITCH_DECK["Pitch Deck"]
        ROI_CALC["ROI Calculator"]
        PLAYBOOK["Sales Playbook"]
        COLD_CALL_SCRIPT["Cold Call Script"]
    end

    MQL -- "Sales Acceptance" --> COLD_CALL_SCRIPT
    MQL -- "Sales Acceptance" --> ONE_PAGER
    SQL -- "Discovery Call" --> PITCH_DECK
    OPPORTUNITY -- "Business Case" --> ROI_CALC
    SQL -- "Rep Guidance" --> PLAYBOOK
```
Sources: [skills/revops/SKILL.md:46-58](), [skills/sales-enablement/SKILL.md:150-169](), [skills/sales-enablement/SKILL.md:186-200](), [skills/sales-enablement/SKILL.md:202-202]()

## Technical Reference: ROI Calculators

The skill generates logic for ROI calculators based on three primary data dimensions:
1.  **Inputs**: Prospect-provided metrics (Time spent, current tool costs, error rates, team size) [skills/sales-enablement/SKILL.md:154-158]().
2.  **Calculations**: Formulas for value (Time saved per period, cost reduction in headcount/errors, revenue impact via faster deals) [skills/sales-enablement/SKILL.md:160-163]().
3.  **Outputs**: Prospect-facing results (Annual ROI %, Payback period in months, Total 3-year value) [skills/sales-enablement/SKILL.md:165-168]().

Sources: [skills/sales-enablement/SKILL.md:154-168]()

## Related Skills

| Skill | Relationship |
| :--- | :--- |
| `revops` | Defines the stages where enablement assets are deployed, particularly MQL to SQL handoff [skills/revops/SKILL.md:46-58](). |
| `cold-email` | Provides context for cold outreach strategies, which may precede cold calls or be part of a multichannel cadence [skills/cold-email/SKILL.md:3-3](). The `sales-enablement` skill provides the call scripts for the `cold-email` skill's multichannel cadences [skills/cold-email/references/multichannel-cadence.md:53-53](). |
| `competitor-profiling` | Researches competitors to inform the "Proof Points" and "Shift" slides in decks, and for battle cards [skills/sales-enablement/SKILL.md:58-59](). |
| `pricing` | Informs the "Pricing Overview" slide and packaging logic [skills/sales-enablement/SKILL.md:70-70](). |

Sources: [skills/sales-enablement/SKILL.md:3-3](), [skills/sales-enablement/SKILL.md:58-59](), [skills/sales-enablement/SKILL.md:70-70](), [skills/cold-email/SKILL.md:3-3](), [skills/cold-email/references/multichannel-cadence.md:53-53](), [skills/revops/SKILL.md:46-58]()

---

