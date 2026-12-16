<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 18 Admin Panel and Analytics · fetched 2026-11-19 -->

# Admin Panel and Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/routers/users.py](backend/open_webui/routers/users.py)
- [src/lib/apis/groups/index.ts](src/lib/apis/groups/index.ts)
- [src/lib/apis/users/index.ts](src/lib/apis/users/index.ts)
- [src/lib/components/admin/Users/Groups.svelte](src/lib/components/admin/Users/Groups.svelte)
- [src/lib/components/admin/Users/Groups/EditGroupModal.svelte](src/lib/components/admin/Users/Groups/EditGroupModal.svelte)
- [src/lib/components/admin/Users/Groups/GroupItem.svelte](src/lib/components/admin/Users/Groups/GroupItem.svelte)
- [src/lib/components/admin/Users/Groups/InheritedMembers.svelte](src/lib/components/admin/Users/Groups/InheritedMembers.svelte)
- [src/lib/components/admin/Users/Groups/Permissions.svelte](src/lib/components/admin/Users/Groups/Permissions.svelte)
- [src/lib/components/admin/Users/Groups/Users.svelte](src/lib/components/admin/Users/Groups/Users.svelte)
- [src/lib/components/admin/Users/UserList.svelte](src/lib/components/admin/Users/UserList.svelte)
- [src/lib/components/admin/Users/UserList/AddUserModal.svelte](src/lib/components/admin/Users/UserList/AddUserModal.svelte)
- [src/lib/components/admin/Users/UserList/EditUserModal.svelte](src/lib/components/admin/Users/UserList/EditUserModal.svelte)
- [src/lib/components/admin/Users/UserList/UserChatsModal.svelte](src/lib/components/admin/Users/UserList/UserChatsModal.svelte)
- [src/lib/components/common/RichTextInput/AutoCompletion.js](src/lib/components/common/RichTextInput/AutoCompletion.js)
- [src/lib/constants/permissions.ts](src/lib/constants/permissions.ts)

</details>



## Purpose and scope

This page maps the administrative areas covered by this section and links to their detail pages. The admin route redirects to `/admin/users`, while the admin layout checks for the `admin` role before displaying its contents [src/routes/(app)/admin/+page.svelte:5-7](), [src/routes/(app)/admin/+layout.svelte:15-25]().

The child pages cover user and group administration, evaluations, usage analytics, SCIM provisioning, and database maintenance. This page stays at the navigation and scope level; see the linked pages for details.

**Sources:** [src/routes/(app)/admin/+page.svelte:5-7](), [src/routes/(app)/admin/+layout.svelte:15-25]()

---

## Administrative interface overview

The admin layout provides navigation links for Users, Evaluations, and Settings. It conditionally shows Functions when `config.features.enable_functions` is enabled, and opens the `admin:general` settings view when Settings is selected [src/routes/(app)/admin/+layout.svelte:71-107](). The default admin route redirects to `/admin/users` [src/routes/(app)/admin/+page.svelte:5-7]().

The child pages extend this overview to administrative topics beyond the navigation links visible in the supplied layout, including usage analytics, SCIM provisioning, and database maintenance.

**Sources:** [src/routes/(app)/admin/+layout.svelte:71-107](), [src/routes/(app)/admin/+page.svelte:5-7]()

### Admin navigation and route flow

```mermaid
flowchart TD
    AdminRoute[""/admin""]
    AdminPage[""src/routes/(app)/admin/+page.svelte""]
    AdminLayout[""src/routes/(app)/admin/+layout.svelte""]
    RoleCheck[""$user?.role === 'admin'""]
    UsersRoute[""/admin/users""]
    EvaluationsRoute[""/admin/evaluations""]
    FunctionsRoute[""src/routes/(app)/admin/functions""]
    SettingsAction[""showSettings.set('admin:general')""]

    AdminRoute --> AdminPage
    AdminPage -->|"goto('/admin/users')"| UsersRoute
    AdminLayout --> RoleCheck
    RoleCheck -->|"admin"| UsersRoute
    AdminLayout --> EvaluationsRoute
    AdminLayout -->|"enable_functions"| FunctionsRoute
    AdminLayout --> SettingsAction
```

**Sources:** [src/routes/(app)/admin/+page.svelte:5-7](), [src/routes/(app)/admin/+layout.svelte:15-25](), [src/routes/(app)/admin/+layout.svelte:71-107]()

### Access and feature gating

