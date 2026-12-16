<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Page CRO · fetched 2026-11-19 -->

# Page CRO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/__pycache__/package_skills.cpython-312.pyc](scripts/__pycache__/package_skills.cpython-312.pyc)
- [skills/ads/references/abm-playbook.md](skills/ads/references/abm-playbook.md)
- [skills/cold-email/references/deliverability.md](skills/cold-email/references/deliverability.md)
- [skills/cro/SKILL.md](skills/cro/SKILL.md)
- [skills/cro/references/form.md](skills/cro/references/form.md)
- [skills/emails/SKILL.md](skills/emails/SKILL.md)
- [skills/prospecting/references/b2b-prospecting.md](skills/prospecting/references/b2b-prospecting.md)
- [skills/prospecting/references/compliance.md](skills/prospecting/references/compliance.md)
- [skills/prospecting/references/data-sources.md](skills/prospecting/references/data-sources.md)
- [skills/prospecting/references/enrichment-playbook.md](skills/prospecting/references/enrichment-playbook.md)
- [skills/prospecting/references/saas-prospecting.md](skills/prospecting/references/saas-prospecting.md)
- [skills/schema/SKILL.md](skills/schema/SKILL.md)
- [skills/schema/evals/evals.json](skills/schema/evals/evals.json)
- [skills/schema/references/schema-examples.md](skills/schema/references/schema-examples.md)

</details>



## Purpose and Scope

The `cro` skill provides AI agents with specialized knowledge for optimizing marketing pages for conversions. This skill covers homepage optimization, landing page conversion rate improvement, feature pages, pricing pages, and blog posts. It provides a systematic framework for analyzing page performance and generating prioritized recommendations [skills/cro/SKILL.md:1-10]().

This skill focuses on **pre-signup marketing pages**. Reference routing handles specialized extensions such as form optimization via `references/form.md` and experiment design via `references/experiments.md` [skills/cro/SKILL.md:12-20](). For related conversion optimization scenarios, see:
- **Signup Flow CRO** — Registration and account creation flows (`skills/signup/SKILL.md`) [skills/cro/SKILL.md:3]()
- **Onboarding CRO** — Post-signup activation experiences (`skills/onboarding/SKILL.md`) [skills/cro/SKILL.md:3]()
- **Paywall & Upgrade CRO** — In-app upgrade moments and feature gates (`skills/paywalls/SKILL.md`) [skills/cro/SKILL.md:3]()
- **Popup CRO** — Modal and overlay optimization (`skills/popups/SKILL.md`) [skills/cro/SKILL.md:3]()

Sources: [skills/cro/SKILL.md:1-20](), [skills/cro/SKILL.md:3]()

---

## CRO Analysis Framework

The skill implements a 7-dimension analysis framework prioritized by impact. Agents use this to evaluate any provided URL or page content [skills/cro/SKILL.md:34-114]().

| Dimension | Key Evaluation Criteria | Source |
|:---|:---|:---|
| **1. Value Proposition Clarity** | 5-second test, specific benefits, customer language over jargon. | [skills/cro/SKILL.md:38-49]() |
| **2. Headline Effectiveness** | Outcome-focused patterns, specificity, message match with traffic source. | [skills/cro/SKILL.md:51-61]() |
| **3. CTA Placement & Copy** | Primary action visibility, value-oriented copy (e.g., "Start Free Trial"). | [skills/cro/SKILL.md:63-74]() |
| **4. Visual Hierarchy** | Scannability, white space, supportive imagery. | [skills/cro/SKILL.md:75-82]() |
| **5. Trust Signals** | Customer logos, specific testimonials, review scores, security badges. | [skills/cro/SKILL.md:83-93]() |
| **6. Objection Handling** | FAQ sections, guarantees, process transparency. | [skills/cro/SKILL.md:94-103]() |
| **7. Friction Points** | Form field count, navigation clutter, mobile UX, load times. | [skills/cro/SKILL.md:104-113]() |

Sources: [skills/cro/SKILL.md:34-114]()

---

## Skill Implementation & Data Flow

The `cro` skill is a knowledge module that checks for product marketing context (`.agents/product-marketing.md`) before executing its analysis workflow and routing to reference documents [skills/cro/SKILL.md:21-32]().

