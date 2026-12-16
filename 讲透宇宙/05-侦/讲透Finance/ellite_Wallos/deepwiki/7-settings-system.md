<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 7 Settings System · fetched 2026-11-12 -->

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [endpoints/cronjobs/sendnotifications.php](endpoints/cronjobs/sendnotifications.php)
- [includes/getsettings.php](includes/getsettings.php)
- [scripts/notifications.js](scripts/notifications.js)
- [scripts/settings.js](scripts/settings.js)
- [settings.php](settings.php)

</details>



The Settings System in Wallos provides a comprehensive configuration interface allowing users to personalize their subscription management experience. It handles various aspects from budget management and notification preferences to visual customization and currency settings.

For more specific information about User Profile Settings, see [User Profile Settings](#7.1), and for Categories & Payment Methods configuration, see [Categories & Payment Methods](#7.2).

## System Architecture

The Settings System consists of multiple interconnected components that allow users to customize their experience. These settings affect how the application behaves, looks, and communicates with users.

```mermaid
graph TD
    User([User]) --> SettingsPage["settings.php"]
    SettingsPage --> SQLiteDB[(SQLite Database)]
    SQLiteDB --> AppBehavior["Application Behavior"]
    
    subgraph "Settings Components"
        SettingsPage --> ProfileSettings["User Profile Settings"]
        SettingsPage --> NotificationSettings["Notification Settings"]
        SettingsPage --> CategorySettings["Category Management"]
        SettingsPage --> CurrencySettings["Currency Management"]
        SettingsPage --> PaymentSettings["Payment Methods"]
        SettingsPage --> ThemeSettings["Theme Settings"]
        SettingsPage --> DisplaySettings["Display Settings"]
        SettingsPage --> ExperimentalSettings["Experimental Features"]
    end
    
    ProfileSettings --> BudgetSetting["Monthly Budget"]
    ProfileSettings --> HouseholdSetting["Household Members"]
    
    NotificationSettings --> NotifyTiming["notification_settings Table"]
    NotificationSettings --> NotificationChannels["Notification Channel Tables"]
    
    NotificationChannels --> EmailNotifTable["email_notifications Table"]
    NotificationChannels --> DiscordNotifTable["discord_notifications Table"]
    NotificationChannels --> TelegramNotifTable["telegram_notifications Table"]
    NotificationChannels --> PushoverNotifTable["pushover_notifications Table"]
    NotificationChannels --> GotifyNotifTable["gotify_notifications Table"]
    NotificationChannels --> NtfyNotifTable["ntfy_notifications Table"]
    NotificationChannels --> WebhookNotifTable["webhook_notifications Table"]
    
    CategorySettings --> CategoriesTable["categories Table"]
    CurrencySettings --> CurrenciesTable["currencies Table"]
    CurrencySettings --> FixerTable["fixer Table"]
    
    PaymentSettings --> PaymentMethodsTable["payment_methods Table"]
    
    ThemeSettings --> SettingsTable["settings Table (themes)"]
    DisplaySettings --> SettingsTable["settings Table (display)"]
    ExperimentalSettings --> SettingsTable["settings Table (experimental)"]
    
    AppBehavior --> UIRendering["UI Rendering"]
    AppBehavior --> NotificationSystem["Notification System"]
    AppBehavior --> CurrencyConversion["Currency Conversion"]
    AppBehavior --> Statistics["Statistics & Reports"]
```

Sources: [settings.php:1-20](), [includes/getsettings.php:1-62]()

## Budget Configuration

Wallos supports two types of budgeting: a standard monthly budget and a flexible period-based budget. These settings are stored in the `user` table and processed by `endpoints/user/budget.php`.

### Monthly Budget
A simple fixed amount for the calendar month.
- **Code Entity**: `userData['budget']` [settings.php:88]()
- **Persistence**: `saveMonthlyBudget()` [scripts/settings.js:4-39]()

### Period Budget
Allows users to set budgets for different cycles (weekly, fortnightly, monthly) with a custom start date.
- **Anchor Date**: `budget_period_anchor_date` [settings.php:121]()
- **Period Type**: `budget_period_type` [settings.php:113]()
- **Persistence**: `savePeriodBudget()` [scripts/settings.js:41-104]()

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Budget UI"
    participant JS as "savePeriodBudget() function"
    participant API as "endpoints/user/budget.php"
    participant DB as "SQLite Database"
    
    User->>UI: Enter budget and anchor date
    User->>UI: Click Save button
    UI->>JS: Call savePeriodBudget()
    JS->>API: POST JSON {period_budget, type, anchor_date}
    API->>DB: Update user table
    DB->>API: Success
    API->>JS: Return JSON response
    JS->>UI: Show success toast
```

Sources: [settings.php:81-132](), [scripts/settings.js:4-104]()

## Household Management

Wallos allows defining multiple household members to track who is responsible for or using specific subscriptions. The primary user is the first member and cannot be deleted.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        JS_Add["addMemberButton()"]
        JS_Edit["editMember()"]
        JS_Remove["removeMember()"]
        PHP_EP["endpoints/household/household.php"]
        DB_HH["household table"]
    end

    subgraph "Natural Language Space"
        AddMember["Add Member"]
        UpdateMember["Edit Member Name/Email"]
        DeleteMember["Remove Member"]
    end

    AddMember --> JS_Add
    UpdateMember --> JS_Edit
    DeleteMember --> JS_Remove
    JS_Add & JS_Edit & JS_Remove --> PHP_EP
    PHP_EP --> DB_HH
```

Sources: [settings.php:134-180](), [scripts/settings.js:107-211]()

## Notification System Configuration

The notification system allows users to receive alerts about upcoming renewals. Configuration is split between global timing and individual channel settings.

### Notification Timing
Users configure how many days before a renewal to be notified and whether to receive a period summary.
- **Days**: `days` field in `notification_settings` [endpoints/cronjobs/sendnotifications.php:105]()
- **Period Summary**: `period_summary_at_period_start` [scripts/notifications.js:51]()

### Notification Channels
Wallos supports a wide array of integrations. Each channel has its own save and test logic in `scripts/notifications.js`:

| Channel | Script Function | Endpoint |
|---------|-----------------|----------|
| Email | `saveNotificationsEmailButton()` | `saveemailnotifications.php` |
| Webhook | `saveNotificationsWebhookButton()` | `savewebhooknotifications.php` |
| Telegram | `saveNotificationsTelegramButton()` | `savetelegramnotifications.php` |
| Discord | `saveNotificationsDiscordButton()` | `savediscordnotifications.php` |
| Gotify | `saveNotificationsGotifyButton()` | `savegotifynotifications.php` |

Sources: [scripts/notifications.js:47-210](), [endpoints/cronjobs/sendnotifications.php:90-116]()

## Category & Currency Management

### Category Management
Categories organize subscriptions. The system supports CRUD operations and drag-and-drop reordering using `Sortable.js`. For details, see [Categories & Payment Methods](#7.2).

### Currency Management
Wallos supports multiple currencies with automatic conversion.
1. **Currency Definitions**: Managed in the `currencies` table [settings.php:5]().
2. **Main Currency**: The primary currency used for calculations, defined in the user profile.

Sources: [settings.php:4-12](), [includes/getsettings.php:25]()

## Theme and Display Settings

### Theme Configuration
Users can customize the application's appearance through the `settings` and `custom_colors` tables.
- **Theme Mode**: Light (0), Dark (1), or Automatic (2) [includes/getsettings.php:10-12]().
- **Custom CSS**: Stored in `custom_css_style` and applied globally [includes/getsettings.php:45-52]().

### Display Settings
Toggled via UI and stored as boolean flags in the `settings` table:

| Setting | Code Variable | Effect |
|---------|---------------|--------|
| Calculate Monthly Price | `monthly_price` | Normalizes all costs to a monthly view |
| Convert Currency | `convert_currency` | Converts all costs to main currency |
| Show Original Price | `show_original_price` | Shows price in original currency alongside conversion |
| Mobile Navigation | `mobile_nav` | Toggles bottom navigation bar on mobile |
| Subscription Progress | `show_subscription_progress` | Shows billing cycle progress bar |

Sources: [includes/getsettings.php:23-32]()

---

