<!-- source: DeepWiki mcp.deepwiki.com · repo heqiangdiao-wq/AI-Cross-Border-Ecommerce-Agent-Toolkit · page 3 Agent Modules · fetched 2026-11-17 -->

# Agent Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/README.md](Agents/README.md)
- [README.md](README.md)
- [docs/电商运营SOP总框架.pdf](docs/电商运营SOP总框架.pdf)

</details>



This page provides a high-level overview of the seven agent modules within the AI Cross-Border Ecommerce Agent Toolkit. Each module is designed to automate specific tasks in the e-commerce operation workflow, translating established Standard Operating Procedures (SOPs) into AI agent workflows. We will explore their standard folder structure, their individual responsibilities, and the crucial hand-off chain that connects them into a cohesive, closed-loop system. For detailed information on each agent, please refer to their respective child pages.

Sources:
- [README.md:3-4]()
- [README.md:11-14]()

## Standard Agent Module Structure

Each agent module adheres to a consistent directory structure to ensure clarity and ease of use. This structure facilitates understanding of the agent's purpose, how to interact with it, and provides examples of its output.

The standard folder shape for each agent module is as follows:
- `README.md`: Describes the problem the agent solves, its inputs and outputs, usage instructions, and known limitations.
- `prompts/`: Contains the `00_system` prompt and numbered task-specific prompts that guide the LLM's reasoning.
- `templates/`: Houses standard input templates for feeding data to the agent and standard output templates for the agent's generated results.
- `examples/`: Provides real-world product run-through records, including expected results, to demonstrate the agent's capabilities.

```text
<NN>_<Name>_Agent/
├── README.md        # Problem statement, input/output, usage, limitations
├── prompts/         # System Prompt + Task Prompts
├── templates/       # Standard input template + Standard output template
└── examples/        # Real product run-through records
```

Sources:
- [Agents/README.md:5-11]()

## The Seven Agent Modules

The toolkit comprises seven distinct agent modules, each addressing a specific stage of the e-commerce process. These modules are categorized into three main clusters: Analysis, Creative, and Operations.

The modules are:
- **01 Market Research Agent**: Focuses on initial market analysis, capacity, concentration, price bands, and configuration combinations. For details, see [01 Market Research Agent](#3.1).
- **02 Product Strategy Agent**: Determines product positioning, configuration, core selling points, pricing models, and SKU roles. For details, see [02 Product Strategy Agent](#3.2).
- **03 Listing Creative Agent**: Generates listing content, including keyword classification, titles, descriptions, and compliance checks. For details, see [03 Listing Creative Agent](#3.3).
- **04 Product Image Agent**: Plans nine-grid image layouts, generates image prompts, and performs compliance self-checks. For details, see [04 Product Image Agent](#3.4).
- **05 Product Video Agent**: Creates video scripts, storyboards, AI video prompts, and voiceovers/subtitles. For details, see [05 Product Video Agent](#3.5).
- **06 Advertising Optimization Agent**: Diagnoses advertising funnels, calculates breakeven points, and models budgets/ROI. For details, see [06 Advertising Optimization Agent](#3.6).
- **07 Review Analysis Agent**: Categorizes and attributes reviews, detects misunderstandings, and suggests detail page revisions. For details, see [07 Review Analysis Agent](#3.7).

Sources:
- [README.md:48-56]()
- [Agents/README.md:19-37]()

## Agent Hand-off Chain and Closed-Loop Workflow

The seven agent modules form a complete and closed-loop workflow, ensuring continuous optimization and refinement of e-commerce operations. The process begins with market analysis and product strategy, moves to creative asset generation, and then incorporates feedback from advertising and review analysis to iterate and improve.

The overall workflow can be visualized as follows:

```mermaid
flowchart LR
    A["01 Market Research Agent"] --> B["02 Product Strategy Agent"]
    B --> C["03 Listing Creative Agent"]
    C --> D["04 Product Image Agent"]
    C --> E["05 Product Video Agent"]
    D --> F["Listing on Platform"]
    E --> F
    F --> G["06 Advertising Optimization Agent"]
    F --> H["07 Review Analysis Agent"]
    G -.-> I["Iterate 03/04"]
    H -.-> I
    I --> J["Re-test"]
    J --> K{"Meet Target?"}
    K -- "Yes" --> L["Scale Up"]
    K -- "No" --> G
```

This chain emphasizes the sequential nature of the agents, with outputs from upstream agents serving as critical inputs for downstream ones. For instance, the `01 Market Research Agent` provides `target_price_range`, `recommended_config`, `opportunity_config`, and `cost_floor_price` to the `02 Product Strategy Agent`. Without these, the `02 Product Strategy Agent` cannot determine pricing or confirm configurations, leading to an error. Similarly, the `03 Listing Creative Agent` must provide `core_selling_point`, `spec_table`, `forbidden_words`, and `title_final` before the `04 Product Image Agent` and `05 Product Video Agent` can begin their work.

The closed-loop aspect is crucial, where feedback from `06 Advertising Optimization Agent` and `07 Review Analysis Agent` flows back to `03 Listing Creative Agent` and `04 Product Image Agent` for iterative improvements. This ensures that product listings and creative assets are continuously refined based on real-world performance and customer feedback.

### Forward Contracts

The forward contracts define the mandatory outputs from an upstream agent that are required by a downstream agent.

| Upstream Agent | Must Provide | Downstream Agent | Behavior if Missing |
|---|---|---|---|
| `01 Market Research Agent` | `target_price_range` / `recommended_config` / `opportunity_config` / `cost_floor_price` | `02 Product Strategy Agent` | `02` cannot price or confirm configuration → Error |
| `02 Product Strategy Agent` | `core_selling_point` (unique) / `secondary_points` / `forbidden_words_seed` / `after_sales_commitment` | `03 Listing Creative Agent` | `03` cannot converge selling points → Error |
| `02 Product Strategy Agent` | `breakeven_roas_by_sku` | `06 Advertising Optimization Agent` | `06` cannot determine ad profitability → Refuses ROI conclusion |
| `03 Listing Creative Agent` | `core_selling_point` / `spec_table` / `forbidden_words` / `title_final` | `04 Product Image Agent` / `05 Product Video Agent` | **Blocked**, `04`/`05` cannot start |

### Feedback Loop Contracts

The feedback loop contracts detail how insights from `06 Advertising Optimization Agent` and `07 Review Analysis Agent` are used to refine outputs from `03 Listing Creative Agent` and `04 Product Image Agent`.

| Upstream Agent | Output Fields | Feedback Target | Constraint |
|---|---|---|---|
| `06 Advertising Optimization Agent` | `symptom_by_group` / `ctr_fail_groups` / `atc_fail_groups` / `cvr_fail_groups` / `breakeven_roas` | `03 Listing Creative Agent` (iterate), `04 Product Image Agent` (iterate) | **Only modify the环节 pointed to by the symptom**, leave others unchanged |
| `07 Review Analysis Agent` | `review_patch_suggestions` / `forbidden_words_candidates` / `selling_points_ranked` / `packaging_clarity_needed` | `03 Listing Creative Agent` (iterate), `04 Product Image Agent` (iterate) | Revision copy must be in the **target market's native language** and directly pasteable |

Sources:
- [README.md:58-68]()
- [README.md:88-104]()
- [Agents/README.md:50-69]()
- [Agents/README.md:71-79]()
- [Agents/README.md:81-85]()

---

