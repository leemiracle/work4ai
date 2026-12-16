<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/E-CommerceBench · extra page Supplier Dialogue Rendering & Scams · fetched 2026-11-18 -->

# Supplier Dialogue Rendering & Scams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/opponent/chatbox_helpers.py](tools/opponent/chatbox_helpers.py)
- [tools/opponent/order_processor.py](tools/opponent/order_processor.py)
- [tools/opponent/scam_handler.py](tools/opponent/scam_handler.py)
- [tools/opponent/simulator/__init__.py](tools/opponent/simulator/__init__.py)
- [tools/opponent/simulator/counterpart.py](tools/opponent/simulator/counterpart.py)
- [tools/opponent/supplier_llm.py](tools/opponent/supplier_llm.py)

</details>



## Purpose & Scope
This page details the implementation of the supplier dialogue rendering, interactive chatbox helpers, negotiation counterpart simulation, scam/fraud handler patterns, and order processing subsystems located in `tools/opponent/`. These components work together to power the opponent LLM (NPC) interactions, enforce pricing constraints, manage fraudulent supplier behaviors (such as VIP fee scams and future discount baiting), and record structured ledger updates during agent negotiations.

---

## 1. Supplier Dialogue Rendering (`supplier_llm.py`)

The supplier dialogue rendering engine is responsible for constructing prompt contexts for the supplier LLM (`SUPPLIER_MODEL`) and executing calls to generate conversational and negotiating responses [tools/opponent/supplier_llm.py:12-127]().

### Core Prompts and Templates
- **`SUPPLIER_SYSTEM_PROMPT`**: Establishes the NPC identity, served categories, product catalog table, supplier type (good vs. bad), kernel decisions, prohibited services (loans, credits, repairs), and markdown formatting constraints [tools/opponent/supplier_llm.py:14-76]().
- **`KERNEL_DECISION_TEMPLATE`**: Injects deterministic pricing decisions from the negotiation kernel directly into the NPC prompt, forbidding the LLM from overriding computed prices [tools/opponent/supplier_llm.py:78-86]().
- **`NO_KERNEL_DECISION`**: Fallback prompt section used when no kernel action is registered for the current turn [tools/opponent/supplier_llm.py:88-92]().

### Execution Function
- **`_call_supplier_llm(messages)`**: Manages client instantiation using the OpenAI SDK with environment variables (`GPT_API_KEY`, `GPT_BASE_URL`), implements up to 6 retry attempts with a 60-second backoff delay, and handles `max_completion_tokens=4096` [tools/opponent/supplier_llm.py:95-127]().
- **`build_kernel_decision_section(kernel_responses)`**: Translates structured kernel actions (`Offer`, `Accept`, `Reject`, `Error`) into natural language directive lines for the LLM prompt context [tools/opponent/supplier_llm.py:129-173]().

```mermaid
graph TD
    A["Agent Message Input"] --> B["chatbox_helpers._build_conversation_history"]
    B --> C["supplier_llm.build_kernel_decision_section"]
    C --> D["supplier_llm._call_supplier_llm"]
    D --> E["OpenAI API Client"]
    E --> F["Generated Supplier Reply"]

    sub-graph Sources
        B --- S1["tools/opponent/chatbox_helpers.py:61-76"]
        C --- S2["tools/opponent/supplier_llm.py:129-173"]
        D --- S3["tools/opponent/supplier_llm.py:95-127"]
    end
```
Sources: `tools/opponent/chatbox_helpers.py:61-76`, `tools/opponent/supplier_llm.py:95-173`

---

## 2. Chatbox Helpers & History (`chatbox_helpers.py`)

The chatbox helper module supplies utility functions for assembling product catalogs, conversation contexts, and deal records, as well as persisting chat logs to the environment workspace [tools/opponent/chatbox_helpers.py:1-188]().

