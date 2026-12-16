<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 10 User Profile & Writing Statistics · fetched 2026-11-12 -->

# User Profile & Writing Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/profile/ProfileView.tsx
- frontend/src/components/profile/useProfileSettings.ts
- frontend/src/components/profile/useSaveAvatar.ts
- frontend/src/components/profile/useSaveUserName.ts
- frontend/src/components/profile/useWritingActivity.ts
- frontend/src/components/profile/useWritingStats.ts
- internal/writing/store.go
- internal/writing/types.go

</details>



The User Profile system manages personal identity (nicknames, avatars) and tracks long-term writing productivity. It combines a React-based frontend view with a persistent SQLite-backed logging system to generate heatmaps, streaks, and cumulative statistics.

## Overview & Purpose

The profile system serves two primary functions:
1.  **Identity Management**: Allows users to set a custom nickname and upload an avatar, which are stored in the global application settings [frontend/src/components/profile/ProfileView.tsx:16-17]().
2.  **Activity Tracking**: Records every word count change across all novels and chapters via a `WritingLog` [internal/writing/types.go:7-14](). This data is aggregated to calculate streaks, total word counts, and daily activity heatmaps [internal/writing/store.go:59-87]().

## Data Flow: Writing Statistics

Writing activity is captured at the database level whenever content changes. The backend uses a `WritingLog` table to store granular deltas rather than just final totals, allowing for time-series analysis.

### The Writing Log Store
The `writing.Store` manages the persistence of `WritingLog` entities. Every time a user or the AI modifies a chapter, the system calculates the `WordDelta` (difference in word count) and records it [internal/writing/store.go:23-36]().

| Entity | Purpose | Key Fields |
| :--- | :--- | :--- |
| `WritingLog` | Raw event log | `Date`, `NovelID`, `WordDelta` [internal/writing/types.go:7-14]() |
| `DailyActivity` | Aggregated daily view | `Date`, `Words` (SUM of deltas) [internal/writing/types.go:19-22]() |
| `WritingStats` | Global summary | `TotalWords`, `CurrentStreak`, `LongestStreak` [internal/writing/types.go:25-32]() |

### Streak Calculation Logic
The system calculates streaks by analyzing the sequence of dates in the `writing_log` where `word_delta > 0` [internal/writing/store.go:90-97]().
*   **Longest Streak**: The maximum number of consecutive days with positive word deltas [internal/writing/store.go:112-124]().
*   **Current Streak**: Calculated by counting backwards from "Today" or "Yesterday". If the last recorded activity was more than 48 hours ago, the current streak resets to 0 [internal/writing/store.go:127-140]().

### Natural Language to Code Entity Mapping (Stats)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'My Writing Heatmap'"]
        B["'Current Streak'"]
        C["'Total Word Count'"]
    end

    subgraph "Code Entity Space"
        A --> D["GetDailyActivity()"]
        B --> E["computeStreaks()"]
        C --> F["GetWritingStats()"]
        
        D -- "SQL: SUM(word_delta)" --> G[("writing_log table")]
        E -- "Date Sequence Analysis" --> G
        F -- "SQL: COALESCE(SUM(word_delta), 0)" --> G
    end

    Sources["Sources: internal/writing/store.go:38-143"]
```
Sources: [internal/writing/store.go:38-143](), [internal/writing/types.go:7-32]()

## Frontend Implementation: ProfileView

The `ProfileView` component is a centralized dashboard for user settings and statistics. It utilizes TanStack Query for data fetching and mutations to ensure UI synchronization.

### State & Hooks
The view is powered by several specialized hooks that interface with the Wails backend:
*   `useWritingActivity`: Fetches data for the contribution grid (heatmap) [frontend/src/components/profile/useWritingActivity.ts:13-21]().
*   `useWritingStats`: Retrieves the `WritingStats` object [frontend/src/components/profile/useWritingStats.ts:12-19]().
*   `useProfileSettings`: Fetches the user's nickname and avatar path from global config [frontend/src/components/profile/useProfileSettings.ts:15-22]().
*   `useSaveAvatar` & `useSaveUserName`: Mutations for updating profile information [frontend/src/components/profile/useSaveAvatar.ts:10-14](), [frontend/src/components/profile/useSaveUserName.ts:11-19]().

### Avatar & Name Management
*   **Avatar Upload**: Files are read as an `ArrayBuffer`, converted to a `Uint8Array`, and sent to the backend via `SaveAvatar` [frontend/src/components/profile/ProfileView.tsx:57-70]().
*   **Cache Busting**: To handle avatar updates without URL changes, the frontend uses an `avatarKey` state to append a versioning query parameter (`/avatar?v=...`) to the image source [frontend/src/components/profile/ProfileView.tsx:44](), [frontend/src/components/profile/ProfileView.tsx:130]().

### UI Interaction Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant P as ProfileView
    participant Q as TanStack Query
    participant B as Wails Backend (App.go)

    U->>P: Edit Nickname
    P->>B: SaveUserName(newName)
    B-->>P: Success
    P->>Q: invalidateQueries(settingsKeys.all)
    Q->>B: GetSettings()
    B-->>Q: Updated AppSettings
    Q-->>P: Render New Name
```
Sources: [frontend/src/components/profile/ProfileView.tsx:12-91](), [frontend/src/components/profile/useSaveUserName.ts:11-19](), [frontend/src/components/profile/useSaveAvatar.ts:10-14]()

## Data Persistence & Queries

The backend uses GORM to interact with the SQLite database for writing logs.

### Daily Activity Aggregation
The `GetDailyActivity` function aggregates word counts over a rolling window (default 12 months). It filters for `word_delta > 0` to ensure that deletions do not negatively impact the visual heatmap, focusing on "creative effort" rather than net document size [internal/writing/store.go:39-57]().

### Global Statistics
`GetWritingStats` combines several aggregate queries:
1.  **Total Words**: Sum of all positive deltas [internal/writing/store.go:62-67]().
2.  **Active Days**: Count of distinct dates with positive deltas [internal/writing/store.go:70-75]().
3.  **Entity Counts**: The total number of novels and chapters currently in the database [internal/writing/store.go:84-85]().

Sources: [internal/writing/store.go:12-87](), [internal/writing/types.go:7-32]()

---

