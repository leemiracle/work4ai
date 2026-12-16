<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 10 Full-Stack App Frameworks · fetched 2026-11-19 -->

# Full-Stack App Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/next/package.json](packages/next/package.json)

</details>



This section provides an overview of how `json-render` integrates with full-stack application frameworks to generate entire applications from JSON specifications. It covers integrations with Next.js, TanStack Start, and Model Context Protocol (MCP) apps, which enable the creation of multi-page applications with routing, server-side rendering, and dynamic content.

These integrations allow AI-generated or statically defined JSON specs to be transformed into fully functional web applications, leveraging the strengths of each framework while maintaining the declarative nature of `json-render`.

Sources: [packages/next/package.json:5-18]()

## createNextApp and Routing

The `@json-render/next` package extends the core `json-render` capabilities to support full-scale Next.js application architectures. It allows developers to define multi-page applications using JSON specifications that include routing, server-side rendering (SSR), dynamic metadata, and layouts [packages/next/package.json:5-18]().

The `createNextApp` utility is the primary entry point for building Next.js applications. It processes a `NextAppSpec` which defines the entire site structure, including static and dynamic routes. This utility handles the mapping of URL paths to specific UI specifications and manages the `[[...slug]]` catch-all pattern, which is common in CMS-like or AI-generated site architectures. It generates the necessary App Router exports like `generateMetadata`, `generateStaticParams`, and the Page components [packages/next/package.json:5-18]().

For details, see [createNextApp and Routing](#10.1).

Sources: [packages/next/package.json:5-18]()

## Next.js Components and Providers

To maintain reactivity and state across page transitions within a Next.js application, `@json-render/next` provides a `NextAppProvider`. This provider integrates with the `@json-render/react` state management system while respecting Next.js's navigation lifecycle. It includes specialized components like `NextErrorBoundary`, `NextLoading`, and `NextNotFound` to handle standard Next.js lifecycle events within the JSON-driven UI [packages/next/package.json:5-18]().

### Next.js App Architecture
```mermaid
graph TD
    A["NextAppSpec"] --> B["createNextApp"]
    B --> C["getPageData"]
    B --> D["generateMetadata"]
    B --> E["generateStaticParams"]
    C --> F["PageRenderer"]
    F --> G["NextAppProvider"]
    G --> H["NextErrorBoundary"]
    G --> I["NextLoading"]
    G --> J["NextNotFound"]
    G --> K["Link"]
```
Sources: [packages/next/package.json:5-18]()

For details, see [Next.js Components and Providers](#10.2).

Sources: [packages/next/package.json:5-18]()

## @json-render/tanstack-start

The `@json-render/tanstack-start` package provides a renderer for TanStack Start, enabling the definition of full JSON-defined applications with routes, layouts, head metadata, SSR loaders, prerender paths, and client navigation [packages/tanstack-start/README.md:3-5]().

It allows you to define a `StartAppSpec` that includes application metadata, routes, layouts, and initial state. The `createStartApp` function on the server generates helpers like `getPageData`, `getHead`, and `getStaticPaths` to integrate with TanStack Router's file-based routing system [apps/web/app/(main)/docs/api/tanstack-start/page.mdx:55-67](). On the client, the `PageRenderer` component is used to render the matched route's content, and `StartAppProvider` manages the application's registry and handlers [packages/tanstack-start/README.md:169-175]().

### TanStack Start App Generation Flow
```mermaid
graph TD
    A["StartAppSpec"] --> B["createStartApp"]
    B --> C["getPageData"]
    B --> D["getHead"]
    B --> E["getStaticPaths"]
    C --> F["src/routes/$.tsx"]
    D --> F
    F --> G["PageRenderer"]
    G --> H["StartAppProvider"]
    H --> I["Registry"]
    H --> J["Handlers"]
```
Sources: [packages/tanstack-start/README.md:3-5](), [apps/web/app/(main)/docs/api/tanstack-start/page.mdx:55-67](), [packages/tanstack-start/README.md:169-175]()

For details, see [@json-render/tanstack-start](#10.3).

Sources: [packages/tanstack-start/README.md:3-5](), [apps/web/app/(main)/docs/api/tanstack-start/page.mdx:55-67](), [packages/tanstack-start/README.md:169-175]()

## @json-render/mcp — MCP Apps

The `@json-render/mcp` package integrates `json-render` with the Model Context Protocol (MCP), enabling the generation and deployment of full applications to AI platforms like Claude, ChatGPT, Cursor, and VS Code. This integration focuses on building HTML applications from `json-render` specs that can be served and interacted with within these AI environments.

It involves utilities like `buildAppHtml` and `build-app-html-entry.ts` for compiling the application into a deployable HTML format, and mechanisms for `stdio` server integration to facilitate communication between the AI model and the generated application. This allows for AI-driven UI generation and interaction within a constrained, protocol-driven environment.

For details, see [@json-render/mcp — MCP Apps](#10.4).

Sources: [packages/next/package.json:5-18]()

---

