<!-- source: DeepWiki mcp.deepwiki.com · repo uyoufu/UZonMail · page 6 System Configuration · fetched 2026-11-17 -->

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-src/src/api/appSetting.ts](ui-src/src/api/appSetting.ts)
- [ui-src/src/api/notificationSetting.ts](ui-src/src/api/notificationSetting.ts)
- [ui-src/src/api/pro/departmentSetting.ts](ui-src/src/api/pro/departmentSetting.ts)
- [ui-src/src/api/pro/emailTracker.ts](ui-src/src/api/pro/emailTracker.ts)
- [ui-src/src/compositions/permission.ts](ui-src/src/compositions/permission.ts)
- [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue](ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue)
- [ui-src/src/pages/systemSetting/basicSetting/expansionItems/EmailTrackingSetting.vue](ui-src/src/pages/systemSetting/basicSetting/expansionItems/EmailTrackingSetting.vue)
- [ui-src/src/pages/systemSetting/basicSetting/expansionItems/NotifySetting.vue](ui-src/src/pages/systemSetting/basicSetting/expansionItems/NotifySetting.vue)
- [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue](ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue)
- [ui-src/src/pages/systemSetting/basicSetting/expansionItems/UnsubscribeSetting.vue](ui-src/src/pages/systemSetting/basicSetting/expansionItems/UnsubscribeSetting.vue)

</details>



This document covers the system configuration management in UZonMail, including the hierarchical settings system, configuration UI components, and permission-based access control. The system supports three levels of configuration (System, Organization, User) with override capabilities, and includes settings for email sending, notifications, tracking, and administrative functions.

For information about email account management and SMTP configuration, see [Email Account Management](#5.1). For build and deployment configuration, see [Build and Deployment](#7).

## Configuration Hierarchy

UZonMail implements a three-tier configuration system where settings can be defined at different levels with inheritance and override capabilities:

```mermaid
graph TB
    subgraph "Configuration Levels"
        System["System Level<br/>(AppSettingType.System = 1)"]
        Organization["Organization Level<br/>(AppSettingType.Organization = 2)"]
        User["User Level<br/>(AppSettingType.User = 4)"]
    end
    
    subgraph "Permission Requirements"
        SuperAdmin["Super Admin<br/>hasPermission('*')"]
        OrgAdmin["Organization Admin<br/>hasPermission('organizationAdmin')"]
        RegularUser["Regular User<br/>Default Access"]
    end
    
    subgraph "Override Hierarchy"
        SystemSettings["System Settings<br/>Base Configuration"]
        OrgSettings["Organization Settings<br/>Override System"]
        UserSettings["User Settings<br/>Override Organization"]
    end
    
    SuperAdmin --> System
    OrgAdmin --> Organization
    RegularUser --> User
    
    System --> SystemSettings
    Organization --> OrgSettings
    User --> UserSettings
    
    SystemSettings --> OrgSettings
    OrgSettings --> UserSettings
```

The configuration system follows a hierarchical override pattern where user settings take precedence over organization settings, which in turn override system settings.

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue:27-48](), [ui-src/src/compositions/permission.ts:6-47](), [ui-src/src/api/appSetting.ts:7-11]()

## Setting Types and Components

The system configuration is organized into several functional areas, each managed by dedicated UI components:

### Core Setting Components

```mermaid
graph TB
    subgraph "BasicSettings.vue"
        MainContainer["BasicSettings<br/>Main Container"]
        SettingTabs["UTabs<br/>System/Organization/User"]
    end
    
    subgraph "Configuration Components"
        SendSetting["SendSetting.vue<br/>ISendingSetting"]
        NotifySetting["NotifySetting.vue<br/>INotificationSettings"]
        EmailTrackingSetting["EmailTrackingSetting.vue<br/>IEmailTrackingSetting"]
        UnsubscribeSetting["UnsubscribeSetting.vue<br/>IUnsubscribeSettings"]
    end
    
    subgraph "Setting Properties"
        SendProps["maxSendCountPerEmailDay<br/>maxSendingBatchSize<br/>minOutboxCooldownSecond<br/>maxOutboxCooldownSecond<br/>minInboxCooldownHours<br/>replyToEmails<br/>changeIpAfterEmailCount"]
        NotifyProps["email<br/>smtpHost<br/>smtpPort<br/>password<br/>isValid"]
        TrackingProps["enableEmailTracker"]
        UnsubscribeProps["enable<br/>type<br/>externalUrl"]
    end
    
    MainContainer --> SettingTabs
    MainContainer --> SendSetting
    MainContainer --> NotifySetting
    MainContainer --> EmailTrackingSetting
    MainContainer --> UnsubscribeSetting
    
    SendSetting --> SendProps
    NotifySetting --> NotifyProps
    EmailTrackingSetting --> TrackingProps
    UnsubscribeSetting --> UnsubscribeProps
```

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue:5-11](), [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue:79-88](), [ui-src/src/api/notificationSetting.ts:4-10]()

