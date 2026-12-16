<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 13 Landing Page and Documentation Site · fetched 2026-11-19 -->

# Landing Page and Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/docs/content/docs/meta.fr.json](apps/docs/content/docs/meta.fr.json)
- [apps/docs/content/docs/meta.ja.json](apps/docs/content/docs/meta.ja.json)
- [apps/docs/content/docs/meta.json](apps/docs/content/docs/meta.json)
- [apps/docs/content/docs/meta.ko.json](apps/docs/content/docs/meta.ko.json)
- [apps/docs/content/docs/meta.zh.json](apps/docs/content/docs/meta.zh.json)
- [apps/web/app/(landing)/about/page.tsx](apps/web/app/(landing)/about/page.tsx)
- [apps/web/app/(landing)/changelog/page.tsx](apps/web/app/(landing)/changelog/page.tsx)
- [apps/web/app/(landing)/homepage/page.tsx](apps/web/app/(landing)/homepage/page.tsx)
- [apps/web/app/(landing)/layout.tsx](apps/web/app/(landing)/layout.tsx)
- [apps/web/app/(landing)/page.tsx](apps/web/app/(landing)/page.tsx)
- [apps/web/features/landing/components/about-page-client.tsx](apps/web/features/landing/components/about-page-client.tsx)
- [apps/web/features/landing/components/faq-section.tsx](apps/web/features/landing/components/faq-section.tsx)
- [apps/web/features/landing/components/features-section.tsx](apps/web/features/landing/components/features-section.tsx)
- [apps/web/features/landing/components/how-it-works-section.tsx](apps/web/features/landing/components/how-it-works-section.tsx)
- [apps/web/features/landing/components/landing-footer.tsx](apps/web/features/landing/components/landing-footer.tsx)
- [apps/web/features/landing/components/landing-header.tsx](apps/web/features/landing/components/landing-header.tsx)
- [apps/web/features/landing/components/landing-hero.tsx](apps/web/features/landing/components/landing-hero.tsx)
- [apps/web/features/landing/components/open-source-section.tsx](apps/web/features/landing/components/open-source-section.tsx)
- [apps/web/features/landing/components/shared.tsx](apps/web/features/landing/components/shared.tsx)
- [apps/web/features/landing/i18n/context.tsx](apps/web/features/landing/i18n/context.tsx)
- [apps/web/features/landing/i18n/en.ts](apps/web/features/landing/i18n/en.ts)
- [apps/web/features/landing/i18n/index.ts](apps/web/features/landing/i18n/index.ts)
- [apps/web/features/landing/i18n/ja.ts](apps/web/features/landing/i18n/ja.ts)
- [apps/web/features/landing/i18n/ko.ts](apps/web/features/landing/i18n/ko.ts)
- [apps/web/features/landing/i18n/types.ts](apps/web/features/landing/i18n/types.ts)
- [apps/web/features/landing/i18n/zh.ts](apps/web/features/landing/i18n/zh.ts)
- [apps/web/package.json](apps/web/package.json)

</details>



Multica maintains a public-facing presence through two primary web properties: a marketing-oriented **Landing Page** and a comprehensive **Documentation Site**. Both are built using Next.js and emphasize a multilingual (English, Chinese, Japanese, and Korean) experience to support a global community of developers and teams [apps/web/features/landing/i18n/types.ts:4-7]().

The Landing Page is integrated directly into the main web application (`apps/web`), while the Documentation Site is a standalone application (`apps/docs`) powered by Fumadocs [apps/web/package.json:21-23]().

---

## Marketing Site (`apps/web/features/landing`)

The landing page serves as the primary acquisition channel, introducing Multica as an AI-native project management platform where agents act as first-class team members. It is architected as a modular component system located in `apps/web/features/landing/components/` [apps/web/features/landing/i18n/en.ts:4-35](), [apps/web/features/landing/components/landing-hero.tsx:12-18]().

### Internationalization (i18n)

