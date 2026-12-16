<!-- source: DeepWiki mcp.deepwiki.com · repo Volmarg/personal-management-system · page 5 Modules · fetched 2026-11-12 -->

# Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Action/Modules/Issues/MyIssuesAction.php](src/Action/Modules/Issues/MyIssuesAction.php)
- [src/Controller/Core/Repositories.php](src/Controller/Core/Repositories.php)
- [src/Controller/Modules/Issues/MyIssuesController.php](src/Controller/Modules/Issues/MyIssuesController.php)
- [src/DTO/Modules/Issues/IssueCardDTO.php](src/DTO/Modules/Issues/IssueCardDTO.php)
- [src/Entity/Modules/Issues/MyIssue.php](src/Entity/Modules/Issues/MyIssue.php)
- [src/Entity/Modules/Issues/MyIssueProgress.php](src/Entity/Modules/Issues/MyIssueProgress.php)
- [src/Migrations/Version20200425125908.php](src/Migrations/Version20200425125908.php)
- [src/assets/translations/en/modules.en.yaml](src/assets/translations/en/modules.en.yaml)
- [templates/modules/my-issues/components/my-issue-card.twig](templates/modules/my-issues/components/my-issue-card.twig)
- [translations/messages.en.yaml](translations/messages.en.yaml)

</details>



