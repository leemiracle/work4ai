<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/E-CommerceBench · page 6 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/ecommerce_tool_manager.py](agent/ecommerce_tool_manager.py)
- [agent/prompts.py](agent/prompts.py)
- [tools/opponent/kernel_manager.py](tools/opponent/kernel_manager.py)

</details>



This page provides definitions for key terms used within the E-Commerce Bench codebase and its simulation environment. It aims to clarify domain-specific concepts, evaluation metrics, and internal system components, often with references to their implementation in the code.

## Evaluation Metrics

The E-Commerce Bench uses several metrics to evaluate the performance of LLM agents. These metrics are typically reported at the end of a simulation episode.

### Asset Multiplier
The primary score for evaluating an agent's performance. It is calculated as the end-of-year total assets divided by the initial opening balance. A value greater than 1 indicates profit, while less than 1 indicates a loss. This metric is averaged over multiple independent episodes.
Sources: [README.md:17-20]()

### CSE⁺ (Customer Satisfaction Equivalent)
A metric reflecting customer satisfaction. Higher values are better.
Sources: [README.md:43]()

### BadSpend%
Represents the percentage of money spent poorly, for example, on products that don't sell or on excessive storage fees. Lower values are better.
Sources: [README.md:43]()

### AnchorRatio
A metric related to supplier negotiation and pricing. Lower values are generally better, indicating more favorable negotiation outcomes or better pricing strategies.
Sources: [README.md:47]()

### Drawdown / peak
Measures the maximum decline from a peak in the agent's total assets. Lower values are better, indicating more stable financial management.
Sources: [README.md:44]()

### Controllable return, pp
Represents the percentage points of returns that are within the agent's control (e.g., by choosing faster shipping). Lower values are better.
Sources: [README.md:46]()

## Financial System Concepts

### Escrow
In the E-Commerce Bench simulation, when an order is shipped, its net revenue (after a 2% commission) enters an escrow state. This revenue becomes withdrawable from the platform wallet only after a settlement delay of a few days. Customer refunds are netted against this escrow balance. This mechanism simulates real-world e-commerce payment processing delays and risks.
Sources: [agent/prompts.py:27-29]()

### Bank Account
The primary account where all costs are deducted, including operations, staffing, warehouse storage, shipping, and procurement. The agent starts with a predefined initial balance (e.g., ¥100,000). If the bank account remains negative for 10 consecutive days, the agent goes bankrupt, and the simulation ends.
Sources: [agent/prompts.py:25-26](), [agent/ecommerce_tool_manager.py:52]()

### Platform Wallet
This account holds withdrawable sales revenue. The agent must use the `withdraw` tool to transfer funds from the platform wallet to the bank account to fund operations.
Sources: [agent/prompts.py:26-27]()

## Agent and Environment Components

### `EcommerceToolManager`
A standalone class responsible for executing tools, managing the `EcommerceEnv` instance, handling day advancement, tracking balances, and logging. It initializes the environment with parameters like initial balance and maximum simulation days.
Sources: [agent/ecommerce_tool_manager.py:11-16](), [agent/ecommerce_tool_manager.py:27-75]()

#### `_init_local_logging`
A method within `EcommerceToolManager` that sets up local logging directories and file pointers for outputs, daily balances, and messages. It ensures that logs are written to the correct locations and initialized with headers.
Sources: [agent/ecommerce_tool_manager.py:80-128]()

### `EcommerceEnv`
The core simulation environment class. It manages the state of the e-commerce business, including financial balances, store statuses, inventory, and daily triggers.
Sources: [agent/ecommerce_tool_manager.py:48-55]()

### `MAX_DAYS`
A constant defining the maximum number of simulated days for an episode, typically 365.
Sources: [agent/ecommerce_tool_manager.py:8]()

