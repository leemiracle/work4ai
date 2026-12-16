<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code-docs · page 5 Component Library · fetched 2026-11-18 -->

# Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translator/nextra-template/app/[lang]/layout.tsx](translator/nextra-template/app/[lang]/layout.tsx)
- [website/app/layout.tsx](website/app/layout.tsx)
- [website/src/components/comparison-section.tsx](website/src/components/comparison-section.tsx)
- [website/src/components/cta-section.tsx](website/src/components/cta-section.tsx)
- [website/src/components/custom-navbar.tsx](website/src/components/custom-navbar.tsx)
- [website/src/components/features-section.tsx](website/src/components/features-section.tsx)
- [website/src/components/font-loader.tsx](website/src/components/font-loader.tsx)
- [website/src/components/hero-section.tsx](website/src/components/hero-section.tsx)
- [website/src/components/installation-section.tsx](website/src/components/installation-section.tsx)
- [website/src/components/language-dropdown.tsx](website/src/components/language-dropdown.tsx)
- [website/src/components/product-highlights.tsx](website/src/components/product-highlights.tsx)
- [website/src/components/usage-examples.tsx](website/src/components/usage-examples.tsx)
- [website/src/styles/globals.css](website/src/styles/globals.css)

</details>



## Purpose and Scope

This document provides an overview of the React component system used in the Qwen Code documentation website. The component library is organized into four main categories: layout components that structure the application, marketing components that compose the landing page, navigation components that handle routing and language selection, and MDX rendering components that customize documentation display.

