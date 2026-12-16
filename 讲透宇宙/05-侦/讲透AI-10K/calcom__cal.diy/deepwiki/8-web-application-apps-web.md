<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 8 Web Application (apps/web) · fetched 2026-11-19 -->

# Web Application (apps/web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(booking-page-wrapper)/layout.tsx](apps/web/app/(booking-page-wrapper)/layout.tsx)
- [apps/web/app/(use-page-wrapper)/apps/(homepage)/loading.tsx](apps/web/app/(use-page-wrapper)/apps/(homepage)/loading.tsx)
- [apps/web/app/(use-page-wrapper)/apps/(homepage)/page.tsx](apps/web/app/(use-page-wrapper)/apps/(homepage)/page.tsx)
- [apps/web/app/(use-page-wrapper)/apps/(homepage)/skeleton.tsx](apps/web/app/(use-page-wrapper)/apps/(homepage)/skeleton.tsx)
- [apps/web/app/(use-page-wrapper)/layout.tsx](apps/web/app/(use-page-wrapper)/layout.tsx)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/app/providers.tsx](apps/web/app/providers.tsx)
- [apps/web/components/I18nLanguageHandler.tsx](apps/web/components/I18nLanguageHandler.tsx)
- [apps/web/components/PageWrapper.tsx](apps/web/components/PageWrapper.tsx)
- [apps/web/components/PageWrapperAppDir.tsx](apps/web/components/PageWrapperAppDir.tsx)
- [apps/web/components/apps/layouts/AppsLayout.tsx](apps/web/components/apps/layouts/AppsLayout.tsx)
- [apps/web/lib/app-providers-app-dir.tsx](apps/web/lib/app-providers-app-dir.tsx)
- [apps/web/lib/app-providers.tsx](apps/web/lib/app-providers.tsx)
- [apps/web/lib/hooks/useIsThemeSupported.ts](apps/web/lib/hooks/useIsThemeSupported.ts)
- [apps/web/modules/apps/apps-view.tsx](apps/web/modules/apps/apps-view.tsx)
- [apps/web/modules/bookings/components/BookingsCsvDownload.tsx](apps/web/modules/bookings/components/BookingsCsvDownload.tsx)
- [apps/web/modules/shell/Shell.tsx](apps/web/modules/shell/Shell.tsx)
- [apps/web/modules/shell/SideBar.tsx](apps/web/modules/shell/SideBar.tsx)
- [apps/web/modules/shell/user-dropdown/ProfileDropdown.tsx](apps/web/modules/shell/user-dropdown/ProfileDropdown.tsx)
- [apps/web/modules/shell/user-dropdown/UserDropdown.test.tsx](apps/web/modules/shell/user-dropdown/UserDropdown.test.tsx)
- [apps/web/modules/shell/user-dropdown/UserDropdown.tsx](apps/web/modules/shell/user-dropdown/UserDropdown.tsx)
- [apps/web/pages/_app.tsx](apps/web/pages/_app.tsx)
- [apps/web/pages/_document.tsx](apps/web/pages/_document.tsx)
- [apps/web/styles/globals.css](apps/web/styles/globals.css)
- [packages/prisma/migrations/20260109090244_seed_sidebar_tips_feature/migration.sql](packages/prisma/migrations/20260109090244_seed_sidebar_tips_feature/migration.sql)

</details>



The `apps/web` directory contains the primary Next.js application for Cal.diy. It serves as the main entry point for both the administrative dashboard (settings, event type management, availability) and the public-facing booking engine. The application is currently in a transitional state, utilizing both the Next.js **Pages Router** and the **App Router**.

## Architecture Overview

The web application acts as the orchestration layer, consuming logic from shared packages like `@calcom/features`, `@calcom/lib`, and `@calcom/trpc`. It handles authentication via NextAuth.js, internationalization (i18n), and provides the responsive UI for scheduling.

### High-Level Component Relationship
The following diagram illustrates how the web application bridges user requests to the underlying core logic.

**Web App Service Mapping**
```mermaid
graph TD
    User["User/Browser"] -- "HTTP Requests" --> NextJS["Next.js App (apps/web)"]
    
    subgraph "Routing Layers"
        NextJS --> AppRouter["App Router (app/*)"]
        NextJS --> PagesRouter["Pages Router (pages/*)"]
    end

    subgraph "UI Subsystems"
        AppRouter --> Shell["App Shell & Navigation"]
        PagesRouter --> PublicBooking["Public Booking Pages"]
        AppRouter --> Settings["User Settings & Onboarding"]
    end

    subgraph "Data & Logic"
        Shell --> tRPC["tRPC API (@calcom/trpc)"]
        PublicBooking --> Features["Core Logic (@calcom/features)"]
        Settings --> Prisma["Database (@calcom/prisma)"]
    end
```
Sources: [apps/web/app/layout.tsx:13-14](), [apps/web/app/layout.tsx:115-116]()

