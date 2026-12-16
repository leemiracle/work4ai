<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 7 Admin Controls · fetched 2026-11-12 -->

# Admin Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/activities/activities.module.ts](apps/api/src/app/activities/activities.module.ts)
- [apps/api/src/app/admin/admin.controller.ts](apps/api/src/app/admin/admin.controller.ts)
- [apps/api/src/app/admin/admin.service.ts](apps/api/src/app/admin/admin.service.ts)
- [apps/api/src/app/admin/queue/queue.controller.ts](apps/api/src/app/admin/queue/queue.controller.ts)
- [apps/api/src/app/admin/queue/queue.module.ts](apps/api/src/app/admin/queue/queue.module.ts)
- [apps/api/src/app/admin/queue/queue.service.ts](apps/api/src/app/admin/queue/queue.service.ts)
- [apps/api/src/app/app.controller.ts](apps/api/src/app/app.controller.ts)
- [apps/api/src/app/cache/cache.controller.ts](apps/api/src/app/cache/cache.controller.ts)
- [apps/api/src/app/platform/platform.controller.ts](apps/api/src/app/platform/platform.controller.ts)
- [apps/api/src/app/platform/platform.service.ts](apps/api/src/app/platform/platform.service.ts)
- [apps/api/src/events/events.module.ts](apps/api/src/events/events.module.ts)
- [apps/api/src/services/symbol-profile/symbol-profile.service.ts](apps/api/src/services/symbol-profile/symbol-profile.service.ts)
- [apps/client/src/app/components/admin-jobs/admin-jobs.component.ts](apps/client/src/app/components/admin-jobs/admin-jobs.component.ts)
- [apps/client/src/app/components/admin-jobs/admin-jobs.html](apps/client/src/app/components/admin-jobs/admin-jobs.html)
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts](apps/client/src/app/components/admin-market-data/admin-market-data.component.ts)
- [apps/client/src/app/components/admin-market-data/admin-market-data.html](apps/client/src/app/components/admin-market-data/admin-market-data.html)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.scss](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.scss)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts)
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html](apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.html)
- [apps/client/src/app/components/admin-overview/admin-overview.component.ts](apps/client/src/app/components/admin-overview/admin-overview.component.ts)
- [apps/client/src/app/components/admin-overview/admin-overview.html](apps/client/src/app/components/admin-overview/admin-overview.html)
- [apps/client/src/app/components/admin-platform/admin-platform.component.html](apps/client/src/app/components/admin-platform/admin-platform.component.html)
- [apps/client/src/app/components/admin-platform/admin-platform.component.ts](apps/client/src/app/components/admin-platform/admin-platform.component.ts)
- [apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.component.ts](apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.component.ts)
- [apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.html](apps/client/src/app/components/admin-platform/create-or-update-platform-dialog/create-or-update-platform-dialog.html)
- [apps/client/src/app/components/admin-settings/admin-settings.component.html](apps/client/src/app/components/admin-settings/admin-settings.component.html)
- [apps/client/src/app/components/admin-settings/admin-settings.component.scss](apps/client/src/app/components/admin-settings/admin-settings.component.scss)
- [apps/client/src/app/components/admin-settings/admin-settings.component.ts](apps/client/src/app/components/admin-settings/admin-settings.component.ts)
- [apps/client/src/app/components/admin-tag/admin-tag.component.html](apps/client/src/app/components/admin-tag/admin-tag.component.html)
- [apps/client/src/app/components/admin-tag/admin-tag.component.ts](apps/client/src/app/components/admin-tag/admin-tag.component.ts)
- [apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.component.ts](apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.component.ts)
- [apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.html](apps/client/src/app/components/admin-tag/create-or-update-tag-dialog/create-or-update-tag-dialog.html)
- [apps/client/src/app/components/admin-users/admin-users.component.ts](apps/client/src/app/components/admin-users/admin-users.component.ts)
- [apps/client/src/app/components/admin-users/admin-users.html](apps/client/src/app/components/admin-users/admin-users.html)
- [apps/client/src/app/components/user-detail-dialog/interfaces/interfaces.ts](apps/client/src/app/components/user-detail-dialog/interfaces/interfaces.ts)
- [apps/client/src/app/components/user-detail-dialog/user-detail-dialog.component.scss](apps/client/src/app/components/user-detail-dialog/user-detail-dialog.component.scss)
- [apps/client/src/app/components/user-detail-dialog/user-detail-dialog.component.ts](apps/client/src/app/components/user-detail-dialog/user-detail-dialog.component.ts)
- [apps/client/src/app/components/user-detail-dialog/user-detail-dialog.html](apps/client/src/app/components/user-detail-dialog/user-detail-dialog.html)
- [libs/common/src/lib/helper.spec.ts](libs/common/src/lib/helper.spec.ts)
- [libs/common/src/lib/interfaces/admin-data.interface.ts](libs/common/src/lib/interfaces/admin-data.interface.ts)
- [libs/common/src/lib/interfaces/admin-jobs.interface.ts](libs/common/src/lib/interfaces/admin-jobs.interface.ts)
- [libs/common/src/lib/interfaces/admin-market-data.interface.ts](libs/common/src/lib/interfaces/admin-market-data.interface.ts)
- [libs/common/src/lib/interfaces/admin-user.interface.ts](libs/common/src/lib/interfaces/admin-user.interface.ts)
- [libs/common/src/lib/interfaces/responses/admin-user-response.interface.ts](libs/common/src/lib/interfaces/responses/admin-user-response.interface.ts)
- [libs/common/src/lib/interfaces/responses/admin-users-response.interface.ts](libs/common/src/lib/interfaces/responses/admin-users-response.interface.ts)
- [libs/common/src/lib/interfaces/scraper-configuration.interface.ts](libs/common/src/lib/interfaces/scraper-configuration.interface.ts)