Multica uses a strongly typed, dictionary-based i18n setup with translation factories generating `LandingDict` objects for supported locales: English (`en`), Simplified Chinese (`zh`), Korean (`ko`), and Japanese (`ja`) [apps/web/features/landing/i18n/types.ts:4-25](). Each dictionary includes all UI text for the landing page, including headers, hero sections, feature descriptions, FAQs, footer, and CTAs. The `useLocale` React hook handles locale state and exposes the translation object to components [apps/web/features/landing/i18n/context.tsx](), [apps/web/features/landing/i18n/en.ts:4-135]().

### Key Features of the Landing Page

- **Hero Section and CTAs:** Presents the core value proposition and provides key calls to action for starting a free trial, downloading the desktop app, or contacting sales [apps/web/features/landing/components/landing-hero.tsx:12-73]().
- **Teammates Feature:** Highlights AI agents as teammates that can be assigned tasks, comment, and update status autonomously.
- **Autonomous Task Management:** Demonstrates complete task lifecycle management with proactive block reporting and real-time WebSocket updates.
- **Skills System:** Explains reusable skills that agents can share to grow team capacity over time.
- **Runtime Dashboard:** Introduces unified management of local daemons and cloud runtimes, detecting 28 supported AI coding tools automatically [apps/web/features/landing/i18n/en.ts:103-125]().
- **Header and Footer:** Global site navigation with links to GitHub, dashboard, docs, changelog, and language switching. The header adapts CTAs based on authentication state and allows/disallows signup guided by an `allowSignup` flag passed into the translation dictionaries [apps/web/features/landing/components/landing-header.tsx:14-160](), [apps/web/features/landing/components/landing-footer.tsx:18-147]().
- **Support for 4 Languages:** English, Chinese, Korean, and Japanese translations are seamlessly integrated.

