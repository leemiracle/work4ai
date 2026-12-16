<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 14 Projects, Timesheets and Website · fetched 2026-11-17 -->

# Projects, Timesheets and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.pgtest](.env.pgtest)
- [plugins/webkul/accounts/src/Models/MoveReversal.php](plugins/webkul/accounts/src/Models/MoveReversal.php)
- [plugins/webkul/analytics/src/Models/Record.php](plugins/webkul/analytics/src/Models/Record.php)
- [plugins/webkul/barcode/README.md](plugins/webkul/barcode/README.md)
- [plugins/webkul/barcode/src/Http/Middleware/Authenticate.php](plugins/webkul/barcode/src/Http/Middleware/Authenticate.php)
- [plugins/webkul/barcode/src/Http/Responses/LoginResponse.php](plugins/webkul/barcode/src/Http/Responses/LoginResponse.php)
- [plugins/webkul/blogs/database/migrations/2025_09_03_070414_alter_blogs_posts_table.php](plugins/webkul/blogs/database/migrations/2025_09_03_070414_alter_blogs_posts_table.php)
- [plugins/webkul/blogs/database/migrations/2026_08_13_000002_make_blogs_posts_translatable.php](plugins/webkul/blogs/database/migrations/2026_08_13_000002_make_blogs_posts_translatable.php)
- [plugins/webkul/blogs/database/migrations/2026_08_19_000001_make_blogs_categories_translatable.php](plugins/webkul/blogs/database/migrations/2026_08_19_000001_make_blogs_categories_translatable.php)
- [plugins/webkul/blogs/src/BlogServiceProvider.php](plugins/webkul/blogs/src/BlogServiceProvider.php)
- [plugins/webkul/blogs/src/Models/Category.php](plugins/webkul/blogs/src/Models/Category.php)
- [plugins/webkul/blogs/src/Models/Post.php](plugins/webkul/blogs/src/Models/Post.php)
- [plugins/webkul/blogs/src/Models/Tag.php](plugins/webkul/blogs/src/Models/Tag.php)
- [plugins/webkul/projects/src/Models/Milestone.php](plugins/webkul/projects/src/Models/Milestone.php)
- [plugins/webkul/projects/src/Models/Project.php](plugins/webkul/projects/src/Models/Project.php)
- [plugins/webkul/projects/src/Models/ProjectStage.php](plugins/webkul/projects/src/Models/ProjectStage.php)
- [plugins/webkul/projects/src/Models/Tag.php](plugins/webkul/projects/src/Models/Tag.php)
- [plugins/webkul/projects/src/Models/Task.php](plugins/webkul/projects/src/Models/Task.php)
- [plugins/webkul/projects/src/Models/TaskStage.php](plugins/webkul/projects/src/Models/TaskStage.php)
- [plugins/webkul/support/src/Filament/Concerns/TranslatableManageRecords.php](plugins/webkul/support/src/Filament/Concerns/TranslatableManageRecords.php)
- [plugins/webkul/support/src/Filament/TranslatableContentDriver.php](plugins/webkul/support/src/Filament/TranslatableContentDriver.php)
- [plugins/webkul/timesheets/src/TimesheetServiceProvider.php](plugins/webkul/timesheets/src/TimesheetServiceProvider.php)
- [plugins/webkul/website/database/migrations/2026_08_13_000001_make_website_pages_translatable.php](plugins/webkul/website/database/migrations/2026_08_13_000001_make_website_pages_translatable.php)
- [plugins/webkul/website/src/Http/Responses/LogoutResponse.php](plugins/webkul/website/src/Http/Responses/LogoutResponse.php)
- [plugins/webkul/website/src/Models/Page.php](plugins/webkul/website/src/Models/Page.php)
- [plugins/webkul/website/src/Models/Partner.php](plugins/webkul/website/src/Models/Partner.php)
- [plugins/webkul/website/src/WebsiteServiceProvider.php](plugins/webkul/website/src/WebsiteServiceProvider.php)

</details>



