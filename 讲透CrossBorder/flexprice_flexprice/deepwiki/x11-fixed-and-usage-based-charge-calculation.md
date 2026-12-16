<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Fixed and Usage-Based Charge Calculation · fetched 2026-11-17 -->

# Fixed and Usage-Based Charge Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/prds/multi-cadence-billing.md](docs/prds/multi-cadence-billing.md)
- [internal/api/dto/price.go](internal/api/dto/price.go)
- [internal/api/v1/price.go](internal/api/v1/price.go)
- [internal/domain/price/model.go](internal/domain/price/model.go)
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
- [internal/repository/ent/price.go](internal/repository/ent/price.go)
- [internal/testutil/inmemory_subscription_store_test.go](internal/testutil/inmemory_subscription_store_test.go)
- [internal/types/price.go](internal/types/price.go)
- [internal/types/price_test.go](internal/types/price_test.go)

</details>



## Purpose and Scope

This page details the technical implementation of charge calculation within the FlexPrice billing engine, driven primarily by the `BillingService` layer in the Enterprise Edition [internal/ee/service/billing.go:43-83](). It explains how the system calculates flat-fee (fixed) and usage-based charges, enforces invoice cadences (`ADVANCE` vs. `ARREAR`), handles proration for calendar and anniversary billing, and integrates with real-time usage events stored in ClickHouse.

---

## Billing Engine Architecture and Flow

The calculation engine evaluates active subscription line items, separates fixed flat-fee charges from metered usage charges, applies proration coefficients where necessary, and builds structured invoice requests via methods defined on `billingService` [internal/ee/service/billing.go:44-83]().

```mermaid
sequenceDiagram
    participant API as "BillingHandler"
    participant Svc as "billingService"
    participant Calc as "prorationService"
    participant MeterSvc as "billingService"
    participant CH as "MeterUsageRepository"

    API->>Svc: "CalculateAllCharges(ctx, params)"
    
    rect rgb(240, 240, 240)
    Note over Svc, Calc: "Fixed Charges Processing"
    Svc->>Svc: "CalculateFixedCharges(ctx, params)"
    Svc->>Calc: "CalculateProration(ctx, prorationParams)"
    Calc-->>Svc: "ProrationResult"
    end

    rect rgb(240, 240, 240)
    Note over Svc, CH: "Usage Charges Processing"
    Svc->>Svc: "CalculateUsageCharges(ctx, params)"
    Svc->>MeterSvc: "CalculateMeterUsageCharges(ctx, sub, usage, ...)"
    MeterSvc->>CH: "GetUsage(ctx, query)"
    CH-->>MeterSvc: "AggregationResult"
    MeterSvc->>Svc: "calculateBucketedMeterCost(ctx, priceService, priceObj, usageResult, hasGroupBy)"
    end

    Svc-->>API: "BillingCalculationResult"
```
Sources: [internal/ee/service/billing.go:44-52](), [internal/ee/service/billing.go:133-145](), [internal/ee/service/billing.go:113-141](), [internal/ee/service/billing_meter_usage.go:53-70](), [internal/ee/service/proration.go:34-42]()

---

## Fixed Charge Calculation and Cadence Handling

Fixed charges are evaluated in `CalculateFixedCharges` [internal/ee/service/billing.go:133-145](). The system iterates through subscription line items, identifying those tied to fixed prices (`PRICE_TYPE_FIXED`).

### Advance vs. Arrear Invoice Cadence
Fixed prices specify an `InvoiceCadence` that determines *when* the charge is billed:
- **`InvoiceCadenceAdvance`**: Billed at the beginning of the billing period. Opening invoices and mid-cycle additions immediately assess the prorated or full amount for the upcoming period [internal/ee/service/line_item_proration.go:121-125]().
- **`InvoiceCadenceArrear`**: Billed at the end of the billing period alongside usage charges [internal/ee/service/line_item_proration.go:121-125]().

### Calendar Billing and Proration
When a subscription uses calendar-based billing (`BillingCycleCalendar`), the system calculates the billing anchor using subscription dates and line item windows [internal/ee/service/billing_meter_usage.go:35-48](). If a line item starts mid-period, `CalculateFixedCharges` invokes the proration calculator to scale the flat fee against the exact active window [internal/ee/service/billing.go:198-210]().

Sources: [internal/ee/service/billing.go:133-242](), [internal/ee/service/billing_meter_usage.go:35-48](), [internal/ee/service/line_item_proration.go:121-146]()

