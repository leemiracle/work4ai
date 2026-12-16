<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Proration and Multi-Cadence Billing · fetched 2026-11-17 -->

# Proration and Multi-Cadence Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/prds/multi-cadence-billing.md](docs/prds/multi-cadence-billing.md)
- [internal/domain/proration/calculator.go](internal/domain/proration/calculator.go)
- [internal/domain/proration/calculator_test.go](internal/domain/proration/calculator_test.go)
- [internal/domain/proration/models.go](internal/domain/proration/models.go)
- [internal/domain/proration/service.go](internal/domain/proration/service.go)
- [internal/domain/subscription/model_test.go](internal/domain/subscription/model_test.go)
- [internal/ee/service/billing.go](internal/ee/service/billing.go)
- [internal/ee/service/billing_entitlement_quantity_test.go](internal/ee/service/billing_entitlement_quantity_test.go)
- [internal/ee/service/billing_meter_usage.go](internal/ee/service/billing_meter_usage.go)
- [internal/ee/service/billing_test.go](internal/ee/service/billing_test.go)
- [internal/ee/service/invoice_discount_credit_workflow_test.go](internal/ee/service/invoice_discount_credit_workflow_test.go)
- [internal/ee/service/line_item_proration.go](internal/ee/service/line_item_proration.go)
- [internal/ee/service/line_item_proration_test.go](internal/ee/service/line_item_proration_test.go)
- [internal/ee/service/multi_cadence_addon_matrix_test.go](internal/ee/service/multi_cadence_addon_matrix_test.go)
- [internal/ee/service/proration.go](internal/ee/service/proration.go)
- [internal/ee/service/subscription_addon_test.go](internal/ee/service/subscription_addon_test.go)
- [internal/ee/service/subscription_create_test.go](internal/ee/service/subscription_create_test.go)
- [internal/testutil/inmemory_subscription_store_test.go](internal/testutil/inmemory_subscription_store_test.go)
- [internal/types/proration.go](internal/types/proration.go)

</details>



## Purpose and Scope

This page documents the proration and multi-cadence billing architecture within FlexPrice. It covers the core proration calculator (`proration.Calculator`), the `LineItemProrationService` for managing subscription modifications, proration coefficients and strategies (day-based vs. second-based), and the multi-cadence billing model that permits mixing monthly, quarterly, and annual line items on a single subscription.

---

## 1. Proration Calculator and Strategies

The proration engine computes fractional charges or credits when a subscription is modified mid-cycle (e.g., plan upgrades, downgrades, quantity changes, or addon attachments). Calculation is driven by `calculatorImpl` implementing the proration calculator interface [internal/domain/proration/calculator.go:27-35]().

### Calculation Flow and Coefficients

When `Calculate` is invoked with `ProrationParams`, the engine validates parameters, loads the customer's timezone location, and computes a proration coefficient via `calculateProrationCoefficient` [internal/domain/proration/calculator.go:42-69](). 

Depending on the configured `ProrationStrategy`, coefficients are determined either by day-based or second-based ratios. Day-based calculations use `daysInDurationWithDST` to ensure that Daylight Saving Time (DST) transitions do not distort fractional day counts [internal/domain/proration/calculator.go:158-177]().

```mermaid
graph TD
    A["calculatorImpl.Calculate"] --> B["validateParams"]
    B --> C["LoadTimezone"]
    C --> D["calculateProrationCoefficient"]
    D --> E["ComputePotentialCredit"]
    D --> F["ComputeProratedCharge"]
    E & F --> G["RoundAndBuildNetAmount"]
```
*Sources: [internal/domain/proration/calculator.go:37-148]()*

### Credit Capping and Rounding

For credit items, potential credits are calculated as `oldPricePerUnit * oldQuantity * prorationCoefficient`. For actions other than simple quantity changes, credits are capped using `capCreditAmount` to ensure they never exceed the original amount paid minus previously issued credits [internal/domain/proration/calculator.go:96-105](). Final net amounts and line item amounts are rounded according to the currency's precision [internal/domain/proration/calculator.go:93-147]().

