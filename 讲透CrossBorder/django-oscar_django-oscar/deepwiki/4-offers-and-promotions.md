<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 4 Offers and Promotions · fetched 2026-11-17 -->

# Offers and Promotions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_create_a_custom_benefit.rst](docs/source/howto/how_to_create_a_custom_benefit.rst)
- [docs/source/howto/how_to_create_a_custom_condition.rst](docs/source/howto/how_to_create_a_custom_condition.rst)
- [docs/source/howto/how_to_create_a_custom_range.rst](docs/source/howto/how_to_create_a_custom_range.rst)
- [docs/source/howto/how_to_setup_solr.rst](docs/source/howto/how_to_setup_solr.rst)
- [docs/source/releases/v0.6.2.rst](docs/source/releases/v0.6.2.rst)
- [src/oscar/apps/dashboard/ranges/forms.py](src/oscar/apps/dashboard/ranges/forms.py)
- [src/oscar/apps/dashboard/ranges/views.py](src/oscar/apps/dashboard/ranges/views.py)
- [src/oscar/apps/offer/abstract_models.py](src/oscar/apps/offer/abstract_models.py)
- [src/oscar/apps/offer/migrations/0013_range_excluded_categories.py](src/oscar/apps/offer/migrations/0013_range_excluded_categories.py)
- [src/oscar/apps/offer/queryset.py](src/oscar/apps/offer/queryset.py)
- [src/oscar/core/exceptions.py](src/oscar/core/exceptions.py)
- [tests/functional/dashboard/test_range.py](tests/functional/dashboard/test_range.py)
- [tests/integration/offer/test_range.py](tests/integration/offer/test_range.py)

</details>



Django Oscar provides a flexible, extensible system for creating offers and promotions that apply discounts based on various business rules. This page offers a high-level overview of the core models powering Oscar’s offer engine: `ConditionalOffer`, `Range`, `Condition`, and `Benefit`. It introduces how these components relate and work together, and links to detailed child pages for each topic.

This guide assumes familiarity with Oscar’s basket and checkout systems, as offers commonly integrate with them.

---

## Overview of Core Offer Concepts

Oscar implements offers around the principle: **"If the customer basket meets certain conditions, apply one or more benefits to it."**

This core idea is embodied in the `ConditionalOffer` model, which links together a **condition** and a **benefit**. Each condition defines the criteria under which an offer is valid (e.g. "basket must contain 3 items from category X"), and each benefit specifies the discount or promotion applied if the condition is met (e.g. "give 10% off those items").

Both conditions and benefits operate over **ranges** of products — essentially defining the subset of the catalogue the offer applies to. Ranges provide sets of products via flags for all products, explicit inclusion/exclusion lists, and categories.

```mermaid
%% Core Oscar Offer Models
graph TD
    CO["ConditionalOffer"]
    C["Condition"]
    B["Benefit"]
    R["Range"]

    CO -->|"links to one"| C
    CO -->|"links to one"| B
    C -->|"uses"| R
    B -->|"uses"| R
```

The classes `ConditionalOffer`, `Range`, `Condition`, and `Benefit` are found primarily in `src/oscar/apps/offer/abstract_models.py` [src/oscar/apps/offer/abstract_models.py:91-254]() and extend dynamically via proxy models.

---

## ConditionalOffer

The `ConditionalOffer` model represents an offer that can be applied to a customer’s basket if its linked condition is met. It specifies:

- **Offer Types**: Site-wide, Voucher-linked, User-specific, or Session-based offers (e.g. visitors from affiliate links get discounts).
- **Status**: Whether the offer is open, suspended, or consumed (exhausted usage).
- **Exclusivity and Combination**: Offers can be exclusive (cannot combine with other offers on the same items) or designate other combinable offers explicitly.
- **Priority**: Controls application order; higher priority offers are applied first.
- **Usage Limits**: Max total applications, max user-specific applications, max per basket, and max total discount caps.
- **Availability**: Start and end datetime ranges determine when the offer is active.

A `ConditionalOffer` combines references to exactly one **condition** and one **benefit**.

```mermaid
graph TD
  CO["ConditionalOffer"]
  CT["offer_type: SITE, VOUCHER, USER, SESSION"]
  ST["status: OPEN, SUSPENDED, CONSUMED"]
  EX["exclusive: Boolean"]
  CM["combinations: ManyToMany to other ConditionalOffers"]
  PR["priority: Integer"]
  LIMITS["max_global_applications, max_basket_applications, max_user_applications, max_discount"]
  ACTP["start_datetime, end_datetime"]
  CO --> CT
  CO --> ST
  CO --> EX
  CO --> CM
  CO --> PR
  CO --> LIMITS
  CO --> ACTP
  CO --> C["Condition"]
  CO --> B["Benefit"]
```

