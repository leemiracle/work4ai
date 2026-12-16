<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Commitment Pricing and Minimums · fetched 2026-11-17 -->

# Commitment Pricing and Minimums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/prds/multi-cadence-billing.md](docs/prds/multi-cadence-billing.md)
- [internal/api/dto/subscription_line_item.go](internal/api/dto/subscription_line_item.go)
- [internal/api/dto/subscription_line_item_test.go](internal/api/dto/subscription_line_item_test.go)
- [internal/domain/subscription/line_item.go](internal/domain/subscription/line_item.go)
- [internal/domain/subscription/line_item_repository.go](internal/domain/subscription/line_item_repository.go)
- [internal/domain/subscription/model_test.go](internal/domain/subscription/model_test.go)
- [internal/domain/subscription/repository.go](internal/domain/subscription/repository.go)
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
- [internal/ee/service/subscription_plan_swap_test.go](internal/ee/service/subscription_plan_swap_test.go)
- [internal/repository/ent/subscription.go](internal/repository/ent/subscription.go)
- [internal/repository/ent/subscription_line_item.go](internal/repository/ent/subscription_line_item.go)
- [internal/testutil/inmemory_subscription_line_item_store.go](internal/testutil/inmemory_subscription_line_item_store.go)
- [internal/testutil/inmemory_subscription_store.go](internal/testutil/inmemory_subscription_store.go)
- [internal/testutil/inmemory_subscription_store_test.go](internal/testutil/inmemory_subscription_store_test.go)
- [internal/types/commitment.go](internal/types/commitment.go)
- [internal/types/commitment_test.go](internal/types/commitment_test.go)
- [internal/types/subscription_line_item_filter.go](internal/types/subscription_line_item_filter.go)

</details>



This page explains FlexPrice's commitment-based pricing model: how minimum spend requirements are enforced, how overage factors are applied to usage beyond commitments, and how windowed commitments work with bucket-based aggregations and amount vs. quantity parameters.

---

## Concept

A **commitment** is a minimum usage or spend guarantee configured at the subscription line item level. Commitments ensure customers pay at least the committed amount (or quantity) per billing period, even if actual usage falls short [internal/domain/subscription/line_item.go:106-110]().

FlexPrice supports two commitment models:
1. **Amount-based commitments**: Minimum spend in currency (e.g., $1,000/month) [internal/types/commitment.go:15-16]().
2. **Quantity-based commitments**: Minimum usage units (e.g., 10,000 API calls/month) [internal/types/commitment.go:17-18]().

When actual usage exceeds the commitment, an **overage factor** (multiplier ≥ 1.0) is applied to the excess usage. When usage falls below the commitment and **true-up** is enabled (`CommitmentTrueUpEnabled`), the customer is charged the difference to meet the minimum [internal/domain/subscription/line_item.go:45-46](), [internal/api/dto/subscription_line_item.go:107-108]().

Sources: [internal/types/commitment.go:11-19](), [internal/domain/subscription/line_item.go:41-48](), [internal/api/dto/subscription_line_item.go:103-111]()

---

## Data Model

### Commitment Configuration

Commitments are stored directly within the `SubscriptionLineItem` entity. The system supports top-level commitments for the entire line item as well as granular `TimeOfDayBuckets` for windowed pricing [internal/domain/subscription/line_item.go:42-49]().

Diagram: Entity Relationship Model for Commitments and Time Buckets

```mermaid
erDiagram
    SubscriptionLineItem {
        string ID "UUID"
        string PriceID "Price reference"
        decimal CommitmentAmount "Min spend"
        decimal CommitmentQuantity "Min units"
        string CommitmentType "amount | quantity"
        decimal CommitmentOverageFactor "Multiplier"
        bool CommitmentTrueUpEnabled "Charge min if usage lower"
        bool CommitmentWindowed "Apply per bucket"
        string CommitmentDuration "BillingPeriod"
        jsonb CommitmentTimeBuckets "Per-hour overrides"
    }
    TimeOfDayBucket {
        string ID "UUID"
        bucket Start "Hour/Min"
        bucket End "Hour/Min"
        string PriceID "Bucket-specific price"
        string CommitmentType "amount | quantity"
        decimal CommitmentValue "Min value"
        decimal OverageFactor "Bucket multiplier"
        bool TrueUpEnabled "Bucket true-up"
    }
    SubscriptionLineItem ||--o{ TimeOfDayBucket : "contains"
```

Sources: [internal/domain/subscription/line_item.go:15-59](), [internal/types/commitment.go:71-86](), [internal/api/dto/subscription_line_item.go:103-111]()

### `SubscriptionLineItem` Commitment Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `CommitmentAmount` | `*decimal.Decimal` | Minimum spend in currency [internal/domain/subscription/line_item.go:42](). |
| `CommitmentQuantity` | `*decimal.Decimal` | Minimum usage quantity [internal/domain/subscription/line_item.go:43](). |
| `CommitmentType` | `types.CommitmentType` | `"amount"` or `"quantity"` [internal/domain/subscription/line_item.go:44](). |
| `CommitmentOverageFactor` | `*decimal.Decimal` | Multiplier for usage exceeding the commitment [internal/domain/subscription/line_item.go:45](). |
| `CommitmentTrueUpEnabled` | `bool` | If true, charges the full commitment even if usage is lower [internal/domain/subscription/line_item.go:46](). |
| `CommitmentWindowed` | `bool` | If true, commitment is applied to discrete windows (buckets) [internal/domain/subscription/line_item.go:47](). |
| `CommitmentTimeBuckets` | `types.TimeOfDayBuckets` | JSON array of UTC hours/minutes for windowed application [internal/domain/subscription/line_item.go:49](). |

