<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 7 Time Tracking System · fetched 2026-11-17 -->

# Time Tracking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.html](apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.html)
- [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.scss](apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.scss)
- [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts](apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts)
- [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot.module.ts](apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot.module.ts)
- [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.html](apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.html)
- [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.scss](apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.scss)
- [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts](apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts)
- [packages/ui-core/shared/src/lib/components/avatar/avatar.component.html](packages/ui-core/shared/src/lib/components/avatar/avatar.component.html)
- [packages/ui-core/shared/src/lib/components/avatar/avatar.component.scss](packages/ui-core/shared/src/lib/components/avatar/avatar.component.scss)
- [packages/ui-core/shared/src/lib/components/avatar/avatar.component.ts](packages/ui-core/shared/src/lib/components/avatar/avatar.component.ts)
- [packages/ui-core/shared/src/lib/table-components/picture-name-tags/picture-name-tags.component.ts](packages/ui-core/shared/src/lib/table-components/picture-name-tags/picture-name-tags.component.ts)

</details>



This page covers the end-to-end time tracking system in Ever Gauzy: from how the dashboard visualizes tracking statistics, to how screenshots and activity data are captured, stored, and displayed. It also explains the filtering and payload construction mechanisms shared across these views.

For the desktop timer application that captures raw time data and sends it to the API, see [Desktop Applications](#6). For the timer state machine and backend `TimerService`, see [Timer State Management and Workflows](#7.3). For backend statistic query services, see [Time Log Backend Services](#7.4). For timesheet views (daily, weekly, calendar, approvals), see [Timesheet Views](#7.5).

---

## System Overview

The time tracking system spans three runtime layers that interact to produce the complete tracking experience:

**End-to-End Time Tracking Data Flow**

```mermaid
flowchart TD
    DT["apps/desktop-timer\n(Electron app)"] -->|"POST /api/time-tracking/time-slots"| API["apps/api\n(NestJS)"]
    API -->|"persists TimeSlot, Screenshot entities"| DB[("PostgreSQL / SQLite")]
    DB -->|"StatisticService queries"| API
    API -->|"ICountsStatistics, ITimeSlotStatistics, IActivitiesStatistics, ..."| WEB["apps/gauzy\n(Angular web)"]
    WEB --> DASH["TimeTrackingComponent\n(/pages/dashboard/time-tracking)"]
    WEB --> SC["ScreenshotComponent\n(/pages/employees/activity/screenshots)"]
    WEB --> TS["Timesheet views\n(/pages/employees/timesheets)"]
```

Sources: [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:1-50](), [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts:1-40]()

---

## Time Tracking Dashboard

The primary entry point for time tracking statistics in the web UI is `TimeTrackingComponent`, declared at [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts]().

### Dashboard Architecture

**TimeTrackingComponent — Dependencies and Data Sources**

```mermaid
flowchart TD
    TTC["TimeTrackingComponent"] -->|"injects"| TSS["TimesheetStatisticsService"]
    TTC -->|"injects"| WS["WidgetService"]
    TTC -->|"injects"| WNS["WindowService"]
    TTC -->|"injects"| DRPB["DateRangePickerBuilderService"]
    TTC -->|"reads selectedOrganization, selectedEmployee, selectedTeam, selectedProject"| STORE["Store"]
    TTC -->|"injects"| TZS["TimeZoneService"]

    TSS -->|"GET"| EP1["/api/timesheet/statistics/counts"]
    TSS -->|"GET"| EP2["/api/timesheet/statistics/time-slots"]
    TSS -->|"GET"| EP3["/api/timesheet/statistics/activities"]
    TSS -->|"GET"| EP4["/api/timesheet/statistics/projects"]
    TSS -->|"GET"| EP5["/api/timesheet/statistics/tasks"]
    TSS -->|"GET"| EP6["/api/timesheet/statistics/manual-times"]
    TSS -->|"GET"| EP7["/api/timesheet/statistics/members"]
```

Sources: [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:153-170]()

---

### Widget and Window Layout

The dashboard splits its UI into two groups of panels:

- **Widgets** — small summary cards at the top, managed by `WidgetService`. Each card represents a count or aggregate metric.
- **Windows** — larger detail panels below, managed by `WindowService`. Each panel shows a list of recent data.

Both widgets and windows are represented as `GuiDrag` objects with a `position` index and a `hide` flag. The `Windows` enum at [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:78-85]() maps position numbers to panel types:

| Enum Value | Position | Panel Content |
|---|---|---|
| `RECENT_ACTIVITIES` | 0 | Screenshot time slot previews per employee |
| `MANUAL_TIMES` | 1 | Manually entered time log entries |
| `TASKS` | 2 | Top tasks by time spent |
| `PROJECTS` | 3 | Projects by time spent |
| `APPS_URLS` | 4 | App/URL activity breakdown |
| `MEMBERS` | 5 | Team members with today/week stats |

Widgets are defined in order in the template at [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.html:72-214]() using `gaWidgetTemplate` directives. Windows follow at lines 216–648 using `gaWindowTemplate` directives. The `WidgetService.save()` and `WindowService.save()` calls persist visibility state between sessions.

Users can show/hide individual panels via the "Manage Widget" popover, which calls `updateWidgetVisibility()` or `updateWindowVisibility()`.

Sources: [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:78-85](), [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.html:72-215]()

---

### Filter Payload Construction

`preparePayloads()` at [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:284-315]() builds the shared `ITimeLogFilters` object used by all statistics API calls.

```mermaid
flowchart TD
    STORE["Store\n(selectedOrganization, selectedEmployee, selectedProject, selectedTeam)"] --> PREP
    DRPB["DateRangePickerBuilderService\n(selectedDateRange$)"] --> PREP
    TZS["TimeZoneService\n(currentTimeZone)"] --> PREP
    PREP["preparePayloads()"] -->|"emits on"| PL["payloads$: BehaviorSubject&lt;ITimeLogFilters&gt;"]
    PL -->|"triggers"| LOGS["logs$: Subject&lt;any&gt;"]
    LOGS -->|"debounced 200ms"| GS["getStatistics()"]
```

The constructed payload includes:

| Field | Source |
|---|---|
| `tenantId`, `organizationId` | `Store.selectedOrganization` |
| `startDate`, `endDate` | `DateRangePickerBuilderService`, converted to UTC via `toUtcOffset()` |
| `todayStart`, `todayEnd` | `moment().startOf/endOf('day')`, converted to UTC |
| `timeZone` | `TimeZoneService.currentTimeZone` |
| `employeeIds` | `Store.selectedEmployee` (optional) |
| `projectIds` | `Store.selectedProject` (optional) |
| `teamIds` | `Store.selectedTeam` (optional) |

When a specific employee or project is selected from the header, the corresponding widgets/windows are automatically hidden via `WidgetService.hideWidget()` and `WindowService.hideWindow()`.

Sources: [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:284-315]()

---

### Statistics Fetching Pattern

`getStatistics()` at [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:264-277]() calls all seven data methods concurrently using `Promise.allSettled`, ensuring one failure does not prevent the others from completing.

Each method checks if its target window or widget is hidden before making a network request. For example, `getTimeSlots()` returns early if `Windows.RECENT_ACTIVITIES` is hidden. This avoids unnecessary API calls for panels the user has dismissed.

The methods and what they load:

| Method | Service Call | Result stored in |
|---|---|---|
| `getCounts()` | `TimesheetStatisticsService.getCounts()` | `this.counts: ICountsStatistics` |
| `getTimeSlots()` | `TimesheetStatisticsService.getTimeSlots()` | `this.timeSlotEmployees: ITimeSlotStatistics[]` |
| `getActivities()` | `TimesheetStatisticsService.getActivities()` | `this.activities: IActivitiesStatistics[]` |
| `getProjects()` | `TimesheetStatisticsService.getProjects()` | `this.projects: IProjectsStatistics[]` |
| `getTasks()` | `TimesheetStatisticsService.getTasksStatistics()` | `this.tasks: ITasksStatistics[]` |
| `getManualTimes()` | `TimesheetStatisticsService.getManualTimes()` | `this.manualTimes: IManualTimesStatistics[]` |
| `getMembers()` | `TimesheetStatisticsService.getMembers()` | `this.members: IMembersStatistics[]` |

Sources: [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:264-499]()

---

### Auto-Refresh

`setAutoRefresh(value: boolean)` at [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:322-335]() creates an RxJS `timer(0, 60000 * 5)` subscription that emits `logs$.next(true)` every 5 minutes. The user can toggle auto-refresh with an `nb-toggle` in the header, or disable it to use the manual "Refresh" button. The auto-refresh subscription is replaced each time `setAutoRefresh` is called and is also triggered on organization/employee/date-range context changes.

Sources: [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:322-335](), [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.html:41-62]()

---

### Date Range Period Classification

The computed `selectedPeriod` getter returns a `RangePeriod` enum value used to adapt widget titles and empty-state messages:

| `RangePeriod` | Condition |
|---|---|
| `DAY` | `startDate === endDate` (0 days difference) |
| `WEEK` | exactly 6 days difference |
| `PERIOD` | anything else |

Sources: [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:531-548]()

---

## Screenshots and Activity Monitoring

`ScreenshotComponent` at [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts]() implements the `/pages/employees/activity/screenshots` view. It fetches time slot data with screenshots and groups them by hour.

### ScreenshotComponent Architecture

**ScreenshotComponent — Fetch, Group, and Display Flow**

```mermaid
flowchart TD
    BSF["BaseSelectorFilterComponent\n(base class)"] --> SC["ScreenshotComponent"]
    SC -->|"injects"| TSvc["TimesheetService"]
    SC -->|"injects"| GS["GalleryService"]
    SC -->|"injects"| TFS["TimesheetFilterService"]
    SC -->|"@ViewChild"| GFC["GauzyFiltersComponent"]

    SC -->|"subject$.next()"| PREP["prepareRequest()"]
    PREP -->|"IGetTimeSlotInput\n(includes 'screenshots', 'timeLogs', 'employee.user')"| PL["payloads$: BehaviorSubject&lt;ITimeLogFilters&gt;"]
    PL -->|"triggers"| SS["screenshots$: Subject&lt;boolean&gt;"]
    SS -->|"calls"| GTS["getTimeSlotsScreenshots()"]
    GTS -->|"TimesheetService.getTimeSlots(payloads)"| API["GET /api/timesheet/time-slots"]
    API -->|"ITimeSlot[]"| GTS
    GTS -->|"groupTimeSlots(timeSlots)"| MAP["IScreenshotMap[]\n(grouped by hour)"]
    MAP -->|"*ngFor"| ITEM["ngx-screenshots-item\n(ScreenshotsItemComponent)"]
```

Sources: [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts:53-100]()

---

### Time Slot Grouping

`groupTimeSlots()` at [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts:282-342]() transforms a flat `ITimeSlot[]` into `IScreenshotMap[]` for display.

The grouping logic:

1. Groups `ITimeSlot` records by the **hour** of `startedAt` (adjusted to `filters.timeZone`).
2. Within each hour group, further sub-groups by 10-minute intervals: `'00'`, `'10'`, `'20'`, `'30'`, `'40'`, `'50'`.
3. For slots where multiple employees worked the same minute interval, aggregates their employee records into a `timeSlot.employees` array.
4. Produces an `IScreenshotMap` with `startTime`, `endTime`, and the 6-entry `timeSlots` array (one per 10-minute slot, `null` if no data).
5. Collects all `screenshot.thumbUrl` and `screenshot.fullUrl` values into `screenshotsUrls` for the gallery.

**IScreenshotMap Structure**

```mermaid
classDiagram
    class IScreenshotMap {
        +string startTime
        +string endTime
        +ITimeSlot[] timeSlots
    }
    class ITimeSlot {
        +string id
        +Date startedAt
        +IScreenshot[] screenshots
        +IEmployee[] employees
    }
    class IScreenshot {
        +string thumbUrl
        +string fullUrl
    }
    IScreenshotMap "1" --> "6" ITimeSlot : "10-min slots"
    ITimeSlot "1" --> "*" IScreenshot : "captures"
```

Sources: [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts:282-342]()

---

### Bulk Deletion

`deleteSlots()` at [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts:244-273]() handles bulk deletion of selected time slots:

1. Opens `DeleteConfirmationComponent` dialog.
2. On confirmation, extracts the IDs of all checked entries from `this.selectedIds`.
3. Calls `TimesheetService.deleteTimeSlots({ ids, organizationId, tenantId })`.
4. Calls `_deleteScreenshotGallery(ids)` to remove the corresponding items from `GalleryService`.
5. Re-triggers `screenshots$.next(true)` to reload the view.

Selection state is tracked in `this.selectedIds: Record<string, boolean>`. The `selectedIdsCount` property drives the bulk-action bar in the template (shown when `selectedIdsCount > 0`).

Sources: [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts:244-273]()

---

### Screenshot Module

`ScreenshotModule` at [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot.module.ts]() declares `ScreenshotComponent` and imports:

- `DailyStatisticsModule` — `ga-daily-statistics` summary bar at the top of the page
- `GalleryModule` — lightbox gallery for full-size screenshot viewing
- `GauzyFiltersModule` — `ngx-gauzy-filters` filter bar (date range, employee, project, source, log type, activity level)
- `ScreenshotsItemModule` — `ngx-screenshots-item` tile component
- `ViewTimeLogModalModule` — time log edit modal

Sources: [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot.module.ts:1-36]()

---

## Key Data Interfaces

These TypeScript interfaces from `@gauzy/contracts` are central to time tracking data flow:

| Interface | Purpose |
|---|---|
| `ITimeLogFilters` | Shared filter payload passed to all statistics and timesheet endpoints |
| `ITimeLogTodayFilters` | Extends filters with `todayStart` / `todayEnd` for "today" widgets |
| `ICountsStatistics` | `employeesCount`, `projectsCount`, `todayActivities`, `todayDuration`, `weekDuration`, `weekActivities` |
| `ITimeSlotStatistics` | Per-employee time slot preview with `timeSlots[]` and `user` info |
| `IActivitiesStatistics` | App/URL activity with `duration` and computed `durationPercentage` |
| `IProjectsStatistics` | Project name, total `duration`, computed `durationPercentage` |
| `ITasksStatistics` | Task title, `duration`, computed `durationPercentage` |
| `IManualTimesStatistics` | Manual time log with `user`, `project`, `duration`, `startedAt` |
| `IMembersStatistics` | Employee `todayTime`, `weekTime`, and `weekHours` (per-day breakdown) |
| `IScreenshotMap` | Grouped time slots for the screenshot grid view |
| `IGetTimeSlotInput` | Request parameters for `/api/timesheet/time-slots` including `relations` |

Sources: [apps/gauzy/src/app/pages/dashboard/time-tracking/time-tracking.component.ts:23-46](), [apps/gauzy/src/app/pages/employees/activity/screenshot/screenshot/screenshot.component.ts:11-19]()

---

## Related Sub-Pages

| Sub-page | What it covers |
|---|---|
| [Time Tracking Dashboard and Statistics](#7.1) | Full detail on `TimeTrackingComponent`, all widgets, and `getStatistics` mechanics |
| [Screenshots and Activity Monitoring](#7.2) | `ScreenshotComponent`, `ScreenshotsItemComponent`, `ViewScreenshotsModalComponent`, and `GalleryComponent` |
| [Timer State Management and Workflows](#7.3) | `TimerStartMode`, `IgnitionState`, `toggleStart`, IPC events, and backend `TimerService` |
| [Time Log Backend Services](#7.4) | `StatisticService`, `TimeLog` entity, time slot create handler, and query helpers |
| [Timesheet Views](#7.5) | Daily, Weekly, Calendar, and Approvals views; `EditTimeLogModalComponent`; `GauzyFiltersComponent` |

---

