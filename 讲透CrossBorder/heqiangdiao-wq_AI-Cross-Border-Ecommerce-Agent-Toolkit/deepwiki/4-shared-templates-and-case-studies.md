<!-- source: DeepWiki mcp.deepwiki.com · repo heqiangdiao-wq/AI-Cross-Border-Ecommerce-Agent-Toolkit · page 4 Shared Templates and Case Studies · fetched 2026-11-17 -->

# Shared Templates and Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples/README.md](Examples/README.md)
- [Templates/README.md](Templates/README.md)

</details>



This page provides a high-level overview of the shared templates used across different agent modules and presents the end-to-end case studies that demonstrate the toolkit's capabilities. These sections are crucial for understanding how different modules interact and how the entire workflow functions in practical scenarios.

## Cross-Module Templates

The `Templates/` directory houses templates that are designed for use by multiple agent modules, serving as crucial communication contracts and standardized formats. Unlike templates specific to a single agent (found within each agent's `templates/` subdirectory), these cross-module templates ensure consistency and interoperability across the toolkit [Templates/README.md:17-22]().

The primary cross-module templates include:
*   `product_brief_template.md`: This template acts as the standard intermediate output and communication contract between the `03 Listing Creative Agent`, `04 Product Image Agent`, and `05 Product Video Agent` [Templates/README.md:7, 27-33](). It defines essential fields like `core_selling_point` and `forbidden_words`, which are critical for downstream modules. If these fields are empty, downstream modules are designed to halt execution and report an error, preventing speculative processing [Templates/README.md:35-36]().
*   `keyword_analysis_template.md`: Used for the three-list keyword analysis as described in SOP 1.8, primarily by the `03 Listing Creative Agent`, potentially receiving input from the `01 Market Research Agent` [Templates/README.md:8]().
*   `cost_pricing_template.md`: This template outlines the pricing calculation model (SOP 1.9 / 3.2) and is utilized by the `02 Product Strategy Agent` [Templates/README.md:9]().
*   `output_qa_checklist.md`: A general self-inspection checklist for deliverables, applicable across all modules [Templates/README.md:10]().

For details on each template's structure and usage, see [Cross-Module Templates](#4.1).

Sources:
*   `Templates/README.md`

## End-to-End Case Studies

The `Examples/` directory contains comprehensive case studies that demonstrate the toolkit's full capabilities by chaining multiple agent modules together [Examples/README.md:3](). These examples go beyond single-module demonstrations (which are found within each agent's `examples/` subdirectory) to illustrate complete workflows [Examples/README.md:5]().

The toolkit features three primary end-to-end case studies:

1.  **Electric Scooter (Patinete Elétrico 500W)**: This case study showcases a full-chain integration from `03 Listing Creative` to `04 Product Image` to `05 Product Video` for both Shopee BR and Mercado Livre. It highlights cross-platform title compression and parameter consistency across modules [Examples/README.md:13](). This example also demonstrates the full pre-chain from `01 Market Research` to `02 Product Strategy` [Examples/README.md:21-26]().
2.  **Thermal Bag (Bolsa Térmica)**: This case study focuses on an "iterate mode" scenario, demonstrating a closed-loop revision process for when advertising performance is poor [Examples/README.md:14]().
3.  **Closed Loop**: This advanced case study illustrates a complete diagnostic, feedback, and re-testing loop involving `03 Listing Creative`, `06 Advertising Optimization`, `04 Product Image`, and `07 Review Analysis` [Examples/README.md:15]().

The case studies are structured to include product background, market analysis, AI processing flow, generated results, optimization suggestions, and crucially, the fields delivered to downstream modules to ensure reproducibility [Examples/README.md:56-66]().

For a detailed walkthrough of each case study, see [End-to-End Case Studies](#4.2).

Sources:
*   `Examples/README.md`

---

