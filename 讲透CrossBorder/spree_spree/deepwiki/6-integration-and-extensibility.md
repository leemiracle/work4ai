<!-- source: DeepWiki mcp.deepwiki.com · repo spree/spree · page 6 Integration and Extensibility · fetched 2026-11-17 -->

# Integration and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/core-concepts/addresses.mdx](docs/developer/core-concepts/addresses.mdx)
- [docs/developer/core-concepts/events.mdx](docs/developer/core-concepts/events.mdx)
- [docs/developer/core-concepts/webhooks.mdx](docs/developer/core-concepts/webhooks.mdx)
- [docs/developer/customization/configuration.mdx](docs/developer/customization/configuration.mdx)
- [docs/developer/customization/quickstart.mdx](docs/developer/customization/quickstart.mdx)
- [docs/developer/dashboard/plugins/scaffolding.mdx](docs/developer/dashboard/plugins/scaffolding.mdx)
- [docs/developer/tutorial/events.mdx](docs/developer/tutorial/events.mdx)
- [docs/images/integrations/google-tag-manager/1.integrations_tab.png](docs/images/integrations/google-tag-manager/1.integrations_tab.png)
- [docs/images/integrations/google-tag-manager/2.gtm_form.png](docs/images/integrations/google-tag-manager/2.gtm_form.png)
- [docs/images/integrations/google-tag-manager/3.gtm_id.png](docs/images/integrations/google-tag-manager/3.gtm_id.png)
- [docs/images/integrations/logos/Spree-Admin-SSO.png](docs/images/integrations/logos/Spree-Admin-SSO.png)
- [docs/images/integrations/logos/Spree-Social-Login.png](docs/images/integrations/logos/Spree-Social-Login.png)
- [docs/images/integrations/logos/google_tag_manager.png](docs/images/integrations/logos/google_tag_manager.png)
- [docs/images/integrations/logos/razorpay.png](docs/images/integrations/logos/razorpay.png)
- [docs/images/integrations/meilisearch/logo.svg](docs/images/integrations/meilisearch/logo.svg)
- [docs/integrations/analytics/google-analytics.mdx](docs/integrations/analytics/google-analytics.mdx)
- [docs/integrations/analytics/google-tag-manager.mdx](docs/integrations/analytics/google-tag-manager.mdx)
- [docs/integrations/integrations.mdx](docs/integrations/integrations.mdx)
- [docs/integrations/marketing/klaviyo.mdx](docs/integrations/marketing/klaviyo.mdx)
- [docs/integrations/payments/adyen.mdx](docs/integrations/payments/adyen.mdx)
- [docs/integrations/payments/paypal.mdx](docs/integrations/payments/paypal.mdx)
- [docs/integrations/payments/razorpay.mdx](docs/integrations/payments/razorpay.mdx)
- [docs/integrations/payments/stripe.mdx](docs/integrations/payments/stripe.mdx)
- [docs/integrations/search/meilisearch.mdx](docs/integrations/search/meilisearch.mdx)
- [docs/integrations/tax/avalara.mdx](docs/integrations/tax/avalara.mdx)
- [packages/cli/src/commands/add-extension.ts](packages/cli/src/commands/add-extension.ts)
- [packages/cli/src/commands/plugin.ts](packages/cli/src/commands/plugin.ts)
- [packages/cli/src/lib/extensions.ts](packages/cli/src/lib/extensions.ts)
- [packages/dashboard/e2e/webhooks.spec.ts](packages/dashboard/e2e/webhooks.spec.ts)
- [packages/dashboard/src/components/spree/webhook-endpoint-form.tsx](packages/dashboard/src/components/spree/webhook-endpoint-form.tsx)
- [packages/dashboard/src/hooks/use-webhook-endpoints.ts](packages/dashboard/src/hooks/use-webhook-endpoints.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/webhooks/$webhookEndpointId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/webhooks/$webhookEndpointId.tsx)
- [spree/api/app/controllers/spree/api/v3/admin/webhook_endpoints_controller.rb](spree/api/app/controllers/spree/api/v3/admin/webhook_endpoints_controller.rb)
- [spree/api/app/jobs/spree/webhook_delivery_job.rb](spree/api/app/jobs/spree/webhook_delivery_job.rb)
- [spree/api/app/services/spree/webhooks/deliver_webhook.rb](spree/api/app/services/spree/webhooks/deliver_webhook.rb)
- [spree/api/app/subscribers/spree/webhook_event_subscriber.rb](spree/api/app/subscribers/spree/webhook_event_subscriber.rb)
- [spree/api/lib/spree/api/configuration.rb](spree/api/lib/spree/api/configuration.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/webhook_endpoints_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/webhook_endpoints_controller_spec.rb)
- [spree/api/spec/jobs/spree/webhook_delivery_job_spec.rb](spree/api/spec/jobs/spree/webhook_delivery_job_spec.rb)
- [spree/api/spec/lib/spree/api/configuration_spec.rb](spree/api/spec/lib/spree/api/configuration_spec.rb)
- [spree/api/spec/services/spree/webhooks/deliver_webhook_spec.rb](spree/api/spec/services/spree/webhooks/deliver_webhook_spec.rb)
- [spree/api/spec/subscribers/spree/webhook_event_subscriber_spec.rb](spree/api/spec/subscribers/spree/webhook_event_subscriber_spec.rb)
- [spree/core/app/jobs/spree/exports/generate_job.rb](spree/core/app/jobs/spree/exports/generate_job.rb)
- [spree/core/app/jobs/spree/search_provider/index_job.rb](spree/core/app/jobs/spree/search_provider/index_job.rb)
- [spree/core/app/jobs/spree/search_provider/remove_job.rb](spree/core/app/jobs/spree/search_provider/remove_job.rb)
- [spree/core/app/models/spree/webhook_endpoint.rb](spree/core/app/models/spree/webhook_endpoint.rb)
- [spree/core/spec/models/spree/webhook_endpoint_spec.rb](spree/core/spec/models/spree/webhook_endpoint_spec.rb)