The admin layout redirects users whose role is not `admin` to `/`. It also redirects away from `/admin/functions` when functions are disabled [src/routes/(app)/admin/+layout.svelte:15-25](). This frontend route behavior is distinct from the feature-specific navigation visibility: the Functions link is rendered only when `config.features.enable_functions` is enabled [src/routes/(app)/admin/+layout.svelte:87-95]().

**Sources:** [src/routes/(app)/admin/+layout.svelte:15-25](), [src/routes/(app)/admin/+layout.svelte:87-95]()

### Navigation entities

This diagram connects the admin areas described by the child pages to the route and component identifiers present in the supplied code. Only Users, Evaluations, and Functions are shown as links in the admin layout; the other child topics are linked below for their dedicated documentation.

```mermaid
flowchart LR
    AdminPanel[""Admin Panel""]
    Users[""User Management""]
    Evaluations[""Evaluations and Leaderboard""]
    Functions[""Functions""]
    Settings[""Admin Settings""]
    Analytics[""Usage Analytics Dashboard""]
    Scim[""SCIM Provisioning""]
    Maintenance[""Database and Maintenance Tools""]

    AdminPanel -->|"src/routes/(app)/admin/+page.svelte"| UsersRoute[""/admin/users""]
    AdminPanel -->|"src/routes/(app)/admin/+layout.svelte"| EvaluationsRoute[""/admin/evaluations""]
    AdminPanel -->|"enable_functions"| FunctionsRoute[""src/routes/(app)/admin/functions""]
    AdminPanel -->|"showSettings.set('admin:general')"| Settings
    AdminPanel -.-> Analytics
    AdminPanel -.-> Scim
    AdminPanel -.-> Maintenance
```

**Sources:** [src/routes/(app)/admin/+page.svelte:5-7](), [src/routes/(app)/admin/+layout.svelte:71-107]()

---

## User Management

The admin layout includes a Users link to `/admin`, and the default `/admin` page redirects to `/admin/users` [src/routes/(app)/admin/+layout.svelte:71-77](), [src/routes/(app)/admin/+page.svelte:5-7](). User listings are driven by components like `UserList.svelte` interacting with backend user management endpoints in `backend/open_webui/routers/users.py`, supporting search queries, role adjustments, and group memberships. For details on admin user listing, editing, groups, and permissions, see [User Management](#18.1).

**Sources:** [backend/open_webui/routers/users.py:81-125](), [src/lib/components/admin/Users/UserList.svelte:1-134](), [src/routes/(app)/admin/+page.svelte:5-7](), [src/routes/(app)/admin/+layout.svelte:71-77]()

---

## Evaluations and Leaderboard

The admin layout includes an Evaluations link to `/admin/evaluations` [src/routes/(app)/admin/+layout.svelte:79-85](). The evaluation subsystem manages model performance tracking, Elo rating calculations, and feedback collection. For details on the Elo leaderboard, feedback collection, and arena models, see [Evaluations and Leaderboard](#18.2).

**Sources:** [src/routes/(app)/admin/+layout.svelte:79-85]()

---

## Usage Analytics Dashboard

Usage analytics is a child topic in this documentation section; the supplied admin layout does not show a corresponding analytics navigation link. For details on model usage statistics, user activity, and token consumption, see [Usage Analytics Dashboard](#18.3).

**Sources:** [src/routes/(app)/admin/+layout.svelte:71-107]()

---

## SCIM Provisioning

SCIM provisioning is a child topic in this documentation section; the supplied admin layout does not show a corresponding SCIM navigation link. For details on SCIM 2.0 user and group provisioning, see [SCIM Provisioning](#18.4).

**Sources:** [src/routes/(app)/admin/+layout.svelte:71-107]()

---

## Database and Maintenance Tools

The admin layout provides a Settings link that opens the `admin:general` settings view [src/routes/(app)/admin/+layout.svelte:97-106](). Database settings, export/import, and Alembic migrations are covered in [Database and Maintenance Tools](#18.5).

**Sources:** [src/routes/(app)/admin/+layout.svelte:97-106]()

---

## Parent and child page links

- [User Management](#18.1) — Admin user listing, editing, groups, and permissions.
- [Evaluations and Leaderboard](#18.2) — Elo leaderboard, feedback collection, and arena models.
- [Usage Analytics Dashboard](#18.3) — Model usage stats, user activity, and token consumption.
- [SCIM Provisioning](#18.4) — SCIM 2.0 user and group provisioning.
- [Database and Maintenance Tools](#18.5) — Admin DB settings, export/import, and Alembic migrations.

**Sources:** [src/routes/(app)/admin/+page.svelte:5-7](), [src/routes/(app)/admin/+layout.svelte:71-107]()

---

