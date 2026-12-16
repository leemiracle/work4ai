<!-- source: DeepWiki mcp.deepwiki.com · repo dingdangdog/cashbook · page 6 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/GlobalConfirm.vue](components/GlobalConfirm.vue)
- [components/dialog/FlowAutoDeduplicationDialog.vue](components/dialog/FlowAutoDeduplicationDialog.vue)
- [components/dialog/FlowAutoMergeDialog.vue](components/dialog/FlowAutoMergeDialog.vue)
- [middleware/auth.ts](middleware/auth.ts)
- [pages/500.vue](pages/500.vue)
- [prisma/migrations/20250206090137_update_user_email/migration.sql](prisma/migrations/20250206090137_update_user_email/migration.sql)
- [prisma/migrations/20250209061645_add_flow_and_book/migration.sql](prisma/migrations/20250209061645_add_flow_and_book/migration.sql)
- [prisma/migrations/20250316033948_fix_budget_month/migration.sql](prisma/migrations/20250316033948_fix_budget_month/migration.sql)
- [prisma/schema.prisma](prisma/schema.prisma)
- [server/api/check.ts](server/api/check.ts)
- [server/api/checkuser.ts](server/api/checkuser.ts)
- [server/api/entry/flow/condidate/autos.ts](server/api/entry/flow/condidate/autos.ts)
- [server/api/entry/flow/condidate/confirm.ts](server/api/entry/flow/condidate/confirm.ts)
- [server/api/entry/flow/condidate/ignore.ts](server/api/entry/flow/condidate/ignore.ts)
- [server/api/entry/flow/condidate/ignoreAll.ts](server/api/entry/flow/condidate/ignoreAll.ts)
- [server/api/entry/flow/deduplication/autos.ts](server/api/entry/flow/deduplication/autos.ts)
- [utils/confirm.ts](utils/confirm.ts)
- [utils/flag.ts](utils/flag.ts)

</details>



This document covers the advanced functionality of the Cashbook application, including automated transaction reconciliation (auto-merge), duplicate detection and removal (deduplication), and the authentication system that secures the application. These features enhance the user experience by automating common data management tasks and ensuring secure access to financial data.

