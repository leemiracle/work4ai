<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · page 2 Skills and Intake Routing · fetched 2026-11-17 -->

# Skills and Intake Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/behavioral/product-market-route-prompts.json](evals/behavioral/product-market-route-prompts.json)
- [evals/cases/superleads_route_cases.json](evals/cases/superleads_route_cases.json)
- [shared/references/route-map.md](shared/references/route-map.md)
- [shared/references/user-intake.md](shared/references/user-intake.md)
- [skills/analyzing-product-outbound-market/SKILL.md](skills/analyzing-product-outbound-market/SKILL.md)
- [skills/researching-customer-background/SKILL.md](skills/researching-customer-background/SKILL.md)
- [skills/using-superleads/SKILL.md](skills/using-superleads/SKILL.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the three user-facing skills and the intake classification system in Superleads. The runtime maps natural-language prompts to specific business routes, interaction modes, and execution playbooks before any operational tools or scripts are invoked.

Superleads exposes three core skills:
- **Bulk Customer Development**: Product keywords + target market + customer type [skills/using-superleads/SKILL.md:3-31]().
- **Single-Customer Background Research**: Single company website, domain, or name [skills/researching-customer-background/SKILL.md:2-3]().
- **Product Outbound Market Analysis**: Specified product entering a target country/region with compliance, tariff, or price requirements [skills/analyzing-product-outbound-market/SKILL.md:2-3]().

For detailed mechanics on intake classification, route maps, and task modes, see [Intake Classification and Route Map](#2.1). For details on skill contracts, playbook structures, and user guidance, see [Skill Playbooks and User Guidance](#2.2).

Sources:
- `skills/using-superleads/SKILL.md:1-48`
- `skills/researching-customer-background/SKILL.md:1-5`
- `skills/analyzing-product-outbound-market/SKILL.md:1-5`

---

## Intake and Routing Architecture

Natural-language intake undergoes a strict pre-business-routing classification step governed by `scripts/route_superleads_intake.py` and documented in `shared/references/route-map.md` [shared/references/route-map.md:1-4]() and `shared/references/user-intake.md:1-10` [shared/references/user-intake.md:1-10](). 

The classification layer determines whether an interaction is a static metadata query, a material triage task, a bounded discovery snapshot, or formal research [shared/references/route-map.md:1-4](). 

### Natural Language Space to Code Entity Space: Intake Routing

Title: Intake Classification Flow

```mermaid
graph TD
    UserPrompt[""User Natural Language Input""] --> Classifier[""classify() in route_superleads_intake.py""]
    Classifier --> Meta[""metadata mode: help/version/feedback""]
    Classifier --> Triage[""material_triage mode: 资料初审""]
    Classifier --> Snapshot[""discovery_snapshot mode: standard discovery""]
    Classifier --> Formal[""formal_research mode: deep/audit delivery""]
    
    Meta --> Skill1[""using-superleads (SKILL.md)""]
    Snapshot --> Skill1
    Snapshot --> Skill2[""researching-customer-background (SKILL.md)""]
    Snapshot --> Skill3[""analyzing-product-outbound-market (SKILL.md)""]
    Formal --> Skill2
    Formal --> Skill3
```

Sources:
- `shared/references/route-map.md:1-12`
- `shared/references/user-intake.md:1-15`
- `evals/cases/superleads_route_cases.json:1-30`

---

## Overview of the Three User-Facing Skills

Each skill operates under a dedicated directory structure and maintains a `SKILL.md` file that acts as its binding contract with the host agent framework (such as Claude Code, Codex, or Hermes).

### 1. Bulk Customer Development (`using-superleads`)
Handles requests combining product keywords, a target market, and customer types [skills/using-superleads/SKILL.md:2-3](). It manages candidate pool generation, business relevance status assignment, and iterative batch expansion [shared/references/route-map.md:5-12]().

### 2. Single-Customer Background Research (`researching-customer-background`)
Executes due diligence on a single specified entity across six coverage groups (A–F) without generating a bulk customer list [skills/researching-customer-background/SKILL.md:2-3, 80-133](). It tracks structural relationships, evidence skeletons, and suspected trade records [skills/researching-customer-backgroundv:63-151]().

### 3. Product Outbound Market Analysis (`analyzing-product-outbound-market`)
Analyzes objective trade parameters (prices, tariffs, compliance, logistics, and COO rules) for a specific product entering a target destination via `ProductMarketAnalysisGraph` [skills/analyzing-product-outbound-market/SKILL.md:2-3, 28]().

### Natural Language Space to Code Entity Space: Skill Delegation

Title: Skill Dispatch Mapping

```mermaid
graph TD
    RouteDecision[""Route Decision Engine""] --> RouteBulk[""bulk_customer_development""]
    RouteDecision --> RouteBack[""customer_background_research""]
    RouteDecision --> RouteMkt[""product_outbound_market_analysis""]
    
    RouteBulk --> S1[""skills/using-superleads/SKILL.md""]
    RouteBack --> S2[""skills/researching-customer-background/SKILL.md""]
    RouteMkt --> S3[""skills/analyzing-product-outbound-market/SKILL.md""]
    
    S1 --> RefBulk[""bulk-customer-development-l2-template.md""]
    S2 --> RefBack[""superleads-user-guidance.md""]
    S3 --> RefMkt[""product-outbound-market-intake.md""]
```

Sources:
- `skills/using-superleads/SKILL.md:1-5`
- `skills/researching-customer-background/SKILL.md:1-5`
- `skills/analyzing-product-outbound-market/SKILL.md:1-5`
- `shared/references/route-map.md:1-12`

---

## Child Page References

For in-depth technical specifications and code implementations, refer to the following child pages:
- **[Intake Classification and Route Map](#2.1)**: Covers `route_superleads_intake.py classify()`, task modes, composite task routing logic, and routing eval test suites.
- **[Skill Playbooks and User Guidance](#2.2)**: Covers `SKILL.md` contracts, `agents/openai.yaml` exposure, and static guidance strings in `superleads_user_guidance.py`.

Sources:
- `shared/references/route-map.md:1-40`
- `shared/references/user-intake.md:1-40`

---

