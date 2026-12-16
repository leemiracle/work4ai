<!-- source: DeepWiki mcp.deepwiki.com · repo opendevicedb/opendevicedb · page 6 Website (site/) · fetched 2026-11-16 -->

# Website (site/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/astro.config.mjs](site/astro.config.mjs)
- [site/public/0c9df34c795273eef8636c450d9a3500.txt](site/public/0c9df34c795273eef8636c450d9a3500.txt)
- [site/src/integrations/sitemap.ts](site/src/integrations/sitemap.ts)
- [site/src/pages/contribute.astro](site/src/pages/contribute.astro)
- [site/src/pages/devices/[vendor]/[model].astro](site/src/pages/devices/[vendor]/[model].astro)
- [site/src/pages/devices/index.astro](site/src/pages/devices/index.astro)

</details>



The `site/` directory contains the Astro-based static site generator and web application for OpenDeviceDB. Its primary role is compiling repository data (`data/`) and workspace packages (`@opendevicedb/core`, `@opendevicedb/components`) into a high-performance static website and API bundle (`/api/index.json`). The build system resolves the repository root via environment variables, transpiles workspace TypeScript dependencies, and generates sitemaps and static search indices [site/astro.config.mjs:1-29]().

```mermaid
graph TD
    RootEnv["Process.env.ODB_REPO"] -->|Configures Root| AstroConfig["site/astro.config.mjs"]
    AstroConfig -->|Integrates Device JSON| DeviceJsonInteg["site/src/integrations/device-json.ts"]
    AstroConfig -->|Integrates Components| CompInteg["site/src/integrations/components.ts"]
    AstroConfig -->|Generates Sitemap| SitemapInteg["site/src/integrations/sitemap.ts"]
    AstroConfig -->|Bundles Core Package| CorePkg["@opendevicedb/core"]
    AstroConfig -->|Bundles Components Package| CompPkg["@opendevicedb/components"]
```
Sources: [site/astro.config.mjs:1-29]()

## Pages, Routing and Device Views

The site routing layer utilizes Astro file-based routing to serve directory views, individual device specifications, contribution guides, wanted queues, news updates, RSS feeds, and static API endpoints [site/src/pages/devices/[vendor]/[model].astro:1-215](), [site/src/pages/devices/index.astro:1-93](). Dynamic routes like `site/src/pages/devices/[vendor]/[model].astro` use `getStaticPaths()` to enumerate all records loaded from the core database layer, rendering status badges, install routes, verification metadata, and live claims [site/src/pages/devices/[vendor]/[model].astro:14-22](). 

For full details on page structures, API endpoints, and routing logic, see [Pages, Routing and Device Views](#6.1).

```mermaid
graph TD
    Browser["User Browser"] -->|Requests Device Path| DevicePage["site/src/pages/devices/[vendor]/[model].astro"]
    Browser -->|Requests Directory Path| DirectoryPage["site/src/pages/devices/index.astro"]
    Browser -->|Requests Contribute Guide| ContributePage["site/src/pages/contribute.astro"]
    DevicePage -->|Fetches Data & Status| DataLib["site/lib/data.ts"]
    DirectoryPage -->|Executes Client Search| SearchScript["site/scripts/directory.ts"]
    SitemapHook["site/src/integrations/sitemap.ts"] -->|Builds xml| Output["Static Dist Output"]
```
Sources: [site/src/pages/devices/[vendor]/[model].astro:1-215](), [site/src/pages/devices/index.astro:1-93](), [site/src/pages/contribute.astro:1-58](), [site/src/integrations/sitemap.ts:1-43]()

## Front-end Assets, Styling and Client Scripts

Client-side behavior, styling, design assets, and interactive components are managed across `site/src/` and `site/public/`. The directory search interface relies on dedicated client scripts (`site/scripts/directory.ts`) to handle real-time faceted filtering across vendors, categories, and identifiers without server roundtrips [site/src/pages/devices/index.astro:90-92](). Design elements, typography, and layout components (such as `<GetStarted />` and `<DeviceApplications />`) ensure a consistent experience across devices.

For implementation details on CSS styles, directory search scripts, UI components, and verification files, see [Front-end Assets, Styling and Client Scripts](#6.2).

Sources: [site/src/pages/devices/index.astro:90-92](), [site/src/pages/devices/[vendor]/[model].astro:1-81]()

---