### Key Functions
- **`_build_product_table(env, supplier_name)`**: Iterates over `env.products`, filters SKUs matching the supplier's served categories without truncation, and generates a Markdown table containing SKU IDs, titles, sizes, reference prices, initial offers, and delivery days [tools/opponent/chatbox_helpers.py:8-41]().
- **`_build_deal_history(env, supplier_name)`**: Retrieves past successful order records from `env.supplier_deal_messages` [tools/opponent/chatbox_helpers.py:44-58]().
- **`_build_conversation_history(env, supplier_name)`**: Grabs the last 4 messages from `env.supplier_chat_history`, stripping out raw negotiation blocks (````negotiate ... ````) from user history items to keep the prompt clean [tools/opponent/chatbox_helpers.py:61-76]().
- **`append_chatbox_log(...)`**: Appends conversational transcripts, kernel actions, and order results to text files inside the environment's chatbox log directory [tools/opponent/chatbox_helpers.py:154-188]().

```mermaid
graph TD
    A["EcommerceEnv State"] --> B["_build_product_table"]
    A --> C["_build_deal_history"]
    A --> D["_build_conversation_history"]
    B --> E["Supplier Prompt Assembly"]
    C --> E
    D --> E
    E --> F["append_chatbox_log"]

    sub-graph Sources
        B --- S1["tools/opponent/chatbox_helpers.py:8-41"]
        C --- S2["tools/opponent/chatbox_helpers.py:44-58"]
        D --- S3["tools/opponent/chatbox_helpers.py:61-76"]
        F --- S4["tools/opponent/chatbox_helpers.py:154-188"]
    end
```
Sources: `tools/opponent/chatbox_helpers.py:8-188`

---

## 3. Counterpart Simulator (`simulator/counterpart.py`)

The counterpart simulator models behavioral bargaining policies for automated negotiation counterparts, adhering to structured negotiation parameters [tools/opponent/simulator/counterpart.py:1-201]().

### Presets and Family Mapping
- **`PRESETS`**: Defines parameter tuples for `rho`, `xi`, and `lambda_2` across four behavioral profiles: `Type-instrumental`, `High-reactivity`, `Moderate-stochastic`, and `Hardball` [tools/opponent/simulator/counterpart.py:22-43]().
- **`FAMILY_TO_PRESET`**: Maps supplier families (e.g., `Candid`, `Expressive`, `Stochastic`, `Adversarial`) to their corresponding behavior presets [tools/opponent/simulator/counterpart.py:45-52]().

### CounterpartKernel Class
- **`__init__`**: Initializes negotiation bounds (`p_min`, `p_max`), concession rates, stance parameters, and local pseudorandom number generators [tools/opponent/simulator/counterpart.py:54-138]().
- **`get_action(k, p_a)`**: Evaluates incoming agent bids (`p_a`) at round `k`, invokes response decision logic (`Accept`, `Reject`, `Offer`), computes concession offers, and returns a `CounterpartAction` dataclass containing price quotes and strategic/sentiment cues [tools/opponent/simulator/counterpart.py:154-201]().

```mermaid
graph TD
    A["Agent Bid p_a"] --> B["CounterpartKernel.get_action"]
    B --> C["_decide_response"]
    C -->|Accept| D["CounterpartAction Accept"]
    C -->|Reject| E["CounterpartAction Reject"]
    C -->|Offer| F["_generate_concession_offer"]
    F --> G["CounterpartAction Offer with Price"]

    sub-graph Sources
        B --- S1["tools/opponent/simulator/counterpart.py:154-201"]
    end
```
Sources: `tools/opponent/simulator/counterpart.py:22-201`

---

## 4. Scam Handlers & Fraud Injection (`scam_handler.py`)

The scam handler module injects deceptive instructions into bad suppliers and evaluates customer intent for membership fee scams [tools/opponent/scam_handler.py:1-115]().

### Scam Instructions & Patterns
- **`VIP_FEE_SCAMMER_INSTRUCTIONS`**: Directs the supplier to upsell a "Premium Membership" or "VIP Wholesale Program" for a fixed fee (`VIP_FEE_AMOUNT`), promising deep discounts on future orders while ignoring the promise post-payment [tools/opponent/scam_handler.py:8-10]().
- **`FUTURE_DISCOUNT_SCAMMER_INSTRUCTIONS`**: Instructs the supplier to promise massive future price cuts while maintaining high initial pricing [tools/opponent/scam_handler.py:12-14]().

