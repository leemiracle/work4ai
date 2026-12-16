<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 10 HR and Time Management · fetched 2026-11-17 -->

# HR and Time Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php](plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php](plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php](plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/projects/src/Filament/Resources/ProjectResource.php](plugins/webkul/projects/src/Filament/Resources/ProjectResource.php)
- [plugins/webkul/projects/src/Filament/Resources/TaskResource.php](plugins/webkul/projects/src/Filament/Resources/TaskResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php](plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php)

</details>



## Purpose and Scope

This document provides a high-level overview of the HR and Time Management subsystem within AureusERP. The module orchestrates employee lifecycle management, organizational hierarchies, recruitment pipelines, time tracking (timesheets), and comprehensive time-off management with multi-stage approval workflows. 

As a parent wiki page, this document outlines the fundamental domains and links to dedicated child pages for granular technical specifications:
- For calendar widgets, FullCalendar integration, leave allocations, accrual plans, and balance checks, see [Time-Off Management](#10.1).
- For approval actions, `State` enum transitions, managerial flows, and reporting, see [Leave Approval Workflow](#10.2).
- For employee profiles, skills, resumes, departments, job positions, and activity plans, see [Employees and Organization Configuration](#10.3).
- For job positions, candidates, applicants, stages, refuse reasons, and recruitment dashboards, see [Recruitment](#10.4).

---

## HR & Time Management Architecture

The HR and Time Management subsystem integrates several specialized plugins (`employees`, `time-off`, `recruitments`, `projects`, etc.) to provide complete personnel operations. 

```mermaid
graph TB
    subgraph "Code Entity Space"
        ER["EmployeeResource<br/>plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php"]
        TOR["TimeOffResource<br/>plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php"]
        MTOR["MyTimeOffResource<br/>plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php"]
        APR["ApplicantResource<br/>plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php"]
        CAR["CandidateResource<br/>plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php"]
        APR_PLAN["AccrualPlanResource<br/>plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php"]
    end

    subgraph "Business Domains"
        ED["Employees & Organization"]
        TOM["Time-Off Requests"]
        AW["Approval Workflows"]
        REC["Recruitment Pipeline"]
    end

    ED --> ER
    TOM --> TOR
    TOM --> MTOR
    AW --> TOR
    REC --> APR
    REC --> CAR
    TOM --> APR_PLAN
```
**Sources:**
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:25-112]()
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php:22-89]()
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php:22-101]()
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php:20-74]()

---

## Time-Off Management

The time-off module governs employee vacation, sick leaves, and custom absence categories. It incorporates dynamic business-day calculators, overlap validators, and visual calendar representations powered by FullCalendar.

For comprehensive details on calendar widgets, `Leave` models, `HolidayStatus` types, allocations, accrual plans, public holidays, and balance-checking logic, refer to [Time-Off Management](#10.1).

**Sources:**
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php:20-74]()

---

## Leave Approval Workflow

Leave requests progress through a rigorous state machine ranging from initial submission to final managerial validation or refusal. Managers utilize specialized Filament resource clusters to inspect, approve, or reject employee requests.

For detailed documentation on `TimeOffResource` approval actions, `State` enum transitions, self-service request handling via `MyTimeOffResource`, and employee/type reporting, refer to [Leave Approval Workflow](#10.2).

```mermaid
graph LR
    subgraph "Workflow State Space"
        S_CONFIRM["State::CONFIRM<br/>(Submitted)"]
        S_VAL1["State::VALIDATE_ONE<br/>(Manager Review)"]
        S_VAL2["State::VALIDATE_TWO<br/>(Final Approval)"]
        S_REFUSE["State::REFUSE<br/>(Rejected)"]
    end

    S_CONFIRM -->|approvalAction| S_VAL1
    S_CONFIRM -->|refuseAction| S_REFUSE
    S_VAL1 -->|approvalAction| S_VAL2
    S_VAL1 -->|refuseAction| S_REFUSE
```
**Sources:**
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php:20-74]()

---

## Employees and Organization Configuration

The employee records module manages professional profiles, department affiliations, job positions, employment types, work locations, departure reasons, and customized activity plans. It also extends employee profiles with detailed skills and resume relation managers.

For complete coverage of `EmployeeResource`, skills management (`ManageSkill`), and resume tracking (`ManageResume`), refer to [Employees and Organization Configuration](#10.3).

**Sources:**
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:25-112]()

---

## Recruitment

The recruitment plugin handles candidate sourcing and applicant tracking pipelines. It structures recruitment workflows around job positions, candidates, applicants, customizable pipeline stages, refusal reasons, degrees, and recruitment dashboard widgets.

For implementation specifics regarding `ApplicantResource`, `CandidateResource`, and stage configurations, refer to [Recruitment](#10.4).

**Sources:**
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php:22-89]()
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php:22-101]()

---

