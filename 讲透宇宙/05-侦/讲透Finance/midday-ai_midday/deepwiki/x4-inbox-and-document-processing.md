<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · extra page Inbox and Document Processing · fetched 2026-11-12 -->

# Inbox and Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/inbox/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/inbox/page.tsx)
- [apps/dashboard/src/components/file-preview.tsx](apps/dashboard/src/components/file-preview.tsx)
- [apps/dashboard/src/components/inbox/inbox-actions.tsx](apps/dashboard/src/components/inbox/inbox-actions.tsx)
- [apps/dashboard/src/components/inbox/inbox-empty.tsx](apps/dashboard/src/components/inbox/inbox-empty.tsx)
- [apps/dashboard/src/components/inbox/inbox-header.tsx](apps/dashboard/src/components/inbox/inbox-header.tsx)
- [apps/dashboard/src/components/inbox/inbox-item.tsx](apps/dashboard/src/components/inbox/inbox-item.tsx)
- [apps/dashboard/src/components/inbox/inbox-ordering.tsx](apps/dashboard/src/components/inbox/inbox-ordering.tsx)
- [apps/dashboard/src/components/inbox/inbox-search.tsx](apps/dashboard/src/components/inbox/inbox-search.tsx)
- [apps/dashboard/src/components/inbox/inbox-tabs.tsx](apps/dashboard/src/components/inbox/inbox-tabs.tsx)
- [apps/dashboard/src/components/inbox/inbox-view.tsx](apps/dashboard/src/components/inbox/inbox-view.tsx)
- [apps/dashboard/src/components/inbox/match-transaction.tsx](apps/dashboard/src/components/inbox/match-transaction.tsx)
- [apps/dashboard/src/components/inbox/suggested-match.tsx](apps/dashboard/src/components/inbox/suggested-match.tsx)
- [apps/dashboard/src/components/inbox/transaction-match-item.tsx](apps/dashboard/src/components/inbox/transaction-match-item.tsx)
- [apps/dashboard/src/components/select-attachment.tsx](apps/dashboard/src/components/select-attachment.tsx)
- [apps/dashboard/src/hooks/use-inbox-filter-params.ts](apps/dashboard/src/hooks/use-inbox-filter-params.ts)
- [apps/dashboard/src/hooks/use-inbox-params.ts](apps/dashboard/src/hooks/use-inbox-params.ts)
- [apps/dashboard/src/hooks/use-notifications.ts](apps/dashboard/src/hooks/use-notifications.ts)
- [apps/worker/src/schemas/inbox.ts](apps/worker/src/schemas/inbox.ts)
- [apps/worker/src/utils/enqueue.ts](apps/worker/src/utils/enqueue.ts)
- [apps/worker/src/utils/inbox-matching-notifications.ts](apps/worker/src/utils/inbox-matching-notifications.ts)
- [packages/db/src/queries/inbox-matching.ts](packages/db/src/queries/inbox-matching.ts)
- [packages/db/src/queries/transaction-attachments.ts](packages/db/src/queries/transaction-attachments.ts)
- [packages/jobs/scripts/register-bank-scheduler-team.ts](packages/jobs/scripts/register-bank-scheduler-team.ts)
- [packages/jobs/src/utils/inbox-matching-notifications.ts](packages/jobs/src/utils/inbox-matching-notifications.ts)
- [packages/jobs/src/utils/transaction-notifications.tsx](packages/jobs/src/utils/transaction-notifications.tsx)

</details>



## Purpose and Scope

This document describes the inbox system within the Dashboard application, which enables users to forward receipts, invoices, and other financial documents via email or direct upload for automatic processing and categorization. The inbox serves as the primary entry point for document-based transaction creation and matching.

The inbox system covers:
- Document preview and file handling via the `FilePreview` system.
- Inbox UI management including virtualized lists and real-time status updates.
- Document-to-transaction matching workflows and confidence scoring.
- Search and filtering capabilities for inbox items and attachments.