Title: cro Implementation Flow
```mermaid
sequenceDiagram
    participant User as "TechnicalMarketer"
    participant Agent as "AIAgent"
    participant PMC as "ProductMarketingContext"
    participant Skill as "skills/cro/SKILL.md"
    
    User->>Agent: "Optimize our pricing page"
    Agent->>Skill: LoadTriggersAndMetadata [skills/cro/SKILL.md:1-6]
    Agent->>PMC: CheckForProductMarketingContext [skills/cro/SKILL.md:23-25]
    PMC-->>Agent: ReturnPositioningAndLearnings [skills/cro/SKILL.md:27]
    
    rect gray
    Note over Agent, Skill: Analysis Phase
    Agent->>Skill: ApplyPricingPageCRO [skills/cro/SKILL.md:146-150]
    Agent->>Skill: IdentifyFrictionPoints [skills/cro/SKILL.md:104-113]
    end

    Agent->>User: OutputStructuredRecommendations [skills/cro/SKILL.md:116-132]
```

Sources: [skills/cro/SKILL.md:1-6](), [skills/cro/SKILL.md:21-32](), [skills/cro/SKILL.md:104-113](), [skills/cro/SKILL.md:116-132](), [skills/cro/SKILL.md:146-150]()

---

## Page-Specific Frameworks

The skill provides specialized guidance for different page architectures [skills/cro/SKILL.md:134-160]().

### Homepage CRO
- **Focus**: Clear positioning for cold visitors and quick paths to common conversions [skills/cro/SKILL.md:136-138]().
- **Logic**: Must handle both "ready to buy" and "still researching" segments [skills/cro/SKILL.md:139]().

### Landing Page CRO
- **Focus**: Message match with traffic source, single CTA focus (removing navigation if possible), and complete argument on one page [skills/cro/SKILL.md:141-144]().

### Pricing Page CRO
- **Focus**: Reducing "which plan is right for me?" anxiety [skills/cro/SKILL.md:146-149]().
- **Implementation**: Clear plan comparison, recommended plan indication, and addressing price/value concerns [skills/cro/SKILL.md:147-149]().

### Feature Page CRO
- **Focus**: Connecting features to benefits, use cases, examples, and clear paths to try or buy [skills/cro/SKILL.md:151-154]().

### Blog Post CRO
- **Focus**: Contextual CTAs matching content topics with inline calls-to-action at natural stopping points [skills/cro/SKILL.md:156-159]().

Sources: [skills/cro/SKILL.md:134-160]()

---

## Relationship to Code Entities

This diagram bridges natural language requests to the specific markdown entities and execution logic governing agent behavior for this skill.

Title: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        REQ["PageIsntConvertingRequest"]
        PRC["FixPricingTiersRequest"]
        BLG["GetLeadsFromBlogRequest"]
    end

    subgraph CodeEntitySpace
        SKILL_FILE["skills/cro/SKILL.md"]
        
        subgraph LogicBlocks
            INIT["InitialAssessment<br/>skills/cro/SKILL.md:21-32"]
            FRAMEWORK["CROAnalysisFramework<br/>skills/cro/SKILL.md:34-114"]
            PAGE_TYPES["PageSpecificFrameworks<br/>skills/cro/SKILL.md:134-160"]
            OUTPUT["OutputFormat<br/>skills/cro/SKILL.md:116-132"]
        end
    end

    subgraph ExternalDependencies
        PMC[".agents/product-marketing.md"]
    end

    REQ --> INIT
    INIT --> PMC
    PMC --> FRAMEWORK
    
    PRC --> PAGE_TYPES
    PAGE_TYPES --> OUTPUT
    
    BLG --> PAGE_TYPES
    FRAMEWORK --> OUTPUT
```

Sources: [skills/cro/SKILL.md:21-160](), [skills/cro/SKILL.md:1-6]()

---

## Integration and Related Skills

The `cro` skill references and composes with other skills when specific optimization vectors are identified [skills/cro/SKILL.md:185-191]().

- **`signup`**: Referenced if the issue is in the signup process itself [skills/cro/SKILL.md:187]().
- **`popups`**: Referenced if considering popups and lead magnets as part of the strategy [skills/cro/SKILL.md:188]().
- **`copywriting`**: Referenced if the page requires a complete copy rewrite [skills/cro/SKILL.md:189]().
- **`ab-testing`**: Referenced to properly test recommended changes using statistical controls [skills/cro/SKILL.md:190]().

Sources: [skills/cro/SKILL.md:185-191]()

---