---

## Core Subsystems

### 1. App Shell, Providers & Routing
The application uses a complex provider tree to manage state, themes, and translations across both routing paradigms. 
- **Providers**: Centralized in `Providers` [apps/web/app/providers.tsx:21-40](), which wraps the application in `TrpcProvider`, `SessionProvider`, and `WebPushProvider`.
- **Layouts**: The `RootLayout` [apps/web/app/layout.tsx:96-171]() handles global concerns like fonts (`interFont`, `calFont`), CSP nonces, and SEO metadata.
- **Shell**: A consistent navigation experience is provided via the `Shell` component [apps/web/modules/shell/Shell.tsx:111-124](), which manages the `SideBarContainer`, `TopNavContainer`, and `DynamicModals` for authenticated users.

For details, see [App Shell, Providers & Routing](#8.1).

### 2. Public Booking Pages & User Profiles
These are the high-traffic, public-facing pages where guests book time with hosts.
- **Dynamic Routing**: Supports user-level and event-specific routes, often identified by the `isBookingPage` flag [apps/web/lib/app-providers-app-dir.tsx:98]().
- **Embed Support**: Logic in `getThemeProviderProps` and `getEmbedNamespace` [apps/web/lib/app-providers.tsx:63-67]() ensures that booking pages can be seamlessly embedded while maintaining the parent site's theme or a specific `embedNamespace`.
- **Global Styles**: Custom selection colors and desktop-app specific CSS are defined in `globals.css` [apps/web/styles/globals.css:7-43]().

For details, see [Public Booking Pages & User Profiles](#8.2).

### 3. Settings, Onboarding & User Account
This subsystem handles the "back-office" functionality for users to configure their scheduling preferences.
- **Onboarding**: Uses hooks like `useRedirectToOnboardingIfNeeded` [apps/web/modules/shell/Shell.tsx:114]() within the shell to guide new users.
- **Management**: Detailed interfaces for managing Apps via `AppsLayout` [apps/web/components/apps/layouts/AppsLayout.tsx:17-40](), which handles empty states for both admins and regular users.
- **Theme Persistence**: `CalcomThemeProvider` [apps/web/lib/app-providers.tsx:134-159]() manages `storageKey` generation to prevent theme flickering across different settings and booking pages.

For details, see [Settings, Onboarding & User Account](#8.3).

---

## Technical Stack & Entry Points

The application's behavior is defined by several key configuration files and entry points:

| Feature | Code Entity / Path | Role |
| :--- | :--- | :--- |
| **Main Entry (App)** | `apps/web/app/layout.tsx` | Root layout for App Router [apps/web/app/layout.tsx:96]() |
| **Main Entry (Pages)** | `apps/web/pages/_app.tsx` | Legacy entry for Pages Router [apps/web/pages/_app.tsx:14]() |
| **Global Providers** | `AppProviders` | Logic for theme and feature flags [apps/web/lib/app-providers-app-dir.tsx:96]() |
| **Theme Management** | `CalcomThemeProvider` | Handles system/dark/light modes and embed themes [apps/web/lib/app-providers.tsx:134]() |
| **Internationalization** | `AppRouterI18nProvider` | Client-side translation provider [apps/web/app/layout.tsx:164]() |
| **Styles** | `apps/web/styles/globals.css` | Tailwind CSS v4 entry point [apps/web/styles/globals.css:1]() |

### Code Entity Association
This diagram bridges the visual browser experience to the underlying code structures in `apps/web`.

**Code Entity Association**
```mermaid
graph LR
    subgraph "Browser Space"
        URL["/[user]/[event-type]"]
        Theme["Dark/Light Mode"]
        Dialog["Timezone/Modal"]
    end

    subgraph "Code Space (apps/web)"
        URL --> PageWrapper["PageWrapperAppDir.tsx"]
        PageWrapper --> Providers["app/providers.tsx"]
        Theme --> CTP["CalcomThemeProvider"]
        CTP --> NT["next-themes"]
        Dialog --> Shell["Shell.tsx"]
        Shell --> DM["DynamicModals.tsx"]
    end
```
Sources: [apps/web/lib/app-providers.tsx:134-159](), [apps/web/components/PageWrapperAppDir.tsx:14-38](), [apps/web/modules/shell/Shell.tsx:41-42]()

---

## Navigation to Child Pages

- **[App Shell, Providers & Routing](#8.1)**: Deep dive into the `app/` directory, tRPC setup, and navigation components.
- **[Public Booking Pages & User Profiles](#8.2)**: Technical details on slot selection, rescheduling, and public profile rendering.
- **[Settings, Onboarding & User Account](#8.3)**: Implementation of the settings dashboard, availability management, and onboarding steps.

Sources: [apps/web/app/layout.tsx:1-171](), [apps/web/lib/app-providers.tsx:1-175](), [apps/web/modules/shell/Shell.tsx:1-124]()

---