### Send Settings Configuration

The `SendSetting` component manages email sending parameters and rate limiting:

| Setting | Type | Description | Default |
|---------|------|-------------|---------|
| `maxSendCountPerEmailDay` | number | Maximum emails per outbox per day | 0 (unlimited) |
| `maxSendingBatchSize` | number | Maximum recipients per batch | 20 |
| `minOutboxCooldownSecond` | number | Minimum interval between sends | 5 |
| `maxOutboxCooldownSecond` | number | Maximum interval between sends | 10 |
| `minInboxCooldownHours` | number | Minimum interval between inbox receives | 0 |
| `replyToEmails` | string | Reply-to email addresses | "" |
| `changeIpAfterEmailCount` | number | Emails per proxy per outbox | 0 |

The component implements automatic saving using reactive `watch` with debouncing for real-time configuration updates.

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue:5-41](), [ui-src/src/api/appSetting.ts:104-113]()

### Notification Settings

The `NotifySetting` component handles SMTP configuration for system notifications:

```mermaid
graph TB
    subgraph "NotifySetting Component"
        AdminSection["Super Admin Section<br/>SMTP Configuration"]
        UserSection["User Section<br/>Notification Recipients"]
        ValidationBtn["Validation Button<br/>onValidateNotificationEmail"]
    end
    
    subgraph "SMTP Configuration"
        EmailField["settings.email"]
        SmtpHost["settings.smtpHost"]
        SmtpPort["settings.smtpPort"]
        Password["settings.password"]
        IsValid["settings.isValid"]
    end
    
    subgraph "API Calls"
        GetSettings["getSmtpNotificationSetting"]
        UpdateSettings["updateSmtpNotificationSetting"]
        UserSettings["getUserSetting/updateUserSettingString"]
    end
    
    AdminSection --> EmailField
    AdminSection --> SmtpHost
    AdminSection --> SmtpPort
    AdminSection --> Password
    AdminSection --> IsValid
    
    ValidationBtn --> UpdateSettings
    UserSection --> UserSettings
    GetSettings --> AdminSection
```

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/expansionItems/NotifySetting.vue:74-80](), [ui-src/src/api/notificationSetting.ts:4-39]()

## API Structure and Configuration Management

The configuration system uses a layered API structure with different endpoints for various setting types:

### Core Configuration API

```mermaid
graph TB
    subgraph "appSetting.ts API"
        AppSettingType["AppSettingType enum<br/>System=1, Organization=2, User=4"]
        GenericAPIs["updateSystemSettingString<br/>updateSystemSettingBoolean<br/>updateSystemSettingJson<br/>getSystemSetting"]
        SendingAPIs["getSendingSetting<br/>updateSendingSetting"]
    end
    
    subgraph "Specialized APIs"
        NotificationAPI["notificationSetting.ts<br/>getSmtpNotificationSetting<br/>updateSmtpNotificationSetting"]
        EmailTrackerAPI["emailTracker.ts<br/>getEmailTrackingSetting<br/>updateEmailTrackingSetting"]
        UnsubscribeAPI["unsubscribe.ts<br/>getUnsubscribeSettings<br/>updateUnsubscribeSettings"]
    end
    
    subgraph "Pro Plugin APIs"
        DepartmentAPI["departmentSetting.ts<br/>getCurrentDepartmentSetting<br/>updateDepartmentSetting"]
    end
    
    AppSettingType --> GenericAPIs
    AppSettingType --> SendingAPIs
    AppSettingType --> NotificationAPI
    AppSettingType --> EmailTrackerAPI
    AppSettingType --> UnsubscribeAPI
    
    DepartmentAPI --> SendingAPIs
```

**Sources:** [ui-src/src/api/appSetting.ts:7-140](), [ui-src/src/api/notificationSetting.ts:17-39](), [ui-src/src/api/pro/departmentSetting.ts:9-22]()

### Configuration Data Flow

The configuration system implements a reactive data flow with automatic saving and validation:

```mermaid
graph TB
    subgraph "UI Components"
        ExpansionItem["q-expansion-item<br/>@before-show=onBeforeShow"]
        InputFields["q-input fields<br/>:debounce=500"]
        Watchers["Vue watch<br/>deep: true"]
    end
    
    subgraph "State Management"
        ReactiveRefs["Reactive refs<br/>settings objects"]
        UpdateSignal["updateSettingSignal<br/>prevent loops"]
    end
    
    subgraph "API Layer"
        GetAPI["GET /api/setting<br/>Load current values"]
        UpdateAPI["PUT /api/setting<br/>Save changes"]
        ValidationAPI["Validation endpoints<br/>Test configuration"]
    end
    
    subgraph "Backend Processing"
        SettingStorage["Database storage<br/>Setting hierarchy"]
        SettingApplication["Runtime application<br/>Active configuration"]
    end
    
    ExpansionItem --> GetAPI
    GetAPI --> ReactiveRefs
    ReactiveRefs --> InputFields
    InputFields --> Watchers
    Watchers --> UpdateSignal
    UpdateSignal --> UpdateAPI
    UpdateAPI --> SettingStorage
    SettingStorage --> SettingApplication
```

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue:89-121](), [ui-src/src/pages/systemSetting/basicSetting/expansionItems/NotifySetting.vue:96-112]()

