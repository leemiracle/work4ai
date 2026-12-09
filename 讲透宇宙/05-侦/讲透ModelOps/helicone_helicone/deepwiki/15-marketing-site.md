<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 15 Marketing Site · fetched 2026-11-28 -->

# Marketing Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bifrost/.gitignore](bifrost/.gitignore)
- [bifrost/app/blog/[file-path]/page.tsx](bifrost/app/blog/[file-path]/page.tsx)
- [bifrost/app/blog/blogs/crewai-vs-autogen/metadata.json](bifrost/app/blog/blogs/crewai-vs-autogen/metadata.json)
- [bifrost/app/blog/blogs/crewai-vs-autogen/src.mdx](bifrost/app/blog/blogs/crewai-vs-autogen/src.mdx)
- [bifrost/app/blog/page.tsx](bifrost/app/blog/page.tsx)
- [bifrost/app/globals.css](bifrost/app/globals.css)
- [bifrost/app/layout.tsx](bifrost/app/layout.tsx)
- [bifrost/app/page.tsx](bifrost/app/page.tsx)
- [bifrost/app/rss/changelog.xml/route.ts](bifrost/app/rss/changelog.xml/route.ts)
- [bifrost/components/home/CTA.tsx](bifrost/components/home/CTA.tsx)
- [bifrost/components/home/FAQ.tsx](bifrost/components/home/FAQ.tsx)
- [bifrost/components/home/Hero.tsx](bifrost/components/home/Hero.tsx)
- [bifrost/components/home/LogoBox.tsx](bifrost/components/home/LogoBox.tsx)
- [bifrost/components/home/Prototype.tsx](bifrost/components/home/Prototype.tsx)
- [bifrost/components/home/Quote.tsx](bifrost/components/home/Quote.tsx)
- [bifrost/components/home/Quote3.tsx](bifrost/components/home/Quote3.tsx)
- [bifrost/components/layout/navbar.tsx](bifrost/components/layout/navbar.tsx)
- [bifrost/components/templates/blog/getMetaData.ts](bifrost/components/templates/blog/getMetaData.ts)
- [bifrost/components/ui/badge.tsx](bifrost/components/ui/badge.tsx)
- [bifrost/components/ui/navigation-menu.tsx](bifrost/components/ui/navigation-menu.tsx)
- [bifrost/components/ui/separator.tsx](bifrost/components/ui/separator.tsx)
- [bifrost/next.config.mjs](bifrost/next.config.mjs)
- [bifrost/package.json](bifrost/package.json)
- [bifrost/public/icon.ico](bifrost/public/icon.ico)
- [bifrost/public/sitemap-0.xml](bifrost/public/sitemap-0.xml)
- [bifrost/public/static/blog/crewai-vs-autogen.webp](bifrost/public/static/blog/crewai-vs-autogen.webp)
- [bifrost/public/static/home/mobile/dashboard_with_sidebar.webp](bifrost/public/static/home/mobile/dashboard_with_sidebar.webp)

</details>



The Marketing Site is the public-facing website for Helicone, built as a Next.js application codenamed "Bifrost". It serves as the primary entry point for prospective users, providing product information, documentation links, pricing details, and a comprehensive blog system. The site focuses on user acquisition and education about Helicone's LLM observability platform.

