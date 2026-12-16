<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · page 5 CLI Tools & Integrations Reference · fetched 2026-11-19 -->

# CLI Tools & Integrations Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [partners.json](partners.json)
- [tests/clis/firecrawl-crawl-inspection.test.cjs](tests/clis/firecrawl-crawl-inspection.test.cjs)
- [tools/REGISTRY.md](tools/REGISTRY.md)
- [tools/clis/README.md](tools/clis/README.md)
- [tools/clis/firecrawl.js](tools/clis/firecrawl.js)
- [tools/integrations/clearbit.md](tools/integrations/clearbit.md)
- [tools/integrations/converly.md](tools/integrations/converly.md)
- [tools/integrations/firecrawl.md](tools/integrations/firecrawl.md)
- [tools/integrations/gong.md](tools/integrations/gong.md)
- [tools/integrations/omnia.md](tools/integrations/omnia.md)
- [tools/integrations/rb2b.md](tools/integrations/rb2b.md)
- [tools/integrations/rowbound.md](tools/integrations/rowbound.md)
- [tools/integrations/scrapecreators.md](tools/integrations/scrapecreators.md)

</details>



This page serves as a central hub for the `tools/` directory, which contains over 60 zero-dependency CLI tools, more than 100 integration guides, the `REGISTRY.md` for tool discovery, and details about the Verified Partner program. These tools and integrations form the **Tools Layer** of the repository's three-tier architecture, enabling AI agents and users to interact programmatically with a wide array of marketing platforms.

This page provides a high-level overview of the tools ecosystem. For in-depth technical details on specific aspects, please refer to the linked child pages.

## CLI Tools Overview

The CLI tools are designed for maximum portability and ease of use. Each tool is a standalone Node.js script (Node 18+) with no external dependencies, meaning no `npm install` is required. They can be executed directly or symlinked into your system's PATH for global access [tools/clis/README.md:3-5](). All CLIs follow a consistent command pattern (`{tool} <resource> <action> [options]`) and output JSON to stdout for easy scripting and piping [tools/clis/README.md:117-148]().

A core feature across all CLIs is the `--dry-run` flag, which allows users to preview the API request payload (with masked credentials) without actually sending it [tools/clis/README.md:98](). Authentication for all tools is handled via environment variables, ensuring that API keys and secrets are never hardcoded [tools/clis/README.md:35-37]().