For detailed information about each category, see:
- Layout components: [Layout Components](#5.1)
- Marketing components: [Marketing Components](#5.2)
- Navigation components: [Navigation Components](#5.3)
- MDX rendering components: [MDX Components](#5.4)

For styling system details, see [Styling and Theming System](#3).

## Component Architecture Overview

The component library is built on Next.js 14 with React and integrates with the Nextra documentation theme. Components are organized by functional responsibility and follow a hierarchical composition pattern.

### Component Hierarchy

```mermaid
graph TB
    RootLayout["RootLayout<br/>(app/layout.tsx)"]
    LanguageLayout["LanguageLayout<br/>([lang]/layout.tsx)"]
    NextraLayout["Layout<br/>(nextra-theme-docs)"]
    
    CustomNavbar["CustomNavbar<br/>(custom-navbar.tsx)"]
    LanguageDropdown["LanguageDropdown<br/>(language-dropdown.tsx)"]
    
    IndexPage["Index Page<br/>(Marketing)"]
    MDXPage["MDX Page<br/>(Documentation)"]
    
    HeroSection["HeroSection<br/>(hero-section.tsx)"]
    FeaturesSection["FeaturesSection<br/>(features-section.tsx)"]
    ComparisonSection["ComparisonSection<br/>(comparison-section.tsx)"]
    InstallationSection["InstallationSection<br/>(installation-section.tsx)"]
    UsageExamples["UsageExamples<br/>(usage-examples.tsx)"]
    CTASection["CTASection<br/>(cta-section.tsx)"]
    
    ProductHighlights["ProductHighlights<br/>(product-highlights.tsx)"]
    
    FontLoader["FontLoader<br/>(font-loader.tsx)"]
    
    RootLayout --> FontLoader
    RootLayout --> LanguageLayout
    LanguageLayout --> CustomNavbar
    CustomNavbar --> LanguageDropdown
    LanguageLayout --> NextraLayout
    NextraLayout --> IndexPage
    NextraLayout --> MDXPage
    
    IndexPage --> HeroSection
    IndexPage --> FeaturesSection
    IndexPage --> ComparisonSection
    IndexPage --> InstallationSection
    InstallationSection --> ProductHighlights
    IndexPage --> UsageExamples
    IndexPage --> CTASection
```

**Sources:** [website/app/layout.tsx:1-57](), [translator/nextra-template/app/[lang]/layout.tsx:1-78](), [website/src/components/hero-section.tsx:1-125](), [website/src/components/features-section.tsx:1-142]()

### Component Categories

The following table summarizes the component categories and their primary responsibilities:

| Category | Components | File Location | Primary Responsibility |
|----------|-----------|---------------|------------------------|
| **Layout** | `RootLayout`, `LanguageLayout` | `app/layout.tsx`, `app/[lang]/layout.tsx` | Application structure, global configuration, language routing |
| **Marketing** | `HeroSection`, `FeaturesSection`, `ComparisonSection`, `InstallationSection`, `UsageExamples`, `CTASection`, `ProductHighlights` | `src/components/*-section.tsx` | Landing page content, feature presentation, call-to-action |
| **Navigation** | `CustomNavbar`, `LanguageDropdown`, `Anchor` | `src/components/custom-navbar.tsx`, `src/components/language-dropdown.tsx` | Site navigation, language switching, GitHub links |
| **Utility** | `FontLoader` | `src/components/font-loader.tsx` | Dynamic font loading with environment-aware paths |
| **MDX** | `CustomImg`, MDX components | Referenced in documentation | Custom MDX rendering for documentation |

**Sources:** [website/src/components/hero-section.tsx:1-125](), [website/src/components/custom-navbar.tsx:1-288](), [website/src/components/font-loader.tsx:1-96]()

## Component File Structure

The component library follows a modular file organization pattern within the `website/src/components/` directory.

### File Location Diagram

```mermaid
graph LR
    subgraph "website/"
        App["app/"]
        Src["src/"]
    end
    
    subgraph "app/ (Next.js App Router)"
        RootLayoutFile["layout.tsx<br/>RootLayout"]
        LangFolder["[lang]/"]
        LangLayoutFile["[lang]/layout.tsx<br/>LanguageLayout"]
    end
    
    subgraph "src/components/"
        NavComp["custom-navbar.tsx<br/>CustomNavbar, Anchor"]
        LangDrop["language-dropdown.tsx<br/>LanguageDropdown"]
        FontComp["font-loader.tsx<br/>FontLoader"]
        HeroComp["hero-section.tsx<br/>HeroSection"]
        FeatComp["features-section.tsx<br/>FeaturesSection"]
        CompComp["comparison-section.tsx<br/>ComparisonSection"]
        InstallComp["installation-section.tsx<br/>InstallationSection"]
        UsageComp["usage-examples.tsx<br/>UsageExamples"]
        CTAComp["cta-section.tsx<br/>CTASection"]
        ProdComp["product-highlights.tsx<br/>ProductHighlights"]
    end
    
    subgraph "src/components/ui/"
        UIComp["button.tsx, card.tsx, badge.tsx<br/>Radix UI Components"]
    end
    
    App --> RootLayoutFile
    App --> LangFolder
    LangFolder --> LangLayoutFile
    Src --> NavComp
    Src --> LangDrop
    Src --> FontComp
    Src --> HeroComp
    Src --> FeatComp
    Src --> CompComp
    Src --> InstallComp
    Src --> UsageComp
    Src --> CTAComp
    Src --> ProdComp
    Src --> UIComp
```

**Sources:** [website/app/layout.tsx:1-57](), [translator/nextra-template/app/[lang]/layout.tsx:1-78](), [website/src/components/custom-navbar.tsx:1-288]()

## Layout Components

Layout components provide the structural foundation for the application. The `RootLayout` component ([website/app/layout.tsx:35-54]()) wraps the entire application and includes:

- HTML element configuration with `suppressHydrationWarning`
- Nextra `Head` component with theme color configuration
- `FontLoader` component for dynamic font injection
- Global metadata configuration

The `LanguageLayout` component ([translator/nextra-template/app/[lang]/layout.tsx:29-67]()) handles language-specific routing and includes:

- Integration with Nextra's `Layout` component
- `CustomNavbar` with `LanguageDropdown`
- Page map retrieval via `getPageMap()`
- Sidebar configuration with collapse settings

**Key Props and Configuration:**

```typescript
// RootLayout metadata
export const metadata: Metadata = {
  description: "x",
  title: { absolute: "", template: "%s | " },
  twitter: { site: "@qwenLLM" },
  appleWebApp: { title: "Qwen Code" }
}

// LanguageLayout page map
const sourcePageMap = await getPageMap(`/${lang}`);
```

For complete details, see [Layout Components](#5.1).

**Sources:** [website/app/layout.tsx:1-57](), [translator/nextra-template/app/[lang]/layout.tsx:1-78]()

## Marketing Components

Marketing components compose the landing page (index page) and present Qwen Code's features, benefits, and installation instructions. These components use a consistent design system with gradient text, purple/violet theming, and Claude Code-inspired aesthetics.

### Marketing Component Data Flow

```mermaid
graph TB
    IndexPage["Index Page<br/>(Root Route)"]
    
    Hero["HeroSection<br/>Line 15-124"]
    Features["FeaturesSection<br/>Line 69-141"]
    Comparison["ComparisonSection<br/>Line 205-399"]
    Installation["InstallationSection<br/>Line 17-142"]
    Usage["UsageExamples<br/>Line 66-132"]
    CTA["CTASection<br/>Line 13-116"]
    
    Highlights["ProductHighlights<br/>Line 3-31"]
    
    UICard["Card<br/>(ui/card.tsx)"]
    UIBadge["Badge<br/>(ui/badge.tsx)"]
    UIButton["Button<br/>(ui/button.tsx)"]
    UITabs["Tabs<br/>(ui/tabs.tsx)"]
    
    IndexPage --> Hero
    IndexPage --> Features
    IndexPage --> Comparison
    IndexPage --> Installation
    Installation --> Highlights
    IndexPage --> Usage
    IndexPage --> CTA
    
    Hero --> UICard
    Hero --> UIBadge
    Hero --> UIButton
    
    Features --> UICard
    Features --> UIBadge
    
    Comparison --> UICard
    Comparison --> UIBadge
    
    Installation --> UICard
    Installation --> UIBadge
    Installation --> UIButton
    Installation --> UITabs
    
    Usage --> UICard
    Usage --> UIBadge
    Usage --> UIButton
    
    CTA --> UIBadge
    CTA --> UIButton
```

### Marketing Component Features

Each marketing component follows a consistent pattern:

| Component | Primary Content | Key Features | Icon Library |
|-----------|----------------|--------------|--------------|
| `HeroSection` | Main value proposition, installation command | Terminal animation, gradient text, trust indicators (14.4k stars) | `Terminal`, `Star`, `GitFork`, `Zap` |
| `FeaturesSection` | Core capabilities (REPL, File ops, SubAgents, AI models) | 4 feature cards + 2 architecture features | `Code2`, `Terminal`, `FileText`, `Database`, `Globe` |
| `ComparisonSection` | Qwen Code vs Claude Code feature matrix | 4 categories with detailed feature comparison, status badges | `Check`, `X`, `Key`, `Terminal`, `Cloud` |
| `InstallationSection` | NPM and source installation tabs | Tabbed interface, copy buttons, ProductHighlights | `Download`, `GitBranch`, `CheckCircle` |
| `UsageExamples` | Real-world usage scenarios | 4 categories: Exploration, Development, Automation, Debugging | `Search`, `Code`, `Workflow`, `Bug` |
| `CTASection` | Call-to-action with feature highlights | Free request stats, GitHub star button, user metrics | `Terminal`, `Github`, `CheckCircle` |
| `ProductHighlights` | Key selling points | Free requests, no credit card, MIT license | `CheckCircle` |

For detailed component specifications, see [Marketing Components](#5.2).

**Sources:** [website/src/components/hero-section.tsx:1-125](), [website/src/components/features-section.tsx:1-142](), [website/src/components/comparison-section.tsx:1-400](), [website/src/components/installation-section.tsx:1-143]()

## Navigation Components

Navigation components handle site-wide navigation, language switching, and external links. The primary navigation is implemented through `CustomNavbar` which replicates Nextra's navbar styling while adding custom functionality.

### Navigation Component Architecture

```mermaid
graph TB
    CustomNavbar["CustomNavbar<br/>(custom-navbar.tsx:100-249)"]
    
    NavbarProps["NavbarProps Interface<br/>Lines 12-22"]
    
    Logo["Logo/Brand<br/>Lines 142-155"]
    ProjectLink["GitHub Link<br/>Lines 226-241"]
    DocumentLink["Documentation Link<br/>Lines 196-223"]
    
    LanguageDropdown["LanguageDropdown<br/>(language-dropdown.tsx:21-137)"]
    
    useGitHubStars["useGitHubStars Hook<br/>Lines 31-70"]
    getUserLanguage["getUserLanguage Function<br/>Lines 73-97"]
    
    Anchor["Anchor Component<br/>Lines 259-287"]
    
    CustomNavbar --> NavbarProps
    CustomNavbar --> Logo
    CustomNavbar --> ProjectLink
    CustomNavbar --> DocumentLink
    CustomNavbar --> LanguageDropdown
    CustomNavbar --> useGitHubStars
    CustomNavbar --> getUserLanguage
    CustomNavbar --> Anchor
    
    useGitHubStars -.->|"Fetches from"| GitHubAPI["GitHub API<br/>api.github.com/repos"]
    getUserLanguage -.->|"Detects from"| URLPath["URL pathname<br/>window.location"]
    
    LanguageDropdown -.->|"Uses"| NextRouter["Next.js useRouter<br/>usePathname"]
```

### CustomNavbar Component

The `CustomNavbar` ([website/src/components/custom-navbar.tsx:100-249]()) provides:

1. **Logo/Brand Display** - Configurable logo with link support
2. **GitHub Repository Link** - With live star count fetching via `useGitHubStars` hook
3. **Documentation Link** - Language-aware routing to documentation
4. **Language Dropdown** - Integrated language selector
5. **Responsive Layout** - Mobile and desktop navigation variants

**Key Props:**

```typescript
interface NavbarProps {
  logo?: React.ReactNode;
  logoLink?: boolean | string;
  projectLink?: string;
  projectIcon?: React.ReactNode;
  chatLink?: string;
  chatIcon?: React.ReactNode;
  className?: string;
  align?: "left" | "right";
  children?: React.ReactNode;
}
```

**GitHub Stars Hook:**

The `useGitHubStars` hook ([website/src/components/custom-navbar.tsx:31-70]()) fetches repository statistics:

```typescript
const { stars, loading } = useGitHubStars(projectLink);
// Fetches from: https://api.github.com/repos/${owner}/${repo}
// Returns: { stars: number | null, loading: boolean }
```

### LanguageDropdown Component

The `LanguageDropdown` ([website/src/components/language-dropdown.tsx:21-137]()) provides language switching functionality:

**Supported Languages:**

| Locale | Name | Flag |
|--------|------|------|
| `en` | English | 🇺🇸 |
| `zh` | 中文 | 🇨🇳 |
| `de` | Deutsch | 🇩🇪 |
| `fr` | Français | 🇫🇷 |
| `ru` | Русский | 🇷🇺 |
| `ja` | 日本語 | 🇯🇵 |

**Language Detection Logic:**

```typescript
// 1. Extract from URL path segments
const pathSegments = pathname.split("/").filter(Boolean);
if (supportedLanguages.includes(pathSegments[0])) {
  return pathSegments[0];
}

// 2. Fallback to browser language
const browserLang = navigator.language.toLowerCase();
if (browserLang.startsWith("zh")) return "zh";
// ... other language checks
return "en"; // default
```

**Language Switching:**

The component modifies the URL path to switch languages ([website/src/components/language-dropdown.tsx:59-79]()):

```typescript
// Replace language code in path
if (languages.some(lang => lang.locale === pathSegments[0])) {
  pathSegments[0] = newLang;
} else {
  pathSegments.unshift(newLang);
}
const newPath = "/" + pathSegments.join("/");
router.push(newPath);
```

For complete navigation component details, see [Navigation Components](#5.3).

**Sources:** [website/src/components/custom-navbar.tsx:1-288](), [website/src/components/language-dropdown.tsx:1-138]()

## Utility Components

### FontLoader Component

The `FontLoader` component ([website/src/components/font-loader.tsx:1-96]()) dynamically injects font definitions into the document head using a client-side `useEffect` hook. This approach enables environment-aware asset path resolution for GitHub Pages deployment.

**Component Implementation:**

```mermaid
graph LR
    FontLoader["FontLoader Component<br/>(useEffect)"]
    
    EnvCheck["Environment Check<br/>process.env.NODE_ENV"]
    PathPrefix["Font Path Prefix<br/>production: /qwen-code-docs<br/>development: ''"]
    
    FontFaces["Font Face Definitions"]
    
    Monoton["Monoton-Regular.ttf<br/>font-weight: normal"]
    OrbitronVar["Orbitron-VariableFont_wght.ttf<br/>font-weight: 400-900"]
    OrbitronStatic["Orbitron-{weight}.ttf<br/>Regular, Medium, SemiBold,<br/>Bold, ExtraBold, Black"]
    
    StyleElement["<style> Element<br/>id='dynamic-fonts'"]
    DocumentHead["document.head"]
    
    FontLoader --> EnvCheck
    EnvCheck --> PathPrefix
    PathPrefix --> FontFaces
    
    FontFaces --> Monoton
    FontFaces --> OrbitronVar
    FontFaces --> OrbitronStatic
    
    FontFaces --> StyleElement
    StyleElement --> DocumentHead
```

**Font Definitions:**

The component creates `@font-face` declarations for:

1. **Monoton Font** ([website/src/components/font-loader.tsx:12-19]())
   - Single weight: normal
   - Display typeface for branding

2. **Orbitron Variable Font** ([website/src/components/font-loader.tsx:21-28]())
   - Weight range: 400-900
   - Format: `truetype-variations`

3. **Orbitron Static Weights** ([website/src/components/font-loader.tsx:30-76]())
   - Regular (400), Medium (500), SemiBold (600)
   - Bold (700), ExtraBold (800), Black (900)
   - Fallbacks for browsers without variable font support

**Environment-Aware Path Resolution:**

```typescript
const isProduction = process.env.NODE_ENV === "production";
const fontPrefix = isProduction ? "/qwen-code-docs" : "";

// Example path: /qwen-code-docs/fonts/Monoton/Monoton-Regular.ttf (production)
//               /fonts/Monoton/Monoton-Regular.ttf (development)
```

**Component Lifecycle:**

The component uses `useEffect` with cleanup to manage the style element ([website/src/components/font-loader.tsx:86-91]()):

```typescript
return () => {
  const existingStyle = document.getElementById("dynamic-fonts");
  if (existingStyle) {
    existingStyle.remove();
  }
};
```

**Sources:** [website/src/components/font-loader.tsx:1-96]()

## Component Styling Integration

All components integrate with the global styling system defined in [website/src/styles/globals.css:1-260](). Key styling classes used across components include:

### Typography Classes

| Class | Purpose | Definition |
|-------|---------|------------|
| `.terminal-text` | Monospace code display | `font-family: "JetBrains Mono", "Fira Code"` |
| `.monoton-font` | Display font for branding | `font-family: "Monoton"` with letter-spacing |
| `.orbitron-font` | UI font | `font-family: "Orbitron"` with letter-spacing |
| `.code-font` | Inline code | Same as `.terminal-text` |

### Visual Effect Classes

| Class | Purpose | Usage |
|-------|---------|-------|
| `.gradient-text` | Purple gradient text | Used in headings (Hero, Features) |
| `.gradient-text-accent` | Orange gradient text | Used for "Claude Code" references |
| `.terminal-glow` | Purple text glow effect | Terminal-style emphasis |
| `.hero-gradient` | Hero section background | Subtle purple accent gradient |
| `.terminal-cursor` | Blinking cursor animation | Terminal prompt simulation |
| `.btn-primary-gradient` | Primary button gradient | Purple gradient with hover effects |

### Comparison Table Classes

| Class | Purpose | Location |
|-------|---------|----------|
| `.comparison-table` | Table container | Rounded corners, shadow |
| `.comparison-table-header` | Header row | Gradient background |
| `.comparison-table-row` | Data row | Hover effect on background |
| `.comparison-category-header` | Category headers | Bold with gradient |
| `.feature-badge-qwen` | Qwen feature badges | Purple gradient background |
| `.feature-badge-claude` | Claude feature badges | Orange gradient background |

**Sources:** [website/src/styles/globals.css:1-260]()

## Component Integration with Nextra

Components integrate with Nextra through several mechanisms:

### Nextra Component Usage

```mermaid
graph TB
    LanguageLayout["LanguageLayout Component"]
    
    NextraLayout["Layout<br/>(nextra-theme-docs)"]
    NextraNavbar["Navbar<br/>(nextra-theme-docs)"]
    NextraHead["Head<br/>(nextra/components)"]
    
    CustomNavbar["CustomNavbar<br/>(custom)"]
    LanguageDropdown["LanguageDropdown<br/>(custom)"]
    
    getPageMap["getPageMap<br/>(nextra/page-map)"]
    PageMap["pageMap Object<br/>(navigation structure)"]
    
    LanguageLayout --> NextraLayout
    LanguageLayout --> CustomNavbar
    LanguageLayout --> getPageMap
    
    CustomNavbar --> LanguageDropdown
    
    getPageMap --> PageMap
    PageMap --> NextraLayout
    
    RootLayout["RootLayout"] --> NextraHead
    
    NextraLayout -.->|"Provides context for"| Sidebar["Sidebar Navigation"]
    NextraLayout -.->|"Renders"| MDXContent["MDX Content"]
```

**Layout Integration:**

The `LanguageLayout` component ([translator/nextra-template/app/[lang]/layout.tsx:29-67]()) integrates Nextra's `Layout` component with custom navigation:

```typescript
const navbar = (
  <Navbar
    logo={<span>Your website</span>}
    projectLink='https://github.com/GraphScope/neug'
  >
    <LanguageDropdown currentLang={lang} />
  </Navbar>
);

return (
  <Layout
    navbar={navbar}
    footer={null}
    docsRepositoryBase='https://github.com/GraphScope/neug/blob/main/doc'
    i18n={i18n}
    sidebar={{ defaultMenuCollapseLevel: 1, autoCollapse: true }}
    pageMap={sourcePageMap}
    nextThemes={{ defaultTheme: "light" }}
  >
    {children}
  </Layout>
);
```

**Page Map Retrieval:**

```typescript
let sourcePageMap = await getPageMap(`/${lang}`);
// Returns navigation structure from _meta.ts files
```

**Head Configuration:**

The `RootLayout` ([website/app/layout.tsx:38-47]()) configures Nextra's `Head` component:

```typescript
<Head
  color={{
    hue: { dark: 248, light: 248 },
    saturation: { dark: 74, light: 74 }
  }}
/>
```

**Sources:** [translator/nextra-template/app/[lang]/layout.tsx:1-78](), [website/app/layout.tsx:1-57]()

## Component Composition Patterns

Components follow consistent composition patterns:

### Section Component Pattern

All marketing section components follow this structure:

1. **Outer `<section>`** - Background gradients, padding
2. **Container `<div>`** - Centered content with max-width
3. **Header Block** - Badge, heading, description
4. **Content Area** - Grid, cards, or custom layout
5. **UI Components** - Card, Badge, Button from Radix UI

**Example from HeroSection:**

```typescript
<section className='relative min-h-screen hero-gradient'>
  {/* Background effects */}
  <div className='container pt-24 mx-auto px-6'>
    <Badge>Your AI Coding Companion</Badge>
    <h1>A coding agent...</h1>
    <p>Subheading...</p>
    {/* Installation command card */}
    {/* Trust indicators */}
  </div>
</section>
```

### Card-Based Layout Pattern

Most content sections use a grid of `Card` components:

```typescript
<div className='grid md:grid-cols-2 gap-8'>
  {items.map((item, index) => (
    <Card key={index} className='p-8 bg-gradient-to-br...'>
      <div className='icon-container'>
        <item.icon className='w-6 h-6' />
      </div>
      <h3>{item.title}</h3>
      <p>{item.description}</p>
    </Card>
  ))}
</div>
```

### Icon-Based Visual System

All components use Lucide React icons for consistent visual language:

- **Navigation**: `BookOpen`, `Github`, `Star`
- **Features**: `Terminal`, `Code2`, `Database`, `Globe`
- **Actions**: `Download`, `Play`, `ArrowRight`, `Copy`
- **Status**: `Check`, `X`, `CheckCircle`
- **UI**: `ChevronDown`, `Search`, `Bug`, `Workflow`

**Sources:** [website/src/components/hero-section.tsx:1-125](), [website/src/components/features-section.tsx:1-142](), [website/src/components/comparison-section.tsx:1-400]()

## Component Dependencies

Components depend on the following external libraries:

| Package | Usage | Components |
|---------|-------|-----------|
| `next` | Routing, Link, Router | CustomNavbar, LanguageDropdown |
| `react` | Core React features | All components |
| `nextra-theme-docs` | Layout, Navbar | LanguageLayout |
| `nextra/components` | Head, Button | RootLayout, CustomNavbar |
| `nextra/page-map` | `getPageMap` function | LanguageLayout |
| `lucide-react` | Icon components | All marketing components |
| `@/components/ui/*` | Radix UI primitives | Card, Badge, Button, Tabs |
| `clsx` / `cn` | Conditional classNames | CustomNavbar, LanguageDropdown |

**UI Component Library:**

The `@/components/ui/*` directory contains Radix UI-based components:
- `button.tsx` - Button primitive
- `card.tsx` - Card container
- `badge.tsx` - Badge/label component
- `tabs.tsx` - Tabbed interface component

These are referenced via path alias `@/components/ui/` in component imports.

**Sources:** [website/src/components/hero-section.tsx:1-13](), [website/src/components/custom-navbar.tsx:1-9](), [website/src/components/installation-section.tsx:1-15]()

## MDX Component Integration

MDX components customize the rendering of documentation content. While the specific implementation files are not provided, the architecture includes:

- **CustomImg** - Environment-aware image path resolution (similar to FontLoader pattern)
- **Custom Code Blocks** - Syntax highlighting with Nextra integration
- **Wrapper Component** - Provides TOC and metadata context

These components are integrated through Nextra's MDX rendering pipeline and customize the default component mapping.

For complete MDX component details, see [MDX Components](#5.4).

**Sources:** Referenced in architecture diagrams, implementation details in child page.

---