</details>



Spree is designed as an API-first, event-driven platform prioritizing modularity, clean integration patterns, and robust extensibility. This page provides a high-level overview of how Spree communicates internally via events and externally via webhooks, connects with native providers, manages search and filtering, handles emails and reporting, and empowers developers to build custom extensions.

For detailed documentation, refer to the child pages linked throughout this overview.

## Events and Webhooks

Spree utilizes a central event system for internal communication and asynchronous notification delivery [docs/developer/core-concepts/events.mdx:6-27](). The internal event bus abstracts `ActiveSupport::Notifications` to handle in-app subscribers (`Spree::Subscriber`), while the Webhooks system (Webhooks 2.0) pushes real-time HTTP POST notifications to external endpoints with HMAC-SHA256 signature verification [docs/developer/core-concepts/webhooks.mdx:6-16]().

```mermaid
flowchart TD
    subgraph "Code Entity Space: Spree::Events & Webhooks"
        Pub["Spree::Event.publish / Spree::Publishable"]
        Sub["Spree::Subscriber"]
        Wp["Spree::WebhookEndpoint"]
        Job["Spree::WebhookDeliveryJob"]
        Deliv["Spree::Webhooks::DeliverWebhook"]
    end

    subgraph "Natural Language Space"
        Action["Domain Action Occurs"]
        Internal["In-App Processing"]
        External["External HTTP Delivery"]
    end

    Action --> Pub
    Pub --> Internal
    Internal --> Sub
    Pub --> Wp
    Wp --> Job
    Job --> Deliv
```

