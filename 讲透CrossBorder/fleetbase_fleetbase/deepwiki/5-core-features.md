<!-- source: DeepWiki mcp.deepwiki.com · repo fleetbase/fleetbase · page 5 Core Features · fetched 2026-11-17 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/controllers/console/notifications.js](console/app/controllers/console/notifications.js)
- [console/app/instance-initializers/initialize-widgets.js](console/app/instance-initializers/initialize-widgets.js)
- [console/app/instance-initializers/load-extensions.js](console/app/instance-initializers/load-extensions.js)
- [console/app/models/dashboard-widget.js](console/app/models/dashboard-widget.js)
- [console/app/models/dashboard.js](console/app/models/dashboard.js)
- [console/app/models/notification.js](console/app/models/notification.js)
- [console/app/routes/console/notifications.js](console/app/routes/console/notifications.js)
- [console/app/templates/console/home.hbs](console/app/templates/console/home.hbs)
- [console/app/templates/console/notifications.hbs](console/app/templates/console/notifications.hbs)
- [console/tests/integration/components/notification-list-test.js](console/tests/integration/components/notification-list-test.js)
- [console/tests/integration/components/notifications-list-test.js](console/tests/integration/components/notifications-list-test.js)

</details>



## Introduction

This page documents the core user-facing features and functionality within the Fleetbase console. These features provide essential capabilities for managing logistics operations, user accounts, organizations, and system administration. The core features are built into the platform and available across all Fleetbase installations.

## Feature Overview

The Fleetbase console provides several core features that work together to create a comprehensive logistics management interface:

```mermaid
flowchart TB
    subgraph "Core Console Features"
        direction TB
        DashboardSystem["Dashboard & Widgets"]
        AccountManagement["Account Management"]
        OrganizationSettings["Organization Settings"]
        AdminFeatures["Admin Features"]
        NotificationSystem["Notifications"]
        BrandingCustomization["Branding & Customization"]
        TwoFactorAuth["Two-Factor Authentication"]
        Internationalization["Internationalization (i18n)"]
        
        DashboardSystem --- AccountManagement
        AccountManagement --- OrganizationSettings
        OrganizationSettings --- AdminFeatures
        AdminFeatures --- BrandingCustomization
        NotificationSystem --- TwoFactorAuth
        TwoFactorAuth --- Internationalization
    end
```

Sources: [console/app/templates/console/home.hbs:1-7](), [console/app/models/dashboard.js:1-97](), [console/app/controllers/console/notifications.js:1-188]()

## Core Service Architecture

The Fleetbase console is built on a service-oriented architecture that provides shared functionality across all features:

Core Services Implementation
```mermaid
graph TB
    subgraph "Ember Services"
        UniverseService["universe service"]
        FetchService["fetch service"]
        NotificationsService["notifications service"]
        StoreService["store service"]
        SocketService["socket service"]
        
        UniverseService -->|"manages"| DashboardWidgets["Dashboard Widgets"]
        FetchService -->|"handles"| APIRequests["API Requests"]
        NotificationsService -->|"displays"| UserFeedback["User Feedback"]
        StoreService -->|"persists"| NotificationModel["Notification Model"]
        SocketService -->|"triggers"| RealTimeEvents["Real-Time Events"]
    end
    
    subgraph "Core Controllers"
        NotificationsController["NotificationsController"]
        ConsoleHome["Console Home"]
        
        NotificationsController -->|"uses"| UniverseService
        NotificationsController -->|"uses"| FetchService
        NotificationsController -->|"uses"| SocketService
    end
```

Sources: [console/app/controllers/console/notifications.js:15-51](), [console/app/instance-initializers/initialize-widgets.js:9-15](), [console/app/models/dashboard.js:53-55]()

## Dashboard and Widget System

The Dashboard system provides a customizable interface for users to monitor operations. It consists of dashboards populated with widgets that are registered during application initialization.

