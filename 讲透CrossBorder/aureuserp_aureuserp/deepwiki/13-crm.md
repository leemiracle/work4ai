<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 13 CRM · fetched 2026-11-17 -->

# CRM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/crm/database/factories/LeadFactory.php](plugins/webkul/crm/database/factories/LeadFactory.php)
- [plugins/webkul/crm/resources/lang/ar/filament/clusters/sales/resources/activity.php](plugins/webkul/crm/resources/lang/ar/filament/clusters/sales/resources/activity.php)
- [plugins/webkul/crm/resources/lang/en/filament/clusters/sales/resources/activity.php](plugins/webkul/crm/resources/lang/en/filament/clusters/sales/resources/activity.php)
- [plugins/webkul/crm/resources/lang/es/filament/clusters/sales/resources/activity.php](plugins/webkul/crm/resources/lang/es/filament/clusters/sales/resources/activity.php)
- [plugins/webkul/crm/src/CRMServiceProvider.php](plugins/webkul/crm/src/CRMServiceProvider.php)
- [plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php](plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php)
- [plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php](plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php)
- [plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource.php](plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource.php)
- [plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource/Pages/ListForecast.php](plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource/Pages/ListForecast.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/ActivityResource/Pages/ListActivities.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/ActivityResource/Pages/ListActivities.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/CustomerResource/Pages/ListCustomers.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/CustomerResource/Pages/ListCustomers.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/QuotationResource/Pages/ListQuotations.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/QuotationResource/Pages/ListQuotations.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/TeamResource/Tables/TeamsTable.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/TeamResource/Tables/TeamsTable.php)
- [plugins/webkul/crm/src/Filament/Concerns/IsCRMReportResource.php](plugins/webkul/crm/src/Filament/Concerns/IsCRMReportResource.php)
- [plugins/webkul/crm/src/Filament/Support/Reports/Dimension.php](plugins/webkul/crm/src/Filament/Support/Reports/Dimension.php)
- [plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php](plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php)
- [plugins/webkul/crm/src/Models/Lead.php](plugins/webkul/crm/src/Models/Lead.php)
- [plugins/webkul/crm/tests/Feature/Filament/Leads/LeadListLayoutTest.php](plugins/webkul/crm/tests/Feature/Filament/Leads/LeadListLayoutTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Reporting/ForecastKanbanTest.php](plugins/webkul/crm/tests/Feature/Filament/Reporting/ForecastKanbanTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportEngineTest.php](plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportEngineTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportPagesTest.php](plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportPagesTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/CustomerListTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/CustomerListTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/QuotationBoardAndActionsTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/QuotationBoardAndActionsTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/TeamResourceTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/TeamResourceTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/SimilarLeads/SimilarLeadsTest.php](plugins/webkul/crm/tests/Feature/Filament/SimilarLeads/SimilarLeadsTest.php)
- [plugins/webkul/crm/tests/Helpers/CRMHelper.php](plugins/webkul/crm/tests/Helpers/CRMHelper.php)

</details>



## Purpose and Scope

The CRM plugin provides comprehensive customer relationship management capabilities within AureusERP, encompassing lead acquisition, opportunity tracking through customizable sales pipelines, sales team management, and analytical reporting. The core domain revolves around the `Lead` model (`[plugins/webkul/crm/src/Models/Lead.php:36-40]()`), which manages both unstructured inquiries (leads) and qualified sales deals (opportunities), orchestrating transitions, scoring, conversion, and chatter integration (`[plugins/webkul/crm/src/Models/Lead.php:13-14]()`). 

This parent page provides a high-level architectural overview of the CRM subsystem. Detailed technical specifications are organized into the following child pages:
- [Leads, Opportunities and Kanban](#13.1)
- [Sales Teams and CRM Reporting](#13.2)

---

## Architecture Overview

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Inquiries & Leads"]
        B["Qualified Opportunities"]
        C["Sales Pipelines & Kanban"]
        D["Sales Teams & Assignment"]
        E["Forecasts & Analytics"]
    end

    subgraph "Code Entity Space"
        F["Webkul\Crm\Models\Lead"]
        G["Webkul\Crm\Filament\Clusters\Leads\Resources\LeadResource\Pages\ListLeads"]
        H["Webkul\Crm\Filament\Clusters\Sales\Resources\OpportunityResource\Pages\ListOpportunities"]
        I["Webkul\Crm\Filament\Clusters\Configurations\Resources\TeamResource"]
        J["Webkul\Crm\Services\TeamMembership"]
        K["Webkul\Crm\Filament\Support\Reports\Pages\ReportPage"]
    end

    A --> F
    B --> F
    C --> G
    C --> H
    D --> I
    D --> J
    E --> K
```
*Figure 1: Mapping CRM business concepts to core PHP classes.*

Sources: `[plugins/webkul/crm/src/Models/Lead.php:36-40]`, `[plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php:39-41]`, `[plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php:43-50]`, `[plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php:33-40]`, `[plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php:28-31]`

---

## 13.1 Leads, Opportunities and Kanban

Leads and opportunities are unified under a single underlying database structure (`crm_leads`) but distinguished by their `LeadType` enum (`[plugins/webkul/crm/src/Models/Lead.php:18]()`). The Filament interface exposes distinct resource pages such as `ListLeads` (`[plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php:39-41]()`) and `ListOpportunities` (`[plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php:43-50]()`), supporting multi-view layouts like Kanban boards, list tables, and summary graphs. 

Similar records detection mechanisms evaluate contact points (normalized email addresses, sanitized phone numbers, and company affiliations) to prevent duplicate data entry and support record consolidation via `LeadMerger`.

For deep technical details on the Lead model, Kanban column rendering, similar lead detection algorithms, and opportunity actions, see [Leads, Opportunities and Kanban](#13.1).

Sources: `[plugins/webkul/crm/src/Models/Lead.php:36-102]`, `[plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php:39-60]`, `[plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php:43-105]`

---

## 13.2 Sales Teams and CRM Reporting

Sales execution is structured around sales teams managed via `TeamResource` and its related manager pages like `ManageTeamMembers` (`[plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php:33-40]()`). Teams encapsulate quota targets, membership configurations, and automated distribution rules handled by services like `TeamMembership` (`[plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php:29]()`).

Analytical dashboards and reporting pages extend `ReportPage` (`[plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php:28-31]()`), providing dynamic aggregations for pipelines, forecasts, lead velocity, and activity metrics across configurable dimensions and timeframes.

For deep technical details on team management, lead assignment logic, and the reporting engine, see [Sales Teams and CRM Reporting](#13.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        L["Team Configuration"]
        M["Member Sync"]
        N["Report Engine"]
    end

    subgraph "Code Entity Space"
        O["Webkul\Crm\Filament\Clusters\Configurations\Resources\TeamResource"]
        P["Webkul\Crm\Services\TeamMembership"]
        Q["Webkul\Crm\Filament\Support\Reports\Pages\ReportPage"]
    end

    L --> O
    M --> P
    N --> Q
```
*Figure 2: Architectural components for Teams and Reporting.*

Sources: `[plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php:29-40]`, `[plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php:28-31]`

---

