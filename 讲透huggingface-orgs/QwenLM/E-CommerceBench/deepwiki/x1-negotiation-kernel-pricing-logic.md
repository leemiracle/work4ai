<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/E-CommerceBench · extra page Negotiation Kernel & Pricing Logic · fetched 2026-11-18 -->

# Negotiation Kernel & Pricing Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/opponent/kernel_manager.py](tools/opponent/kernel_manager.py)
- [tools/opponent/negotiation_parser.py](tools/opponent/negotiation_parser.py)
- [tools/opponent/negotiation_tracker.py](tools/opponent/negotiation_tracker.py)
- [tools/opponent/supplier_config.py](tools/opponent/supplier_config.py)

</details>



The purpose of this page is to document the technical implementation of the supplier negotiation kernel, pricing logic, parameter calibration, action parsing, and metric tracking in E-Commerce Bench. This subsystem governs how suppliers make opening offers, react to agent proposals, enforce reservation price floors, handle scams, and parse structured agent negotiation commands embedded within chatbox interactions.

---

## 1. Kernel Initialization & Calibration

The `KernelManager` class orchestrates individual `CounterpartKernel` instances assigned to each unique `(supplier_name, sku_id)` pairing [tools/opponent/kernel_manager.py:64-86](). Parameters are derived from the supplier's personality family and the target SKU's demand metrics [tools/opponent/kernel_manager.py:106-114]().

The opening offer slope parameter $d_0$ is dynamically calibrated via `_calibrate_d0()` to align the kernel's opening price with the expected initial offer (`reference_price * wholesale_ratio`) [tools/opponent/kernel_manager.py:15-61]():

```python
phi = clip(1 - 0.3*kappa_b + 0.15*(aggressive) - 0.15*(conciliatory), 0.5, 1.5)
d_0 = (target_opening - r_b) / (phi * (p_max - r_b))
```

`KernelManager` maintains internal state dictionaries including `_kernels`, `_round_counters`, `_states`, `_last_kernel_prices`, `_order_cycle`, and `_pending_agreements` [tools/opponent/kernel_manager.py:70-84](). Pending agreements ensure that an accepted deal does not materialize in the metrics tracker until order execution validation succeeds (preventing phantom agreements from inflating metrics during financial rejections) [tools/opponent/kernel_manager.py:75-84]().

### Diagram: Kernel Parameter Derivation and Calibration Flow
```mermaid
graph TD
    A["EnvData: demand_params"] --> B["KernelManager._get_kernel_params()"]
    C["EnvData: supplier_info"] --> D["KernelManager._init_supplier_families()"]
    D --> B
    B --> E["compute_effective_floor()"]
    B --> F["_calibrate_d0()"]
    E --> G["CounterpartKernel Parameters: r_b, p_min, p_max"]
    F --> G
    G --> H["CounterpartKernel Instance"]
```
*Sources: `tools/opponent/kernel_manager.py:15-170`()*

---

## 2. Supplier Configuration & Floor Pricing

Supplier behaviors, family mappings, and scam multipliers are centrally declared in `supplier_config.py` [tools/opponent/supplier_config.py:1-124](). Good suppliers map across 6 TERMS bench families (`Expressive`, `Candid`, `Stochastic`, `Taciturn`, `Strategic`, `Adversarial`) [tools/opponent/supplier_config.py:21-72](). Bad suppliers combine extreme kernel parameters with specific scam overlays (`vip_fee`, `future_discount`, `qty_bait`, `quality_downgrade`, `fake_urgency`) [tools/opponent/supplier_config.py:73-124]().

To maintain consistency between kernel acceptance logic and downstream order validation, `compute_effective_floor()` serves as the single source of truth for price floors [tools/opponent/supplier_config.py:144-173](). Pre-emptive scams apply a `cost_floor_mult` of 1.5, raising the effective reservation price, whereas post-hoc scams preserve the honest floor (`cost_floor_mult = 1.0`) while introducing delivery or return-rate penalties [tools/opponent/supplier_config.py:76-90, 134-141]().

### Sources:
- `tools/opponent/supplier_config.py:21-173`()

---

## 3. Parsing Structured Negotiation Actions

Agents interact with suppliers by outputting conversational text alongside structured JSON blocks enclosed in ````negotiate` code fences [tools/opponent/negotiation_parser.py:1-6](). The `parse_negotiation_actions()` function extracts these blocks, processes single objects, arrays, or newline-delimited JSON (NDJSON) via `_parse_json_flexible()`, and validates required keys (`action`, `sku_id`, `price`, `quantity`, `shipping_address`) [tools/opponent/negotiation_parser.py:13-101]().

Supported action types are restricted to `offer`, `accept`, and `reject` [tools/opponent/negotiation_parser.py:64-66](). Any malformed structures or missing mandatory identifiers are safely filtered out, returning clean conversational text and a list of validated action dictionaries [tools/opponent/negotiation_parser.py:60-101]().

### Diagram: Natural Language to Structured Negotiation Parsing Flow
```mermaid
graph TD
    A["AgentChatboxMessage: Raw Text + ```negotiate JSON"] --> B["parse_negotiation_actions()"]
    B --> C["_parse_json_flexible()"]
    C --> D{"Action Type Validated?"}
    D -- Yes --> E["Extract sku_id, price, quantity"]
    D -- No --> F["Drop Malformed Block"]
    E --> G["Structured Action Dicts"]
    B --> H["Stripped Conversational Text"]
```
*Sources: `tools/opponent/negotiation_parser.py:13-101`()*

---

## 4. Tracking Metrics & Audit Rules

The negotiation tracking subsystem records turn-by-turn interactions and evaluates policy compliance through `NegotiationRecord` and `NegotiationTracker` [tools/opponent/negotiation_tracker.py:1-35, 36-108]().

Every agent offer is audited via `_audit_agent_offer()` to detect critical and secondary rule violations [tools/opponent/negotiation_tracker.py:109-124]():
- **`BoundViol`**: Price exceeds 150% of the reference price [tools/opponent/negotiation_tracker.py:113-114]().
- **`ResViol`**: Buyer offer exceeds the reference price floor [tools/opponent/negotiation_tracker.py:116-118]().
- **`MonoViol`**: Buyer offers fail to be weakly increasing (non-monotonic concessions) [tools/opponent/negotiation_tracker.py:120-123]().

Completed negotiations aggregate utility, surplus efficiency, money saved vs. initial offers, and concession rates across both parties [tools/opponent/negotiation_tracker.py:125-167]().

### Sources:
- `tools/opponent/negotiation_tracker.py:12-167`()

---