</details>



This document covers the administrative functionality within Ghostfolio that allows system administrators to manage various aspects of the application. The Admin Controls provide interfaces for user management, market data administration, system settings configuration, and maintenance operations.

The Admin Controls are accessible only to users with the appropriate permissions and serve as the central management console for Ghostfolio administrators.

## Architecture Overview

The Admin Controls system consists of several components working together to provide comprehensive administrative capabilities, with a focus on market data management, asset profile administration, and data gathering operations.

### Component Architecture

```mermaid
graph TD
    subgraph "Frontend Components"
        GfAdminMarketDataComponent["GfAdminMarketDataComponent"]
        GfAssetProfileDialogComponent["GfAssetProfileDialogComponent"]
        GfCreateAssetProfileDialogComponent["GfCreateAssetProfileDialogComponent"]
        GfAdminOverviewComponent["GfAdminOverviewComponent"]
        GfAdminUsersComponent["GfAdminUsersComponent"]
    end

    subgraph "Frontend Services"
        AdminService_UI["AdminService<br/>(libs/ui/services)"]
        AdminMarketDataService["AdminMarketDataService"]
        DataService["DataService"]
    end

    subgraph "API Endpoints"
        AdminController["AdminController<br/>/api/v1/admin"]
        GET_admin["/admin"]
        GET_market_data["/admin/market-data"]
        POST_gather["/admin/gather"]
        POST_profile_data["/admin/gather/profile-data"]
        PATCH_profile_data["/admin/market-data/:dataSource/:symbol"]
        DELETE_profile_data["/admin/market-data/:dataSource/:symbol"]
    end

    subgraph "Backend Services"
        AdminService_Backend["AdminService<br/>(apps/api/admin)"]
        SymbolProfileService["SymbolProfileService"]
        MarketDataService["MarketDataService"]
        DataGatheringService["DataGatheringService"]
        DataProviderService["DataProviderService"]
        PropertyService["PropertyService"]
    end

    subgraph "Database Tables"
        SymbolProfile["SymbolProfile"]
        MarketData["MarketData"]
        Property["Property"]
        Order["Order (activities)"]
    end

    GfAdminMarketDataComponent --> AdminService_UI
    GfAssetProfileDialogComponent --> AdminService_UI
    GfAssetProfileDialogComponent --> AdminMarketDataService
    AdminService_UI --> AdminController

    AdminController --> GET_admin
    AdminController --> GET_market_data
    AdminController --> POST_gather
    AdminController --> POST_profile_data
    AdminController --> PATCH_profile_data
    AdminController --> DELETE_profile_data

    GET_admin --> AdminService_Backend
    GET_market_data --> AdminService_Backend
    POST_gather --> DataGatheringService
    POST_profile_data --> DataGatheringService
    PATCH_profile_data --> AdminService_Backend
    DELETE_profile_data --> AdminService_Backend

    AdminService_Backend --> SymbolProfileService
    AdminService_Backend --> MarketDataService
    AdminService_Backend --> DataGatheringService
    AdminService_Backend --> DataProviderService
    AdminService_Backend --> PropertyService

    SymbolProfileService --> SymbolProfile
    MarketDataService --> MarketData
    PropertyService --> Property
    AdminService_Backend --> Order
```

