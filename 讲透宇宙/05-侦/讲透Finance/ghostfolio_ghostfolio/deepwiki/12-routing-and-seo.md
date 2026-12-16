<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 12 Routing and SEO · fetched 2026-11-12 -->

# Routing and SEO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/endpoints/sitemap/sitemap.controller.ts](apps/api/src/app/endpoints/sitemap/sitemap.controller.ts)
- [apps/api/src/app/endpoints/sitemap/sitemap.module.ts](apps/api/src/app/endpoints/sitemap/sitemap.module.ts)
- [apps/api/src/app/endpoints/sitemap/sitemap.service.ts](apps/api/src/app/endpoints/sitemap/sitemap.service.ts)
- [apps/api/src/assets/sitemap.xml](apps/api/src/assets/sitemap.xml)
- [apps/api/src/middlewares/html-template.middleware.ts](apps/api/src/middlewares/html-template.middleware.ts)
- [apps/client/src/app/app.component.html](apps/client/src/app/app.component.html)
- [apps/client/src/app/app.component.ts](apps/client/src/app/app.component.ts)
- [apps/client/src/app/components/header/header.component.html](apps/client/src/app/components/header/header.component.html)
- [apps/client/src/app/components/header/header.component.ts](apps/client/src/app/components/header/header.component.ts)
- [apps/client/src/app/core/auth.guard.ts](apps/client/src/app/core/auth.guard.ts)
- [apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.component.ts](apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.component.ts)
- [apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.html](apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.html)
- [apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.scss](apps/client/src/app/pages/about/privacy-policy/privacy-policy-page.scss)
- [apps/client/src/app/pages/blog/2025/09/hacktoberfest-2025/hacktoberfest-2025-page.component.ts](apps/client/src/app/pages/blog/2025/09/hacktoberfest-2025/hacktoberfest-2025-page.component.ts)
- [apps/client/src/app/pages/blog/2025/09/hacktoberfest-2025/hacktoberfest-2025-page.html](apps/client/src/app/pages/blog/2025/09/hacktoberfest-2025/hacktoberfest-2025-page.html)
- [apps/client/src/app/pages/blog/2025/11/black-weeks-2025/black-weeks-2025-page.component.ts](apps/client/src/app/pages/blog/2025/11/black-weeks-2025/black-weeks-2025-page.component.ts)
- [apps/client/src/app/pages/blog/2025/11/black-weeks-2025/black-weeks-2025-page.html](apps/client/src/app/pages/blog/2025/11/black-weeks-2025/black-weeks-2025-page.html)
- [apps/client/src/app/pages/blog/blog-page.html](apps/client/src/app/pages/blog/blog-page.html)
- [apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts](apps/client/src/app/pages/faq/overview/faq-overview-page.component.ts)
- [apps/client/src/app/pages/faq/saas/saas-page.component.ts](apps/client/src/app/pages/faq/saas/saas-page.component.ts)
- [apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts](apps/client/src/app/pages/faq/self-hosting/self-hosting-page.component.ts)
- [apps/client/src/app/pages/resources/resources-page.component.ts](apps/client/src/app/pages/resources/resources-page.component.ts)
- [apps/client/src/app/pages/resources/resources-page.html](apps/client/src/app/pages/resources/resources-page.html)
- [apps/client/src/app/pages/resources/resources-page.scss](apps/client/src/app/pages/resources/resources-page.scss)
- [apps/client/src/assets/images/blog/black-weeks-2025.jpg](apps/client/src/assets/images/blog/black-weeks-2025.jpg)
- [apps/client/src/assets/images/blog/hacktoberfest-2025.png](apps/client/src/assets/images/blog/hacktoberfest-2025.png)
- [apps/client/src/assets/privacy-policy.md](apps/client/src/assets/privacy-policy.md)
- [apps/client/src/assets/robots.txt](apps/client/src/assets/robots.txt)
- [libs/common/src/lib/routes/routes.ts](libs/common/src/lib/routes/routes.ts)

</details>



This document provides a technical overview of Ghostfolio's routing architecture and Search Engine Optimization (SEO) implementation. It covers Angular routing, `AuthGuard` route protection, backend routing configuration, HTML template middleware for SEO metadata injection, and multi-language support.

## Overview

Ghostfolio implements a comprehensive routing system that spans both the Angular frontend and NestJS backend. The system handles:

- Client-side Angular routing with lazy-loaded modules.
- Route protection and redirection logic via `AuthGuard`.
- Multi-language URL support with localized routes defined in a shared configuration.
- Backend static file serving with automatic language detection via headers.
- Server-side HTML template middleware for dynamic SEO metadata injection.
- Sitemap generation for search engine crawlers.

The routing architecture is designed to support SEO best practices while providing a seamless single-page application experience.

**Architecture Overview**

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Browser Request"]
        AngularRouter["Angular Router"]
        AuthGuard["AuthGuard [apps/client/src/app/core/auth.guard.ts]"]
        Components["Route Components"]
    end
    
    subgraph "Backend Layer"
        ExpressServer["Express Server"]
        ServeStatic["ServeStaticModule"]
        HtmlMiddleware["HtmlTemplateMiddleware [apps/api/src/middlewares/html-template.middleware.ts]"]
    end
    
    Browser -->|"GET /"| ExpressServer
    ExpressServer -->|"301 redirect"| Browser
    Browser -->|"GET /en"| ServeStatic
    ServeStatic -->|"index.html"| HtmlMiddleware
    HtmlMiddleware -->|"Inject metadata"| Browser
    Browser -->|"Load Angular"| AngularRouter
    AngularRouter -->|"canActivate"| AuthGuard
    AuthGuard -->|"Authorized"| Components
    AuthGuard -->|"Unauthorized"| AngularRouter
```

Sources: [apps/api/src/middlewares/html-template.middleware.ts:1-175](), [apps/client/src/app/core/auth.guard.ts:1-110](), [apps/client/src/app/app.component.ts:117-125]()

## Backend Routing Configuration

The backend routing configuration is handled by the NestJS application and includes several key components for serving the Angular application and handling language-based routing.

### Global Prefix and Route Exclusions

The NestJS application configures a global API prefix of `/api`, with specific exclusions for non-API routes. This ensures that API endpoints are versioned and separated from static content.

### Static File Serving with Language Detection

The `ServeStaticModule` is configured to serve the Angular client application from the `client` directory. When a user visits the root path `/`, the server reads the `Accept-Language` header, extracts the primary language code, and validates it against `SUPPORTED_LANGUAGE_CODES`. If valid, it returns a `301 Moved Permanently` redirect to the appropriate language path (e.g., `/en`, `/de`).

### API Versioning

The application enables URI-based API versioning, allowing for versioned API endpoints like `/api/v1/portfolio` while maintaining backward compatibility.

## AuthGuard Route Protection

The `AuthGuard` class implements Angular's `CanActivate` interface to protect routes and manage user authentication flow. It is located at [apps/client/src/app/core/auth.guard.ts:16-109]().

### Route Protection Flow

**AuthGuard Decision Tree**

```mermaid
graph TB
    Start["AuthGuard.canActivate()"] --> FetchUser["UserService.get()"]
    
    FetchUser -->|Success| CheckLang["Check user language<br/>vs document.lang"]
    FetchUser -->|Error| CheckUTM["Check utm_source"]
    
    CheckUTM -->|"ios"| RedirectDemo["Navigate to /demo"]
    CheckUTM -->|"trusted-web-activity"| RedirectRegister["Navigate to /register"]
    CheckUTM -->|"Other"| CheckPublic["Check if publicRoute"]
    
    CheckPublic -->|"Yes"| Allow["resolve(true)"]
    CheckPublic -->|"No"| CheckStart["state.url === '/start'?"]
    
    CheckStart -->|"Yes"| Allow
    CheckStart -->|"No"| RedirectStart["Navigate to /start"]
    
    CheckLang -->|"Mismatch"| UpdateLang["putUserSetting()<br/>reload page"]
    CheckLang -->|"Match"| CheckHome["state.url starts with /home?"]
    
    CheckHome -->|"Yes + ZEN mode"| RedirectZen["Navigate to /zen"]
    CheckHome -->|"No"| CheckStartAuth["state.url starts with /start?"]
    
    CheckStartAuth -->|"Yes + ZEN mode"| RedirectZen
    CheckStartAuth -->|"Yes + DEFAULT mode"| RedirectHome["Navigate to /home"]
    CheckStartAuth -->|"No"| CheckZen["state.url starts with /zen?"]
    
    CheckZen -->|"Yes + DEFAULT mode"| RedirectHome
    CheckZen -->|"No"| Allow