## Permission System and Access Control

The configuration system implements role-based access control with different permission levels:

### Permission Hierarchy

| Role | Permission | Access Level |
|------|------------|-------------|
| Super Admin | `hasPermission('*')` | All setting types |
| Organization Admin | `hasPermission('organizationAdmin')` | Organization + User |
| Regular User | Default | User only |
| Enterprise User | `hasPermission('enterprise')` | Enhanced features |

### Permission Implementation

```mermaid
graph TB
    subgraph "Permission Composition"
        usePermission["usePermission()<br/>composable"]
        UserInfoStore["useUserInfoStore<br/>permission state"]
    end
    
    subgraph "Permission Checks"
        IsSuperAdmin["isSuperAdmin<br/>hasPermission('*')"]
        IsOrgAdmin["isOrganizationAdmin<br/>hasPermission('organizationAdmin')"]
        HasEnterprise["hasEnterpriseAccess<br/>hasPermission('enterprise')"]
    end
    
    subgraph "UI Conditionals"
        SettingTabs["showSettingTabs<br/>v-if conditions"]
        FeatureAccess["Component visibility<br/>v-if=isEnterpriseUser"]
    end
    
    subgraph "Setting Type Access"
        SystemAccess["System settings<br/>isSuperAdmin only"]
        OrgAccess["Organization settings<br/>isOrganizationAdmin"]
        UserAccess["User settings<br/>all users"]
    end
    
    usePermission --> IsSuperAdmin
    usePermission --> IsOrgAdmin
    usePermission --> HasEnterprise
    UserInfoStore --> usePermission
    
    IsSuperAdmin --> SystemAccess
    IsOrgAdmin --> OrgAccess
    HasEnterprise --> FeatureAccess
    
    SystemAccess --> SettingTabs
    OrgAccess --> SettingTabs
    UserAccess --> SettingTabs
```

**Sources:** [ui-src/src/compositions/permission.ts:6-47](), [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue:23-68]()

## Configuration Storage and Data Models

The system uses TypeScript interfaces to define configuration data structures:

### Primary Configuration Interfaces

```typescript
// Core sending configuration
interface ISendingSetting {
  userId: string,
  maxSendCountPerEmailDay: number,
  minOutboxCooldownSecond: number,
  maxOutboxCooldownSecond: number,
  maxSendingBatchSize: number,
  minInboxCooldownHours: number,
  replyToEmails?: string,
  changeIpAfterEmailCount: number
}

// Notification configuration
interface INotificationSettings {
  email: string,
  smtpHost: string,
  smtpPort: number,
  password: string,
  isValid: boolean
}

// Email tracking configuration
interface IEmailTrackingSetting {
  enableEmailTracker: boolean
}
```

### Configuration Persistence

The system implements automatic configuration persistence with the following patterns:

- **Debounced Updates**: UI changes are debounced (500ms) to prevent excessive API calls
- **Reactive Watching**: Vue `watch` with `deep: true` for nested object changes
- **Update Signals**: Prevent infinite loops during data loading with `updateSettingSignal` flags
- **Validation**: Settings validation before persistence (e.g., SMTP credentials)

**Sources:** [ui-src/src/api/appSetting.ts:104-139](), [ui-src/src/api/notificationSetting.ts:4-39](), [ui-src/src/pages/systemSetting/basicSetting/expansionItems/SendSetting.vue:106-121]()

## Enterprise Features and Extensions

The system includes enterprise-specific configuration options available to users with appropriate permissions:

### Enterprise Configuration Components

- **Email Tracking Settings**: `EmailTrackingSetting.vue` for tracking email open rates
- **Unsubscribe Management**: `UnsubscribeSetting.vue` for managing unsubscribe workflows
- **Department Settings**: `departmentSetting.ts` for department-level configuration overrides

These components are conditionally rendered based on user permissions and plugin availability.

**Sources:** [ui-src/src/pages/systemSetting/basicSetting/BasicSettings.vue:8-9](), [ui-src/src/pages/systemSetting/basicSetting/expansionItems/EmailTrackingSetting.vue:1-94](), [ui-src/src/api/pro/departmentSetting.ts:1-23]()

---

