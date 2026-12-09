<!-- source: DeepWiki mcp.deepwiki.com · repo hijohnnylin/neuronpedia · page 3 Interpretability Features · fetched 2026-11-28 -->

# Interpretability Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx](apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/api/explanation/search/route.tsx](apps/webapp/app/api/explanation/search/route.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/app/page.tsx](apps/webapp/app/page.tsx)
- [apps/webapp/app/search-explanations/page.tsx](apps/webapp/app/search-explanations/page.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/explanations-searcher.tsx](apps/webapp/components/explanations-searcher.tsx)
- [apps/webapp/components/feature-selector/sourceset-selector.tsx](apps/webapp/components/feature-selector/sourceset-selector.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/public/swagger.json](apps/webapp/public/swagger.json)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)

</details>



Neuronpedia provides a comprehensive suite of interpretability tools designed to help researchers and practitioners understand the internal workings of AI models. These features enable users to visualize, search, explore, and manipulate model internals (neurons and Sparse Autoencoder features) to gain insights into how models process and generate text.

```mermaid
flowchart TD
    User["User 👤"] --> |"Explores model internals"| InterpFeatures["Interpretability Features"]
    
    subgraph "Interpretability Features"
        CircuitVis["Circuit Visualization\n(CLT)"]
        Search["Search & Exploration"]
        AutoInterp["Auto-Interpretation"]
        Steering["Model Steering"]
        SAEBench["SAEBench & Evaluation"]
    end
    
    InterpFeatures --> |"Displays"| ModelInsights["Model Insights"]
    ModelInsights --> |"Provides"| User
```
Sources: [README.md:55-58](), [apps/webapp/app/page.tsx:114-137]()

## Circuit Visualization (CLT)

The **Circuit Visualization** system, also known as **Causal Language Tracing (CLT)**, allows users to visualize the causal connections between neurons and features within a model. It helps users understand how information flows through the model and which components are most important for specific outputs.

Neuronpedia supports advanced graph types, including **Complete Replacement Models (CRMs)** which incorporate MLP transcoders and **LORSA** (Low-Rank Sparse Attention) nodes [apps/webapp/app/blog/posts/interp-explorer.mdx:60-72]().

For details, see [Circuit Visualization (CLT)](#3.1).

Sources: [apps/webapp/app/blog/posts/interp-explorer.mdx:58-78](), [apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx:54-57]()

## Search and Exploration

Neuronpedia offers multiple search modalities to discover features and patterns within models:

*   **Semantic Explanation Search:** Uses vector embeddings to find features based on natural language descriptions [README.md:12-12]().
*   **TopK-by-token Search:** Finds the top-activating features for specific tokens in a provided text [apps/webapp/components/nav/navbar-buttons.tsx:3-3]().
*   **Interpretability Explorer:** A crowdsourced, categorized reference of tools, papers, and resources [apps/webapp/app/blog/posts/interp-explorer.mdx:40-54]().
*   **UMAP & Feature Dashboards:** High-dimensional visualizations and detailed activation dashboards for every feature [README.md:12-12]().

For details, see [Search and Exploration](#3.2).

Sources: [apps/webapp/components/explanations-searcher.tsx:36-74](), [apps/webapp/app/blog/posts/interp-explorer.mdx:40-54](), [apps/webapp/app/page.tsx:37-38]()

## Auto-Interpretation

Neuronpedia uses Large Language Models (LLMs) to automatically generate human-readable explanations for neurons and features. This service supports various explainer types (logits, activations, attention) and scoring methods to validate the accuracy of the generated interpretations.

The platform also features the **Natural Language Autoencoder (NLA)**, which provides a specialized UI for exploring how language is encoded within the model [apps/webapp/components/nav/navbar-buttons.tsx:58-69]().

For details, see [Auto-Interpretation](#3.3).

Sources: [apps/webapp/app/page.tsx:41-41](), [apps/webapp/components/nav/navbar-buttons.tsx:58-69](), [README.md:12-12]()

## Model Steering

Model steering allows users to interactively manipulate model behavior by adjusting feature activations. This is primarily facilitated through the **Steerer UI** and the **Assistant Axis**, which enables monitoring and steering of specific personas or behaviors (e.g., safety-relevant features) [apps/webapp/components/nav/navbar-buttons.tsx:71-79]().

Advanced visualizations like the **Jacobian Lens** allow users to see the direct influence of features on the model's output logits [apps/webapp/components/nav/navbar-buttons.tsx:48-56]().

For details, see [Model Steering](#3.4).

Sources: [apps/webapp/app/page.tsx:39-40](), [apps/webapp/components/nav/navbar-buttons.tsx:48-79](), [apps/webapp/tests-playwright/production/gemmascope.test.ts:23-28]()

## SAEBench and Evaluation

**SAEBench** is a comprehensive framework for evaluating Sparse Autoencoders (SAEs). It provides standardized benchmarks across multiple dimensions, including sparsity (L0), reconstruction quality, and downstream task performance. The system includes an interactive evals table and specialized visualizations like **HeadVis** for inspecting attention head patterns.

For details, see [SAEBench and Evaluation](#3.5).

Sources: [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx:68-68](), [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx:48-64]()

## Feature Interaction Map

The following diagram bridges the high-level interpretability concepts to the specific code entities and UI routes that implement them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Search["Semantic Search"]
        Steer["Model Steering"]
        Circuit["Circuit Tracing"]
        Bench["SAE Evaluation"]
    end

    subgraph "Code Entity Space"
        ExpSearch["ExplanationsSearcher Component"]
        SteerUI["AssistantAxis UI"]
        CLT["CircuitCLTProvider"]
        SAEBenchUI["SAEBench Page"]
    end

    subgraph "Routes & APIs"
        SearchRoute["/search-explanations"]
        SteerRoute["/[modelId]/assistant-axis"]
        GraphRoute["/[modelId]/graph"]
        BenchRoute["/sae-bench"]
    end

    Search --- ExpSearch --- SearchRoute
    Steer --- SteerUI --- SteerRoute
    Circuit --- CLT --- GraphRoute
    Bench --- SAEBenchUI --- BenchRoute
```
Sources: [apps/webapp/components/explanations-searcher.tsx:36-74](), [apps/webapp/components/nav/navbar-buttons.tsx:48-89](), [apps/webapp/app/page.tsx:37-48]()

---