For basic transaction management features, see [Flow Management](#4.1). For administrative backup and restore capabilities, see [Backup and Restore](#5.2).

## Auto-merge Transaction Reconciliation

The auto-merge system automatically identifies and reconciles matching income and expenditure transactions, helping users balance their accounts by eliminating offsetting entries. This feature is particularly useful for handling transfers between accounts or refunds.

### Auto-merge Architecture

```mermaid
graph TB
    subgraph "Auto-merge Flow Detection"
        AutoMergeDialog["FlowAutoMergeDialog.vue"]
        CandidateAPI["api/entry/flow/condidate/autos"]
        ConfirmAPI["api/entry/flow/condidate/confirm"]
        IgnoreAPI["api/entry/flow/condidate/ignore"]
        IgnoreAllAPI["api/entry/flow/condidate/ignoreAll"]
    end
    
    subgraph "Database Layer"
        FlowTable["Flow Table"]
        EliminateField["eliminate: 0|1|-1"]
    end
    
    subgraph "UI Components"
        MergeButton["Auto-merge Button"]
        CandidateTable["Candidate Pairs Table"]
        ConfirmDialog["Confirmation Dialog"]
    end
    
    MergeButton --> AutoMergeDialog
    AutoMergeDialog --> CandidateAPI
    CandidateAPI --> FlowTable
    FlowTable --> CandidateTable
    CandidateTable --> ConfirmAPI
    CandidateTable --> IgnoreAPI
    CandidateTable --> IgnoreAllAPI
    ConfirmAPI --> EliminateField
    IgnoreAPI --> EliminateField
    IgnoreAllAPI --> EliminateField
```

Sources: `components/dialog/FlowAutoMergeDialog.vue`, `server/api/entry/flow/condidate/autos.ts`, `server/api/entry/flow/condidate/confirm.ts`, `server/api/entry/flow/condidate/ignore.ts`, `server/api/entry/flow/condidate/ignoreAll.ts`

### Candidate Detection Algorithm

The system identifies merge candidates by finding expenditure transactions that have matching income or non-accounting entries with identical amounts. The detection logic is implemented in [server/api/entry/flow/condidate/autos.ts:11-42]().

**Detection Criteria:**
- Expenditure flows with `eliminate: 0` (unprocessed)
- Matching income or "不计收支" (non-accounting) flows
- Identical `money` amounts
- Same `bookId` context

**Elimination States:**
| Value | Status | Description |
|-------|--------|-------------|
| `0` | Unprocessed | Available for auto-merge |
| `1` | Merged | Successfully reconciled |
| `-1` | Ignored | Excluded from future processing |

### Auto-merge User Interface

The `FlowAutoMergeDialog` component provides a full-screen interface for reviewing and processing merge candidates:

```mermaid
graph LR
    subgraph "Dialog Components"
        CandidateList["Candidate Pairs List"]
        ActionButtons["Action Buttons"]
        IgnoreAllBtn["Ignore All Button"]
    end
    
    subgraph "Data Structure"
        CandidatePair["CandidatePair Interface"]
        OutFlow["out: Flow"]
        InFlow["in: Flow"]
    end
    
    subgraph "User Actions"
        ConfirmBalance["confirmBalance()"]
        IgnoreBalance["ignoreBalance()"]
        IgnoreAllBalance["ignoreAllBalance()"]
    end
    
    CandidateList --> CandidatePair
    CandidatePair --> OutFlow
    CandidatePair --> InFlow
    ActionButtons --> ConfirmBalance
    ActionButtons --> IgnoreBalance
    IgnoreAllBtn --> IgnoreAllBalance
```

Sources: `components/dialog/FlowAutoMergeDialog.vue:1-136`

The interface displays candidates in a structured table format with expenditure and income columns, showing payment methods, categories, dates, descriptions, names, and amounts for easy comparison.

## Deduplication System

The deduplication system identifies and manages potentially duplicate financial transactions based on configurable matching criteria, allowing users to clean up their data efficiently.

### Deduplication Detection Logic

```mermaid
graph TB
    subgraph "Detection Configuration"
        CriteriaConfig["deduplicationCriteria"]
        NameMatch["name matching"]
        DescMatch["description matching"]
        TypeMatch["industryType matching"]
        FlowTypeMatch["flowType matching"]
        PayTypeMatch["payType matching"]
    end
    
    subgraph "Core Detection"
        BaseConditions["Base Conditions"]
        SameDay["same day"]
        SameMoney["same money"]
        DynamicCriteria["Dynamic Criteria"]
    end
    
    subgraph "Processing Pipeline"
        FlowQuery["All Flows Query"]
        SimilarityCheck["Similarity Detection"]
        GroupCreation["Duplicate Groups"]
        ProcessedTracking["Processed IDs Set"]
    end
    
    CriteriaConfig --> NameMatch
    CriteriaConfig --> DescMatch
    CriteriaConfig --> TypeMatch
    CriteriaConfig --> FlowTypeMatch
    CriteriaConfig --> PayTypeMatch
    
    BaseConditions --> SameDay
    BaseConditions --> SameMoney
    BaseConditions --> DynamicCriteria
    
    DynamicCriteria --> NameMatch
    DynamicCriteria --> DescMatch
    DynamicCriteria --> TypeMatch
    DynamicCriteria --> FlowTypeMatch
    DynamicCriteria --> PayTypeMatch
    
    FlowQuery --> SimilarityCheck
    SimilarityCheck --> BaseConditions
    SimilarityCheck --> GroupCreation
    GroupCreation --> ProcessedTracking
```

Sources: `server/api/entry/flow/deduplication/autos.ts:1-97`, `components/dialog/FlowAutoDeduplicationDialog.vue:18-25`

### Deduplication Criteria Configuration

The system provides flexible criteria selection implemented in [components/dialog/FlowAutoDeduplicationDialog.vue:19-25]():

```typescript
const deduplicationCriteria = ref({
  name: true,
  description: true,
  industryType: true,
  flowType: true,
  payType: true,
});
```

**Base Criteria (Always Applied):**
- Same date (`day` field)
- Identical amount (`money` field)

**Optional Criteria (User Configurable):**
- Transaction name matching
- Description matching  
- Industry type matching
- Flow type matching
- Payment type matching

### Duplicate Group Processing

The detection algorithm in [server/api/entry/flow/deduplication/autos.ts:38-90]() groups similar transactions:

1. **Sequential Processing**: Iterates through all flows to avoid missing combinations
2. **Processed Tracking**: Uses `Set<number>` to track already grouped transactions
3. **Group Formation**: Creates arrays of similar flows for user review
4. **Metadata Return**: Provides total group count and duplicate count statistics

## Authentication System

The authentication system provides secure access control using JWT tokens, route protection middleware, and session management.

### Authentication Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        LoginPage["Login Page"]
        AuthCookie["Authorization Cookie"]
        LocalStorage["Local Storage"]
    end
    
    subgraph "Middleware Layer"
        AuthMiddleware["auth.ts middleware"]
        RouteProtection["Route Protection"]
        UserValidation["User Validation"]
    end
    
    subgraph "API Layer"
        CheckUserAPI["api/checkuser"]
        CheckAPI["api/check"]
        UserInfoAPI["User Info Endpoint"]
    end
    
    subgraph "Database Layer"
        UserTable["User Table"]
        UserCount["User Count Check"]
        UserLookup["User Lookup"]
    end
    
    subgraph "Error Handling"
        ErrorPage500["500 Error Page"]
        LoginRedirect["Login Redirect"]
        CacheClearing["Cache Clearing"]
    end
    
    LoginPage --> AuthCookie
    AuthCookie --> AuthMiddleware
    AuthMiddleware --> CheckUserAPI
    CheckUserAPI --> UserTable
    UserTable --> UserLookup
    
    AuthMiddleware --> RouteProtection
    RouteProtection --> UserValidation
    UserValidation --> ErrorPage500
    UserValidation --> LoginRedirect
    
    CheckAPI --> UserCount
    ErrorPage500 --> CacheClearing
    CacheClearing --> LocalStorage
```

Sources: `middleware/auth.ts`, `server/api/checkuser.ts`, `server/api/check.ts`, `pages/500.vue`

### Route Protection Middleware

The `auth.ts` middleware implements comprehensive route protection:

**Authentication Flow:**
1. **Cookie Extraction**: Retrieves `Authorization` cookie value [middleware/auth.ts:10]()
2. **User Validation**: Calls `/api/checkuser` endpoint with Authorization header [middleware/auth.ts:5-13]()
3. **Error Handling**: Redirects to 500 page on API errors [middleware/auth.ts:15-16]()
4. **Session Cleanup**: Clears storage on invalid sessions [middleware/auth.ts:19-21]()
5. **Login Redirect**: Redirects to login with callback URL [middleware/auth.ts:23, 33-36]()

**Global State Management:**
The middleware updates `GlobalUserInfo.value` on successful authentication [middleware/auth.ts:28](), providing user context throughout the application.

### Session Management

```mermaid
graph LR
    subgraph "Session Storage"
        AuthCookie["Authorization Cookie"]
        BookName["bookName localStorage"]
        BookId["bookId localStorage"]
        UserInfo["GlobalUserInfo state"]
    end
    
    subgraph "Session Operations"
        SessionCreate["Session Creation"]
        SessionValidate["Session Validation"]
        SessionClear["Session Clearing"]
    end
    
    subgraph "Clear Operations"
        LocalStorageClear["localStorage.clear()"]
        SessionStorageClear["sessionStorage.clear()"]
        CookieClear["Cookie Clearing Loop"]
    end
    
    SessionCreate --> AuthCookie
    SessionCreate --> BookName
    SessionCreate --> BookId
    SessionCreate --> UserInfo
    
    SessionValidate --> AuthCookie
    SessionValidate --> UserInfo
    
    SessionClear --> LocalStorageClear
    SessionClear --> SessionStorageClear
    SessionClear --> CookieClear
```

Sources: `middleware/auth.ts:19-21`, `pages/500.vue:44-58`

### User Validation APIs

**CheckUser Endpoint** [server/api/checkuser.ts:1-16]():
- Extracts `userId` from JWT token
- Performs database lookup in `User` table
- Returns boolean success/failure status
- Automatically deletes invalid cookies

**System Check Endpoint** [server/api/check.ts:1-9]():
- Counts total users in system
- Returns `false` if no users exist (initial setup state)
- Used for determining if system initialization is required

## Global Confirmation System

The application implements a centralized confirmation dialog system for user action verification across all advanced features.

### Confirmation Architecture

```mermaid
graph TB
    subgraph "Confirmation State"
        ConfirmModel["ConfirmModel Interface"]
        GlobalModels["GlobalConfirmModels ref"]
        ThisModel["ThisConfirmModel ref"]
        DialogFlag["openConfirmDialogFlag ref"]
    end
    
    subgraph "Confirmation Actions"
        ConfirmAction["confirm()"]
        CancelAction["cancel()"]
        CloseAction["close()"]
        CloseConfirm["closeConfirm()"]
    end
    
    subgraph "UI Component"
        GlobalConfirmVue["GlobalConfirm.vue"]
        VDialog["v-dialog"]
        ActionButtons["Action Buttons"]
    end
    
    subgraph "Usage Examples"
        AutoMergeConfirm["Auto-merge Confirmation"]
        DeduplicationConfirm["Deduplication Confirmation"]
        DeleteConfirm["Delete Confirmation"]
    end
    
    ConfirmModel --> ThisModel
    ThisModel --> GlobalConfirmVue
    GlobalConfirmVue --> VDialog
    VDialog --> ActionButtons
    
    ActionButtons --> ConfirmAction
    ActionButtons --> CancelAction
    ActionButtons --> CloseAction
    
    ConfirmAction --> CloseConfirm
    CancelAction --> CloseConfirm
    CloseAction --> CloseConfirm
    
    AutoMergeConfirm --> ConfirmModel
    DeduplicationConfirm --> ConfirmModel
    DeleteConfirm --> ConfirmModel
```

Sources: `utils/confirm.ts`, `components/GlobalConfirm.vue`

### Confirmation Interface

The `ConfirmModel` interface [utils/confirm.ts:1-10]() defines the confirmation structure:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `title` | string | Yes | Dialog title |
| `content` | string | Yes | Dialog content/message |
| `confirmText` | string | No | Custom confirm button text |
| `cancelText` | string | No | Custom cancel button text |
| `closeText` | string | No | Custom close button text |
| `confirm` | Function | Yes | Confirmation callback |
| `cancel` | Function | No | Cancellation callback |
| `close` | Function | No | Close callback |

### Dialog Queue Management

The `Confirm.open()` method [utils/confirm.ts:17-31]() handles dialog chaining:
- Detects existing open dialogs
- Implements 100ms delay for dialog-to-dialog transitions
- Prevents dialog stacking conflicts
- Maintains smooth user experience

Sources: `utils/confirm.ts:17-31`, `components/GlobalConfirm.vue:4-30`

---

