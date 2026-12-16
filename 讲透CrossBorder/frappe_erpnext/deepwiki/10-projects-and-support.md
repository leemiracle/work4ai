<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 10 Projects and Support · fetched 2026-11-17 -->

# Projects and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/patches/v12_0/delete_priority_property_setter.py](erpnext/patches/v12_0/delete_priority_property_setter.py)
- [erpnext/patches/v12_0/set_priority_for_support.py](erpnext/patches/v12_0/set_priority_for_support.py)
- [erpnext/projects/doctype/project/project.js](erpnext/projects/doctype/project/project.js)
- [erpnext/projects/doctype/project/project.json](erpnext/projects/doctype/project/project.json)
- [erpnext/projects/doctype/project/project.py](erpnext/projects/doctype/project/project.py)
- [erpnext/projects/doctype/project/test_project.py](erpnext/projects/doctype/project/test_project.py)
- [erpnext/projects/doctype/task/task.js](erpnext/projects/doctype/task/task.js)
- [erpnext/projects/doctype/task/task.json](erpnext/projects/doctype/task/task.json)
- [erpnext/projects/doctype/task/task.py](erpnext/projects/doctype/task/task.py)
- [erpnext/projects/doctype/task/test_task.py](erpnext/projects/doctype/task/test_task.py)
- [erpnext/support/doctype/issue/issue.js](erpnext/support/doctype/issue/issue.js)
- [erpnext/support/doctype/issue/issue.json](erpnext/support/doctype/issue/issue.json)
- [erpnext/support/doctype/issue/issue.py](erpnext/support/doctype/issue/issue.py)
- [erpnext/support/doctype/issue/issue_list.js](erpnext/support/doctype/issue/issue_list.js)
- [erpnext/support/doctype/issue/test_issue.py](erpnext/support/doctype/issue/test_issue.py)
- [erpnext/support/doctype/service_day/service_day.json](erpnext/support/doctype/service_day/service_day.json)
- [erpnext/support/doctype/service_level_agreement/service_level_agreement.js](erpnext/support/doctype/service_level_agreement/service_level_agreement.js)
- [erpnext/support/doctype/service_level_agreement/service_level_agreement.json](erpnext/support/doctype/service_level_agreement/service_level_agreement.json)
- [erpnext/support/doctype/service_level_agreement/service_level_agreement.py](erpnext/support/doctype/service_level_agreement/service_level_agreement.py)
- [erpnext/support/doctype/service_level_agreement/test_service_level_agreement.py](erpnext/support/doctype/service_level_agreement/test_service_level_agreement.py)
- [erpnext/support/doctype/service_level_priority/service_level_priority.json](erpnext/support/doctype/service_level_priority/service_level_priority.json)

</details>



## Purpose and scope

ERPNext’s Projects and Support area connects project planning and task tracking with logged time, project costs, and customer issue handling. This page provides a high-level map of those parts of the codebase; the child pages cover their implementation in detail. [erpnext/projects/doctype/project/project.json:5-7](), [erpnext/projects/doctype/project/project.py:99-109](), [erpnext/support/doctype/issue/issue.json:5-10]()

Sources: [erpnext/projects/doctype/project/project.json:5-7](), [erpnext/projects/doctype/project/project.py:99-109](), [erpnext/support/doctype/issue/issue.json:5-10]()

### Project and support entities

This map connects the user-facing concepts to DocTypes and controller symbols in the codebase. It shows selected relationships, not every field or runtime interaction. [erpnext/projects/doctype/project/project.py:43-43](), [erpnext/projects/doctype/task/task.py:26-26](), [erpnext/support/doctype/issue/issue.py:32-32](), [erpnext/support/doctype/service_level_agreement/service_level_agreement.py:33-33]()

**Project, task, and issue entity map**

```mermaid
graph TD
    Project["Project"]
    ProjectTemplate["Project Template"]
    Task["Task"]
    Timesheet["Timesheet"]
    TimesheetDetail["Timesheet Detail"]
    Issue["Issue"]
    ServiceLevelAgreement["Service Level Agreement"]

    ProjectTemplate -->|"Project.copy_from_template()"| Task
    Project -->|"project link"| Task
    TimesheetDetail -->|"project and activity_type summary"| Project
    Issue -->|"project link"| Project
    Issue -->|"service_level_agreement link"| ServiceLevelAgreement
```

Sources: [erpnext/projects/doctype/project/project.py:99-109](), [erpnext/projects/doctype/project/project.py:132-176](), [erpnext/projects/doctype/task/task.py:26-74](), [erpnext/projects/doctype/task/task.json:75-95](), [erpnext/support/doctype/issue/issue.json:237-241](), [erpnext/support/doctype/issue/issue.py:32-74]()

**User concepts mapped to code entities**

