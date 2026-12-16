<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 16 Managed Variables and Prompt Management · fetched 2026-11-25 -->

# Managed Variables and Prompt Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/audit-logs-api.md](docs/audit-logs-api.md)
- [docs/how-to-guides/client-side-feature-flags.md](docs/how-to-guides/client-side-feature-flags.md)
- [docs/reference/advanced/images/variable-detail-history.png](docs/reference/advanced/images/variable-detail-history.png)
- [docs/reference/advanced/images/variable-detail-routing.png](docs/reference/advanced/images/variable-detail-routing.png)
- [docs/reference/advanced/images/variable-detail-values.png](docs/reference/advanced/images/variable-detail-values.png)
- [docs/reference/advanced/managed-variables/ab-testing.md](docs/reference/advanced/managed-variables/ab-testing.md)
- [docs/reference/advanced/managed-variables/configuration-reference.md](docs/reference/advanced/managed-variables/configuration-reference.md)
- [docs/reference/advanced/managed-variables/external.md](docs/reference/advanced/managed-variables/external.md)
- [docs/reference/advanced/managed-variables/index.md](docs/reference/advanced/managed-variables/index.md)
- [docs/reference/advanced/managed-variables/remote.md](docs/reference/advanced/managed-variables/remote.md)
- [docs/reference/advanced/managed-variables/targeting.md](docs/reference/advanced/managed-variables/targeting.md)
- [docs/reference/advanced/managed-variables/templates-and-composition.md](docs/reference/advanced/managed-variables/templates-and-composition.md)
- [docs/reference/advanced/managed-variables/ui.md](docs/reference/advanced/managed-variables/ui.md)
- [logfire-api/logfire_api/variables/abstract.pyi](logfire-api/logfire_api/variables/abstract.pyi)
- [tests/test_push_variables.py](tests/test_push_variables.py)
- [tests/test_variables.py](tests/test_variables.py)

</details>



This page provides a high-level overview of Logfire's managed variables subsystem, which includes feature flags and prompt management. This system allows you to define and control runtime configuration from the Logfire UI without redeploying your application. It's particularly powerful for AI applications, enabling rapid iteration on prompts and model configurations, as well as A/B testing and gradual rollouts.

The managed variables system is built around the concept of externalizing configuration, allowing for dynamic changes to application behavior. Every variable resolution is observable within your traces, providing crucial insights into how configuration changes impact application performance and user experience.

This page serves as a parent page, introducing the core concepts and linking to child pages for detailed technical documentation.

## Core Concepts of Managed Variables

Managed variables allow you to define configuration in your code with sensible defaults, then manage their values remotely via the Logfire UI. This enables dynamic updates to application behavior without requiring code deployments. They support various data types, from primitives to complex Pydantic models, and integrate deeply with Logfire's observability features.

Key features include:
*   **Any Type Support**: Variables can be simple types (strings, booleans, integers) or structured types like Pydantic models [docs/reference/advanced/managed-variables/index.md:13-13]().
*   **Observability Integration**: Every variable resolution generates a span, and the system automatically sets baggage to tag downstream operations with the resolved label and version [logfire-api/logfire_api/variables/abstract.pyi:30-45]().
*   **Versions and Labels**: Variables have immutable versions and mutable labels that point to specific versions, enabling controlled rollouts and rollbacks [docs/reference/advanced/managed-variables/index.md:20-25]().
*   **Rollouts and Targeting**: Define how traffic is distributed across different labeled versions and target specific user segments based on attributes [docs/reference/advanced/managed-variables/index.md:26-26]().
*   **Templates and Composition**: Use Handlebars templates for dynamic values and compose variables from reusable fragments [docs/reference/advanced/managed-variables/index.md:27-27]().

### Versions and Labels

Managed variables utilize a "versions + labels" model, similar to version control systems. **Versions** are immutable snapshots of a variable's value, numbered sequentially. Once created, a version's value cannot change. **Labels** are mutable pointers that reference a specific version. Moving a label to a different version instantly changes the value served to traffic assigned to that label [docs/reference/advanced/managed-variables/index.md:20-25](). This allows for flexible deployment strategies like canary releases and A/B testing.

For example, you might have a `production` label pointing to a stable version and a `canary` label pointing to a new experimental version. You can then gradually shift traffic from `production` to `canary` by adjusting rollout percentages [docs/reference/advanced/managed-variables/index.md:35-40]().

### Structured Configuration

While simple primitive types are supported, managed variables excel with structured types, often Pydantic models. Grouping related configuration into a single structured variable ensures that all interdependent settings change atomically. This prevents mismatched configurations and simplifies A/B testing by allowing you to compare complete configuration packages rather than individual parameters [docs/reference/advanced/managed-variables/index.md:84-88]().

