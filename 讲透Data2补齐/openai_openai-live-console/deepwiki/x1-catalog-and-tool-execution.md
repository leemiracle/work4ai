<!-- source: DeepWiki mcp.deepwiki.com · repo openai/openai-live-console · extra page Catalog and Tool Execution · fetched 2026-11-22 -->

# Catalog and Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/catalog.ts](server/catalog.ts)

</details>



## Purpose and Scope
This section documents `server/catalog.ts`, which implements an isolated, fictional product catalog and the execution engine for strict function tools (`search_catalog` and `get_product`). It enforces rigid argument validation, payload size constraints, and a read-only permission model that prevents any external transactions or mutations.

Sources: [server/catalog.ts:1-108]()

---

## Fictional Product Catalog Data Model
The catalog contains static, hardcoded sample data representing lightweight travel gear (`products`). There are no database dependencies, customer records, or ordering systems attached to this module.

```typescript
export const products = [
  {
    id: 'sample-backpack-a',
    name: 'Sample Backpack A',
    price: 65,
    liters: 18,
    useCases: ['commute', 'hike'],
    details: 'A light daypack with a water-resistant shell and a 13-inch laptop sleeve.',
  },
  // ...
] as const;
```

Each product entry tracks identifiers, pricing in USD, capacity in liters, supported use cases, and descriptions.

Sources: [server/catalog.ts:5-30]()

---

## Strict Tool Definitions
The OpenAI assistant interacts with the catalog via strictly validated function declarations (`toolDefinitions`). Both tools mandate `strict: true` and set `additionalProperties: false` to ensure the model conforms precisely to the defined schemas.

| Tool Name | Description | Parameters |
| :--- | :--- | :--- |
| `search_catalog` | Search the fictional backpack catalog by use case and max price. | `use_case` (enum: `commute`, `weekend`, `hike`), `max_price` (`number`, min: `0`, max: `1000`) [server/catalog.ts:39-47]() |
| `get_product` | Read specifications for one fictional product using its exact ID. | `id` (enum matching all `products[].id`) [server/catalog.ts:55-60]() |

Sources: [server/catalog.ts:32-62]()

---

## Payload Size Limits and Argument Parsing
Before evaluating tool arguments, the server enforces strict safety checks:
1. **Payload Size Limit:** Incoming raw JSON strings must not exceed `2048` bytes (`Buffer.byteLength(raw) > 2048`), throwing a sample limit error if breached [server/catalog.ts:74]().
2. **Object Structure Validation:** The helper function `object(value: unknown)` ensures that parsed JSON evaluates to a non-null, non-array JavaScript object [server/catalog.ts:64-68]().

Sources: [server/catalog.ts:64-75]()

---

## Tool Execution Engine (`executeTool`)
The `executeTool` function processes tool execution requests sent by the model. It routes execution based on the tool `name`, validating arguments and returning structured responses tagged with a `fictional_sample_catalog` source and `USD` currency.

```
Diagram: Natural Language Space to Code Entity Space for Tool Execution
```
```mermaid
graph TD
    A["User Natural Language Query"] --> B["OpenAI Model Intent"]
    B --> C["FunctionTool: search_catalog / get_product"]
    C --> D["server/protocol.ts Wire Event"]
    D --> E["server/catalog.ts:executeTool()"]
    E --> F{"Check Payload Size <= 2048B"}
    F -- "Exceeded" --> G["Throw Tool Arguments Exceed Limit Error"]
    F -- "Valid" --> H["object() JSON Parse & Check"]
    H --> I{"Tool Name Match"}
    I -- "search_catalog" --> J["Validate use_case & max_price Types/Ranges"]
    I -- "get_product" --> K["Validate id against products array"]
    J --> L["Filter products[] Array"]
    K --> M["Find product by id"]
    L --> N["Return JSON Result Object"]
    M --> N
```
Sources: [server/catalog.ts:70-108]()

---

## Validation and Error Handling Architecture

```
Diagram: Validation Flow and Error Handling
```
```mermaid
graph TD
    subcode["server/catalog.ts"]
        direction TB
        Input["raw: string"] --> CheckSize["Buffer.byteLength(raw) > 2048?"]
        CheckSize -- Yes --> ErrSize["Throw: 'Tool arguments exceed the sample limit.'"]
        CheckSize -- No --> Parse["JSON.parse(raw)"]
        Parse --> ValidateObj["object(value)"]
        ValidateObj --> Route{"name"}
        Route -- "search_catalog" --> CheckKeys["Sort & check keys: 'max_price,use_case'"]
        CheckKeys --> CheckTypes["Validate number range & enum match"]
        CheckTypes -- Fail --> ErrArgs["Throw validation error"]
        Route -- "get_product" --> CheckId["Check keys === 'id' & string type"]
        CheckId --> FindProd["products.find()"]
        FindProd -- NotFound --> ErrId["Throw: 'Unknown catalog ID.'"]
        Route -- Default --> ErrTool["Throw: 'This sample does not authorize that tool.'"]
    end
```
Sources: [server/catalog.ts:70-108]()

---