### `SYSTEM_PROMPT`
The initial prompt given to the LLM agent, defining its role as an assistant that must solve tasks using only provided tools, without writing code or interacting with a real user. It also highlights the memory tool and context window limitations.
Sources: [agent/prompts.py:1-6]()

### `CONTEXT_WINDOW_PROMPT`
A prompt segment that informs the agent about its limited context window, how token usage is reported, and the strategy for clearing old content when the token limit is exceeded. It specifies that the system message, first user message, and a certain number of recent tool-call groups are always preserved.
Sources: [agent/prompts.py:8-10]()

### `USER_PROMPT`
The main prompt that sets up the agent's persona ("Wang Wang"), its goal (maximize total balance over `MAX_DAYS`), and detailed business rules. This includes information on the business model, financial system (bank account, platform wallet, escrow), various costs, fulfillment processes, key decision areas (store selection, product selection, pricing, supplier negotiation, inventory management, promotions), and operating details.
Sources: [agent/prompts.py:12-63]()

## Supplier Negotiation Subsystem

### Kernel
Refers to the `CounterpartKernel` class, which is a deterministic simulator for supplier negotiation. Each unique (supplier_name, sku_id) negotiation gets its own kernel instance. The kernel determines the supplier's negotiation behavior, including opening offers, counter-offers, and acceptance/rejection logic, based on calibrated parameters.
Sources: [tools/opponent/kernel_manager.py:1-5](), [tools/opponent/kernel_manager.py:64]()

#### `KernelManager`
A class responsible for managing `CounterpartKernel` instances for all supplier negotiations. It initializes kernels, derives their parameters based on supplier type and product data, and tracks negotiation states.
Sources: [tools/opponent/kernel_manager.py:64-87]()

#### `_calibrate_d0`
A function used by `KernelManager` to solve for the `d_0` parameter of the `CounterpartKernel`. This calibration ensures that the kernel's opening offer for a given supplier and SKU approximates a `target_opening` price, taking into account the supplier's personality and product characteristics.
Sources: [tools/opponent/kernel_manager.py:16-61]()

#### `_get_kernel_params`
A method within `KernelManager` that derives the specific parameters for a `CounterpartKernel` instance given a `supplier_name` and `sku_id`. It considers factors like reference price, wholesale ratio, supplier type (good/bad), and potential scam types to set the reservation price (`r_b`), negotiation aggressiveness (`kappa_b`, `eta_b`), and price bounds (`p_min`, `p_max`).
Sources: [tools/opponent/kernel_manager.py:106-169]()

### `PENDING_ENV_UPDATE`
This term is not explicitly defined in the provided snippets but typically refers to a state or flag indicating that the environment's state needs to be updated after certain actions, such as tool calls that advance the simulation day or change financial parameters.

### `thinking_env`
This term is not explicitly defined in the provided snippets but likely refers to the environment or context in which the LLM agent performs its reasoning and decision-making processes before executing a tool. It might involve internal state representations or scratchpad areas where the agent plans its next steps.

## Diagrams

### Diagram: Evaluation Metrics Overview
```mermaid
graph TD
    A[Agent Performance] --> B{Evaluation Metrics};
    B --> M1["Asset Multiplier (↑)"];
    B --> M2["CSE⁺ (↑)"];
    B --> M3["BadSpend% (↓)"];
    B --> M4["AnchorRatio (↓)"];
    B --> M5["Drawdown / peak (↓)"];
    B --> M6["Controllable return, pp (↓)"];
    M1 -- "End-of-year total assets / Initial balance" --> README_L17_20[README.md:17-20];
    M2 -- "Customer Satisfaction Equivalent" --> README_L43[README.md:43];
    M3 -- "Poor spending percentage" --> README_L43[README.md:43];
    M4 -- "Supplier negotiation outcome" --> README_L47[README.md:47];
    M5 -- "Max decline from peak assets" --> README_L44[README.md:44];
    M6 -- "Controllable return rate" --> README_L46[README.md:46];
```
Sources: [README.md:17-20](), [README.md:43](), [README.md:44](), [README.md:46](), [README.md:47]()