Sources: [internal/domain/subscription/line_item.go:41-49](), [internal/types/commitment.go:14-19]()

---

## API Configuration and Validation

Commitments are configured via `CreateSubscriptionLineItemRequest` or `UpdateSubscriptionLineItemRequest` [internal/api/dto/subscription_line_item.go:103-111](), [internal/api/dto/subscription_line_item.go:140-148](). Prices can also define a `MinQuantity` which serves as a baseline for the price definition itself [internal/api/dto/subscription_line_item.go:40]().

### Windowed Commitments and Time Buckets

FlexPrice allows defining specific windows within a day that have their own pricing and commitment logic (useful for peak vs off-peak scenarios).

**Validation Rules for Buckets (`TimeOfDayBucket.Validate`):**
1. **Commitment Requirement**: Every bucket must carry a commitment (`CommitmentType` + `CommitmentValue > 0`). Filter-only buckets are not supported [internal/types/commitment.go:159-163]().
2. **Overage Factor**: Every bucket must have an `overage_factor` of at least `1.0` [internal/types/commitment.go:167-176]().
3. **Time Boundaries**: Hour 24 is allowed only with Minute 0 to express the end of the day [internal/types/commitment.go:53-55]().
4. **Half-Open Ranges**: Buckets evaluate time ranges using half-open intervals `[Start, End)` [internal/types/commitment.go:65-67]().

Sources: [internal/api/dto/subscription_line_item.go:103-111](), [internal/types/commitment.go:39-57](), [internal/api/dto/subscription_line_item.go:40]()

---

## Technical Implementation

### Commitment Logic Dispatch

The system evaluates commitments by checking if a line item `HasAnyCommitment()` (top-level or bucketed) [internal/domain/subscription/line_item.go:116-118](). If `CommitmentWindowed` is enabled, the system generates window boundaries and evaluates usage per bucket.

Diagram: Mapping Natural Language Commitment Concepts to Code Entities

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["Check if line item has commitment"]
        NL2["Evaluate bucket time boundaries"]
        NL3["Validate overage and true-up rules"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CE1["SubscriptionLineItem.HasAnyCommitment()"]
        CE2["TimeOfDayBucket.ContainsTime(t)"]
        CE3["TimeOfDayBucket.Validate()"]
        CE4["SubscriptionLineItemRepo.Create()"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE3 --> CE4
```

Sources: [internal/domain/subscription/line_item.go:101-137](), [internal/types/commitment.go:116-138](), [internal/repository/ent/subscription_line_item.go:113-120]()

### Subscription Service Integration and Bucketed Cost Calculation

The billing engine calculates charges for bucketed meters using `calculateBucketedMeterCost`, which separates tiered usage across individual groups or sums values across time windows [internal/ee/service/billing.go:113-141]().

Diagram: Commitment Calculation and Bucketed Cost Evaluation Flow

```mermaid
flowchart TD
    subgraph BillingEngine["Billing Calculation Space"]
        BE1["BillingService.CalculateUsageCharges()"]
        BE2["calculateBucketedMeterCost()"]
        BE3["priceService.CalculateCostFromUsageResults()"]
        BE4["priceService.CalculateBucketedCost()"]
    end

    BE1 --> BE2
    BE2 -->|HasGroupByAndTiered| BE3
    BE2 -->|StandardBucketed| BE4
```

Sources: [internal/ee/service/billing.go:45-53](), [internal/ee/service/billing.go:113-141]()

### Time-of-Day Buckets Evaluation

Buckets are evaluated in UTC. The `ContainsTime` function extracts the hour and minute from a timestamp to determine if it falls within a bucket's range, including support for midnight-wrapping [internal/types/commitment.go:96-110]().

```go
func (b TimeOfDayBucket) ContainsTime(t time.Time) bool {
	utc := t.UTC()
	cur := utc.Hour()*60 + utc.Minute()
	start := b.Start.MinuteOfDay()
	end := b.End.MinuteOfDay()
	if start == end {
		// Half-open [n, n) — empty range.
		return false
	}
	if start < end {
		return cur >= start && cur < end
	}
	// Midnight-wrapping: e.g. {22:00, 06:00} covers 22:00..23:59 and 00:00..05:59.
	return cur >= start || cur < end
}
```

Sources: [internal/types/commitment.go:96-110]()

### Commitment Info DTO

When the billing engine calculates charges, it populates a `CommitmentInfo` structure to explain how the commitment was applied to the invoice [internal/types/commitment.go:181-193]().

| Field | Description |
| :--- | :--- |
| `ComputedCommitmentUtilizedAmount` | Portion of usage cost covered by the commitment [internal/types/commitment.go:189-191](). |
| `ComputedOverageAmount` | Additional cost for usage exceeding the commitment (with overage factor) [internal/types/commitment.go:189-191](). |
| `ComputedTrueUpAmount` | Cost added to reach the minimum commitment [internal/types/commitment.go:189-191](). |

Sources: [internal/types/commitment.go:181-193]()

---