---

## Usage-Based Charge Calculation and Event Integration

Usage-based charges are computed via `CalculateUsageCharges` and `CalculateMeterUsageCharges` [internal/ee/service/billing.go:49-50](), [internal/ee/service/billing_meter_usage.go:53-70](). This process transforms raw metering events into financial line items.

### Event Ingestion and Meter Resolution
1. **Event Storage**: Usage events flow through Kafka and are appended to the ClickHouse `meter_usage` table by underlying repositories [internal/ee/service/billing_meter_usage.go:50-58]().
2. **Usage Aggregation**: Meter calculations query aggregated event volumes based on the meter's aggregation type (`COUNT`, `SUM`, `MAX`, `AVG`, `COUNT_UNIQUE`, etc.) [internal/ee/service/billing_meter_usage.go:115-132]().
3. **Bucketed and Group-by Costing**: For complex structures (e.g., peak daily storage using `MAX` with time-bucketing), `calculateBucketedMeterCost` prices each bucket independently or aggregates them across pricing tiers [internal/ee/service/billing.go:113-141]().

### Entitlement Grants and Commitments
Prior to generating usage invoice line items, the system applies time-boxed entitlement grants to deduct included allowances from the billable quantity [internal/ee/service/billing_meter_usage.go:100-113](). Minimum spend commitments are also verified, calculating overages when usage exceeds commitments or triggering true-ups when usage falls short [internal/ee/service/billing_meter_usage.go:70-92]().

Sources: [internal/ee/service/billing.go:105-141](), [internal/ee/service/billing_meter_usage.go:53-134]()

---

## Proration Engine and Calculation Logic

The proration engine handles mid-cycle changes such as quantity updates, plan upgrades, and cancellations through `LineItemProrationService` and `ProrationService` [internal/ee/service/line_item_proration.go:74-79](), [internal/ee/service/proration.go:18-31]().

```mermaid
classDiagram
    class billingService {
        +CalculateFixedCharges(ctx context.Context, params *dto.CalculateFixedChargesParams) (*dto.CalculateFixedChargesResult, error)
        +CalculateUsageCharges(ctx context.Context, params *dto.CalculateUsageChargesParams) (*dto.CalculateUsageChargesResult, error)
        +CalculateMeterUsageCharges(ctx context.Context, sub *subscription.Subscription, usage *dto.GetUsageBySubscriptionResponse, periodStart time.Time, periodEnd time.Time, source types.UsageSource) ([]dto.CreateInvoiceLineItemRequest, decimal.Decimal, error)
    }
    class prorationService {
        +CalculateProration(ctx context.Context, params proration.ProrationParams) (*proration.ProrationResult, error)
        +CalculateSubscriptionProration(ctx context.Context, params proration.SubscriptionProrationParams) (*proration.SubscriptionProrationResult, error)
    }
    class lineItemProrationService {
        +Compute(ctx context.Context, req LineItemProrationRequest) (*LineItemProrationSummary, error)
        +Apply(ctx context.Context, req LineItemProrationRequest) ([]dto.ChangedInvoice, error)
    }
    class PriceService {
        +CalculateCost(ctx context.Context, priceObj *price.Price, quantity decimal.Decimal) decimal.Decimal
        +CalculateBucketedCost(ctx context.Context, priceObj *price.Price, values []decimal.Decimal) decimal.Decimal
    }

    billingService --> prorationService : "delegates proration"
    lineItemProrationService --> prorationService : "invokes CalculateProration"
    billingService --> PriceService : "evaluates cost models"
```
Sources: [internal/ee/service/billing.go:44-68](), [internal/ee/service/proration.go:18-34](), [internal/ee/service/line_item_proration.go:74-89]()

### Proration Strategies and DST Handling
- **Strategy Selection**: Supports second-based and calendar-day-based proration coefficients [internal/types/proration.go:25]().
- **DST Normalization**: Normalizes timestamps to midnight in the customer's local timezone to prevent daylight saving time shifts from distorting day counts [internal/ee/service/proration.go:34-65]().
- **Credit and Charge Generation**: Downgrades or removals generate credit items (capped by original amounts paid and previous credits issued), while additions and upgrades generate charge line items spanning from the proration date to period end [internal/ee/service/line_item_proration.go:136-169]().

Sources: [internal/ee/service/proration.go:18-65](), [internal/ee/service/line_item_proration.go:136-173]()

---