```mermaid
graph TD
    Start["calculatorImpl.Calculate"] --> CheckBehavior["Check ProrationBehavior"]
    CheckBehavior -->|None| ReturnNil["Return nil, nil"]
    CheckBehavior -->|CreateProrations| LoadTZ["Load Customer Timezone"]
    LoadTZ --> CalcCoeff["calculateProrationCoefficient"]
    CalcCoeff --> IssueCredit{"shouldIssueCredit?"}
    IssueCredit -->|Yes| ComputeCredit["Compute potentialCredit & capCreditAmount"]
    IssueCredit -->|No| IssueCharge{"shouldIssueCharge?"}
    ComputeCredit --> IssueCharge
    IssueCharge -->|Yes| ComputeCharge["Compute proratedCharge"]
    IssueCharge -->|No| FinalRound["Round NetAmount to Currency Precision"]
    ComputeCharge --> FinalRound
    FinalRound --> ReturnResult["Return ProrationResult"]
```
*Sources: [internal/domain/proration/calculator.go:37-152]()*

*Sources: [internal/domain/proration/calculator.go:1-332]()*, [internal/ee/service/line_item_proration.go:1-432]()*

---

## 2. LineItemProrationService

`LineItemProrationService` orchestrates proration across subscription line items, translating line item adjustments into explicit charge or credit line items [internal/ee/service/line_item_proration.go:74-79]().

### Compute and Apply Lifecycle

- **`Compute`**: Iterates through requested line item entries, filters out usage-based or non-refundable items (such as time-bounded one-time addons), splits invoice periods by line item cadence, and aggregates results into a `LineItemProrationSummary` [internal/ee/service/line_item_proration.go:89-173]().
- **`Apply`**: Settles the computed summary by generating a charge invoice for net positive amounts or issuing wallet credits for net negative amounts when `ProrationBehavior` is set to `ProrationBehaviorCreateProrations` [internal/ee/service/line_item_proration.go:175-203]().

```mermaid
graph TD
    A["LineItemProrationService.Compute"] --> B["Iterate Entries"]
    B --> C["Filter Usage & Onetime Items"]
    C --> D["splitInvoicePeriodByLineItemCadence"]
    D --> E["CalculateProration per Window"]
    E --> F["Build Charge or Credit Line Items"]
    F --> G["Return LineItemProrationSummary"]
    G --> H["LineItemProrationService.Apply"]
    H --> I["Create Charge Invoice or Wallet Credit"]
```
*Sources: [internal/ee/service/line_item_proration.go:74-203]()*

*Sources: [internal/ee/service/line_item_proration.go:1-432]()*, [internal/ee/service/subscription_addon.go:1-751]()*

---

## 3. Multi-Cadence Billing Model

FlexPrice supports mixed billing cadences (e.g., combining monthly, quarterly, and annual charges) on a single subscription. 

### Subscription Billing Period Derivation and Splitting

When line items carry cadences that differ from the parent subscription's primary billing period, the billing engine splits invoice periods using `splitInvoicePeriodByLineItemCadence`. This ensures that items are priced against their own cadence (e.g., a monthly addon on a quarterly subscription generates partial monthly windows alongside full-period segments).

```mermaid
graph TD
    Sub["Subscription Period e.g. Quarterly"] --> Split["splitInvoicePeriodByLineItemCadence"]
    Split --> ItemMonthly["Monthly Line Item Windows"]
    Split --> ItemQuarterly["Quarterly Line Item Windows"]
    ItemMonthly --> Calc["Calculate Charges per Window"]
    ItemQuarterly --> Calc
    Calc --> Agg["Consolidate into Invoice Request"]
```
*Sources: [internal/ee/service/billing.go:28-43]()*

### Proration Restrictions with Multi-Cadence and Addons

- **Arrear Items**: Invoices for items billed in arrears are generated at the end of each period; immediate proration charges are skipped for arrear items to prevent double-billing [internal/ee/service/line_item_proration.go:123-125]().
- **Onetime Addons**: Items or addons with explicit end dates (`EndDate` set) are treated as non-refundable and do not generate proration credits upon removal [internal/ee/service/line_item_proration.go:115-118]().
- **Checkout Integrations**: Payment-gated flows restrict certain overrides (e.g., `override_line_items` and `line_item_commitments` are disabled when using checkout sessions with proration) [internal/ee/service/subscription_addon.go:34-42]().

*Sources: [internal/ee/service/billing.go:28-80]()*, [internal/ee/service/line_item_proration.go:107-135]()*, [internal/ee/service/subscription_addon.go:29-53]()*

---

