<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 5 Events and Activities · fetched 2026-11-17 -->

# Events and Activities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/action/card.php](htdocs/comm/action/card.php)
- [htdocs/comm/action/class/actioncomm.class.php](htdocs/comm/action/class/actioncomm.class.php)
- [htdocs/comm/action/class/cactioncomm.class.php](htdocs/comm/action/class/cactioncomm.class.php)
- [htdocs/comm/action/document.php](htdocs/comm/action/document.php)
- [htdocs/comm/action/index.php](htdocs/comm/action/index.php)
- [htdocs/comm/action/info.php](htdocs/comm/action/info.php)
- [htdocs/comm/action/list.php](htdocs/comm/action/list.php)
- [htdocs/comm/action/pertype.php](htdocs/comm/action/pertype.php)
- [htdocs/comm/action/peruser.php](htdocs/comm/action/peruser.php)
- [htdocs/core/ajax/selectsearchbox.php](htdocs/core/ajax/selectsearchbox.php)
- [htdocs/core/bookmarks_page.php](htdocs/core/bookmarks_page.php)
- [htdocs/core/class/html.formactions.class.php](htdocs/core/class/html.formactions.class.php)
- [htdocs/core/lib/agenda.lib.php](htdocs/core/lib/agenda.lib.php)
- [htdocs/core/lib/company.lib.php](htdocs/core/lib/company.lib.php)
- [htdocs/core/multicompany_page.php](htdocs/core/multicompany_page.php)
- [htdocs/core/search_page.php](htdocs/core/search_page.php)
- [htdocs/langs/en_US/commercial.lang](htdocs/langs/en_US/commercial.lang)
- [htdocs/langs/fr_FR/commercial.lang](htdocs/langs/fr_FR/commercial.lang)
- [htdocs/resource/element_resource.php](htdocs/resource/element_resource.php)

</details>



## Overview and Purpose

The Events and Activities system in Dolibarr, implemented through the Agenda module, provides comprehensive functionality for tracking commercial interactions, managing calendar events, and organizing activities. The system centers around the `ActionComm` class, which represents events stored in the `llx_actioncomm` database table. Events can represent phone calls, meetings, emails, tasks, and other interactions with customers, prospects, and contacts.

The Agenda module is tightly integrated with other business modules, appearing as an "Events/Agenda" tab on third party cards, contact cards, and project cards. This integration enables users to view and manage all activities related to specific business entities from a central location.

Sources: [htdocs/comm/action/class/actioncomm.class.php:41-43](), [htdocs/core/lib/company.lib.php:450-482]()

## ActionComm Class and Event Data Model

**ActionComm Class and Database Structure**

The `ActionComm` class ([htdocs/comm/action/class/actioncomm.class.php:41]()) extends `CommonObject` and represents events stored in the `llx_actioncomm` table ([htdocs/comm/action/class/actioncomm.class.php:57]()). Each event is a record capturing details about an activity or commercial interaction.

### ActionComm Entity Relationships
Title: ActionComm and Related Classes
```mermaid
classDiagram
    class CommonObject {
        <<abstract>>
        +db: DoliDB
        +id: int
        +element: string
        +table_element: string
        +create()
        +fetch()
        +update()
        +delete()
    }
    
    class ActionComm {
        +element = "action"
        +table_element = "actioncomm"
        +id: int
        +ref: string
        +label: string
        +code: string
        +datep: int
        +datef: int
        +percentage: int
        +fulldayevent: int
        +userassigned: array
        +socid: int
        +fk_project: int
        +type_id: int
        +fetch_userassigned()
    }
    
    class CActionComm {
        +id: int
        +code: string
        +type: string
        +label: string
        +color: string
        +liste_array()
    }
    
    class ActionCommReminder {
        +rowid: int
        +dateremind: int
        +fk_actioncomm: int
        +fk_user: int
        +type_target: int
        +status: int
    }

    CommonObject <|-- ActionComm
    ActionComm "N" --> "1" CActionComm : type defined by
    ActionComm "1" --> "N" ActionCommReminder : has reminders
```
Sources: [htdocs/comm/action/class/actioncomm.class.php:41-261](), [htdocs/comm/action/class/cactioncomm.class.php:31-88](), [htdocs/comm/action/class/actioncommreminder.class.php:34-100]()

**Key Properties of ActionComm**