For a detailed explanation of the shared CLI architecture, including the `parseArgs` utility, the `api()` helper function, the main dispatcher logic, and timeout mechanisms, see [CLI Tools Overview](#5.1).

**Diagram: CLI Tool Execution Flow**

```mermaid
graph TD
    USER_OR_AGENT["User or AI Agent"]
    CLI_INVOCATION["CLI Invocation<br/>e.g., `ahrefs backlinks list --target example.com`"]
    
    CLI_SCRIPT["tools/clis/tool.js<br/>(e.g., ahrefs.js)"]
    
    ENV_VARS["Environment Variables<br/>(e.g., AHREFS_API_KEY)"]
    
    PARSE_ARGS["parseArgs()<br/>(tools/clis/firecrawl.js:43-62)"]
    
    ARGS_OBJECT["Parsed Arguments<br/>{ _: ['backlinks', 'list'], target: 'example.com' }"]
    
    MAIN_DISPATCHER["main() function<br/>(tools/clis/firecrawl.js:71-163)"]
    
    API_HELPER["api() function<br/>(tools/clis/firecrawl.js:23-41)"]
    
    DRY_RUN_CHECK["--dry-run flag?<br/>(tools/clis/firecrawl.js:24)"]
    
    HTTP_REQUEST["fetch() API Call"]
    
    EXTERNAL_API["External Marketing Platform API<br/>(e.g., Ahrefs API)"]
    
    JSON_OUTPUT["JSON Output to stdout"]
    
    USER_OR_AGENT --> CLI_INVOCATION
    CLI_INVOCATION --> CLI_SCRIPT
    CLI_SCRIPT --> ENV_VARS
    CLI_SCRIPT --> PARSE_ARGS
    PARSE_ARGS --> ARGS_OBJECT
    ARGS_OBJECT --> MAIN_DISPATCHER
    MAIN_DISPATCHER --> API_HELPER
    API_HELPER --> DRY_RUN_CHECK
    DRY_RUN_CHECK -- "Yes" --> JSON_OUTPUT
    DRY_RUN_CHECK -- "No" --> HTTP_REQUEST
    HTTP_REQUEST --> EXTERNAL_API
    EXTERNAL_API --> JSON_OUTPUT
```
Sources: [tools/clis/README.md:3-5](), [tools/clis/README.md:117-148](), [tools/clis/README.md:98](), [tools/clis/README.md:35-37](), [tools/clis/firecrawl.js:23-41](), [tools/clis/firecrawl.js:43-62](), [tools/clis/firecrawl.js:71-163]()

## Tool Registry & Verified Partners

The `tools/REGISTRY.md` file serves as the canonical index for all integrated tools, detailing their categories, available integration methods (API, MCP, CLI, SDK), and links to their respective integration guides [tools/REGISTRY.md:38-41](). This registry is crucial for AI agents to discover tool capabilities.

The repository also features a **Verified Partner program**, which highlights tools whose makers financially support Marketing Skills. These partners are marked with a "◆" symbol in the registry and their integration guides [tools/REGISTRY.md:20-21](). The `partners.json` file is the single source of truth for partner data, which is then used to regenerate sections of `REGISTRY.md` and `PARTNERS.md` via `scripts/sync-partners.mjs` [partners.json:2-3](). The partner program adheres to strict disclosure policies, ensuring that partner status never biases tool recommendations [tools/REGISTRY.md:21-22]().

For a comprehensive understanding of the `tools/REGISTRY.md` structure, the `partners.json` schema, the `sync-partners.mjs` regeneration process, the ◆ Verified Partner disclosure policy, and details on specific partner integrations (Converly, Ploy, AIsa, Omnia), see [Tool Registry & Verified Partners](#5.2).

**Diagram: Partner Program Data Flow**

```mermaid
graph TD
    PARTNERS_JSON["partners.json<br/>(Canonical Partner Data)"]
    SYNC_SCRIPT["scripts/sync-partners.mjs<br/>(Regeneration Script)"]
    REGISTRY_MD["tools/REGISTRY.md<br/>(Tool Index & Partner Table)"]
    PARTNERS_MD["tools/PARTNERS.md<br/>(Partner Governance Doc)"]
    INTEGRATION_GUIDES["tools/integrations/*.md<br/>(e.g., omnia.md, converly.md)"]
    
    PARTNERS_JSON --> SYNC_SCRIPT
    SYNC_SCRIPT --> REGISTRY_MD
    SYNC_SCRIPT --> PARTNERS_MD
    REGISTRY_MD --> INTEGRATION_GUIDES
    
    subgraph VerifiedPartners
        CONVERLY["◆ Converly"]
        PLOY["◆ Ploy"]
        AISA["◆ AIsa"]
        OMNIA["◆ Omnia"]
    end
    
    REGISTRY_MD -- "Lists" --> VerifiedPartners
    INTEGRATION_GUIDES -- "Disclosure Header" --> VerifiedPartners
```
Sources: [tools/REGISTRY.md:38-41](), [tools/REGISTRY.md:20-21](), [partners.json:2-3](), [tools/REGISTRY.md:21-22](), [tools/integrations/omnia.md:1-3](), [tools/integrations/converly.md:1-3]()

## Analytics & Product Tools

This category includes CLIs for various analytics and product intelligence platforms. These tools enable programmatic access to event data, user segments, reports, and product usage metrics.

Examples include:
*   `mixpanel.js` for Mixpanel [tools/clis/README.md:158]()
*   `amplitude.js` for Amplitude [tools/clis/README.md:158]()
*   `ga4.js` for Google Analytics 4 [tools/clis/README.md:173]()
*   `segment.js` for Segment [tools/clis/README.md:173]()
*   `plausible.js` for Plausible Analytics [tools/clis/README.md:173]()
*   `adobe-analytics.js` for Adobe Analytics [tools/clis/README.md:155]()
*   `pendo.js` for Pendo [tools/clis/README.md:173]()
*   `hotjar.js` for Hotjar [tools/clis/README.md:173]()
*   `optimizely.js` for Optimizely [tools/clis/README.md:173]()
*   `posthog.js` for PostHog [tools/REGISTRY.md:48]()
*   `supermetrics.js` for Supermetrics [tools/clis/README.md:173]()
*   `coupler.js` for Coupler.io [tools/clis/README.md:167]()

For detailed documentation on each analytics CLI, including authentication, common commands, and use cases, see [Analytics & Product Tools](#5.3).

Sources: [tools/clis/README.md:155-173](), [tools/REGISTRY.md:48]()

## Email, Messaging & Lifecycle Tools

This section covers CLIs for email marketing, transactional messaging, and customer lifecycle management platforms. These tools facilitate sending emails, managing subscribers, triggering campaigns, and interacting with customer communication channels.

Examples include:
*   `resend.js` for Resend [tools/clis/README.md:173]()
*   `sendgrid.js` for SendGrid [tools/clis/README.md:173]()
*   `postmark.js` for Postmark [tools/clis/README.md:173]()
*   `klaviyo.js` for Klaviyo [tools/clis/README.md:173]()
*   `mailchimp.js` for Mailchimp [tools/clis/README.md:173]()
*   `kit.js` for Kit [tools/clis/README.md:173]()
*   `brevo.js` for Brevo (formerly Sendinblue) [tools/clis/README.md:161]()
*   `activecampaign.js` for ActiveCampaign [tools/clis/README.md:154]()
*   `customer-io.js` for Customer.io [tools/clis/README.md:169]()
*   `onesignal.js` for OneSignal [tools/clis/README.md:173]()
*   `intercom.js` for Intercom [tools/clis/README.md:173]()
*   `beehiiv.js` for Beehiiv [tools/clis/README.md:160]()
*   `buffer.js` for Buffer [tools/clis/README.md:162]()

For detailed documentation on each email and messaging CLI, including authentication, common commands, and use cases, see [Email, Messaging & Lifecycle Tools](#5.4).

Sources: [tools/clis/README.md:154-173]()

## Advertising Tools

This category provides CLIs for major digital advertising platforms, enabling programmatic management of campaigns, ad creatives, audiences, and reporting.

Examples include:
*   `google-ads.js` for Google Ads [tools/clis/README.md:173]()
*   `meta-ads.js` for Meta Ads (Facebook/Instagram) [tools/clis/README.md:173]()
*   `linkedin-ads.js` for LinkedIn Ads [tools/clis/README.md:173]()
*   `tiktok-ads.js` for TikTok Ads [tools/clis/README.md:173]()

For detailed documentation on each advertising CLI, including authentication models, query patterns, and reporting capabilities, see [Advertising Tools](#5.5).

Sources: [tools/clis/README.md:173]()

## SEO, Research & Scraping Tools

This section covers CLIs for SEO platforms, web research, and scraping services. These tools assist with keyword research, backlink analysis, site audits, content extraction, and competitive intelligence.

Examples include:
*   `ahrefs.js` for Ahrefs [tools/clis/README.md:156]()
*   `semrush.js` for Semrush [tools/clis/README.md:173]()
*   `google-search-console.js` for Google Search Console [tools/clis/README.md:173]()
*   `dataforseo.js` for DataForSEO [tools/clis/README.md:170]()
*   `keywords-everywhere.js` for Keywords Everywhere [tools/clis/README.md:173]()
*   `similarweb.js` for Similarweb [tools/clis/README.md:173]()
*   `exa.js` for Exa [tools/clis/README.md:173]()
*   `firecrawl.js` for Firecrawl [tools/clis/README.md:173]()
*   `browserbase.js` for Browserbase [tools/clis/README.md:161]()
*   `scrapecreators.js` for ScrapeCreators [tools/integrations/scrapecreators.md:1-12]()
*   `rowbound.js` for Rowbound [tools/REGISTRY.md:65]()

For detailed documentation on each SEO, research, and scraping CLI, including their specific functionalities and ethical scraping guidelines, see [SEO, Research & Scraping Tools](#5.6).

Sources: [tools/clis/README.md:156-173](), [tools/integrations/scrapecreators.md:1-12](), [tools/REGISTRY.md:65]()

## Sales, CRM & Enrichment Tools

This category includes CLIs for sales outreach, CRM platforms, and data enrichment services. These tools support prospecting, lead management, contact enrichment, and sales automation workflows.

Examples include:
*   `outreach.js` for Outreach [tools/clis/README.md:173]()
*   `close.js` for Close CRM [tools/clis/README.md:166]()
*   `apollo.js` for Apollo.io [tools/clis/README.md:159]()
*   `hunter.js` for Hunter.io [tools/clis/README.md:173]()
*   `lemlist.js` for Lemlist [tools/clis/README.md:173]()
*   `snov.js` for Snov.io [tools/clis/README.md:173]()
*   `zoominfo.js` for ZoomInfo [tools/clis/README.md:173]()
*   `clearbit.js` for Clearbit [tools/clis/README.md:165]()
*   `github-prospects.js` for GitHub Prospects [tools/clis/README.md:173]()
*   `salesforce.js` for Salesforce [tools/REGISTRY.md:69]()
*   `clay.js` for Clay [tools/clis/README.md:164]()
*   `gong.js` for Gong [tools/integrations/gong.md:1-13]()
*   `rb2b.js` for RB2B [tools/integrations/rb2b.md:1-12]()

This section also covers patterns for waterfall enrichment, where multiple providers are queried in sequence until a successful result is obtained. For detailed documentation on each sales, CRM, and enrichment CLI, see [Sales, CRM & Enrichment Tools](#5.7).

Sources: [tools/clis/README.md:159-173](), [tools/REGISTRY.md:69](), [tools/integrations/gong.md:1-13](), [tools/integrations/rb2b.md:1-12]()

## Scheduling, Webinars, Reviews & Monetization Tools

This category encompasses CLIs for scheduling platforms, webinar services, customer review sites, and monetization tools. These integrations support booking management, event hosting, reputation management, and revenue operations.

Examples include:
*   `savvycal.js` for SavvyCal [tools/clis/README.md:173]()
*   `calendly.js` for Calendly [tools/clis/README.md:163]()
*   `demio.js` for Demio [tools/clis/README.md:171]()
*   `livestorm.js` for Livestorm [tools/clis/README.md:173]()
*   `typeform.js` for Typeform [tools/clis/README.md:173]()
*   `trustpilot.js` for Trustpilot [tools/clis/README.md:173]()
*   `g2.js` for G2 [tools/clis/README.md:173]()
*   `paddle.js` for Paddle [tools/clis/README.md:173]()
*   `dub.js` for Dub.co [tools/clis/README.md:172]()
*   `rewardful.js` for Rewardful [tools/clis/README.md:173]()
*   `tolt.js` for Tolt [tools/clis/README.md:173]()
*   `partnerstack.js` for PartnerStack [tools/clis/README.md:173]()
*   `mention-me.js` for Mention Me [tools/clis/README.md:173]()
*   `wistia.js` for Wistia [tools/clis/README.md:173]()

For detailed documentation on each scheduling, webinar, reviews, and monetization CLI, see [Scheduling, Webinars, Reviews & Monetization Tools](#5.8).

Sources: [tools/clis/README.md:163-173]()

## Composio, Zapier & MCP Access

This section details the meta-integration layer, which provides access to a vast ecosystem of tools beyond the directly implemented CLIs.

*   **Composio MCP**: The `tools/composio/marketing-tools.md` guide outlines how to set up Composio's Model Context Protocol (MCP) to access over 500 marketing tools. This enables AI agents to interact with complex, OAuth-heavy platforms without needing individual CLI wrappers.
*   **Zapier SDK/Webhook CLI**: The `zapier.js` CLI provides an interface for interacting with Zapier, allowing for the creation and triggering of Zaps, effectively extending automation capabilities to Zapier's 8,000+ app integrations [tools/clis/README.md:173]().
*   **MCP Servers**: Individual integrations may expose their own MCP servers, allowing direct agent interaction. For example, Omnia provides an MCP server for AI search visibility data [tools/integrations/omnia.md:20-21]().

This section also covers the `tools/SETUP.md` guide for initial tool configuration and the AIsa evaluations/coverage map. For comprehensive details on Composio MCP setup, the Zapier integration, and direct MCP access patterns, see [Composio, Zapier & MCP Access](#5.9).

Sources: [tools/clis/README.md:173](), [tools/integrations/omnia.md:20-21]()

---

