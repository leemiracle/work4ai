<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 17 Logfire Platform and Web UI · fetched 2026-11-25 -->

# Logfire Platform and Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/web-ui/explore.md](docs/guides/web-ui/explore.md)
- [docs/guides/web-ui/live.md](docs/guides/web-ui/live.md)
- [docs/guides/web-ui/llms.md](docs/guides/web-ui/llms.md)
- [docs/guides/web-ui/organizations-and-projects.md](docs/guides/web-ui/organizations-and-projects.md)
- [docs/guides/web-ui/services.md](docs/guides/web-ui/services.md)
- [docs/how-to-guides/convert-to-organization.md](docs/how-to-guides/convert-to-organization.md)
- [docs/images/guide/convert-to-org-create-team.png](docs/images/guide/convert-to-org-create-team.png)
- [docs/images/guide/convert-to-org-plan-selection.png](docs/images/guide/convert-to-org-plan-selection.png)
- [docs/images/guide/convert-to-org-rename-personal.png](docs/images/guide/convert-to-org-rename-personal.png)
- [docs/images/logfire-screenshot-usage-chart.png](docs/images/logfire-screenshot-usage-chart.png)
- [docs/logfire-costs.md](docs/logfire-costs.md)
- [docs/reference/sql.md](docs/reference/sql.md)

</details>



This page provides a high-level overview of the hosted Logfire platform and its Web UI. It introduces key features such as real-time monitoring, data exploration, dashboards, alerts, infrastructure monitoring, and organizational management. For detailed information on each topic, please refer to the linked child pages.

## Live View, Explore and Metrics Explorer

The Logfire Web UI offers a "Live View" where you can monitor traces and logs in real-time as they arrive from your applications [docs/guides/web-ui/live.md:7-7](). This view is crucial for immediate insights into application behavior. For deeper analysis, the "SQL Workbench" (also known as "Explore") allows you to run arbitrary SQL queries against your trace and metric data [docs/guides/web-ui/explore.md:5-7](). This enables powerful investigation and analysis of your system's telemetry.

The platform also provides specialized views for different types of telemetry. The "Services view" helps identify busy, slow, or failing services and allows you to investigate their trends, operations, dependencies, and errors [docs/guides/web-ui/services.md:5-7](). For applications leveraging Large Language Models (LLMs), the "LLMs and Providers" page offers a per-model inventory, showing call statistics, latency, tokens, and cost for each LLM interaction [docs/guides/web-ui/llms.md:5-7](). Additionally, you can explore metrics data using the `metrics` table in the SQL Workbench [docs/guides/web-ui/explore.md:49-50]() and visualize them in the Metrics Explorer.

