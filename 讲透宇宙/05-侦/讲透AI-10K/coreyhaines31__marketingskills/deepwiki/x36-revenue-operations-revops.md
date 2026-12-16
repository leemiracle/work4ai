<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Revenue Operations (RevOps) · fetched 2026-11-19 -->

# Revenue Operations (RevOps)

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



The Revenue Operations (RevOps) skill provides a framework for designing and optimizing the systems that connect marketing, sales, and customer success into a unified revenue engine. It focuses on the technical implementation of lead lifecycles, scoring models, and automated routing rules within a CRM to eliminate handoff leaks and increase pipeline velocity.

## Purpose and Scope

RevOps acts as the operational glue between GTM (Go-To-Market) strategy and technical execution. The primary goal is to establish a "Single Source of Truth" by picking a CRM as the canonical record and syncing all marketing and product data to it [skills/revops/SKILL.md:32-33]().

The scope includes:
*   **Lead Lifecycle Management:** Defining stages from Subscriber to Evangelist [skills/revops/SKILL.md:50-58]().
*   **Lead Scoring:** Implementing fit (explicit) and engagement (implicit) models [skills/revops/SKILL.md:83-95]().
*   **Routing Logic:** Automating lead distribution based on territories, accounts, or round-robin rules [skills/revops/SKILL.md:126-131]().
*   **SLA Enforcement:** Measuring and alerting on speed-to-lead benchmarks [skills/revops/SKILL.md:71-78]().
*   **Pipeline Hygiene:** Managing deal stages and stale deal detection [skills/revops/references/automation-playbooks.md:81-92]().

Sources: [skills/revops/SKILL.md:32-33](), [skills/revops/SKILL.md:50-58](), [skills/revops/SKILL.md:71-78](), [skills/revops/SKILL.md:83-95](), [skills/revops/SKILL.md:126-131](), [skills/revops/references/automation-playbooks.md:81-92]()

## Lead Lifecycle Framework

The lifecycle framework defines the technical state transitions a contact undergoes. Each stage requires specific entry and exit criteria to ensure data hygiene across the funnel [skills/revops/SKILL.md:48-58]().

### Lifecycle State Transitions

The following diagram illustrates the flow of a contact through the revenue engine, mapping the natural language stages to the operational owners.

**Title: Lead Lifecycle State Machine**
```mermaid
graph TD
    subgraph "Marketing_Owned"
        Subscriber[("Subscriber")] -- "Provides_Company_Info" --> Lead[("Lead")]
        Lead -- "Passes_Fit_Engagement_Threshold" --> MQL[("MQL")]
    end

    subgraph "Sales_Owned"
        MQL -- "Sales_Accepts_or_Rejects_within_SLA" --> SQL[("SQL")]
        SQL -- "Qualifies_via_Conversation" --> Opportunity[("Opportunity")]
        Opportunity -- "Closed_Won_Deal" --> Customer[("Customer")]
    end

    subgraph "CS_Marketing_Owned"
        Customer -- "High_NPS_Referral_Activity" --> Evangelist[("Evangelist")]
    end

    style MQL stroke-width:4px
    style SQL stroke-width:4px
```
Sources: [skills/revops/SKILL.md:50-58](), [skills/revops/references/lifecycle-definitions.md:7-138]()

### Outbound Lifecycle Stages

For outbound contacts, a separate set of stages is defined to track progress:
*   **Targeted:** Contact identified for outreach.
*   **In Sequence:** Contact is actively being engaged through a cadence.
*   **Replied:** Contact has responded to an outreach.
*   **Positive:** Reply indicates interest.
*   **Meeting Booked:** A meeting has been scheduled.
*   **Meeting Held:** The scheduled meeting has occurred.
*   **Opportunity:** Qualified and moved to sales pipeline.

These stages include fields for `signal`, `tier`, `sequence`, and `channel` to ensure proper attribution of meetings [skills/revops/SKILL.md:60-61]().

Sources: [skills/revops/SKILL.md:60-61]()

## Lead Scoring Implementation