For information about the main application dashboard and user interface, see [Web Frontend](#5). For details about API documentation and integration guides, see [Gateway Integration](#12).

## Architecture Overview

The marketing site is a static-first Next.js application with server-side rendering capabilities for SEO optimization. It uses a component-based architecture with dynamic content loading and MDX-based blog management.

### Site Structure Diagram

```mermaid
graph TB
    subgraph "bifrost/"
        Layout["app/layout.tsx<br/>Root Layout"]
        Homepage["app/page.tsx<br/>Homepage"]
        BlogIndex["app/blog/page.tsx<br/>Blog Index"]
        BlogPost["app/blog/[file-path]/page.tsx<br/>Individual Posts"]
        
        subgraph "components/"
            Navbar["layout/navbar.tsx<br/>Navigation"]
            HomeComponents["home/*<br/>Hero, CTA, FAQ, etc."]
            BlogComponents["blog/*<br/>Blog UI Components"]
        end
        
        subgraph "Static Content"
            BlogContent["app/blog/blogs/*/src.mdx<br/>Blog Post Content"]
            Metadata["app/blog/blogs/*/metadata.json<br/>Post Metadata"]
            Assets["public/static/*<br/>Images & Assets"]
        end
    end
    
    Layout --> Homepage
    Layout --> BlogIndex
    Layout --> BlogPost
    Layout --> Navbar
    Homepage --> HomeComponents
    BlogIndex --> BlogComponents
    BlogPost --> BlogContent
    BlogPost --> Metadata
```

Sources: [bifrost/app/layout.tsx:1-116](), [bifrost/app/page.tsx:1-107](), [bifrost/app/blog/page.tsx:1-894](), [bifrost/app/blog/[file-path]/page.tsx:1-204]()

### Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | Next.js 14.2.25 | Static site generation with SSR |
| Styling | Tailwind CSS | Utility-first CSS framework |
| Content | MDX | Markdown with React components |
| UI Components | Radix UI + shadcn/ui | Accessible component library |
| Icons | Lucide React | Icon system |
| Analytics | Vercel Analytics + PostHog | User tracking and insights |

Sources: [bifrost/package.json:1-82](), [bifrost/next.config.mjs:1-128]()

## Core Components

### Navigation System

The `navbar.tsx` component provides the primary navigation structure with responsive design and feature-rich dropdown menus.

```mermaid
graph LR
    Navbar["NavBar Component"]
    
    subgraph "Desktop Navigation"
        DesktopNav["NavigationMenu"]
        DocsLink["Docs Link"]
        PricingLink["Pricing Link"]
        ResourcesDropdown["Resources Dropdown"]
        ToolsDropdown["Tools Dropdown"]
        CareersLink["Careers Link"]
    end
    
    subgraph "Mobile Navigation"
        MobileNav["MobileNav"]
        MobileHeader["MobileHeader"]
        MobileMenu["Mobile Menu"]
    end
    
    subgraph "Resource Links"
        CustomerStories["Customer Stories"]
        Changelog["Changelog"]
        BlogLink["Blog"]
    end
    
    subgraph "Tool Links"
        OpenStats["Open Stats"]
        ModelComparison["Model Comparison"]
        ProviderStatus["Provider Status"]
        CostCalculator["LLM Cost Calculator"]
    end
    
    Navbar --> DesktopNav
    Navbar --> MobileNav
    ResourcesDropdown --> CustomerStories
    ResourcesDropdown --> Changelog
    ResourcesDropdown --> BlogLink
    ToolsDropdown --> OpenStats
    ToolsDropdown --> ModelComparison
    ToolsDropdown --> ProviderStatus
    ToolsDropdown --> CostCalculator
```

Sources: [bifrost/components/layout/navbar.tsx:1-564]()

### Homepage Components

The homepage is composed of multiple lazy-loaded sections for optimal performance:

| Component | File | Purpose |
|-----------|------|---------|
| `Hero` | `components/home/Hero.tsx` | Main value proposition and CTA |
| `Prototype` | `components/home/Prototype.tsx` | Interactive dashboard preview |
| `Companies` | Dynamic import | Customer logos |
| `Quote` | `components/home/Quote.tsx` | Customer testimonials |
| `BigDashboard` | Dynamic import | Product demonstration |
| `FAQ` | `components/home/FAQ.tsx` | Common questions |
| `CTA` | `components/home/CTA.tsx` | Final conversion section |

Sources: [bifrost/app/page.tsx:31-107](), [bifrost/components/home/Hero.tsx:1-116](), [bifrost/components/home/Prototype.tsx:1-306]()

## Blog System

### Content Management Architecture

The blog system uses a hybrid approach combining static MDX files with JSON metadata for flexible content management.

```mermaid
graph TB
    subgraph "Blog Content Structure"
        BlogPage["blog/page.tsx<br/>Blog Index"]
        BlogPost["blog/[file-path]/page.tsx<br/>Post Renderer"]
        
        subgraph "Content Storage"
            BlogFolder["blogs/{post-name}/"]
            SrcMDX["src.mdx<br/>Post Content"]
            MetadataJSON["metadata.json<br/>Post Metadata"]
        end
        
        subgraph "Content Processing"
            GetMetadata["getMetaData.ts<br/>Metadata Parser"]
            MDXRenderer["mdxRenderer<br/>Content Renderer"]
            BlogFilter["BlogFilter<br/>Category Filtering"]
        end
        
        subgraph "Blog Types"
            DynamicEntry["Dynamic Entries<br/>From File System"]
            ManualEntry["Manual Entries<br/>External Links"]
        end
    end
    
    BlogPage --> GetMetadata
    BlogPage --> BlogFilter
    BlogPost --> GetMetadata
    BlogPost --> MDXRenderer
    GetMetadata --> BlogFolder
    BlogFolder --> SrcMDX
    BlogFolder --> MetadataJSON
    BlogPage --> DynamicEntry
    BlogPage --> ManualEntry
```

Sources: [bifrost/app/blog/page.tsx:221-796](), [bifrost/app/blog/[file-path]/page.tsx:1-204](), [bifrost/components/templates/blog/getMetaData.ts:1-57]()

### Blog Metadata Schema

Each blog post includes structured metadata for categorization and display:

```typescript
interface BlogStructureMetaData {
  title: string;
  description: string;
  images?: string;
  time?: string;
  date?: string;
  author?: string;
  authors?: string[];
  badge?: string;
}
```

Example metadata from a blog post:

Sources: [bifrost/components/templates/blog/getMetaData.ts:4-16](), [bifrost/app/blog/blogs/crewai-vs-autogen/metadata.json:1-11]()

### Content Rendering Pipeline

The blog system processes content through multiple stages:

1. **Metadata Loading**: `getMetadata()` function loads JSON metadata
2. **MDX Compilation**: Content is processed with remark/rehype plugins
3. **Component Rendering**: Custom components are embedded in posts
4. **SEO Optimization**: Dynamic metadata generation for search engines

| Processing Stage | Technology | Configuration |
|------------------|------------|---------------|
| Markdown Parsing | remark-gfm | GitHub Flavored Markdown |
| Table of Contents | remark-toc | Automated heading extraction |
| Syntax Highlighting | rehype-highlight | Code block styling |
| Link Processing | rehype-autolink-headings | Automatic anchor links |

Sources: [bifrost/next.config.mjs:116-126](), [bifrost/app/blog/[file-path]/page.tsx:36-47]()

## Static Asset Management

### Image Optimization

The site uses Next.js Image component with optimized loading strategies:

- **Priority Loading**: Hero images and above-the-fold content
- **Lazy Loading**: Below-the-fold images with intersection observer
- **Responsive Images**: Multiple breakpoint support
- **Format Optimization**: WebP with fallbacks

### Content Delivery

| Asset Type | Location | Optimization |
|------------|----------|-------------|
| Blog Images | `/static/blog/` | WebP format, responsive sizes |
| Home Assets | `/static/home/` | Preloaded critical images |
| Icons | `/static/` | SVG format for scalability |
| Logos | `/static/` | Multiple sizes, WebP format |

Sources: [bifrost/app/layout.tsx:63-76](), [bifrost/components/home/Prototype.tsx:55-64]()

## SEO and Performance

### Metadata Configuration

The site implements comprehensive SEO through Next.js metadata API:

```typescript
export const metadata: Metadata = {
  title: "Helicone / LLM-Observability for Developers",
  description: "The open-source platform for logging, monitoring, and debugging.",
  openGraph: {
    type: "website",
    siteName: "Helicone.ai",
    url: "https://www.helicone.ai",
    // ... additional metadata
  }
}
```

### Performance Optimizations

- **Component Code Splitting**: Dynamic imports for non-critical components
- **Image Preloading**: Critical path images preloaded in document head
- **Bundle Optimization**: SWC minification and package optimization
- **Lazy Loading**: Intersection observer-based component loading

Sources: [bifrost/app/layout.tsx:18-38](), [bifrost/app/page.tsx:9-29](), [bifrost/next.config.mjs:108-113]()

## RSS and Content Syndication

The site provides RSS feeds for content syndication:

### RSS Feed Generation

```mermaid
graph LR
    RSSRoute["rss/changelog.xml/route.ts"]
    ChangelogFolder["changelog/changes/"]
    MDXContent["MDX Source Files"]
    Metadata["Metadata JSON"]
    RSSFeed["Generated RSS XML"]
    
    RSSRoute --> ChangelogFolder
    ChangelogFolder --> MDXContent
    ChangelogFolder --> Metadata
    RSSRoute --> RSSFeed
```

The RSS system processes changelog entries and blog posts into standardized XML feeds with proper content encoding and metadata.

Sources: [bifrost/app/rss/changelog.xml/route.ts:1-103]()

## Development and Deployment

### Build Configuration

The Next.js configuration supports:

- **MDX Processing**: Integrated MDX compilation with plugins
- **Image Domains**: Whitelisted external image sources
- **Redirects**: Legacy URL redirections for SEO preservation
- **Headers**: CORS configuration for RSS feeds

### Content Management Workflow

1. **Content Creation**: Authors create MDX files with accompanying metadata
2. **Local Development**: Hot reloading with `next dev -p 3002`
3. **Build Process**: Static generation with `next build`
4. **Sitemap Generation**: Automated sitemap creation via `next-sitemap`

Sources: [bifrost/next.config.mjs:1-128](), [bifrost/package.json:5-11](), [bifrost/public/sitemap-0.xml:1-50]()