<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 3 Subscription and Payment System · fetched 2026-11-12 -->

# Subscription and Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/api/src/app/subscription/subscription.controller.ts](apps/api/src/app/subscription/subscription.controller.ts)
- [apps/api/src/app/subscription/subscription.service.ts](apps/api/src/app/subscription/subscription.service.ts)
- [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts](apps/client/src/app/components/user-account-membership/user-account-membership.component.ts)
- [apps/client/src/app/components/user-account-membership/user-account-membership.html](apps/client/src/app/components/user-account-membership/user-account-membership.html)
- [apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.component.ts](apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.component.ts)
- [apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.html](apps/client/src/app/pages/blog/2022/11/black-friday-2022/black-friday-2022-page.html)
- [apps/client/src/app/pages/blog/2023/03/1000-stars-on-github/1000-stars-on-github-page.component.ts](apps/client/src/app/pages/blog/2023/03/1000-stars-on-github/1000-stars-on-github-page.component.ts)
- [apps/client/src/app/pages/blog/2023/05/unlock-your-financial-potential-with-ghostfolio/unlock-your-financial-potential-with-ghostfolio-page.component.ts](apps/client/src/app/pages/blog/2023/05/unlock-your-financial-potential-with-ghostfolio/unlock-your-financial-potential-with-ghostfolio-page.component.ts)
- [apps/client/src/app/pages/blog/2023/07/exploring-the-path-to-fire/exploring-the-path-to-fire-page.component.ts](apps/client/src/app/pages/blog/2023/07/exploring-the-path-to-fire/exploring-the-path-to-fire-page.component.ts)
- [apps/client/src/app/pages/blog/2023/11/black-week-2023/black-week-2023-page.component.ts](apps/client/src/app/pages/blog/2023/11/black-week-2023/black-week-2023-page.component.ts)
- [apps/client/src/app/pages/blog/2024/11/black-weeks-2024/black-weeks-2024-page.component.ts](apps/client/src/app/pages/blog/2024/11/black-weeks-2024/black-weeks-2024-page.component.ts)
- [apps/client/src/app/pages/pricing/pricing-page.component.ts](apps/client/src/app/pages/pricing/pricing-page.component.ts)
- [apps/client/src/app/pages/pricing/pricing-page.html](apps/client/src/app/pages/pricing/pricing-page.html)
- [apps/client/src/app/pages/pricing/pricing-page.scss](apps/client/src/app/pages/pricing/pricing-page.scss)
- [libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts](libs/common/src/lib/interfaces/responses/create-stripe-checkout-session-response.interface.ts)
- [libs/common/src/lib/interfaces/subscription-offer.interface.ts](libs/common/src/lib/interfaces/subscription-offer.interface.ts)
- [libs/ui/src/lib/logo/logo.component.html](libs/ui/src/lib/logo/logo.component.html)
- [libs/ui/src/lib/logo/logo.component.scss](libs/ui/src/lib/logo/logo.component.scss)
- [libs/ui/src/lib/logo/logo.component.stories.ts](libs/ui/src/lib/logo/logo.component.stories.ts)
- [libs/ui/src/lib/logo/logo.component.ts](libs/ui/src/lib/logo/logo.component.ts)
- [libs/ui/src/lib/membership-card/index.ts](libs/ui/src/lib/membership-card/index.ts)
- [libs/ui/src/lib/membership-card/membership-card.component.html](libs/ui/src/lib/membership-card/membership-card.component.html)
- [libs/ui/src/lib/membership-card/membership-card.component.scss](libs/ui/src/lib/membership-card/membership-card.component.scss)
- [libs/ui/src/lib/membership-card/membership-card.component.stories.ts](libs/ui/src/lib/membership-card/membership-card.component.stories.ts)
- [libs/ui/src/lib/membership-card/membership-card.component.ts](libs/ui/src/lib/membership-card/membership-card.component.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



The subscription system in Ghostfolio manages the transition between free and paid tiers for the cloud-hosted SaaS offering. It handles Stripe integration, automated payment flows, coupon redemption, and dynamic feature gating based on the user's active subscription status.

## Overview

Ghostfolio uses a tiered model to balance its Open Source roots with the operational costs of the cloud offering. The system is built around three primary tiers:

1.  **Open Source (OSS)**: Self-hosted instances where all features are available by default.
2.  **Basic**: The default free tier for cloud users with limited feature access. [apps/client/src/app/pages/pricing/pricing-page.html:102-151]()
3.  **Premium**: The paid tier for cloud users, providing full access to advanced analytics, professional data providers, and API keys. [apps/api/src/app/subscription/subscription.service.ts:193-196]()

### System Interaction Diagram

This diagram maps the high-level subscription flow to specific code entities within the NestJS backend and Angular frontend.

```mermaid
graph TD
    subgraph "Frontend (Angular)"
        Pricing["GfPricingPageComponent"]
        Membership["GfUserAccountMembershipComponent"]
        DataSvc["DataService (UI)"]
    end

    subgraph "Backend (NestJS)"
        SubCtrl["SubscriptionController"]
        SubSvc["SubscriptionService"]
        Prisma["PrismaService (Database)"]
    end

    subgraph "External"
        StripeAPI["Stripe API"]
    end

    Pricing -- "onCheckout()" --> DataSvc
    Membership -- "onRedeemCoupon()" --> DataSvc
    DataSvc -- "POST /subscription/stripe/checkout-session" --> SubCtrl
    DataSvc -- "POST /subscription/redeem-coupon" --> SubCtrl
    
    SubCtrl -- "createStripeCheckoutSession()" --> SubSvc
    SubCtrl -- "redeemCoupon()" --> SubSvc
    
    SubSvc -- "sessions.create()" --> StripeAPI
    SubSvc -- "subscription.create()" --> Prisma
    
    StripeAPI -- "Redirect Callback" --> SubCtrl
    SubCtrl -- "createSubscriptionViaStripe()" --> SubSvc
```

**Sources:**
*   [apps/api/src/app/subscription/subscription.controller.ts:35-135]()
*   [apps/api/src/app/subscription/subscription.service.ts:26-228]()
*   [apps/client/src/app/pages/pricing/pricing-page.component.ts:50-170]()
*   [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts:42-213]()

---

## Stripe Payment Integration

Ghostfolio integrates with Stripe to handle secure checkout sessions. The `SubscriptionService` initializes the Stripe SDK using the `STRIPE_SECRET_KEY` and handles the creation of hosted checkout pages.

*   **Checkout Flow**: Users are redirected to a Stripe-hosted UI to complete their purchase. [apps/api/src/app/subscription/subscription.service.ts:64-104]()
*   **Callback Handling**: After successful payment, Stripe redirects the user back to the `stripe/callback` endpoint, which triggers the final subscription creation in the database. [apps/api/src/app/subscription/subscription.controller.ts:94-113]()

For technical details on session configuration and webhook security, see **[Stripe Payment Integration](#3.1)**.

**Sources:**
*   [apps/api/src/app/subscription/subscription.service.ts:35-42]()
*   [apps/api/src/app/subscription/subscription.controller.ts:115-134]()

---

## Subscription Tiers and Offers

Subscription logic is driven by "Offers," which define the price, duration, and potential bonuses (like duration extensions).

### Offer Types
The system dynamically calculates which offer to show a user based on their account age and current status:
*   **Default**: Standard pricing for new users. [apps/api/src/app/subscription/subscription.service.ts:198-200]()
*   **Renewal**: Discounted or specific pricing for existing subscribers. [apps/api/src/app/subscription/subscription.service.ts:176]()
*   **Early Bird**: Special offers for users who joined before specific milestones (e.g., 2023, 2024). [apps/api/src/app/subscription/subscription.service.ts:178-184]()

### Pricing Logic
Pricing and coupon configurations are stored as JSON blobs in the `Property` table via `PropertyService`, keyed by `PROPERTY_STRIPE_CONFIG`. [apps/api/src/app/subscription/subscription.service.ts:53-56]()

For details on how features are gated and how specific offers are structured, see **[Subscription Tiers and Offers](#3.2)**.

**Sources:**
*   [apps/api/src/app/subscription/subscription.service.ts:164-207]()
*   [libs/common/src/lib/interfaces/subscription-offer.interface.ts:1-12]()

---

## Coupon Redemption

Ghostfolio supports a standalone coupon system that allows users to bypass Stripe for specific promotions or trials.

*   **Redemption Process**: Users enter a code in the Membership UI. [apps/client/src/app/components/user-account-membership/user-account-membership.component.ts:163-212]()
*   **Backend Validation**: The `SubscriptionController` validates the code against `PROPERTY_COUPONS`. If valid, it creates a subscription with a price of `0` and deletes the single-use coupon. [apps/api/src/app/subscription/subscription.controller.ts:43-92]()

### Coupon Data Structure

| Entity | Role | Source |
| :--- | :--- | :--- |
| `Coupon` Interface | Defines `code`, `duration`, and `id`. | `libs/common/src/lib/interfaces/coupon.interface.ts` |
| `redeem-coupon` API | Validates and applies the coupon to a `userId`. | [apps/api/src/app/subscription/subscription.controller.ts:43-92]() |
| `PropertyService` | Stores the list of valid coupons in the database. | [apps/api/src/app/subscription/subscription.controller.ts:54-55]() |

**Sources:**
*   [apps/api/src/app/subscription/subscription.controller.ts:43-92]()
*   [apps/client/src/app/components/user-account-membership/user-account-membership.html:60-70]()

---

## Feature Gating and Permissions

Access to specific components (like the FIRE Calculator or advanced allocations) is controlled by the user's `SubscriptionType`.

```mermaid
graph LR
    subgraph "Subscription State"
        User["User Object"]
        Sub["subscription.type"]
    end

    subgraph "Feature Gating"
        Basic["Basic Tier"]
        Premium["Premium Tier"]
    end

    subgraph "UI Access"
        LimitUI["Limited Transactions/Summary"]
        FullUI["FIRE Calc, Benchmarks, API Keys"]
    end

    User --> Sub
    Sub -- "Basic" --> Basic
    Sub -- "Premium" --> Premium
    
    Basic --> LimitUI
    Premium --> FullUI
```

**Sources:**
*   [apps/client/src/app/pages/pricing/pricing-page.html:121-148]()
*   [apps/api/src/app/subscription/subscription.service.ts:190-196]()
*   [apps/client/src/app/components/user-account-membership/user-account-membership.html:12-23]()

---