For a thorough explanation, see the child page: [Conditional Offers](#4.1).

Sources: [src/oscar/apps/offer/abstract_models.py:91-254]()

---

## Range

A **Range** defines a collection of products to which offer conditions and benefits apply. Ranges are reusable product sets configured via the dashboard or code.

A range can encompass:

- The entire catalogue (flag `includes_all_products=True`).
- Specific products (added or excluded).
- Product categories (included or excluded).
- Product classes (types).

Ranges support hierarchies and exclusions: for example, if a product’s parent is in the range but is excluded, the product is not considered inside the range. Child products can be included by virtue of their parent's inclusion.

**Typical usage:**

```python
range = Range.objects.create(
    name="Summer Sale",
    includes_all_products=False,
)
range.add_product(product)
range.included_categories.add(category)
```

```mermaid
graph TD
  R["Range"]
  ALL["includes_all_products (boolean)"]
  INCL_PROD["included_products"]
  EXCL_PROD["excluded_products"]
  INCL_CAT["included_categories"]
  EXCL_CAT["excluded_categories"]
  PROD_CLASS["included product classes"]

  R --> ALL
  R --> INCL_PROD
  R --> EXCL_PROD
  R --> INCL_CAT
  R --> EXCL_CAT
  R --> PROD_CLASS
```

Ranges are implemented with complex product inclusion/exclusion logic to efficiently determine applicable products.

For details on managing product ranges, see the child page: [Ranges (#4.x - covered within conditions and benefits)](#4.x).

Sources: [src/oscar/apps/offer/abstract_models.py:959-1092](), [src/oscar/apps/offer/queryset.py:12-97]()

---

## Conditions

**Conditions** define the criteria that must be met for an offer to become active for a basket.

Oscar ships with several condition types, implemented as proxy subclasses on top of an abstract `Condition` base:

- **CountCondition** — requires a minimum number of items from a range.
- **ValueCondition** — requires the total basket value for items in the range to meet or exceed a threshold.
- **CoverageCondition** — requires a minimum number of distinct products from the range.

Each condition includes methods such as:

- `is_satisfied(offer, basket)`: Returns True if the basket meets the condition.
- `consume_items(offer, basket, affected_lines)`: Marks basket items as consumed to prevent reuse by other offers.
- `is_partially_satisfied(offer, basket)`: Returns True for partial fulfillment to enable upsell messaging.
- `get_upsell_message(offer, basket)`: Suggests text to help the customer qualify.

```mermaid
graph TD
  C["Condition (abstract base)"]
  CC["CountCondition"]
  VC["ValueCondition"]
  CVC["CoverageCondition"]

  C -->|"proxy"| CC
  C -->|"proxy"| VC
  C -->|"proxy"| CVC

  CC -->|methods| M1["is_satisfied()"]
  CC -->|methods| M2["consume_items()"]
  CC -->|methods| M3["get_upsell_message()"]
  VC -->|methods| M1
  VC -->|methods| M2
  VC -->|methods| M3
  CVC -->|methods| M1
  CVC -->|methods| M2
  CVC -->|methods| M3
```

For detailed information about conditions, see the child page: [Offer Conditions](#4.2).

Sources: [src/oscar/apps/offer/abstract_models.py:814-939](), [src/oscar/apps/offer/conditions.py:16-317]()

---

## Benefits

**Benefits** specify the discounts given when the attached condition is met.

Benefits are represented by many proxy models extending the abstract `Benefit`:

- **PercentageDiscountBenefit** — applies a percentage discount to applicable lines.
- **AbsoluteDiscountBenefit** — fixed amount off the basket.
- **FixedUnitDiscountBenefit** — fixed amount off each item.
- **FixedPriceBenefit** — charge a fixed price for items.
- **MultibuyDiscountBenefit** — e.g., 3-for-2 where cheapest product is free.
- **Shipping Benefits** — discounts on shipping costs including absolute, fixed price, or percentage off.

Key benefit methods:

- `apply(basket, condition, offer)`: Apply the benefit to the basket, generating discount application results.
- `get_applicable_lines(offer, basket, range)`: Identify eligible basket lines.
- `shipping_discount(shipping_charge)`: Returns the amount to discount shipping (if applicable).

```mermaid
graph TD
  B["Benefit (abstract base)"]
  PD["PercentageDiscountBenefit"]
  AD["AbsoluteDiscountBenefit"]
  FUD["FixedUnitDiscountBenefit"]
  FP["FixedPriceBenefit"]
  MB["MultibuyDiscountBenefit"]
  SB["ShippingBenefit"]

  B -->|proxy| PD
  B -->|proxy| AD
  B -->|proxy| FUD
  B -->|proxy| FP
  B -->|proxy| MB
  B -->|proxy| SB

  SB --> SAB["ShippingAbsoluteDiscountBenefit"]
  SB --> SFP["ShippingFixedPriceBenefit"]
  SB --> SPD["ShippingPercentageDiscountBenefit"]
```

Benefits can limit the number of items affected and are influenced by ranges that specify applicable products.

For complete details, see the child page: [Offer Benefits](#4.3).

Sources: [src/oscar/apps/offer/abstract_models.py:531-811](), [src/oscar/apps/offer/benefits.py:42-431]()

---

## How These Components Interact in Offer Application

When a basket is evaluated for discounts:

1. Relevant conditional offers (site, voucher, user, session) are collected.
2. Offers are sorted by priority.
3. For each offer:
   - The condition's `is_satisfied()` is checked against the basket.
   - If satisfied, the benefit's `apply()` method applies discounts.
   - Offering exclusivity and combination rules manage which discounts stack.
   - Basket items used in conditions and benefits are marked as “consumed” to prevent reuse or conflicting discounts.
4. The outcome is a set of discount adjustments applied to basket lines or shipping.

This is managed predominantly by the `Applicator` class, facilitating complex application logic and ensuring discounts respect offer limits and exclusivity.

```mermaid
sequenceDiagram
    participant B as Basket
    participant A as Applicator
    participant CO as ConditionalOffer
    participant C as Condition
    participant BN as Benefit
    participant L as Line

    B->>A: apply_offers(basket, user, request)
    A->>A: get_available_offers()
    A->>A: sort_by_priority()

    loop for each offer
        A->>CO: check is_satisfied(offer, basket)
        alt condition met
            CO->>BN: apply(basket, condition, offer)
            BN->>L: discount & consume items
            L->>L: mark items as consumed for this offer
        else condition not met
            CO-->>A: no discount (ZERO_DISCOUNT)
        end
    end
    A->>B: return offer applications and basket discounts
```

Sources: [src/oscar/apps/offer/applicator.py:14-110](), [src/oscar/apps/basket/utils.py:79-206]()

---

## Navigation to Child Pages for In-Depth Details

This page covers the high-level view. For detailed implementations and APIs, proceed to the following child pages:

| Child Page | Topic Covered                      |
|------------|----------------------------------|
| #4.1       | **Conditional Offers**: Types, availability, priority, application limits, lifecycle, and the Applicator class.                     |
| #4.2       | **Offer Conditions**: Types like CountCondition, ValueCondition, CoverageCondition; consumption rules; upsell messaging; proxy pattern. |
| #4.3       | **Offer Benefits**: Percentage, Fixed, Multibuy, Fixed Price, Shipping discounts, proxy pattern, and custom benefit creation.          |

---

## Summary

Oscar’s offers system is built around four key concepts:

| Concept            | Role                                 |
|--------------------|------------------------------------|
| **ConditionalOffer** | Combines a condition and a benefit, controls usage limits, exclusivity, and priority.     |
| **Condition**        | Defines criteria baskets must meet (e.g., items count, basket value).                   |
| **Benefit**          | Defines the discount or promotion applied once condition is met (e.g., % off).            |
| **Range**            | Specifies the set of products to which conditions and benefits apply.                     |

Together, these models enable creation of rich, flexible discounting rules suitable for many e-commerce scenarios. The extensible proxy pattern allows users to implement custom conditions and benefits.

---

# References and Source Files

- `src/oscar/apps/offer/abstract_models.py` [91-254](), [531-811]()
- `src/oscar/apps/offer/queryset.py` [12-97]()
- `src/oscar/apps/offer/conditions.py` [16-317]()
- `src/oscar/apps/offer/benefits.py` [42-431]()
- `src/oscar/apps/offer/applicator.py` [14-110]()
- `src/oscar/apps/basket/utils.py` [79-206]()

---

# Appendix: Bridging Natural Language to Code Entities

```mermaid
graph TD
  NaturalLanguage["Offer System Concepts"]
  CodeEntities["Oscar Models & Classes"]

  NaturalLanguage -->|"conditional offer" | CO["ConditionalOffer (model)"]
  NaturalLanguage -->|"range of products" | R["Range (model)"]
  NaturalLanguage -->|"conditions" | C["Condition (abstract base)"]
  NaturalLanguage -->|"benefits" | B["Benefit (abstract base)"]

  CO --> C
  CO --> B
  C -->|"proxies"| CC["CountCondition"]
  C --> VC["ValueCondition"]
  C --> CVC["CoverageCondition"]
  B --> PD["PercentageDiscountBenefit"]
  B --> AD["AbsoluteDiscountBenefit"]
  B --> FP["FixedPriceBenefit"]
  B --> MB["MultibuyDiscountBenefit"]
  B --> SB["ShippingBenefit"]
```

```mermaid
graph TD
  System["Offer Application Process"]
  Entities["Primary Oscar Classes"]

  System -->|"applies offers to"| Basket["Basket"]
  System -->|"uses"| Applicator["Applicator"]
  Applicator --> ConditionalOffer
  ConditionalOffer --> Condition
  ConditionalOffer --> Benefit
  Benefit --> DiscountResults["Discount / ApplicationResult"]
  Condition --> Range

  Basket --> LineItems["Basket Lines"]
  DiscountResults --> LineItems

  classDef codeEntity fill:#fff,stroke:#000,stroke-width:1px;
  class Applicator,ConditionalOffer,Condition,Benefit,Range,Basket,LineItems,DiscountResults codeEntity;
```

These diagrams map the user-facing terms to Oscar’s actual classes for code exploration.

---

With this understanding, developers can use the child pages to dive into the implementation details and effectively customize or extend Oscar’s offers for their business logic.

---