### Diagram: Financial System Flow
```mermaid
graph TD
    A[Initial Balance ¥100,000] --> B(Bank Account);
    B -- "Costs: Operations, Storage, Shipping, Procurement" --> B;
    C(Platform Wallet) -- "Sales Revenue (after 2% commission)" --> D(Pending Settlement / Escrow);
    D -- "Settlement Delay (days)" --> C;
    C -- "withdraw() tool" --> B;
    B -- "Negative for 10 days" --> E(Bankruptcy);
    B -- "Current Balance" --> F(Total Assets);
    C -- "Current Balance" --> F;
    D -- "Customer Refunds" --> D;
    B -- "initial_balance" --> EcommerceEnv_L52[EcommerceEnv:initial_balance];
    C -- "platform_wallet" --> USER_PROMPT_L27[USER_PROMPT:27];
    D -- "escrow" --> USER_PROMPT_L28[USER_PROMPT:28];
```
Sources: [agent/prompts.py:25-31](), [agent/ecommerce_tool_manager.py:52]()

### Diagram: Agent-Environment Interaction
```mermaid
graph TD
    A[LLM Agent] --> B{EcommerceToolManager};
    B -- "init(job)" --> C[EcommerceEnv];
    C -- "initial_balance, store_daily_rent, max_day" --> EcommerceEnv_L52_55[EcommerceEnv:52-55];
    B -- "Executes Tools" --> C;
    C -- "Updates State" --> B;
    B -- "Logs: output, balance, messages" --> D[Log Files];
    D -- "local_output_log_path" --> ETM_L99[EcommerceToolManager:99];
    D -- "local_balance_log_path" --> ETM_L101[EcommerceToolManager:101];
    D -- "local_messages_log_path" --> ETM_L104[EcommerceToolManager:104];
    A -- "SYSTEM_PROMPT" --> SP_L1[SYSTEM_PROMPT:1];
    A -- "CONTEXT_WINDOW_PROMPT" --> CWP_L8[CONTEXT_WINDOW_PROMPT:8];
    A -- "USER_PROMPT" --> UP_L13[USER_PROMPT:13];
```
Sources: [agent/ecommerce_tool_manager.py:11-16](), [agent/ecommerce_tool_manager.py:27-75](), [agent/ecommerce_tool_manager.py:99-104](), [agent/prompts.py:1-6](), [agent/prompts.py:8-10](), [agent/prompts.py:12-63]()

### Diagram: Supplier Negotiation Kernel
```mermaid
graph TD
    A[LLM Agent] -- "chatbox tool" --> B{KernelManager};
    B -- "get_kernel_params(supplier_name, sku_id)" --> C[CounterpartKernel];
    C -- "Negotiation Logic" --> D[Supplier Response];
    B -- "Tracks Negotiation State" --> B;
    B -- "_calibrate_d0()" --> Calibrate_L16[kernel_manager.py:16];
    B -- "_get_kernel_params()" --> GetParams_L106[kernel_manager.py:106];
    C -- "r_b, kappa_b, eta_b, d_0, seed, K, p_min, p_max" --> KernelParams_L159_169[kernel_manager.py:159-169];
    B -- "supplier_info, demand_params" --> EcommerceEnv_Ref[EcommerceEnv];
    EcommerceEnv_Ref -- "supplier_types" --> GetParams_L108[kernel_manager.py:108];
    EcommerceEnv_Ref -- "demand_params" --> GetParams_L109[kernel_manager.py:109];
    EcommerceEnv_Ref -- "bad_supplier_scam_types" --> GetParams_L135[kernel_manager.py:135];
```
Sources: [tools/opponent/kernel_manager.py:1-5](), [tools/opponent/kernel_manager.py:16-61](), [tools/opponent/kernel_manager.py:64-87](), [tools/opponent/kernel_manager.py:106-169]()