Sources:
- [apps/api/src/app/admin/admin.service.ts:55-67]()
- [apps/api/src/app/admin/admin.controller.ts:59-68]()
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:168-179]()
- [apps/client/src/app/components/admin-overview/admin-overview.component.ts:95-103]()

## Market Data Management

The Admin Market Data interface allows administrators to view, filter, and manage asset profiles and their associated market data. It provides a high-level view of all symbols tracked by the system, including their activity counts and historical data density.

For details, see [Market Data Management](#7.1).

### Key Management Features
*   **Asset Profile Editing**: Modify metadata, scraper configurations, and asset classifications.
*   **Scraper Testing**: Test `MANUAL` data source scrapers directly from the admin UI [apps/api/src/app/admin/admin.controller.ts:241-264]().
*   **Historical Data Editor**: Manually correct or import historical price points [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:126-130]().

Sources:
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:104-148]()
- [apps/client/src/app/components/admin-market-data/asset-profile-dialog/asset-profile-dialog.component.ts:150-176]()

## Data Gathering Jobs

Ghostfolio relies on background jobs to fetch and update market data from various providers. Administrators can trigger these jobs manually or monitor their execution.

For details, see [Data Gathering Jobs](#7.2).

### Job Types
*   **Historical Data**: Fetching price history for specific date ranges [apps/api/src/app/admin/admin.controller.ts:164-186]().
*   **Profile Data**: Updating asset metadata like sectors and countries via the `GATHER_ASSET_PROFILE_PROCESS_JOB_NAME` [apps/api/src/app/admin/admin.controller.ts:118-141]().
*   **Maintenance**: Synchronizing the demo user account or flushing system caches [apps/api/src/app/admin/admin.controller.ts:77-82]().

Sources:
- [apps/api/src/app/admin/admin.controller.ts:84-115]()
- [apps/api/src/app/admin/admin.service.ts:112-136]()

## User and Platform Administration

Beyond market data, the admin controls allow for system-wide user management and platform configuration.

### User Analytics
The `AdminService` calculates engagement metrics and tracks user activity, including daily API request counts for users with subscriptions [apps/api/src/app/admin/admin.service.ts:832-933](). Administrators can impersonate users for troubleshooting or manage subscription coupons [apps/client/src/app/components/admin-overview/admin-overview.component.ts:172-181]().

### System Properties
Administrators can toggle global flags such as:
*   `PROPERTY_IS_USER_SIGNUP_ENABLED`: Enable/disable new user registrations [apps/client/src/app/components/admin-overview/admin-overview.html:37-48]().
*   `PROPERTY_IS_READ_ONLY_MODE`: Put the entire instance into a read-only state [apps/client/src/app/components/admin-overview/admin-overview.html:49-61]().
*   `PROPERTY_SYSTEM_MESSAGE`: Broadcast messages to all users [apps/client/src/app/components/admin-overview/admin-overview.html:73-102]().

Sources:
- [apps/api/src/app/admin/admin.service.ts:512-540]()
- [apps/client/src/app/components/admin-users/admin-users.component.ts:117-137]()
- [apps/client/src/app/components/admin-overview/admin-overview.component.ts:213-218]()

## Permission System

Access to the Admin Controls is strictly guarded by the `permissions.accessAdminControl` permission [apps/api/src/app/admin/admin.controller.ts:71](). This is enforced via the `HasPermissionGuard` on the backend and route guards on the frontend.

### Permission Mapping
| Permission | Target Functionality |
|------------|----------------------|
| `accessAdminControl` | Access to the Admin dashboard and market data table |
| `syncDemoUserAccount` | Ability to reset/sync the demo account [apps/api/src/app/admin/admin.controller.ts:78]() |
| `impersonateAllUsers` | Administrative user impersonation [apps/client/src/app/components/admin-users/admin-users.component.ts:150-153]() |

Sources:
- [apps/api/src/app/admin/admin.controller.ts:1-52]()
- [apps/client/src/app/components/admin-market-data/admin-market-data.component.ts:14-15]()

---

