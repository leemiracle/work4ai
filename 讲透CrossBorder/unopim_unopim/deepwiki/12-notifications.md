<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 12 Notifications · fetched 2026-11-17 -->

# Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php](packages/Webkul/Admin/src/Http/Controllers/NotificationController.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/emails/data-transfer/index.blade.php](packages/Webkul/Admin/src/Resources/views/emails/data-transfer/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php](packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php](packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php)
- [packages/Webkul/Admin/src/Routes/notification-routes.php](packages/Webkul/Admin/src/Routes/notification-routes.php)
- [packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php](packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php)
- [packages/Webkul/Notification/src/Events/CreateNotification.php](packages/Webkul/Notification/src/Events/CreateNotification.php)
- [packages/Webkul/Notification/src/Listeners/NotificationListener.php](packages/Webkul/Notification/src/Listeners/NotificationListener.php)
- [packages/Webkul/Notification/src/Mail/UserNotify.php](packages/Webkul/Notification/src/Mail/UserNotify.php)
- [packages/Webkul/Notification/src/Models/Notification.php](packages/Webkul/Notification/src/Models/Notification.php)
- [packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php](packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php)

</details>



## Purpose and Scope

This document describes the notification system in UnoPim, which provides a way to inform administrators about important events within the application. The notification system includes an in-app notification center, real-time notifications, and email capabilities. This document focuses on the technical implementation of notifications; for details about specific event types that trigger notifications, see [Event System](#2.2).

## Overview

The notification system in UnoPim provides a centralized way to notify admin users about system events such as completed imports/exports, process completions, errors, and other administrative alerts. Notifications appear in the admin interface header and can be viewed in detail on a dedicated notifications page.

```mermaid
graph TD
    subgraph "Notification Flow"
        A["System Event"] --> B["NotificationEvent"]
        B --> C["NotificationListener"]
        C --> D["Database: notifications"]
        C --> E["Email Notification\n(Optional)"]
        C --> F["CreateNotification\n(Broadcast)"]
        F -->|"Channel: notification"| G["Real-time UI Update"]
    end
```

Sources: [packages/Webkul/Notification/src/Listeners/NotificationListener.php:19-49](), [packages/Webkul/Notification/src/Events/CreateNotification.php:11-45]()

## Core Components

The notification system consists of several interconnected components that work together to create, store, and display notifications.

```mermaid
classDiagram
    class NotificationEvent {
        +notificationData: array
    }
    
    class NotificationListener {
        +handle(event: NotificationEventInterface)
    }
    
    class Notification {
        +type: string
        +route: string
        +route_params: array
        +title: string
        +description: string
        +context: array
        +created_at: timestamp
        +userNotifications()
        +getCreatedAtHumanAttribute()
    }
    
    class UserNotification {
        +notification_id: int
        +admin_id: int
        +read: boolean
    }
    
    class UserNotify {
        +recipients: array
        +emailSubject: string
        +emailTemplate: string
        +templateData: mixed
        +envelope()
        +content()
    }
    
    class NotificationController {
        +index()
        +getNotifications()
        +viewedNotifications(id)
        +readAllNotifications()
    }
    
    NotificationEvent --> NotificationListener: dispatches
    NotificationListener --> Notification: creates
    Notification "1" --o "many" UserNotification: has
    NotificationListener --> UserNotify: sends email
    NotificationController --> Notification: retrieves
    NotificationController --> UserNotification: updates
```

Sources: [packages/Webkul/Notification/src/Models/Notification.php:8-41](), [packages/Webkul/Notification/src/Listeners/NotificationListener.php:12-50](), [packages/Webkul/Notification/src/Mail/UserNotify.php:12-50](), [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php:7-99]()

### Notification Model

The `Notification` model represents a system notification and contains the core information displayed to users.

Key fields include:
- `type`: The notification type (e.g., "export", "import", etc.)
- `route`: The admin route to navigate to when a notification is clicked
- `route_params`: Parameters for the route
- `title`: The notification title
- `description`: The notification body/description
- `context`: Additional context data stored as JSON

Each notification can be associated with multiple users through the `userNotifications` relationship.

Sources: [packages/Webkul/Notification/src/Models/Notification.php:10-22]()

### Notification Event & Listener

The notification system uses an event-driven architecture. When a notification-worthy event occurs, a `NotificationEvent` is dispatched with the notification data.

The `NotificationListener` handles the event by:
1. Creating a notification record in the database
2. Associating it with the specified users
3. Optionally sending an email notification
4. Broadcasting a `CreateNotification` event for real-time updates

Sources: [packages/Webkul/Notification/src/Listeners/NotificationListener.php:19-49](), [packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php:6-41]()

### Email Notifications

When configured, the system can send email notifications alongside in-app notifications. The `UserNotify` mailable class is used to send these emails.

Sources: [packages/Webkul/Notification/src/Mail/UserNotify.php:12-50](), [packages/Webkul/Admin/src/Resources/views/emails/data-transfer/index.blade.php:1-11]()

## User Interface Components

The notification system includes two main UI components:

### Header Notification Dropdown

A notification dropdown in the admin header displays recent notifications and shows a count of unread notifications.

Features:
- Displays a badge with the count of unread notifications
- Shows recent notifications in a dropdown
- Allows marking all notifications as read
- Links to the full notification listing

Sources: [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:44-52](), [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:181-258]()

### Notification Listing Page

A dedicated page that displays all notifications with pagination.

Features:
- Lists all notifications with their title, description, and time
- Supports pagination
- Shows notifications in chronological order
- Clicking a notification marks it as read and navigates to the associated route if available

Sources: [packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php:1-169]()

## API and Routes

The notification system exposes several routes for interacting with notifications:

| Route | Method | Description |
|-------|--------|-------------|
| `admin.notification.index` | GET | Displays the notification listing page |
| `admin.notification.get_notification` | GET | API endpoint to fetch notifications (supports filtering and pagination) |
| `admin.notification.viewed_notification` | GET | Marks a notification as viewed and redirects to its associated route |
| `admin.notification.read_all` | POST | Marks all notifications as read |

Sources: [packages/Webkul/Admin/src/Routes/notification-routes.php:1-20](), [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php:7-99]()

## Creating Notifications

To create a notification in the system, you need to dispatch a `NotificationEvent` with the notification data:

```mermaid
sequenceDiagram
    participant A as "System Process"
    participant B as "NotificationEvent"
    participant C as "NotificationListener"
    participant D as "Notification Model"
    participant E as "UserNotification Model"
    participant F as "Email Service"
    participant G as "Real-time Broadcast"
    
    A->>B: dispatch(notificationData)
    B->>C: handle(event)
    C->>D: create(notification data)
    D->>E: createMany(userNotificationsData)
    C->>G: event(CreateNotification)
    
    alt mailable is true
        C->>F: Mail::queue(UserNotify)
    end
```

The notification data structure should include:

| Field | Description |
|-------|-------------|
| `type` | The notification type (e.g., "export", "import") |
| `route` | (Optional) The admin route to navigate to when clicked |
| `route_params` | (Optional) Parameters for the route |
| `title` | The notification title |
| `description` | The notification body/description |
| `context` | (Optional) Additional context data |
| `user_ids` | Array of admin user IDs to receive the notification |
| `mailable` | (Optional) Whether to send an email notification |
| `user_emails` | (Optional) Array of email addresses when mailable is true |
| `templateName` | (Optional) Email template name when mailable is true |
| `templateData` | (Optional) Email template data when mailable is true |

Example:

```php
$notificationData = [
    'type'         => 'export',
    'route'        => 'admin.settings.data_transfer.tracker.view',
    'route_params' => ['batch_id' => $exportData->id],
    'title'        => 'Export Process Started',
    'description'  => 'The export process for your data has started successfully.',
    'user_ids'     => [$userId],
    'mailable'     => true,
    'user_emails'  => [$userEmail],
    'templateName' => 'admin::emails.data-transfer.index',
    'templateData' => [
        'export' => $exportData,
    ],
];

NotificationEvent::dispatch($notificationData);
```

Sources: [packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php:6-41](), [packages/Webkul/Notification/src/Listeners/NotificationListener.php:19-49]()

## Real-time Notifications

The notification system supports real-time updates through broadcasting. When a new notification is created, the `CreateNotification` event is broadcast on the `notification` channel with the event name `create-notification`.

This enables the notification UI to update in real-time when new notifications are created, without requiring a page refresh.

Sources: [packages/Webkul/Notification/src/Events/CreateNotification.php:11-45]()

## Integration with Other Systems

The notification system is integrated with several other components in UnoPim:

1. **Data Transfer**: Import/export processes notify users of completion or errors
2. **User Management**: Notifications are associated with specific admin users
3. **Admin UI**: Notifications appear in the admin header and have a dedicated page

```mermaid
graph TD
    subgraph "Key Systems Integration"
        A["Data Transfer System"] -->|"Triggers"| B["Notification System"]
        C["User Management"] -->|"Associates with"| B
        B -->|"Displays in"| D["Admin UI"]
        B -->|"Can email via"| E["Email System"]
    end
```

Sources: [packages/Webkul/Admin/tests/Feature/Notification/UserNotifyTest.php:6-41](), [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:44-52]()

---