```mermaid
flowchart LR
    ProjectPlanning["Project planning"] -->|"Project DocType"| Project["project/project.json"]
    TaskTracking["Task tracking"] -->|"Task controller"| Task["task/task.py"]
    TimeLogging["Logged project hours"] -->|"Timesheet Detail query"| ActivitySummary["Project.onload activity_summary"]
    CustomerSupport["Customer issue"] -->|"Issue controller"| Issue["issue/issue.py"]
    ServiceTargets["Response and resolution targets"] -->|"ServiceLevelAgreement controller"| SLA["service_level_agreement/service_level_agreement.py"]
```

Sources: [erpnext/projects/doctype/project/project.json:12-60](), [erpnext/projects/doctype/task/task.py:26-74](), [erpnext/projects/doctype/project/project.py:99-109](), [erpnext/support/doctype/issue/issue.py:32-74](), [erpnext/support/doctype/service_level_agreement/service_level_agreement.py:33-67]()

---

## 10.1 Project Management

A `Project` holds project-level information such as status, dates, completion method, customer, and costing fields. `Task` records work within a project and supports task hierarchy, dependencies, dates, progress, and status. [erpnext/projects/doctype/project/project.json:12-60](), [erpnext/projects/doctype/task/task.json:11-62]()

Projects can use a `Project Template` to create tasks; the project controller includes `copy_from_template` and `create_task_from_template`. Task validation covers dates and dependencies, among other checks. For Gantt views, dependencies, and project-wise cost tracking, see [Project Management](#10.1). [erpnext/projects/doctype/project/project.py:132-176](), [erpnext/projects/doctype/task/task.py:84-104]()

Sources: [erpnext/projects/doctype/project/project.json:12-60](), [erpnext/projects/doctype/project/project.py:132-176](), [erpnext/projects/doctype/task/task.json:11-62](), [erpnext/projects/doctype/task/task.py:84-104]()

## 10.2 Timesheets and Billing

Project records expose costing and billing totals, and the `Project.onload` method aggregates hours from `Timesheet Detail` by `activity_type`. The Project form also offers a shortcut for creating a Timesheet. [erpnext/projects/doctype/project/project.py:99-109](), [erpnext/projects/doctype/project/project.py:89-95](), [erpnext/projects/doctype/project/project.js:3-8]()

Timesheet-related fields and updates connect time records to project and task totals. For time log entries, activity types and costs, timer functionality, and billing against Sales Invoices, see [Timesheets and Billing](#10.2). [erpnext/projects/doctype/task/task.json:43-51](), [erpnext/projects/doctype/task/task.py:37-40](), [erpnext/projects/doctype/project/test_project.py:36-54]()

Sources: [erpnext/projects/doctype/project/project.py:89-109](), [erpnext/projects/doctype/project/project.js:3-8](), [erpnext/projects/doctype/task/task.json:43-51](), [erpnext/projects/doctype/task/task.py:37-40](), [erpnext/projects/doctype/project/test_project.py:36-54]()

## 10.3 Support and Issue Tracking

The `Issue` DocType represents a customer question or problem and includes customer, status, priority, project, and SLA-related fields. Its statuses include `Open`, `Replied`, `On Hold`, `Resolved`, and `Closed`. [erpnext/support/doctype/issue/issue.json:5-10](), [erpnext/support/doctype/issue/issue.json:13-59](), [erpnext/support/doctype/issue/issue.json:115-126]()

`ServiceLevelAgreement` provides configurable response and resolution targets. Issue handling also connects portal-created issues to communications and updates assignments when an issue is resolved or closed. For lifecycle rules, SLA tracking, auto-close behavior, and warranty claims, see [Support and Issue Tracking](#10.3). [erpnext/support/doctype/service_level_agreement/service_level_agreement.py:51-67](), [erpnext/support/doctype/issue/issue.py:77-104]()

Sources: [erpnext/support/doctype/issue/issue.json:5-10](), [erpnext/support/doctype/issue/issue.json:13-59](), [erpnext/support/doctype/issue/issue.json:115-126](), [erpnext/support/doctype/issue/issue.py:77-104](), [erpnext/support/doctype/service_level_agreement/service_level_agreement.py:51-67]()

## 10.4 Portal and Website Templates

The Project form provides a web link for a saved project, and `Project` includes a `users` table described as controlling website access. `Issue` includes a `via_customer_portal` field and portal-related handling. [erpnext/projects/doctype/project/project.js:85-99](), [erpnext/projects/doctype/project/project.json:237-246](), [erpnext/support/doctype/issue/issue.json:53-59](), [erpnext/support/doctype/issue/issue.py:77-99]()

For portal pages for orders, projects, issues, and RFQs, along with website routes, web forms, and product listing templates, see [Portal and Website Templates](#10.4). [erpnext/projects/doctype/project/project.js:85-99](), [erpnext/support/doctype/issue/issue.py:77-99]()

Sources: [erpnext/projects/doctype/project/project.js:85-99](), [erpnext/projects/doctype/project/project.json:237-246](), [erpnext/support/doctype/issue/issue.json:53-59](), [erpnext/support/doctype/issue/issue.py:77-99]()

---