```python
from pydantic import BaseModel

import logfire

logfire.configure()


class AgentConfig(BaseModel):
    """Configuration for an AI agent."""

    instructions: str
    model: str
    temperature: float
    max_tokens: int


# Create a managed variable with this structured type
agent_config = logfire.var(
    name='agent_config',
    type=AgentConfig,
    default=AgentConfig(
        instructions='You are a helpful assistant.',
        model='openai:gpt-4o-mini',
        temperature=0.7,
        max_tokens=500,
    ),
)
```
Sources: [docs/reference/advanced/managed-variables/index.md:53-80]()

### Diagram: Managed Variable Resolution Flow

```mermaid
graph TD
    A[Application Code] --> B{logfire.var().get()};
    B --> C{Is Remote Provider Enabled?};

    C -- Yes --> D[Remote Variable Provider];
    D -- Fetch Config --> E[Logfire API];
    E -- Config Updates (Poll/SSE) --> D;
    D -- Serialized Value --> F{Resolve Label & Version};

    C -- No / Fallback --> G[Local Variable Provider];
    G -- Uses --> H[Code Default / Local Config];
    H --> F;

    F --> I{Composition?};
    I -- Yes --> J[Expand @{ref}@];
    J --> K{Template?};

    I -- No --> K;
    K -- Yes --> L[Render Handlebars {{placeholder}}];
    L --> M[Deserialize to Python Type];

    K -- No --> M;
    M --> N[ResolvedVariable Object];
    N -- Sets Baggage --> O[Downstream Spans/Logs];
    N --> P[Application Logic];
```
Sources: [logfire-api/logfire_api/variables/abstract.pyi:30-45](), [docs/reference/advanced/managed-variables/index.md:20-27](), [docs/reference/advanced/managed-variables/remote.md:28-34](), [docs/reference/advanced/managed-variables/templates-and-composition.md:49-55]()

## Variables SDK Architecture

The `logfire.variables` SDK provides the core components for defining, resolving, and managing variables. It features abstract provider interfaces, allowing for both local and remote variable management. The system supports composition, Handlebars templating, and template validation, ensuring robust and flexible variable definitions. Variables can be pushed from code to the Logfire platform, enabling automatic JSON schema generation and validation.

For a deep dive into the SDK's design, including abstract provider interfaces, local vs. remote providers, configuration, composition, and templating, see [Variables SDK Architecture](#16.1).

## Feature Flags, Targeting, and A/B Testing

Managed variables are ideal for implementing feature flags, enabling you to toggle features on or off without code changes. They also support sophisticated targeting rules, allowing you to deliver specific variable values to different user segments based on attributes like `plan`, `region`, or `is_beta_user` [docs/reference/advanced/managed-variables/targeting.md:97-102](). This capability is crucial for A/B testing, where different user groups receive different configurations (e.g., `control` vs. `treatment`) to compare their impact on metrics [docs/reference/advanced/managed-variables/ab-testing.md:63-64]().

Logfire also supports client-side feature flags via OFREP (OpenFeature Remote Evaluation Protocol) endpoints, allowing non-Python applications to consume external variables securely [docs/how-to-guides/client-side-feature-flags.md:1-3]().

### Diagram: Feature Flag Evaluation with OFREP

```mermaid
graph TD
    A[Client-Side Application] --> B{OpenFeature SDK};
    B -- "API Key (project:read_external_variables)" --> C[OFREPWebProvider];
    C -- "POST /v1/ofrep/v1/evaluate/flags" --> D[Logfire API Gateway];
    D -- "Evaluate Variable" --> E[Logfire Variable Service];
    E -- "Resolved Value, Variant, Reason" --> D;
    D --> C;
    C --> B;
    B --> F[Application Logic (e.g., showNewFeature)];

    subgraph "Evaluation Context"
        G[targetingKey]
        H[plan]
        I[region]
    end

    B -- "Set Context" --> G;
    B -- "Set Context" --> H;
    B -- "Set Context" --> I;
    G --> E;
    H --> E;
    I --> E;
```
Sources: [docs/how-to-guides/client-side-feature-flags.md:39-55](), [docs/how-to-guides/client-side-feature-flags.md:66-75](), [docs/reference/advanced/managed-variables/external.md:87-100]()

For detailed information on client-side feature flags, targeting rules, A/B testing, external variables, and the variables UI, see [Feature Flags, Targeting and A/B Testing](#16.2).

## Prompt Management

Managed variables are particularly powerful for AI applications, offering a robust system for prompt management. You can define prompt templates with Handlebars syntax, allowing for dynamic insertion of runtime inputs [docs/reference/advanced/managed-variables/templates-and-composition.md:18-38](). This enables rapid iteration on prompts, A/B testing different prompt versions, and gradual rollouts to production. The system also supports prompt composition, where prompts can reference and include other variables, fostering reusability and modularity [docs/reference/advanced/managed-variables/templates-and-composition.md:150-173]().

The Logfire UI provides tools for managing prompt versions, labels, and rollouts, allowing you to promote successful prompts and roll back problematic ones with ease.

For comprehensive documentation on prompt templates, composition, application, plan requirements, promotion/rollouts, and the prompt playground, see [Prompt Management](#16.3).

---

