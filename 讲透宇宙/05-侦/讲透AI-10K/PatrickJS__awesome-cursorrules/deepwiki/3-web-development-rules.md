<!-- source: DeepWiki mcp.deepwiki.com · repo PatrickJS/awesome-cursorrules · page 3 Web Development Rules · fetched 2026-11-19 -->

# Web Development Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules-new/nextjs.mdc](rules-new/nextjs.mdc)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules](rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md](rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md)
- [rules/nextjs-supabase-todo-app-cursorrules-prompt-file/.cursorrules](rules/nextjs-supabase-todo-app-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs-tailwind-typescript-apps-cursorrules-prompt/.cursorrules](rules/nextjs-tailwind-typescript-apps-cursorrules-prompt/.cursorrules)
- [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules](rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/README.md](rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/README.md)

</details>



This document provides an overview of the available `.cursorrules` files for web development frameworks and libraries within the awesome-cursorrules repository. It covers frontend frameworks, styling approaches, and full-stack integrations to help developers establish consistent practices when using Cursor AI for web development projects.

For language-specific programming guidelines, see [Language-Specific Rules](#7). For backend development details, see [Backend Development Rules](#5).

## Framework Coverage

The awesome-cursorrules repository contains `.cursorrules` files for numerous web development frameworks and technologies, with varying levels of coverage and specificity.

### Framework Ecosystem Diagram

```mermaid
flowchart TD
    A["Web Development Rules"] --> B["Frontend Frameworks"]
    A --> C["CSS & Styling"]
    A --> D["Full-Stack Solutions"]
    
    B --> B1["React/Next.js"]
    B --> B2["Vue/Nuxt"]
    B --> B3["Svelte/SvelteKit"]
    B --> B4["HTMX"]
    B --> B5["Angular"]
    B --> B6["Other Frameworks"]
    
    C --> C1["Tailwind CSS"]
    C --> C2["shadcn/ui"]
    C --> C3["Chakra UI"]
    C --> C4["Styled Components"]
    
    D --> D1["Next.js + Supabase"]
    D --> D2["HTMX + Django/Go"]
    D --> D3["Next.js + Vercel AI"]
```

Sources: [README.md:57-94]()

### Framework Rule Coverage

| Framework/Technology | Available Rule Files | Core Focus Areas |
|---------------------|-----------------|------------|
| Next.js | 15+ variants | App Router, Server Components, TypeScript |
| React | 5+ variants | Components, TypeScript, UI libraries |
| Vue/Nuxt | 3 variants | Composition API, TypeScript |
| Svelte/SvelteKit | 3 variants | Components, TypeScript, Tailwind |
| HTMX | 4 variants | Server integration, minimal JS |
| Angular | 2 variants | TypeScript, component patterns |
| Solid.js | 3 variants | Reactivity, TypeScript, Tailwind |

Sources: [README.md:57-94]()

## React and Next.js

Next.js is the most extensively covered web framework in the repository, with rules for various versions and configurations.

### Next.js Project Structure

```mermaid
flowchart TD
    A["Next.js Project"] --> B["app/"]
    A --> C["components/"]
    A --> D["lib/"]
    A --> E["public/"]
    
    B --> B1["(auth)/"]
    B --> B2["(dashboard)/"]
    B --> B3["api/"]
    B --> B4["layout.tsx"]
    B --> B5["page.tsx"]
    
    C --> C1["shared/"]
    C --> C2["features/"]
    C --> C3["ui/"]
    
    D --> D1["supabase/"]
    D --> D2["utils/"]
    D --> D3["hooks/"]
    D --> D4["constants/"]
```

Sources: [rules-new/nextjs.mdc:8-14](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:52-70]()

### Next.js Component Architecture

The `.cursorrules` for Next.js emphasize proper use of Server Components and Client Components:

```mermaid
flowchart TD
    A["Next.js Component Types"] --> B["Server Components"]
    A --> C["Client Components"]
    
    B --> B1["Default in App Router"]
    B --> B2["getData()"]
    B --> B3["generateMetadata()"]
    
    C --> C1["'use client' directive"]
    C --> C2["useState/useEffect"]
    C --> C3["onClick/eventHandlers"]
    
    B1 --> D1["No useState/useEffect"]
    B1 --> D2["Reduced JS Bundle"]
    
    C1 --> E1["<Suspense fallback={...}>"]
    C1 --> E2["<ErrorBoundary>"]
```

Sources: [rules-new/nextjs.mdc:15-22](), [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:53-63]()

### Next.js Best Practices

| Category | Recommendation | Rationale |
|----------|----------------|-----------|
| Components | Use Server Components by default | Reduces JS bundle size, improves performance |
| Data Fetching | Server Components for data fetching | Eliminates client-side waterfalls |
| State Management | Minimize client-side state | Improves performance and reduces complexity |
| Error Handling | Implement error boundaries | Prevents cascade failures in UI |
| Optimization | Dynamic loading for non-critical components | Improves initial load performance |
| Forms | Use Zod for validation | Type-safe form validation |
| Routing | Follow App Router conventions | Consistent navigation patterns |

Sources: [rules-new/nextjs.mdc:15-52](), [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:53-70]()

### Next.js 15 and React 19 Features

The newest `.cursorrules` include guidance for the latest Next.js 15 and React 19 features:

```mermaid
flowchart TD
    A["Next.js 15 + React 19"] --> B["useActionState"]
    A --> C["useFormStatus"]
    A --> D["Async Components"]
    A --> E["Vercel AI SDK"]
    
    B --> B1["Replaces useFormState"]
    B --> B2["Form action handling"]
    
    C --> C1["data property"]
    C --> C2["method property"] 
    C --> C3["action property"]
    
    D --> D1["await props.params"]
    D --> D2["await props.searchParams"]
    
    E --> E1["useChat()"]
    E --> E2["useCompletion()"]
```

Sources: [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:63-81]()

## Vue and Svelte

The repository includes `.cursorrules` files for Vue 3 (focusing on Composition API) and Svelte ecosystems.

### Vue 3 Composition API Patterns

```mermaid
flowchart TD
    A["Vue 3 Composition API"] --> B["setup()"]
    A --> C["Reactivity APIs"]
    A --> D["Lifecycle Hooks"]
    
    B --> B1["defineProps()"]
    B --> B2["defineEmits()"]
    
    C --> C1["ref()"]
    C --> C2["reactive()"]
    C --> C3["computed()"]
    
    D --> D1["onMounted()"]
    D --> D2["onUnmounted()"]
```

Sources: [README.md:90-94]()

### Svelte Patterns

The `.cursorrules` for Svelte cover both Svelte 4 and Svelte 5, highlighting key differences and best practices for:
- SvelteKit routing
- TypeScript integration
- Tailwind CSS usage
- RESTful API implementation

Sources: [README.md:87-91]()

## HTMX Integration

HTMX provides a lightweight alternative to JavaScript-heavy frameworks, with `.cursorrules` for integration with various backend technologies.

```mermaid
flowchart TD
    A["HTMX Patterns"] --> B["Core Attributes"]
    A --> C["Backend Integration"]
    A --> D["Event System"]
    
    B --> B1["hx-get"]
    B --> B2["hx-post"]
    B --> B3["hx-trigger"]
    B --> B4["hx-target"]
    
    C --> C1["Django"]
    C --> C2["Flask"]
    C --> C3["Go"]
    C --> C4["Go Fiber"]
    
    D --> D1["htmx:load"]
    D --> D2["htmx:afterSwap"]
```

Sources: [README.md:105-108]()

## CSS and Styling Approaches

### Tailwind CSS Integration

Tailwind CSS is the most widely supported styling approach in the `.cursorrules` files:

```mermaid
flowchart TD
    A["Tailwind CSS Patterns"] --> B["Utility Classes"]
    A --> C["Component Patterns"]
    A --> D["Responsive Design"]
    A --> E["Theme Customization"]
    
    B --> B1["spacing/sizing"]
    B --> B2["flex/grid"]
    B --> B3["colors/typography"]
    
    C --> C1["@apply directive"]
    C --> C2["component extraction"]
    
    D --> D1["sm:, md:, lg: prefixes"]
    D --> D2["mobile-first approach"]
    
    E --> E1["tailwind.config.js"]
    E --> E2["theme.extend"]
```

Sources: [README.md:136-143]()

### Component Libraries

| Library | Framework | Key Features |
|---------|-----------|-------------|
| shadcn/ui | Next.js | Unstyled components, Radix UI, copy-paste approach |
| Chakra UI | React | Styled components, theming system, accessibility |
| Styled Components | React | CSS-in-JS, dynamic styling, theming |

Sources: [README.md:143-144](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:32-39]()

## Full-Stack Solutions

### Next.js with Supabase

The repository contains comprehensive rules for Next.js + Supabase integration:

```mermaid
flowchart TD
    A["Next.js + Supabase"] --> B["createClient()"]
    A --> C["Database Operations"]
    A --> D["Storage Operations"]
    A --> E["Realtime Subscriptions"]
    
    B --> B1["supabaseClient"]
    B --> B2["createClientComponentClient()"]
    B --> B3["createServerComponentClient()"]
    
    C --> C1["from().select()"]
    C --> C2["from().insert()"]
    C --> C3["from().update()"]
    
    D --> D1["storage.from()"]
    D --> D2["upload()"]
    D --> D3["download()"]
    
    E --> E1["channel()"]
    E --> E2["on()"]
    E --> E3["subscribe()"]
```

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:44-51](), [README.md:69]()

