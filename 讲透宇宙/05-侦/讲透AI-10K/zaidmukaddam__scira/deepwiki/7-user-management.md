<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 7 User Management · fetched 2026-11-19 -->

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/actions.ts](app/actions.ts)
- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



This document covers the user management system in Scira, including authentication mechanisms, user preferences, chat history operations, subscription management, and usage tracking. The system integrates multiple providers and storage layers to deliver a comprehensive user experience.

For authentication flow details, see [Authentication & Authorization](#7.1). For chat operations within the interface, see [Chat Interface & User Input](#4). For subscription-related UI components, see [Subscription & Pro Features](#7.4).

## Overview

The user management system is built on several integrated subsystems:

1.  **Authentication Layer** - Better Auth integration with OAuth providers and session management.
2.  **User Data Layer** - Comprehensive user data fetching with Pro status, preferences, and metadata.
3.  **Settings & Preferences** - Custom instructions, search providers, UI ordering, and feature toggles.
4.  **Chat Management** - CRUD operations, visibility control, title generation, and branching.
5.  **Subscription System** - Polar and DodoPayments integration for Pro tier management.
6.  **Usage Tracking** - Rate limiting, usage counting with caching, and analytics.

All user operations use React Query for client-side state management with optimistic updates, and server actions for data persistence.

## User Data Architecture

### User Data Fetching Strategy

The system employs a two-tier user data fetching strategy optimized for different use cases:

**User Data Fetching Diagram**

```mermaid
graph TB
    Client["Client Component"]
    
    subgraph "Lightweight Auth Check"
        getLightweightUser["getLightweightUser()<br/>Server Action"]
        getLightweightUserAuth["getLightweightUserAuth()<br/>lib/user-data-server.ts"]
        LightweightData["Returns:<br/>- userId<br/>- authenticated status<br/>- Fast, minimal query"]
    end
    
    subgraph "Comprehensive User Data"
        getCurrentUser["getCurrentUser()<br/>Server Action"]
        getComprehensiveUserData["getComprehensiveUserData()<br/>lib/user-data-server.ts"]
        ComprehensiveData["Returns:<br/>- Full user profile<br/>- Pro status (Polar + Dodo)<br/>- Preferences<br/>- Subscription details"]
    end
    
    subgraph "Data Sources"
        BetterAuth["Better Auth<br/>getUser()"]
        PolarAPI["Polar Subscriptions<br/>customer.subscriptions.list()"]
        DodoAPI["DodoPayments Status<br/>dodoProStatus"]
        UserPrefs["User Preferences Cache<br/>getCachedUserPreferencesByUserId()"]
    end
    
    Client --> getLightweightUser
    Client --> getCurrentUser
    
    getLightweightUser --> getLightweightUserAuth
    getLightweightUserAuth --> LightweightData
    
    getCurrentUser --> getComprehensiveUserData
    
    getComprehensiveUserData --> BetterAuth
    getComprehensiveUserData --> PolarAPI
    getComprehensiveUserData --> DodoAPI
    getComprehensiveUserData --> UserPrefs
    
    getComprehensiveUserData --> ComprehensiveData
```

Sources: [app/actions.ts:90-101](), [lib/db/queries.ts:74-90]()

The `getComprehensiveUserData()` function aggregates user information from multiple sources:

*   **Better Auth Session**: Base user profile (id, name, email, image) via `getUser` [lib/db/queries.ts:74-80]().
*   **Polar Subscriptions**: Checks for active recurring subscriptions.
*   **DodoPayments Status**: Checks `dodoProStatus` field for Indian users.
*   **User Preferences**: Cached preferences via `getCachedUserPreferencesByUserId()` [app/actions.ts:67]().
*   **Pro Status Calculation**: Combines both Polar and DodoPayments to determine `isProUser` flag [components/settings-dialog.tsx:135-136]().

Sources: [app/actions.ts:89-94](), [components/settings-dialog.tsx:130-136]()

### ComprehensiveUserData Type

The comprehensive user data structure provides a unified interface for the frontend to determine access levels and personalize the experience.

```typescript
// Defined in lib/user-data-server.ts (referenced via app/actions.ts:65)
export type ComprehensiveUserData = {
  id: string;
  name: string;
  email: string;
  image: string;
  isProUser: boolean;
  isMaxUser?: boolean;
  // ... other fields including preferences and subscription details
}
```

Sources: [app/actions.ts:89-94](), [components/settings-dialog.tsx:186]()

## Settings & Preferences Management

### Custom Instructions System

Custom instructions allow users to personalize AI behavior across all search modes. The system provides server-side persistence with client-side caching.

**Custom Instructions Data Flow**

```mermaid
graph TB
    SettingsUI["SettingsDialog<br/>PreferencesSection"]
    
    subgraph "React Query Layer"
        QueryKey["queryKey: ['customInstructions', userId]"]
        QueryFn["queryFn: getCustomInstructions()"]
        SaveMutation["saveMutation: saveCustomInstructions()"]
        DeleteMutation["deleteMutation: deleteCustomInstructionsAction()"]
    end
    
    subgraph "Server Actions"
        getCustomInstructions["getCustomInstructions(user)<br/>app/actions.ts:31"]
        saveCustomInstructions["saveCustomInstructions(content)<br/>app/actions.ts:35"]
        deleteCustomInstructions["deleteCustomInstructionsAction()<br/>app/actions.ts:34"]
    end
    
    subgraph "Database Operations"
        getCustomInstructionsByUserId["getCustomInstructionsByUserId()<br/>lib/db/queries.ts:31"]
        createCustomInstructions["createCustomInstructions()<br/>lib/db/queries.ts:32"]
        updateCustomInstructions["updateCustomInstructions()<br/>lib/db/queries.ts:33"]
        deleteCustomInstructionsDB["deleteCustomInstructions()<br/>lib/db/queries.ts:34"]
    end
    
    subgraph "Database"
        CustomInstructionsTable["customInstructions table<br/>- userId<br/>- content<br/>- createdAt<br/>- updatedAt"]
    end
    
    SettingsUI --> QueryKey
    QueryKey --> QueryFn
    QueryFn --> getCustomInstructions
    
    SettingsUI --> SaveMutation
    SaveMutation --> saveCustomInstructions
    saveCustomInstructions --> createCustomInstructions
    saveCustomInstructions --> updateCustomInstructions
    
    SettingsUI --> DeleteMutation
    DeleteMutation --> deleteCustomInstructions
    deleteCustomInstructions --> deleteCustomInstructionsDB
    
    getCustomInstructions --> getCustomInstructionsByUserId
    getCustomInstructionsByUserId --> CustomInstructionsTable
    createCustomInstructions --> CustomInstructionsTable
    updateCustomInstructions --> CustomInstructionsTable
    deleteCustomInstructionsDB --> CustomInstructionsTable
```

Sources: [app/actions.ts:31-35](), [components/settings-dialog.tsx:34-36]()

### Preference Persistence Strategy

User preferences use a dual-storage approach: `localStorage` for UI preferences and database for persistent settings.

| Preference | Storage | Key/Field | Type |
| :--- | :--- | :--- | :--- |
| Search Provider | localStorage | `scira-search-provider` | `'exa' \| 'parallel' \| 'tavily' \| 'firecrawl'` |
| Extreme Search Provider | localStorage | `scira-extreme-search-provider` | `'exa' \| 'parallel'` |
| Location Metadata | localStorage | `scira-location-metadata-enabled` | `boolean` |
| Custom Instructions | Database | `customInstructions.content` | `text` |
| User Preferences | Database | `user_preferences` table | `jsonb` |

Sources: [components/settings-dialog.tsx:25](), [lib/db/schema.ts:241-254]()

The `useSyncedPreferences` hook provides cross-tab synchronization for `localStorage` preferences using the Storage API's `storage` event.

Sources: [components/settings-dialog.tsx:25]()

## Chat History & Management

### Chat CRUD Operations

Chat management provides full CRUD operations with ownership validation and cache management.

**Chat Management Data Flow**

```mermaid
graph TB
    Client["Client Component"]
    
    subgraph "Server Actions (app/actions.ts)"
        getChatsByUserId["getChatsByUserId()"]
        deleteChatById["deleteChatById()"]
        updateChatVisibilityById["updateChatVisibilityById()"]
        updateChatTitleById["updateChatTitleById()"]
        getChatById["getChatById()"]
    end
    
    subgraph "Database Queries (lib/db/queries.ts)"
        DBGetChats["Query: chat table<br/>WHERE userId = ?<br/>ORDER BY updatedAt DESC"]
        DBDeleteChat["Delete: chat + messages<br/>WHERE id = ? AND userId = ?"]
        DBUpdateVisibility["Update: chat.visibility<br/>WHERE id = ? AND userId = ?"]
        DBUpdateTitle["Update: chat.title<br/>WHERE id = ? AND userId = ?"]
        DBGetChat["Query: chat table<br/>LEFT JOIN user<br/>WHERE id = ?"]
    end
    
    subgraph "Persistence"
        ChatTable["chat table"]
        MessageTable["message table"]
    end
    
    Client --> getChatsByUserId
    Client --> deleteChatById
    Client --> updateChatVisibilityById
    Client --> updateChatTitleById
    Client --> getChatById
    
    getChatsByUserId --> DBGetChats
    deleteChatById --> DBDeleteChat
    updateChatVisibilityById --> DBUpdateVisibility
    updateChatTitleById --> DBUpdateTitle
    getChatById --> DBGetChat
    
    DBGetChats --> ChatTable
    DBDeleteChat --> ChatTable
    DBDeleteChat --> MessageTable
```

Sources: [app/actions.ts:12-20](), [lib/db/queries.ts:92-142]()

### Chat Metadata Access

The `getChatMeta()` server action provides lightweight chat metadata access with ownership validation. It checks if the `viewerUserId` matches the `chat.userId` to set the `isOwner` flag.

Sources: [app/actions.ts:104-134]()

### Chat Branching

The system supports branching conversations to explore alternative discussion paths. The `branchOutChat()` server action creates a new chat from a specific message pair.

Sources: [components/message-parts/index.tsx:13]()

## Subscription & Pro Features

### Multi-Provider Subscription System

Scira integrates two subscription providers to support different user regions and payment methods.

**Subscription Provider Architecture**

```mermaid
graph TB
    User["User Account"]
    
    subgraph "Polar (International)"
        PolarSub["Polar Subscriptions"]
        PolarTable["subscription table"]
    end
    
    subgraph "DodoPayments (India)"
        DodoSub["DodoPayments"]
        DodoTable["dodosubscription table"]
    end
    
    subgraph "Pro Status Calculation"
        CheckPolar["Check Polar Status"]
        CheckDodo["Check DodoPayments Status"]
        CombineStatus["Combine Results:<br/>isProUser = Polar OR Dodo"]
    end
    
    User --> PolarSub
    User --> DodoSub
    
    PolarSub --> PolarTable
    DodoSub --> DodoTable
    
    PolarTable --> CheckPolar
    DodoTable --> CheckDodo
    
    CheckPolar --> CombineStatus
    CheckDodo --> CombineStatus
```

Sources: [lib/db/schema.ts:158-206](), [lib/db/queries.ts:36-71]()

### Pricing and Discounts

The system supports complex pricing logic, including:
*   **Proration Previews**: Using `previewMaxUpgrade` to show costs before upgrading [app/pricing/_component/pricing-table.tsx:24]().
*   **Student Discounts**: Detected via email domain (e.g., `.edu.in`, `.ac.in`) [app/pricing/_component/pricing-table.tsx:146-148]().
*   **Indian Market Support**: Localized pricing and UPI support via DodoPayments [app/pricing/_component/pricing-table.tsx:161]().

Sources: [app/pricing/_component/pricing-table.tsx:145-175](), [lib/discount.ts:49]()

## Usage Tracking & Rate Limiting

### Usage Counting

Usage is tracked across multiple dimensions to enforce plan limits:
*   **Message Usage**: Total messages sent [app/actions.ts:26]().
*   **Extreme Search**: Deep research queries [app/actions.ts:21]().
*   **Provider Specific**: Anthropic and Google usage tracking for Max tier models [app/actions.ts:24-25]().

Sources: [app/actions.ts:21-30](), [lib/db/schema.ts:192-239]()

### Performance Caching

To minimize database load, usage counts are cached using a performance-cache layer with specific keys for each metric.

```typescript
// Cache keys defined in lib/performance-cache.ts
createMessageCountKey(userId)
createExtremeCountKey(userId)
createAnthropicCountKey(userId)
createGoogleCountKey(userId)
```

Sources: [app/actions.ts:56-62]()

For details on specific implementations, see the child pages:
*   [Authentication & Authorization](#7.1)
*   [Settings & Preferences](#7.2)
*   [Chat History & Management](#7.3)
*   [Subscription & Pro Features](#7.4)
*   [Usage Tracking & Rate Limiting](#7.5)

---

