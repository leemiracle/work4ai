<!-- source: DeepWiki mcp.deepwiki.com · repo teriflix/scrite · page 7 Network & User Management · fetched 2026-11-12 -->

# Network & User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/dialogs/UserAccountDialog.qml
- qml/dialogs/useraccountdialog/AccountEmailScreen.qml
- qml/dialogs/useraccountdialog/UserProfileScreen.qml
- qml/helpers/UserAccountToolButton.qml
- src/network/restapicall.cpp
- src/network/restapicall.h
- src/network/user.cpp
- src/network/user.h

</details>



This document covers Scrite's network communication and user management systems, including user authentication, account management, subscription handling, and cloud-based feature access control. The system manages user sessions, device activations, subscription plans, and provides a REST API framework for communicating with Scrite's backend services.

For information about the core application architecture, see [Application Architecture](#2). For details about UI components and their data binding, see [User Interface](#3).

## Architecture Overview

The network and user management system consists of several interconnected components that handle authentication, API communication, and subscription-based feature access. The system is built around a singleton `User` class that manages account state and coordinates with various REST API services.

```mermaid
graph TB
    subgraph "User Management Core"
        USER["User (Singleton)"]
        USERINFO["UserInfo"]
        USERSUB["UserSubscriptionInfo"]
        USERINSTALL["UserInstallationInfo"]
        USERMSG["UserMessage"]
    end
    
    subgraph "REST API Layer"
        RESTAPI["RestApi (Singleton)"]
        RESTAPICALL["RestApiCall (Base)"]
        APICALLQUEUE["RestApiCallQueue"]
        NAM["NetworkAccessManager"]
    end
    
    subgraph "Specific API Calls"
        USERME["UserMeRestApiCall"]
        CHECKUSER["AppCheckUserRestApiCall"]
        ACTIVATE["AppActivateDeviceRestApiCall"]
        SESSIONNEW["SessionNewRestApiCall"]
        INSTALLUPDATE["InstallationUpdateRestApiCall"]
    end
    
    subgraph "Feature Management"
        APPFEATURE["AppFeature"]
        SCRITE["Scrite::AppFeature (Enum)"]
    end
    
    subgraph "Local Storage"
        LOCALSTORAGE["LocalStorage"]
        SESSIONTOKEN["sessionToken"]
        LOGINTOKEN["loginToken"]
        USERDATA["user data"]
    end
    
    subgraph "UI Components"
        USERACCOUNTDIALOG["UserAccountDialog"]
        USERPROFILESCREEN["UserProfileScreen"]
        USERACCOUNTTOOLBUTTON["UserAccountToolButton"]
    end
    
    USER --> USERINFO
    USER --> USERSUB
    USER --> USERINSTALL
    USER --> USERMSG
    
    RESTAPI --> APICALLQUEUE
    RESTAPICALL --> NAM
    APICALLQUEUE --> RESTAPICALL
    
    USERME --> RESTAPICALL
    CHECKUSER --> RESTAPICALL
    ACTIVATE --> RESTAPICALL
    SESSIONNEW --> RESTAPICALL
    INSTALLUPDATE --> RESTAPICALL
    
    USER --> USERME
    USER --> LOCALSTORAGE
    
    APPFEATURE --> USER
    APPFEATURE --> SCRITE
    
    USERACCOUNTDIALOG --> USER
    USERPROFILESCREEN --> USER
    USERACCOUNTTOOLBUTTON --> USER
    
    LOCALSTORAGE --> SESSIONTOKEN
    LOCALSTORAGE --> LOGINTOKEN
    LOCALSTORAGE --> USERDATA
```

**Sources:** [src/network/user.h:404-472](), [src/network/restapicall.h:33-71](), [src/network/user.cpp:412-449](), [src/network/restapicall.cpp:33-106]()

## User Authentication System

The authentication system manages user login state, session tokens, and device activation through a multi-step process. The `User` singleton class coordinates authentication state across the application.

```mermaid
sequenceDiagram
    actor U as "User"
    participant UI as "AccountEmailScreen"
    participant CU as "AppCheckUserRestApiCall"
    participant AD as "AppActivateDeviceRestApiCall"
    participant SN as "SessionNewRestApiCall"
    participant UM as "UserMeRestApiCall"
    participant LS as "LocalStorage"
    participant US as "User Singleton"
    
    U->>UI: "Enter email & details"
    UI->>CU: "call()"
    CU-->>UI: "User exists/new user"
    
    UI->>AD: "setActivationCode()"
    AD->>AD: "call()"
    AD-->>LS: "Store tokens"
    AD-->>US: "loadInfoUsingRestApiCall()"
    
    US->>UM: "call()"
    UM-->>LS: "Store user data"
    UM-->>US: "setInfo(UserInfo)"
    
    Note over SN: "Background token refresh"
    SN->>SN: "call()"
    SN-->>LS: "Update sessionToken"
```

**Sources:** [qml/dialogs/useraccountdialog/AccountEmailScreen.qml:218-251](), [src/network/restapicall.cpp:814-846](), [src/network/user.cpp:412-449](), [src/network/restapicall.cpp:869-880]()

### Authentication Flow Components

The authentication process involves several key classes:

- **`AppCheckUserRestApiCall`**: Validates user email and collects initial profile information
- **`AppActivateDeviceRestApiCall`**: Activates the current device installation with an activation code
- **`SessionNewRestApiCall`**: Creates new session tokens for authenticated API access
- **`UserMeRestApiCall`**: Retrieves and updates user profile information

Authentication tokens are managed through `LocalStorage`:
- `loginToken`: Long-term authentication token
- `sessionToken`: Short-term access token for API calls
- `userId`: User identifier for session validation

**Sources:** [src/network/restapicall.h:309-364](), [src/network/restapicall.h:410-438](), [src/network/restapicall.h:748-770](), [src/network/restapicall.h:458-486]()

## REST API Communication Layer

The REST API system provides a structured framework for communicating with Scrite's backend services. All API communication flows through the `RestApi` singleton and uses the `RestApiCall` base class.

```mermaid
graph TB
    subgraph "API Call Lifecycle"
        CREATE["RestApiCall Created"]
        QUEUE["queue(RestApiCallQueue)"]
        CALL["call()"]
        REQUEST["HTTP Request"]
        RESPONSE["HTTP Response"]
        PARSE["Parse JSON"]
        FINISHED["finished() signal"]
    end
    
    subgraph "Request Processing"
        COMPILE["LocalStorage::compile(data)"]
        HEADERS["Add Headers (key, token, did, cid)"]
        URL["Build URL with endpoint"]
        NETWORK["NetworkAccessManager"]
    end
    
    subgraph "Response Handling"
        SUCCESS["Success Response"]
        ERROR["Error Response"]
        NETWORKERR["Network Error"]
        TOKENERR["Token Error"]
        REFRESH["Request Token Refresh"]
    end
    
    CREATE --> QUEUE
    QUEUE --> CALL
    CALL --> COMPILE
    COMPILE --> HEADERS
    HEADERS --> URL
    URL --> REQUEST
    REQUEST --> NETWORK
    NETWORK --> RESPONSE
    RESPONSE --> PARSE
    PARSE --> SUCCESS
    PARSE --> ERROR
    PARSE --> NETWORKERR
    ERROR --> TOKENERR
    TOKENERR --> REFRESH
    SUCCESS --> FINISHED
    ERROR --> FINISHED
    NETWORKERR --> FINISHED
```

**Sources:** [src/network/restapicall.cpp:218-316](), [src/network/restapicall.cpp:411-430](), [src/network/restapicall.cpp:336-380]()

### API Call Queue Management

The `RestApiCallQueue` system ensures ordered execution of API calls, particularly important for session management:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `RestApiCallQueue` | Sequential execution of API calls | `enqueue()`, `remove()`, `callNext()` |
| `RestApi::sessionApiQueue()` | Queue for session-related calls | Singleton access via `RestApi::instance()` |
| `RestApiCallList` | UI-bindable list of API calls | `addCall()`, `busyCount`, `busy` property |

**Sources:** [src/network/restapicall.h:198-239](), [src/network/restapicall.cpp:442-550](), [src/network/restapicall.h:241-283]()

## Feature Management System

The subscription-based feature system controls access to premium functionality through the `AppFeature` class and `Scrite::AppFeature` enumeration. Features are enabled based on user subscription status and plan details.

```mermaid
graph TB
    subgraph "Feature Evaluation"
        AF["AppFeature Instance"]
        USER["User::instance()"]
        USERINFO["UserInfo"]
        FEATURES["availableFeatures[]"]
        SUBS["subscriptions[]"]
    end
    
    subgraph "Feature Check Flow"
        REEVALUATE["reevaluate()"]
        LOGGEDIN["isLoggedIn()"]
        HASSUB["hasActiveSubscription"]
        CHECKFEATURE["isFeatureEnabled()"]
        SETENABLED["setEnabled()"]
    end
    
    subgraph "Feature Types"
        INTFEATURE["feature (int)"]
        STRINGFEATURE["featureName (string)"]
        PLANFEATURES["UserSubscriptionPlanInfo.features"]
    end
    
    AF --> REEVALUATE
    REEVALUATE --> USER
    USER --> USERINFO
    USERINFO --> LOGGEDIN
    LOGGEDIN --> HASSUB
    HASSUB --> FEATURES
    HASSUB --> SUBS
    FEATURES --> CHECKFEATURE
    SUBS --> PLANFEATURES
    PLANFEATURES --> CHECKFEATURE
    CHECKFEATURE --> SETENABLED
    
    INTFEATURE --> CHECKFEATURE
    STRINGFEATURE --> CHECKFEATURE
```

**Sources:** [src/network/user.cpp:736-804](), [src/network/user.h:474-508](), [src/network/user.cpp:299-307](), [src/network/user.cpp:213-221]()

### Subscription Management

User subscriptions are managed through several data structures:

- **`UserSubscriptionInfo`**: Contains subscription details, dates, and plan information
- **`UserSubscriptionPlanInfo`**: Defines plan features, pricing, and device limits  
- **`UserInfo.availableFeatures`**: List of currently enabled feature strings
- **`UserInfo.hasActiveSubscription`**: Boolean flag for subscription status

Feature evaluation occurs automatically when user info changes through the `User::infoChanged` signal.

**Sources:** [src/network/user.h:137-200](), [src/network/user.h:86-135](), [src/network/user.h:292-303](), [src/network/user.cpp:512-522]()

## User Interface Components

The UI layer provides several components for user account management, each with specific responsibilities for different aspects of the user experience.

### Primary UI Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `UserAccountDialog` | Main account management interface | Modal dialog, screen navigation, handles login/logout |
| `UserProfileScreen` | Profile editing and subscription management | Tabbed interface (Profile, Subscriptions, Installations, Notifications) |
| `UserAccountToolButton` | Header bar user status indicator | Shows user avatar, unread message count, subscription days remaining |
| `AccountEmailScreen` | Initial user registration | Collects email and profile information |

**Sources:** [qml/dialogs/UserAccountDialog.qml:49-90](), [qml/dialogs/useraccountdialog/UserProfileScreen.qml:49-122](), [qml/helpers/UserAccountToolButton.qml:26-182](), [qml/dialogs/useraccountdialog/AccountEmailScreen.qml:28-252]()

### User State Management in UI

The UI components are reactive to user state changes through data binding:

```mermaid
graph LR
    subgraph "User State"
        USERSINGLETON["User::instance()"]
        LOGGEDIN["loggedIn property"]
        INFO["info property"]  
        MESSAGES["messages property"]
        BUSY["busy property"]
    end
    
    subgraph "UI Bindings"
        TOOLBUTTON["UserAccountToolButton"]
        DIALOG["UserAccountDialog"]
        PROFILE["UserProfileScreen"]
        EMAIL["AccountEmailScreen"]
    end
    
    subgraph "Visual Indicators"
        AVATAR["User Avatar/Initials"]
        BADGE["Unread Message Badge"]
        BUSYIND["BusyIndicator"]
        TRIALDAYS["Trial Days Remaining"]
    end
    
    USERSINGLETON --> LOGGEDIN
    USERSINGLETON --> INFO  
    USERSINGLETON --> MESSAGES
    USERSINGLETON --> BUSY
    
    LOGGEDIN --> TOOLBUTTON
    INFO --> TOOLBUTTON
    MESSAGES --> TOOLBUTTON
    BUSY --> TOOLBUTTON
    
    TOOLBUTTON --> AVATAR
    TOOLBUTTON --> BADGE
    TOOLBUTTON --> BUSYIND
    TOOLBUTTON --> TRIALDAYS
    
    LOGGEDIN --> DIALOG
    INFO --> PROFILE
    BUSY --> EMAIL
```

**Sources:** [qml/helpers/UserAccountToolButton.qml:56-180](), [qml/dialogs/UserAccountDialog.qml:38-89](), [qml/dialogs/useraccountdialog/UserProfileScreen.qml:130-157](), [qml/dialogs/useraccountdialog/AccountEmailScreen.qml:54-216]()

## Data Models and Message System

The system includes comprehensive data models for user information and a messaging system for notifications.

### Core Data Structures

The user management system defines several Q_GADGET structures for data exchange:

- **`UserInstallationInfo`**: Device and installation tracking with platform details, activation status, and session dates
- **`UserSubscriptionPlanInfo`**: Plan specifications including features, pricing, duration, and device limits
- **`UserSubscriptionInfo`**: Active subscription details with status flags and expiration handling
- **`UserMessage`**: System notifications with buttons for user actions

**Sources:** [src/network/user.h:23-84](), [src/network/user.h:86-135](), [src/network/user.h:137-200](), [src/network/user.h:345-402]()

### Message and Notification System

User messages are managed through a polling system with local storage persistence:

```mermaid
sequenceDiagram
    participant TIMER as "m_checkForMessagesTimer"
    participant USER as "User"
    participant API as "UserMessagesRestApiCall"
    participant STORAGE as "LocalStorage"
    participant UI as "UI Components"
    
    TIMER->>USER: "timeout() every 30s"
    USER->>API: "checkForMessagesNow()"
    API-->>USER: "messages array"
    USER->>USER: "Filter new messages"
    USER->>STORAGE: "storeMessages()"
    USER->>UI: "messagesChanged() signal"
    USER->>UI: "notifyImportantMessages()"
```

Message types include `DefaultType` and `ImportantType`, with important messages triggering immediate UI notifications. Messages support action buttons with URL and command actions for user interaction.

**Sources:** [src/network/user.cpp:602-642](), [src/network/user.cpp:644-695](), [src/network/user.h:345-402](), [src/network/user.h:307-343]()

---

