<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · extra page macOS Notifications · fetched 2026-11-13 -->

# macOS Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/commands/dismiss_all_notifications.rs](crates/core/src/commands/dismiss_all_notifications.rs)
- [crates/macos/src/notifications/actions.rs](crates/macos/src/notifications/actions.rs)
- [crates/macos/src/notifications/list.rs](crates/macos/src/notifications/list.rs)
- [crates/macos/src/notifications/mod.rs](crates/macos/src/notifications/mod.rs)
- [crates/macos/src/notifications/nc_session.rs](crates/macos/src/notifications/nc_session.rs)

</details>



## Purpose and Scope

Section 4.1.2 covers the macOS-specific subsystem for interacting with the macOS Notification Center (`agent-desktop-core` / `agent-macos`). This page details how the adapter manages Notification Center window sessions (`NcSession`), traverses and lists active notifications via accessibility trees (`list_notifications` and `list_entries`), and executes actions such as dismissal or button activation (`dismiss_notification`, `dismiss_all`, and `notification_action`).

---

## 1. Notification Center Session Management (`NcSession`)

The macOS Notification Center is not always frontmost or actively running a visible window panel. To read or mutate notifications, the adapter establishes a temporary or managed session using `NcSession`.

### `NcSession` Struct and Lifecycle

`NcSession` coordinates opening Notification Center, tracking its process ID (`pid`), preserving the user's previously active application (`previous_app`), and ensuring that the Notification Center panel is properly closed or restored when operations complete or fail.

```rust
pub(crate) struct NcSession {
    pid: i32,
    close_pending: bool,
    previous_app: Option<ProcessIdentity>,
    cleanup_on_drop: bool,
}
```
*Defined at `[crates/macos/src/notifications/nc_session.rs:27-32]()`.*

When an operation begins, `NcSession::open` checks if Notification Center is already open and running. If closed, it inspects the `InteractionPolicy`. If the policy is headless (`!policy.is_headed()`), it rejects the operation; otherwise, it records the frontmost application, asserts automation permissions, and launches/focuses the Notification Center [crates/macos/src/notifications/nc_session.rs:47-77]().

```mermaid
graph TD
    A["NcSession::open"] --> B{"Is NC Open & Running?"}
    B -- Yes --> C["Return Active NcSession"]
    B -- No --> D{"Policy is Headed?"}
    D -- No --> E["Err: closed_center_policy_error"]
    D -- Yes --> F["Capture frontmost_app"]
    F --> G["require_automation_permission"]
    G --> H["open_nc & wait_for_nc_ready"]
    H --> I["Return Managed NcSession"]

    style A fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Diagram: `NcSession` Activation Flow mapping Natural Language concepts to `NcSession::open`.*

Sources: `[crates/macos/src/notifications/nc_session.rs:27-77]()`

### Session Cleanup and Drop Safety

Session teardown is wrapped by `close_session`, which combines the primary operation result with cleanup routines [crates/macos/src/notifications/nc_session.rs:5-10](). If an operation fails or panics, `Drop` implementation calls `cleanup_with` to close the Notification Center interface and restore the user's previous frontmost application [crates/macos/src/notifications/nc_session.rs:113-176]().

Sources: `[crates/macos/src/notifications/nc_session.rs:5-176]()`

---

## 2. Notification Listing and Filtering

Discovering active notifications relies on querying the accessibility tree of the Notification Center process (`pid`) obtained from the active session.

### Entry Listing (`list_entries`)

The `list_notifications` function delegates to `list_from_nc`, which retrieves notification items via `list_entries` [crates/macos/src/notifications/list.rs:7-25](). 

```rust
pub(super) fn list_entries(
    filter: &NotificationFilter,
    pid: i32,
    deadline: Deadline,
) -> Result<Vec<NotificationEntry>, AdapterError> {
    let app = element_for_pid(pid);
    let windows = crate::notifications::read::children_for_attribute(&app, "AXWindows", deadline)?;
    if windows.is_empty() {
        return Ok(vec![]);
    }
    let mut scan = super::scan::NotificationScan::new(filter, deadline);
    for window in &windows {
        let top_children = crate::notifications::read::children(window, deadline)?;
        scan.collect(&top_children, 0)?;
        if scan.is_full() {
            break;
        }
    }
    Ok(scan.finish())
}
```
*Defined at `[crates/macos/src/notifications/list.rs:34-56]()`.*

### Text and App Filtering

Once raw accessibility elements are scanned, `matches_filters` evaluates whether an individual notification matches the user-supplied `app_filter` or text search query [crates/macos/src/notifications/list.rs:58-81]().

```mermaid
graph TD
    A["list_notifications"] --> B["NcSession::open"]
    B --> C["list_from_nc"]
    C --> D["list_entries"]
    D --> E["element_for_pid"]
    E --> F["Read AXWindows Attribute"]
    F --> G["NotificationScan::new"]
    G --> H["Scan Children Elements"]
    H --> I["matches_filters"]
    I --> J["Return Vec<NotificationInfo>"]

    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```
*Diagram: Notification Discovery Pipeline mapping query commands to `list_entries` and `NotificationScan`.*

Sources: `[crates/macos/src/notifications/list.rs:7-81]()`

---

## 3. Notification Actions and Dismissal

Users and AI agents can dismiss single notifications, dismiss all matching notifications, or invoke specific actions attached to a notification card.

### Dismissal Strategies (`dismiss_entry`)

When `dismiss_notification` or `dismiss_all` executes, `dismiss_impl` or `dismiss_all_impl` finds the target entry and invokes `dismiss_entry` [crates/macos/src/notifications/actions.rs:12-106](). 

`dismiss_entry` employs a tiered fallback strategy to ensure reliability across different macOS versions and notification types:
1. **Direct AX Actions**: Attempts `AXDismiss` and `AXRemoveFromParent` directly on the notification element [crates/macos/src/notifications/actions.rs:117-123]().
2. **Child Button Search**: Inspects notification child elements for an `AXButton` role whose title or description matches `"close"`, `"clear"`, or `"dismiss"`, executing `AXPress` [crates/macos/src/notifications/actions.rs:125-134, 165-199]().
3. **Hover-assisted Reveal**: If pointer movement is permitted by `InteractionPolicy` (`allow_cursor_move`), it hovers the cursor over the notification element to reveal hidden close controls, re-scans children, and presses the dismiss button [crates/macos/src/notifications/actions.rs:135-162]().

```rust
fn dismiss_entry(
    entry: &super::list::NotificationEntry,
    policy: InteractionPolicy,
    filter: &NotificationFilter,
    matching_before: usize,
    pid: i32,
    deadline: Deadline,
) -> Result<(), AdapterError> {
    for action in ["AXDismiss", "AXRemoveFromParent"] {
        let outcome =
            crate::actions::ax_helpers::try_ax_action_or_err(&entry.element, action, deadline);
        if strategy_verified(outcome, entry, filter, matching_before, pid, deadline)? {
            return Ok(());
        }
    }
    // ... falls back to child button inspection and cursor hover ...
}
```
*Defined at `[crates/macos/src/notifications/actions.rs:109-162]()`.*

Sources: `[crates/macos/src/notifications/actions.rs:1-199]()`

---