Scoring is divided into **Fit (Explicit)** and **Engagement (Implicit)** dimensions. A contact typically becomes a Marketing Qualified Lead (MQL) only when the combined score crosses a defined threshold (usually 50-80 points on a 100-point scale) [skills/revops/SKILL.md:62-67](), [skills/revops/SKILL.md:109]().

### Scoring Dimensions and Weights

| Category | Attribute / Signal | Example Point Value | Decay Logic |
| :--- | :--- | :--- | :--- |
| **Explicit (Fit)** | Company size 500-5000 | +20 [skills/revops/references/lifecycle-definitions.md:152]() | None |
| **Explicit (Fit)** | Decision-maker role | +15 [skills/revops/references/lifecycle-definitions.md:154]() | None |
| **Implicit (Engagement)** | Used core feature 3+ times (PLG) | +25 [skills/revops/references/lifecycle-definitions.md:163]() | None |
| **Implicit (Engagement)** | Requested demo (Sales-Led) | +25 [skills/revops/references/lifecycle-definitions.md:188]() | None |
| **Negative Scoring** | Competitor email domains | -X [skills/revops/SKILL.md:99]() | Immediate |
| **Negative Scoring** | Student/personal email | -X [skills/revops/SKILL.md:100]() | Immediate |

Sources: [skills/revops/SKILL.md:62-67](), [skills/revops/SKILL.md:87-90](), [skills/revops/SKILL.md:99-103](), [skills/revops/SKILL.md:109](), [skills/revops/references/lifecycle-definitions.md:152-154](), [skills/revops/references/lifecycle-definitions.md:163](), [skills/revops/references/lifecycle-definitions.md:188]()

### Building a Scoring Model

The process for building a robust scoring model involves several steps to ensure accuracy and effectiveness:
1.  **Define ICP Attributes:** Identify and weight attributes of your Ideal Customer Profile.
2.  **Identify High-Intent Signals:** Analyze won and lost outcomes from an eligible cohort, using only features available at the qualification decision point.
3.  **Set Point Values:** Assign points to each attribute and behavior.
4.  **Set MQL Threshold:** Determine the score at which a lead becomes an MQL (e.g., 50-80 points).
5.  **Test and Validate:** Freeze the rule and test against a holdout group, reporting precision, recall, missed wins, false positives, and workload.
6.  **Pilot and Tune:** Implement with monitoring and rollback capabilities, tuning on development cohorts while preserving an untouched holdout for each promotion [skills/revops/SKILL.md:106-112]().

Sources: [skills/revops/SKILL.md:106-112]()

## Automated Routing Rules

Routing ensures that leads are delivered to the correct representative instantly. The system follows a "Specific-to-General" logic: it checks for named accounts first, then territories, and finally falls back to a round-robin distribution [skills/revops/SKILL.md:135-136]().

### Routing Methods

| Method | How It Works | Best For |
| :--- | :--- | :--- |
| **Round-robin** | Distribute evenly across reps | Equal territories, similar deal sizes |
| **Territory-based** | Assign by geography, vertical, or segment | Regional teams, industry specialists |
| **Account-based** | Named accounts go to named reps | ABM motions, strategic accounts |
| **Skill-based** | Route by deal complexity, product line, or language | Diverse product lines, global teams |

Sources: [skills/revops/SKILL.md:128-133]()

### Routing Logic Flow

This diagram bridges the high-level routing strategy to the implementation logic found in CRM workflows.

**Title: RevOps Routing Logic (Code Entity Space)**
```mermaid
flowchart TD
    NewLeadEvent["New_Lead_Event"] --> CheckNamedTargetAccount["Check_Named_Target_Account"]
    CheckNamedTargetAccount -- "Match_Found" --> RouteToAccountOwner["Route_to_Account_Owner"]
    CheckNamedTargetAccount -- "No_Match" --> CheckTerritoryMatch["Check_Territory_Match"]
    
    CheckTerritoryMatch -- "Geo_Industry_Match" --> RouteToTerritoryOwner["Route_to_Territory_Owner"]
    CheckTerritoryMatch -- "No_Match" --> RoundRobinDispatcher["Round_Robin_Dispatcher"]
    
    subgraph "CRM_Implementation_Logic"
        RoundRobinDispatcher --> RotationCounterProperty["Rotation_Counter_Property"]
        RotationCounterProperty --> AssignContactOwner["Assign_Contact_Owner"]
        AssignContactOwner --> CreateFollowUpTaskWithSLA["Create_Follow_up_Task_with_SLA"]
    end
```
Sources: [skills/revops/SKILL.md:126-131](), [skills/revops/SKILL.md:135-136]()

