<!-- source: DeepWiki mcp.deepwiki.com · repo Volmarg/personal-management-system · page 4 Calendar and Scheduling · fetched 2026-11-12 -->

# Calendar and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/app.css](public/assets/app.css)
- [public/assets/app.js](public/assets/app.js)
- [public/assets/manifest.json](public/assets/manifest.json)
- [public/assets/service-worker.js](public/assets/service-worker.js)
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts](src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts)
- [src/assets/scss/index.scss](src/assets/scss/index.scss)
- [src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss](src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss)
- [templates/modules/my-schedules/my-schedules.twig](templates/modules/my-schedules/my-schedules.twig)

</details>



This document provides a technical overview of the Calendar and Scheduling system in the Personal Management System. The calendar system allows users to create, manage, and visualize schedules across different calendar categories with various views and reminder functionality.

## Overview

The Calendar and Scheduling module is built on top of the TUI Calendar library, with custom frontend services to handle user interactions and backend integration. It supports multiple views (daily, weekly, and monthly), different calendar categories with color-coding, schedule creation with reminders, and searching capabilities.

```mermaid
graph TD
    subgraph "Frontend Components"
        A["TuiCalendarService"]
        B["TUI Calendar Library"]
        C["Calendar Template"]
        D["Calendar Settings Modal"]
    end
    
    subgraph "Backend Services"
        E["Schedule Controllers"]
        F["Schedule Repository"]
        G["Reminder System"]
    end
    
    subgraph "Database"
        H["Schedule Entities"]
    end
    
    A -->|"initializes"| B
    A -->|"interacts with"| C
    C -->|"includes"| D
    A -->|"AJAX calls"| E
    E -->|"uses"| F
    F -->|"persists"| H
    E -->|"triggers"| G
    G -->|"based on"| H
```

Sources: 
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:34-113]()
- [templates/modules/my-schedules/my-schedules.twig:11-201]()

## Core Components

### TuiCalendarService

The `TuiCalendarService` is the central JavaScript service that manages calendar initialization, event handling, and data communication with the backend. It's responsible for:

1. Creating and configuring the calendar instance
2. Loading schedules from the backend
3. Handling user interactions (create, update, delete schedules)
4. Managing calendar views and navigation
5. Supporting schedule search functionality

```mermaid
classDiagram
    class TuiCalendarService {
        -DATA_ATTRIBUTES
        -ACTION_CONSTANTS
        -SELECTORS
        -bootstrapNotify
        -dialog
        -lastClickedScheduleId
        -lastSearchedSchedule
        +init()
        -handleAllCalendarDomElements()
        -createCalendarInstance()
        -insertSchedulesIntoCalendarInstance()
        -applyBuiltInEventsToCalendarInstance()
        -saveSchedule()
        -deleteSchedule()
        -modifyScheduleCreationAndDetailPopup()
        -attachActionMoveNext()
        -attachActionMovePrevious()
        -attachActionToday()
        -attachActionViewMonthly()
        -attachActionViewWeekly()
        -attachActionViewToday()
    }

    class Calendar {
        +createSchedules()
        +deleteSchedule()
        +getViewName()
        +changeView()
        +on()
    }

    TuiCalendarService --> Calendar : creates and configures
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:35-165]()
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:170-214]()
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:222-330]()

### Calendar User Interface

The calendar UI is composed of two main sections:

1. **Left sidebar** - Contains controls for:
   - Adding new schedules
   - Accessing calendar settings
   - Changing calendar views
   - Navigation (previous, today, next)
   - Calendar list for filtering schedules by calendar

2. **Main calendar area** - Displays the calendar with:
   - Date range header
   - Search functionality
   - The calendar grid with schedules

```mermaid
graph TD
    subgraph "Calendar UI Structure"
        A["Calendar Page"]
        B["Left Sidebar"]
        C["Main Calendar Area"]
        
        A --> B
        A --> C
        
        B --> D["Add Schedule Button"]
        B --> E["Settings Button"]
        B --> F["View Options"]
        B --> G["Navigation Controls"]
        B --> H["Calendar List"]
        
        C --> I["Date Range Header"]
        C --> J["Search Bar"]
        C --> K["TUI Calendar Instance"]
        
        K --> L["Daily View"]
        K --> M["Weekly View"]
        K --> N["Monthly View"]
    end