| Property | Type | Description |
|----------|------|-------------|
| `id` | int | Primary key (rowid in `llx_actioncomm`) [htdocs/comm/action/class/actioncomm.class.php:79]() |
| `type_code` | string | Event type code (AC_TEL, AC_RDV, etc.) [htdocs/comm/action/class/actioncomm.class.php:102]() |
| `datep` | int | Event start date (timestamp) [htdocs/comm/action/class/actioncomm.class.php:172]() |
| `datef` | int | Event end date (timestamp) [htdocs/comm/action/class/actioncomm.class.php:177]() |
| `percentage` | int | Completion percentage (0, 50, 100) [htdocs/comm/action/class/actioncomm.class.php:213]() |
| `userassigned` | array | Array of assigned user IDs [htdocs/comm/action/class/actioncomm.class.php:233]() |
| `socid` | int | Linked third party ID (`fk_soc`) [htdocs/comm/action/class/actioncomm.class.php:258]() |

For technical implementation details, see [Event Management](#5.1).

Sources: [htdocs/comm/action/class/actioncomm.class.php:79-261]()

## Event Types (CActionComm)

Event types are defined by the `CActionComm` class ([htdocs/comm/action/class/cactioncomm.class.php:31]()) and stored in the `llx_c_actioncomm` dictionary table. Each type has a unique code, color, and icon used for rendering in the calendar views.

### System Mapping: Codes to Labels
Title: Mapping of CActionComm Codes to System Categories
```mermaid
graph LR
    subgraph "llx_c_actioncomm (Code Space)"
        AC_TEL["AC_TEL"]
        AC_RDV["AC_RDV"]
        AC_EMAIL["AC_EMAIL"]
        AC_OTH_AUTO["AC_OTH_AUTO"]
    end

    subgraph "Natural Language (Labels)"
        Label_TEL["Phone call"]
        Label_RDV["Meeting"]
        Label_EMAIL["Sent Email"]
        Label_AUTO["Automatic Event"]
    end

    AC_TEL --> Label_TEL
    AC_RDV --> Label_RDV
    AC_EMAIL --> Label_EMAIL
    AC_OTH_AUTO --> Label_AUTO
```
Sources: [htdocs/comm/action/class/cactioncomm.class.php:108-146](), [htdocs/comm/action/class/cactioncomm.class.php:174-193]()

## Event Status and Lifecycle

Events track their completion status using the `percentage` field. The system provides a specialized form helper, `FormActions::form_select_status_action()`, to manage these transitions in the UI.

| Percentage | Label | Description |
|------------|-------|-------------|
| -1 | N/A | Not applicable [htdocs/core/class/html.formactions.class.php:77]() |
| 0 | To Do | Scheduled but not started [htdocs/core/class/html.formactions.class.php:78]() |
| 50 | In Progress | Currently underway [htdocs/core/class/html.formactions.class.php:79]() |
| 100 | Done | Completed [htdocs/core/class/html.formactions.class.php:80]() |

Sources: [htdocs/core/class/html.formactions.class.php:71-117]()

## User and Resource Assignment

Events can be assigned to multiple users and physical resources. Assignments are tracked via the `llx_actioncomm_resources` table.
- **Users**: Tracked in `ActionComm::$userassigned` [htdocs/comm/action/class/actioncomm.class.php:233]().
- **Resources**: Managed via the `Resource` module, allowing allocation of rooms or equipment [htdocs/resource/element_resource.php:26-32]().

The system checks for resource availability to prevent double-booking during event creation [htdocs/resource/element_resource.php:144-175]().

Sources: [htdocs/comm/action/class/actioncomm.class.php:233-243](), [htdocs/resource/element_resource.php:144-175]()

## Calendar Views and Filtering

The Agenda module provides multiple entry points for visualizing activities:
- **Month/Week/Day Views**: Handled in `htdocs/comm/action/index.php` [htdocs/comm/action/index.php:160-175]().
- **List View**: Tabular display in `htdocs/comm/action/list.php` [htdocs/comm/action/list.php:27-30]().
- **Per User/Type Views**: Matrix views in `peruser.php` and `pertype.php` [htdocs/comm/action/peruser.php:28-31](), [htdocs/comm/action/pertype.php:27-30]().

Filtering is centralized in `print_actions_filter()` located in `htdocs/core/lib/agenda.lib.php` [htdocs/core/lib/agenda.lib.php:54-75]().

For details on interface implementation, see [Calendar Views](#5.2).

Sources: [htdocs/comm/action/index.php:151-175](), [htdocs/core/lib/agenda.lib.php:54-157]()

## Reminders and Notifications

The `ActionCommReminder` class ([htdocs/comm/action/class/actioncommreminder.class.php:34]()) handles scheduled notifications. 
- **Types**: Browser push, Email, or SMS [htdocs/comm/action/card.php:164-175]().
- **Offsets**: Reminders are triggered based on an offset (minutes, hours, days) before the event start date `datep` [htdocs/comm/action/card.php:78-81]().

For details on the delivery system, see [Reminders and Notifications](#5.3).

Sources: [htdocs/comm/action/class/actioncommreminder.class.php:34-52](), [htdocs/comm/action/card.php:164-175]()

---

