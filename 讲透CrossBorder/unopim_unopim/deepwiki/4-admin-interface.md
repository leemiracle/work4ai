<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 4 Admin Interface · fetched 2026-11-17 -->

# Admin Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php](packages/Webkul/Admin/src/Http/Controllers/NotificationController.php)
- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/js/plugins/tribute.js](packages/Webkul/Admin/src/Resources/assets/js/plugins/tribute.js)
- [packages/Webkul/Admin/src/Resources/lang/ar_AE/app.php](packages/Webkul/Admin/src/Resources/lang/ar_AE/app.php)
- [packages/Webkul/Admin/src/Resources/lang/de_DE/app.php](packages/Webkul/Admin/src/Resources/lang/de_DE/app.php)
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php](packages/Webkul/Admin/src/Resources/lang/en_US/app.php)
- [packages/Webkul/Admin/src/Resources/lang/es_ES/app.php](packages/Webkul/Admin/src/Resources/lang/es_ES/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fr_FR/app.php](packages/Webkul/Admin/src/Resources/lang/fr_FR/app.php)
- [packages/Webkul/Admin/src/Resources/lang/hi_IN/app.php](packages/Webkul/Admin/src/Resources/lang/hi_IN/app.php)
- [packages/Webkul/Admin/src/Resources/lang/id_ID/app.php](packages/Webkul/Admin/src/Resources/lang/id_ID/app.php)
- [packages/Webkul/Admin/src/Resources/lang/ja_JP/app.php](packages/Webkul/Admin/src/Resources/lang/ja_JP/app.php)
- [packages/Webkul/Admin/src/Resources/lang/mn_MN/app.php](packages/Webkul/Admin/src/Resources/lang/mn_MN/app.php)
- [packages/Webkul/Admin/src/Resources/lang/nl_NL/app.php](packages/Webkul/Admin/src/Resources/lang/nl_NL/app.php)
- [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php](packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php](packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php](packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php)
- [packages/Webkul/Admin/src/Routes/notification-routes.php](packages/Webkul/Admin/src/Routes/notification-routes.php)
- [packages/Webkul/Notification/src/Events/CreateNotification.php](packages/Webkul/Notification/src/Events/CreateNotification.php)
- [public/themes/admin/default/build/assets/app-45486464.js](public/themes/admin/default/build/assets/app-45486464.js)
- [public/themes/admin/default/build/assets/app-aeb73760.css](public/themes/admin/default/build/assets/app-aeb73760.css)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)

</details>



The Admin Interface in UnoPim is the primary web-based control panel that enables users to manage product information, categories, attributes, and other PIM (Product Information Management) data. This document provides a comprehensive overview of the Admin Interface, including its structure, components, and key functionalities.

For information about the API used for programmatic access to the system, see [API](#8).

## Overview

The Admin Interface serves as the central management console for UnoPim, providing a user-friendly environment for catalog management tasks. It includes:

- Authentication system with secure login and password recovery
- Multi-language support with localization capabilities
- Responsive dashboard with system overview metrics
- Comprehensive notification system
- Dark/light theme support
- Modular design with reusable components

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:1-1463]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:1-177]()

## Interface Layout

The Admin Interface follows a clean, modern layout with several key structural elements:

```mermaid
graph TD
    subgraph "Admin UI Layout"
        AdminUI["Admin Interface"]
        Header["Header Component"]
        Sidebar["Sidebar Navigation"]
        Content["Content Area"]
        
        AdminUI --> Header
        AdminUI --> Sidebar
        AdminUI --> Content
    end
    
    subgraph "Header Elements"
        Header --> Logo["Logo/Brand"]
        Header --> DarkMode["Dark Mode Toggle"]
        Header --> Notif["Notifications"]
        Header --> Profile["Admin Profile"]
    end
    
    subgraph "Sidebar Elements"
        Sidebar --> MenuItems["Dynamic Menu Items"]
    end
    
    subgraph "Content Area"
        Content --> PageTitle["Page Title & Controls"]
        Content --> MainContent["Main Content (DataGrids, Forms, etc.)"]
    end
```