This page provides an overview of the modular architecture of the Personal Management System (PMS). It describes the various functional modules that make up the system, their purposes, and how they relate to each other. For information about the core system architecture, see [Core Architecture](#2).

## Module System Overview

The Personal Management System is built around a modular architecture that separates functionality into distinct, purpose-specific modules. Each module represents a specific domain of personal information management, such as notes, finances, passwords, or file storage. This modular approach allows for:

1. Clean separation of concerns
2. Independent development and testing
3. Easy extension of functionality
4. User-focused organization of data

Each module typically consists of:
- Controller classes that handle HTTP requests
- Entity classes that represent the data model
- Repository classes for database operations
- Templates for rendering the UI
- JavaScript for client-side functionality

```mermaid
flowchart TD
    subgraph "PMS Module Structure"
        M["Module"] --> C["Controllers"]
        M --> E["Entities"]
        M --> R["Repositories"]
        M --> T["Templates"]
        M --> J["JavaScript"]
    end
```

Sources: [src/Controller/Core/Repositories.php:77-114]()

## Module Organization

The modules in PMS are organized into several categories based on their primary function:

```mermaid
flowchart TD
    PMS["Personal Management System"]

    PMS --> Core["Core Modules"]
    PMS --> Productivity["Productivity Modules"]
    PMS --> Financial["Financial Modules"]
    PMS --> Storage["Storage Modules"]
    PMS --> LifeManagement["Life Management Modules"]

    Core --> Dashboard["Dashboard"]
    Core --> Settings["Settings"]

    Productivity --> Notes["Notes"]
    Productivity --> Todo["Todo/Goals"]
    Productivity --> Issues["Issues"]
    Productivity --> Contacts["Contacts"]
    Productivity --> Passwords["Passwords"]
    
    Financial --> Payments["Payments"]
    Financial --> Reports["Reports"]
    Financial --> Shopping["Shopping"]
    
    Storage --> Files["Files"]
    Storage --> Images["Images"]
    Storage --> Videos["Video"]
    Storage --> Upload["Upload Management"]
    
    LifeManagement --> Job["Job/Career"]
    LifeManagement --> Schedules["Schedules"]
    LifeManagement --> Travels["Travels"]
    LifeManagement --> Achievements["Achievements"]
```

Sources: [translations/messages.en.yaml:9-14](), [src/Controller/Core/Repositories.php:77-114]()

## Module Registry

The PMS maintains a central registry of modules through repository constants defined in the `Repositories` class. This allows the system to consistently reference and access module-specific repositories throughout the application.

| Module Name | Repository Constant | Purpose |
|-------------|---------------------|---------|
| Notes | MY_NOTES_REPOSITORY_NAME | Managing notes and categorized information |
| Passwords | MY_PASSWORDS_REPOSITORY_NAME | Storing encrypted credentials |
| Payments | MY_PAYMENTS_MONTHLY_REPOSITORY_NAME | Tracking financial transactions |
| Issues | MY_ISSUES_REPOSITORY | Managing ongoing issues and their progress |
| Todo | MY_TODO_REPOSITORY | Tracking tasks and goals |
| Contacts | MY_CONTACT_REPOSITORY | Managing personal contacts |
| Files/Images/Video | FILE_TAGS_REPOSITORY | Storing and organizing files |
| Schedules | MY_SCHEDULE_REPOSITORY | Managing calendar and recurring events |

Sources: [src/Controller/Core/Repositories.php:77-114]()

## Module Implementation Pattern

Each module in the PMS follows a consistent implementation pattern, using a combination of Controllers, Actions, Entities, and Repositories.

```mermaid
classDiagram
    class ModulesController {
        +MODULE_NAME_ISSUES
        +MODULE_NAME_TODO
        +MODULE_NAME_NOTES
        +MODULE_NAME_PASSWORDS
    }
    
    class MyIssuesController {
        -app: Application
        +findIssueById(entityId): MyIssue
        +saveIssue(issue): void
        +buildIssuesCardsDtosFromIssues(issues): IssueCardDTO[]
    }
    
    class MyIssuesAction {
        -TWIG_TEMPLATE_PENDING_ISSUES
        -app: Application
        -controllers: Controllers
        +displayPendingIssues(request): Response
        +renderTemplate(): Response
    }
    
    class MyIssue {
        -id: int
        -deleted: bool
        -resolved: bool
        -name: string
        -information: string
        -issueContact: Collection
        -issueProgress: Collection
        -showOnDashboard: bool
        -todo: MyTodo
    }
    
    class IssueCardDTO {
        -issue: MyIssue
        -issueContactsByIcon: array
        -issueContactsCount: int
        -issueProgressCount: int
        -issueLastContact: DateTime
        -issueLastProgress: DateTime
        -waitingTodo: string[]
    }
    
    ModulesController <-- MyIssuesController
    MyIssuesController <-- MyIssuesAction
    MyIssuesController --> MyIssue
    MyIssuesController --> IssueCardDTO
```

Sources: [src/Controller/Modules/Issues/MyIssuesController.php:20-170](), [src/Action/Modules/Issues/MyIssuesAction.php:26-166](), [src/Entity/Modules/Issues/MyIssue.php:18-268](), [src/DTO/Modules/Issues/IssueCardDTO.php:8-143]()

## Core Modules

### Dashboard

The Dashboard module provides an overview of key information from other modules, displaying widgets that summarize data from various parts of the system.

### Settings

The Settings module allows configuration of system parameters and module-specific settings, including appearance, behavior, and integration options.

## Productivity Modules

### Notes

The Notes module enables the creation and organization of rich text notes, with support for categories, formatting, and media embedding.

### Todo/Goals

The Todo/Goals module provides task and goal tracking functionality, allowing users to create lists of tasks with progress tracking.

### Issues

The Issues module helps track ongoing issues or cases that need resolution. It includes functionality for recording contacts, progress updates, and linking to Todo items.

```mermaid
flowchart TD
    subgraph "Issues Module Structure"
        MI["MyIssue"] --> MIC["MyIssueContact"]
        MI --> MIP["MyIssueProgress"]
        MI --> MT["MyTodo"]
        
        MI --- deleted["deleted: bool"]
        MI --- resolved["resolved: bool"]
        MI --- name["name: string"]
        MI --- info["information: string"]
        MI --- dashboard["showOnDashboard: bool"]
        
        MIC --- date1["date: DateTime"]
        MIC --- info1["information: string"]
        MIC --- icon["icon: string"]
        
        MIP --- date2["date: DateTime"]
        MIP --- info2["information: string"]
    end
```

Sources: [src/Entity/Modules/Issues/MyIssue.php:18-268](), [src/Entity/Modules/Issues/MyIssueProgress.php:13-112]()

### Contacts

The Contacts module manages personal and professional contact information, with support for grouping, categorization, and custom fields.

### Passwords

The Passwords module securely stores and organizes passwords and credentials, with encryption and clipboard integration.

## Financial Modules

### Payments

The Payments module tracks financial transactions, including monthly payments, bills, incomes, and money owed.

### Reports

The Reports module generates summaries and visualizations based on data from the financial modules, providing insights into spending patterns and savings.

### Shopping

The Shopping module helps plan future purchases and track product prices across different stores.

## Storage Modules

### Files, Images, and Videos

These modules provide functionality for uploading, organizing, and viewing different types of files, with specialized interfaces for each file type.

### Upload Management

The Upload Management module controls the organization and transfer of files between different directories in the system.

## Life Management Modules

### Job/Career

The Job module helps track afterhours work, holidays, and other job-related information.

### Schedules

The Schedules module provides calendar functionality with support for recurring events and reminders.

### Travels

The Travels module helps organize travel ideas and plans, including locations, images, and maps.

### Achievements

The Achievements module tracks personal accomplishments and milestones.

## Module Integration

Modules in PMS can interact and share data through several mechanisms:

```mermaid
flowchart TD
    subgraph "Module Integration"
        Entity["Entity Relations"] --> |"One-to-One/Many"| Cross["Cross-Module References"]
        Interface["Interfaces"] --> |"Implements"| Common["Common Behavior"]
        Controller["Controllers"] --> |"Access"| Multi["Multiple Repositories"]
        DTO["Data Transfer Objects"] --> |"Aggregate"| Data["Data from Multiple Sources"]
    end
```

One significant example is the relationship between Issues and Todo modules:

```mermaid
flowchart LR
    subgraph "Issues-Todo Integration"
        MI["MyIssue"] <--> |"RelatesToMyTodoInterface"| MT["MyTodo"]
        MI --> |"buildIssuesCardsDtosFromIssues()"| ICARDTO["IssueCardDTO"]
        ICARDTO --> |"contains"| TodoItems["waitingTodo[] list"]
    end
```

This integration allows:
1. Issues to have associated Todo lists
2. Display of uncompleted Todo items within Issue cards
3. Navigation between related Issues and Todo items

Sources: [src/Entity/Modules/Issues/MyIssue.php:253-263](), [src/Controller/Modules/Issues/MyIssuesController.php:44-120]()

## Module UI Components

Each module presents its data through specialized UI components that are rendered in the application's interface:

```mermaid
flowchart TD
    subgraph "Module UI Integration"
        Sidebar["Sidebar Menu"] --> |"Navigation"| ModulePages["Module Pages"]
        ModulePages --> |"Renders"| Components["UI Components"]
        Components --> Cards["Cards"]
        Components --> Tables["DataTables"]
        Components --> Forms["Forms"]
        Components --> Gallery["Galleries"]
        Components --> Calendar["Calendars"]
    end
```

The Issues module, for example, uses a card-based interface for displaying issue information:

```mermaid
flowchart TD
    subgraph "Issues UI Components"
        IssueCard["Issue Card"] --> Header["Header/Name"]
        IssueCard --> Contact["Contact Information"]
        IssueCard --> Progress["Progress Updates"]
        IssueCard --> Actions["Action Buttons"]
        
        Actions --> Edit["Edit Issue"]
        Actions --> Remove["Remove Issue"]
        Actions --> AddRecords["Add Records"]
        Actions --> TodoLink["Todo Integration"]
        Actions --> Preview["Preview Details"]
    end
```

Sources: [templates/modules/my-issues/components/my-issue-card.twig:1-240]()

## Security and Access Control

Modules implement security through the System Lock feature, which can restrict access to sensitive information:

```mermaid
flowchart LR
    subgraph "Module Security"
        Lock["System Lock"] --> |"Controls"| Access["Resource Access"]
        Access --> |"isAllowedToSeeResource()"| Visibility["Module Visibility"]
        Access --> |"LockedResource"| Protection["Data Protection"]
    end
```

The Issues module demonstrates this with Todo integration:

```javascript
{% if isAllowedToSeeResource(issueCardDto.issue().getId(), LOCKED_RESOURCE_TYPE_ENTITY, MODULE_NAME_TODO) %}
    // Show Todo integration UI
{% endif %}
```

Sources: [templates/modules/my-issues/components/my-issue-card.twig:194-214]()

## Module Translations

Each module has dedicated translations for UI elements, stored in translation files:

```mermaid
flowchart TD
    subgraph "Module Translations"
        TransFile["messages.en.yaml"] --> |"Contains"| ModuleSection["Module-Specific Sections"]
        ModuleSection --> Labels["UI Labels"]
        ModuleSection --> Messages["System Messages"]
        ModuleSection --> Descriptions["Module Descriptions"]
    end
```

For example, the Issues module has translations like:

```yaml
issues:
  title: Pending issues
  card:
    lastContactDate: "Last contact date: "
    lastProgressDate: "Last progress date: "
```

Sources: [translations/messages.en.yaml:638-673](), [src/assets/translations/en/modules.en.yaml:638-673]()

## Summary

The modular architecture of the Personal Management System provides a comprehensive and flexible framework for personal data management. Each module specializes in handling a specific aspect of personal information, from productivity tools like Notes and Issues to financial tracking through Payments and Reports. 

The system's strength lies in its consistent module implementation pattern and the integration capabilities between modules, allowing for a cohesive user experience while maintaining separation of concerns in the codebase.

---