For details, see [Live View, Explore and Metrics Explorer](#17.1).

Sources:
- [docs/guides/web-ui/live.md]()
- [docs/guides/web-ui/explore.md]()
- [docs/guides/web-ui/llms.md]()
- [docs/guides/web-ui/services.md]()
- [docs/reference/sql.md]()

## Dashboards, Alerts and Issues

Logfire allows you to create custom dashboards to visualize your telemetry data. These dashboards can be populated with queries from the SQL Workbench, providing flexible and powerful data representation. To proactively monitor your applications, Logfire supports the creation of alerts based on specific conditions detected in your traces, logs, or metrics. When an alert is triggered, it can generate an "issue" and send notifications through various channels like Slack or PagerDuty. The platform also supports defining Service Level Objectives (SLOs) to track the reliability and performance of your services.

For details, see [Dashboards, Alerts and Issues](#17.2).

## Infrastructure and Frontend Monitoring

Beyond application-level observability, Logfire extends its capabilities to infrastructure and frontend monitoring. This includes monitoring hosts, Docker containers, and Kubernetes clusters, providing insights into the health and performance of your underlying infrastructure. Cloud metrics from various providers can also be ingested and visualized. For frontend applications, Logfire offers session replays and browser observability features, allowing you to understand user interactions and debug client-side issues.

For details, see [Infrastructure and Frontend Monitoring](#17.3).

## Organizations, Costs and Enterprise

Logfire's platform is designed to support multiple users and projects through its "Organizations" and "Projects" structure. You can be part of multiple organizations, and each organization can have multiple projects [docs/guides/web-ui/organizations-and-projects.md:5-6](). Organizations can be "Personal" (default for individual users) or "Normal" (for teams and companies, requiring a paid plan) [docs/guides/web-ui/organizations-and-projects.md:8-11]().

### Organization Structure
```mermaid
graph TD
    User -->|Belongs to| Organization1
    User -->|Belongs to| Organization2
    Organization1 -->|Contains| ProjectA
    Organization1 -->|Contains| ProjectB
    Organization2 -->|Contains| ProjectC
    ProjectA -->|Generates| TelemetryData
    ProjectB -->|Generates| TelemetryData
    ProjectC -->|Generates| TelemetryData
```
Sources:
- [docs/guides/web-ui/organizations-and-projects.md:5-6]()
- [docs/guides/web-ui/organizations-and-projects.md:8-11]()

The platform also provides detailed "Billing & Usage" information, allowing you to track your consumption of spans, logs, and metrics [docs/logfire-costs.md:3-5](). This includes understanding included usage, paid rates, and managing spending caps [docs/logfire-costs.md:7-10](). Logfire offers various plans (Personal, Team, Growth, Enterprise) with different features and limits [docs/logfire-costs.md:7-9](). Enterprise options include single-tenant deployments, data region selection, and compliance features, along with advanced authentication like SSO and SCIM provisioning.

### Billing and Usage Overview
```mermaid
graph TD
    subgraph "Logfire Platform"
        OrgSettings["Organization Settings"] --> BillingUsage["Billing & Usage"]
        BillingUsage --> PlanTab["Plan Tab"]
        BillingUsage --> UsageTab["Usage Tab"]
        BillingUsage --> SeatsTab["Seats Tab"]
        BillingUsage --> SpendingControlsTab["Spending Controls Tab"]
        BillingUsage --> InvoicesTab["Invoices Tab"]
    end

    PlanTab --> PersonalPlan["Personal Plan (Free)"]
    PlanTab --> TeamPlan["Team Plan (Paid)"]
    PlanTab --> GrowthPlan["Growth Plan (Paid)"]
    PlanTab --> EnterprisePlan["Enterprise Plan (Contract)"]

    UsageTab --> Spans["Spans"]
    UsageTab --> Logs["Logs"]
    UsageTab --> Metrics["Metrics"]
    UsageTab --> SessionReplays["Session Replays"]
    UsageTab --> Seats["Seats"]
    UsageTab --> Guests["Guests"]
    UsageTab --> Projects["Projects"]
    UsageTab --> IngestOverTimeChart["Ingest over time chart"]

    SpendingControlsTab --> SpendingCap["Monthly Spending Cap"]

    PersonalPlan -->|No paid overage, limits views/ingestion after included usage| UsageLimits["Usage Limits"]
    TeamPlan -->|Billed at $2 per million above included| OverageBilling["Overage Billing"]
    GrowthPlan -->|Billed at $2 per million above included| OverageBilling
    EnterprisePlan -->|Billed against contract| ContractBilling["Contract Billing"]

    UsageLimits -->|Views restricted| LiveViewRestricted["Live View & Playground Restricted"]
    UsageLimits -->|New data dropped| DataDropped["New Data Dropped"]

    style PersonalPlan fill:#f9f,stroke:#333,stroke-width:2px
    style TeamPlan fill:#9cf,stroke:#333,stroke-width:2px
    style GrowthPlan fill:#9cf,stroke:#333,stroke-width:2px
    style EnterprisePlan fill:#9cf,stroke:#333,stroke-width:2px
```
Sources:
- [docs/logfire-costs.md:3-5]()
- [docs/logfire-costs.md:7-10]()
- [docs/logfire-costs.md:20-32]()
- [docs/logfire-costs.md:39-54]()
- [docs/images/logfire-screenshot-usage-chart.png]()
- [docs/guides/web-ui/organizations-and-projects.md:40-45]()
- [docs/how-to-guides/convert-to-organization.md:13-20]()
- [docs/images/guide/convert-to-org-plan-selection.png]()
- [docs/images/guide/convert-to-org-create-team.png]()
- [docs/images/guide/convert-to-org-rename-personal.png]()

For details, see [Organizations, Costs and Enterprise](#17.4).

## Self-Hosted Logfire

For users with specific deployment requirements, Logfire offers a self-hosted option. This allows you to deploy the Logfire platform within your own infrastructure. The self-hosted documentation covers the architecture of the deployment, installation procedures, a local quickstart guide, and examples for various use cases. It also provides guidance on bucket migration, usage reporting for self-hosted instances, and troubleshooting common issues.

For details, see [Self-Hosted Logfire](#17.5).

---