This page provides a high-level overview of the AureusERP supporting operational modules: project and task management, timesheets, website pages, blog publishing, and the customer portal interface. These modules integrate with core enterprise data (such as partners, employees, and users) to deliver collaborative project tracking and external web presence capabilities.

For full implementation details, see the child pages:
- [Projects and Tasks](#14.1) — Document ProjectResource and TaskResource, stages, milestones, tags, timesheets and project dashboard widgets
- [Website, Blogs and Customer Portal](#14.2) — Explain the customer Filament panel, portal access contributions, website pages and blog posts/categories (translatable), and website dashboard widgets

---

## 14.1 Projects, Tasks and Timesheets Overview

The project management module centers around the `Project` model [plugins/webkul/projects/src/Models/Project.php:26-198]() and `Task` model [plugins/webkul/projects/src/Models/Task.php:27-209](), enabling organizations to structure work into distinct stages [plugins/webkul/projects/src/Models/ProjectStage.php:19-78](), track allocated versus effective hours, and manage milestones. Projects can enforce permissions via ownership scopes and associate with specific company records through multi-tenancy traits (`BelongsToCompany`).

Timesheets tie directly into tasks and projects to capture work duration and labor hours. For deep technical documentation on resource schemas, task kanban boards, milestones, and timesheet logging, refer to [Projects and Tasks](#14.1).

Diagram: Project and Task Model Relationships

```mermaid
graph TD
    ProjectStage["ProjectStage (plugins/webkul/projects/src/Models/ProjectStage.php)"] -->|hasMany| Project["Project (plugins/webkul/projects/src/Models/Project.php)"]
    Project -->|hasMany| Task["Task (plugins/webkul/projects/src/Models/Task.php)"]
    Task -->|hasMany| Timesheet["Timesheet (plugins/webkul/projects/src/Models/Task.php)"]
    Task -->|belongsTo| Milestone["Milestone (plugins/webkul/projects/src/Models/Task.php)"]
```

Sources: [plugins/webkul/projects/src/Models/Project.php:1-198](), [plugins/webkul/projects/src/Models/Task.php:1-209](), [plugins/webkul/projects/src/Models/ProjectStage.php:1-78]()

---

## 14.2 Website, Blogs and Customer Portal Overview

The website and blog subsystems supply content management and customer-facing portal features. Managed through service providers like `WebsiteServiceProvider` [plugins/webkul/website/src/WebsiteServiceProvider.php:25-121]() and `BlogServiceProvider` [plugins/webkul/blogs/src/BlogServiceProvider.php:13-62](), the platform supports translatable database content for web pages (`Page`) [plugins/webkul/website/src/Models/Page.php:15-70]() and blog posts (`Post`) [plugins/webkul/blogs/src/Models/Post.php:18-135]() grouped by categories (`Category`) [plugins/webkul/blogs/src/Models/Category.php:17-74]().

Additionally, the customer panel provides authenticated portal access for external partners to view orders, invoices, and project statuses. For complete details on portal routing, translation handling via Spatie translatable traits, and content schemas, refer to [Website, Blogs and Customer Portal](#14.2).

Diagram: Website and Blog Architecture Entities

```mermaid
graph TD
    WebsiteServiceProvider["WebsiteServiceProvider (plugins/webkul/website/src/WebsiteServiceProvider.php)"] -->|registers| Page["Page (plugins/webkul/website/src/Models/Page.php)"]
    BlogServiceProvider["BlogServiceProvider (plugins/webkul/blogs/src/BlogServiceProvider.php)"] -->|registers| Post["Post (plugins/webkul/blogs/src/Models/Post.php)"]
    Category["Category (plugins/webkul/blogs/src/Models/Category.php)"] -->|hasMany| Post
```

Sources: [plugins/webkul/website/src/WebsiteServiceProvider.php:1-121](), [plugins/webkul/blogs/src/BlogServiceProvider.php:1-62](), [plugins/webkul/website/src/Models/Page.php:1-70](), [plugins/webkul/blogs/src/Models/Post.php:1-135](), [plugins/webkul/blogs/src/Models/Category.php:1-74]()

---