For details on the background job processing of documents, see [Document Processing Pipeline](#3.4). For the underlying document processing utilities, see [Documents Package](#4.2).

---

## System Architecture

The inbox system manages the lifecycle of documents from upload/forwarding to transaction matching. The UI utilizes high-performance patterns like virtualization and real-time subscriptions to handle large volumes of financial data.

### Inbox UI and Processing Flow

```mermaid
graph TB
    subgraph "Code Entity Space: UI & Logic"
        InboxView["InboxView\n(inbox-view.tsx)"]
        InboxItem["InboxItem\n(inbox-item.tsx)"]
        InboxDetails["InboxDetails\n(inbox-details.tsx)"]
        SuggestedMatch["SuggestedMatch\n(suggested-match.tsx)"]
        useRealtime["useRealtime\n(hook)"]
    end

    subgraph "Code Entity Space: Backend & DB"
        TRPC_Inbox["trpc.inbox.get\n(Router)"]
        InboxTable["inbox table\n(PostgreSQL)"]
        MatchQueries["inbox-matching.ts\n(Queries)"]
        Storage["Supabase Storage\n(vault bucket)"]
    end

    InboxView -->|"useSuspenseInfiniteQuery"| TRPC_Inbox
    TRPC_Inbox -->|"SELECT"| InboxTable
    InboxView -->|"Virtualizes"| InboxItem
    InboxItem -->|"Selects"| InboxDetails
    
    useRealtime -->|"Subscribe: team_id"| InboxTable
    useRealtime -->|"onEvent: INSERT/UPDATE"| InboxView
    
    InboxDetails --> SuggestedMatch
    SuggestedMatch -->|"confirmMatch.mutate"| MatchQueries
    MatchQueries -->|"UPDATE status='done'"| InboxTable
    
    InboxItem -->|"FilePreview"| Storage
```

**Sources:** [apps/dashboard/src/components/inbox/inbox-view.tsx:28-186](), [apps/dashboard/src/components/inbox/suggested-match.tsx:15-81](), [packages/db/src/queries/inbox-matching.ts:41-134]()

---

## Inbox View and State Management

The `InboxView` component is the central hub for the inbox interface. It utilizes `@tanstack/react-virtual` for efficient rendering and `nuqs` for URL-based state management.

### Data Fetching and Real-time Synchronization
- **Infinite Loading**: Uses `useSuspenseInfiniteQuery` with a cursor-based pagination strategy [apps/dashboard/src/components/inbox/inbox-view.tsx:63-76]().
- **Real-time Subscriptions**: Listens for `INSERT` and `UPDATE` events on the `inbox` table filtered by `team_id`. When a document finishes processing (status changes from `processing` to `done` or `suggested_match`), it triggers a debounced refetch [apps/dashboard/src/components/inbox/inbox-view.tsx:115-186]().
- **Sound Feedback**: Triggers a "match sound" via `useMatchSound` specifically when an item transitions to `suggested_match` status [apps/dashboard/src/components/inbox/inbox-view.tsx:166-172]().
- **Connection Timeout**: If a user just connected an account, the UI waits up to 60 seconds (`SYNC_TIMEOUT`) for items to appear before showing an empty state [apps/dashboard/src/components/inbox/inbox-view.tsx:95-109]().

### URL Parameters and Filtering
The inbox state is mirrored in the URL via `useInboxParams` and `useInboxFilterParams`:
- `inboxSort`: Supports `date`, `alphabetical`, and `document_date` [apps/dashboard/src/hooks/use-inbox-params.ts:14-18]().
- `inboxType`: Distinguishes between `list` and `details` views [apps/dashboard/src/hooks/use-inbox-params.ts:12-12]().
- `connected`: A boolean flag used to trigger the post-connection sync UI [apps/dashboard/src/hooks/use-inbox-params.ts:19-19]().

**Sources:** [apps/dashboard/src/components/inbox/inbox-view.tsx:1-186](), [apps/dashboard/src/hooks/use-inbox-params.ts:10-31]()

---

## Document-Transaction Matching Workflow

Midday employs an automated matching system that calculates confidence scores between inbox documents and bank transactions.

### Matching Logic and Confidence Scoring
The matching process is orchestrated by `calculateInboxSuggestions` in the database layer:
1. **Status Transition**: The inbox item status is set to `analyzing` during processing [packages/db/src/queries/inbox-matching.ts:161-165]().
2. **Scoring**: `findMatches` calculates scores based on multiple criteria (amount, date, name, currency) [packages/db/src/queries/inbox-matching.ts:168-172]().
3. **Classification**:
   - **Auto-Match**: If `matchType` is `auto_matched`, the system immediately links the transaction and sets status to `confirmed` [packages/db/src/queries/inbox-matching.ts:56-88]().
   - **Suggested Match**: Creates a `transactionMatchSuggestions` record with a `confidenceScore` and sets inbox status to `suggested_match` [packages/db/src/queries/inbox-matching.ts:90-132]().

### Notification and Review
Matching results trigger notifications via BullMQ workers or Trigger.dev tasks:
- **Auto-Matched**: Triggers `inbox_auto_matched` notification [apps/worker/src/utils/inbox-matching-notifications.ts:93-98]().
- **Review Required**: If confidence is lower, triggers `inbox_needs_review` with a `matchType` of `high_confidence` or `suggested` [apps/worker/src/utils/inbox-matching-notifications.ts:111-121]().

### User Interaction (SuggestedMatch Component)
When a suggestion is present, the `SuggestedMatch` component renders a confirmation UI:
- **Confidence Display**: Shows the calculated confidence percentage (e.g., "95% confidence") [apps/dashboard/src/components/inbox/suggested-match.tsx:165-168]().
- **Confirmation**: Calls `confirmMatch` mutation which updates the `inbox` record and invalidates relevant transaction queries [apps/dashboard/src/components/inbox/suggested-match.tsx:55-81]().
- **Learning**: Displays a toast notification indicating the AI learns from the user's choices to improve future matches [apps/dashboard/src/components/inbox/suggested-match.tsx:108-118]().

**Sources:** [packages/db/src/queries/inbox-matching.ts:41-172](), [apps/dashboard/src/components/inbox/suggested-match.tsx:15-208](), [apps/worker/src/utils/inbox-matching-notifications.ts:14-143]()

---

## File Preview and Attachment Selection

The system provides robust document visualization and selection tools for linking files to transactions.

### FilePreview Component
The `FilePreview` component handles different MIME types with specific rendering strategies:
- **PDFs**: Uses `PdfThumbnail` (dynamically imported with `ssr: false`) to render previews client-side [apps/dashboard/src/components/file-preview.tsx:12-15, 63-76]().
- **Images**: Uses the Next.js `Image` component with authenticated proxy URLs from `useFileUrl` [apps/dashboard/src/components/file-preview.tsx:83-125]().
- **Proxy URLs**: Requests authenticated URLs for storage objects in the `vault/` path [apps/dashboard/src/components/file-preview.tsx:48-60]().

### SelectAttachment Component
Used in transaction details to manually link documents:
- **Search and Suggestion**: Fetches attachments via `trpc.search.attachments` based on search queries or the current `transactionId` [apps/dashboard/src/components/select-attachment.tsx:41-49]().
- **Best Match Identification**: Highlights the top result as "Best Match" if it aligns with the transaction criteria [apps/dashboard/src/components/select-attachment.tsx:106-108, 153-157]().
- **Visual Context**: Each option includes a small `FilePreview` thumbnail and secondary text containing the date and customer/merchant name [apps/dashboard/src/components/select-attachment.tsx:114-150]().

**Sources:** [apps/dashboard/src/components/file-preview.tsx:34-126](), [apps/dashboard/src/components/select-attachment.tsx:29-197]()

---

## Notification Integration

Document processing events are integrated into the global notification system via the `useNotifications` hook.

- **Real-time Activities**: Subscribes to the `activities` table. When new document-related activities are inserted (priority <= 3), it invalidates the notification list query [apps/dashboard/src/hooks/use-notifications.ts:66-81]().
- **Optimistic Updates**: When a user marks a notification as read or archived, the UI performs an optimistic update to move the item between "Inbox" and "Archived" queries before the server confirms [apps/dashboard/src/hooks/use-notifications.ts:84-171]().
- **Cross-Currency Context**: Notifications for matches include metadata about whether the match was cross-currency, which is displayed in the notification payload [apps/worker/src/utils/inbox-matching-notifications.ts:57-78]().

**Sources:** [apps/dashboard/src/hooks/use-notifications.ts:38-188](), [apps/worker/src/utils/inbox-matching-notifications.ts:57-134]()

---

