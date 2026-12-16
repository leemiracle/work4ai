<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 5 Frontend Components · fetched 2026-11-19 -->

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/App.tsx](web/src/App.tsx)
- [web/src/components/landing/FooterSection.tsx](web/src/components/landing/FooterSection.tsx)
- [web/src/components/landing/LoginModal.tsx](web/src/components/landing/LoginModal.tsx)
- [web/src/contexts/AuthContext.tsx](web/src/contexts/AuthContext.tsx)
- [web/src/i18n/translations.ts](web/src/i18n/translations.ts)
- [web/src/pages/LandingPage.tsx](web/src/pages/LandingPage.tsx)
- [web/src/test/setup.ts](web/src/test/setup.ts)
- [web/vitest.config.ts](web/vitest.config.ts)

</details>



This document describes the React-based web interface of the NOFX AI Trading System, including the component hierarchy, page structure, data fetching patterns, design system, and user interaction flows. As a parent page, it provides a high-level overview of the frontend architecture and links to detailed child pages for each module.

## Overview & Architecture

The frontend is a single-page application (SPA) built with **React 18**, **TypeScript**, and **Vite** [web/package.json:28-61](). It provides a responsive, real-time trading dashboard with support for multiple traders, AI model configuration, exchange integration, and performance monitoring. Key dependencies include:

- **SWR** for declarative data fetching with auto-refresh and caching [web/package.json:34]()
- **Recharts** and **Lightweight Charts** for equity curves and market analysis [web/package.json:25-32]()
- **Tailwind CSS** for styling (Neo-gold design system) [web/package.json:59]()
- **React Context** for global state (Auth, Language, Dialogs) [web/src/App.tsx:1-4]()
- **Lucide Icons** for consistent iconography [web/package.json:26]()
- **Framer Motion** for UI transitions and animations [web/package.json:23]()

```mermaid
graph TB
    subgraph "Root Application"
        App["App.tsx<br/>(Root Component)"]
    end
    
    subgraph "Context Providers"
        LanguageProvider["LanguageProvider<br/>contexts/LanguageContext"]
        AuthProvider["AuthProvider<br/>contexts/AuthContext"]
        ConfirmDialogProvider["ConfirmDialogProvider<br/>components/common/ConfirmDialog"]
    end
    
    subgraph "Routing Layer"
        AppRoutes["AppRoutes<br/>router/AppRoutes"]
    end
    
    subgraph "Child Modules"
        Routing["Application Structure & Routing<br/>(#5.1)"]
        Landing["Landing Page & Branding<br/>(#5.2)"]
        Auth["Authentication Pages<br/>(#5.3)"]
        Traders["AI Traders Management<br/>(#5.4)"]
        Dashboard["Terminal Dashboard<br/>(#5.5)"]
        Competition["Competition & Leaderboard<br/>(#5.6)"]
        Charts["Chart Components<br/>(#5.7)"]
        State["State Management & Data Fetching<br/>(#5.8)"]
        Design["Design System & Styling<br/>(#5.9)"]
        I18n["Internationalization<br/>(#5.10)"]
        Settings["Help, FAQ & Settings Pages<br/>(#5.11)"]
    end
    
    App --> LanguageProvider
    LanguageProvider --> AuthProvider
    AuthProvider --> ConfirmDialogProvider
    ConfirmDialogProvider --> AppRoutes
    
    AppRoutes --> Routing
    AppRoutes --> Landing
    AppRoutes --> Auth
    AppRoutes --> Traders
    AppRoutes --> Dashboard
    AppRoutes --> Competition
    AppRoutes --> Charts
    AppRoutes --> State
    AppRoutes --> Design
    AppRoutes --> I18n
    AppRoutes --> Settings
```

Sources: [web/src/App.tsx:1-16](), [web/package.json:1-74]()

---

## Sub-Topic Summary & Child Pages

