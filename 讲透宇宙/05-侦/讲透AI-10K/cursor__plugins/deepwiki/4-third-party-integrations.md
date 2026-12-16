<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · page 4 Third-Party Integrations · fetched 2026-11-19 -->

# Third-Party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [README.md](README.md)
- [third_party/finance/.cursor-plugin/plugin.json](third_party/finance/.cursor-plugin/plugin.json)
- [third_party/finance/CHANGELOG.md](third_party/finance/CHANGELOG.md)
- [third_party/finance/README.md](third_party/finance/README.md)
- [third_party/finance/assets/logo.svg](third_party/finance/assets/logo.svg)
- [third_party/finance/mcp.json](third_party/finance/mcp.json)
- [third_party/sharepoint/.cursor-plugin/plugin.json](third_party/sharepoint/.cursor-plugin/plugin.json)
- [third_party/sharepoint/CHANGELOG.md](third_party/sharepoint/CHANGELOG.md)
- [third_party/sharepoint/LICENSE](third_party/sharepoint/LICENSE)
- [third_party/sharepoint/README.md](third_party/sharepoint/README.md)
- [third_party/sharepoint/assets/logo.svg](third_party/sharepoint/assets/logo.svg)
- [third_party/sharepoint/mcp.json](third_party/sharepoint/mcp.json)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)

</details>



This page catalogs the 100+ third-party Model Context Protocol (MCP) integrations available in the Cursor marketplace [.cursor-plugin/marketplace.json:97-185](), [README.md:26-54](). These plugins extend Cursor, Grok Bot, and Sand agents with capabilities spanning productivity tools, CRM systems, financial services, commerce, and web automation. 

As a PARENT page, this document provides a high-level overview of architecture patterns, authentication models, client version gating, and installation workflows. For detailed documentation on specific tools, refer to the child pages listed below.