```

Sources:
- [templates/modules/my-schedules/my-schedules.twig:26-189]()
- [src/assets/scss/libs/customization-for-liblaries/tui-calendar.scss:1-296]()

## Schedule Management

### Schedule Data Structure

Each schedule in the system contains the following key information:

- ID - Unique identifier
- Title - Schedule title
- Body - Detailed description
- Start time - When the schedule begins
- End time - When the schedule ends
- Calendar ID - Which calendar it belongs to
- Color settings - Visual representation colors
- Reminders - Optional recurring reminders (stored as a comma-separated string)

```mermaid
classDiagram
    class ScheduleDto {
        +id: string
        +title: string
        +body: string
        +start: Date
        +end: Date
        +calendarId: string
        +calendarColor: string
        +category: string
        +location: string
        +remindersDatesAsString(): string
    }

    class ISchedule {
        +id: string
        +title: string
        +body: string
        +start: Date
        +end: Date
        +calendarId: string
        +color: string
        +bgColor: string
        +dragBgColor: string
        +borderColor: string
        +category: string
        +location: string
        +recurrenceRule: string
    }

    ScheduleDto --> ISchedule : converts to
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:190-210]()

### Creating and Updating Schedules

The system provides an interactive way to create and update schedules:

1. Users can add schedules by:
   - Clicking the "Add Schedule" button
   - Clicking on a specific time slot in the calendar

2. The schedule creation popup allows setting:
   - Title
   - Start/end times
   - Calendar category
   - Location
   - Description
   - Reminders

3. When a schedule is created or updated, the changes are:
   - Applied to the calendar UI immediately
   - Sent to the backend via AJAX for persistence
   - Reflected in all views automatically

```mermaid
sequenceDiagram
    participant User
    participant Calendar as "TUI Calendar"
    participant Service as "TuiCalendarService"
    participant Backend as "Schedule Controller"
    participant DB as "Database"

    User->>Calendar: Click "Add Schedule" or time slot
    Calendar->>User: Display schedule popup
    User->>Calendar: Fill schedule details
    Calendar->>Service: beforeCreateSchedule event
    Service->>Service: Collect form data
    Service->>Backend: POST /modules/schedules/save-schedule
    Backend->>DB: Store schedule
    Backend->>Service: Return success response
    Service->>Calendar: Create schedule in UI
    Calendar->>User: Display updated calendar
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:227-246]()
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:247-286]()

## Calendar Views and Navigation

### View Types

The calendar supports three main view types:

1. **Daily View** - Detailed view of a single day with hourly slots
2. **Weekly View** - Seven-day view with daily columns and hourly rows
3. **Monthly View** - Traditional month calendar with day cells

View switching is handled through the UI controls in the left sidebar, and each view provides appropriate interactions for creating and viewing schedules.

### Navigation Controls

Users can navigate through time using:

- **Previous** button - Move to previous day/week/month
- **Today** button - Jump to the current day
- **Next** button - Move to next day/week/month

The system automatically updates the date range header when navigation occurs.

```mermaid
graph LR
    A["User"] --> B["Navigation Controls"]
    
    B --> C["Previous"]
    B --> D["Today"]
    B --> E["Next"]
    
    C --> F["TuiCalendarService.attachActionMovePrevious()"]
    D --> G["TuiCalendarService.attachActionToday()"]
    E --> H["TuiCalendarService.attachActionMoveNext()"]
    
    F --> I["Calendar.prev()"]
    G --> J["Calendar.today()"]
    H --> K["Calendar.next()"]
    
    I --> L["Update Date Range Display"]
    J --> L
    K --> L
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:158-164]()
- [templates/modules/my-schedules/my-schedules.twig:60-96]()
- [templates/modules/my-schedules/my-schedules.twig:100-136]()

## Search Functionality

The calendar includes a search feature that allows users to quickly find schedules. When a schedule is found through search:

1. The matching schedule is highlighted in the calendar
2. The calendar automatically scrolls to show the schedule
3. Visual feedback is provided to help identify the found schedule