The header contains the system logo, dark mode toggle, notifications icon, and user profile dropdown. The sidebar provides navigation through the system, while the content area displays the active module's interface.

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:5-114]()
- [packages/Webkul/Admin/src/Resources/assets/css/app.css:1-105]()

## Authentication System

The Admin Interface implements a secure authentication system with the following features:

```mermaid
sequenceDiagram
    participant User
    participant LoginPage as "Login Page"
    participant AuthSystem as "Authentication System"
    participant ResetFlow as "Password Reset Flow"
    
    User->>LoginPage: Enter credentials
    LoginPage->>AuthSystem: Process login
    
    alt Valid Credentials
        AuthSystem->>User: Create session & redirect to dashboard
    else Invalid Credentials
        AuthSystem->>LoginPage: Display error message
    end
    
    User->>LoginPage: Click "Forget Password"
    LoginPage->>ResetFlow: Request password reset
    ResetFlow->>User: Send reset email with token
    User->>ResetFlow: Access reset page with token
    User->>ResetFlow: Submit new password
    ResetFlow->>AuthSystem: Update credentials
    AuthSystem->>LoginPage: Redirect to login
```

The system includes:
- Login with email/password
- Password recovery via email
- Password reset functionality
- Session management
- Error handling and validation

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:4-40]()
- [packages/Webkul/Admin/src/Resources/views/users/reset-password/create.blade.php:1-84]()

## Header Component

The header component provides essential global functionality and navigation tools:

### Logo and Branding
The system logo appears in the top-left corner and links to the dashboard. It dynamically changes between light and dark mode versions based on the user's theme preference.

### Dark Mode Toggle
Users can switch between light and dark themes using the toggle button, which updates the UI colors and swaps icons appropriately.

### Notification System
The notification icon displays unread notification count and opens a dropdown with recent notifications when clicked.

### User Profile
The profile section shows the user's avatar (or initial letter if no image is set) and provides access to account settings and logout functions.

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:5-114]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:179-376]()

## Notification System

The notification system provides real-time alerts and updates to administrators:

```mermaid
graph TD
    subgraph "Notification Components"
        NotifIcon["Notification Icon"]
        NotifDropdown["Notification Dropdown"]
        NotifPage["Notifications Page"]
        NotifController["NotificationController"]
        NotifRepo["NotificationRepository"]
        NotifDB[(Database)]
        NotifEvents["Notification Events"]
    end
    
    NotifIcon -->|"Click"| NotifDropdown
    NotifDropdown -->|"View All"| NotifPage
    NotifDropdown -->|"Mark as Read"| NotifController
    NotifPage -->|"AJAX Requests"| NotifController
    
    NotifController -->|"getNotifications()"| NotifRepo
    NotifController -->|"readAllNotifications()"| NotifRepo
    NotifController -->|"viewedNotifications(id)"| NotifRepo
    
    NotifRepo --> NotifDB
    NotifEvents -->|"CreateNotification"| NotifDB
```

Key notification system features:
- Real-time notification counter
- List of recent notifications with timestamp
- Mark single notification as read
- Mark all notifications as read
- Notification detail view with routing to relevant sections
- AJAX-based updates without page reload

Sources:
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:181-258]()
- [packages/Webkul/Admin/src/Resources/views/notifications/index.blade.php:1-84]()
- [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php:1-119]()
- [packages/Webkul/Admin/src/Routes/notification-routes.php:1-20]()
- [packages/Webkul/Notification/src/Events/CreateNotification.php:1-47]()

## Internationalization

The Admin Interface supports multiple languages with a comprehensive localization system:

