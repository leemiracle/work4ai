<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 8 Integrations, Billing & Platform Services · fetched 2026-11-19 -->

# Integrations, Billing & Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/assets_serving.py](backend/api/assets_serving.py)
- [backend/api/subscription/routes/plans.py](backend/api/subscription/routes/plans.py)
- [backend/services/integrations/bing_oauth.py](backend/services/integrations/bing_oauth.py)
- [backend/services/integrations/oauth_provider_base.py](backend/services/integrations/oauth_provider_base.py)
- [backend/services/integrations/wix_oauth.py](backend/services/integrations/wix_oauth.py)
- [backend/services/integrations/wordpress_oauth.py](backend/services/integrations/wordpress_oauth.py)
- [backend/services/oauth_token_monitoring_service.py](backend/services/oauth_token_monitoring_service.py)
- [backend/services/scheduler/executors/oauth_token_monitoring_executor.py](backend/services/scheduler/executors/oauth_token_monitoring_executor.py)
- [backend/services/subscription/pricing_service.py](backend/services/subscription/pricing_service.py)
- [backend/services/subscription/usage_tracking_service.py](backend/services/subscription/usage_tracking_service.py)
- [backend/tests/test_linkedin_oauth.py](backend/tests/test_linkedin_oauth.py)
- [backend/tests/test_oauth_token_monitoring_service.py](backend/tests/test_oauth_token_monitoring_service.py)
- [docs/cs4-oauth-base-class.md](docs/cs4-oauth-base-class.md)
- [frontend/src/components/shared/UsageDashboard.tsx](frontend/src/components/shared/UsageDashboard.tsx)
- [frontend/src/contexts/SubscriptionContext.tsx](frontend/src/contexts/SubscriptionContext.tsx)
- [frontend/src/hooks/useSubscriptionGuard.ts](frontend/src/hooks/useSubscriptionGuard.ts)
- [frontend/src/services/billingService.ts](frontend/src/services/billingService.ts)
- [frontend/src/types/billing.ts](frontend/src/types/billing.ts)

</details>



This page serves as a high-level overview of ALwrity's external platform integrations, OAuth authentication workflows, publishing targets, and subscription/billing services. As a parent page, it summarizes core architectural patterns and delegates deep technical specifics to dedicated child pages.

Sources: `backend/services/subscription/pricing_service.py:1-25`, `backend/services/oauth_token_monitoring_service.py:1-25`

---

## 8.1 OAuth & Publishing Integrations

ALwrity connects to various external platforms for publishing content and retrieving SEO analytics (such as Google Search Console, Bing Webmaster Tools, WordPress, Wix, YouTube, and LinkedIn). 

Core authentication logic is centralized around `OAuthProviderBase` [backend/services/integrations/oauth_provider_base.py](), which provides token encryption (via Fernet), automatic plaintext migration, and database persistence helpers. Individual platform services—such as `WixOAuthService` [backend/services/integrations/wix_oauth.py](), `WordPressOAuthService` [backend/services/integrations/wordpress_oauth.py](), and `BingOAuthService` [backend/services/integrations/bing_oauth.py]()—implement platform-specific authorization URLs, PKCE verification, and callback handlers.

Background validation of connected accounts is handled by `oauth_token_monitoring_service.py` [backend/services/oauth_token_monitoring_service.py](), which runs per-platform checks (`_check_gsc`, `_check_bing`, `_check_wordpress`, `_check_wix`, `_check_youtube`, `_check_linkedin`) to maintain active connection states.

For comprehensive details on OAuth provider implementations, token encryption, and publisher pipelines, see [OAuth & Publishing Integrations](#8.1).

```mermaid
graph TD
    subcode[Code Entity Space]
    A["OAuthProviderBase"] --> B["WixOAuthService"]
    A --> C["WordPressOAuthService"]
    A --> D["BingOAuthService"]
    E["oauth_token_monitoring_service.py"] --> F["_check_gsc"]
    E --> G["_check_bing"]
    E --> H["_check_wordpress"]
    E --> I["_check_wix"]
```
Sources: `backend/services/integrations/oauth_provider_base.py:1-30`, `backend/services/integrations/wix_oauth.py:16-35`, `backend/services/integrations/wordpress_oauth.py:18-35`, `backend/services/oauth_token_monitoring_service.py:105-112`

---

## 8.2 Subscription, Usage Tracking & Billing

Platform monetization, API quota enforcement, and tier-based feature gating are controlled by the subscription and billing subsystem. 

Pricing structures and plan tier limits (Free, Basic, Pro, Enterprise) are defined in `PricingService` [backend/services/subscription/pricing_service.py]() and mapped to database models (`SubscriptionPlan`, `UserSubscription`, `APIProviderPricing`). Runtime consumption and cost aggregation are monitored by `UsageTrackingService` [backend/services/subscription/usage_tracking_service.py](), which records provider calls, token counts, and calculates billing periods.

On the frontend, user subscription status is managed globally through `SubscriptionContext` [frontend/src/contexts/SubscriptionContext.tsx](), enforcing feature access via hooks like `useSubscriptionGuard` [frontend/src/hooks/useSubscriptionGuard.ts](). Billing API communications are coordinated by `billingService.ts` [frontend/src/services/billingService.ts]().

For detailed information on Stripe checkout integrations, quota validation middleware, usage dashboards, and pricing tiers, see [Subscription, Usage Tracking & Billing](#8.2).

```mermaid
graph TD
    subcode2[Code Entity Space]
    A2["PricingService"] --> B2["SubscriptionPlan"]
    A2 --> C2["UserSubscription"]
    D2["UsageTrackingService"] --> E2["APIUsageLog"]
    D2 --> F2["UsageSummary"]
    G2["SubscriptionContext.tsx"] --> H2["billingService.ts"]
```
Sources: `backend/services/subscription/pricing_service.py:137-145`, `backend/services/subscription/usage_tracking_service.py:56-65`, `frontend/src/contexts/SubscriptionContext.tsx:66-85`, `frontend/src/services/billingService.ts:39-46`

---