```mermaid
sequenceDiagram
    participant User
    participant SearchInput
    participant Service as "TuiCalendarService"
    participant Backend as "Backend API"
    participant Calendar as "Calendar UI"

    User->>SearchInput: Enter search term
    SearchInput->>Service: Get search term
    Service->>Backend: Get matching schedules
    Backend->>Service: Return matches
    Service->>SearchInput: Display autocomplete results
    User->>SearchInput: Select a result
    SearchInput->>Service: Set lastSearchedSchedule
    Service->>Calendar: Mark and scroll to schedule
    Calendar->>User: Display highlighted schedule
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:306-322]()
- [templates/modules/my-schedules/my-schedules.twig:177-183]()

## Calendar Categories

The system supports multiple calendar categories, each with its own color scheme. Users can:

1. Create and manage calendar categories
2. Assign schedules to specific calendars
3. Filter the view to show/hide specific calendars
4. Assign different colors to different calendars for visual organization

```mermaid
graph TD
    A["Calendar Categories"] --> B["Calendar List"]
    B --> C["View All Checkbox"]
    B --> D["Individual Calendar Items"]
    
    D --> E["Toggle Visibility"]
    D --> F["Color Indicator"]
    D --> G["Calendar Name"]
    
    H["Schedule"] --> I["Belongs to Calendar"]
    I --> D
    
    J["Calendar Settings Modal"] --> K["Create/Edit Calendars"]
    K --> D
```

Sources:
- [templates/modules/my-schedules/my-schedules.twig:141-165]()
- [templates/modules/my-schedules/my-schedules.twig:196-197]()

## Integration with Other Components

The Calendar and Scheduling module integrates with several other components of the Personal Management System:

1. **Notification System** - For displaying alerts and confirmations
2. **Dialog System** - For interactive modals and confirmations
3. **Autocomplete Service** - For search functionality
4. **Backend API** - For persistent storage of schedules and calendars

These integrations allow the calendar to function as part of the larger system while maintaining separation of concerns.

## Technical Implementation

### Initialization Process

When the calendar page loads, the following initialization sequence occurs:

1. The `TuiCalendarService.init()` method is called
2. DOM elements with the attribute `data-is-tui-calendar` are identified
3. For each matching element:
   - A calendar instance is created
   - Calendar categories are loaded and inserted
   - Schedules are fetched from the backend and rendered
   - Event handlers are attached
   - UI customizations are applied

```mermaid
flowchart TD
    A["Page Load"] --> B["TuiCalendarService.init()"]
    B --> C["Find data-is-tui-calendar elements"]
    C --> D["For each element"]
    D --> E["createCalendarInstance()"]
    E --> F["insertICalendarsIntoCalendarInstance()"]
    F --> G["updateShownDate()"]
    G --> H["insertSchedulesIntoCalendarInstance()"]
    H --> I["setLastUsedScheduleId()"]
    I --> J["applyBuiltInEventsToCalendarInstance()"]
    J --> K["Attach UI logic (search, buttons, etc.)"]
    K --> L["modifyScheduleCreationAndDetailPopup()"]
```

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:114-166]()

### Event Handling System

The calendar implements a comprehensive event handling system based on the TUI Calendar library's event model. Key events include:

- `beforeCreateSchedule` - Triggered when creating a new schedule
- `beforeUpdateSchedule` - Triggered when updating an existing schedule
- `beforeDeleteSchedule` - Triggered when deleting a schedule
- `clickSchedule` - Triggered when clicking on a schedule
- `afterRenderSchedule` - Triggered after a schedule is rendered

These events are used to implement the interactive behaviors of the calendar while maintaining synchronization with the backend data.

Sources:
- [src/assets/scripts/libs/tui-calendar/TuiCalendarService.ts:222-330]()

## Summary

The Calendar and Scheduling module provides a powerful and flexible system for managing personal schedules within the Personal Management System. Its key strengths include:

1. Interactive UI with multiple views (daily, weekly, monthly)
2. Support for multiple calendar categories with color coding
3. Comprehensive schedule management (create, update, delete)
4. Search functionality for quick access to schedules
5. Integration with the backend for persistent storage

The implementation leverages the TUI Calendar library while adding custom logic for backend integration and enhanced user experience.

---

