<!-- source: DeepWiki mcp.deepwiki.com · repo andreafeccomandi/bibisco · page 9 Supporter Edition Features · fetched 2026-11-12 -->

# Supporter Edition Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/app.module.js
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js
- bibisco/app/components/menu/menu.js
- bibisco/app/components/supporter-edition-popup/supporter-edition-popup.html
- bibisco/app/components/supporter-edition-popup/supporter-edition-popup.js
- bibisco/app/css/bibisco.css
- bibisco/app/index.html
- bibisco/app/services/SupporterEditionChecker.js

</details>



This document describes the premium features available in the bibisco Supporter Edition and explains how these features are implemented and controlled in the codebase. For information about the application's general architecture, see [Core Architecture](#2).

## Feature Access Control System

Bibisco includes both free (Community Edition) and premium (Supporter Edition) features. The Supporter Edition features are controlled through a feature access system that determines whether a user can access premium functionality based on their license status.

```mermaid
graph TD
    A["User Action"] --> B["Feature Request"]
    B --> C["SupporterEditionChecker"]
    C --> D{"Is Supporter?"}
    D -- "Yes" --> E["Execute Feature"]
    D -- "No" --> F{"Is Trial Active?"}
    F -- "Yes" --> G["Show Trial Message"]
    G --> E
    F -- "No" --> H["Show Supporter Edition Popup"]
    H -- "User downloads SE" --> I["External Browser"]
    H -- "User cancels" --> J["Return to Application"]
```

The SupporterEditionChecker service is the central component that manages access to premium features. It provides methods to check if the user has the Supporter Edition license, if they're in the trial period, and to filter access to premium functionality.

```mermaid
classDiagram
    class SupporterEditionChecker {
        +isSupporter()
        +isTrialActive()
        +isTrialExpired()
        +filterAction(callback, alternate)
        +getRemainingTrialDays()
        +showSupporterMessage()
        +showTrialMessage()
    }
    
    SupporterEditionChecker --> BibiscoPropertiesService: uses
    SupporterEditionChecker --> IntegrityService: verifies license
    SupporterEditionChecker --> $uibModal: displays popups
```

When a user attempts to access a premium feature, the application checks their license status:

1. If they have the Supporter Edition, the feature is executed
2. If they're in the trial period, they can use the feature
3. If neither, they see a popup prompting them to purchase the Supporter Edition

Sources:
- [app/services/SupporterEditionChecker.js:1-1]()
- [app/app.module.js:42-68]()

## Premium Feature Indicators

Premium features are visually marked in the interface with a special symbol to indicate they require the Supporter Edition. This is implemented using the `sefeaturemarker` component.

```mermaid
graph TD
    A["UI Component"] --> B["Button with premium feature"]
    B --> C{"Is Community Edition?"}
    C -- "Yes" --> D["Add SE feature marker"]
    D --> E["Display red marker"]
    C -- "No" --> F["Regular button display"]
```

Sources:
- [app/css/bibisco.css:362-383]()
- [app/components/common/uielements/richtexteditor/richtexteditor.html:166-167]()

## Supporter Edition Features

The following features are exclusively available in the Supporter Edition:

### Rich Text Editor Premium Features

The Rich Text Editor includes multiple premium features that enhance the writing and formatting capabilities:

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| Image Insertion | Add images to text content | [richtexteditor.js:163-168]() |
| Link Management | Add and edit hyperlinks | [richtexteditor.js:170-176]() |
| Text Formatting | Subscript, superscript, small text | [richtexteditor.js:178-196]() |
| Find & Replace | Search and replace text | [richtexteditor.js:198-204]() |
| Comments | Add comments to text | [richtexteditor.js:206-223]() |
| Notes/Footnotes | Add footnotes to text | [richtexteditor.js:225-242]() |
| Full Screen Mode | Distraction-free writing | [richtexteditor.js:244-248]() |

When a user without the Supporter Edition attempts to use one of these features, the application shows a popup encouraging them to upgrade:

```mermaid
sequenceDiagram
    participant User
    participant Button as "Premium Feature Button"
    participant SEC as "SupporterEditionChecker"
    participant Popup as "SupporterEditionPopup"
    participant Browser as "External Browser"
    
    User->>Button: Clicks
    Button->>SEC: filterAction()
    SEC->>SEC: isSupporter()
    SEC-->>Popup: showSupporterMessage()
    Popup-->>User: Display upgrade message
    User->>Popup: Click "Get It"
    Popup->>Browser: Open download URL
```