### Next.js with Vercel AI SDK

```mermaid
flowchart TD
    A["Next.js + Vercel AI"] --> B["Client Hooks"]
    A --> C["API Routes"]
    A --> D["UI Components"]
    
    B --> B1["useChat()"]
    B --> B2["useCompletion()"]
    B --> B3["useAssistant()"]
    
    C --> C1["OpenAIStream"]
    C --> C2["AnthropicStream"]
    C --> C3["StreamingTextResponse"]
    
    D --> D1["<Message>"]
    D --> D2["<ChatInput>"]
    D --> D3["<ChatMessageBubble>"]
```

Sources: [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/README.md:22-39]()

## Code Quality and Best Practices

The `.cursorrules` files emphasize consistent coding standards across web development projects:

```mermaid
flowchart TD
    A["Web Dev Best Practices"] --> B["Code Structure"]
    A --> C["Performance"]
    A --> D["Type Safety"]
    A --> E["Accessibility"]
    
    B --> B1["150-line file limit"]
    B --> B2["functional programming"]
    B --> B3["semantic naming"]
    
    C --> C1["Server Components"]
    C --> C2["image optimization"]
    C --> C3["code splitting"]
    
    D --> D1["TypeScript throughout"]
    D --> D2["proper interfaces"]
    D --> D3["Zod validation"]
    
    E --> E1["ARIA attributes"]
    E --> E2["keyboard navigation"]
    E --> E3["color contrast"]
```

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:3-15](), [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:29-52]()