```mermaid
graph LR
    subgraph "Localization Architecture"
        User["User"]
        LangSetting["UI Locale Setting"]
        LangFiles["Language Files"]
        UI["Admin Interface"]
    end
    
    User -->|"Set Preference"| LangSetting
    LangSetting -->|"Load Translation"| LangFiles
    LangFiles -->|"Render Text"| UI
    
    subgraph "Supported Languages"
        EN["English (en_US)"]
        ZH["Chinese (zh_CN)"]
        FR["French (fr_FR)"]
        DE["German (de_DE)"]
        ES["Spanish (es_ES)"]
        ID["Indonesian (id_ID)"]
        JP["Japanese (ja_JP)"]
        NL["Dutch (nl_NL)"]
        MN["Mongolian (mn_MN)"]
        AR["Arabic (ar_AE)"]
        HI["Hindi (hi_IN)"]
    end
```

The system supports:
- Multiple languages through language files
- User-selectable UI locale preference
- Translations for all UI elements
- Right-to-left (RTL) support for languages like Arabic

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:1-100]()
- [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php:1-100]()
- [packages/Webkul/Admin/src/Resources/lang/fr_FR/app.php:1-100]()
- [packages/Webkul/Admin/src/Resources/lang/de_DE/app.php:1-100]()
- [packages/Webkul/Admin/src/Resources/lang/es_ES/app.php:1-100]()

## UI Components

The Admin Interface uses a modular component architecture built with:

### Core UI Components
- Forms and input controls
- Data grids for tabular data (see [DataGrids](#4.2))
- Modal dialogs and drawers
- Dropdowns and selectors
- Buttons and action elements
- Cards and panels

### Styling and Theming
The interface uses a custom styling system with:
- Tailwind CSS for utility classes
- Custom icon font (unopim-admin)
- Dark and light theme support
- Responsive design for different screen sizes

Sources:
- [packages/Webkul/Admin/src/Resources/assets/css/app.css:1-105]()
- [public/themes/admin/default/build/manifest.json:1-107]()
- [public/themes/admin/default/build/assets/app-aeb73760.css:1-76275]()
- [public/themes/admin/default/build/assets/app-45486464.js:1-497509]()

## JavaScript Functionality

The Admin Interface leverages modern JavaScript frameworks and libraries:

### Vue.js Integration
Many interactive components are built as Vue components, providing:
- Reactive data binding
- Component-based architecture
- Event-driven interactions

### Special Features
- TributeJS for @mentions and autocomplete functionality
- WYSIWYG editor integration
- Form validation
- AJAX-based interactions
- Dark mode support with theme switching

Sources:
- [packages/Webkul/Admin/src/Resources/assets/js/plugins/tribute.js:1-33]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:260-375]()

## Dashboard

The dashboard provides an overview of key metrics and quick access to major system functions:

- Catalog details (products, categories, attributes, families)
- Settings information (locales, currencies, channels)
- User-specific greeting and context
- Quick access to important functions

The dashboard serves as the landing page after login and provides a central hub for navigation.

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:80-96]()

## Account Management

Administrators can manage their own account settings through the Admin UI:

- Update profile information
- Change password
- Upload profile image
- Set UI locale preference
- Set timezone preference

Sources:
- [packages/Webkul/Admin/src/Resources/lang/en_US/app.php:59-77]()

## Technical Implementation

The Admin Interface is built using:

- Laravel PHP framework for backend logic
- Vue.js for interactive components
- Tailwind CSS for styling
- Blade templates for views
- Custom icon font for iconography

The architecture follows a modular approach with:
- Controllers handling HTTP requests
- Blade views for templating
- Vue components for interactive elements
- Language files for internationalization
- Route definitions for navigation

Sources:
- [packages/Webkul/Admin/src/Http/Controllers/NotificationController.php:1-78]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:1-377]()
- [packages/Webkul/Admin/src/Routes/notification-routes.php:1-20]()

## Summary

The Admin Interface provides a comprehensive solution for managing product information within the UnoPim system. Its modular design, responsive layout, and rich feature set deliver a user-friendly experience for administrators, while its technical implementation ensures performance, security, and scalability.

---