- [Productivity and Developer Tool Integrations](#4.1) — Gmail, Google Drive, Google Calendar, Google Docs/Sheets/Slides, GitHub, and Playwright.
- [CRM, Sales, and Revenue Intelligence Integrations](#4.2) — Salesforce, Salesforce Headless 360, Gong, HubSpot, Intercom, Outreach, Amplemarket, Clay, Attio, Hunter, HighLevel, Zoho CRM, and Zoho Desk.
- [HR, Recruiting, Payroll, and Workforce Integrations](#4.3) — Ashby, Workable, Greenhouse, Workday, Upwork, Juicebox, Rippling, and Gusto.
- [Finance, Travel, and Legal Integrations](#4.4) — Navan, Docusign, Brex, Mercury, Xero, QuickBooks Online, Zoho Books, Business Central, Square, OnePay, Stable, and Grok Finance.
- [Marketing, Email, Forms, and Advertising Integrations](#4.5) — Klaviyo, Customer.io, MailerLite, Brevo, Beehiiv, Buffer, Typeform, Jotform, X Ads, Google Ads, Meta Ads, and TikTok for Business.
- [SEO, Analytics, and Domain Integrations](#4.6) — Semrush, Ahrefs, Similarweb, Profound, Meltwater, GoDaddy, PostHog, and Statsig.
- [Meeting, Transcription, and Communication Integrations](#4.7) — X (social graph MCP, encrypted DMs), Zoom, Microsoft Teams, Circleback, Fathom, Fireflies, Plaud, Otter.ai, Lark/Feishu, RingCentral, and WhatsApp Business.
- [Knowledge, Notes, and Document Integrations](#4.8) — Guru, Readwise, Mem, Craft, Coda, SharePoint, and Microsoft 365 suite.
- [Project Management, Scheduling, and IT Service Integrations](#4.9) — Todoist, Trello, Calendly, Smartsheet, Wrike, Jobber, ServiceNow, and Vanta.
- [Market Data, Warehouse, and Visual Content Integrations](#4.10) — Interactive Brokers, S&P Global, Daloopa, PitchBook, Google Cloud BigQuery, Databricks Genie One, Power BI, Excalidraw, Gamma, and Framer.
- [Payments, Crypto, and Brokerage Integrations](#4.11) — x-money, eToro Trading, Coinbase, Robinhood, Webull, Questrade, and Finary.
- [Commerce, Networking, and Web Automation Integrations](#4.12) — Shopify Store, Gopuff, TinyFish, and Tailscale.

Sources: [.cursor-plugin/marketplace.json:1-185](), [README.md:1-54]()

---

## Architecture and Authentication Patterns

Third-party integrations are structured as standalone directories under `third_party/`, each containing a `.cursor-plugin/plugin.json` manifest and an optional `mcp.json` or backend transport configuration [README.md:3](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38](), [third_party/finance/.cursor-plugin/plugin.json:1-37]().

### MCP Connection Patterns

1. **Remote MCP (HTTP / Streamable HTTP)**: Most integrations point to a vendor-hosted or gateway-hosted transport URL. For instance, the Grok Finance connector points to `https://connectors-gateway.grok.com/gateway/v1/finance/mcp` [third_party/finance/CHANGELOG.md:14-17](), and SharePoint points to `https://api.cursor.com/rest-mcp/sharepoint/mcp` [third_party/sharepoint/README.md:21-30]().
2. **Server Placement Semantics (`placement: "server"`)**: Used when OAuth handshakes, credentials, and tool executions are fully managed by the backend rather than the client instance [third_party/tailscale/README.md:13-16]().
3. **Local Stdio & Tailnet Sinks**: Specialized tools (such as Tailscale) connect agents to private tailnets via backend routing without packaging local `mcp.json` files [third_party/tailscale/README.md:13-16]().

### Authentication Models

Authentication varies depending on transactional sensitivity and platform requirements:
* **Managed OAuth & PKCE**: Used for user accounts (e.g., Microsoft Entra ID OAuth for SharePoint requesting delegated scopes like `Sites.Read.All`) [third_party/sharepoint/README.md:32-34]().
* **Backend-Handled Auth**: Used by integrations like Grok Finance where credentials and Plaid links are attached securely by the backend upon user linking at `grok.com` [third_party/finance/README.md:25]().
* **Personal Access Tokens (PAT) & Variables**: Configured via environment variables and client settings.

Diagram: Marketplace Registry to Plugin Manifest Entity Mapping

```mermaid
graph TD
    MarketplaceJson[".cursor-plugin/marketplace.json"] --> FinanceManifest["third_party/finance/.cursor-plugin/plugin.json"]
    MarketplaceJson --> TailscaleManifest["third_party/tailscale/.cursor-plugin/plugin.json"]
    MarketplaceJson --> SharePointManifest["third_party/sharepoint/.cursor-plugin/plugin.json"]
    
    FinanceManifest --> FinanceMcp["third_party/finance/mcp.json"]
    TailscaleManifest --> TailscaleSkill["third_party/tailscale/skills/tailscale-setup/SKILL.md"]
    SharePointManifest --> SharePointMcp["third_party/sharepoint/mcp.json"]
    
    FinanceMcp --> GatewayEndpoint["https://connectors-gateway.grok.com/gateway/v1/finance/mcp"]
    SharePointMcp --> RestEndpoint["https://api.cursor.com/rest-mcp/sharepoint/mcp"]
```
Sources: [.cursor-plugin/marketplace.json:1-185](), [third_party/finance/.cursor-plugin/plugin.json:1-37](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38](), [third_party/sharepoint/.cursor-plugin/plugin.json:1-34](), [third_party/finance/mcp.json:1-8](), [third_party/sharepoint/mcp.json:1-8]()

---

## Client Version Gating and Compatibility

Third-party plugins define client compatibility constraints inside their `plugin.json` manifests using the `minClientVersions` object [third_party/tailscale/.cursor-plugin/plugin.json:5-9](), [third_party/finance/.cursor-plugin/plugin.json:5-9](), [third_party/sharepoint/.cursor-plugin/plugin.json:5-8](). 

- **Cursor vs. Grok Bot / Sand Gating**: Certain integrations are restricted to specific runtime environments. For example, financial and networking connectors (`finance`, `tailscale`) set `"cursor": "never"` while requiring specific `grokbot` and `sand` versions (e.g., `0.49.0`) [third_party/tailscale/.cursor-plugin/plugin.json:5-9](), [third_party/finance/.cursor-plugin/plugin.json:5-9](). Conversely, office tools like SharePoint enforce minimum Cursor versions (e.g., `3.19.0`) [third_party/sharepoint/.cursor-plugin/plugin.json:5-8]().
- **Client Enforcement**: The marketplace indexing and client loading pipeline inspects these bounds to prevent unsupported plugins from being installed or rendered in incompatible chat environments.

Diagram: Client Gating and Routing Flow

```mermaid
graph LR
    PluginJson["plugin.json minClientVersions"] --> CheckCursor{"Cursor Client Version Check"}
    PluginJson --> CheckGrok{"Grok Bot / Sand Version Check"}
    
    CheckCursor -->|cursor: never| BlockCursor["Block in Cursor Client"]
    CheckCursor -->|cursor: >=3.19.0| AllowCursor["Allow SharePoint / Productivity Plugins"]
    
    CheckGrok -->|grokbot: >=0.49.0| AllowGrok["Allow Finance & Tailscale Plugins"]
```
Sources: [third_party/tailscale/.cursor-plugin/plugin.json:5-9](), [third_party/finance/.cursor-plugin/plugin.json:5-9](), [third_party/sharepoint/.cursor-plugin/plugin.json:5-8]()

---

## Marketplace Integration Categories

The marketplace organizes its 100+ third-party integrations into twelve functional categories [.cursor-plugin/marketplace.json:97-185](), [README.md:26-54](). Each category represents a domain-specific set of agent capabilities and MCP servers.

| Category | Summary & Child Page Reference |
| :--- | :--- |
| **Productivity & Developer Tools** | Gmail, Google Drive, Google Calendar, Google Docs/Sheets/Slides, GitHub, and Playwright. For details, see [Productivity and Developer Tool Integrations](#4.1). |
| **CRM & Sales** | Salesforce, Salesforce Headless 360, Gong, HubSpot, Intercom, Outreach, Amplemarket, Clay, Attio, Hunter, HighLevel, Zoho CRM, and Zoho Desk. For details, see [CRM, Sales, and Revenue Intelligence Integrations](#4.2). |
| **HR & Recruiting** | Ashby, Workable, Greenhouse, Workday, Upwork, Juicebox, Rippling, and Gusto. For details, see [HR, Recruiting, Payroll, and Workforce Integrations](#4.3). |
| **Finance, Travel & Legal** | Navan, Docusign, Brex, Mercury, Xero, QuickBooks Online, Zoho Books, Business Central, Square, OnePay, Stable, and Grok Finance. For details, see [Finance, Travel, and Legal Integrations](#4.4). |
| **Marketing & Forms** | Klaviyo, Customer.io, MailerLite, Brevo, Beehiiv, Buffer, Typeform, Jotform, X Ads, Google Ads, Meta Ads, and TikTok for Business. For details, see [Marketing, Email, Forms, and Advertising Integrations](#4.5). |
| **SEO & Analytics** | Semrush, Ahrefs, Similarweb, Profound, Meltwater, GoDaddy, PostHog, and Statsig. For details, see [SEO, Analytics, and Domain Integrations](#4.6). |
| **Meetings & Communications** | X (social graph MCP, encrypted DMs), Zoom, Microsoft Teams, Circleback, Fathom, Fireflies, Plaud, Otter.ai, Lark/Feishu, RingCentral, and WhatsApp Business. For details, see [Meeting, Transcription, and Communication Integrations](#4.7). |
| **Knowledge & Documents** | Guru, Readwise, Mem, Craft, Coda, SharePoint, and Microsoft 365 suite. For details, see [Knowledge, Notes, and Document Integrations](#4.8). |
| **Project Management** | Todoist, Trello, Calendly, Smartsheet, Wrike, Jobber, ServiceNow, and Vanta. For details, see [Project Management, Scheduling, and IT Service Integrations](#4.9). |
| **Market Data & Visuals** | Interactive Brokers, S&P Global, Daloopa, PitchBook, Google Cloud BigQuery, Databricks Genie One, Power BI, Excalidraw, Gamma, and Framer. For details, see [Market Data, Warehouse, and Visual Content Integrations](#4.10). |
| **Payments & Brokerage** | x-money, eToro Trading, Coinbase, Robinhood, Webull, Questrade, and Finary. For details, see [Payments, Crypto, and Brokerage Integrations](#4.11). |
| **Commerce & Web Automation** | Shopify Store (with `shopify.mdc` rules), Gopuff, TinyFish, and Tailscale. For details, see [Commerce, Networking, and Web Automation Integrations](#4.12). |

Sources: [.cursor-plugin/marketplace.json:97-185](), [README.md:26-54]()

---

## Installation and Configuration

Installing and configuring third-party plugins follows a standardized workflow across supported clients:

1. **Discovery**: Plugins are indexed centrally via `.cursor-plugin/marketplace.json` [.cursor-plugin/marketplace.json:1-185]() and displayed in the marketplace UI.
2. **Credential Setup**: For token-based or OAuth-backed integrations (such as Microsoft Entra ID for SharePoint or Tailscale device authentication), users complete authentication via client settings or hosted browser consent flows [third_party/sharepoint/README.md:11-35](), [third_party/tailscale/README.md:17-23]().
3. **Agent Utilization**: Once installed and authenticated, agents automatically load declared `mcpServers` configurations and associated skill guidance files (such as `third_party/tailscale/skills/tailscale-setup/SKILL.md`) to securely interact with external APIs [third_party/tailscale/skills/tailscale-setup/SKILL.md:1-54]().

Sources: [.cursor-plugin/marketplace.json:1-185](), [third_party/sharepoint/README.md:11-35](), [third_party/tailscale/README.md:17-23](), [third_party/tailscale/skills/tailscale-setup/SKILL.md:1-54]()

---