```

Sources: [apps/client/src/app/core/auth.guard.ts:24-108](), [libs/common/src/lib/routes/routes.ts:18-270]()

### Key Guard Behaviors

*   **UTM Source Handling**: The guard captures `utm_source` query parameters and stores them via `SettingsStorageService` [apps/client/src/app/core/auth.guard.ts:25-29]().
*   **Public Route Access**: Access is allowed to routes defined in `publicRoutes` without authentication [apps/client/src/app/core/auth.guard.ts:42-53]().
*   **Language Synchronization**: If an authenticated user's language setting differs from the current document language, the guard updates the setting and reloads the page [apps/client/src/app/core/auth.guard.ts:65-79]().
*   **View Mode Routing**: The guard enforces routing based on the user's `viewMode` (e.g., redirecting `/home` to `/zen` if the user prefers Zen mode) [apps/client/src/app/core/auth.guard.ts:80-103]().

## HTML Template Middleware for SEO

The `HtmlTemplateMiddleware` class is a NestJS middleware that dynamicallly injects SEO metadata into the HTML template before serving it to the client.

### Metadata Injection Logic

The middleware intercepts page requests (excluding API and static file requests) and performs the following:

1.  **Language Resolution**: Determines the `languageCode` from the URL path [apps/api/src/middlewares/html-template.middleware.ts:115-120]().
2.  **Template Retrieval**: Fetches the pre-loaded `index.html` for that language from `indexHtmlMap` [apps/api/src/middlewares/html-template.middleware.ts:134]().
3.  **Metadata Interpolation**: Uses `I18nService` to fetch translations for `metaDescription`, `metaKeywords`, and `slogan`. It also checks a local `locales` map for path-specific metadata (like blog post titles and images) [apps/api/src/middlewares/html-template.middleware.ts:139-155]().

**HtmlTemplateMiddleware Metadata Mapping**

| Path Example | Feature Graphic | Title Source |
| :--- | :--- | :--- |
| `/en/blog/2023/09/ghostfolio-2` | `assets/images/blog/ghostfolio-2.jpg` | `Announcing Ghostfolio 2.0 - Ghostfolio` |
| `/en/blog/2025/11/black-weeks-2025` | `assets/images/blog/black-weeks-2025.jpg` | `Black Weeks 2025 - Ghostfolio` |
| Default | `assets/cover.png` | `Ghostfolio - [Slogan Translation]` |

Sources: [apps/api/src/middlewares/html-template.middleware.ts:18-87](), [apps/api/src/middlewares/html-template.middleware.ts:134-155]()

## Sitemap and Robots.txt

Ghostfolio automates sitemap generation to ensure search engines can discover all public pages and blog posts.

### Sitemap Generation

The `SitemapService` [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:11-242]() aggregates URLs from:
1.  **Public Routes**: All routes defined in `publicRoutes` across all supported languages [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:184-199]().
2.  **Blog Posts**: A hardcoded list of blog post paths [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:20-137]().
3.  **Personal Finance Tools**: Dynamic routes generated from the `personalFinanceTools` configuration [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:139-182]().

The final XML is generated using a template located at [apps/api/src/assets/sitemap.xml:1-10]().

### Robots.txt

A `robots.txt` file is provided to guide crawlers, typically pointing to the sitemap location.

Sources: [apps/api/src/app/endpoints/sitemap/sitemap.service.ts:1-242](), [apps/api/src/assets/sitemap.xml:1-10]()

## Multi-language Routing

Ghostfolio supports 11 languages, with routing logic shared between the frontend and backend.

### Localized Route Definitions

Routes are defined in `libs/common/src/lib/routes/routes.ts` using Angular's `$localize` for path segments. This allows for URLs like `/en/about` and `/de/ueber-uns`.

```typescript
export const publicRoutes = {
  about: {
    path: $localize`:kebab-case@@routes.about:about`,
    routerLink: ['/' + $localize`:kebab-case@@routes.about:about`],
    // ...
  }
}
```

### Language Synchronization in Client

The `GfAppComponent` monitors route changes and updates UI state such as `currentRoute` and `currentSubRoute`. It also determines whether to show filters or date range pickers based on the active route [apps/client/src/app/app.component.ts:117-160]().

**Route State Management**

```mermaid
graph LR
    subgraph "GfAppComponent [apps/client/src/app/app.component.ts]"
        RouterEvents["router.events (NavigationEnd)"]
        ParseURL["router.parseUrl()"]
        UpdateState["Update currentRoute & currentSubRoute"]
        Permissions["Update hasPermissionToChangeFilters"]
    end

    RouterEvents --> ParseURL
    ParseURL --> UpdateState
    UpdateState --> Permissions
```

Sources: [libs/common/src/lib/routes/routes.ts:174-270](), [apps/client/src/app/app.component.ts:117-160]()

---

