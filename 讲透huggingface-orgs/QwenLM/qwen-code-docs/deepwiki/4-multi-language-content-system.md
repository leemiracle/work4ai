<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code-docs · page 4 Multi-Language Content System · fetched 2026-11-18 -->

# Multi-Language Content System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translator/nextra-template/next.config.mjs](translator/nextra-template/next.config.mjs)
- [website/.env.example](website/.env.example)
- [website/app/[lang]/[[...mdxPath]]/index.css](website/app/[lang]/[[...mdxPath]]/index.css)
- [website/app/[lang]/[[...mdxPath]]/page.jsx](website/app/[lang]/[[...mdxPath]]/page.jsx)
- [website/app/[lang]/layout.tsx](website/app/[lang]/layout.tsx)
- [website/middleware.ts](website/middleware.ts)
- [website/next-env.d.ts](website/next-env.d.ts)
- [website/next.config.mjs](website/next.config.mjs)

</details>



## Purpose and Scope

This document describes the internationalization (i18n) architecture that enables the Qwen Code documentation website to serve content in 6 languages: English (en), Chinese (zh), German (de), French (fr), Russian (ru), and Japanese (ja). The system handles language detection, routing, content organization, MDX rendering, and static site generation for all language variants.

For information about styling and theme variables, see [Styling and Theming System](#3). For details on MDX component customization beyond language handling, see [MDX Components](#5.4). For the build and deployment process, see [Build and Deployment](#6).

---

## Language Routing Architecture

The multi-language routing system is built on Next.js App Router's dynamic route segments combined with Nextra's locale middleware. The core routing pattern uses `[lang]` as the first segment of all documentation URLs.

### URL Structure

All documentation pages follow the URL pattern: `/{lang}/[[...mdxPath]]`, where:
- `{lang}` is one of the 6 supported locale codes: `en`, `zh`, `de`, `fr`, `ru`, `ja`
- `[[...mdxPath]]` is an optional catch-all route for the documentation path

Example URLs:
- `/en/` - English homepage
- `/zh/cli/configuration/` - Chinese CLI configuration page
- `/de/tools/file-system/` - German file system tools page

### Route Configuration

The i18n configuration is defined in [website/next.config.mjs:19-22]():

```javascript
i18n: {
  locales: ["en", "zh", "de", "fr", "ru", "ja"],
  defaultLocale: "en",
}
```

The Nextra integration is configured with [website/next.config.mjs:9]():

```javascript
unstable_shouldAddLocaleToLinks: true
```

This ensures that Nextra automatically prefixes all internal links with the current locale.

**Sources:** [website/next.config.mjs:1-31]()

---

## Middleware Integration

The language routing relies on Nextra's built-in locale middleware, which is exported directly in [website/middleware.ts:1]():

```typescript
export { middleware } from 'nextra/locales'
```

### Middleware Behavior

The `nextra/locales` middleware:
1. Intercepts all incoming requests matching the configured pattern
2. Extracts the `lang` parameter from the URL
3. Sets up locale context for the request
4. Handles redirects for missing locale prefixes (redirects to default locale)

The middleware matcher configuration [website/middleware.ts:5-7]() excludes internal Next.js routes and static assets:

```typescript
matcher: [
  '/((?!api|_next/static|_next/image|favicon.ico|icon.svg|apple-icon.png|manifest|_pagefind).*)'
]
```

**Diagram: Language Routing Flow**

```mermaid
graph TD
    Request["Incoming HTTP Request<br/>/zh/cli/configuration"]
    Middleware["nextra/locales middleware<br/>website/middleware.ts"]
    ExtractLang["Extract lang parameter<br/>lang = 'zh'"]
    LanguageLayout["LanguageLayout component<br/>app/[lang]/layout.tsx"]
    GetPageMap["getPageMap function<br/>Fetch /zh navigation"]
    PageComponent["Page component<br/>app/[lang]/[[...mdxPath]]/page.jsx"]
    ImportPage["importPage function<br/>Load zh/cli/configuration.md"]
    Render["Render MDX with locale context"]
    
    Request --> Middleware
    Middleware --> ExtractLang
    ExtractLang --> LanguageLayout
    LanguageLayout --> GetPageMap
    LanguageLayout --> PageComponent
    PageComponent --> ImportPage
    ImportPage --> Render
```

**Sources:** [website/middleware.ts:1-8]()

---

## Content Organization

Documentation content is organized by language using a directory structure that mirrors the navigation hierarchy for each locale. While the physical directory structure is not shown in the provided files, the content organization is managed through the routing and page map system.

### Language-Specific Page Maps

The `LanguageLayout` component fetches language-specific navigation structure using the `getPageMap` function [website/app/[lang]/layout.tsx:21]():

```typescript
let sourcePageMap = await getPageMap(`/${lang}`);
```

This function returns a page map object containing:
- Navigation structure for the current language
- Page metadata (titles, descriptions)
- Routing information for all documentation pages
- Sidebar hierarchy

The page map is then passed to the Nextra `Layout` component [website/app/[lang]/layout.tsx:81]():

```typescript
<Layout
  pageMap={sourcePageMap}
  i18n={[
    { locale: "en", name: "English" },
    { locale: "zh", name: "中文" },
    { locale: "de", name: "Deutsch" },
    { locale: "fr", name: "Français" },
    { locale: "ru", name: "Русский" },
    { locale: "ja", name: "日本語" },
  ]}
>
```

### Content Directory Structure

Based on the configuration [website/next.config.mjs:8](), the content directory base path is set to root:

```javascript
contentDirBasePath: "/"
```

This means MDX files are organized as:
- `/content/en/**/*.md` - English content
- `/content/zh/**/*.md` - Chinese content
- `/content/de/**/*.md` - German content
- `/content/fr/**/*.md` - French content
- `/content/ru/**/*.md` - Russian content
- `/content/ja/**/*.md` - Japanese content

Each language directory contains:
- `index.md` - Language-specific homepage
- Subdirectories for documentation sections (cli, core, tools, examples)
- `_meta.ts` files defining navigation structure for each section

**Diagram: Content Organization and Resolution**

```mermaid
graph TB
    URLParam["URL Parameter<br/>lang = 'zh'"]
    GetPageMap["getPageMap('zh')<br/>nextra/page-map"]
    ContentDir["Content Directory<br/>/content/zh/"]
    MetaFiles["Navigation Metadata<br/>zh/_meta.ts files"]
    PageMap["Page Map Object<br/>Navigation structure"]
    
    MDXPath["mdxPath parameter<br/>['cli', 'configuration']"]
    ImportPage["importPage(mdxPath, lang)<br/>nextra/pages"]
    ResolvePath["Resolve to file path<br/>/content/zh/cli/configuration.md"]
    LoadMDX["Load and parse MDX file"]
    ExtractData["Extract metadata, toc, content"]
    
    URLParam --> GetPageMap
    GetPageMap --> ContentDir
    ContentDir --> MetaFiles
    MetaFiles --> PageMap
    
    MDXPath --> ImportPage
    URLParam --> ImportPage
    ImportPage --> ResolvePath
    ResolvePath --> LoadMDX
    LoadMDX --> ExtractData
```

**Sources:** [website/app/[lang]/layout.tsx:17-86](), [website/next.config.mjs:8]()

---

## Static Site Generation

The multi-language system pre-generates all pages at build time using Next.js's static site generation capabilities. This produces a fully static site with zero server-side rendering.

### generateStaticParams Function

The [website/app/[lang]/[[...mdxPath]]/page.jsx:5-15]() exports a `generateStaticParams` function that generates all possible route combinations:

```javascript
export const generateStaticParams = async () => {
  const originalGenerateParams = generateStaticParamsFor("mdxPath");
  const params = await originalGenerateParams();
  // Filter out image file paths
  return params.filter((param) => {
    const path = Array.isArray(param.mdxPath)
      ? param.mdxPath.join("/")
      : param.mdxPath || "";
    return !path.match(/\.(png|jpg|jpeg|gif|svg|ico|webp)$/i);
  });
};
```

This function:
1. Calls Nextra's `generateStaticParamsFor("mdxPath")` to enumerate all MDX files across all languages
2. Filters out image files to prevent them from being treated as pages
3. Returns an array of `{ lang, mdxPath }` objects for each page to be generated

The result is that Next.js generates a static HTML file for every documentation page in every language during the build process.

### Metadata Generation

The [website/app/[lang]/[[...mdxPath]]/page.jsx:18-22]() also exports a `generateMetadata` function for SEO:

```javascript
export async function generateMetadata(props) {
  const params = await props.params;
  const { metadata } = await importPage(params.mdxPath, params.lang);
  return metadata;
}
```

This extracts metadata (title, description, Open Graph tags) from the MDX frontmatter for each page, ensuring proper SEO for all language variants.

### Build Configuration

The static export is configured in [website/next.config.mjs:26-27]():

```javascript
output: "export",
trailingSlash: true,
```

This tells Next.js to:
- Generate a fully static site with no server-side rendering
- Add trailing slashes to all URLs for compatibility with static hosting

**Diagram: Static Generation Process**

```mermaid
graph LR
    BuildStart["npm run build"]
    GenerateParams["generateStaticParams()<br/>enumerate all pages"]
    
    subgraph "For each (lang, mdxPath)"
        ImportPage["importPage(mdxPath, lang)"]
        GenerateMeta["generateMetadata(props)"]
        RenderPage["Render React component tree"]
        OutputHTML["Output static HTML file"]
    end
    
    Pagefind["pagefind CLI<br/>Generate search index"]
    Deploy["Deploy to GitHub Pages"]
    
    BuildStart --> GenerateParams
    GenerateParams --> ImportPage
    ImportPage --> GenerateMeta
    GenerateMeta --> RenderPage
    RenderPage --> OutputHTML
    OutputHTML --> Pagefind
    Pagefind --> Deploy
```

**Sources:** [website/app/[lang]/[[...mdxPath]]/page.jsx:5-22](), [website/next.config.mjs:26-27]()

---

## Page Rendering Pipeline

The page rendering pipeline handles the transformation of MDX source files into rendered HTML pages with proper localization context.

### importPage Function

The core of the rendering pipeline is the `importPage` function from Nextra [website/app/[lang]/[[...mdxPath]]/page.jsx:29]():

```javascript
const result = await importPage(params.mdxPath, params.lang);
const { default: MDXContent, toc, metadata, sourceCode } = result;
```

This function:
1. Takes the `mdxPath` array (e.g., `['cli', 'configuration']`) and `lang` (e.g., `'zh'`)
2. Resolves the file path to the corresponding MDX file (e.g., `/content/zh/cli/configuration.md`)
3. Loads and compiles the MDX content
4. Extracts the frontmatter metadata
5. Generates the table of contents (TOC) from headings
6. Returns an object with:
   - `default`: The React component for the MDX content
   - `toc`: Array of heading objects for the table of contents
   - `metadata`: Page metadata from frontmatter
   - `sourceCode`: Raw MDX source code

### Wrapper Component Integration

The rendered MDX content is wrapped in a `Wrapper` component [website/app/[lang]/[[...mdxPath]]/page.jsx:25-36]():

```javascript
const Wrapper = getMDXComponents().wrapper;

const Page = async (props) => {
  const params = await props.params;
  const result = await importPage(params.mdxPath, params.lang);
  const { default: MDXContent, toc, metadata, sourceCode } = result;

  return (
    <Wrapper toc={toc} metadata={metadata} sourceCode={sourceCode}>
      <MDXContent {...props} params={params} />
    </Wrapper>
  );
};
```

The `Wrapper` component (defined in `mdx-components.tsx`, not shown in provided files) provides:
- Context for TOC rendering
- Metadata context for page title and description
- Source code context for "Edit this page" links
- MDX component overrides (images, code blocks, etc.)

**Diagram: Page Rendering Data Flow**

```mermaid
graph TD
    Props["Page props<br/>{params: {lang, mdxPath}}"]
    ImportPage["importPage(mdxPath, lang)<br/>nextra/pages"]
    
    subgraph "importPage Returns"
        MDXContent["MDXContent<br/>React component"]
        TOC["toc<br/>Table of contents array"]
        Metadata["metadata<br/>Frontmatter data"]
        SourceCode["sourceCode<br/>Raw MDX string"]
    end
    
    GetMDXComponents["getMDXComponents()<br/>mdx-components.tsx"]
    Wrapper["Wrapper component<br/>Layout + context provider"]
    Render["Final rendered page<br/>with navigation and content"]
    
    Props --> ImportPage
    ImportPage --> MDXContent
    ImportPage --> TOC
    ImportPage --> Metadata
    ImportPage --> SourceCode
    
    GetMDXComponents --> Wrapper
    MDXContent --> Wrapper
    TOC --> Wrapper
    Metadata --> Wrapper
    SourceCode --> Wrapper
    Wrapper --> Render
```

**Sources:** [website/app/[lang]/[[...mdxPath]]/page.jsx:1-39]()

---

## Language Layout Integration

The `LanguageLayout` component provides the outer shell for all documentation pages, integrating the Nextra theme with language-specific configuration.

### Layout Component Structure

The [website/app/[lang]/layout.tsx:17-86]() defines the `LanguageLayout` component:

```typescript
const LanguageLayout: FC<LayoutProps> = async ({ children, params }) => {
  const { lang } = await params;
  console.log("Language Layout - lang:", lang);

  let sourcePageMap = await getPageMap(`/${lang}`);
```

The component:
1. Extracts the `lang` parameter from the route
2. Fetches the language-specific page map using `getPageMap`
3. Configures the Nextra `Layout` component with localized settings
4. Renders children (the actual page content) within the layout

### Navbar Configuration

The layout includes a custom navbar [website/app/[lang]/layout.tsx:32-61]() with:
- Logo and branding
- GitHub project link
- `LanguageDropdown` component for language switching

```typescript
const navbar = (
  <Navbar
    logo={
      <>
        <span className='ms-2 select-none font-extrabold flex items-center'>
          <img src='...' alt='Qwen Code' width={32} height={32} />
          <span>Qwen</span>
          <span>Code</span>
        </span>
      </>
    }
    projectLink='https://github.com/QwenLM/qwen-code'
  >
    <LanguageDropdown currentLang={lang} />
  </Navbar>
);
```

### Layout Props Configuration

The Nextra `Layout` component is configured with [website/app/[lang]/layout.tsx:64-86]():

| Prop | Value | Purpose |
|------|-------|---------|
| `navbar` | Custom navbar component | Displays logo, GitHub link, and language selector |
| `footer` | `null` | Hides default footer |
| `docsRepositoryBase` | GitHub repo URL | Enables "Edit this page" links |
| `i18n` | Array of locale objects | Defines available languages with display names |
| `sidebar` | Configuration object | Sets default collapse level and auto-collapse behavior |
| `pageMap` | `sourcePageMap` | Language-specific navigation structure |
| `nextThemes` | `{ defaultTheme: "light" }` | Sets default theme |

**Sources:** [website/app/[lang]/layout.tsx:1-90]()

---

## Language Switching

The language switching system allows users to navigate between different language versions of the same page.

### LanguageDropdown Component

The `LanguageDropdown` component is rendered in the navbar [website/app/[lang]/layout.tsx:59]() and receives the current language:

```typescript
<LanguageDropdown currentLang={lang} />
```

While the component implementation is not shown in the provided files, it:
1. Displays the current language name
2. Shows a dropdown menu with all 6 available languages
3. Generates links to the current page in other languages
4. Uses the Nextra i18n configuration to construct proper URLs

### Available Languages

The complete list of supported languages is defined in [website/app/[lang]/layout.tsx:69-76]():

| Locale Code | Display Name | Language |
|------------|--------------|----------|
| `en` | English | English |
| `zh` | 中文 | Chinese (Simplified) |
| `de` | Deutsch | German |
| `fr` | Français | French |
| `ru` | Русский | Russian |
| `ja` | 日本語 | Japanese |

### Language Link Generation

When a user switches languages, the system:
1. Preserves the current page path (`mdxPath`)
2. Changes only the `lang` segment of the URL
3. Navigates to the equivalent page in the target language

For example, switching from English to Chinese on the CLI configuration page:
- From: `/en/cli/configuration`
- To: `/zh/cli/configuration`

This is enabled by the consistent content structure across all language directories.

**Diagram: Language Switching Flow**

```mermaid
graph LR
    CurrentPage["/en/cli/configuration<br/>Current Page"]
    LanguageDropdown["LanguageDropdown<br/>User clicks 'Chinese'"]
    ExtractPath["Extract mdxPath<br/>['cli', 'configuration']"]
    ConstructURL["Construct new URL<br/>/zh/cli/configuration"]
    Navigate["Navigate to new page"]
    LoadContent["Load Chinese MDX content"]
    RenderPage["Render page in Chinese"]
    
    CurrentPage --> LanguageDropdown
    LanguageDropdown --> ExtractPath
    ExtractPath --> ConstructURL
    ConstructURL --> Navigate
    Navigate --> LoadContent
    LoadContent --> RenderPage
```

**Sources:** [website/app/[lang]/layout.tsx:59](), [website/app/[lang]/layout.tsx:69-76]()

---

## Asset Prefix Configuration

The multi-language system integrates with the asset prefix configuration for GitHub Pages deployment.

### Environment-Aware Asset Prefix

The [website/next.config.mjs:12-18]() configures different asset prefixes for development and production:

```javascript
const isProduction = process.env.NODE_ENV === "production";
const assetPrefix = isProduction ? "/qwen-code-docs" : "";

export default withNextra({
  reactStrictMode: true,
  basePath: assetPrefix,
  assetPrefix: assetPrefix,
  // ...
});
```

This ensures:
- In development: Assets are served from root (`/`)
- In production: Assets are prefixed with `/qwen-code-docs` for GitHub Pages

### Language URL Integration

The language routing system automatically respects the configured `basePath`, so production URLs become:
- `https://qwenlm.github.io/qwen-code-docs/en/`
- `https://qwenlm.github.io/qwen-code-docs/zh/cli/configuration/`

The `unstable_shouldAddLocaleToLinks` option [website/next.config.mjs:9]() ensures that all internal links generated by Nextra include both the base path and the language prefix.

**Sources:** [website/next.config.mjs:1-31]()

---

## Summary Table: Multi-Language System Components

| Component | File Path | Role |
|-----------|-----------|------|
| **Middleware** | `website/middleware.ts` | Handles locale detection and routing |
| **Language Layout** | `website/app/[lang]/layout.tsx` | Provides language-specific page shell |
| **Dynamic Page** | `website/app/[lang]/[[...mdxPath]]/page.jsx` | Renders MDX content for specific language |
| **Static Params Generator** | `generateStaticParams` in page.jsx | Enumerates all pages for build |
| **Metadata Generator** | `generateMetadata` in page.jsx | Extracts SEO metadata per language |
| **Content Loader** | `importPage` from nextra/pages | Loads and parses MDX files |
| **Navigation Loader** | `getPageMap` from nextra/page-map | Fetches language-specific navigation |
| **Language Dropdown** | `src/components/language-dropdown` | Enables language switching |
| **I18n Config** | `next.config.mjs` i18n section | Defines supported locales |

This multi-language architecture enables the Qwen Code documentation to serve 6 languages from a single codebase, with full static site generation, proper SEO, and seamless language switching.

---