For details, see [Dashboard and Widgets](#5.1).

### Dashboard System Architecture
```mermaid
graph TD
    subgraph "Dashboard Data Model"
        DashboardModel["DashboardModel"]
        DashboardWidgetModel["DashboardWidgetModel"]
        
        DashboardModel -->|"hasMany"| DashboardWidgetModel
        DashboardWidgetModel -->|"belongsTo"| DashboardModel
    end
    
    subgraph "Initialization Logic"
        InitializeWidgets["initialize-widgets.js"]
        LoadExtensions["load-extensions.js"]
        WidgetService["universe/widget-service"]
        
        LoadExtensions -->|"runs before"| InitializeWidgets
        InitializeWidgets -->|"calls registerWidgets"| WidgetService
    end
    
    subgraph "Registry"
        WidgetContract["Widget Contract"]
        DefaultWidgets["Default Widgets (Blog, Github)"]
        
        InitializeWidgets -->|"instantiates"| WidgetContract
        WidgetContract -->|"defines"| DefaultWidgets
    end
```

### Key Components
*   **DashboardModel**: Manages widgets via `addWidget()` and `removeWidget()` methods [console/app/models/dashboard.js:52-89]().
*   **Widget Registration**: Occurs in `initialize-widgets.js` after extensions are loaded [console/app/instance-initializers/initialize-widgets.js:43-47]().
*   **Default Widgets**: Includes the "Fleetbase Blog" and "Github Card" widgets [console/app/instance-initializers/initialize-widgets.js:18-37]().

Sources: [console/app/models/dashboard.js:6-100](), [console/app/models/dashboard-widget.js:5-58](), [console/app/instance-initializers/initialize-widgets.js:1-47]()

## Notifications System

The notifications system handles real-time delivery and management of user alerts. It utilizes WebSockets for live updates and provides a centralized interface for bulk actions.

For details, see [Notifications System](#5.2).

### Notifications Architecture
```mermaid
graph TD
    subgraph "Notification Entities"
        NotificationModel["NotificationModel"]
        NotificationsController["NotificationsController"]
        NotificationsRoute["ConsoleNotificationsRoute"]
    end
    
    subgraph "Event Flow"
        Universe["universe service"]
        Socket["socket service"]
        
        Socket -->|"receives"| NotificationEvent["notification.received"]
        NotificationEvent -->|"triggers"| Universe
        Universe -->|"refreshes"| NotificationsRoute
    end
    
    subgraph "Actions"
        BulkDelete["bulk-delete"]
        MarkRead["mark-as-read"]
        
        NotificationsController -->|"calls"| BulkDelete
        NotificationsController -->|"calls"| MarkRead
    end
```

### Key Functionality
*   **Real-time Updates**: The `NotificationsController` listens for `notification.received` events on the `universe` service to refresh the model [console/app/controllers/console/notifications.js:96-100]().
*   **Bulk Management**: Supports `selectAll`, `delete`, and `read` (mark as read) actions for multiple notifications [console/app/controllers/console/notifications.js:121-173]().
*   **Persistence**: Notifications are represented by the `NotificationModel`, which tracks `read_at` and `created_at` timestamps [console/app/models/notification.js:5-52]().

Sources: [console/app/controllers/console/notifications.js:9-188](), [console/app/models/notification.js:1-52](), [console/app/templates/console/notifications.hbs:1-51]()

## Account and Settings Management

Fleetbase provides comprehensive tools for users to manage their profiles and for organizations to configure their environment, including branding and security preferences.

For details, see [Account and Settings Management](#5.3).

### Management Features
*   **Profile Management**: Users can update personal details and preferences.
*   **Organization Switching**: Allows users to move between different company contexts.
*   **Security**: Enforcement of security policies like Two-Factor Authentication (2FA) [console/app/templates/console/home.hbs:3-3]().

Sources: [console/app/templates/console/home.hbs:1-7]()

## Internationalization (i18n)

The platform supports multiple languages and locales through a centralized i18n system. This ensures that all UI elements, including notifications and dashboard widgets, are localizable.

For details, see [Internationalization](#5.4).

### i18n Implementation
*   **Translation Helpers**: The `t` helper is used extensively in templates for localizing strings (e.g., `{{t "common.notifications"}}`) [console/app/templates/console/notifications.hbs:1-1]().
*   **Dynamic Content**: Notification data subjects and messages are handled through the notification model's data attribute [console/app/templates/console/notifications.hbs:26-27]().

Sources: [console/app/templates/console/notifications.hbs:1-49](), [console/app/models/notification.js:11-11]()

---

