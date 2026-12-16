<!-- source: DeepWiki mcp.deepwiki.com · repo maybe-finance/maybe · page 4 User Interface and Frontend · fetched 2026-11-12 -->

# User Interface and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/helpers/application_helper.rb](app/helpers/application_helper.rb)
- [app/javascript/controllers/hotkey_controller.js](app/javascript/controllers/hotkey_controller.js)
- [app/javascript/controllers/list_keyboard_navigation_controller.js](app/javascript/controllers/list_keyboard_navigation_controller.js)
- [app/views/accounts/new.html.erb](app/views/accounts/new.html.erb)
- [app/views/layouts/application.html.erb](app/views/layouts/application.html.erb)
- [config/locales/models/account/en.yml](config/locales/models/account/en.yml)
- [config/locales/views/layout/en.yml](config/locales/views/layout/en.yml)

</details>



This document covers the frontend architecture, responsive design system, and user interface components of the Maybe personal finance application. The frontend is built using Ruby on Rails views with ERB templates, Stimulus controllers for JavaScript behavior, and Tailwind CSS for styling.

For detailed information about specific UI subsystems, see [Application Layout and Navigation](#4.1), [Dashboard and Financial Visualization](#4.2), and [Forms and UI Components](#4.3).

## Frontend Architecture Overview

The Maybe application uses a server-rendered architecture with progressive enhancement through Stimulus controllers. The frontend follows a component-based approach with reusable UI elements and a consistent design system.

```mermaid
graph TB
    subgraph "Layout System"
        APP_LAYOUT["application.html.erb"]
        SHARED_LAYOUT["layouts/shared/htmldoc"]
        MOBILE_NAV["Mobile Navigation"]
        DESKTOP_NAV["Desktop Navigation"]
        SIDEBAR_LEFT["Left Sidebar"]
        SIDEBAR_RIGHT["Right Sidebar (AI Chat)"]
    end
    
    subgraph "Component Architecture"
        BUTTON_COMP["ButtonComponent"]
        ICON_COMP["FilledIconComponent"]
        LINK_COMP["LinkComponent"]
        FORM_BUILDER["StyledFormBuilder"]
        PARTIALS["View Partials"]
    end
    
    subgraph "Helper System"
        APP_HELPER["ApplicationHelper"]
        ICON_HELPER["icon() method"]
        MONEY_HELPER["format_money()"]
        DATE_HELPER["format_date()"]
        FORM_HELPER["styled_form_with()"]
    end
    
    subgraph "Asset Pipeline"
        TAILWIND["Tailwind CSS"]
        LUCIDE["Lucide Icons"]
        CUSTOM_SVG["Custom SVG Icons"]
        LOGO_ASSETS["Logo Assets"]
    end
    
    subgraph "JavaScript Layer"
        STIMULUS["Stimulus Controllers"]
        APP_LAYOUT_CTRL["app-layout_controller"]
        CHAT_CTRL["chat_controller"]
        HOTKEY_CTRL["hotkey_controller"]
        LIST_NAV_CTRL["list-keyboard-navigation_controller"]
    end
    
    APP_LAYOUT --> MOBILE_NAV
    APP_LAYOUT --> DESKTOP_NAV
    APP_LAYOUT --> SIDEBAR_LEFT
    APP_LAYOUT --> SIDEBAR_RIGHT
    
    APP_HELPER --> ICON_HELPER
    APP_HELPER --> MONEY_HELPER
    APP_HELPER --> DATE_HELPER
    APP_HELPER --> FORM_HELPER
    
    ICON_HELPER --> LUCIDE
    ICON_HELPER --> CUSTOM_SVG
    ICON_HELPER --> BUTTON_COMP
    
    FORM_HELPER --> FORM_BUILDER
    
    APP_LAYOUT --> STIMULUS
    STIMULUS --> APP_LAYOUT_CTRL
    STIMULUS --> CHAT_CTRL
    STIMULUS --> HOTKEY_CTRL
    STIMULUS --> LIST_NAV_CTRL
```

**Sources:** [app/views/layouts/application.html.erb:1-164](), [app/helpers/application_helper.rb:1-123]()

## Responsive Layout System

The application uses a flexible layout system that adapts between mobile and desktop experiences with different navigation patterns and sidebar behaviors.

```mermaid
graph TB
    subgraph "Mobile Layout (lg:hidden)"
        MOBILE_TOP["Top Navigation Bar"]
        MOBILE_SIDEBAR["Slide-out Sidebar"]
        MOBILE_CONTENT["Main Content"]
        MOBILE_BOTTOM["Bottom Tab Navigation"]
    end
    
    subgraph "Desktop Layout (hidden lg:block)"
        DESKTOP_LEFT_NAV["Left Navigation (84px)"]
        DESKTOP_LEFT_SIDEBAR["Left Sidebar (320px max)"]
        DESKTOP_CONTENT["Main Content (max-w-5xl)"]
        DESKTOP_RIGHT_SIDEBAR["Right Sidebar (400px max)"]
    end
    
    subgraph "Navigation Items"
        NAV_HOME["Home (pie-chart icon)"]
        NAV_TRANSACTIONS["Transactions (credit-card icon)"]
        NAV_BUDGETS["Budgets (map icon)"]
        NAV_ASSISTANT["Assistant (icon-assistant, mobile only)"]
    end
    
    subgraph "Sidebar Content"
        ACCOUNT_TABS["Account Sidebar Tabs"]
        TRIAL_BANNER["Trial Status Banner"]
        CHAT_FRAME["AI Chat Interface"]
        USER_MENU["User Menu"]
    end
    
    MOBILE_TOP --> NAV_HOME
    MOBILE_TOP --> NAV_TRANSACTIONS
    MOBILE_BOTTOM --> NAV_ASSISTANT
    
    DESKTOP_LEFT_NAV --> NAV_HOME
    DESKTOP_LEFT_NAV --> NAV_TRANSACTIONS
    DESKTOP_LEFT_NAV --> NAV_BUDGETS
    
    DESKTOP_LEFT_SIDEBAR --> ACCOUNT_TABS
    DESKTOP_LEFT_SIDEBAR --> TRIAL_BANNER
    DESKTOP_RIGHT_SIDEBAR --> CHAT_FRAME
    
    MOBILE_SIDEBAR --> ACCOUNT_TABS
```

**Sources:** [app/views/layouts/application.html.erb:1-8](), [app/views/layouts/application.html.erb:34-43](), [app/views/layouts/application.html.erb:45-72](), [app/views/layouts/application.html.erb:157-162]()

## Component System and UI Elements

The application uses a combination of Rails components and view partials to create reusable UI elements with consistent styling and behavior.

| Component Type | Implementation | Purpose |
|----------------|----------------|---------|
| `ButtonComponent` | Ruby component class | Standardized buttons with variants (icon, primary, etc.) |
| `FilledIconComponent` | Ruby component class | Icons with colored backgrounds |
| `LinkComponent` | Ruby component class | Styled navigation links |
| `StyledFormBuilder` | Form builder class | Consistent form styling |
| View Partials | ERB templates | Reusable UI fragments |

### Icon System

The icon system provides flexible icon rendering with multiple sources and styling options:

```mermaid
graph LR
    ICON_METHOD["icon() helper method"]
    
    subgraph "Icon Sources"
        LUCIDE_ICONS["Lucide Icons (lucide_icon)"]
        CUSTOM_SVG["Custom SVG (inline_svg_tag)"]
    end
    
    subgraph "Icon Variants"
        REGULAR_ICON["Regular Icon"]
        BUTTON_ICON["Button Icon (as_button: true)"]
    end
    
    subgraph "Icon Properties"
        SIZES["Sizes: xs, sm, md, lg, xl, 2xl"]
        COLORS["Colors: default, white, success, warning, destructive"]
        CUSTOM_FLAG["Custom flag for SVG files"]
    end
    
    ICON_METHOD --> LUCIDE_ICONS
    ICON_METHOD --> CUSTOM_SVG
    ICON_METHOD --> REGULAR_ICON
    ICON_METHOD --> BUTTON_ICON
    
    ICON_METHOD --> SIZES
    ICON_METHOD --> COLORS
    ICON_METHOD --> CUSTOM_FLAG
```

**Sources:** [app/helpers/application_helper.rb:9-28]()

## Data Formatting and Localization

The application provides comprehensive helpers for formatting financial data and dates according to user preferences and localization settings.

### Money and Currency Formatting

```mermaid
graph TB
    subgraph "Money Formatting System"
        FORMAT_MONEY["format_money() helper"]
        MONEY_CLASS["Money.new() object"]
        TOTALS_BY_CURRENCY["totals_by_currency() helper"]
    end
    
    subgraph "Currency Operations"
        GROUP_BY_CURRENCY["Group by currency"]
        CALCULATE_TOTAL["calculate_total() private method"]
        NEGATE_OPTION["Negate option for totals"]  
    end
    
    subgraph "Display Options"
        MONEY_FORMAT["Money#format() options"]
        SEPARATOR["Separator (default: ' | ')"]
        COLLECTION_HANDLING["Collection processing"]
    end
    
    FORMAT_MONEY --> MONEY_CLASS
    FORMAT_MONEY --> MONEY_FORMAT
    
    TOTALS_BY_CURRENCY --> GROUP_BY_CURRENCY
    TOTALS_BY_CURRENCY --> CALCULATE_TOTAL
    TOTALS_BY_CURRENCY --> SEPARATOR
    
    CALCULATE_TOTAL --> NEGATE_OPTION
    CALCULATE_TOTAL --> COLLECTION_HANDLING
```

**Sources:** [app/helpers/application_helper.rb:65-76](), [app/helpers/application_helper.rb:112-116]()

### Date Formatting

The date formatting system supports both I18n localization and custom family-specific date formats:

```mermaid
graph LR
    FORMAT_DATE["format_date() helper"]
    
    subgraph "Format Sources"
        FAMILY_FORMAT["Current.family.date_format"]
        I18N_FORMAT["I18n.l() localization"]
        STRFTIME["Date#strftime()"]
    end
    
    subgraph "Format Options"
        FORMAT_PARAM["format parameter"]
        FORMAT_CODE["format_code option"]
        DEFAULT_FORMAT["default format"]
    end
    
    FORMAT_DATE --> FAMILY_FORMAT
    FORMAT_DATE --> I18N_FORMAT
    FORMAT_DATE --> STRFTIME
    
    FORMAT_DATE --> FORMAT_PARAM
    FORMAT_DATE --> FORMAT_CODE
    FORMAT_DATE --> DEFAULT_FORMAT
```

**Sources:** [app/helpers/application_helper.rb:52-63]()

## Account Type Selection Interface

The account creation interface demonstrates the component-based approach with reusable account type selection components:

```mermaid
graph TB
    subgraph "Account Type Selection"
        NEW_ACCOUNT_VIEW["accounts/new.html.erb"]
        CONTAINER_LAYOUT["accounts/new/container layout"]
        ACCOUNT_TYPE_PARTIAL["_account_type.html.erb partial"]
    end
    
    subgraph "Account Types"
        ASSETS["Asset Accounts"]
        LIABILITIES["Liability Accounts"]
        IMPORT_OPTION["Import Accounts Option"]
    end
    
    subgraph "Asset Account Types"
        DEPOSITORY["Depository"]
        INVESTMENT["Investment"] 
        CRYPTO["Crypto"]
        PROPERTY["Property"]
        VEHICLE["Vehicle"]
        OTHER_ASSET["OtherAsset"]
    end
    
    subgraph "Liability Account Types"
        CREDIT_CARD["CreditCard"]
        LOAN["Loan"]
        OTHER_LIABILITY["OtherLiability"]
    end
    
    subgraph "Account Type Component"
        FILLED_ICON["FilledIconComponent"]
        ACCOUNTABLE_ICON["accountable.icon"]
        ACCOUNTABLE_COLOR["accountable.color"]
        DISPLAY_NAME["accountable.display_name"]
        POLYMORPHIC_PATH["new_polymorphic_path"]
    end
    
    NEW_ACCOUNT_VIEW --> CONTAINER_LAYOUT
    NEW_ACCOUNT_VIEW --> ACCOUNT_TYPE_PARTIAL
    
    NEW_ACCOUNT_VIEW --> ASSETS
    NEW_ACCOUNT_VIEW --> LIABILITIES
    NEW_ACCOUNT_VIEW --> IMPORT_OPTION
    
    ASSETS --> DEPOSITORY
    ASSETS --> INVESTMENT
    ASSETS --> CRYPTO
    ASSETS --> PROPERTY
    ASSETS --> VEHICLE
    ASSETS --> OTHER_ASSET
    
    LIABILITIES --> CREDIT_CARD
    LIABILITIES --> LOAN
    LIABILITIES --> OTHER_LIABILITY
    
    ACCOUNT_TYPE_PARTIAL --> FILLED_ICON
    ACCOUNT_TYPE_PARTIAL --> ACCOUNTABLE_ICON
    ACCOUNT_TYPE_PARTIAL --> ACCOUNTABLE_COLOR
    ACCOUNT_TYPE_PARTIAL --> DISPLAY_NAME
    ACCOUNT_TYPE_PARTIAL --> POLYMORPHIC_PATH
```

**Sources:** [app/views/accounts/new.html.erb:1-37](), [app/views/accounts/_account_type.html.erb:1-11]()

## Utility Functions and Page Management

The helper system includes several utility functions for page state management and content rendering:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `title()` | Set page title | `content_for(:title)` |
| `header_title()` | Set header title | `content_for(:header_title)` |
| `header_description()` | Set header description | `content_for(:header_description)` |
| `page_active?()` | Check active navigation | Path matching logic |
| `markdown()` | Render Markdown content | Redcarpet with HTML renderer |

The `page_active?()` method provides intelligent navigation highlighting:

```mermaid
graph LR
    PAGE_ACTIVE["page_active?(path)"]
    
    subgraph "Active State Logic"
        CURRENT_PAGE["current_page?(path)"]
        PATH_STARTS_WITH["request.path.start_with?(path)"]
        ROOT_EXCEPTION["path != '/' exception"]
    end
    
    PAGE_ACTIVE --> CURRENT_PAGE
    PAGE_ACTIVE --> PATH_STARTS_WITH
    PAGE_ACTIVE --> ROOT_EXCEPTION
```

**Sources:** [app/helpers/application_helper.rb:36-50](), [app/helpers/application_helper.rb:86-109]()

---