### Application Structure & Routing
The application uses `react-router-dom` for navigation. The entry point `App.tsx` wraps the router in essential provider hierarchies (`LanguageProvider`, `AuthProvider`, `ConfirmDialogProvider`) [web/src/App.tsx:1-16](). Route protection handles authentication requirements and login-required overlays.
- For details, see [Application Structure & Routing](#5.1).

Sources: [web/src/App.tsx:1-16](), [web/src/contexts/AuthContext.tsx:15-38]()

### Landing Page & Branding
The public-facing `LandingPage` incorporates components like `TerminalHero`, `AgentGrid`, `LiveFeed`, and `DeploymentHub`, paired with brand components and a feature-rich `FooterSection` [web/src/pages/LandingPage.tsx:39-46](), [web/src/components/landing/FooterSection.tsx:9-43]().
- For details, see [Landing Page & Branding](#5.2).

Sources: [web/src/pages/LandingPage.tsx:13-64](), [web/src/components/landing/FooterSection.tsx:9-160]()

### Authentication Pages
Manages login modals and pages, user registration, whitelist/registration-disabled states, CLI password reset guidance, and full integration with `AuthContext` [web/src/contexts/AuthContext.tsx:15-38](), [web/src/components/landing/LoginModal.tsx:10-74]().
- For details, see [Authentication Pages](#5.3).

Sources: [web/src/contexts/AuthContext.tsx:15-226](), [web/src/components/landing/LoginModal.tsx:10-74]()

### AI Traders Management
The central management hub (`AITradersPage`) providing trader CRUD actions, configuration modals, balance verification, exchange connectivity, model selection, and the Strategy Studio UI [web/src/i18n/translations.ts:116-194]().
- For details, see [AI Traders Management](#5.4).

Sources: [web/src/i18n/translations.ts:116-194]()

### Terminal Dashboard
Provides high-fidelity telemetry, P/L statistics, active positions, execution logs, orchestration topology, order book, liquidation map, risk radar, edge profile, and the built-in demo engine.
- For details, see [Terminal Dashboard](#5.5).

Sources: [web/src/i18n/translations.ts:30-115]()

### Competition & Leaderboard
Renders public trader battles, equity comparisons, head-to-head metrics, and real-time leaderboard rankings [web/src/i18n/translations.ts:97-115]().
- For details, see [Competition & Leaderboard](#5.6).

Sources: [web/src/i18n/translations.ts:97-115]()

### Chart Components
Encompasses the charting architecture including `AdvancedChart`, `ChartWithOrders`, `EquityChart`, `KlineChart`, `ChartTabs`, and position history views utilizing `lightweight-charts` and `recharts` [web/package.json:25-32]().
- For details, see [Chart Components](#5.7).

Sources: [web/package.json:25-32](), [web/src/i18n/translations.ts:71-96]()

### State Management & Data Fetching
Covers `HttpClient` wrapper configurations, SWR polling strategies, `api/` library modules, launch helpers, stores, and React hooks.
- For details, see [State Management & Data Fetching](#5.8).

Sources: [web/src/contexts/AuthContext.tsx:53-82]()

### Design System & Styling
Defines the Neo-gold design system, Tailwind configuration (`tailwind.config.js`), `index.css` CSS variables, shadcn/Radix UI primitives, and the `DeepVoidBackground` component [web/package.json:11-30]().
- For details, see [Design System & Styling](#5.9).

Sources: [web/package.json:11-30]()

### Internationalization
Implements `LanguageContext`, `translations.ts`, and strategy translation dictionaries supporting English (`en`), Chinese (`zh`), and Indonesian (`id`) [web/src/i18n/translations.ts:1-3]().
- For details, see [Internationalization](#5.10).

Sources: [web/src/i18n/translations.ts:1-3]()

### Help, FAQ & Settings Pages
Houses FAQ layout components, `SettingsPage`, `DataPage`, `HeaderBar`, `SetupPage`, and beginner guide cards.
- For details, see [Help, FAQ & Settings Pages](#5.11).

Sources: [web/src/pages/LandingPage.tsx:28-37]()

---

