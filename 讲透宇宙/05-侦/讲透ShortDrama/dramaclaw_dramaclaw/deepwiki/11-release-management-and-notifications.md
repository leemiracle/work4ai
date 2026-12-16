<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 11 Release Management and Notifications · fetched 2026-11-12 -->

# Release Management and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/reference/environment-variables.md
- docs/releasing.md
- docs/zh/reference/environment-variables.md
- frontend/src/__tests__/components/notifications/notification-drawer.test.tsx
- frontend/src/__tests__/features/version-update/VersionUpdateDialog.test.tsx
- frontend/src/__tests__/lib/queries/release-notifications.test.tsx
- frontend/src/__tests__/lib/release-notification-state.test.ts
- frontend/src/components/notifications/notification-drawer.tsx
- frontend/src/features/version-update/VersionUpdateDialog.tsx
- pyproject.toml
- src/novelvideo/api/routes/release_notifications.py
- src/novelvideo/ports/local/release_feed.py
- src/novelvideo/ports/release_feed.py
- src/novelvideo/release-notes.md
- src/novelvideo/release_notes.py
- tests/test_release_feed.py
- uv.lock

</details>



The DramaClaw release pipeline ensures that versioning is synchronized across the system and that users are notified of updates through a bilingual notification system. It utilizes a Single Source of Truth (SSOT) for versioning and a structured release notes format to drive both in-app "What's New" dialogs and update alerts.

## Versioning and Single Source of Truth

DramaClaw uses `pyproject.toml` as the authoritative source for the system version [pyproject.toml:7-7](). To maintain consistency, the version is not manually duplicated in `__init__.py` files [tests/test_release_feed.py:119-119](). 

The release process requires the version in `pyproject.toml` to match the version marker in the `src/novelvideo/release-notes.md` front-matter [docs/releasing.md:9-10](). Automated tests enforce this alignment to prevent mismatched releases [tests/test_release_feed.py:64-75]().

## Release Notes Format

Release notes are stored in `src/novelvideo/release-notes.md`. This file uses a specific structure that includes YAML front-matter and Markdown sections for bilingual highlights.

### Front-matter Fields
| Field | Description |
|---|---|
| `version` | Must match the current project version [docs/releasing.md:36-36](). |
| `attention` | Priority level: `low`, `medium`, or `high`. Only `medium` and `high` trigger the notification "red dot" for existing users [docs/releasing.md:98-98](). |

### Bilingual Highlights
The parser specifically looks for `## User-facing Highlights (zh)` and `## User-facing Highlights (en)` sections [docs/releasing.md:102-102](). Each section must contain at least one bullet point using the format `- **Title**: Description` [docs/releasing.md:103-103]().

**Data Flow: Release Note Parsing**

```mermaid
graph TD
    A["release-notes.md"] --> B["release_notes.py:parse()"]
    B --> C{"Locale Selection"}
    C -- "zh" --> D["Chinese Highlights"]
    C -- "en" --> E["English Highlights"]
    D --> F["ReleaseItem Objects"]
    E --> F
    F --> G["ReleaseFeed Port"]
```
Sources: [src/novelvideo/release_notes.py](), [docs/releasing.md:100-107]()

## ReleaseFeed Port and Adapters

The system uses a Port/Adapter pattern to aggregate release information from local files and remote GitHub metadata.

### Implementation Details
- **Port**: `ReleaseFeed` defines the interface for fetching current and latest release data [src/novelvideo/ports/release_feed.py]().
- **Adapter**: `LocalReleaseFeed` implements the logic. It reads the packaged `release-notes.md` for current version details and optionally fetches the GitHub `releases/latest` API to check for updates [src/novelvideo/ports/local/release_feed.py]().
- **Caching**: GitHub API failures are cached (negative caching) to prevent repeated timeouts in offline environments [tests/test_release_feed.py:163-164]().

**System Logic: Release Information Retrieval**

```mermaid
sequenceDiagram
    participant API as "api/routes/release_notifications.py"
    participant Port as "LocalReleaseFeed"
    participant File as "release-notes.md"
    participant GH as "GitHub API"

    API->>Port: current(locale)
    Port->>File: Read local highlights
    alt RELEASE_NOTIFICATIONS_ENABLED is true
        Port->>GH: GET /releases/latest
        GH-->>Port: Latest tag & URL
    else Disabled
        Port-->>Port: Skip update check
    end
    Port-->>API: Combined ReleaseFeed object
```
Sources: [src/novelvideo/ports/local/release_feed.py](), [src/novelvideo/api/routes/release_notifications.py](), [docs/releasing.md:117-118]()

## Release Notification API

The backend exposes a single endpoint for the frontend to consume release data:
`GET /api/v1/release-notifications` [src/novelvideo/api/routes/release_notifications.py]().

This endpoint returns:
- `source`: Indication of where the data came from (e.g., `local_file+github`) [tests/test_release_feed.py:202-210]().
- `current_items`: Parsed highlights for the running version [tests/test_release_feed.py:157-157]().
- `update_available`: Boolean indicating if a newer version exists on GitHub [tests/test_release_feed.py:214-214]().
- `attention`: The priority level from the latest release [docs/releasing.md:98-98]().

## UI Components and State

The frontend manages release visibility using two primary mechanisms: the `VersionUpdateDialog` and the `NotificationDrawer`.

### VersionUpdateDialog
This dialog automatically appears once per version after a user upgrades [docs/releasing.md:111-111](). It displays the "What's New" highlights from the local release notes.
- **Persistence**: The "seen" status is stored in `localStorage` using the key `dramaclaw:release-seen:vX.Y.Z` [frontend/src/__tests__/features/version-update/VersionUpdateDialog.test.tsx:102-102]().

### NotificationDrawer
The "bell" icon in the header opens the `NotificationDrawer` [frontend/src/components/notifications/notification-drawer.tsx:109-114]().
- **Upgrade Nudge**: If `update_available` is true and `attention` is medium/high, a red dot appears [docs/releasing.md:110-110]().
- **Version Skipping**: Users can choose to skip a specific version, which stores the preference in `localStorage` to suppress further alerts for that specific tag [frontend/src/__tests__/components/notifications/notification-drawer.test.tsx:92-92]().

### Local State Keys
| Key | Purpose |
|---|---|
| `dramaclaw:release-seen:[tag]` | Tracks if the "What's New" dialog was shown for this version [frontend/src/__tests__/lib/release-notification-state.test.ts:45-45](). |
| `dramaclaw:release-upgrade:[tag]` | Tracks if the user has seen or skipped an upgrade notification [frontend/src/__tests__/lib/release-notification-state.test.ts:46-46](). |
| `RELEASE_NOTIFICATIONS_MUTED` | Global mute for all release-related UI popups [frontend/src/__tests__/lib/release-notification-state.test.ts:87-89](). |

Sources: [frontend/src/components/notifications/notification-drawer.tsx](), [frontend/src/features/version-update/VersionUpdateDialog.tsx](), [frontend/src/__tests__/lib/release-notification-state.test.ts]()

---