For a deep dive into the components, i18n contracts, and configuration, see the child page **[Landing Page Components and i18n](#13.1)**.

Sources: [apps/web/features/landing/i18n/en.ts:4-135](), [apps/web/features/landing/components/landing-hero.tsx:12-116](), [apps/web/features/landing/components/landing-header.tsx:14-160](), [apps/web/features/landing/i18n/types.ts:4-25]()

---

## Documentation Site (`apps/docs`)

The documentation site delivers comprehensive technical content for developers and users, organized across multiple categories like getting started, guides, providers, CLI reference, integrations, and developer topics. It supports multilingual MDX content built with Fumadocs, which compiles markdown into optimized React pages during the build [apps/web/package.json:13-14]().

### Content Organization and Build

- MDX documents are grouped by language suffixes `.zh.json`, `.ko.json`, `.ja.json`, and standard meta layouts [apps/docs/content/docs/meta.json:1-66](), [apps/docs/content/docs/meta.zh.json:1-66]().
- Categories enable logical navigation menus and filtering in the docs UI.
- The build step automatically converts MDX to static pages with Fumadocs tooling [apps/web/package.json:13-14]().

### Key Documentation Areas

- Cloud and self-hosted quickstarts.
- Agent and runtime configuration.
- CLI usage and commands.
- Detailed provider and integration setup (e.g., Slack, GitHub).
- Onboarding and developer guides.

For complete details on content structure, internationalization, and build/deployment, see **[Documentation Site (apps/docs)](#13.2)**.

Sources: [apps/web/package.json:13-23](), [apps/docs/content/docs/meta.json:1-66](), [apps/docs/content/docs/meta.zh.json:1-66]()

---

## Architecture Overview: Bridging Natural Language to Code Entities

This diagram shows how user intents expressed in natural language are mapped into the Next.js applications serving the landing page and docs site, integrating with shared UI and core logic packages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "UserIntentLanding"["\"I want to explore Multica and sign up\""]
        "UserIntentDocs"["\"How do I configure my local daemon?\""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        "LandingApp"["apps/web/app/(landing)/page.tsx"]
        "DocsApp"["apps/docs/app/[lang]/[...slug]/page.tsx"]
        
        subgraph "SharedPackages"
            "UI"["@multica/ui"]
            "CoreAuth"["@multica/core/auth"]
        end
    end

    "UserIntentLanding" --> "LandingApp"
    "UserIntentDocs" --> "DocsApp"

    "LandingApp" --> "UI"
    "LandingApp" --> "CoreAuth"
    "DocsApp" --> "UI"
```
Sources: [apps/web/package.json:16-30](), [apps/web/features/landing/components/landing-hero.tsx:6-8]()

---

## i18n Data Flow for Landing Page Content

A detailed tracking of localized strings from dictionary creation through the React i18n hook and into major landing page components.

```mermaid
graph LR
    subgraph "DictionaryLayer"
        "EN"["createEnDict apps/web/features/landing/i18n/en.ts"]
        "ZH"["createZhDict apps/web/features/landing/i18n/zh.ts"]
        "KO"["createKoDict apps/web/features/landing/i18n/ko.ts"]
        "JA"["createJaDict apps/web/features/landing/i18n/ja.ts"]
    end

    subgraph "HookLayer"
        "LocaleHook"["useLocale apps/web/features/landing/i18n/context.tsx"]
    end

    subgraph "ComponentLayer"
        "Hero"["LandingHero apps/web/features/landing/components/landing-hero.tsx"]
        "Header"["LandingHeader apps/web/features/landing/components/landing-header.tsx"]
        "Footer"["LandingFooter apps/web/features/landing/components/landing-footer.tsx"]
    end

    "EN" --> "LocaleHook"
    "ZH" --> "LocaleHook"
    "KO" --> "LocaleHook"
    "JA" --> "LocaleHook"
    
    "LocaleHook" -- "t.hero" --> "Hero"
    "LocaleHook" -- "t.header" --> "Header"
    "LocaleHook" -- "t.footer" --> "Footer"
```
Sources: [apps/web/features/landing/i18n/en.ts:4-4](), [apps/web/features/landing/i18n/zh.ts:4-4](), [apps/web/features/landing/i18n/ko.ts:5-5](), [apps/web/features/landing/i18n/ja.ts:5-5](), [apps/web/features/landing/components/landing-hero.tsx:12-13]()

---

## Page and Content Reference Table

| Component / File | Responsibility | Source |
| :--- | :--- | :--- |
| `LandingHero` | Main entry point, headline, and primary CTAs. | [apps/web/features/landing/components/landing-hero.tsx:12-73]() |
| `LandingHeader` | Navigation, GitHub links, and Auth-aware CTAs. | [apps/web/features/landing/components/landing-header.tsx:14-160]() |
| `LandingFooter` | Social links, copyright, and language switcher. | [apps/web/features/landing/components/landing-footer.tsx:18-147]() |
| `LandingDict` | TypeScript contract for all marketing site translations. | [apps/web/features/landing/i18n/types.ts:45-238]() |
| `createEnDict` | Factory for the English translation dictionary. | [apps/web/features/landing/i18n/en.ts:4-5]() |
| `useLocale` | React hook to access translations and current locale. | [apps/web/features/landing/i18n/context.tsx]() |

---

For detailed component implementation, internationalization setup, and configuration flags controlling signup flows, see the child page **[Landing Page Components and i18n](#13.1)**.

For complete documentation site structure, multilingual content management, and build deploy processes, see the child page **[Documentation Site (apps/docs)](#13.2)**.

Sources:  
[apps/web/features/landing/i18n/en.ts:4-135](),  
[apps/web/features/landing/components/landing-hero.tsx:12-116](),  
[apps/web/features/landing/components/landing-header.tsx:14-160](),  
[apps/web/features/landing/components/landing-footer.tsx:18-147](),  
[apps/web/features/landing/i18n/types.ts:4-25](),  
[apps/web/features/landing/i18n/context.tsx](),  
[apps/web/package.json:13-23]()

---