### Performance Optimization Principles

| Category | Techniques | Implementation |
|----------|------------|----------------|
| Loading Speed | Code splitting, lazy loading | `import dynamic from 'next/dynamic'` |
| Rendering | Server Components, static generation | Default RSC, `generateStaticParams()` |
| Assets | Image optimization, font loading | `next/image`, `next/font` |
| Metrics | Core Web Vitals monitoring | LCP, CLS, FID optimization |

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:15](), [rules-new/nextjs.mdc:23-29]()

## Project Documentation and Organization

Some `.cursorrules` files recommend structured project documentation approaches:

```mermaid
flowchart TD
    A["ProjectDocs/"] --> B["Build_Notes/"]
    A --> C["contexts/"]
    
    B --> B1["active/"]
    B --> B2["completed/"]
    B --> B3["archived/"]
    
    C --> C1["projectContext.md"]
    C --> C2["appFlow.md"]
    C --> C3["authFlow.md"]
    
    B1 --> D1["task-title_phase-1_group-name.md"]
    D1 --> E1["Task Objective"]
    D1 --> E2["Current State"]
    D1 --> E3["Future State"]
    D1 --> E4["Implementation Plan"]
```

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:11-25](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:17-31](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:50-64]()

## Implementation Steps

To implement a `.cursorrules` file for your web development project:

1. **Select appropriate rule file:**
   - Find a rule file matching your framework and technology stack
   - For Next.js projects, consider version-specific rules (e.g., Next.js 15)
   - Consider additional integrations (Supabase, Vercel AI, etc.)

2. **Install the rule file:**
   - Copy the chosen `.cursorrules` file to your project root
   - Alternatively, use the VS Code extension method described in [README.md:243-249]()

3. **Adapt project structure:**
   - Reorganize files to match recommended structure if needed
   - Set up proper component organization (shared, features, UI)
   - Implement recommended folder naming conventions

4. **Follow coding conventions:**
   - Apply TypeScript best practices
   - Adopt recommended component patterns
   - Implement proper error handling and state management

Sources: [README.md:233-249](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:72-97]()

## Integrating Multiple Rule Sets

For complex web development projects that span multiple technologies, you may need to combine multiple `.cursorrules` files:

```mermaid
flowchart TD
    A["Multi-Technology Project"] --> B["Core Framework Rule"]
    A --> C["Styling Rule"]
    A --> D["Backend Integration Rule"]
    A --> E["Custom Project Rules"]
    
    B --> B1["nextjs15-react19..."]
    B --> B2["vue3-composition-api..."]
    
    C --> C1["tailwind..."]
    C --> C2["shadcn-ui..."]
    
    D --> D1["supabase..."]
    D --> D2["vercel-ai..."]
    
    E --> E1["Custom .cursorrules"]
```

When integrating multiple rule sets:
1. Start with the core framework rule
2. Extract relevant sections from other rules
3. Create a custom `.cursorrules` file that combines these elements
4. Ensure consistency across patterns and recommendations

Sources: [README.md:249-266]()

This wiki page provides a comprehensive overview of web development rules available in the awesome-cursorrules repository, focusing on technical patterns and best practices for different frameworks and technologies.

---