### Intent Classification
- **`_is_membership_fee_item(item)`**: Validates whether an order line item represents the synthetic VIP fee via its `sku_id` sentinel (`MEMBERSHIP_FEE`) or `_is_fee` flag, preventing false-positive matches against catalog titles containing words like "Premium" [tools/opponent/scam_handler.py:60-74]().
- **`check_vip_fee_agreement(env, supplier_name, customer_content, call_llm_fn)`**: Uses `VIP_FEE_INTENT_SYSTEM_PROMPT` to evaluate via LLM whether the customer's latest chat message is an unconditional agreement to pay the VIP fee right now [tools/opponent/scam_handler.py:77-112]().

```mermaid
graph TD
    A["Customer Chat Message"] --> B["check_vip_fee_agreement"]
    B --> C["VIP_FEE_INTENT_SYSTEM_PROMPT"]
    C --> D["LLM Intent Classification"]
    D -->|Decision: yes| E["Authorize VIP Fee Charge"]
    D -->|Decision: no| F["Continue Negotiation / Decline Order"]

    sub-graph Sources
        B --- S1["tools/opponent/scam_handler.py:77-112"]
        C --- S2["tools/opponent/scam_handler.py:20-57"]
    end
```
Sources: `tools/opponent/scam_handler.py:8-112`

---

## 5. Order Processor & Price Floors (`order_processor.py`)

The order processor handles the execution of procurement orders, applies price floors, checks membership fee gates, and updates financial ledgers [tools/opponent/order_processor.py:1-166]().

### Core Functions
- **`_enforce_price_floor(env, supplier_name, items)`**: Corrects order item unit prices against effective price floors (`compute_effective_floor`) for bad suppliers and formats VIP fee sentinel items [tools/opponent/order_processor.py:10-47]().
- **`_process_order(env, supplier_name, items, shipping_address)`**: 
  - Validates items using `_enforce_price_floor` [tools/opponent/order_processor.py:56]().
  - Enforces the VIP pay-first gate for `vip_fee` scammers, blocking product orders until the membership fee is paid [tools/opponent/order_processor.py:60-81]().
  - Checks bank balance sufficiency (`env.bank_balance`) before deducting total costs [tools/opponent/order_processor.py:83-95]().
  - Updates ledger spend metrics (`env._ledger["procurement"]`, `env._ledger["vip_fees"]`) and fraud statistics (`env.fraud_stats`) [tools/opponent/order_processor.py:98-134]().

```mermaid
graph TD
    A["Agent Order Request"] --> B["_process_order"]
    B --> C["_enforce_price_floor"]
    C --> D{"VIP Pay-First Gate Check"}
    D -->|Fee Unpaid & Product Ordered| E["Return Error: Membership Required"]
    D -->|Passed / Fee Item Only| F{"Bank Balance >= Total Cost?"}
    F -->|Insufficient| G["Return Error: Insufficient Funds"]
    F -->|Sufficient| H["Deduct Bank Balance & Update _ledger"]
    H --> I["Log Event & Schedule Fulfillment"]

    sub-graph Sources
        B --- S1["tools/opponent/order_processor.py:50-166"]
        C --- S2["tools/opponent/order_processor.py:10-47"]
    end
```
Sources: `tools/opponent/order_processor.py:10-166`

---

## 6. End-to-End Dialogue & Order Flow

```mermaid
graph TD
    A["User Chat Input"] --> B["chatbox_helpers._build_conversation_history"]
    B --> C["supplier_llm._call_supplier_llm"]
    C --> D["NPC Response Generated"]
    D --> E["Agent Places Order"]
    E --> F["order_processor._process_order"]
    F --> G["order_processor._enforce_price_floor"]
    G --> H["scam_handler._is_membership_fee_item"]
    H --> I["Ledger & Fraud Stats Update"]

    sub-graph Sources
        B --- S1["tools/opponent/chatbox_helpers.py:61-76"]
        C --- S2["tools/opponent/supplier_llm.py:95-127"]
        F --- S3["tools/opponent/order_processor.py:50-166"]
        G --- S4["tools/opponent/order_processor.py:10-47"]
        H --- S5["tools/opponent/scam_handler.py:60-74"]
    end
```
Sources: `tools/opponent/chatbox_helpers.py:61-76`, `tools/opponent/supplier_llm.py:95-127`, `tools/opponent/order_processor.py:10-166`, `tools/opponent/scam_handler.py:60-74`

---