Sources:
- [app/components/common/uielements/richtexteditor/richtexteditor.js:283-289]()
- [app/components/common/uielements/richtexteditor/richtexteditor.html:163-249]()
- [app/components/supporter-edition-popup/supporter-edition-popup.js:48-52]()

### Theme and Appearance Features

The Supporter Edition offers enhanced visual customization through additional themes and fonts:

#### Premium Themes
- Dark theme - A dark interface theme
- Dark high contrast theme - A high-contrast dark interface for accessibility

#### Premium Fonts
- Garamond
- Baskerville
- Palatino

The application checks for Supporter Edition status when loading themes and falls back to the Classic theme if a user with Community Edition attempts to use a premium theme:

```js
if (($scope.theme === 'dark' || $scope.theme === 'darkhc' ) && SupporterEditionChecker.isTrialExpired()) {
  BibiscoPropertiesService.setProperty('theme', 'classic');
  BibiscoDbConnectionService.saveDatabase();
  $scope.theme = 'classic';
}
```

Similarly, premium fonts are restricted to Supporter Edition users:

```js
let font = BibiscoPropertiesService.getProperty('font');
if (font!=='courier' && font!=='times' && font!=='arial' && SupporterEditionChecker.isTrialExpired()) {
  BibiscoPropertiesService.setProperty('font', 'courier');
  BibiscoDbConnectionService.saveDatabase();
}
```

Sources:
- [app/app.module.js:42-68]()
- [app/css/bibisco.css:1507-1550]()

## Trial Mode System

The application includes a trial system that allows users to experience premium features for a limited time:

```mermaid
graph TD
    A["New User"] --> B["Initialize Trial"]
    B --> C["Store Initialization Date"]
    C --> D["Check Trial Status"]
    D --> E{"Current Time - Init Date < 30 days?"}
    E -- "Yes" --> F["Allow Premium Features"]
    E -- "No" --> G["Trial Expired"]
    G --> H["Show Upgrade Popup"]
```

The trial system is managed by these key functions:

- `isTrialActive()` - Checks if the user is in an active trial period
- `isTrialExpired()` - Determines if the trial period has ended
- `getRemainingTrialDays()` - Calculates remaining trial days

When the trial expires, the menu displays a section prompting the user to upgrade to the Supporter Edition:

```mermaid
graph TD
    A["Load Menu"] --> B{"Is Supporter?"}
    B -- "No" --> C["initCommunitySection()"]
    C --> D{"Is Trial Active?"}
    D -- "Yes" --> E["Show Remaining Days"]
    D -- "No" --> F["Show Upgrade Message"]
    B -- "Yes" --> G["Show Full Menu"]
```

Sources:
- [app/components/menu/menu.js:169-201]()
- [app/services/SupporterEditionChecker.js:1-1]()

## Popup System for Premium Features

When a user without Supporter Edition attempts to use a premium feature, the application shows a popup encouraging them to upgrade:

```mermaid
sequenceDiagram
    participant RTE as "RichTextEditor"
    participant SEC as "SupporterEditionChecker"
    participant Modal as "$uibModal"
    participant Popup as "SupporterEditionPopup"
    
    RTE->>SEC: filterAction(callback)
    SEC->>SEC: isSupporter()
    SEC->>Modal: open(supportereditionpopup)
    Modal->>Popup: create
    Popup->>Popup: $onInit()
    Popup->>RootScope: $emit('OPEN_SUPPORTER_EDITION_POPUP')
    Popup->>Popup: Display upgrade message
```

The popup includes:
- A message from the developer
- A "Get It" button that redirects to the purchase page
- A "Close" button with a countdown timer

Sources:
- [app/components/supporter-edition-popup/supporter-edition-popup.html:1-25]()
- [app/components/supporter-edition-popup/supporter-edition-popup.js:27-68]()

## Integration with Main Application

The Supporter Edition status is integrated throughout the application:

1. During application initialization, the system sets `$rootScope.ed` to either 'se' (Supporter Edition) or 'ce' (Community Edition)
2. UI components use this value to conditionally display premium features or markers
3. The menu displays a special section for Community Edition users promoting the Supporter Edition

```js
$rootScope.ceSuffix = SupporterEditionChecker.isSupporter() ? '' : '_ce';
$rootScope.ed = SupporterEditionChecker.isSupporter() ? 'se' : 'ce';
```

Sources:
- [app/app.module.js:107-108]()
- [app/css/bibisco.css:362-383]() 
- [app/components/menu/menu.js:169-201]()