## Pipeline Velocity and SLAs

Pipeline velocity is heavily dependent on **Speed-to-Lead**. Response time is the single biggest factor in lead conversion; contacting within 5 minutes is 21x more likely to qualify [skills/revops/SKILL.md:142-143]().

### MQL-to-SQL Handoff SLA

A critical component of pipeline velocity is the Service Level Agreement (SLA) for MQL-to-SQL handoff. This defines response times and accountability:
*   **MQL alert:** Sent to assigned rep.
*   **Rep contact:** Within 4 hours (business hours).
*   **Rep qualification/rejection:** Within 48 hours.
*   **Rejected MQLs:** Go to recycling nurture with a reason code [skills/revops/SKILL.md:73-77]().

### SLA Automation Playbook

To enforce these benchmarks, the RevOps system implements escalation recipes in tools like HubSpot or Salesforce. For example, a HubSpot workflow for MQL SLA Escalation:
1.  **Trigger:** Contact property "Lifecycle Stage" equals "MQL" AND "Days since last contacted" is greater than 0.5 (12 hours) [skills/revops/references/automation-playbooks.md:24-25]().
2.  **Actions:**
    *   Send internal email to contact owner: "SLA warning: [Contact Name] has not been contacted" [skills/revops/references/automation-playbooks.md:27]().
    *   If no activity after 24 hours, alert sales manager [skills/revops/references/automation-playbooks.md:28]().
    *   If no activity after 48 hours, reassign contact owner (if rule agreed) or alert manager [skills/revops/references/automation-playbooks.md:29]().
    *   Create urgent task for new owner [skills/revops/references/automation-playbooks.md:30]().

Sources: [skills/revops/SKILL.md:73-77](), [skills/revops/SKILL.md:142-143](), [skills/revops/references/automation-playbooks.md:24-30]()

### Pipeline Stages

| Stage | Required Fields | Exit Criteria |
| :--- | :--- | :--- |
| **Discovery** | Pain points, Use case | Discovery call completed |
| **Validation** | Success criteria | Demo/POC successful |
| **Proposal** | Final pricing | Proposal sent |
| **Negotiation** | Legal/Security review | Contract sent |

Sources: [skills/revops/SKILL.md:157]()

## Data Hygiene and Tooling

RevOps maintains the integrity of the "Single Source of Truth" through automated data hygiene and integration architectures. This includes managing negative scoring for competitors and job-seekers to keep the pipeline clean [skills/revops/SKILL.md:99-103]().

**Title: RevOps Data Flow Architecture**
```mermaid
graph LR
    MarketingAutomationPlatform["Marketing_Automation_Platform"] -- "Sync_Contact_Properties" --> CRMSystemOfRecord["CRM_System_of_Record"]
    ProductUsageData["Product_Usage_Data"] -- "Implicit_Scoring_Signals" --> CRMSystemOfRecord
    EnrichmentTools["Enrichment_Tools_(Clay,_Clearbit)"] -- "Explicit_Fit_Data" --> CRMSystemOfRecord
    
    subgraph "CRM_Workflow_Engine"
        AutoMQLonThreshold["Auto_MQL_on_Threshold"]
        SLATimerAndEscalation["SLA_Timer_and_Escalation"]
        RoutingDecisionTree["Routing_Decision_Tree"]
    end
    
    CRMSystemOfRecord -- "Alert_Notification" --> SalesRepPushEmail["Sales_Rep_Push_Email"]
    CRMSystemOfRecord -- "Task_Sync" --> SalesEngagementPlatform["Sales_Engagement_Platform"]
```
Sources: [skills/revops/SKILL.md:32-33](), [skills/revops/SKILL.md:99-103](), [skills/revops/references/automation-playbooks.md:38-46]()

---

