<!-- source: DeepWiki mcp.deepwiki.com · repo mnfst/awesome-free-llm-apis · page 5 free-llm-apis Agent Skill · fetched 2026-11-19 -->

# free-llm-apis Agent Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [free-llm-apis/SKILL.md](free-llm-apis/SKILL.md)

</details>



This page provides an overview of the `free-llm-apis` agent skill, defined in [free-llm-apis/SKILL.md](). This skill is designed to guide users through the process of selecting a free Large Language Model (LLM) API provider and configuring their API keys. It acts as an intelligent assistant, helping users navigate the various options available in the `awesome-free-llm-apis` catalog.

The skill's primary purpose is to simplify the initial setup for developers looking to integrate free-tier LLMs into their applications. It achieves this by offering a structured workflow for provider selection, linking to detailed setup instructions, and providing a quick test template for verification.

## Skill Workflow and Provider Selection

The `free-llm-apis` skill is triggered by natural language queries related to setting up free LLM APIs, obtaining API keys, or inquiring about free tiers for AI models [free-llm-apis/SKILL.md:3-3](). Once activated, it guides the user through a selection process based on their priorities.

The skill's frontmatter defines its `name` and `description`, along with a list of `triggers` that activate it [free-llm-apis/SKILL.md:1-3](). A key component of the skill is a priority table that helps users choose a provider based on criteria such as rate limits, model selection, inference speed, token budget, and geographical location [free-llm-apis/SKILL.md:14-23]().

The skill categorizes providers into "Provider APIs" (companies that train models) and "Inference providers" (third-party platforms hosting open-weight models) [free-llm-apis/SKILL.md:25-32](). This distinction helps users understand the different types of services available.

For details on the skill's triggers, the priority table, the selection workflow, and the quick test template, see [Skill Workflow and Provider Selection](#5.1).

### Skill Workflow Diagram

```mermaid
graph TD
    A[User Query] --> B{Trigger Skill?};
    B -- Yes --> C[SKILL.md: "free-llm-apis" Activated];
    C --> D{Ask User Priorities};
    D -- "e.g., 'Highest rate limits'" --> E[Consult Priority Table];
    E --> F[Recommend Provider(s)];
    F --> G{User Selects Provider};
    G --> H[Load Setup Reference];
    H --> I[Guide Through Setup Steps];
    I --> J[Offer Quick Test Template];
    J --> K[User Verifies Setup];
    K --> L[Setup Complete];

    subgraph "SKILL.md Components"
        C
        E["Priority Table (SKILL.md:14-23)"]
        H["Provider Categories (SKILL.md:25-32)"]
        J["Quick Test Template (SKILL.md:44-58)"]
    end
```
Sources: [free-llm-apis/SKILL.md:1-3](), [free-llm-apis/SKILL.md:14-23](), [free-llm-apis/SKILL.md:25-32](), [free-llm-apis/SKILL.md:44-58]()

## Setup Reference Guides

Once a user selects a provider, the `free-llm-apis` skill directs them to specific reference guides for detailed setup instructions. These guides are crucial for obtaining API keys, understanding code examples, and configuring environment variables.

The skill explicitly links to two main reference files:
*   `references/provider-apis.md`: For setup instructions related to "Provider APIs" like Google Gemini, Cohere, and Mistral AI [free-llm-apis/SKILL.md:28-28]().
*   `references/inference-providers.md`: For setup instructions related to "Inference providers" such as GitHub Models, NVIDIA NIM, Groq, and Cloudflare Workers AI [free-llm-apis/SKILL.md:32-32]().

These reference guides contain provider-specific information, including how to sign up for keys, base URLs, and model names, which are essential for using the provided quick test template [free-llm-apis/SKILL.md:58-58]().

For detailed setup instructions for each provider, see [Setup Reference Guides](#5.2).

### Setup Reference Flow

```mermaid
graph TD
    A[User Selects Provider] --> B{Provider Type?};
    B -- "Provider API" --> C["references/provider-apis.md"];
    B -- "Inference Provider" --> D["references/inference-providers.md"];
    C --> E[API Key Signup Steps];
    D --> E;
    E --> F[Code Examples];
    F --> G[Environment Variable Configuration];
    G --> H[Quick Test Template (SKILL.md:44-58)];
    H --> I[Successful API Call];
```
Sources: [free-llm-apis/SKILL.md:28-28](), [free-llm-apis/SKILL.md:32-32](), [free-llm-apis/SKILL.md:44-58]()

---