For details, see [Events and Webhooks](#6.1).

Sources: [docs/developer/core-concepts/events.mdx:6-27](), [docs/developer/core-concepts/webhooks.mdx:6-16](), [spree/core/app/models/spree/webhook_endpoint.rb:7-25]()

## Native Integrations and Providers

Spree features a catalog of native integrations and a provider contract pattern under `spree/providers` to handle payments, shipping, tax, search, analytics, and marketing without core code pollution [docs/integrations/integrations.mdx:1-98](). Supported integrations include payment gateways like Stripe, Adyen, PayPal, and Razorpay [docs/integrations/integrations.mdx:7-22](), shipping providers like EasyPost [docs/integrations/integrations.mdx:34-40](), tax engines like Avalara [docs/integrations/integrations.mdx:42-48](), search engines like Meilisearch [docs/integrations/integrations.mdx:50-56](), and marketing tools like Klaviyo [docs/integrations/marketing/klaviyo.mdx:4-10]() and Google Analytics / Tag Manager [docs/integrations/analytics/google-tag-manager.mdx:4-10]().

```mermaid
flowchart LR
    subgraph "Code Entity Space: spree/providers"
        Base["Spree::Provider Contract"]
        Stripe["SpreeStripe::Gateway"]
        EasyPost["SpreeEasyPost::FulfillmentProvider"]
        Avalara["SpreeAvalara::TaxProvider"]
        Meili["SpreeMeilisearch::SearchProvider"]
    end

    subgraph "Natural Language Space"
        Pay["Payment Processing"]
        Ship["Live Shipping Rates"]
        Tax["Real-time Tax Calc"]
        Srch["Fast Catalog Search"]
    end

    Base --> Stripe & EasyPost & Avalara & Meili
    Stripe --> Pay
    EasyPost --> Ship
    Avalara --> Tax
    Meili --> Srch
```

For details, see [Native Integrations and Providers](#6.2).

Sources: [docs/integrations/integrations.mdx:1-98](), [docs/integrations/payments/stripe.mdx:1-12](), [docs/integrations/marketing/klaviyo.mdx:1-12]()

## Search and Filtering

Spree provides a pluggable `SearchProvider` abstraction supporting both relational database queries and high-performance search engines like Meilisearch [docs/developer/customization/quickstart.mdx:140-153](). Product presenters manage indexing, while the `FiltersAggregator` handles disjunctive faceting, typed filters, and custom field schemas across storefronts and the admin dashboard.

For details, see [Search and Filtering](#6.3).

Sources: [docs/developer/customization/quickstart.mdx:140-153]()

## Creating Extensions and Customization

Spree is designed for extensibility without core forking [docs/developer/customization/quickstart.mdx:7-11](). Developers can use decorators (`Module.prepend`), dependency overrides via `Spree::Dependencies`, workflow hooks, extension generators (`spree plugin new`), and template customization to tailor business logic, checkout flows, APIs, permissions, and SDK wrappers [packages/cli/src/commands/plugin.ts:32-66]().

```mermaid
flowchart TD
    subgraph "Code Entity Space: Customization Layers"
        Dec["Decorators (Module.prepend)"]
        Inj["Dependency Injection (Spree::Dependencies)"]
        Hook["Workflow Hooks (Spree.hooks)"]
        Cli["CLI Scaffold (spree plugin new)"]
    end

    subgraph "Natural Language Space"
        Mod["Model & Association Overrides"]
        Srv["Service Replacement"]
        Flow["Checkout & Action Interception"]
        Pkg["Extension Distribution"]
    end

    Dec -.-> Mod
    Inj -.-> Srv
    Hook -.-> Flow
    Cli -.-> Pkg
```

For details, see [Creating Extensions and Customization](#6.4).

Sources: [packages/cli/src/commands/plugin.ts:32-66](), [docs/developer/customization/quickstart.mdx:7-83]()

## Emails and Templates

Transactional communications in Spree are handled by dedicated mailers covering base templates, admin users, invitations, orders, and newsletters. A dedicated email template editor supports drafts, publications, revisions, template resolution, rendering engines, a preview service, and dynamic email variables.

For details, see [Emails and Templates](#6.5).

Sources: [docs/integrations/integrations.mdx:58-78]()

## Reporting and Analytics

Spree features a semantic reporting layer comprising a vocabulary registry, schema definitions, query adapters, saved reports, and dashboard metrics endpoints. This structure allows operators to query commerce data and extend reporting metrics cleanly.

For details, see [Reporting and Analytics](#6.6).

Sources: [docs/integrations/integrations.mdx:80-89]()

---

