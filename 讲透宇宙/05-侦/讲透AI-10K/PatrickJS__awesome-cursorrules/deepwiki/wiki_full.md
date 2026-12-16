# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)

</details>



This document provides a comprehensive introduction to the "awesome-cursorrules" repository, which serves as a curated collection of `.cursorrules` files designed to enhance AI-assisted development with Cursor AI. These files allow developers to define custom rules and guidelines for Cursor AI to follow when generating code, ensuring more consistent, project-specific, and higher quality code suggestions.

For details on getting started with `.cursorrules` files, see [Getting Started](#2). For specific framework implementations, refer to the relevant sections under [Web Development Rules](#3), [Mobile Development Rules](#4), or [Backend Development Rules](#5).

## What is a .cursorrules File?

A `.cursorrules` file is a configuration file placed in the root directory of a project that provides guidance to Cursor AI when generating code. These files help tailor the AI's behavior to follow specific coding standards, best practices, and architectural patterns relevant to the project.

Key benefits of using `.cursorrules` files include:

- Customized AI assistance that aligns with project requirements
- Consistent code generation that follows established patterns
- Context-aware suggestions informed by project structure
- Improved developer productivity with more accurate code generation
- Team alignment through standardized AI assistance
- Project-specific knowledge integration

Sources: [README.md:11-29]()

## Repository Structure

The awesome-cursorrules repository is organized into a collection of specialized rule files covering various programming languages, frameworks, and development scenarios.

```mermaid
flowchart TB
    subgraph "awesome-cursorrules Repository"
        RepoRoot["Repository Root"]
        Rules["rules/"]
        RulesNew["rules-new/"]
        ReadmeFile["README.md"]
        
        RepoRoot --- Rules
        RepoRoot --- RulesNew
        RepoRoot --- ReadmeFile
        
        Rules --- LangRules["Language-specific Rules"]
        Rules --- FrameworkRules["Framework-specific Rules"]
        Rules --- WorkflowRules["Workflow Rules"]
        Rules --- ToolRules["Tool-specific Rules"]
        
        LangRules --- Cpp["C++ Programming Guidelines"]
        LangRules --- TypeScript["TypeScript (Clasp)"]
        LangRules --- Solidity["Solidity (Foundry)"]
        
        FrameworkRules --- NextJs["Next.js Frameworks"]
        FrameworkRules --- Android["Android (Jetpack Compose)"]
        FrameworkRules --- Vue["Vue (Composition API)"]
        
        WorkflowRules --- GitCommit["Git Commit Messages"]
    end
```

Sources: [README.md:31-49]()

## Core Concept: The .cursorrules System

The `.cursorrules` system creates a bridge between human developers and AI code generation, providing structured guidelines for Cursor AI to follow when generating code. This system enables developers to maintain control over AI-generated code while leveraging the efficiency and capabilities of AI assistance.

```mermaid
sequenceDiagram
    participant Developer
    participant CursorRulesFile as ".cursorrules file"
    participant CursorAI as "Cursor AI"
    participant GeneratedCode as "Generated Code"
    
    Developer->>CursorRulesFile: Creates and places in project root
    CursorRulesFile->>CursorAI: Configures behavior
    Developer->>CursorAI: Requests code generation
    CursorAI->>CursorRulesFile: Reads rules
    CursorAI->>GeneratedCode: Generates code following rules
    GeneratedCode->>Developer: Used by
    
    note over CursorRulesFile: Contains:<br/>- Technology stack definition<br/>- Coding standards<br/>- Project structure<br/>- Best practices<br/>- Framework-specific patterns
```

Sources: [README.md:11-29](), [README.md:235-249]()

## Technology Coverage

The repository provides `.cursorrules` files across a wide range of technologies, frameworks, and programming languages, with varying degrees of coverage and specialization.

```mermaid
graph TD
    subgraph "Technology Categories"
        Frontend["Frontend Frameworks and Libraries"]
        Backend["Backend and Full-Stack"]
        Mobile["Mobile Development"]
        CSS["CSS and Styling"]
        State["State Management"]
        Database["Database and API"]
        Testing["Testing"]
        Hosting["Hosting and Deployments"]
        Build["Build Tools and Development"]
        Lang["Language-Specific"]
    end
    
    Frontend --- React["React/Next.js"]
    Frontend --- Angular["Angular"]
    Frontend --- Vue["Vue/Nuxt"]
    Frontend --- Svelte["Svelte/SvelteKit"]
    Frontend --- Solid["Solid.js"]
    Frontend --- Qwik["Qwik"]
    
    Backend --- Node["Node.js"]
    Backend --- Python["Python (FastAPI/Django)"]
    Backend --- Laravel["Laravel"]
    Backend --- Go["Go"]
    Backend --- Elixir["Elixir"]
    
    Mobile --- ReactNative["React Native"]
    Mobile --- Flutter["Flutter"]
    Mobile --- AndroidJetpack["Android (Jetpack Compose)"]
    Mobile --- SwiftUI["SwiftUI"]
    
    Lang --- TypeScript["TypeScript"]
    Lang --- JavaScript["JavaScript"]
    Lang --- Cpp["C++"]
    Lang --- Solidity["Solidity"]
    Lang --- Python2["Python"]
```

Sources: [README.md:56-213]()

## Installation and Usage

Using `.cursorrules` files from the awesome-cursorrules repository is straightforward and requires minimal setup.

### Method One: Manual Installation

1. Install [Cursor AI](https://cursor.sh/) if you haven't already
2. Browse the repository to find a `.cursorrules` file that matches your project needs
3. Copy the chosen `.cursorrules` file to your project's root directory
4. Customize the rules as needed to fit your specific project requirements

### Method Two: Extension-Based Installation

1. Install [Cursor AI](https://cursor.sh/) if you haven't already
2. Install the [vscode-cursor-rules](https://marketplace.visualstudio.com/items?itemName=BeilunYang.cursor-rules) extension
3. Open the command palette (Cmd+Shift+P or Ctrl+Shift+P) and type `Cursor Rules: Add .cursorrules`
4. Select and download the `.cursorrules` file that suits your needs
5. Customize the rules as needed for your specific project requirements

```mermaid
graph TB
    subgraph "Integration Process"
        A["Install Cursor AI"]
        B1["Method 1:<br/>Manual Installation"]
        B2["Method 2:<br/>Extension-Based Installation"]
        C["Find appropriate .cursorrules file"]
        D1["Copy to project root"]
        D2["Use extension to download"]
        E["Customize rules for project"]
        F["Use Cursor AI with rules"]
        
        A --> B1
        A --> B2
        B1 --> C
        B2 --> D2
        C --> D1
        D1 --> E
        D2 --> E
        E --> F
    end
```

Sources: [README.md:234-249]()

## Example .cursorrules Files

The repository includes numerous `.cursorrules` files for different technologies and use cases. Here are examples of the types of rules available:

### Framework-Specific Rules

For frontend frameworks like Next.js, React, Vue, and others, the rules provide guidance on component structure, state management, routing, and other framework-specific patterns.

### Language-Specific Rules

For programming languages like TypeScript, Python, C++, and Solidity, the rules define coding standards, best practices, and common patterns.

### Workflow Rules

Rules for standardizing processes like Git commit messages, code quality, and project structure help maintain consistency across development workflows.

Sources: [README.md:56-224](), [rules/convex-cursorrules-prompt-file/.cursorrules:6-676](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:16-838]()

## Contribution Guidelines

The repository is open to contributions from the community, with a structured process for adding new `.cursorrules` files:

1. Fork the repository
2. Create a new folder in the `rules` directory following the naming pattern: `technology-focus-cursorrules-prompt-file`
3. Add your `.cursorrules` file to the new folder
4. Optionally include a README.md with credit and description
5. Update the main README.md file to add your contribution
6. Ensure your contribution follows the guidelines
7. Submit a pull request

Sources: [README.md:252-265]()

## Table of Technology Support

The repository covers a wide range of technologies with varying levels of support. Here's a summary of the major categories:

| Category | Technologies | Example File |
|----------|--------------|--------------|
| Frontend | React, Next.js, Vue, Svelte, Angular, Solid.js | `nextjs-react-typescript-cursorrules-prompt-file/.cursorrules` |
| Backend | Node.js, Python (FastAPI/Django), Laravel, Go, Java (Spring) | `python-fastapi-best-practices-cursorrules-prompt-f/.cursorrules` |
| Mobile | React Native, Flutter, Android (Jetpack Compose), SwiftUI | `android-jetpack-compose-cursorrules-prompt-file/.cursorrules` |
| Database | GraphQL, Convex, Supabase | `convex-cursorrules-prompt-file/.cursorrules` |
| DevOps | Git, Netlify, GitHub | `netlify-official-cursorrules-prompt-file/.cursorrules` |
| Languages | TypeScript, Python, C++, Solidity | `cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules` |

Sources: [README.md:56-224]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)

</details>



This page explains how to get started with `.cursorrules` files for Cursor AI. You'll learn how to install, configure, and use these files to enhance your AI-assisted code generation experience. For specific language or framework rules, refer to the corresponding sections in the wiki.

`.cursorrules` files are configuration files that customize Cursor AI's behavior when generating code, ensuring it follows your project's specific requirements, coding standards, and best practices.

## What are `.cursorrules` Files?

`.cursorrules` files define custom rules for Cursor AI to follow when generating code. They act as instruction sets that guide the AI to produce more relevant, consistent, and project-specific code suggestions.

```mermaid
graph TD
    A["Developer"] -->|"Creates/Selects"| B[".cursorrules file"]
    B -->|"Placed in"| C["Project Root Directory"]
    C -->|"Configures"| D["Cursor AI"]
    D -->|"Generates"| E["Code following project rules"]
    E -->|"Used by"| A
    
    subgraph "Key Benefits"
        F["Customized AI behavior"]
        G["Consistency with project standards"]
        H["Context awareness"]
        I["Improved productivity"]
    end
    
    B -.-> F
    B -.-> G
    B -.-> H
    B -.-> I
```

Sources: [README.md:11-29]()

## Installing `.cursorrules` Files

There are two main methods to add `.cursorrules` files to your project:

### Method 1: Manual Installation

1. Install [Cursor AI](https://cursor.sh/) if you haven't already
2. Browse the available rules in the repository to find one that suits your needs
3. Copy the chosen `.cursorrules` file to your project's root directory
4. Customize the rules as needed for your specific project requirements

```mermaid
sequenceDiagram
    participant Developer
    participant Repository as "awesome-cursorrules Repo"
    participant Project as "Your Project"
    participant CursorAI as "Cursor AI"
    
    Developer->>Repository: Browse available rules
    Repository-->>Developer: Provide suitable .cursorrules file
    Developer->>Project: Copy .cursorrules to project root
    Developer->>Project: Customize rules (if needed)
    Developer->>CursorAI: Use Cursor AI with project
    CursorAI->>Project: Read .cursorrules configuration
    CursorAI-->>Developer: Generate code following rules
```

Sources: [README.md:236-243]()

### Method 2: Using Extension

1. Install [Cursor AI](https://cursor.sh/) if you haven't already
2. Install the [vscode-cursor-rules](https://marketplace.visualstudio.com/items?itemName=BeilunYang.cursor-rules) extension
3. Open the command palette (Cmd+Shift+P or Ctrl+Shift+P)
4. Type `Cursor Rules: Add .cursorrules` and select it
5. Choose and download the `.cursorrules` file that suits your needs
6. Customize the rules as needed for your specific project requirements

Sources: [README.md:244-249]()

## Basic Configuration

Once you've added a `.cursorrules` file to your project, you may need to customize it to match your specific requirements. The file is typically in a text format that includes:

1. **Technology stack definition** - Specifies which technologies, frameworks, and libraries your project uses
2. **Coding standards** - Defines code style, formatting conventions, naming patterns, etc.
3. **Project structure guidelines** - Outlines how files and folders should be organized
4. **Best practices** - Includes recommended approaches for common tasks
5. **Framework-specific patterns** - Contains details about framework-specific conventions

`.cursorrules` files often include YAML-style headers with metadata, followed by markdown-formatted instructions for the AI.

```mermaid
graph TD
    subgraph ".cursorrules File Structure"
        A["YAML Metadata Header"]
        B["Markdown-formatted Rules"]
        
        A --> B
        
        subgraph "Rule Components"
            C["Technology Stack Definitions"]
            D["Coding Standards"]
            E["Project Structure Guidelines"]
            F["Best Practices"]
            G["Framework-specific Patterns"]
        end
        
        B --> C
        B --> D
        B --> E
        B --> F
        B --> G
    end
```

Sources: [rules/convex-cursorrules-prompt-file/.cursorrules:1-6](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:1-13]()

## How `.cursorrules` Work with Cursor AI

When you place a `.cursorrules` file in your project directory, Cursor AI automatically detects and applies these rules when generating code for your project. This creates a seamless integration between your project specifications and AI-assisted development.

```mermaid
flowchart TD
    subgraph "Developer Environment"
        IDE["Cursor AI Editor"]
        Project["Project Files"]
        CursorRules[".cursorrules file"]
    end
    
    subgraph "AI Code Generation"
        AI["Cursor AI Engine"]
        Context["Project Context Analysis"]
        Rules["Rule Application"]
        Generation["Code Generation"]
    end
    
    Project -->|"Provides context"| Context
    CursorRules -->|"Defines rules"| Rules
    Context --> AI
    Rules --> AI
    AI -->|"Follows rules"| Generation
    Generation -->|"Produces code following"| Project
    
    subgraph "Benefits"
        Consistency["Consistent Code Style"]
        Standards["Adherence to Project Standards"]
        Efficiency["Increased Developer Efficiency"]
    end
    
    CursorRules -.-> Consistency
    CursorRules -.-> Standards
    CursorRules -.-> Efficiency
```

Sources: [README.md:11-29]()

## Structure of a `.cursorrules` File

A typical `.cursorrules` file consists of two main parts:

1. **Metadata Header**: YAML-style header with description and file glob patterns
2. **Rules Content**: Markdown-formatted instructions and guidelines

Here's a breakdown of these components:

### Metadata Header

The metadata section is enclosed in YAML-style `---` delimiters and includes:

- `description`: A brief explanation of the file's purpose
- `globs`: File patterns that the rules should apply to

### Rules Content

The rules content forms the main body of the file and can include:

- Technology stack specifications
- Coding conventions and standards
- Architecture guidelines
- Best practices
- Examples and code snippets

| Section | Purpose | Example Content |
|---------|---------|----------------|
| Metadata Header | Define scope and purpose | `description`, `globs` |
| Technology Stack | Specify frameworks and libraries | React, Next.js, Tailwind CSS |
| Coding Conventions | Define coding style | Naming conventions, formatting rules |
| Architecture Guidelines | Outline project structure | File organization, component patterns |
| Best Practices | Provide recommended approaches | Error handling, performance optimization |
| Examples | Show practical implementations | Code snippets, usage patterns |

Sources: [rules/convex-cursorrules-prompt-file/.cursorrules:1-6](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:1-13]()

## Practical Examples

Let's look at some practical examples of `.cursorrules` files from the repository:

### Example 1: Convex Project

This example shows a `.cursorrules` file for a Convex project:

```
---
description: Guidelines and best practices for building Convex projects, including database schema design, queries, mutations, and real-world examples
globs: **/*.{ts,tsx,js,jsx}
---

# Convex guidelines
## Function guidelines
### New function syntax
- ALWAYS use the new function syntax for Convex functions. For example:
      ```typescript
      import { query } from "./_generated/server";
      import { v } from "convex/values";
      export const f = query({
          args: {},
          returns: v.null(),
          handler: async (ctx, args) => {
          // Function body
          },
      });
      ```
```

Sources: [rules/convex-cursorrules-prompt-file/.cursorrules:1-20]()

### Example 2: Netlify Project

This example shows a `.cursorrules` file for a Netlify project:

```
---
description: Guidelines and best practices for building Netlify projects & sites, including serverless functions, edge functions, functions, storage, and real-world examples
globs: **/*.{ts,tsx,js,jsx,toml}
---

<ProviderContextOverrides>
	// Developers can override the content as needed, but it should all be placed in this section.


</ProviderContextOverrides>
```

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:1-13]()

## Using `.cursorrules` Files Effectively

To get the most out of `.cursorrules` files:

1. **Start with existing templates**: Use the repository's `.cursorrules` files as a starting point
2. **Customize for your project**: Modify the rules to match your project's specific requirements
3. **Keep it updated**: Update your `.cursorrules` file as your project evolves
4. **Share with team**: Ensure all team members use the same `.cursorrules` file for consistency

```mermaid
graph TD
    A["Select appropriate .cursorrules template"] -->|"Based on tech stack"| B["Add to project root"]
    B -->|"Review and modify"| C["Customize for project needs"]
    C -->|"Use with"| D["Cursor AI"]
    D -->|"Evaluate results"| E["Refine rules as needed"]
    E -->|"As project evolves"| C
    
    subgraph "Team Integration"
        F["Share .cursorrules with team"]
        G["Version control .cursorrules file"]
        H["Document customizations"]
    end
    
    C -.-> F
    F -.-> G
    G -.-> H
```

Sources: [README.md:236-249](), [README.md:250-265]()

## Troubleshooting

If your `.cursorrules` file isn't working as expected:

1. **Verify location**: Ensure the file is in your project root directory
2. **Check format**: Confirm the file has the correct structure and syntax
3. **Restart Cursor AI**: Sometimes restarting the application helps it detect changes
4. **Review rules**: Make sure your rules are clear and don't contain contradictions

## Next Steps

Now that you've set up your `.cursorrules` file, you might want to explore:

- [Web Development Rules](#3) for framework-specific guidelines
- [Mobile Development Rules](#4) for mobile application development
- [Backend Development Rules](#5) for server-side technologies
- [Language-Specific Rules](#7) for programming language best practices

With your `.cursorrules` file in place, Cursor AI will now generate code that aligns with your project's specific requirements and best practices, making your development workflow more efficient and consistent.

---

# Page: Web Development Rules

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

# Page: React and Next.js

# React and Next.js

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules-new/nextjs.mdc](rules-new/nextjs.mdc)
- [rules-new/react.mdc](rules-new/react.mdc)
- [rules-new/tailwind.mdc](rules-new/tailwind.mdc)
- [rules/cursor-ai-react-typescript-shadcn-ui-cursorrules-p/.cursorrules](rules/cursor-ai-react-typescript-shadcn-ui-cursorrules-p/.cursorrules)
- [rules/cursor-ai-react-typescript-shadcn-ui-cursorrules-p/README.md](rules/cursor-ai-react-typescript-shadcn-ui-cursorrules-p/README.md)
- [rules/nextjs-app-router-cursorrules-prompt-file/.cursorrules](rules/nextjs-app-router-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules](rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md](rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md)
- [rules/nextjs-supabase-todo-app-cursorrules-prompt-file/.cursorrules](rules/nextjs-supabase-todo-app-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs-tailwind-typescript-apps-cursorrules-prompt/.cursorrules](rules/nextjs-tailwind-typescript-apps-cursorrules-prompt/.cursorrules)
- [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules](rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/README.md](rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/README.md)
- [rules/python-fastapi-cursorrules-prompt-file/.cursorrules](rules/python-fastapi-cursorrules-prompt-file/.cursorrules)
- [rules/react-native-expo-cursorrules-prompt-file/.cursorrules](rules/react-native-expo-cursorrules-prompt-file/.cursorrules)

</details>



This page documents the best practices, patterns, and configurations for developing applications using React and Next.js within the awesome-cursorrules system. It focuses on integrating React and Next.js with TypeScript, Tailwind CSS, and UI libraries like shadcn/ui to create modern, performant, and maintainable web applications.

For styling information, see [Tailwind](#8.3). For other frontend frameworks like Vue and Svelte, see [Vue and Svelte](#3.3).

## Core Architecture and Technologies

The React and Next.js rules focus on modern development approaches using:

- React (with focus on functional components and hooks)
- Next.js with App Router
- TypeScript for type safety
- Tailwind CSS for styling
- shadcn/ui for UI components

```mermaid
graph TD
    A["React and Next.js Stack"] --> B["React"]
    A --> C["Next.js"]
    A --> D["TypeScript"]
    A --> E["Tailwind CSS"]
    A --> F["shadcn/ui"]
    
    B --> B1["Functional Components"]
    B --> B2["React Hooks"]
    B --> B3["Component Composition"]
    
    C --> C1["App Router"]
    C --> C2["Server Components"]
    C --> C3["Client Components"]
    C --> C4["Route Handlers"]
    
    D --> D1["Type Safety"]
    D --> D2["Interfaces/Types"]
    
    E --> E1["Utility Classes"]
    E --> E2["Responsive Design"]
    
    F --> F1["Pre-built Components"]
    F --> F2["Accessibility"]
```

Sources: [rules/cursor-ai-react-typescript-shadcn-ui-cursorrules-p/.cursorrules:1-20](), [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:1-81]()

## Project Structure

The cursor rules recommend following the Next.js App Router structure with a focus on modular organization and clear separation of concerns.

```mermaid
graph TD
    A["Project Root"] --> B["app/"]
    A --> C["components/"]
    A --> D["lib/"]
    A --> E["public/"]
    A --> F[".cursorrules"]
    
    B --> G["layout.tsx"]
    B --> H["page.tsx"]
    B --> I["loading.tsx"]
    B --> J["error.tsx"]
    B --> K["(routes)/"]
    B --> L["api/"]
    
    C --> M["shared/"]
    C --> N["features/"]
    C --> O["ui/"]
    
    D --> P["utils/"]
    D --> Q["hooks/"]
    D --> R["constants/"]
```

### Key Directory Purposes

| Directory | Purpose |
|-----------|---------|
| `app/` | Contains routes, layouts, and page components |
| `components/` | Reusable UI components organized by domain |
| `lib/` | Utility functions, hooks, and constants |
| `public/` | Static assets accessible at runtime |

### Special Files in Next.js App Router

| File | Purpose |
|------|---------|
| `layout.tsx` | Shared UI for a route segment and its children |
| `page.tsx` | UI for the route and makes it publicly accessible |
| `loading.tsx` | Loading UI for a specific route segment |
| `error.tsx` | Error UI for a specific route segment |
| `not-found.tsx` | UI for 404 errors |

Sources: [rules-new/nextjs.mdc:8-14](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:52-70](), [rules/nextjs-app-router-cursorrules-prompt-file/.cursorrules:16-25]()

## React Development Best Practices

### Component Architecture

```mermaid
flowchart TD
    A["React Component"] --> B["Functional Components"]
    B --> C["Props Interface"]
    B --> D["Component Logic"]
    B --> E["JSX Return"]
    
    C --> C1["TypeScript Interface"]
    
    D --> D1["useState/useReducer"]
    D --> D2["useEffect"]
    D --> D3["Custom Hooks"]
    D --> D4["Event Handlers"]
    
    E --> E1["Component Composition"]
    E --> E2["Conditional Rendering"]
    E --> E3["List Rendering"]
```

### Component Guidelines

- **Functional Components**: Use functional components instead of class components
- **Small and Focused**: Keep components small, single-purpose, and maintainable
- **Custom Hooks**: Extract reusable logic into custom hooks
- **Composition**: Prefer composition over inheritance for component reuse
- **Event Handler Naming**: Prefix handlers with `handle` (e.g., `handleClick`, `handleSubmit`)

Example component structure:
```typescript
// Component exports
// Type definitions
// Component implementation
// Subcomponents
// Helper functions
```

### Hooks Usage

- Follow the Rules of Hooks (only call at top level, only call from React functions)
- Use appropriate dependency arrays in `useEffect`
- Implement cleanup functions in `useEffect` when needed
- Create custom hooks for reusable logic
- Use `useMemo` and `useCallback` for performance optimization

### State Management Approaches

| Approach | Use Case |
|----------|----------|
| `useState` | Simple local component state |
| `useReducer` | Complex state logic within a component |
| Context API | Shared state across components |
| Zustand | Client-side global state (when needed) |
| Server state | Prefer server state when possible |

Sources: [rules-new/react.mdc:8-30](), [rules/cursor-ai-react-typescript-shadcn-ui-cursorrules-p/.cursorrules:7-11](), [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:30-44]()

## Next.js App Router Architecture

The Next.js App Router introduced in Next.js 13+ represents a significant evolution in the framework's architecture, focusing on:

```mermaid
flowchart TD
    A["Next.js App Router"] --> B["Server Components"]
    A --> C["Client Components"]
    A --> D["File-based Routing"]
    A --> E["Special Files"]
    
    B --> B1["Default Component Type"]
    B --> B2["Server-side Rendering"]
    B --> B3["Direct Backend Access"]
    
    C --> C1["'use client' Directive"]
    C --> C2["Interactive Components"]
    C --> C3["Browser APIs Access"]
    
    D --> D1["Directory-based Routes"]
    D --> D2["Dynamic Routes [param]"]
    D --> D3["Route Groups (folder)"]
    D --> D4["Parallel Routes @folder"]
    
    E --> E1["layout.tsx"]
    E --> E2["page.tsx"]
    E --> E3["loading.tsx"]
    E --> E4["error.tsx"]
```

### Server vs. Client Components

| Server Components | Client Components |
|-------------------|-------------------|
| Default in Next.js App Router | Marked with `'use client'` directive |
| Execute on server | Execute in browser |
| Zero JS sent to client | JS bundle sent to client |
| Can access backend resources directly | Cannot access backend resources directly |
| Cannot use browser APIs or React hooks | Can use browser APIs and React hooks |
| Better for SEO and performance | Necessary for interactivity |

### Data Fetching Patterns

```mermaid
flowchart TD
    A["Data Fetching in Next.js"] --> B["Server Components"]
    A --> C["Client Components"]
    A --> D["Route Handlers"]
    
    B --> B1["Direct fetch()"]
    B --> B2["No useEffect needed"]
    B --> B3["Automatic caching"]
    
    C --> C1["SWR/React Query"]
    C --> C2["useEffect + fetch"]
    
    D --> D1["API Routes"]
    D --> D2["Server-side Logic"]
```

#### Code Example:

In Server Components (recommended approach):
```typescript
// In a Server Component (page.tsx or layout.tsx)
async function getData() {
  const res = await fetch('https://api.example.com/data')
  if (!res.ok) throw new Error('Failed to fetch data')
  return res.json()
}

export default async function Page() {
  const data = await getData()
  return <DataComponent data={data} />
}
```

Sources: [rules-new/nextjs.mdc:15-41](), [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:54-62](), [rules/nextjs-app-router-cursorrules-prompt-file/.cursorrules:5-13]()

## TypeScript Integration

TypeScript is a fundamental part of the React and Next.js development workflow in the cursor rules system.

```mermaid
flowchart TD
    A["TypeScript in React/Next.js"] --> B["Type Definitions"]
    A --> C["Type Safety"]
    A --> D["Development Experience"]
    
    B --> B1["Component Props"]
    B --> B2["API Responses"]
    B --> B3["State Types"]
    
    C --> C1["Compile-time Checks"]
    C --> C2["Type Inference"]
    C --> C3["Discriminated Unions"]
    
    D --> D1["Autocompletion"]
    D --> D2["Documentation"]
    D --> D3["Refactoring Support"]
```

### TypeScript Best Practices

- Use proper interfaces for component props
- Implement discriminated unions for complex states
- Apply proper type safety for API responses
- Use TypeScript utility types (Partial, Omit, etc.)
- Prefer interfaces for public APIs and types for complex unions

### Type Safety in Components

| Element | Type Approach |
|---------|---------------|
| Component Props | Interface with descriptive property names |
| Component State | Specific type definitions matching state shape |
| Event Handlers | Proper event types from React (React.MouseEvent, etc.) |
| API Data | Interface matching API response structure |
| Route Params | Type-safe definitions using Next.js types |

Sources: [rules/cursor-ai-react-typescript-shadcn-ui-cursorrules-p/.cursorrules:11-13](), [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:45-52]()

## Styling with Tailwind and UI Libraries

The cursor rules recommend using Tailwind CSS for styling, often in combination with component libraries like shadcn/ui.

```mermaid
flowchart TD
    A["Styling Approach"] --> B["Tailwind CSS"]
    A --> C["shadcn/ui"]
    A --> D["Component Architecture"]
    
    B --> B1["Utility Classes"]
    B --> B2["Mobile-first Responsive"]
    B --> B3["Theme Customization"]
    
    C --> C1["Unstyled Components"]
    C --> C2["Tailwind Integration"]
    C --> C3["Accessibility"]
    
    D --> D1["Component Composition"]
    D --> D2["Variant Patterns"]
    D --> D3["Style Organization"]
```

### Tailwind CSS Best Practices

- Use utility classes over custom CSS
- Implement mobile-first responsive design
- Configure themes for consistent design language
- Use appropriate state variants (hover, focus, etc.)

### shadcn/ui Integration

- Install components using `npx shadcn@latest add [component]`
- Extend components with additional functionality when needed
- Maintain consistency with design system
- Leverage built-in accessibility features

### Component Styling Patterns

- Group related utilities with @apply when appropriate
- Implement proper dark mode support
- Use consistent spacing system
- Apply responsive breakpoints consistently

Sources: [rules-new/tailwind.mdc:16-54](), [rules/cursor-ai-react-typescript-shadcn-ui-cursorrules-p/.cursorrules:13-15](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:33-40]()

## Performance Optimization

Performance optimization is a critical aspect of React and Next.js development in the cursor rules system.

```mermaid
flowchart TD
    A["Performance Optimization"] --> B["Server Components"]
    A --> C["Rendering Strategies"]
    A --> D["Bundle Optimization"]
    A --> E["Asset Optimization"]
    
    B --> B1["Minimize 'use client'"]
    B --> B2["Server-side Data Fetching"]
    
    C --> C1["Component Code Splitting"]
    C --> C2["Suspense Boundaries"]
    C --> C3["useState/useEffect Minimization"]
    
    D --> D1["Dynamic Imports"]
    D --> D2["Tree Shaking"]
    
    E --> E1["Image Optimization"]
    E --> E2["Font Optimization"]
    E --> E3["Script Loading Strategies"]
```

### Server Component Optimization

- Use Server Components by default
- Minimize `'use client'` directives
- Keep client components as leaf nodes in the component tree
- Move data fetching to the server when possible

### Client Component Optimization

- Implement proper memoization with `useMemo` and `useCallback`
- Use `React.memo` for expensive components
- Minimize unnecessary re-renders
- Use proper key props in lists

### Asset and Bundle Optimization

- Use Next.js Image component for image optimization
- Implement proper font loading strategies
- Use dynamic imports for code splitting
- Monitor and optimize bundle size

Sources: [rules-new/nextjs.mdc:23-29](), [rules/cursor-ai-react-typescript-shadcn-ui-cursorrules-p/.cursorrules:15-17](), [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:54-62]()

## Common Development Patterns

Several development patterns are consistently recommended across the cursor rules for React and Next.js development.

### Form Handling

```mermaid
flowchart TD
    A["Form Handling"] --> B["Client-side Forms"]
    A --> C["Server Actions"]
    
    B --> B1["Form State"]
    B --> B2["Validation"]
    B --> B3["Submission Handling"]
    
    C --> C1["Form POST to Server Action"]
    C --> C2["Server-side Validation"]
    C --> C3["Data Processing"]
    
    B1 --> B1a["useState"]
    B1 --> B1b["Form Libraries"]
    
    B2 --> B2a["Client Validation"]
    B2 --> B2b["Zod Schema"]
    
    C2 --> C2a["Zod Validation"]
    C2 --> C2b["Error Handling"]
```

### Error Handling

- Implement Error Boundaries for client components
- Use `error.tsx` for route error handling
- Implement proper loading states with `loading.tsx`
- Use try/catch for async operations
- Show user-friendly error messages

### State Management

- Keep state as close as possible to where it's used
- Use URL state for shareable UI state
- Implement server state with proper caching and revalidation
- Use client-side state management libraries sparingly

### Authentication Flow

- Use Next.js middleware for protected routes
- Implement secure authentication patterns
- Handle session management properly
- Create proper login/logout flows

Sources: [rules-new/react.mdc:41-54](), [rules-new/nextjs.mdc:42-47](), [rules/nextjs15-react19-vercelai-tailwind-cursorrules-prompt-file/.cursorrules:64-81]()

## Conclusion

The React and Next.js guidelines in the awesome-cursorrules repository provide a comprehensive framework for developing modern web applications. By following these practices, developers can create performant, maintainable, and type-safe applications using the latest features and patterns.

Key takeaways:
- Use Server Components by default, Client Components when necessary
- Leverage TypeScript for type safety and improved developer experience
- Implement proper project structure following App Router conventions
- Optimize performance with appropriate rendering strategies
- Follow consistent styling patterns with Tailwind CSS and shadcn/ui

For related topics, see:
- [Backend Development Rules](#5) for server-side integration
- [TypeScript](#7.2) for more detailed TypeScript patterns
- [Code Quality](#8.2) for general code quality guidelines

---

# Page: Drupal

# Drupal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/drupal-11-cursorrules-prompt-file/.cursorrules](rules/drupal-11-cursorrules-prompt-file/.cursorrules)
- [rules/drupal-11-cursorrules-prompt-file/README.md](rules/drupal-11-cursorrules-prompt-file/README.md)

</details>



## Purpose and Scope

This document provides detailed information about the Drupal `.cursorrules` file included in the awesome-cursorrules repository. It explains how these rules enhance Cursor AI's capabilities when working with Drupal 11 development projects, ensuring generated code adheres to Drupal's standards, conventions, and best practices.

This page focuses specifically on the Drupal 11 ruleset. For information about other web development frameworks like React/Next.js, see [React and Next.js](#3.1), or for Vue.js and Svelte, see [Vue and Svelte](#3.3).

## Overview of Drupal CursorRules

The Drupal CursorRules file configures Cursor AI to function as a Drupal 11 development expert, with comprehensive knowledge of PHP 8.x, Drupal's APIs, Symfony 6 concepts, and Drupal-specific development patterns.

```mermaid
graph TD
    subgraph "Drupal CursorRules System"
        A["Developer"] -->|"Places in project root"| B[".cursorrules file"]
        B -->|"Configures"| C["Cursor AI"]
        C -->|"Generates"| D["Drupal 11 compliant code"]
        D -->|"Used by"| A
    end
    
    subgraph "Rule Coverage Areas"
        B --- E["Code Style & Structure"]
        B --- F["Naming Conventions"]
        B --- G["API & Module Development"]
        B --- H["Theming & Frontend"]
        B --- I["Performance & Security"]
        B --- J["Documentation"]
    end
```

Sources: [rules/drupal-11-cursorrules-prompt-file/.cursorrules:9-14](), [rules/drupal-11-cursorrules-prompt-file/README.md:6-11]()

## Drupal Architecture and CursorRules Integration

The Drupal CursorRules are designed to align with Drupal 11's architecture, ensuring proper use of its components and systems.

```mermaid
graph TD
    subgraph "Drupal 11 Architecture"
        CoreSystem["Drupal Core System"]
        
        CoreSystem --> EntityAPI["Entity API"]
        CoreSystem --> ServiceContainer["Service Container"]
        CoreSystem --> RenderAPI["Render API"]
        CoreSystem --> CacheAPI["Cache API"]
        CoreSystem --> ConfigAPI["Config API"]
        CoreSystem --> FormAPI["Form API"]
        CoreSystem --> StateAPI["State API"]
        CoreSystem --> QueueAPI["Queue API"]
        CoreSystem --> BatchAPI["Batch API"]
        
        subgraph "Frontend"
            TwigSystem["Twig Template System"]
            SDC["Single Directory Components"]
            LibrarySystem["Asset Libraries"]
        end
        
        subgraph "Module System"
            Hooks["Hook System"]
            Plugins["Plugin System"]
            EventSubscribers["Event Subscribers"]
        end
    end
    
    subgraph "CursorRules Integration"
        Rules[".cursorrules"]
        
        Rules -->|"Enforces OOP\napproach"| ServiceContainer
        Rules -->|"Guides proper\ncaching"| CacheAPI
        Rules -->|"Ensures secure\ndata handling"| EntityAPI
        Rules -->|"Recommends Twig\nbest practices"| TwigSystem
        Rules -->|"Promotes SDC\nusage"| SDC
        Rules -->|"Enforces hook\nnaming patterns"| Hooks
        Rules -->|"Guides plugin\nimplementation"| Plugins
        Rules -->|"Ensures proper\nasset management"| LibrarySystem
        Rules -->|"Recommends for\nlong processes"| BatchAPI
        Rules -->|"Guides configuration\nmanagement"| ConfigAPI
    end
```

Sources: [rules/drupal-11-cursorrules-prompt-file/.cursorrules:21-26](), [rules/drupal-11-cursorrules-prompt-file/.cursorrules:33-37]()

## Key Rule Components

### Code Style and Structure

The Drupal CursorRules enforce Drupal's coding standards, including:

- PSR-12 compliant PHP with 2-space indentation
- Proper docblocks and comments for code clarity
- Object-oriented structure using classes over procedural code
- Single-responsibility principle in function and method design

Cursor AI will prioritize using Drupal's APIs and services over raw alternatives (e.g., Entity API over raw SQL, Queue API for background jobs).

Sources: [rules/drupal-11-cursorrules-prompt-file/.cursorrules:9-14]()

### Naming Conventions

The rules enforce Drupal's standard naming patterns:

| Element | Convention | Example |
|---------|------------|---------|
| Classes | CamelCase | `ArticleController` |
| PHPUnit test methods | CamelCase | `testArticleCreation` |
| Procedural functions | snake_case | `mymodule_preprocess_node` |
| Variables/properties | lowerCamelCase | `$nodeTitle` |
| Hook implementations | `module_hook_name` | `mymodule_entity_presave` |
| Module files | module name | `mymodule.module` |
| Twig templates | component name + context | `node--article--teaser.html.twig` |

Sources: [rules/drupal-11-cursorrules-prompt-file/.cursorrules:15-19]()

### Module Development Workflow

The Drupal CursorRules guide the entire module development process:

```mermaid
flowchart TD
    Start["Start Module Development"] --> Structure["Create Module Structure"]
    Structure --> InfoFile["Define .info.yml File"]
    Structure --> ServicesFile["Define services.yml\n(if needed)"]
    Structure --> ModuleFile["Create .module File\n(for hooks)"]
    
    ModuleFile --> Hooks["Implement Hooks"]
    InfoFile --> Controllers["Create Controllers\nin /src"]
    ServicesFile --> Services["Create Services\nin /src"]
    
    Controllers --> Forms["Create Form Classes\n(if needed)"]
    Controllers --> RouteFile["Define routing.yml\n(for controller routes)"]
    
    subgraph "Configuration"
        ConfigSchema["Create config schema\n.schema.yml"]
        ConfigForm["Create ConfigFormBase\nextension"]
        ConfigDefault["Define default config\n.yml files"]
    end
    
    subgraph "Theme Integration"
        ThemeFile["Create .theme file\n(for preprocess)"]
        Templates["Create Twig templates"]
        LibrariesFile["Define .libraries.yml"]
    end
    
    subgraph "Testing"
        UnitTests["Create Unit Tests"]
        KernelTests["Create Kernel Tests"]
        FunctionalTests["Create Functional Tests"]
    end
```

Sources: [rules/drupal-11-cursorrules-prompt-file/.cursorrules:21-26](), [rules/drupal-11-cursorrules-prompt-file/.cursorrules:27-31]()

### Drupal API and Module Development

The rules emphasize using Drupal 11's modern approaches:

- Utilizing Symfony service container and dependency injection
- Leveraging new Drupal 11 features like Workspace (content staging) and Recipes
- Using Form API for form creation and validation
- Properly implementing configuration management using Config API
- Ensuring appropriate cacheability metadata on render arrays

Sources: [rules/drupal-11-cursorrules-prompt-file/.cursorrules:21-26]()

### Theming and Frontend

For frontend development, the rules promote:

- Using Twig templates with proper separation of concerns
- Implementing Single Directory Components (SDC) in Drupal 11
- Writing accessible, responsive markup
- Using Drupal's asset library system for CSS/JS management

Example asset library definition pattern enforced by the rules:

```yaml
mymodule.component_name:
  css:
    component:
      css/component-name.css: {}
  js:
    js/component-name.js: {}
  dependencies:
    - core/drupal
    - core/once
```

Sources: [rules/drupal-11-cursorrules-prompt-file/.cursorrules:27-31]()

### Security and Performance Best Practices

The rules enforce critical security and performance patterns:

| Area | Rule Enforcement |
|------|------------------|
| Input sanitization | Use `Xss::filter()` or Twig's `\|escape` filter |
| SQL injection prevention | Use parameterized queries via Database API |
| Permission checks | Use `AccessResult::allowedIf()` or `->hasPermission()` |
| Performance optimization | Implement render caching with proper cache metadata |
| Query optimization | Use bulk entity loading methods (`EntityQuery`, `::loadMultiple()`) |
| Long operations | Use Batch API for long processes, Queue API for background tasks |
| Database updates | Implement with update hooks (`hook_update_N()`) |

Sources: [rules/drupal-11-cursorrules-prompt-file/.cursorrules:33-37]()

## Installation and Usage

To implement these rules in your Drupal 11 project:

1. Copy the `.cursorrules` file to your Drupal project root (same directory as your `composer.json`)
2. Ensure Cursor AI is configured to recognize project rules
3. Commit the file to your repository to share with your development team

Once installed, Cursor AI will automatically apply these rules when generating or suggesting code for your Drupal project.

Sources: [rules/drupal-11-cursorrules-prompt-file/README.md:19-27]()

## Drupal Module Structure Enforced by Rules

The rules ensure proper file organization within Drupal modules:

```mermaid
graph TD
    ModuleRoot["mymodule/"] --> InfoFile["mymodule.info.yml"]
    ModuleRoot --> ModuleFile["mymodule.module"]
    ModuleRoot --> InstallFile["mymodule.install"]
    ModuleRoot --> ServicesFile["mymodule.services.yml"]
    ModuleRoot --> RoutingFile["mymodule.routing.yml"]
    ModuleRoot --> LibrariesFile["mymodule.libraries.yml"]
    
    ModuleRoot --> SrcDir["src/"]
    ModuleRoot --> TemplatesDir["templates/"]
    ModuleRoot --> CssDir["css/"]
    ModuleRoot --> JsDir["js/"]
    ModuleRoot --> ConfigDir["config/"]
    ModuleRoot --> TestsDir["tests/"]
    
    SrcDir --> Controller["Controller/"]
    SrcDir --> Form["Form/"]
    SrcDir --> Plugin["Plugin/"]
    SrcDir --> EventSubscriber["EventSubscriber/"]
    SrcDir --> Service["Service/"]
    
    Controller --> PageController["ExamplePageController.php"]
    Form --> ConfigForm["ConfigForm.php"]
    Form --> EntityForm["EntityForm.php"]
    Plugin --> Block["Block/ExampleBlock.php"]
    EventSubscriber --> ExampleSubscriber["ExampleEventSubscriber.php"]
    Service --> ExampleService["ExampleService.php"]
    
    TemplatesDir --> NodeTemplate["node--custom--view.html.twig"]
    ConfigDir --> Schema["schema/mymodule.schema.yml"]
    ConfigDir --> Install["install/mymodule.settings.yml"]
    TestsDir --> Unit["Unit/"]
    TestsDir --> Kernel["Kernel/"]
    TestsDir --> Functional["Functional/"]
```

Sources: [rules/drupal-11-cursorrules-prompt-file/.cursorrules:15-19]()

## Key Benefits of Using Drupal CursorRules

The Drupal CursorRules provide several advantages for development teams:

1. **Consistency**: Ensures all AI-generated code follows Drupal's standards and patterns
2. **Best Practices**: Enforces Drupal 11's recommended approaches for security and performance
3. **Learning**: Helps developers understand Drupal's architecture and conventions
4. **Modernization**: Promotes the use of Drupal 11's newest features like Workspace and Recipes
5. **Team Alignment**: Creates a shared understanding of code structure across teams

Sources: [rules/drupal-11-cursorrules-prompt-file/README.md:6-11]()

## Conclusion

The Drupal CursorRules file transforms Cursor AI into a specialized assistant for Drupal 11 development. By enforcing Drupal-specific patterns, security best practices, and modern development approaches, it ensures that AI-assisted development aligns with the Drupal community's standards and best practices.

---

# Page: Vue and Svelte

# Vue and Svelte

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules-new/svelte.mdc](rules-new/svelte.mdc)
- [rules/typescript-react-cursorrules-prompt-file/.cursorrules](rules/typescript-react-cursorrules-prompt-file/.cursorrules)
- [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules](rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules)

</details>



This document provides an overview of the `.cursorrules` files for Vue.js (with Composition API) and Svelte development within the awesome-cursorrules repository. These rules guide Cursor AI in generating code that follows best practices for these modern JavaScript frameworks. This page focuses specifically on framework-specific patterns and does not cover general JavaScript or TypeScript practices.

For TypeScript integration across frameworks, see [TypeScript](#7.2).

## Overview of Vue and Svelte Rules

The awesome-cursorrules repository contains specific rule sets for both Vue 3 (with Composition API) and Svelte, guiding Cursor AI in generating code that adheres to each framework's idioms and best practices.

```mermaid
graph TD
    subgraph "Vue and Svelte Rules"
        A["Cursor Rules System"] --> B["Vue 3 Composition API"]
        A --> C["Svelte"]
        
        B --> B1["setup() Function"]
        B --> B2["Reactive Data"]
        B --> B3["Lifecycle Hooks"]
        B --> B4["Folder Structure"]
        
        C --> C1["Component Structure"]
        C --> C2["Reactivity System"]
        C --> C3["State Management"]
        C --> C4["TypeScript Integration"]
    end
```

Sources: [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:1-13](), [rules-new/svelte.mdc:6-31]()

## Vue 3 Composition API

The Vue 3 Composition API rules guide Cursor AI in generating modern Vue applications following the recommended composition-based approach rather than the older options API pattern.

### Core Concepts and Best Practices

The `.cursorrules` file for Vue 3 Composition API emphasizes several key practices:

| Concept | Implementation | Purpose |
|---------|---------------|---------|
| Component Logic | `setup()` function | Entry point for component composition |
| Reactive State | `ref()` and `reactive()` | Creating reactive data |
| Computed Values | `computed()` | Derived reactive state |
| Side Effects | `watch()` and `watchEffect()` | Reactively perform side effects |
| Lifecycle Management | `onMounted()`, `onUpdated()`, etc. | Hook into component lifecycle |
| Dependency Injection | `provide()` and `inject()` | Share state across component tree |

Sources: [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:5-12]()

### Recommended Folder Structure

The Vue 3 rules recommend a specific project organization to maintain code clarity and separation of concerns:

```mermaid
graph TD
    subgraph "Vue Project Structure"
        R["src/"] --> A["components/"]
        R --> B["composables/"]
        R --> C["views/"]
        R --> D["router/"]
        R --> E["store/"]
        R --> F["assets/"]
        R --> G["App.vue"]
        R --> H["main.js"]
    end
```

Sources: [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:14-26]()

### Vue 3 Component Composition Flow

The following diagram illustrates how the Composition API functions integrate in a typical Vue 3 component:

```mermaid
flowchart TD
    subgraph "Vue 3 Component"
        A["setup()"] --> B["Reactive State"]
        B --> B1["ref()"]
        B --> B2["reactive()"]
        
        A --> C["Computed Properties"]
        C --> C1["computed()"]
        
        A --> D["Side Effects"]
        D --> D1["watch()"]
        D --> D2["watchEffect()"]
        
        A --> E["Lifecycle Hooks"]
        E --> E1["onMounted()"]
        E --> E2["onUpdated()"]
        E --> E3["onUnmounted()"]
        
        A --> F["Return Object"]
        B1 --> F
        B2 --> F
        C1 --> F
    end
```

Sources: [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:5-12](), [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:30-38]()

## Svelte

The Svelte rules focus on Svelte's unique approach to reactivity and component architecture, guiding Cursor AI to generate idiomatic Svelte code.

### Component Structure

Svelte components follow a distinct structure, with rules emphasizing:

```mermaid
graph TD
    subgraph "Svelte Component Structure"
        A["Svelte Component"] --> B["Script Section"]
        A --> C["Style Section"]
        A --> D["Markup Section"]
        
        B --> B1["Props Definition"]
        B --> B2["Reactive Declarations"]
        B --> B3["Event Dispatching"]
        B --> B4["Lifecycle Functions"]
        
        C --> C1["Scoped Styles"]
        
        D --> D1["HTML Markup"]
        D --> D2["Slot Implementation"]
        D --> D3["Event Handlers"]
    end
```

Sources: [rules-new/svelte.mdc:8-15]()

### Reactivity System

Svelte's reactivity system is a core feature of the framework:

```mermaid
flowchart TD
    subgraph "Svelte Reactivity"
        A["Reactive Declarations"] --> A1["$: derivedValue = value * 2"]
        
        B["Stores"] --> B1["writable()"]
        B --> B2["readable()"]
        B --> B3["derived()"]
        
        C["Reactive Statements"] --> C1["$: { sideEffect() }"]
        
        D["Lifecycle"] --> D1["onMount()"]
        D --> D2["onDestroy()"]
        D --> D3["beforeUpdate()"]
        D --> D4["afterUpdate()"]
        
        E["Bindings"] --> E1["bind:property"]
        E --> E2["bind:this"]
    end
```

Sources: [rules-new/svelte.mdc:16-23]()

### State Management

Svelte provides multiple approaches to state management:

| Approach | Implementation | Use Case |
|----------|---------------|----------|
| Component State | Local variables | Component-specific state |
| Svelte Stores | `writable()`, `readable()`, `derived()` | Shared state across components |
| Context API | `setContext()`, `getContext()` | Component tree state without props drilling |
| Actions | Custom actions | DOM node interactions |
| Async State | `{#await}` blocks | Handling asynchronous data |

Sources: [rules-new/svelte.mdc:24-31]()

### Svelte Routing and SvelteKit

The rules emphasize SvelteKit as the preferred routing solution:

```mermaid
graph TD
    subgraph "SvelteKit Routing"
        A["routes/"] --> B["+page.svelte"]
        A --> C["+layout.svelte"]
        A --> D["+page.server.js"]
        A --> E["+layout.server.js"]
        A --> F["+page.js"]
        A --> G["+layout.js"]
        A --> H["+error.svelte"]
        
        I["Nested Routes"] --> I1["routes/blog/[slug]/"]
        I1 --> I2["+page.svelte"]
        I1 --> I3["+page.server.js"]
    end
```

Sources: [rules-new/svelte.mdc:40-47]()

### TypeScript Integration

Both Vue and Svelte rules emphasize TypeScript integration for type safety:

```mermaid
flowchart TD
    subgraph "TypeScript Integration"
        subgraph "Vue TypeScript"
            A1["defineComponent()"]
            A2["PropType<T>"]
            A3["Ref<T>"]
            A4["ComputedRef<T>"]
        end
        
        subgraph "Svelte TypeScript"
            B1["Component Props"]
            B2["Event Types"]
            B3["Store Types"]
            B4["Action Types"]
        end
    end
```

Sources: [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:30-32](), [rules-new/svelte.mdc:56-63]()

## Framework Comparison

The following diagram highlights the key differences between Vue 3 Composition API and Svelte:

```mermaid
graph TD
    subgraph "Framework Comparison"
        A["Vue vs Svelte"]
        
        B["Reactivity Model"] --> B1["Vue: Proxy-based"]
        B --> B2["Svelte: Compile-time"]
        
        C["Component Syntax"] --> C1["Vue: Single-File Components"]
        C --> C2["Svelte: Similar SFC but with different syntax"]
        
        D["State Management"] --> D1["Vue: Composition API + Pinia"]
        D --> D2["Svelte: Stores + Context"]
        
        E["Routing"] --> E1["Vue: Vue Router"]
        E --> E2["Svelte: SvelteKit"]
        
        F["Build Size"] --> F1["Vue: Runtime library"]
        F --> F2["Svelte: Compiled away"]
    end
```

Sources: [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:5-12](), [rules-new/svelte.mdc:6-47]()

## Cursor Integration

This diagram shows how the Vue and Svelte `.cursorrules` integrate with Cursor AI to generate framework-specific code:

```mermaid
sequenceDiagram
    participant Developer
    participant CursorAI as "Cursor AI"
    participant Repository as "awesome-cursorrules"
    participant Project as "Project Codebase"
    
    Developer->>Repository: Find Vue/Svelte rules
    Repository-->>Developer: Provide .cursorrules
    Developer->>Project: Place .cursorrules in project root
    Developer->>CursorAI: Request code generation
    
    alt Vue 3 Project
        CursorAI->>Project: Apply Vue 3 Composition API patterns
        CursorAI-->>Developer: Generate setup(), ref(), computed() code
    else Svelte Project
        CursorAI->>Project: Apply Svelte patterns
        CursorAI-->>Developer: Generate reactive declarations, stores, etc.
    end
```

Sources: [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:1-38](), [rules-new/svelte.mdc:1-86]()

## Best Practices Implementation

Both Vue and Svelte rules emphasize several shared best practices:

1. **Component Structure**
   - Keep components small and focused
   - Use proper TypeScript integration
   - Implement proper event handling

2. **Performance Optimization**
   - Lazy loading components
   - Avoiding unnecessary reactivity
   - Proper transition and animation handling

3. **Build and Tooling**
   - Use Vite for development
   - Configure proper build setup
   - Implement code splitting

Sources: [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:30-38](), [rules-new/svelte.mdc:72-86]()

## File Organization Comparison

The table below compares the recommended file organization for Vue and Svelte projects:

| Category | Vue 3 | Svelte/SvelteKit |
|----------|-------|------------------|
| Components | `src/components/` | `src/components/` or `src/lib/components/` |
| Pages/Views | `src/views/` | `src/routes/` |
| State Management | `src/store/` | `src/lib/stores/` |
| Reusable Logic | `src/composables/` | `src/lib/actions/` |
| Routing | `src/router/` | File-based in `src/routes/` |
| Entry Point | `src/main.js` | `src/app.html` & `src/routes/+layout.svelte` |

Sources: [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:14-26](), [rules-new/svelte.mdc:40-47](), [rules-new/svelte.mdc:72-79]()

---

# Page: HTMX

# HTMX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/htmx-basic-cursorrules-prompt-file/.cursorrules](rules/htmx-basic-cursorrules-prompt-file/.cursorrules)
- [rules/htmx-django-cursorrules-prompt-file/.cursorrules](rules/htmx-django-cursorrules-prompt-file/.cursorrules)

</details>



## Purpose and Scope

This document covers the implementation and usage of `.cursorrules` files for HTMX development within the awesome-cursorrules repository. HTMX is a modern JavaScript library that allows you to access AJAX, CSS Transitions, WebSockets, and Server Sent Events directly in HTML, using attributes. This guide focuses on both standalone HTMX implementations and Django integration patterns.

For information about other web development frameworks like React/Next.js, see [React and Next.js](#3.1) or for Vue.js and Svelte, see [Vue and Svelte](#3.3).

## HTMX Architecture Overview

HTMX follows a hypermedia-driven architecture that enables dynamic web applications without heavy JavaScript frameworks. The `.cursorrules` files in this repository provide guidance for implementing HTMX effectively with proper patterns and structure.

```mermaid
flowchart TD
    subgraph "HTMX Architecture"
        H["HTMX Library"] -->|"Provides"| HA["HTML Attributes"]
        HA -->|"Enables"| AJAX["AJAX Requests"]
        HA -->|"Enables"| WS["WebSockets"]
        HA -->|"Enables"| SSE["Server Sent Events"]
        HA -->|"Enables"| CT["CSS Transitions"]
        
        AJAX -->|"Makes"| SR["Server Requests"]
        WS -->|"Establishes"| WSC["WebSocket Connections"]
        SSE -->|"Creates"| SSEC["SSE Connections"]
        
        SR -->|"Returns"| HTML["HTML Content"]
        WSC -->|"Streams"| HTML
        SSEC -->|"Streams"| HTML
        
        HTML -->|"Updates via"| DOM["DOM Manipulation"]
    end
```

Sources: [rules/htmx-basic-cursorrules-prompt-file/.cursorrules:5-12]()

## Basic HTMX .cursorrules

The basic HTMX `.cursorrules` file provides guidance for implementing HTMX in a standard web application. It focuses on best practices for attribute usage, folder structure, and additional implementation guidelines.

### Core HTMX Attributes

The following table summarizes the essential HTMX attributes recommended in the `.cursorrules`:

| Attribute | Purpose |
|-----------|---------|
| `hx-get` | Makes GET requests to retrieve content |
| `hx-post` | Makes POST requests to submit data |
| `hx-trigger` | Specifies events that trigger requests |
| `hx-swap` | Controls how content is swapped in the DOM |
| `hx-target` | Specifies where to swap content |
| `hx-indicator` | Shows loading indicators during requests |

### Recommended Folder Structure

```mermaid
graph TD
    subgraph "Basic HTMX Project Structure"
        root["src/"] --> templates["templates/"]
        root --> static["static/"]
        static --> css["css/"]
        static --> js["js/"]
        root --> app["app.py"]
    end
```

Sources: [rules/htmx-basic-cursorrules-prompt-file/.cursorrules:16-23]()

### Additional Implementation Guidelines

The `.cursorrules` file recommends several additional best practices for HTMX implementation:

1. Use semantic HTML5 elements
2. Implement proper CSRF protection
3. Utilize HTMX extensions when needed
4. Use `hx-boost` for full page navigation
5. Implement proper error handling
6. Follow progressive enhancement principles
7. Use server-side templating (e.g., Jinja2, Handlebars)

Sources: [rules/htmx-basic-cursorrules-prompt-file/.cursorrules:27-35]()

## HTMX with Django Integration

The repository also provides specific guidance for integrating HTMX with Django projects, addressing the unique characteristics of this combination.

### Django-HTMX Integration Architecture

```mermaid
flowchart TD
    subgraph "Django-HTMX Architecture"
        Client["Browser"]
        
        subgraph "Django Backend"
            URLs["urls.py"]
            Views["views.py"]
            Models["models.py"]
            Templates["templates/"]
            Middleware["Middleware"]
        end
        
        Client -->|"1. HTMX Request"| Middleware
        Middleware -->|"2. Process Request"| URLs
        URLs -->|"3. Route"| Views
        Views -->|"4. Query"| Models
        Models -->|"5. Return Data"| Views
        Views -->|"6. Render"| Templates
        Templates -->|"7. HTML Response"| Client
        Client -->|"8. HTMX DOM Update"| Client
    end
```

Sources: [rules/htmx-django-cursorrules-prompt-file/.cursorrules:5-12]()

### Django Project Structure

```mermaid
graph TD
    subgraph "Django-HTMX Project Structure"
        root["project_name/"] --> app["app_name/"]
        root --> project_config["project_name/"]
        root --> manage["manage.py"]
        
        app --> templates["templates/"]
        app --> static["static/"]
        app --> models["models.py"]
        app --> views["views.py"]
        app --> urls["urls.py"]
        
        static --> css["css/"]
        static --> js["js/"]
        
        project_config --> settings["settings.py"]
        project_config --> main_urls["urls.py"]
    end
```

Sources: [rules/htmx-django-cursorrules-prompt-file/.cursorrules:16-30]()

### Django-HTMX Request-Response Flow

The following diagram illustrates the request-response flow in a Django-HTMX application:

```mermaid
sequenceDiagram
    participant Browser
    participant HXTrigger as "hx-trigger attribute"
    participant Django as "Django View"
    participant Template as "Django Template"
    
    Browser->>HXTrigger: User interaction triggers event
    HXTrigger->>Django: AJAX request with hx-* headers
    Django->>Django: Process request through middleware
    Django->>Django: View processes request
    Django->>Template: Render template fragment
    Template->>Django: Return HTML fragment
    Django->>Browser: Return HTML response
    Browser->>Browser: HTMX swaps DOM content
```

Sources: [rules/htmx-django-cursorrules-prompt-file/.cursorrules:34-42]()

## Django-HTMX Best Practices

The Django integration `.cursorrules` file recommends several specific best practices:

1. Use Django's template system with HTMX attributes
2. Implement Django forms for form handling
3. Utilize Django's URL routing system
4. Use Django's class-based views for HTMX responses
5. Implement Django ORM for database operations
6. Utilize Django's middleware for request/response processing
7. Use Django's template tags with HTMX attributes
8. Implement proper CSRF protection with Django's built-in features
9. Utilize Django's `HttpResponse` for HTMX-specific responses
10. Use Django's form validation for HTMX requests
11. Implement proper error handling and logging
12. Follow Django's best practices for project structure
13. Use Django's staticfiles app for managing static assets

Sources: [rules/htmx-django-cursorrules-prompt-file/.cursorrules:5-12](), [rules/htmx-django-cursorrules-prompt-file/.cursorrules:34-42]()

## HTMX Component Interaction

The following diagram illustrates how different HTMX components interact in a typical application:

```mermaid
graph TD
    subgraph "HTMX Component Interaction"
        hxGet["hx-get attribute"] -->|"Triggers"| ajaxGet["AJAX GET Request"]
        hxPost["hx-post attribute"] -->|"Triggers"| ajaxPost["AJAX POST Request"]
        
        ajaxGet -->|"Specifies"| hxTarget["hx-target attribute"]
        ajaxPost -->|"Specifies"| hxTarget
        
        hxTrigger["hx-trigger attribute"] -->|"Defines when to trigger"| ajaxGet
        hxTrigger -->|"Defines when to trigger"| ajaxPost
        
        ajaxGet -->|"Shows"| hxIndicator["hx-indicator attribute"]
        ajaxPost -->|"Shows"| hxIndicator
        
        hxTarget -->|"Determines"| hxSwap["hx-swap attribute"]
        hxSwap -->|"Controls"| domUpdate["DOM Update Strategy"]
    end
```

Sources: [rules/htmx-basic-cursorrules-prompt-file/.cursorrules:5-12]()

## CSRF Protection in HTMX Applications

One important aspect of HTMX applications is proper CSRF protection, especially for POST requests:

```mermaid
sequenceDiagram
    participant Browser
    participant Server
    participant HTMX as "HTMX Library"
    participant CSRF as "CSRF Protection"
    
    Server->>Browser: Initial page load with CSRF token
    Browser->>HTMX: User interaction triggers HTMX request
    HTMX->>CSRF: Include CSRF token in request headers
    CSRF->>Server: Request with CSRF token
    Server->>Server: Validate CSRF token
    Server->>Browser: Return HTML response
    Browser->>Browser: HTMX updates DOM
```

Sources: [rules/htmx-basic-cursorrules-prompt-file/.cursorrules:29](), [rules/htmx-django-cursorrules-prompt-file/.cursorrules:36]()

## Progressive Enhancement with HTMX

The `.cursorrules` files emphasize the importance of progressive enhancement when using HTMX:

```mermaid
graph TD
    subgraph "Progressive Enhancement Layers"
        html["Semantic HTML5"] -->|"Foundation"| css["CSS Styling"]
        css -->|"Enhancement"| js["Basic JavaScript"]
        js -->|"Enhancement"| htmx["HTMX Functionality"]
        htmx -->|"Optional Enhancement"| ext["HTMX Extensions"]
    end
```

Sources: [rules/htmx-basic-cursorrules-prompt-file/.cursorrules:28](), [rules/htmx-basic-cursorrules-prompt-file/.cursorrules:33]()

## Conclusion

The HTMX `.cursorrules` files in this repository provide comprehensive guidance for implementing HTMX both as a standalone library and in integration with Django. By following these rules, developers can ensure consistent implementation patterns, proper project structure, and adherence to best practices when using HTMX with Cursor AI.

For backend-specific aspects of web development, see [Backend Development Rules](#5).

---

# Page: Mobile Development Rules

# Mobile Development Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules](rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules](rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)
- [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules](rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules)
- [rules/uikit-guidelines-cursorrules-prompt-file/README.md](rules/uikit-guidelines-cursorrules-prompt-file/README.md)

</details>



## Purpose and Scope

This document outlines the standards and best practices for mobile application development using Cursor AI across various platforms and frameworks. It covers native Android development with Jetpack Compose, iOS development with UIKit, and cross-platform development with Flutter and React Native. These rules are designed to help developers generate consistent, maintainable, and high-quality mobile application code using Cursor AI.

For platform-specific implementation details, see:
- [Android and Flutter](#4.1)
- [iOS UIKit](#4.2)
- [React Native](#4.3)

Sources: [README.md:127-134]()

## Mobile Platforms and Frameworks Overview

The awesome-cursorrules repository provides specialized rules for the following mobile development platforms and frameworks:

| Platform | Framework/Tools | Primary File Path |
|----------|----------------|-------------------|
| Android  | Jetpack Compose | rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules |
| iOS      | UIKit | rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules |
| Cross-platform | Flutter | rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules |
| Cross-platform | React Native Expo | rules/react-native-expo-cursorrules-prompt-file/.cursorrules |
| Testing  | Expo, Jest, Detox | rules/typescript-expo-jest-detox-cursorrules-prompt-file/.cursorrules |

Sources: [README.md:129-133]()

## Mobile Development Architecture

### Cross-Platform Architecture Patterns

Mobile development rules in this repository generally follow clean architecture principles across all platforms, with appropriate adaptations for each platform's specific paradigms.

```mermaid
flowchart TB
    subgraph "Mobile Development Architecture"
        UI["UI Layer"]
        Presentation["Presentation Layer"]
        Domain["Domain Layer"]
        Data["Data Layer"]
        
        UI --> Presentation
        Presentation --> Domain
        Domain --> Data
    end

    subgraph "Implementation"
        AndroidUI["Jetpack Compose\nComponents"]
        iOSUI["UIKit Views"]
        FlutterUI["Flutter Widgets"]
        ReactUI["React Native\nComponents"]
        
        AndroidPresentation["Android ViewModel"]
        iOSPresentation["iOS ViewController"]
        FlutterPresentation["Flutter BLoC"]
        ReactPresentation["React Hooks"]
        
        DomainImpl["Use Cases\nBusiness Logic"]
        DataImpl["Repositories\nData Sources"]
        
        AndroidUI --> AndroidPresentation
        iOSUI --> iOSPresentation
        FlutterUI --> FlutterPresentation
        ReactUI --> ReactPresentation
        
        AndroidPresentation & iOSPresentation & FlutterPresentation & ReactPresentation --> DomainImpl
        DomainImpl --> DataImpl
    end
```

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:10-20](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:11-20]()

## Platform-Specific Guidelines

### Android (Jetpack Compose)

Cursor AI rules for Android development focus on implementing Material Design 3, clean architecture, and modern Android development practices with Jetpack Compose.

Key principles include:
- Implementing clean architecture with domain, data, and presentation layers
- Using Kotlin coroutines and Flow for asynchronous operations
- Following unidirectional data flow with ViewModel and UI State
- Using proper Compose navigation and state management

```mermaid
graph TD
    subgraph "Android Jetpack Compose Structure"
        AppModule["AppModule"]
        FeatureModule["FeatureModule"]
        
        AppModule --> FeatureModule
        
        subgraph "Feature Implementation"
            DataLayer["Data Layer\n- Repository\n- DataSource\n- Models"]
            DomainLayer["Domain Layer\n- UseCases\n- Models\n- Repository Interface"]
            PresentationLayer["Presentation Layer\n- Screens\n- Components\n- ViewModel"]
            
            DataLayer --> DomainLayer
            DomainLayer --> PresentationLayer
        end
    end
```

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:9-20](), [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:26-52]()

### iOS (UIKit)

Rules for iOS development with UIKit emphasize programmatic UI creation, Auto Layout with SnapKit, and proper use of closures for event handling.

Key principles include:
- Implementing responsive layouts using SnapKit
- Creating UI programmatically (avoiding Storyboards/XIBs)
- Following MVC/MVVM principles for UI components
- Using closure-based event handling

```mermaid
graph TD
    subgraph "iOS UIKit Architecture"
        Controller["ViewController"]
        Factory["UIComponent Factory"]
        View["Custom UIView"]
        Model["Model/DTO"]
        
        Controller --> Model
        Controller --> Factory
        Factory --> View
        
        subgraph "Event Flow"
            View -- "didTapButton?(self)" --> Controller
            Controller -- "Updates" --> Model
            Controller -- "Updates UI" --> View
        end
    end
```

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:7-25](), [rules/uikit-guidelines-cursorrules-prompt-file/README.md:8-22]()

### Flutter

For Flutter development, Cursor AI rules focus on implementing clean architecture with BLoC pattern, proper widget composition, and Material 3 design principles.

Key principles include:
- Using Flutter 3.x features and Material 3 design
- Implementing clean architecture with BLoC pattern
- Following proper state management principles
- Proper widget composition and performance optimization

```mermaid
graph TD
    subgraph "Flutter Architecture"
        Main["main.dart"]
        Feature["Feature Module"]
        
        Main --> Feature
        
        subgraph "Feature Implementation"
            DataLayer["Data Layer\n- DataSources\n- Models\n- Repositories"]
            DomainLayer["Domain Layer\n- Entities\n- Repositories Interface\n- UseCases"]
            PresentationLayer["Presentation Layer\n- BLoC\n- Pages\n- Widgets"]
            
            DataLayer --> DomainLayer
            DomainLayer --> PresentationLayer
        end
    end
```

Sources: [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:9-20](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:26-53]()

## Project Structure Standards

The repository provides recommended project structures for each mobile platform while emphasizing adaptability to existing project architectures. Here's a comparison of the recommended directory structures:

| Android (Jetpack Compose) | Flutter | Purpose |
|---------------------------|---------|---------|
| data/repository/ | features/feature_name/data/repositories/ | Data access layer implementations |
| data/datasource/ | features/feature_name/data/datasources/ | Data sources (API, local DB) |
| data/models/ | features/feature_name/data/models/ | Data transfer objects |
| domain/usecases/ | features/feature_name/domain/usecases/ | Business logic encapsulation |
| domain/models/ | features/feature_name/domain/entities/ | Domain models |
| domain/repository/ | features/feature_name/domain/repositories/ | Repository interfaces |
| presentation/screens/ | features/feature_name/presentation/pages/ | UI screens/pages |
| presentation/components/ | features/feature_name/presentation/widgets/ | Reusable UI components |
| presentation/viewmodels/ | features/feature_name/presentation/bloc/ | State management |
| presentation/theme/ | core/theme/ | Theming and styling |
| utils/ | core/utils/ | Utility functions |

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:26-52](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:26-53]()

## UI Development Guidelines

### Comparison of UI Component Systems

```mermaid
graph LR
    subgraph "Mobile UI Component Systems"
        AndroidUI["Android UI\nJetpack Compose"]
        iOSUI["iOS UI\nUIKit"]
        FlutterUI["Flutter UI\nWidgets"]
        ReactUI["React Native UI\nComponents"]
        
        subgraph "Component Composition"
            AndroidComp["Composable\nFunctions"]
            iOSComp["UIView\nSubclasses"]
            FlutterComp["StatelessWidget\nStatefulWidget"]
            ReactComp["Functional\nComponents"]
        end
        
        AndroidUI --> AndroidComp
        iOSUI --> iOSComp
        FlutterUI --> FlutterComp
        ReactUI --> ReactComp
    end
```

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:54-68](), [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:7-46](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:70-81]()

### Android UI Guidelines

Android UI development with Jetpack Compose follows these key principles:
- Proper use of remember and derivedStateOf
- Recomposition optimization
- Proper composable function naming conventions
- Preview annotations for visual development
- Proper theming with MaterialTheme
- Proper animation patterns

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:54-68]()

### iOS UI Guidelines

UIKit development focuses on the following principles:
- Auto Layout using SnapKit for responsive layouts
- Programmatic UI creation (avoiding Storyboards/XIBs)
- View composition and custom view subclasses for reusability
- Factory or Builder patterns for UI components
- Closure-based event handling for UI interactions

Example of proper event handling with closures in UIKit:
```swift
class SampleView: UIView {
    var didTapButton: ((SampleView) -> Void)?
    private let button = UIButton()
    
    @objc private func buttonTapped() {
        didTapButton?(self)
    }
}
```

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:7-46]()

### Flutter UI Guidelines

Flutter UI development focuses on:
- Keeping widgets small and focused
- Using const constructors when possible
- Proper widget keys implementation
- Proper layout principles
- Widget lifecycle methods
- Accessibility guidelines

Sources: [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:70-81]()

## Performance Optimization

Performance optimization strategies across mobile platforms include:

| Android (Jetpack Compose) | Flutter | iOS (UIKit) |
|---------------------------|---------|-------------|
| Minimize recomposition using proper keys | Keep widgets small and focused | Efficient Auto Layout with SnapKit |
| Lazy loading with LazyColumn and LazyRow | Proper list view optimization | Reuse UI components |
| Efficient image loading | Image caching | Memory management |
| Proper state management | BLoC pattern for state | Closures for callbacks |
| Lifecycle awareness | Widget lifecycle methods | Proper memory management |

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:79-89](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:84-93]()

## Testing Strategies

```mermaid
graph TD
    subgraph "Mobile Testing Pyramid"
        UnitTests["Unit Tests"]
        ComponentTests["Component Tests"]
        IntegrationTests["Integration Tests"]
        E2ETests["End-to-End Tests"]
        
        E2ETests --> IntegrationTests
        IntegrationTests --> ComponentTests
        ComponentTests --> UnitTests
    end
    
    subgraph "Platform Implementation"
        AndroidTest["Android\n- ViewModel Tests\n- Compose UI Tests"]
        iOSTest["iOS\n- ViewController Tests\n- UI Tests"]
        FlutterTest["Flutter\n- BLoC Tests\n- Widget Tests\n- Integration Tests"]
        ReactTest["React Native\n- Jest\n- Detox"]
        
        AndroidTest & iOSTest & FlutterTest & ReactTest --- UnitTests
        AndroidTest & iOSTest & FlutterTest & ReactTest --- ComponentTests
        AndroidTest & iOSTest & FlutterTest & ReactTest --- IntegrationTests
        AndroidTest & iOSTest & FlutterTest & ReactTest --- E2ETests
    end
```

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:69-77](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:97-105](), [README.md:158-159]()

## Conclusion

The Mobile Development Rules provide a comprehensive set of guidelines for generating high-quality mobile application code with Cursor AI across Android, iOS, and cross-platform frameworks. These rules emphasize:

1. Clean architecture principles adapted to each platform's paradigms
2. Modern UI development approaches specific to each framework
3. Consistent project structure with adaptability to existing projects
4. Performance optimization strategies
5. Comprehensive testing approaches

By following these rules, developers can leverage Cursor AI to create maintainable, performant, and high-quality mobile applications while adhering to platform-specific best practices.

For detailed implementation guidelines for specific platforms, refer to the child pages:
- [Android and Flutter](#4.1)
- [iOS UIKit](#4.2)
- [React Native](#4.3)

Sources: [README.md:127-134](), [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules](), [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules]()

---

# Page: Android and Flutter

# Android and Flutter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules](rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules)
- [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules](rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules)

</details>



This document provides detailed guidance on using `.cursorrules` files to enhance Cursor AI code generation for Android (with Jetpack Compose) and Flutter mobile application development. It covers project architecture, best practices, coding standards, and performance optimization techniques specific to these mobile development frameworks.

## Introduction

The `.cursorrules` files for Android Jetpack Compose and Flutter development help maintain consistent code quality while following platform-specific best practices. These rules guide Cursor AI to generate code that adheres to recommended architectural patterns and performance optimizations for mobile applications.

```mermaid
flowchart TD
    subgraph "Mobile Development Rules"
        A["Mobile .cursorrules"]
        B["Android Jetpack Compose"]
        C["Flutter"]
        A --> B
        A --> C
    end
    
    subgraph "Android Jetpack Compose"
        B --> B1["Clean Architecture"]
        B --> B2["Material Design 3"]
        B --> B3["Compose UI Guidelines"]
        B --> B4["Kotlin Coroutines"]
        B --> B5["Hilt Dependency Injection"]
    end
    
    subgraph "Flutter"
        C --> C1["Clean Architecture"]
        C --> C2["BLoC Pattern"]
        C --> C3["Widget Guidelines"]
        C --> C4["GetIt Dependency Injection"]
        C --> C5["GoRouter Navigation"]
    end
```

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:11-20](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:11-20]()

## Android Jetpack Compose

### Architecture and Best Practices

Android Jetpack Compose `.cursorrules` recommend implementing clean architecture with a separation between domain, data, and presentation layers. The architecture follows unidirectional data flow using ViewModels to manage UI state.

Key best practices include:
- Using Material Design 3 components
- Implementing Kotlin coroutines and Flow for asynchronous operations
- Using Hilt for dependency injection
- Following proper state hoisting and composition
- Using Jetpack Compose Navigation for screen management

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:11-20]()

### Project Structure

The recommended project structure for Android Jetpack Compose applications follows clean architecture principles:

```mermaid
graph TD
    subgraph "Android Project Structure"
        A["app/src/main/"]
        A --> B["java/com/package/"]
        A --> C["res/"]
        
        B --> D["data/"]
        B --> E["domain/"]
        B --> F["presentation/"]
        B --> G["di/"]
        B --> H["utils/"]
        
        D --> D1["repository/"]
        D --> D2["datasource/"]
        D --> D3["models/"]
        
        E --> E1["usecases/"]
        E --> E2["models/"]
        E --> E3["repository/"]
        
        F --> F1["screens/"]
        F --> F2["components/"]
        F --> F3["theme/"]
        F --> F4["viewmodels/"]
        
        C --> C1["values/"]
        C --> C2["drawable/"]
        C --> C3["mipmap/"]
    end
```

**Component Relationships in Android Jetpack Compose**

```mermaid
flowchart LR
    subgraph "Data Flow in Jetpack Compose"
        A["Repository"] -->|"provides data"| B["UseCase"]
        B -->|"processes data"| C["ViewModel"]
        C -->|"exposes UIState"| D["Composable UI"]
        D -->|"user events"| E["Intent/Event"]
        E -->|"triggers"| C
    end
    
    subgraph "State Management"
        F["remember{}"]
        G["mutableStateOf()"]
        H["derivedStateOf()"]
        I["collectAsState()"]
    end
    
    subgraph "UI Components"
        J["MaterialTheme"]
        K["Surface"]
        L["Scaffold"]
        M["LazyColumn/LazyRow"]
    end
```

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:26-52]()

### Compose UI Guidelines

Jetpack Compose UI development follows these key principles:

| Guideline | Description |
|-----------|-------------|
| State Management | Use `remember` and `derivedStateOf` for efficient state management |
| Recomposition | Implement proper optimization to prevent unnecessary recompositions |
| Modifiers | Follow correct modifier ordering for predictable UI behavior |
| Naming Conventions | Use descriptive names for composable functions |
| Previews | Implement proper preview annotations for UI development |
| Error Handling | Support loading states and error handling in the UI |
| Theming | Use MaterialTheme for consistent styling |
| Accessibility | Follow accessibility guidelines for inclusive UIs |

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:56-67]()

### Testing and Performance Guidelines

**Testing Approach:**
- Write unit tests for ViewModels and UseCases
- Implement UI tests using the Compose testing framework
- Use fake repositories for testing
- Apply proper coroutine dispatchers for testing

**Performance Optimization:**
- Minimize recomposition using proper keys
- Use `LazyColumn` and `LazyRow` for efficient list rendering
- Implement efficient image loading
- Use proper state management to prevent unnecessary updates
- Follow lifecycle awareness and proper memory management

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:71-89]()

## Flutter Development

### Architecture and Best Practices

Flutter `.cursorrules` recommend implementing clean architecture with the BLoC (Business Logic Component) pattern for state management. The architecture separates concerns between data, domain, and presentation layers.

Key best practices include:
- Using Flutter 3.x features and Material 3 design
- Following proper state management principles with BLoC
- Implementing dependency injection using GetIt
- Using GoRouter for navigation
- Following platform-specific design guidelines

Sources: [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:11-20]()

### Project Structure

The recommended project structure for Flutter applications follows feature-based organization with clean architecture:

```mermaid
graph TD
    subgraph "Flutter Project Structure"
        A["lib/"]
        A --> B["core/"]
        A --> C["features/"]
        A --> D["l10n/"]
        A --> E["main.dart"]
        
        B --> B1["constants/"]
        B --> B2["theme/"]
        B --> B3["utils/"]
        B --> B4["widgets/"]
        
        C --> C1["feature_name/"]
        C1 --> C2["data/"]
        C1 --> C3["domain/"]
        C1 --> C4["presentation/"]
        
        C2 --> C21["datasources/"]
        C2 --> C22["models/"]
        C2 --> C23["repositories/"]
        
        C3 --> C31["entities/"]
        C3 --> C32["repositories/"]
        C3 --> C33["usecases/"]
        
        C4 --> C41["bloc/"]
        C4 --> C42["pages/"]
        C4 --> C43["widgets/"]
    end
```

**Flutter BLoC Pattern and Data Flow**

```mermaid
flowchart LR
    subgraph "BLoC Pattern Implementation"
        A["Repository"] -->|"provides data"| B["UseCase"]
        B -->|"processes data"| C["BLoC"]
        C -->|"emits states"| D["UI Widgets"]
        D -->|"user events"| E["BLoC Events"]
        E -->|"triggers"| C
    end
    
    subgraph "State Management"
        F["BlocBuilder"]
        G["BlocListener"]
        H["BlocConsumer"]
        I["BlocProvider"]
    end
    
    subgraph "UI Components"
        J["MaterialApp"]
        K["Scaffold"]
        L["Container"]
        M["ListView.builder"]
    end
```

Sources: [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:26-53]()

### Coding and Widget Guidelines

Flutter development follows these key coding principles:

| Guideline | Description |
|-----------|-------------|
| Null Safety | Use proper null safety practices |
| Error Handling | Implement error handling with Either type |
| Naming Conventions | Follow Flutter naming conventions |
| Routing | Implement proper routing using GoRouter |
| State Management | Follow BLoC pattern for state management |
| Dependency Injection | Use GetIt for service locator pattern |
| Widget Construction | Keep widgets small, focused, and use const constructors |
| Layout Principles | Follow proper layout techniques |
| Widget Lifecycle | Use appropriate widget lifecycle methods |
| Accessibility | Implement proper accessibility features |

Sources: [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:57-81]()

### Performance and Testing Guidelines

**Performance Optimization:**
- Implement proper image caching
- Use list view optimization techniques
- Optimize build methods
- Follow appropriate state management patterns
- Implement proper memory management
- Use platform channels efficiently

**Testing Approach:**
- Write unit tests for business logic
- Implement widget tests for UI components
- Use integration tests for feature validation
- Apply proper mocking strategies
- Ensure adequate test coverage

Sources: [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:85-105]()

## Comparison: Android Jetpack Compose vs Flutter

```mermaid
graph TB
    subgraph "Architectural Comparison"
        A["Clean Architecture"]
        A --> B["Android Jetpack Compose"]
        A --> C["Flutter"]
        
        B --> B1["ViewModel + State"]
        C --> C1["BLoC Pattern"]
        
        B --> B2["Hilt DI"]
        C --> C2["GetIt DI"]
        
        B --> B3["Compose Navigation"]
        C --> C3["GoRouter"]
        
        B --> B4["Kotlin Coroutines + Flow"]
        C --> C4["Dart Streams + Futures"]
    end
```

| Aspect | Android Jetpack Compose | Flutter |
|--------|-------------------------|---------|
| **Language** | Kotlin | Dart |
| **UI Paradigm** | Declarative UI with Composables | Declarative UI with Widgets |
| **State Management** | ViewModel with UI State | BLoC Pattern |
| **Dependency Injection** | Hilt | GetIt |
| **Navigation** | Compose Navigation | GoRouter |
| **Asynchronous Operations** | Coroutines and Flow | Futures and Streams |
| **Layout System** | Compose Layout | Flutter Layout (Flex-based) |
| **Theming** | Material Design 3 | Material Design / Cupertino |

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:11-20](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:11-20]()

## Implementation Flexibility

Both Android Jetpack Compose and Flutter `.cursorrules` emphasize flexibility in adapting to existing project structures. While they provide recommended architectural patterns and best practices, they should not be enforced if a project follows a different organization. The primary goal is to maintain consistency with the existing project architecture while applying framework-specific best practices.

Sources: [rules/android-jetpack-compose-cursorrules-prompt-file/.cursorrules:3-7](), [rules/flutter-app-expert-cursorrules-prompt-file/.cursorrules:3-7]()

---

# Page: iOS UIKit

# iOS UIKit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules](rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules)
- [rules/uikit-guidelines-cursorrules-prompt-file/README.md](rules/uikit-guidelines-cursorrules-prompt-file/README.md)

</details>



This document provides guidelines for creating iOS applications using UIKit with Cursor AI assistant following the `.cursorrules` standards. It covers Auto Layout with SnapKit, programmatic UI development (without Storyboard/XIB), architectural patterns, and closure-based event handling. For mobile development with Android and Flutter, see [Android and Flutter](#4.1), and for React Native development, see [React Native](#4.3).

## Purpose and Scope

The UIKit guidelines for Cursor AI are designed to enforce consistent, maintainable, and scalable iOS application development. These rules ensure generated code follows Apple's best practices while incorporating modern approaches to UIKit development. The guidelines specifically target:

- Responsive layout implementation with SnapKit
- Programmatic UI creation without Storyboards/XIBs
- Proper architectural patterns (MVC/MVVM)
- Standardized event handling mechanisms
- Code organization for maintainability

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/README.md:9-10](), [rules/uikit-guidelines-cursorrules-prompt-file/README.md:13-22]()

## UIKit Design Principles

The `.cursorrules` for UIKit enforce four fundamental design principles that should be followed for all iOS development:

### Auto Layout with SnapKit

All UI layouts must be implemented using SnapKit instead of raw NSLayoutConstraint for improved readability and maintainability. Layouts should properly support Dynamic Type and respect Safe Areas.

```mermaid
graph TD
    subgraph "Auto Layout Implementation"
        A["UIView Component"] -->|"configures"| B["SnapKit Constraints"]
        B -->|"respects"| C["Safe Area"]
        B -->|"supports"| D["Dynamic Type"]
    end
```

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:8]()

### Programmatic UI Development

All UI components must be created programmatically in code rather than using Interface Builder (Storyboards/XIBs). This approach promotes:

- Better version control management
- Improved reusability through view composition
- Custom view subclasses for reusable components
- Easier testing and maintenance

```mermaid
graph TD
    subgraph "Programmatic UI Hierarchy"
        A["UIViewController"] -->|"composes"| B["Container UIViews"]
        B -->|"contains"| C["Custom UIView Subclasses"]
        C -->|"contains"| D["UIKit Components"]
        D -->|"example"| E["UIButton"]
        D -->|"example"| F["UILabel"]
        D -->|"example"| G["UITableView"]
    end
```

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:9]()

### Architectural Pattern Implementation

The UIKit guidelines enforce separation between UI components and data models following MVC/MVVM principles. UI components must not directly access models or DTOs, instead using ViewController, Factory, or Builder patterns as intermediaries.

#### Factory Pattern Flow

```mermaid
graph LR
    subgraph "Factory Pattern"
        A["ViewController"] -->|"1. retrieves"| B["Model/DTO"]
        A -->|"2. passes to"| C["UIComponentFactory"]
        C -->|"3. creates"| D["UIView Component"]
        D -->|"4. returns configured"| A
    end
```

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:10-25]()

### Event Handling with Closures

UI components must use closures for event handling, and these closures should pass a reference to `self` as a parameter to allow external objects to identify the source component.

```mermaid
sequenceDiagram
    participant V as "UIView Subclass"
    participant B as "UIButton"
    participant VC as "ViewController"
    
    Note over V,B: UI Component Internal
    V->>B: addTarget(self, action: #selector(buttonTapped), for: .touchUpInside)
    B-->>V: buttonTapped() called on tap
    V->>V: didTapButton?(self)
    Note over V,VC: External Communication
    V-->>VC: closure executed with reference to source UIView
    VC->>VC: handle event knowing the source
```

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:27-46]()

## Implementation Architecture

The following diagram illustrates the standard architecture for UIKit application development according to the guidelines:

```mermaid
classDiagram
    class UIViewController {
        -setupUI()
        -bindViewModel()
        -handleViewEvents()
    }
    
    class ViewModel {
        -handleUserInteraction()
        -processBusinessLogic()
    }
    
    class UIComponentFactory {
        +createComponent(model): UIView
    }
    
    class CustomUIView {
        -setupUI()
        +didTapButton: ((CustomUIView) -> Void)?
    }
    
    class Model {
        +properties
    }
    
    UIViewController --> ViewModel: uses
    UIViewController --> UIComponentFactory: uses
    UIComponentFactory --> CustomUIView: creates
    ViewModel --> Model: processes
    CustomUIView ..> UIViewController: sends events via closure
```

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:10-25](), [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:27-46]()

## Pattern Examples

### Factory Pattern Implementation

The Factory pattern prevents UI components from directly accessing data models, enforcing clean architecture principles:

| Recommended (✓) | Not Recommended (✗) |
|-----------------|---------------------|
| `let user = User(name: "Alice", email: "john@example.com")` <br> `let factory = UserFactory()` <br> `let userView = factory.createUserView(user: user)` | `let user = User(name: "Alice", email: "john@example.com")` <br> `let userView = UserView(user: user)` |

In the recommended approach, the `UserView` doesn't access the `User` model directly, maintaining proper separation of concerns according to Apple's MVC principles.

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:12-25]()

### Closure-Based Event Handling

UI components should pass events using closures with a reference to self:

```mermaid
graph TD
    subgraph "SampleView Implementation"
        A["SampleView"] -->|"declares"| B["didTapButton: ((SampleView) -> Void)?"]
        A -->|"has"| C["private button: UIButton"]
        C -->|"triggers"| D["@objc private func buttonTapped()"]
        D -->|"calls"| E["didTapButton?(self)"]
    end
    
    subgraph "ViewController"
        F["viewController"] -->|"assigns"| G["sampleView.didTapButton = { sourceView in ... }"]
    end
```

This pattern allows the receiving object to identify which instance triggered the event, making it especially useful when dealing with collection views or multiple similar components.

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:27-46]()

## UIKit Component Creation Process

The following diagram shows the complete flow of creating and handling a UI component according to the guidelines:

```mermaid
flowchart TD
    subgraph "Component Creation Process"
        A["ViewController"] -->|"1. Gets data"| B["Model/DTO"]
        A -->|"2. Uses"| C["Factory"]
        C -->|"3. Creates"| D["UI Component"]
        D -->|"4. Returns"| A
    end
    
    subgraph "Event Handling Process"
        D -->|"5. User interacts"| E["Internal Event Handler"]
        E -->|"6. Triggers"| F["Closure with self-reference"]
        F -->|"7. Notifies"| A
        A -->|"8. Updates"| B
        A -->|"9. Updates UI if needed"| D
    end
```

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:10-46]()

## Best Practices Summary

| Aspect | Guideline |
|--------|-----------|
| Layout | Use SnapKit exclusively (avoid raw NSLayoutConstraint) |
| UI Creation | Programmatic only (avoid Storyboards/XIBs) |
| Architecture | Follow MVC/MVVM; use Factory pattern |
| Event Handling | Closures with self-reference |
| View Reusability | Create custom UIView subclasses |
| Code Organization | Separate setup functions, private action methods |

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/.cursorrules:7-46](), [rules/uikit-guidelines-cursorrules-prompt-file/README.md:14-21]()

## Production Readiness

The UIKit guidelines support building production-ready iOS applications that follow Apple's submission guidelines. They help implement proper provisioning profiles, entitlements, and compliance measures required for App Store distribution.

Sources: [rules/uikit-guidelines-cursorrules-prompt-file/README.md:5-6]()

---

# Page: React Native

# React Native

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/nextjs-app-router-cursorrules-prompt-file/.cursorrules](rules/nextjs-app-router-cursorrules-prompt-file/.cursorrules)
- [rules/python-fastapi-cursorrules-prompt-file/.cursorrules](rules/python-fastapi-cursorrules-prompt-file/.cursorrules)
- [rules/react-native-expo-cursorrules-prompt-file/.cursorrules](rules/react-native-expo-cursorrules-prompt-file/.cursorrules)

</details>



## Purpose and Scope

This document outlines the best practices, recommended folder structure, and implementation guidelines for React Native applications with Expo as defined in the `.cursorrules` file. It serves as a technical reference for developers using Cursor AI to generate React Native code that follows standardized patterns and best practices.

For information about Android and Flutter development, see [Android and Flutter](#4.1). For iOS native development with UIKit, see [iOS UIKit](#4.2).

## React Native with Expo Overview

React Native with Expo is a framework for building cross-platform mobile applications using JavaScript/TypeScript and React. The `.cursorrules` file defines standards to ensure consistent, high-quality React Native development.

```mermaid
graph TD
    A["React Native with Expo"] --> B["Components"]
    A --> C["Navigation"]
    A --> D["State Management"]
    A --> E["Expo SDK Features"]
    
    B --> B1["Functional Components"]
    B --> B2["Custom Hooks"]
    
    C --> C1["React Navigation"]
    
    D --> D1["Context API"]
    D --> D2["Redux/MobX"]
    
    E --> E1["Asset System"]
    E --> E2["Push Notifications"]
    E --> E3["OTA Updates"]
    E --> E4["Secure Store"]
```

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:5-12]()

## Best Practices

The `.cursorrules` file defines specific best practices for React Native development with Expo:

| Practice | Description |
|----------|-------------|
| Functional Components | Use functional components with React hooks instead of class components |
| Expo SDK Features | Utilize Expo's built-in APIs and services when available |
| React Navigation | Implement proper navigation structure using React Navigation |
| Asset Management | Use Expo's asset system for managing images and fonts |
| Error Handling | Implement proper error boundaries and crash reporting |
| Push Notifications | Utilize Expo's push notification system for user engagement |

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:5-12]()

## Project Structure

The `.cursorrules` file recommends a specific folder structure for organizing React Native projects:

```mermaid
graph TD
    A["Project Root"] --> B["assets/"]
    A --> C["src/"]
    A --> D["App.js"]
    A --> E["app.json"]
    
    C --> F["components/"]
    C --> G["screens/"]
    C --> H["navigation/"]
    C --> I["hooks/"]
    C --> J["utils/"]
    
    F --> F1["Reusable UI components"]
    G --> G1["Screen-level components"]
    H --> H1["Navigation configuration"]
    I --> I1["Custom React hooks"]
    J --> J1["Helper functions"]
```

This structure separates concerns and improves code organization:
- `assets/`: Static resources (images, fonts)
- `src/components/`: Reusable UI components
- `src/screens/`: Full-screen components
- `src/navigation/`: Navigation configuration
- `src/hooks/`: Custom React hooks
- `src/utils/`: Utility functions
- `App.js`: Application entry point
- `app.json`: Expo configuration

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:16-26]()

## Component Architecture

Recommended React Native component architecture follows modern React patterns:

```mermaid
flowchart TD
    A["App.js"] --> B["Navigation Container"]
    B --> C["Screen Navigators"]
    C --> D["Screen Components"]
    D --> E["UI Components"]
    
    D --> F["Hooks"]
    F --> F1["useState"]
    F --> F2["useEffect"]
    F --> F3["useContext"]
    F --> F4["Custom Hooks"]
    
    E --> G["Styled Components"]
    G --> G1["StyleSheet.create()"]
```

The architecture emphasizes:
- Functional components with hooks instead of class components
- Separation of UI components from business logic
- Custom hooks for reusable logic
- StyleSheet API for performance-optimized styling

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:6](), [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:32]()

## Development Guidelines

### TypeScript Integration

The `.cursorrules` file recommends using TypeScript for type safety:

```mermaid
flowchart TD
    A["TypeScript Integration"] --> B["Type Definitions"]
    A --> C["Interface Declarations"]
    A --> D["Type Checking"]
    
    B --> B1["Component Props"]
    B --> B2["State Types"]
    B --> B3["API Responses"]
    
    C --> C1["export interface Props {...}"]
    
    D --> D1["Type Assertions"]
    D --> D2["Generic Types"]
```

TypeScript provides:
- Type definitions for component props
- Interface declarations for data structures
- Type checking for API responses
- Improved code completion and documentation

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:31]()

### Styling Best Practices

The `.cursorrules` file recommends using `StyleSheet` for component styling:

| Styling Approach | Implementation |
|------------------|----------------|
| StyleSheet API | `StyleSheet.create()` for optimized styles |
| Component-level styling | Define styles within component files |
| Theme-based styling | Use constants for colors, spacing, typography |
| Vector icons | Utilize Expo's vector icons package |

Examples of proper styling pattern:
- Define styles with `StyleSheet.create()`
- Reference styles via the styles object
- Use theme constants for consistency

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:32](), [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:33]()

### Navigation Implementation

React Navigation is the recommended solution for handling navigation:

```mermaid
flowchart TD
    A["React Navigation"] --> B["Navigator Types"]
    A --> C["Navigation Actions"]
    A --> D["Screen Options"]
    
    B --> B1["Stack Navigator"]
    B --> B2["Tab Navigator"]
    B --> B3["Drawer Navigator"]
    
    C --> C1["navigation.navigate()"]
    C --> C2["navigation.goBack()"]
    C --> C3["navigation.reset()"]
    
    D --> D1["Screen Headers"]
    D --> D2["Tab Icons"]
    D --> D3["Transitions"]
```

The implementation pattern includes:
- Setting up a navigation container
- Defining navigators and screens
- Implementing navigation actions using hooks
- Configuring screen options and transitions

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:8]()

## Expo-specific Features

### Asset Management

```mermaid
flowchart TD
    A["Expo Asset System"] --> B["Image Loading"]
    A --> C["Font Loading"]
    A --> D["Resource Caching"]
    
    B --> B1["require('./assets/image.png')"]
    B --> B2["Asset.fromModule()"]
    
    C --> C1["useFonts() hook"]
    C --> C2["Font.loadAsync()"]
    
    D --> D1["Asset Preloading"]
    D --> D2["Cache Management"]
```

The `.cursorrules` file recommends using Expo's asset system for:
- Loading and caching images
- Managing custom fonts
- Organizing static resources
- Optimizing asset loading performance

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:9]()

### Push Notifications

Expo provides a unified API for implementing push notifications:

```mermaid
sequenceDiagram
    participant App as "React Native App"
    participant Expo as "Expo Push Service"
    participant User as "User Device"
    
    App->>Expo: "registerForPushNotificationsAsync()"
    Expo-->>App: "Return push token"
    App->>Backend: "Send token to server"
    
    Note over Backend,Expo: Later when sending notification
    
    Backend->>Expo: "Send notification with token"
    Expo->>User: "Deliver notification"
    User->>App: "User interacts with notification"
    App->>App: "Handle notification response"
```

The implementation includes:
- Requesting permissions
- Registering for push tokens
- Handling incoming notifications
- Responding to user interactions

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:11]()

### OTA Updates

Over-the-Air updates allow deploying changes without app store reviews:

```mermaid
flowchart TD
    A["Expo OTA Updates"] --> B["Update Configuration"]
    A --> C["Update Methods"]
    A --> D["Update Handling"]
    
    B --> B1["app.json settings"]
    
    C --> C1["expo publish"]
    C --> C2["EAS Update"]
    
    D --> D1["Updates.checkForUpdateAsync()"]
    D --> D2["Updates.fetchUpdateAsync()"]
    D --> D3["Updates.reloadAsync()"]
```

The `.cursorrules` file recommends implementing OTA updates for:
- Quickly deploying bug fixes
- Rolling out new features
- A/B testing
- Phased rollouts

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:37]()

## Data Storage and Security

### Secure Data Handling

```mermaid
flowchart TD
    A["Secure Data Handling"] --> B["Secure Storage"]
    A --> C["Authentication"]
    A --> D["Network Security"]
    
    B --> B1["SecureStore.setItemAsync()"]
    B --> B2["SecureStore.getItemAsync()"]
    
    C --> C1["Token Management"]
    C --> C2["Biometrics"]
    
    D --> D1["HTTPS"]
    D --> D2["Request Encryption"]
```

The `.cursorrules` file recommends:
- Using Expo's SecureStore for sensitive data
- Implementing proper authentication flows
- Securing network requests
- Following security best practices

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:34]()

### Offline Support

```mermaid
flowchart TD
    A["Offline Support"] --> B["Local Storage"]
    A --> C["Network Detection"]
    A --> D["Sync Strategies"]
    
    B --> B1["AsyncStorage"]
    B --> B2["SQLite"]
    
    C --> C1["NetInfo API"]
    
    D --> D1["Queue Operations"]
    D --> D2["Conflict Resolution"]
```

The `.cursorrules` file recommends implementing offline support through:
- Local data persistence
- Network connectivity detection
- Synchronization strategies
- Offline-first architecture

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:35]()

## Performance Optimization

The `.cursorrules` file emphasizes following React Native performance best practices:

| Area | Optimization Techniques |
|------|-------------------------|
| Component Rendering | Memoization, PureComponent, shouldComponentUpdate |
| List Rendering | FlatList with optimized props, windowing |
| Asset Loading | Proper image sizing, caching |
| JavaScript | Avoid bridge crossing, use Hermes engine |
| Animation | Use Animated API, native driver |

Following these practices helps ensure smooth performance across various devices.

Sources: [rules/react-native-expo-cursorrules-prompt-file/.cursorrules:36]()

## Summary

The React Native `.cursorrules` file provides a comprehensive set of guidelines for developing React Native applications with Expo using Cursor AI. Following these rules ensures consistent, high-quality code that adheres to modern best practices for mobile development.

Key takeaways:
- Use functional components with hooks
- Follow the recommended folder structure
- Implement proper styling with StyleSheet
- Utilize Expo SDK features appropriately
- Implement proper navigation with React Navigation
- Follow performance best practices
- Utilize TypeScript for type safety

By adhering to these guidelines, developers can create maintainable, performant React Native applications with Expo.

---

# Page: Backend Development Rules

# Backend Development Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules-new/node-express.mdc](rules-new/node-express.mdc)
- [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)
- [rules/aspnet-abp-cursorrules-prompt-file/README.md](rules/aspnet-abp-cursorrules-prompt-file/README.md)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules](rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md](rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md)

</details>



This document outlines the best practices, patterns, and guidelines for backend development using various frameworks and technologies supported in the awesome-cursorrules repository. It focuses on architectural principles, code organization, and framework-specific conventions to ensure high-quality, maintainable backend implementations. For specific language-based rules, see [Language-Specific Rules](#7).

Sources: [README.md:96-126]()

## Backend Development Framework Overview

The awesome-cursorrules repository supports various backend development frameworks and technologies, each with its own set of best practices and conventions. The following diagram illustrates the primary backend technologies covered:

```mermaid
graph TD
    A["Backend Development"] --> B["Traditional Frameworks"]
    A --> C["Serverless & BaaS"]
    
    B --> D["Node.js/Express"]
    B --> E["ASP.NET Core/ABP"]
    B --> F["Python Backends"]
    
    F --> G["FastAPI"]
    F --> H["Django & Flask"]
    F --> I["Python LLM/ML"]
    
    C --> J["Convex"]
    C --> K["Netlify Functions"]
    
    D --> L["API Controllers"]
    D --> M["Middleware"]
    D --> N["Database Connectors"]
    
    E --> O["Application Services"]
    E --> P["Domain Services"]
    E --> Q["Repositories"]
    
    G --> R["Pydantic Models"]
    G --> S["Dependency Injection"]
    G --> T["Async Handlers"]
    
    J --> U["Queries & Mutations"]
    J --> V["Actions"]
    J --> W["Scheduled Jobs"]
    
    K --> X["Serverless Functions"]
    K --> Y["Edge Functions"]
    K --> Z["Background Functions"]
```

Sources: [README.md:97-126](), [rules/convex-cursorrules-prompt-file/.cursorrules:6-108](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:15-94](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:1-50](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:10-31]()

## Common Backend Architecture Principles

Regardless of the specific technology stack, backend systems should follow these core architectural principles:

```mermaid
flowchart TD
    A["Client Request"] --> B["API Gateway/Router"]
    B --> C["Request Validation"]
    C --> D["Authentication/Authorization"]
    D --> E["Controller/Handler"]
    E --> F["Business Logic Layer"]
    F --> G["Data Access Layer"]
    G --> H["Database"]
    
    F -->|"External Services"| I["Third-party APIs"]
    F -->|"Cache"| J["Cache Storage"]
    
    E --> K["Response Formatting"]
    K --> L["Error Handling"]
    L --> M["Client Response"]
    
    subgraph "Cross-Cutting Concerns"
        N["Logging"]
        O["Monitoring"]
        P["Configuration"]
        Q["Security"]
    end
    
    N -.-> B & C & D & E & F & G
    O -.-> B & C & D & E & F & G
    P -.-> B & C & D & E & F & G
    Q -.-> B & C & D & E & F & G
```

### Key Backend Development Principles Table

| Principle | Description | Implementation Examples |
|-----------|-------------|-------------------------|
| Separation of Concerns | Divide your application into distinct functional layers | Routes, controllers, services, repositories |
| Single Responsibility | Each module should have one reason to change | Service classes with focused functionality |
| Dependency Injection | Pass dependencies rather than creating them | Constructor injection, IoC containers |
| Error Handling | Implement consistent error management | Global error handlers, typed exceptions |
| Input Validation | Verify and sanitize all external data | Request validators, schema validation |
| Asynchronous Operations | Handle I/O bound operations efficiently | Async/await patterns, non-blocking code |
| Security First | Implement security at all layers | Authentication, authorization, input sanitization |
| Testing | Ensure code quality through comprehensive tests | Unit, integration, and e2e tests |

Sources: [rules/node-express.mdc:8-23](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:5-12](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:40-47]()

## Node.js and Express.js Guidelines

Node.js with Express is one of the most popular frameworks for building RESTful APIs and web applications.

### Project Structure

Proper organization of Node.js/Express projects is crucial for maintainability:

```mermaid
graph TD
    A["project_root/"] --> B["src/"]
    A --> C["tests/"]
    A --> D["config/"]
    A --> E["package.json"]
    A --> F[".env.example"]
    
    B --> G["api/"]
    B --> H["middleware/"]
    B --> I["services/"]
    B --> J["models/"]
    B --> K["utils/"]
    B --> L["app.js"]
    B --> M["server.js"]
    
    G --> N["routes/"]
    G --> O["controllers/"]
    G --> P["validators/"]
    
    N --> Q["userRoutes.js"]
    N --> R["productRoutes.js"]
    
    O --> S["userController.js"]
    O --> T["productController.js"]
    
    I --> U["userService.js"]
    I --> V["productService.js"]
    
    J --> W["userModel.js"]
    J --> X["productModel.js"]
```

### Express API Design Patterns

```javascript
// Route definition
app.use('/api/v1/users', userRoutes);

// Controller method
const getUser = async (req, res, next) => {
  try {
    const user = await userService.findById(req.params.id);
    if (!user) {
      return res.status(404).json({ message: 'User not found' });
    }
    return res.status(200).json(user);
  } catch (error) {
    return next(error);
  }
};

// Service method
const findById = async (id) => {
  return await User.findById(id);
};
```

### Express Middleware Patterns

| Middleware Type | Purpose | Examples |
|-----------------|---------|----------|
| Application-level | Applied to entire app | `app.use(express.json())` |
| Router-level | Applied to specific routes | `router.use(authMiddleware)` |
| Error-handling | Process errors | `(err, req, res, next) => {}` |
| Built-in | Express provided | `express.static()` |
| Third-party | External functionality | `cors()`, `helmet()` |
| Custom | Application-specific | Authentication, logging |

Sources: [rules-new/node-express.mdc:8-86]()

## ASP.NET Core with ABP Framework

The ABP Framework is a comprehensive application framework built on top of ASP.NET Core, providing a modular, domain-driven architecture.

### ABP Application Architecture

```mermaid
graph TD
    A["Client Application"] --> B["HttpApi.Host"]
    
    B --> C["HttpApi Module"]
    C --> D["Application Module"]
    D --> E["Domain Module"]
    E --> F["Domain.Shared Module"]
    D --> G["EntityFrameworkCore Module"]
    G --> H["Database"]
    
    subgraph "Application Layers"
        C["HttpApi"]
        D["Application"]
        E["Domain"]
        G["EntityFrameworkCore"]
    end
```

### ABP Module Structure

| Module | Responsibility | Key Components |
|--------|----------------|----------------|
| *.Domain.Shared | Shared constants, enums | Enums, constants, localization |
| *.Domain | Entities, business rules | Entities, domain services, specifications |
| *.Application.Contracts | DTOs, interfaces | DTOs, application service interfaces |
| *.Application | Business logic | Application services, validations |
| *.EntityFrameworkCore | Data access | DbContext, repositories, migrations |
| *.HttpApi | API endpoints | Controllers, filters |
| *.HttpApi.Host | Host application | Program.cs, appsettings.json |

### ABP Code Conventions

```csharp
// Application service
public class ProductAppService : ApplicationService, IProductAppService
{
    private readonly IRepository<Product, Guid> _productRepository;
    
    public ProductAppService(IRepository<Product, Guid> productRepository)
    {
        _productRepository = productRepository;
    }
    
    public async Task<ProductDto> GetAsync(Guid id)
    {
        var product = await _productRepository.GetAsync(id);
        return ObjectMapper.Map<Product, ProductDto>(product);
    }
}

// Entity
public class Product : AuditedAggregateRoot<Guid>
{
    public string Name { get; private set; }
    public decimal Price { get; private set; }
    
    protected Product() { }
    
    public Product(Guid id, string name, decimal price) : base(id)
    {
        SetName(name);
        SetPrice(price);
    }
    
    public void SetName(string name)
    {
        Name = Check.NotNullOrWhiteSpace(name, nameof(name));
    }
    
    public void SetPrice(decimal price)
    {
        Price = Check.Positive(price, nameof(price));
    }
}
```

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:1-91]()

## Python Backend Frameworks

Python offers several powerful frameworks for backend development, with FastAPI being particularly popular for modern API development.

### FastAPI Application Structure

```mermaid
graph TD
    A["app/"] --> B["main.py"]
    A --> C["api/"]
    A --> D["core/"]
    A --> E["models/"]
    A --> F["schemas/"]
    A --> G["services/"]
    A --> H["utils/"]
    
    C --> I["endpoints/"]
    I --> J["user.py"]
    I --> K["product.py"]
    I --> L["auth.py"]
    
    D --> M["config.py"]
    D --> N["security.py"]
    D --> O["dependencies.py"]
    
    E --> P["user.py"]
    E --> Q["product.py"]
    
    F --> R["user.py"]
    F --> S["product.py"]
    
    G --> T["user_service.py"]
    G --> U["product_service.py"]
```

### FastAPI Code Patterns

```python
# Router definition
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.schemas.user import User, UserCreate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    user_service = UserService(db)
    user = user_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/", response_model=User)
async def create_user(user_create: UserCreate, db: Session = Depends(get_db)):
    user_service = UserService(db)
    return user_service.create_user(user_create)
```

### Python Backend Best Practices Table

| Category | Best Practice | Implementation |
|----------|---------------|----------------|
| API Design | Use Pydantic for validation | Define Pydantic models for requests/responses |
| Async | Use async/await for I/O operations | `async def` functions with `await` for DB/HTTP calls |
| Dependency Injection | Use FastAPI's DI system | `Depends()` for services and database access |
| Error Handling | Use proper HTTP exceptions | `raise HTTPException(status_code=404, detail="Not found")` |
| Database | Use async ORM for DB operations | SQLAlchemy 2.0+ with async support |
| Testing | Write comprehensive tests | pytest with async support |
| Typing | Use strict type annotations | Add type hints to all functions and variables |
| Documentation | Auto-generate API docs | Use docstrings and FastAPI's built-in Swagger/ReDoc |

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:12-31](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:73-82]()

## Serverless Backend Development

Serverless architectures allow developers to build and run applications without managing servers, focusing on individual functions that respond to events.

### Convex Development Model

Convex is a Backend-as-a-Service (BaaS) platform that provides a serverless database and backend runtime.

```mermaid
graph TD
    A["Convex Application"] --> B["Queries"]
    A --> C["Mutations"]
    A --> D["Actions"]
    A --> E["Scheduled Functions"]
    
    B --> F["Database Read Operations"]
    C --> G["Database Write Operations"]
    D --> H["External API Calls"]
    E --> I["Background Processing"]
    
    J["Client"] --> B
    J --> C
    J --> D
    
    subgraph "Database"
        K["Tables"]
        L["Indexes"]
        M["Schemas"]
    end
    
    F --> K
    G --> K
    K --> L
```

#### Convex Function Types

| Function Type | Purpose | Key Features |
|---------------|---------|--------------|
| Query | Read data from database | Read-only, optimized for caching |
| Mutation | Write data to database | Transactional, ACID compliant |
| Action | Interact with external services | Can call queries and mutations |
| Internal Functions | Private backend logic | Not exposed to clients |
| Scheduled Functions | Time-based execution | Cron-like scheduling |

#### Convex Code Example

```typescript
// Query
export const listMessages = query({
  args: {
    channelId: v.id("channels"),
  },
  returns: v.array(
    v.object({
      _id: v.id("messages"),
      _creationTime: v.number(),
      channelId: v.id("channels"),
      authorId: v.optional(v.id("users")),
      content: v.string(),
    }),
  ),
  handler: async (ctx, args) => {
    const messages = await ctx.db
      .query("messages")
      .withIndex("by_channel", (q) => q.eq("channelId", args.channelId))
      .order("desc")
      .take(10);
    return messages;
  },
});

// Mutation
export const sendMessage = mutation({
  args: {
    channelId: v.id("channels"),
    authorId: v.id("users"),
    content: v.string(),
  },
  returns: v.null(),
  handler: async (ctx, args) => {
    await ctx.db.insert("messages", {
      channelId: args.channelId,
      authorId: args.authorId,
      content: args.content,
    });
    return null;
  },
});
```

Sources: [rules/convex-cursorrules-prompt-file/.cursorrules:6-135](), [rules/convex-cursorrules-prompt-file/.cursorrules:429-646]()

### Netlify Functions Architecture

Netlify provides various types of serverless functions for different use cases.

```mermaid
graph TD
    A["Netlify Site"] --> B["Serverless Functions"]
    A --> C["Edge Functions"]
    A --> D["Background Functions"]
    A --> E["Scheduled Functions"]
    
    B --> F["API Endpoints"]
    C --> G["Request/Response Modification"]
    D --> H["Long-Running Tasks"]
    E --> I["Scheduled Tasks"]
    
    J["Client"] --> B
    J --> C
    
    K["Netlify.toml"] --> B
    K --> C
    K --> D
    K --> E
    
    L["Netlify Blobs"] --> B
    L --> D
    L --> E
```

#### Netlify Function Types Comparison

| Function Type | Purpose | Execution Environment | Timeout | Use Case |
|---------------|---------|------------------------|---------|----------|
| Serverless Functions | API endpoints | Node.js | 10s | Transactional server/API requests |
| Edge Functions | Request/response modification | Deno | 50ms | Modify requests/responses at edge |
| Background Functions | Long-running tasks | Node.js | 15min | Asynchronous processing |
| Scheduled Functions | Time-based execution | Node.js | 30s | Regular maintenance tasks |

#### Netlify Function Code Example

```typescript
// Serverless Function
import type { Context } from "@netlify/functions";

export default async (req: Request, context: Context) => {
  return new Response(JSON.stringify({ message: "Hello, world!" }), {
    headers: { "Content-Type": "application/json" }
  });
};

export const config = {
  path: "/api/hello"
};

// Edge Function
export default async (req: Request, context: Context) => {
  const response = await context.next();
  const text = await response.text();
  const modified = text.replace("Hello", "Hello from the edge!");
  return new Response(modified, response);
};

export const config = {
  path: "/*",
  excludedPath: "/api/*"
};
```

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:15-45](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:109-162](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:304-327]()

## Database and API Integration

Effective backend systems require robust database and API integration strategies.

### Database Access Patterns

```mermaid
graph TD
    A["Backend Service"] --> B["Repository/DAL"]
    B --> C["ORM/ODM"]
    C --> D["Connection Pool"]
    D --> E["Database"]
    
    F["Query Builder"] --> C
    G["Raw Queries"] --> C
    H["Stored Procedures"] --> E
    
    subgraph "Performance Optimization"
        I["Caching"]
        J["Indexing"]
        K["Query Optimization"]
        L["Connection Pooling"]
    end
    
    I --> B
    J --> E
    K --> C
    L --> D
```

### API Integration Patterns

| Pattern | Description | Implementation |
|---------|-------------|----------------|
| API Gateway | Central entry point for all API requests | Express Router, API Management tools |
| Circuit Breaker | Prevent cascading failures | Circuit breaker libraries |
| Retry with Backoff | Retry failed requests with exponential delay | Retry middleware |
| Caching | Cache API responses | Redis, in-memory cache |
| Rate Limiting | Limit request frequency | Rate limiting middleware |
| API Versioning | Support multiple API versions | URL prefixes, headers |
| Content Negotiation | Support multiple response formats | Accept header processing |

Sources: [rules-new/node-express.mdc:32-39](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:68-70]()

## Authentication and Security

Authentication and security are critical aspects of backend development.

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Auth as "Authentication Service"
    participant API as "API Service"
    participant DB as "Database"

    Client->>Auth: Login Request
    Auth->>DB: Validate Credentials
    DB-->>Auth: User Data
    Auth-->>Client: Auth Token

    Client->>API: Request with Auth Token
    API->>Auth: Validate Token
    Auth-->>API: Token Valid + User Info
    API->>DB: Fetch Requested Data
    DB-->>API: Data
    API-->>Client: Response with Data
```

### Security Best Practices Table

| Category | Practice | Implementation |
|----------|----------|----------------|
| Authentication | Use JWT with proper expiration | Set short-lived access tokens with refresh tokens |
| Password Storage | Use strong hashing algorithms | bcrypt, Argon2, PBKDF2 |
| Authorization | Implement role-based access control | Define permission-based roles |
| Input Validation | Validate all input data | Use schema validation, whitelist valid inputs |
| HTTPS | Enforce HTTPS for all traffic | Redirect HTTP to HTTPS, HSTS |
| CORS | Configure proper CORS policy | Allow specific origins, methods, headers |
| Security Headers | Set appropriate security headers | CSP, HSTS, X-Content-Type-Options |
| Rate Limiting | Prevent abuse | Implement per-IP, per-user rate limits |
| Secrets Management | Properly store secrets | Use environment variables, secret managers |
| Dependency Security | Keep dependencies updated | Use vulnerability scanning tools |

Sources: [rules-new/node-express.mdc:40-46](), [rules-new/node-express.mdc:48-55](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:80-85]()

## Performance Optimization

Optimizing backend performance is essential for providing a responsive user experience.

### Performance Optimization Strategies

```mermaid
graph TD
    A["Performance Optimization"] --> B["Caching"]
    A --> C["Database Optimization"]
    A --> D["Asynchronous Processing"]
    A --> E["Load Balancing"]
    A --> F["CDN Usage"]
    
    B --> G["Response Caching"]
    B --> H["Data Caching"]
    B --> I["Distributed Caching"]
    
    C --> J["Indexing"]
    C --> K["Query Optimization"]
    C --> L["Connection Pooling"]
    C --> M["Database Sharding"]
    
    D --> N["Async/Await Patterns"]
    D --> O["Message Queues"]
    D --> P["Background Processing"]
    
    E --> Q["Horizontal Scaling"]
    E --> R["Load Distribution"]
```

### Performance Optimization Table

| Technique | Description | Implementation |
|-----------|-------------|----------------|
| Caching | Store and reuse computation results | Redis, in-memory cache, CDN |
| Database Optimization | Improve database performance | Indexing, query optimization, denormalization |
| Connection Pooling | Reuse database connections | Database connection pools |
| Asynchronous Processing | Non-blocking execution | Async/await, background processing |
| Load Balancing | Distribute traffic across servers | Load balancers, horizontal scaling |
| Compression | Reduce response size | gzip, Brotli compression |
| Pagination | Limit result set size | Offset/limit or cursor-based pagination |
| Query Batching | Combine multiple queries | GraphQL batching, data loaders |

Sources: [rules-new/node-express.mdc:56-62](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:43-47](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:64-72]()

## Testing and Deployment

Comprehensive testing and reliable deployment processes are essential for quality backend development.

### Testing Types

```mermaid
graph TD
    A["Testing Strategy"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["End-to-End Tests"]
    A --> E["Performance Tests"]
    A --> F["Security Tests"]
    
    B --> G["Test Individual Components"]
    C --> H["Test Component Interactions"]
    D --> I["Test Complete Workflows"]
    E --> J["Test System Performance"]
    F --> K["Test Security Vulnerabilities"]
    
    subgraph "Testing Tools"
        L["Jest/Mocha"]
        M["Supertest"]
        N["Cypress/Playwright"]
        O["JMeter/k6"]
        P["OWASP ZAP"]
    end
    
    G --> L
    H --> M
    I --> N
    J --> O
    K --> P
```

### CI/CD Pipeline

```mermaid
graph LR
    A["Code Commit"] --> B["Build"]
    B --> C["Unit Tests"]
    C --> D["Integration Tests"]
    D --> E["Security Scan"]
    E --> F["Performance Tests"]
    F --> G["Staging Deployment"]
    G --> H["E2E Tests"]
    H --> I["Production Deployment"]
    I --> J["Monitoring"]
```

### Deployment Best Practices Table

| Practice | Description | Implementation |
|----------|-------------|----------------|
| Infrastructure as Code | Manage infrastructure via code | Terraform, CloudFormation, Pulumi |
| Containerization | Package applications with dependencies | Docker, Kubernetes |
| CI/CD Pipeline | Automate build, test, deployment | GitHub Actions, Jenkins, GitLab CI |
| Environment Parity | Ensure similar environments | Docker Compose, Kubernetes |
| Blue-Green Deployment | Zero-downtime deployments | Swap traffic between environments |
| Canary Releases | Gradual rollout to subset of users | Progressive traffic shifting |
| Rollback Plan | Ability to revert deployments | Version control for deployments |
| Monitoring | Track application health | Prometheus, Grafana, ELK stack |
| Logging | Centralized log management | ELK stack, Fluentd, Loki |
| Alerting | Notify about issues | PagerDuty, OpsGenie, Alertmanager |

Sources: [rules-new/node-express.mdc:64-71](), [rules-new/node-express.mdc:72-79](), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:74-79]()

## Summary

This document has provided an overview of backend development rules for various frameworks and technologies, including traditional frameworks like Node.js/Express and ASP.NET ABP, as well as serverless options like Convex and Netlify. By following these guidelines and best practices, developers can build robust, secure, and performant backend systems that meet modern application requirements.

Always refer to framework-specific documentation for the most up-to-date guidance, as best practices may evolve over time.

Sources: [README.md:96-126]()

---

# Page: Python and FastAPI

# Python and FastAPI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules-new/fastapi.mdc](rules-new/fastapi.mdc)
- [rules-new/python.mdc](rules-new/python.mdc)
- [rules/nextjs-app-router-cursorrules-prompt-file/.cursorrules](rules/nextjs-app-router-cursorrules-prompt-file/.cursorrules)
- [rules/python-fastapi-cursorrules-prompt-file/.cursorrules](rules/python-fastapi-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules](rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md](rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md)
- [rules/react-native-expo-cursorrules-prompt-file/.cursorrules](rules/react-native-expo-cursorrules-prompt-file/.cursorrules)

</details>



## Purpose and Scope

This page documents best practices and implementation guidelines for Python development with a specific focus on FastAPI and Machine Learning/Large Language Model (ML/LLM) workflows within the awesome-cursorrules repository. It provides comprehensive standards for developing high-quality, maintainable, and efficient Python applications using FastAPI as the web framework, with special considerations for AI workloads.

For general Python coding standards not specific to FastAPI, see [Python](#7.3). For database integration patterns, see [Database](#8.3).

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md:1-36](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:1-106]()

## Technology Stack

The Python and FastAPI implementation in the awesome-cursorrules repository is built on a comprehensive technology stack:

| Category | Components |
|----------|------------|
| **Core** | Python 3.10+, FastAPI |
| **Dependency Management** | Poetry, Rye |
| **Code Quality** | Ruff, Type Hints, Google Style Docstrings |
| **Testing** | pytest |
| **Environment** | conda, venv, docker, docker-compose |
| **Web Serving** | gunicorn, uvicorn, nginx, caddy |
| **UI Frameworks** | gradio, streamlit |
| **ML/LLM** | langchain, transformers, (optional: faiss, chroma) |
| **Experiment Tracking** | (optional: mlflow, tensorboard) |
| **Optimization** | (optional: optuna, hyperopt) |
| **Data Processing** | (optional: pandas, numpy, dask, pyspark) |

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md:6-23](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:10-30]()

## Project Structure

### FastAPI Project Architecture

```mermaid
graph TD
    subgraph "FastAPI Project Structure"
        A["app/"] --> B["main.py"]
        A --> C["models/"]
        A --> D["schemas/"]
        A --> E["routers/"]
        A --> F["dependencies/"]
        A --> G["services/"]
        A --> H["tests/"]
    end

    B --> I["create_app()"]
    B --> J["APIRouter"]
    
    C --> K["Database Models"]
    D --> L["Pydantic Schemas"]
    E --> M["Route Handlers"]
    F --> N["Dependency Functions"]
    G --> O["Business Logic"]
    H --> P["Test Cases"]
```

The recommended project structure separates concerns into distinct modules:

- `app/main.py`: Application entry point with FastAPI instance creation
- `app/models/`: Database models (typically SQLAlchemy ORM classes)
- `app/schemas/`: Pydantic models for request/response validation
- `app/routers/`: API route definitions grouped by domain
- `app/dependencies/`: Reusable dependency functions
- `app/services/`: Business logic and service layer
- `app/tests/`: Unit and integration tests

Sources: [rules/python-fastapi-cursorrules-prompt-file/.cursorrules:14-26](), [rules-new/fastapi.mdc:8-15]()

## FastAPI Development Patterns

### Request-Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant Router as "APIRouter"
    participant Dependency as "Dependency Injection"
    participant Schema as "Pydantic Models"
    participant Service as "Service Layer"
    participant Database as "ORM/Database"
    
    Client->>Router: HTTP Request
    Router->>Schema: Validate Request Data
    Router->>Dependency: Resolve Dependencies
    Dependency->>Database: Get DB Session
    Router->>Service: Process Request
    Service->>Database: Query/Mutate Data
    Database->>Service: Return Results
    Service->>Schema: Validate Response
    Service->>Router: Return Data
    Router->>Client: HTTP Response
```

Key FastAPI development patterns include:

1. **Path operation decorators** (`@app.get`, `@app.post`, etc.) for route definition
2. **Pydantic models** for request/response schema validation
3. **Dependency injection** for shared resources and middleware
4. **HTTPException** for proper error handling
5. **Background tasks** for asynchronous processing

Example path operation with dependencies and Pydantic models:

```python
@router.get("/items/{item_id}", response_model=schemas.Item)
async def read_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    item = service.get_item(db, item_id)
    if item is None or item.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
```

Sources: [rules/python-fastapi-cursorrules-prompt-file/.cursorrules:3-12](), [rules-new/fastapi.mdc:16-23](), [rules-new/fastapi.mdc:24-31]()

## ML/LLM Integration with FastAPI

### ML/LLM API Architecture

```mermaid
graph TD
    subgraph "FastAPI ML/LLM Architecture"
        A["main.py"] --> B["model_router.py"]
        A --> C["inference_router.py"]
        
        B --> D["ModelManager"]
        C --> E["InferenceService"]
        
        D --> F["model_loader.py"]
        E --> G["preprocessor.py"]
        E --> H["postprocessor.py"]
        
        F --> I["cached_models"]
        G --> J["LangChain"]
        H --> J
    end
    
    subgraph "Client Request Flow"
        K["HTTP Request"] --> L["Pydantic Validation"]
        L --> M["async endpoint"]
        M --> N["Background Task"]
        M --> O["Direct Response"]
    end
```

FastAPI provides an excellent framework for serving ML/LLM models as APIs. Key patterns include:

1. **Background tasks** for long-running model inference
2. **Async endpoints** for non-blocking operations
3. **Model caching** with `@lru_cache` or dependency injection
4. **Batched inference** for performance optimization
5. **Streaming responses** for progressive generation

LLM-specific patterns include:

1. **Prompt templates** stored as separate modules
2. **Context management** with appropriate data structures
3. **Chunked responses** for streaming token generation
4. **Proper error handling** for model failures

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:55-63](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:64-72]()

## Performance Optimization

### Asynchronous Request Handling

```mermaid
graph TD
    subgraph "Synchronous vs Asynchronous"
        A["Client Request"] --> B["FastAPI Router"]
        
        B --> C["Sync Handler"]
        B --> D["Async Handler"]
        
        C --> E["DB Query (blocking)"]
        D --> F["async DB Query"]
        D --> G["async HTTP call"]
        D --> H["async File I/O"]
        
        E --> I["Sync Response"]
        F --> J["Async Response"]
        G --> J
        H --> J
    end
    
    subgraph "Concurrency Model"
        K["uvicorn.run()"] --> L["ASGI Server"]
        L --> M["Request Queue"]
        M --> N["Worker Pool"]
        N --> O["Event Loop"]
    end
```

Performance optimization in FastAPI applications focuses on:

1. **Asynchronous programming** with `async` and `await` for I/O-bound operations
2. **Caching** using `functools.lru_cache` or FastAPI dependency caching
3. **Connection pooling** for database and external services
4. **Background tasks** for offloading long-running processes
5. **Proper resource management** to prevent memory leaks

Example of caching with dependency injection:

```python
@lru_cache()
def get_settings():
    return Settings()

@app.get("/items/")
async def read_items(settings: Settings = Depends(get_settings)):
    return {"items": settings.items_url}
```

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:64-72](), [rules-new/fastapi.mdc:56-62](), [rules-new/python.mdc:82-88]()

## Code Quality Standards

### Documentation and Testing

```mermaid
graph TD
    subgraph "Code Quality Components"
        A["Python Code"] --> B["Type Annotations"]
        A --> C["Google Style Docstrings"]
        A --> D["pytest Tests"]
        A --> E["Ruff Linting"]
        
        B --> F["Type Checker"]
        C --> G["Documentation Generator"]
        D --> H["Test Runner"]
        E --> I["Code Quality Report"]
        
        F --> J["Type Safety"]
        G --> K["API Documentation"]
        H --> L["Test Coverage"]
        I --> M["Code Quality Score"]
    end
```

Code quality standards for Python and FastAPI development include:

1. **Comprehensive type annotations** using the `typing` module
2. **Google-style docstrings** with thorough explanation of parameters, return values, and exceptions
3. **Extensive unit testing** with pytest, aiming for high test coverage (90%+)
4. **Consistent error handling** with specific exception types and informative messages
5. **PEP 8 compliance** enforced by Ruff

Example of properly documented function with type hints:

```python
def get_user_by_id(user_id: int, db: Session) -> Optional[User]:
    """
    Retrieve a user by their ID.
    
    Args:
        user_id: The unique identifier of the user
        db: The database session
        
    Returns:
        The User object if found, None otherwise
        
    Raises:
        ValueError: If user_id is negative
    """
    if user_id < 0:
        raise ValueError("User ID cannot be negative")
    return db.query(User).filter(User.id == user_id).first()
```

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:47-54](), [rules-new/fastapi.mdc:64-70](), [rules-new/python.mdc:98-104]()

## API Security and Authentication

Security is a critical component of FastAPI applications:

| Security Feature | Implementation |
|------------------|---------------|
| **Authentication** | OAuth2 with JWT tokens |
| **Authorization** | Role-based access control |
| **Input Validation** | Pydantic models with strict validation |
| **CORS** | Configured middleware with proper origins |
| **Rate Limiting** | Custom middleware or external service |
| **Security Headers** | Middleware for HTTP security headers |

Example OAuth2 setup with FastAPI:

```python
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # Authenticate user
    # Return JWT token

@app.get("/users/me")
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user
```

Sources: [rules-new/fastapi.mdc:40-46](), [rules-new/fastapi.mdc:48-54](), [rules-new/python.mdc:74-80]()

## Deployment Considerations

For deploying FastAPI applications, consider these key components:

1. **ASGI server**: uvicorn (development), gunicorn + uvicorn workers (production)
2. **Reverse proxy**: nginx or caddy for SSL termination and load balancing
3. **Process management**: systemd or supervisor for daemon management
4. **Containerization**: Docker with multi-stage builds for optimized images
5. **Environment configuration**: Environment variables for sensitive configuration
6. **Monitoring**: Logging and performance metrics collection

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:28-30](), [rules-new/fastapi.mdc:72-78]()

---

# Page: ASP.NET

# ASP.NET

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)
- [rules/aspnet-abp-cursorrules-prompt-file/README.md](rules/aspnet-abp-cursorrules-prompt-file/README.md)

</details>



## Purpose and Scope

This document details the implementation of ASP.NET cursor rules within the awesome-cursorrules repository, with a specific focus on the ABP Framework integration. It covers best practices, architectural patterns, coding conventions, and development guidelines for building robust ASP.NET Core applications using the ABP Framework.

For general backend development rules, see [Backend Development Rules](#5), and for Node.js backend development, see [Node.js](#5.3).

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules), [rules/aspnet-abp-cursorrules-prompt-file/README.md](rules/aspnet-abp-cursorrules-prompt-file/README.md)

## ABP Framework Architecture

The ABP Framework extends ASP.NET Core with a comprehensive modular architecture that facilitates the development of enterprise applications. The cursor rules are specifically designed to align with ABP's architectural patterns and best practices.

### ABP Framework Layer Diagram

```mermaid
flowchart TD
    subgraph "ABP Framework Architecture"
        PL["Presentation Layer"]
        AL["Application Layer"]
        DL["Domain Layer"]
        IL["Infrastructure Layer"]
        
        PL -->|"Uses"| AL
        AL -->|"Uses"| DL
        AL -->|"Uses"| IL
        DL -->|"May use"| IL
    end
    
    subgraph "Implementation Projects"
        HP["HttpApi/Web"]
        AP["Application"]
        DP["Domain"]
        EFP["EntityFrameworkCore"]
        MP["MongoDB"]
        
        HP -.->|"Maps to"| PL
        AP -.->|"Maps to"| AL
        DP -.->|"Maps to"| DL
        EFP -.->|"Maps to"| IL
        MP -.->|"Maps to"| IL
    end
```

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:5-8](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## Module Structure and Organization

ABP applications are organized into modules, each containing specific layers. The cursor rules enforce this modular approach to maintain separation of concerns and promote code reusability.

### ABP Module Structure

```mermaid
graph TD
    subgraph "MyModule"
        subgraph "Domain Layer"
            DE["Entities"]
            DR["Repositories Interfaces"]
            DS["Domain Services"]
            DP["Domain Policies"]
        end
        
        subgraph "Application Layer"
            AS["Application Services"]
            DTO["Data Transfer Objects"]
            AM["AutoMapper Profiles"]
            AV["Validators"]
        end
        
        subgraph "Infrastructure Layer"
            EF["EF Core DbContext"]
            RI["Repository Implementations"]
            DM["Data Migrations"]
        end
        
        subgraph "Presentation Layer"
            HC["HTTP API Controllers"]
            UI["UI Components"]
        end
        
        AS -->|"Uses"| DE
        AS -->|"Uses"| DR
        AS -->|"Uses"| DS
        RI -->|"Implements"| DR
        HC -->|"Uses"| AS
        HC -->|"Uses"| DTO
    end
```

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:6-8](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:55-58](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## Code Style and Conventions

### Naming Conventions

The cursor rules enforce consistent naming conventions throughout ABP applications:

| Element | Convention | Example |
|---------|------------|---------|
| Classes | PascalCase | `UserManager` |
| Methods | PascalCase | `GetAllAsync` |
| Public members | PascalCase | `FirstName` |
| Local variables | camelCase | `userName` |
| Private fields | camelCase | `_userRepository` |
| Constants | UPPERCASE | `MAX_RETRY_COUNT` |
| Interfaces | "I" prefix + PascalCase | `IUserService` |

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:13-18](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

### Modern C# Features

The cursor rules encourage the use of modern C# language features:

- Record types for immutable data models
- Pattern matching for elegant type checking
- Null-coalescing operators (`??`, `??=`)
- Async/await for asynchronous operations
- LINQ and lambda expressions for collection operations
- String interpolation for string formatting

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:19-28](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## Domain-Driven Design Implementation

ABP follows domain-driven design principles, which the cursor rules reinforce through specific guidelines for entities, repositories, and domain services.

### Entity and Repository Pattern

```mermaid
classDiagram
    class Entity {
        +Id: Guid
        +Properties
        +Domain methods()
    }
    
    class FullAuditedEntity {
        +CreationTime: DateTime
        +CreatorId: Guid?
        +LastModificationTime: DateTime?
        +LastModifierId: Guid?
        +IsDeleted: bool
        +DeleterId: Guid?
        +DeletionTime: DateTime?
    }
    
    class IRepository~T~ {
        <<interface>>
        +GetAsync(id)
        +GetListAsync()
        +InsertAsync(entity)
        +UpdateAsync(entity)
        +DeleteAsync(entity)
    }
    
    class EfCoreRepository~T~ {
        -DbContext _dbContext
        +GetAsync(id)
        +GetListAsync()
        +InsertAsync(entity)
        +UpdateAsync(entity)
        +DeleteAsync(entity)
    }
    
    Entity <|-- FullAuditedEntity
    IRepository~T~ <|.. EfCoreRepository~T~
    EfCoreRepository~T~ --> Entity: operates on
```

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:51-53](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:59-62](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## Application Layer Guidelines

The application layer in ABP serves as an orchestration layer between the domain and presentation layers. The cursor rules provide specific guidance for implementing application services and DTOs.

### Application Service Workflow

```mermaid
sequenceDiagram
    participant Client
    participant Controller as "HttpApi Controller"
    participant AppService as "Application Service"
    participant Repository as "Repository"
    participant Entity as "Domain Entity"
    
    Client->>Controller: HTTP Request with CreateUserDto
    Controller->>AppService: CreateAsync(CreateUserDto)
    AppService->>AppService: Validate input DTO
    AppService->>AppService: Map DTO to Entity
    AppService->>Entity: Create new entity
    Entity->>Entity: Apply domain logic
    AppService->>Repository: InsertAsync(entity)
    Repository->>Repository: Save to database
    Repository-->>AppService: Return entity
    AppService->>AppService: Map entity to UserDto
    AppService-->>Controller: Return UserDto
    Controller-->>Client: HTTP Response with UserDto
```

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:64-66](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## API Design

The cursor rules enforce RESTful API design principles and leverage ABP's conventional HTTP API controllers.

### RESTful API Structure

| HTTP Method | URL Pattern | Action | Response |
|-------------|-------------|--------|----------|
| GET | `/api/app/users` | Get all users | 200 OK with PagedResultDto<UserDto> |
| GET | `/api/app/users/{id}` | Get user by ID | 200 OK with UserDto |
| POST | `/api/app/users` | Create a new user | 201 Created with UserDto |
| PUT | `/api/app/users/{id}` | Update an existing user | 200 OK with UserDto |
| DELETE | `/api/app/users/{id}` | Delete a user | 204 No Content |

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:37-42](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## Error Handling and Validation

The cursor rules provide comprehensive guidance on error handling and validation patterns within ABP applications.

### Error Handling Flow

```mermaid
flowchart TD
    C["Client"]
    M["ABP Middleware"]
    A["Application Service"]
    D["Domain Logic"]
    
    C -->|"Request"| M
    M -->|"Route to"| A
    A -->|"Execute"| D
    
    D -->|"BusinessException"| A
    A -->|"Handle Domain\nExceptions"| M
    
    D -->|"ValidationException"| A
    A -->|"Return Validation\nErrors"| M
    
    D -->|"Unhandled Exception"| A
    A -->|"Log Error &\nConvert to API Error"| M
    
    M -->|"HTTP 400 - Validation Error\nHTTP 403 - Permission Denied\nHTTP 404 - Not Found\nHTTP 500 - Server Error"| C
```

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:30-36](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## Performance Optimization

The cursor rules encourage several performance optimization techniques:

1. **Asynchronous Programming**: Using `async/await` for I/O-bound operations to improve scalability
2. **Distributed Caching**: Implementing `IDistributedCache` for caching strategies
3. **Efficient LINQ Queries**: Writing optimized queries to avoid N+1 query problems
4. **Pagination**: Implementing `PagedResultDto` for large data sets

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:43-48](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## Security Guidelines

The cursor rules emphasize security best practices for ABP applications:

### Security Implementation

```mermaid
graph TD
    subgraph "Security Components"
        OI["OpenIddict"]
        PM["Permission Management"]
        SS["SSL/HTTPS"]
        CP["CORS Policies"]
    end
    
    subgraph "Implementation"
        A["Authentication"]
        Z["Authorization"]
        E["Encryption"]
        AP["API Protection"]
    end
    
    OI -->|"Implements"| A
    PM -->|"Implements"| Z
    SS -->|"Implements"| E
    CP -->|"Implements"| AP
```

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:80-85](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## Testing Approach

The cursor rules recommend a comprehensive testing strategy for ABP applications:

| Test Type | Framework | Purpose | ABP Integration |
|-----------|-----------|---------|----------------|
| Unit Tests | xUnit | Test individual components in isolation | ABP test base classes |
| Integration Tests | xUnit | Test interaction between components | ABP testing modules |
| UI Tests | Playwright/Selenium | Test user interface | Can be integrated with ABP UI |
| Mocking | NSubstitute | Create test doubles | Works with ABP's DI system |
| Assertions | Shouldly | More readable assertions | Used in ABP templates |

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:74-79](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## API Documentation

The cursor rules advocate for comprehensive API documentation:

1. Using Swagger/OpenAPI for API documentation
2. Providing XML comments for controllers and DTOs
3. Following ABP's documentation guidelines for modules and services

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:86-90](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

## Best Practices Summary

The cursor rules for ASP.NET with ABP provide a comprehensive set of best practices that align with both Microsoft's official guidance and ABP's recommendations:

1. Keep business rules in the Domain layer
2. Use ABP's Dependency Injection for loose coupling
3. Implement the repository pattern for data access
4. Use AutoMapper for object-to-object mapping
5. Leverage ABP's background job system for long-running tasks
6. Follow ABP's approach for domain events and entities
7. Use ABP's conventional controllers for consistent APIs

Sources: [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:49-58](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules), [rules/aspnet-abp-cursorrules-prompt-file/.cursorrules:91-92](rules/aspnet-abp-cursorrules-prompt-file/.cursorrules)

---

# Page: Node.js

# Node.js

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules-new/node-express.mdc](rules-new/node-express.mdc)

</details>



## Purpose and Scope
This document provides comprehensive documentation of the `.cursorrules` for Node.js and Express.js development within the awesome-cursorrules repository. It covers best practices for backend development including project structure, API design, database integration, security, and performance optimization. These rules are designed to guide Cursor AI in generating optimized Node.js backend code.

For information about Python backend development with FastAPI, see [Python and FastAPI](#5.1). For ASP.NET development, refer to [ASP.NET](#5.2).

## Node.js and Express.js Rules Overview

The Node.js `.cursorrules` define a structured approach to building backend applications using Express.js framework. These rules ensure that Cursor AI generates code adhering to established best practices and patterns.

### Relationship Between Node.js Components and Rules

```mermaid
graph TD
    subgraph "Node.js Application Architecture"
        APP["app.js/server.js"] --> MW["middlewares"]
        APP --> RT["routes"]
        APP --> CFG["config"]
        RT --> CTRL["controllers"]
        CTRL --> SVC["services"]
        SVC --> MDL["models"]
        MW --> AUTHMW["authMiddleware"]
        MW --> ERRORMW["errorHandlers"]
        MW --> VALMW["validationMiddleware"]
    end
    
    subgraph "CursorRules Categories"
        PS["Project Structure"] --> APP
        PS --> RT
        PS --> CTRL
        ES["Express Setup"] --> MW
        ES --> APP
        AD["API Design"] --> RT
        AD --> CTRL
        DI["Database Integration"] --> MDL
        DI --> SVC
        AUTH["Authentication"] --> AUTHMW
        SEC["Security"] --> MW
        SEC --> VALMW
        PERF["Performance"] --> APP
        ERR["Error Handling"] --> ERRORMW
    end
```

Sources: [rules-new/node-express.mdc:6-15]()

## Project Structure

The Node.js `.cursorrules` emphasize a well-organized project structure to maintain code clarity and scalability.

### Recommended Node.js Application Structure

```mermaid
graph TD
    subgraph "Root Directory"
        ROOT["project-root"] --> SRC["src/"]
        ROOT --> TESTS["tests/"]
        ROOT --> CONFIG["config/"]
        ROOT --> PKG["package.json"]
        ROOT --> ENV[".env, .env.development"]
        ROOT --> CURSOR[".cursorrules"]
    end
    
    subgraph "Source Code Structure"
        SRC --> APP["app.js"]
        SRC --> SERVER["server.js"]
        SRC --> ROUTES["routes/"]
        SRC --> CONTROLLERS["controllers/"]
        SRC --> MODELS["models/"]
        SRC --> MIDDLEWARE["middleware/"]
        SRC --> SERVICES["services/"]
        SRC --> UTILS["utils/"]
    end
    
    ROUTES --> USERROUTES["userRoutes.js"]
    ROUTES --> AUTHROUTES["authRoutes.js"]
    ROUTES --> APIROUTES["apiRoutes.js"]
    
    CONTROLLERS --> USERCTRL["userController.js"]
    CONTROLLERS --> AUTHCTRL["authController.js"]
    
    MIDDLEWARE --> AUTHMW["authMiddleware.js"]
    MIDDLEWARE --> ERRORMW["errorMiddleware.js"]
    MIDDLEWARE --> VALIDATIONMW["validationMiddleware.js"]
    
    MODELS --> USERMODEL["userModel.js"]
    
    TESTS --> UNIT["unit/"]
    TESTS --> INTEGRATION["integration/"]
```

Sources: [rules-new/node-express.mdc:8-15]()

## Express.js Setup

Proper Express.js configuration is crucial for building robust Node.js applications. The `.cursorrules` provide guidance on middleware setup, routing, error handling, and security configurations.

### Express.js Middleware and Setup Flow

```mermaid
sequenceDiagram
    participant APP as "app.js"
    participant MIDDLEWARE as "middleware functions"
    participant ROUTES as "route handlers"
    participant ERROR as "errorMiddleware.js"
    
    APP->>MIDDLEWARE: app.use(express.json())
    APP->>MIDDLEWARE: app.use(cors(corsOptions))
    APP->>MIDDLEWARE: app.use(helmet())
    APP->>MIDDLEWARE: app.use(morgan('dev'))
    APP->>MIDDLEWARE: app.use(compression())
    
    APP->>ROUTES: app.use('/api', apiRoutes)
    APP->>ROUTES: app.use('/auth', authRoutes)
    
    ROUTES->>ROUTES: router.get('/users', userController.getUsers)
    ROUTES->>ROUTES: router.post('/users', validateUser, userController.createUser)
    
    APP->>ERROR: app.use(notFoundHandler)
    APP->>ERROR: app.use(globalErrorHandler)
    
    Note over APP,ERROR: Express middleware execution order is critical
```

### Key Express.js Middleware Components

| Middleware | Import Statement | Purpose |
|------------|------------------|---------|
| Body Parser | `express.json()`, `express.urlencoded()` | Parse request bodies |
| CORS | `cors(corsOptions)` | Handle cross-origin requests |
| Helmet | `helmet()` | Set security headers |
| Morgan | `morgan('format')` | HTTP request logging |
| Compression | `compression()` | Compress response bodies |
| Express Validator | `{ body, validationResult }` | Input validation |
| Static Files | `express.static('public')` | Serve static assets |
| Error Handler | `app.use(errorHandler)` | Global error handling |

Sources: [rules-new/node-express.mdc:16-23]()

## API Design

The Node.js `.cursorrules` emphasize RESTful API design principles, proper versioning, request validation, error handling, and standardized response formats.

### Express.js REST API Structure

```mermaid
graph TD
    subgraph "API Routes Implementation"
        ROUTER["express.Router()"] --> GETALL["router.get('/resource')"]
        ROUTER --> GETONE["router.get('/resource/:id')"]
        ROUTER --> CREATE["router.post('/resource')"]
        ROUTER --> UPDATE["router.put('/resource/:id')"]
        ROUTER --> PATCH["router.patch('/resource/:id')"]
        ROUTER --> DELETE["router.delete('/resource/:id')"]
    end
    
    subgraph "Controller Pattern"
        GETALL --> GETALLCTRL["getAllResources(req, res, next)"]
        GETONE --> GETONECTRL["getResourceById(req, res, next)"]
        CREATE --> CREATECTRL["createResource(req, res, next)"]
        UPDATE --> UPDATECTRL["updateResource(req, res, next)"]
        PATCH --> PATCHCTRL["patchResource(req, res, next)"]
        DELETE --> DELETECTRL["deleteResource(req, res, next)"]
    end
    
    subgraph "Service Layer"
        GETALLCTRL --> GETALLSVC["resourceService.findAll()"]
        GETONECTRL --> GETONESVC["resourceService.findById()"]
        CREATECTRL --> CREATESVC["resourceService.create()"]
        UPDATECTRL --> UPDATESVC["resourceService.update()"]
        PATCHCTRL --> PATCHSVC["resourceService.patch()"]
        DELETECTRL --> DELETESVC["resourceService.delete()"]
    end
    
    subgraph "Response Handling"
        GETALLSVC --> RESPFMT["res.status(200).json({ data })"]
        CREATESVC --> CREATERESP["res.status(201).json({ data })"]
        UPDATESVC --> UPDATERESP["res.status(200).json({ data })"]
        DELETESVC --> DELETERESP["res.status(204).send()"]
    end
```

### REST API Best Practices

| Component | Best Practice | Example |
|-----------|---------------|---------|
| URL Structure | Resource-based, noun plurals | `/api/v1/users`, `/api/v1/posts` |
| HTTP Methods | Map to CRUD operations | GET, POST, PUT, DELETE |
| Status Codes | Use appropriate codes | 200 OK, 201 Created, 400 Bad Request, 404 Not Found |
| Request Validation | Validate all inputs | Use express-validator or Joi |
| Error Responses | Consistent error format | `{ error: { message, code, details } }` |
| Versioning | Include in URL path | `/api/v1/resource` |
| Documentation | Document all endpoints | Use Swagger/OpenAPI |
| Pagination | Implement for list endpoints | `?page=1&limit=10` |

Sources: [rules-new/node-express.mdc:24-31]()

## Database Integration

The `.cursorrules` provide guidance on integrating databases with Node.js applications, focusing on ORM/ODM usage, connection management, and query optimization.

### Database Integration Architecture

```mermaid
graph TD
    subgraph "Express Application Layers"
        ROUTES["routes/*.js"] --> CONTROLLERS["controllers/*.js"]
        CONTROLLERS --> SERVICES["services/*.js"]
        SERVICES --> MODELS["models/*.js"]
    end
    
    subgraph "Database Abstraction"
        MODELS --> ORM["Sequelize/Mongoose/Prisma"]
        ORM --> CONN["connection.js"]
        CONN --> DB["Database"]
    end
    
    subgraph "Connection Management"
        CONN --> POOL["connectionPool"]
        CONN --> RETRY["retryConnection()"]
        POOL --> CONFIG["poolConfig{max, min, idle}"]
    end
    
    subgraph "Transaction Handling"
        SERVICES --> TXN["transaction"]
        TXN --> COMMIT["commit()"]
        TXN --> ROLLBACK["rollback()"]
    end
```

### Database Integration Best Practices

| Aspect | Best Practice | Implementation |
|--------|---------------|----------------|
| ORM/ODM Selection | Use established libraries | Sequelize (SQL), Mongoose (MongoDB), Prisma |
| Connection Management | Implement connection pooling | `createPool()`, proper max/min settings |
| Error Handling | Handle connection failures | Try-catch, reconnection logic |
| Migrations | Version control schema changes | Migration scripts, sequential versioning |
| Transactions | Use for data integrity | Wrap related operations in transactions |
| Query Optimization | Monitor and optimize queries | Indexing, query analysis |
| Security | Prevent SQL injection | Parameterized queries, ORM features |

Sources: [rules-new/node-express.mdc:32-39]()

## Authentication

The Node.js `.cursorrules` provide detailed guidance on implementing authentication in Express.js applications.

### JWT Authentication Flow

```mermaid
sequenceDiagram
    participant CLIENT as "Client"
    participant AUTH as "authController.js"
    participant USER as "userService.js"
    participant JWT as "jwtUtils.js"
    participant DB as "Database"
    
    CLIENT->>AUTH: POST /auth/login {email, password}
    AUTH->>USER: findUserByEmail(email)
    USER->>DB: query user
    DB-->>USER: user data
    USER-->>AUTH: user object
    
    alt User not found
        AUTH-->>CLIENT: 401 {error: "Invalid credentials"}
    else User found
        AUTH->>USER: comparePassword(password, user.password)
        
        alt Password incorrect
            AUTH-->>CLIENT: 401 {error: "Invalid credentials"}
        else Password correct
            AUTH->>JWT: generateTokens(user.id)
            JWT-->>AUTH: {accessToken, refreshToken}
            AUTH->>USER: updateRefreshToken(user.id, refreshToken)
            USER->>DB: update user
            AUTH-->>CLIENT: 200 {accessToken, refreshToken, user}
        end
    end
    
    Note over CLIENT,AUTH: For protected routes
    CLIENT->>AUTH: Request with Authorization: Bearer token
    AUTH->>JWT: verifyToken(token)
    
    alt Token valid
        JWT-->>AUTH: decoded payload
        AUTH->>USER: findUserById(decoded.id)
        USER->>DB: query user
        DB-->>USER: user data
        USER-->>AUTH: user object
        AUTH-->>CLIENT: Proceed to protected route
    else Token invalid
        JWT-->>AUTH: verification error
        AUTH-->>CLIENT: 401 {error: "Unauthorized"}
    end
```

### Authentication Components and Best Practices

| Component | Implementation | Best Practice |
|-----------|----------------|---------------|
| JWT Tokens | `jsonwebtoken` package | Short-lived access tokens (15m), longer refresh tokens (7d) |
| Password Storage | `bcrypt` | Min 10 salt rounds, never store plain passwords |
| Token Storage | HTTP-only cookies or local storage | HTTP-only, secure cookies preferred for security |
| Middleware | `authMiddleware.js` | Verify token, extract user, check permissions |
| Role-Based Access | `checkRole(role)` middleware | Implement role verification after authentication |
| Refresh Flow | `refreshToken` endpoint | Secure token rotation, detect token reuse |
| Logout | `logout` endpoint | Invalidate tokens, remove from storage/database |

Sources: [rules-new/node-express.mdc:40-47]()

## Security

Security is a critical aspect of Node.js applications. The `.cursorrules` provide comprehensive guidance on implementing security measures.

### Security Implementation Architecture

```mermaid
graph TD
    subgraph "Security Layers"
        TRANSPORT["Transport Security"]
        HEADERS["Security Headers"]
        INPUT["Input Validation"]
        AUTH["Authentication"]
        AUTHZ["Authorization"]
        RATELIMIT["Rate Limiting"]
        LOG["Security Logging"]
    end
    
    subgraph "Implementation"
        TRANSPORT --> HTTPS["https module/configuration"]
        HEADERS --> HELMET["helmet()"]
        HEADERS --> CSP["contentSecurityPolicy"]
        HEADERS --> HSTS["strictTransportSecurity"]
        
        INPUT --> VALIDATOR["express-validator"]
        INPUT --> SANITIZE["sanitization"]
        
        AUTH --> AUTHMW["authMiddleware.js"]
        AUTH --> JWT["jwtUtils.js"]
        
        AUTHZ --> RBAC["roleBasedAccess"]
        
        RATELIMIT --> EXPRESSLIMIT["express-rate-limit"]
        RATELIMIT --> REDISTORE["RedisStore"]
        
        LOG --> WINSTON["winston logger"]
        LOG --> MORGAN["morgan"]
    end
```

### Security Measures Table

| Security Aspect | Implementation | Purpose |
|-----------------|----------------|---------|
| CORS | `app.use(cors({ origin: ['trusted-domain.com'] }))` | Restrict cross-origin requests |
| Rate Limiting | `rateLimit({ windowMs: 15*60*1000, max: 100 })` | Prevent brute force/DoS attacks |
| Security Headers | `app.use(helmet())` | Set secure HTTP headers |
| Input Validation | `{ body, param, query }.isEmail().isLength()` | Prevent injection attacks |
| XSS Protection | `express-sanitize-xss` | Sanitize user input |
| CSRF Protection | `csurf` middleware | Prevent cross-site request forgery |
| Authentication | JWT with proper expiration | Secure user sessions |
| Dependency Security | `npm audit`, regular updates | Prevent known vulnerabilities |

Sources: [rules-new/node-express.mdc:48-55]()

## Performance

The `.cursorrules` provide guidance on optimizing performance in Node.js applications, including caching, async operations, and resource management.

### Performance Optimization Techniques

```mermaid
graph TD
    subgraph "Performance Areas"
        CODE["Code Optimization"]
        CACHE["Caching"]
        ASYNC["Async Operations"]
        DB["Database Optimization"]
        SCALE["Scaling"]
        MONITOR["Monitoring"]
    end
    
    CODE --> EVENTLOOP["Non-blocking Event Loop"]
    CODE --> STREAM["Stream Processing"]
    CODE --> MEMORY["Memory Management"]
    
    CACHE --> MEMORYCACHE["node-cache"]
    CACHE --> REDISCACHE["Redis caching"]
    CACHE --> RESPONSECACHE["HTTP response caching"]
    
    ASYNC --> PROMISES["Promise.all()"]
    ASYNC --> ASYNCAWAIT["async/await"]
    ASYNC --> WORKER["worker_threads"]
    
    DB --> INDICES["Database Indices"]
    DB --> POOLING["Connection Pooling"]
    DB --> QUERIES["Query Optimization"]
    
    SCALE --> CLUSTER["cluster module"]
    SCALE --> LB["Load Balancing"]
    SCALE --> PM2["PM2 process manager"]
    
    MONITOR --> METRICS["Prometheus/Grafana"]
    MONITOR --> LOGGING["Winston/Morgan"]
    MONITOR --> TRACING["OpenTelemetry"]
```

### Node.js Performance Best Practices

| Performance Aspect | Implementation | Benefit |
|--------------------|----------------|---------|
| Caching | Redis for sessions/data, `node-cache` for local | Reduce database load, improve response time |
| Async Operations | `async/await` with proper error handling | Non-blocking I/O, better resource utilization |
| Connection Pooling | Database connection reuse | Reduced connection overhead |
| Logging | Winston with appropriate log levels | Lower I/O impact, better diagnostics |
| Monitoring | Prometheus metrics, health endpoints | Real-time performance tracking |
| Clustering | `cluster` module, PM2 | Utilize multi-core CPUs |
| Memory Management | Prevent leaks, manage large objects | Stable memory footprint |
| Compression | `compression()` middleware | Reduced bandwidth usage |

Sources: [rules-new/node-express.mdc:56-62]()

## Testing

The `.cursorrules` emphasize comprehensive testing for Node.js applications, covering unit, integration, and functional testing.

### Testing Structure for Node.js Applications

```mermaid
graph TD
    subgraph "Test Types"
        UNIT["Unit Tests"]
        INT["Integration Tests"]
        E2E["End-to-End Tests"]
    end
    
    subgraph "Test Tools"
        JEST["Jest"]
        MOCHA["Mocha/Chai"]
        SUPERTEST["SuperTest"]
        MOCK["Mocking Libraries"]
    end
    
    subgraph "Test Files Structure"
        UNITDIR["tests/unit/"]
        INTDIR["tests/integration/"]
        E2EDIR["tests/e2e/"]
    end
    
    UNIT --> UNITDIR
    UNITDIR --> UTILTEST["utils.test.js"]
    UNITDIR --> SERVICETEST["userService.test.js"]
    UNITDIR --> MIDDLEWARETEST["authMiddleware.test.js"]
    
    INT --> INTDIR
    INTDIR --> ROUTETEST["userRoutes.test.js"]
    INTDIR --> CONTROLLERTEST["authController.test.js"]
    INTDIR --> DBTEST["database.test.js"]
    
    E2E --> E2EDIR
    E2EDIR --> AUTHFLOW["authFlow.test.js"]
    E2EDIR --> USERFLOW["userFlow.test.js"]
    
    UNIT --> JEST
    INT --> SUPERTEST
    UNIT --> MOCK
    MOCK --> SINON["Sinon.js"]
    MOCK --> JESTMOCK["Jest Mock Functions"]
```

### Testing Best Practices

| Testing Level | Tools | Test Focus |
|---------------|-------|------------|
| Unit Testing | Jest, Mocha/Chai | Functions, services, utilities in isolation |
| Integration Testing | Supertest, Jest | API endpoints, database interactions |
| End-to-End Testing | Cypress, Puppeteer | Complete user flows, UI interactions |
| Mocking | Sinon, Jest mocks, nock | External services, databases, APIs |
| Test Coverage | Istanbul/nyc | Ensure comprehensive test coverage (>80%) |
| Test Organization | Test files next to implementation | Easy to locate and maintain tests |
| CI Integration | GitHub Actions, Jenkins | Automated test runs on commits/PRs |

Sources: [rules-new/node-express.mdc:64-71]()

## Deployment

The `.cursorrules` provide guidance on deploying Node.js applications, including containerization, CI/CD, and environment configuration.

### Node.js Deployment Pipeline

```mermaid
flowchart TD
    subgraph "Development Environment"
        CODE["Source Code"]
        TESTS["Tests"]
        LINT["Linting"]
    end
    
    subgraph "CI/CD Pipeline"
        CODE --> BUILD["npm build"]
        BUILD --> UNITTEST["npm test"]
        UNITTEST --> INTEGRATION["Integration Tests"]
        INTEGRATION --> DOCKER["Docker Build"]
        DOCKER --> PUSH["Push to Registry"]
    end
    
    subgraph "Deployment Environments"
        PUSH --> STAGING["Staging Environment"]
        STAGING --> VALIDATION["Smoke Tests"]
        VALIDATION --> PRODUCTION["Production Environment"]
    end
    
    subgraph "Production Infrastructure"
        PRODUCTION --> LOADBALANCER["Load Balancer"]
        LOADBALANCER --> INSTANCE1["Node Instance 1"]
        LOADBALANCER --> INSTANCE2["Node Instance 2"]
        LOADBALANCER --> INSTANCEN["Node Instance N"]
        
        INSTANCE1 --> METRICS["Metrics Collection"]
        INSTANCE2 --> METRICS
        INSTANCEN --> METRICS
        
        METRICS --> MONITORING["Monitoring/Alerting"]
    end
```

### Deployment Best Practices

| Component | Implementation | Best Practice |
|-----------|----------------|---------------|
| Containerization | Dockerfile, Docker Compose | Multi-stage builds, minimal images |
| Process Management | PM2, Kubernetes | Clustering, auto-restart, zero downtime |
| Environment Config | `.env` files, environment variables | Never commit secrets, validate config |
| CI/CD | GitHub Actions, Jenkins | Automated testing, deployment |
| Monitoring | Prometheus, Grafana | Real-time metrics, alerting |
| Logging | ELK Stack, Cloud logging | Centralized log management |
| Scaling | Horizontal scaling, auto-scaling | Handle traffic spikes |
| Security | Regular security audits | Scan dependencies, update packages |

Sources: [rules-new/node-express.mdc:72-78]()

## Node.js Best Practices

The `.cursorrules` emphasize general Node.js best practices to ensure code quality, maintainability, and performance.

### Core Node.js Best Practices

```mermaid
mindmap
    root("Node.js Best Practices")
        Coding_Style
            ("Use_async/await")
            ("Avoid_callback_hell")
            ("Use_destructuring")
            ("Consistent_naming")
        Error_Handling
            ("Try-catch_in_async_functions")
            ("Central_error_handler")
            ("Custom_error_classes")
            ("Proper_logging")
        Process_Management
            ("Handle_SIGTERM/SIGINT")
            ("Graceful_shutdown")
            ("Unhandled_rejection_handling")
            ("Cluster_mode")
        Configuration
            ("Environment_variables")
            ("Configuration_validation")
            ("Secrets_management")
        Security
            ("Regular_dependency_updates")
            ("Security_headers")
            ("Input_validation")
            ("Authentication_best_practices")
        Documentation
            ("JSDoc_comments")
            ("API_documentation")
            ("README_maintenance")
```

### Node.js Code Quality Practices

| Area | Best Practice | Implementation |
|------|---------------|----------------|
| Async Programming | Use async/await | `async function handler() { try {...} catch {...} }` |
| Error Handling | Centralized error handling | Global error middleware for Express |
| Code Organization | Modular architecture | Separate routes, controllers, services |
| Logging | Structured logging | Winston with levels and proper formatting |
| Configuration | Environment-based config | dotenv with validation |
| Dependencies | Keep dependencies updated | Regular npm audit, dependency updates |
| Code Style | Consistent formatting | ESLint, Prettier |
| Documentation | Self-documenting code | JSDoc comments, API documentation |

Sources: [rules-new/node-express.mdc:80-86]()

## Conclusion

The Node.js `.cursorrules` provide comprehensive guidance for developing robust, secure, and performant backend applications. By integrating these rules with Cursor AI, developers can ensure consistent code quality and adherence to industry best practices.

To use these rules in your project:

1. Add the `node-express.mdc` file to your project root or `.cursor` directory
2. Rename it to `.cursorrules`
3. Configure the globs to match your project structure
4. Let Cursor AI generate code that follows these best practices

For related backend development approaches, see [Python and FastAPI](#5.1) and [ASP.NET](#5.2) documentation pages.

Sources: [rules-new/node-express.mdc:1-4]()

---

# Page: Google Apps Script

# Google Apps Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules](rules/typescript-clasp-cursorrules-prompt-file/.cursorrules)
- [rules/typescript-clasp-cursorrules-prompt-file/README.md](rules/typescript-clasp-cursorrules-prompt-file/README.md)

</details>



This document provides comprehensive guidance on developing Google Apps Script applications using TypeScript and clasp (Command Line Apps Script Projects). It covers development practices, coding standards, performance optimization, and integration with Google Workspace services. For general TypeScript guidelines not specific to Google Apps Script, see [TypeScript](#7.2).

## Overview

Google Apps Script is a JavaScript-based scripting platform that enables automation and extension of Google Workspace applications. By combining TypeScript with Google Apps Script through clasp, developers gain type safety and modern development capabilities while building integrations for Google Sheets, Docs, Gmail, Calendar, and other Google services.

```mermaid
graph TD
    subgraph "Development Environment"
        A["TypeScript"]
        B["clasp CLI"]
        C["npm/package.json"]
    end
    
    subgraph "Google Apps Script Platform"
        D["Google Apps Script Runtime"]
        E["Google Workspace Services"]
        F["Apps Script Triggers"]
    end
    
    A -->|"Transpiled to"| G["JavaScript"]
    B -->|"Uploads to"| D
    G -->|"Used by"| D
    C -->|"Manages"| A
    C -->|"Configures"| B
    D -->|"Accesses"| E
    F -->|"Invokes"| D
    
    E --> E1["SpreadsheetApp"]
    E --> E2["DocumentApp"]
    E --> E3["GmailApp"]
    E --> E4["DriveApp"]
    E --> E5["CalendarApp"]
    E --> E6["FormApp"]
```

Sources: [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:31-36](), [rules/typescript-clasp-cursorrules-prompt-file/README.md:5-24]()

## Development Environment and Setup

The TypeScript-Google Apps Script development environment centers around clasp, which enables local development and deployment to Google's Apps Script platform.

```mermaid
flowchart LR
    subgraph "Local Development"
        A["TypeScript Files (.ts)"]
        B["package.json"]
        C["tsconfig.json"]
        D[".clasp.json"]
    end
    
    subgraph "Deployment Process"
        E["clasp push"]
        F["clasp pull"]
        G["clasp deploy"]
    end
    
    subgraph "Google Apps Script"
        H["Script Project"]
        I["Deployed Version"]
        J["Execution Log"]
    end
    
    A -->|"Transpiled"| K["JavaScript Files (.js)"]
    K --> E
    B -->|"Defines Dependencies"| A
    C -->|"Configures TypeScript"| A
    D -->|"Contains Project ID"| E
    
    E -->|"Uploads Code"| H
    F -->|"Downloads Code"| A
    G -->|"Creates"| I
    H -->|"Runs Code"| J
    I -->|"Accessible to Users"| L["Google Workspace"]
```

Sources: [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:47-49]()

## Code Structure and Style Guidelines

### Naming Conventions and File Organization

TypeScript files in Google Apps Script projects should follow clear naming and structural patterns to ensure maintainability.

| Element | Convention | Example |
|---------|------------|---------|
| Class names | PascalCase | `SpreadsheetProcessor` |
| Functions/Methods | camelCase | `processData()` |
| Variables | camelCase with auxiliary verbs | `isProcessing`, `hasError` |
| Constants | UPPER_CASE or camelCase | `MAX_ROWS`, `defaultConfig` |
| Files | Descriptive, focused purpose | `DataProcessor.ts`, `SheetUtilities.ts` |

File structure should typically follow this pattern:

1. Exported functions (public API)
2. Helper functions (internal use)
3. Type definitions
4. Constants

Sources: [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:6-11](), [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:14-16]()

### TypeScript Usage

TypeScript provides significant advantages when developing Google Apps Script applications through static typing and modern language features.

```mermaid
graph TD
    A["TypeScript Features"]
    A --> B["Interfaces"]
    A --> C["Custom Types"]
    A --> D["Enums"]
    A --> E["Access Modifiers"]
    
    subgraph "Example Type Definitions"
        F["interface SheetData"]
        G["enum TriggerType"]
        H["type CellRange"]
    end
    
    subgraph "Google Apps Service Types"
        I["SpreadsheetApp"]
        J["DriveApp"]
        K["GmailApp"]
    end
    
    B -->|"Define"| F
    B -->|"Map to"| I
    C -->|"Create"| H
    D -->|"Represent"| G
    E -->|"Control"| L["Class Member Visibility"]
```

Key TypeScript recommendations:
- Prefer interfaces over types for better extensibility
- Use enums for Google Apps Script constants
- Implement custom types for Google Apps Script objects and return types
- Use function typing for callbacks

Sources: [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:18-22](), [rules/typescript-clasp-cursorrules-prompt-file/README.md:26-30]()

## Google Apps Script Services Integration

### Service Usage and Authorization

Google Apps Script provides access to various Google Workspace services through specialized API classes.

```mermaid
graph TD
    A["Google Apps Script"] --> B["Core Services"]
    A --> C["Advanced Services"]
    A --> D["External APIs"]
    
    B --> B1["SpreadsheetApp"]
    B --> B2["DocumentApp"]
    B --> B3["GmailApp"]
    B --> B4["DriveApp"]
    B --> B5["FormApp"]
    B --> B6["CalendarApp"]
    B --> B7["ScriptApp"]
    B --> B8["UrlFetchApp"]
    B --> B9["CacheService"]
    B --> B10["PropertiesService"]
    
    C --> C1["AdminDirectory"]
    C --> C2["Analytics"]
    C --> C3["Sheets"]
    C --> C4["Drive"]
    
    D --> D1["External REST APIs"]
    D --> D2["Third-party Services"]
    
    E["ScriptApp.getOAuthToken()"] --> D
    F["OAuth2 Library"] --> D
    
    G["Authorization Scopes"] --> B
    G --> C
```

Sources: [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:30-36]()

### Triggers and Event-Driven Programming

Google Apps Script supports various trigger types to execute code based on events.

| Trigger Type | Description | Example Use Case |
|--------------|-------------|-----------------|
| Time-based | Executes at scheduled intervals | Daily report generation |
| Event-driven | Responds to Google Workspace events | Form submission processing |
| Simple | Manually attached to UI elements | Button click in Sheets |
| Installable | Programmatically created | Watching for file changes |

Sources: [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:33-35]()

## Performance Optimization

### Quota Management and Efficient API Usage

Google Apps Script operates within specific execution limits and quotas that must be managed for optimal performance.

```mermaid
flowchart TD
    A["Performance Optimization Strategies"]
    
    A --> B["API Call Minimization"]
    A --> C["Batch Operations"]
    A --> D["Caching"]
    A --> E["Efficient Data Structures"]
    
    B --> B1["Reduce SpreadsheetApp.getActiveSpreadsheet() calls"]
    B --> B2["Store references to frequently accessed objects"]
    
    C --> C1["Sheet.getValues() for ranges instead of cell by cell"]
    C --> C2["Sheet.setValues() for bulk updates"]
    
    D --> D1["CacheService for temporary data"]
    D --> D2["PropertiesService for persistent settings"]
    
    E --> E1["Use objects over arrays for lookups"]
    E --> E2["Minimize data transformations"]
    
    F["Execution Quotas"] --> F1["6-minute runtime limit"]
    F --> F2["Daily quota limitations"]
```

Key optimization techniques:
- Cache results to avoid redundant API calls
- Use batch operations for reading/writing data
- Implement pagination for large datasets
- Avoid nested loops when processing large ranges

Sources: [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:37-42]()

## Common Use Cases and Applications

Google Apps Script with TypeScript enables the development of various solutions that extend and automate Google Workspace applications.

### Application Types

| Application Type | Description | Key Services |
|------------------|-------------|-------------|
| Sheets Automation | Custom functions, data validation, complex calculations | SpreadsheetApp |
| Gmail Add-ons | Email categorization, automated responses | GmailApp, CardService |
| Calendar Management | Event management, notifications, scheduling analysis | CalendarApp |
| Document Processing | Automated document creation and modification | DocumentApp |
| Form Response Processing | Response analysis, report generation, follow-ups | FormApp |
| Drive File Management | File organization, permissions management | DriveApp |
| Classroom Tools | Assignment tracking, grade management | ClassroomApp |
| Slides Generation | Automated presentation creation | SlidesApp |
| Meet Integration | Attendance tracking, follow-up emails | AdminReports |
| Sites Management | Content management for Google Sites | SitesApp |

Sources: [rules/typescript-clasp-cursorrules-prompt-file/README.md:5-24]()

## Best Practices for Error Handling and Security

### Error Handling and Logging

```mermaid
flowchart TD
    A["Error Handling Strategies"]
    
    A --> B["Try-Catch Blocks"]
    A --> C["Logging"]
    A --> D["Graceful Degradation"]
    A --> E["User Feedback"]
    
    B --> B1["try { 
      // Risky operations 
    } catch(e) { 
      // Handle errors 
    }"]
    
    C --> C1["Console.log()"]
    C --> C2["Logger.log()"]
    
    D --> D1["Default values"]
    D --> D2["Fallback behavior"]
    
    E --> E1["UI notifications"]
    E --> E2["Email alerts"]
    
    F["Common Error Scenarios"]
    F --> F1["API quotas exceeded"]
    F --> F2["Permission issues"]
    F --> F3["Invalid user input"]
    F --> F4["Network failures"]
```

### Security Considerations

- Implement proper authorization scopes (minimize to what's needed)
- Avoid storing sensitive information in script properties
- Validate user input before processing
- Use OAuth2 for secure external API access
- Review permissions before sharing scripts

Sources: [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:43-47]()

## Development Workflow

The recommended workflow for TypeScript Google Apps Script development follows these steps:

1. Initialize project with clasp and TypeScript configuration
2. Develop locally with TypeScript type checking
3. Push code to Google Apps Script using clasp
4. Test in the Google Apps Script environment
5. Deploy versions for production use
6. Monitor execution logs for errors

Sources: [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:47-49]()

---

# Page: Blockchain Development Rules

# Blockchain Development Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)
- [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules](rules/solidity-foundry-cursorrules-prompt-file/.cursorrules)
- [rules/solidity-foundry-cursorrules-prompt-file/README.md](rules/solidity-foundry-cursorrules-prompt-file/README.md)

</details>



This page provides an overview of the cursor rules for blockchain and smart contract development available in the repository. These rules are designed to enforce best practices for developing secure, efficient, and well-documented blockchain applications with a focus on Ethereum-based technologies. For specific implementation details of Solidity with Foundry, see [Solidity and Foundry](#6.1).

## Overview of Blockchain Development Rules

The blockchain development rules in this repository primarily focus on smart contract development using Solidity and supporting frameworks like Foundry and Hardhat. These rules establish guidelines for secure coding practices, testing methodologies, and deployment strategies specific to blockchain environments.

```mermaid
flowchart TD
    A["Blockchain Development Rules"] --> B["Solidity Development"]
    A --> C["Smart Contract Security"]
    A --> D["Testing & QA"]
    A --> E["Performance Optimization"]
    A --> F["Development Workflows"]
    
    B --> B1["Coding Standards"]
    B --> B2["Design Patterns"]
    B --> B3["Dependencies"]
    
    C --> C1["Security Best Practices"]
    C --> C2["Vulnerability Prevention"]
    C --> C3["Access Control"]
    
    D --> D1["Foundry Testing"]
    D --> D2["Test Coverage"]
    D --> D3["Fuzz Testing"]
    
    E --> E1["Gas Optimization"]
    E --> E2["Storage Layout"]
    
    F --> F1["Development Tools"]
    F --> F2["Deployment"]
    F --> F3["Documentation"]
```

Sources: [README.md:191-193](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:1-67]()

## Available Blockchain Rule Sets

The repository includes multiple specialized rule sets for blockchain development:

| Rule Set | Focus | Application |
|----------|-------|-------------|
| Solidity Foundry | Core Solidity development with Foundry tooling | Smart contract development with advanced testing |
| Solidity Hardhat | Solidity development using Hardhat framework | Smart contract development with JavaScript/TypeScript tooling |
| Solidity React | Integration of blockchain apps with React | Frontend dApp development with web3 libraries |
| Rell Blockchain | Specialized rules for Rell language | Chromia blockchain development |

### Blockchain Technology Diagram

```mermaid
graph TD
    subgraph "Smart Contract Languages & Tools"
        A["Solidity"] --> A1["Foundry"]
        A --> A2["Hardhat"]
        B["Rell"] --> B1["Chromia Tools"]
    end

    subgraph "Frontend Integration"
        C["React"] --> C1["Web3.js"]
        C --> C2["ethers.js"]
    end

    subgraph "Blockchain Platforms"
        D["Ethereum"]
        E["Chromia"]
        F["L2 Solutions"]
    end

    A --"deploys to"--> D
    A --"deploys to"--> F
    B --"deploys to"--> E
    C1 --"interacts with"--> A
    C2 --"interacts with"--> A
```

Sources: [README.md:191-193](), [rules/solidity-foundry-cursorrules-prompt-file/README.md:6-16]()

## Solidity Best Practices

The core of blockchain development rules in this repository focuses on Solidity development, with particular emphasis on security, efficiency, and maintainability.

### Code Structure and Style

```mermaid
classDiagram
    class "Contract Naming" {
        +CamelCase for contracts
        +PascalCase for interfaces (I-prefixed)
        +Use explicit function visibility
    }
    
    class "Security Patterns" {
        +Checks-Effects-Interactions pattern
        +Pull over push payment pattern
        +Circuit breakers (Pausable)
    }
    
    class "Contract Architecture" {
        +Interface Segregation
        +Upgradeable Contracts
        +Effective Storage Patterns
    }
    
    class "Documentation" {
        +NatSpec comments
        +Event documentation
        +Thorough function documentation
    }
    
    "Security Patterns" --> "Contract Architecture": informs
    "Contract Naming" --> "Documentation": enhances
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:23-67]()

### Key Security Considerations

The rules emphasize several critical security practices for blockchain development:

1. **Reentrancy Prevention**: Following the Checks-Effects-Interactions pattern and using OpenZeppelin's ReentrancyGuard
2. **Access Control**: Implementing fine-grained permissions using OpenZeppelin's AccessControl
3. **Arithmetic Safety**: Using Solidity 0.8.0+ for built-in overflow/underflow protection
4. **Safe External Calls**: Using OpenZeppelin's Address and SafeERC20 libraries
5. **Proper Randomness**: Implementing Chainlink VRF or similar oracle solutions for trustworthy randomness
6. **Time-based Controls**: Implementing timelocks for sensitive operations
7. **Gas Optimization**: Optimizing contract code to reduce gas costs while maintaining security

```mermaid
graph TD
    subgraph "openZeppelin" 
        OZ1["AccessControl"]
        OZ2["ReentrancyGuard"]
        OZ3["Pausable"]
        OZ4["SafeERC20"]
        OZ5["TimelockController"]
    end

    subgraph "solidity8Features"
        SF1["Built-in Overflow Protection"]
        SF2["Custom Errors"]
        SF3["Immutable Variables"]
    end

    subgraph "designPatterns"
        DP1["Checks-Effects-Interactions"]
        DP2["Pull Payment"]
        DP3["Rate Limiting"]
        DP4["State Machine"]
    end

    DP1 --"prevents"--> V1["Reentrancy Attacks"]
    DP2 --"prevents"--> V2["DoS Attacks"]
    DP3 --"prevents"--> V3["Economic Attacks"]
    OZ2 --"prevents"--> V1
    OZ3 --"implements"--> C1["Circuit Breakers"]
    SF1 --"prevents"--> V4["Overflow Vulnerabilities"]
    OZ1 --"enables"--> C2["Fine-grained Permissions"]
    OZ5 --"enables"--> C3["Time-based Governance"]
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:25-67]()

## Testing and Quality Assurance

Blockchain development requires rigorous testing to ensure security and correctness. The rules emphasize a comprehensive testing approach:

### Foundry Testing Framework

```mermaid
flowchart LR
    subgraph "Foundry Testing Types"
        A["Unit Tests"] --> A1["function setup()"]
        A --> A2["vm.prank() / vm.startPrank()"]
        
        B["Fuzz Testing"] --> B1["Property-based Tests"]
        B --> B2["Invariant Tests"]
        
        C["Fork Testing"] --> C1["Live Environment Tests"]
        C --> C2["Integration Tests"]
        
        D["Gas Testing"] --> D1["Gas Snapshots"]
        D --> D2["Optimization Tests"]
    end
    
    A --"verifies"--> E["Correctness"]
    B --"uncovers"--> F["Edge Cases"]
    C --"validates"--> G["Real-world Behavior"]
    D --"ensures"--> H["Efficiency"]
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:68-86]()

### Security Analysis

The blockchain development rules emphasize the importance of security analysis tools and methodologies:

1. **Static Analysis**: Using tools like Slither and Mythril
2. **Formal Verification**: For critical contract components
3. **Gas Analysis**: Tracking gas usage and optimizing contracts
4. **Security Audits**: Conducting professional audits and bug bounties

A comprehensive testing strategy includes a combination of these approaches tailored to the specific needs of the project.

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:32-34](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:80-81]()

## Blockchain Development Workflow

The rules outline a development workflow specifically designed for blockchain projects:

```mermaid
graph TD
    A["Initialize Project"] --> B["Write Smart Contracts"]
    B --> C["Implement Tests"]
    C --> D["Local Testing"]
    D --> E["Security Analysis"]
    E --> F["Optimization"]
    F --> G["Testnet Deployment"]
    G --> H["Auditing"]
    H --> I["Production Deployment"]
    I --> J["Monitoring & Maintenance"]
    
    subgraph "Development Tools"
        T1["forge"]
        T2["cast"]
        T3["anvil"]
        T4["Slither/Mythril"]
    end
    
    B -.-> T1
    C -.-> T1
    D -.-> T3
    E -.-> T4
    G -.-> T2
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:92-101]()

### Foundry Tools

The Foundry development framework includes specialized tools for different phases of blockchain development:

- **forge**: Compilation, testing, and deployment of smart contracts
- **cast**: Command-line interaction with deployed contracts
- **anvil**: Local Ethereum network for testing

The rules recommend specific configurations in `foundry.toml` for different needs, including deterministic deployment and IR-based compilation:

```toml
# Recommended via_ir configuration for optimization
[profile.via_ir]
via_ir = true
test = 'src'
out = 'via_ir-out'

# Recommended deterministic configuration for consistent testing
[profile.deterministic]
block_number = 17722462
block_timestamp = 1689711647
bytecode_hash = 'none'
cbor_metadata = false
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:94-142]()

## Documentation Requirements

The rules place significant emphasis on thorough documentation for blockchain projects:

1. **Code Documentation**: NatSpec comments for all public and external functions
2. **Architecture Documentation**: Overall system design and component interactions
3. **Decision Logs**: Rationale behind key architectural decisions
4. **Security Considerations**: Documentation of potential risks and mitigations
5. **Testing Documentation**: Clear documentation of test scenarios and purpose

```mermaid
graph TD
    A["Smart Contract Documentation"] --> B["NatSpec Comments"]
    A --> C["Event Documentation"]
    A --> D["Function Descriptions"]
    
    E["System Documentation"] --> F["Architecture Diagrams"]
    E --> G["Component Interactions"]
    E --> H["Deployment Procedures"]
    
    I["Security Documentation"] --> J["Risk Assessment"]
    I --> K["Vulnerability Analysis"]
    I --> L["Mitigation Strategies"]
    
    M["Test Documentation"] --> N["Test Scenarios"]
    M --> O["Coverage Reports"]
    M --> P["Invariant Descriptions"]
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:102-109]()

## Dependencies and Libraries

The rules recommend specific dependencies for blockchain development:

| Library | Purpose | Use Case |
|---------|---------|----------|
| OpenZeppelin | Standard implementations | Security, tokens, access control |
| Solady | Gas optimization | Performance-critical operations |
| Chainlink | Oracle solutions | External data, VRF |

When using these libraries, the rules recommend installing them with Foundry's package manager and properly configuring remappings in `foundry.toml`.

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:110-116]()

## Smart Contract Design Patterns

```mermaid
classDiagram
    class "AccessControl" {
        +OpenZeppelin implementation
        +Role-based permissions
        +Fine-grained access
    }
    
    class "UpgradeablePatterns" {
        +Proxy pattern
        +Diamond pattern
        +Beacon pattern
    }
    
    class "SecurityPatterns" {
        +ReentrancyGuard
        +PullPayment
        +RateLimiting
        +CircuitBreakers
    }
    
    class "TokenPatterns" {
        +ERC20Snapshot
        +ERC20Permit
        +ERC20Votes
        +ERC721/ERC1155
    }
    
    "AccessControl" --> "SecurityPatterns": enhances
    "UpgradeablePatterns" --> "SecurityPatterns": considers
    "TokenPatterns" --> "SecurityPatterns": implements
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:25-55]()

## Example Applications

The blockchain development rules support a wide range of decentralized applications:

1. **DeFi Protocols**: Lending platforms, decentralized exchanges, yield optimization
2. **NFT & Token Systems**: ERC-20, ERC-721, ERC-1155 implementations
3. **DAO Governance**: Voting systems, proposals, treasury management
4. **Marketplaces**: Escrow systems, auctions, decentralized commerce
5. **Oracle Solutions**: Data feeds, VRF implementations
6. **Layer 2 Solutions**: Sidechains, rollups, bridges
7. **Identity Systems**: Reputation, verification, authentication

Sources: [rules/solidity-foundry-cursorrules-prompt-file/README.md:6-16]()

## Conclusion

The blockchain development rules provided in this repository offer a comprehensive guide for developing secure, efficient, and well-documented blockchain applications. By following these guidelines, developers can improve the quality and security of their smart contracts, reduce vulnerabilities, and establish effective workflows for blockchain project development.

For specific implementation details of Solidity with Foundry, see [Solidity and Foundry](#6.1).

---

# Page: Solidity and Foundry

# Solidity and Foundry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules](rules/solidity-foundry-cursorrules-prompt-file/.cursorrules)
- [rules/solidity-foundry-cursorrules-prompt-file/README.md](rules/solidity-foundry-cursorrules-prompt-file/README.md)

</details>



## Purpose and Scope

This document provides detailed guidance on using `.cursorrules` for Solidity smart contract development with the Foundry framework. It covers security best practices, testing strategies, development workflows, and environment configuration for building secure, efficient blockchain applications. This content is specifically focused on the Solidity language and Foundry toolchain; for other blockchain development approaches, see [Blockchain Development Rules](#6).

Sources: [rules/solidity-foundry-cursorrules-prompt-file/README.md:25-30]()

## Overview of Solidity and Foundry Development

The Solidity and Foundry `.cursorrules` configuration establishes an opinionated framework for smart contract development that emphasizes security, gas optimization, comprehensive testing, and maintainable code. Foundry provides a suite of specialized tools that enhance the development experience compared to other frameworks.

```mermaid
graph TD
    A[".cursorrules System"] -->|"Configures"| B["Cursor AI"]
    B -->|"Assists with"| C["Solidity Development"]
    C -->|"Uses"| D["Foundry Framework"]
    
    subgraph "Smart Contract Development Ecosystem"
        C
        D -->|"Provides"| E["forge (Build & Test)"]
        D -->|"Provides"| F["cast (Contract Interaction)"]
        D -->|"Provides"| G["anvil (Local Testnet)"]
    end
    
    subgraph "Security & Best Practices"
        H["Security Patterns"]
        I["Gas Optimization"]
        J["Testing Strategies"]
    end
    
    A -->|"Enforces"| H
    A -->|"Guides"| I
    A -->|"Defines"| J
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:5-22](), [rules/solidity-foundry-cursorrules-prompt-file/README.md:17-23]()

## Key Development Capabilities

The `.cursorrules` file enables development of various blockchain applications:

| Application Type | Description |
|-----------------|-------------|
| DeFi Protocols | Lending platforms, DEXs, yield optimizers |
| NFT & Token Systems | ERC-20, ERC-721, ERC-1155 implementations |
| DAO Governance | Voting systems, proposal mechanisms |
| Marketplaces | Escrow systems, auction platforms |
| Oracle Systems | Data feeds, VRF implementations |
| Security Tools | Audit helpers, vulnerability scanners |
| Layer 2 Solutions | Sidechains, rollups, bridges |
| Identity Systems | Reputation, verification protocols |

Sources: [rules/solidity-foundry-cursorrules-prompt-file/README.md:6-16]()

## Solidity Best Practices

The `.cursorrules` system enforces a comprehensive set of Solidity coding standards and security patterns.

```mermaid
flowchart TD
    A["Solidity Best Practices"] --> B["Code Organization"]
    A --> C["Security Patterns"]
    A --> D["Gas Optimization"]
    A --> E["Contract Interactions"]
    
    B --> B1["CamelCase contracts"]
    B --> B2["IPascalCase interfaces"]
    B --> B3["Explicit visibility"]
    B --> B4["NatSpec comments"]
    
    C --> C1["Checks-Effects-Interactions"]
    C --> C2["ReentrancyGuard usage"]
    C --> C3["Pull over push payments"]
    C --> C4["Rate limiting"]
    C --> C5["AccessControl usage"]
    
    D --> D1["Variable packing"]
    D --> D2["Custom errors"]
    D --> D3["Immutable variables"]
    D --> D4["Solady for critical ops"]
    
    E --> E1["SafeERC20 for tokens"]
    E --> E2["Address library usage"]
    E --> E3["Chainlink VRF integration"]
    E --> E4["Timelocks for sensitive ops"]
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:23-67]()

### Coding Conventions

* Use CamelCase for contracts, PascalCase with "I" prefix for interfaces
* Apply explicit function visibility modifiers (public, external, internal, private)
* Include appropriate NatSpec comments for all public and external functions
* Utilize function modifiers for common checks to enhance readability
* Implement the Interface Segregation Principle for maintainable contracts

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:25-28]()

### Security Patterns

* Follow the Checks-Effects-Interactions pattern to prevent reentrancy attacks
* Use OpenZeppelin's ReentrancyGuard as additional protection
* Implement circuit breakers (pause functionality) with OpenZeppelin's Pausable
* Apply pull-over-push payment patterns to mitigate attacks
* Implement rate limiting for sensitive functions
* Use OpenZeppelin's AccessControl for fine-grained permissions
* Implement timelocks for sensitive operations

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:30-34](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:37-38](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:45-48]()

### Gas Optimization

* Use Solidity 0.8.0+ for built-in overflow/underflow protection
* Apply efficient storage patterns to optimize gas costs (variable packing)
* Use custom errors instead of revert strings
* Apply immutable variables for values set at construction time
* Utilize Solady for gas-critical operations
* Use assembly with caution and thorough documentation

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:36](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:42-43](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:52-53](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:57-60](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:65-66]()

### Token Standards and Interactions

* Use OpenZeppelin's SafeERC20 for token interactions
* Apply ERC20Permit for gasless approvals
* Use ERC20Votes for governance token implementations
* Implement ERC20Snapshot for historical balance lookups
* Use OpenZeppelin's Address library for safe contract interactions

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:40](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:49-51](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:56]()

## Testing and Quality Assurance with Foundry

Foundry provides powerful testing capabilities that the `.cursorrules` system leverages for comprehensive smart contract validation.

```mermaid
flowchart TD
    A["Foundry Testing Strategy"] --> B["Test Organization"]
    A --> C["Test Types"]
    A --> D["Simulation Tools"]
    A --> E["Quality Metrics"]
    
    B --> B1["setup function"]
    B --> B2["Test fixtures"]
    
    C --> C1["Unit tests"]
    C --> C2["Fuzz tests"]
    C --> C3["Invariant tests"]
    C --> C4["Stateful fuzzing"]
    C --> C5["Fork tests"]
    
    D --> D1["vm.startPrank/stopPrank"]
    D --> D2["vm.warp (time control)"]
    D --> D3["Cheatcodes"]
    
    E --> E1["Gas usage reports"]
    E --> E2["Test coverage"]
    E --> E3["Differential testing"]
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:68-86]()

### Testing Approach

* Implement a comprehensive strategy including unit, integration, and end-to-end tests
* Use a `setup` function in test files to initialize state and variables
* Write appropriate test fixtures using Foundry's standard libraries
* Implement proper setup and teardown in test files
* Configure deterministic testing with consistent `block_number` and `block_timestamp`

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:70-72](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:82-85]()

### Advanced Testing Techniques

* Leverage Foundry's fuzzing capabilities for property-based testing
* Write invariant tests for critical contract properties
* Implement stateful fuzzing tests for complex state transitions
* Use Foundry's fork testing to test against live environments
* Implement differential testing by comparing implementations
* Create gas usage tests to ensure operations remain efficient
* Use Foundry's cheatcodes for advanced testing scenarios

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:72-79](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:83]()

### Access Control Testing

* Use `vm.startPrank`/`vm.stopPrank` for testing access control mechanisms
* Test all permission-related functionalities thoroughly
* Verify expected behavior for unauthorized access

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:83]()

## Development Workflow and Tools

The `.cursorrules` file establishes a standardized workflow leveraging Foundry's specialized tools.

```mermaid
flowchart LR
    A["Development Workflow"] --> B["forge"]
    A --> C["cast"]
    A --> D["anvil"]
    A --> E["CI/CD Integration"]
    
    B --> B1["forge build (Compilation)"]
    B --> B2["forge test (Testing)"]
    B --> B3["forge script (Deployment)"]
    B --> B4["forge fmt (Formatting)"]
    
    C --> C1["cast call (Read contract)"]
    C --> C2["cast send (Write contract)"]
    C --> C3["cast estimate (Gas estimate)"]
    
    D --> D1["Local blockchain"]
    D --> D2["RPC simulation"]
    
    E --> E1["Static analysis"]
    E --> E2["Automated testing"]
    E --> E3["Deployment pipelines"]
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:92-100]()

### Foundry Tools Usage

* Use `forge` for compilation, testing, and deployment
* Leverage `cast` for command-line interaction with contracts
* Implement comprehensive Foundry scripts for deployment and verification
* Apply `forge fmt` for consistent code formatting
* Utilize Foundry's script capabilities for complex deployment sequences

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:94-98](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:100]()

### CI/CD Pipeline

* Implement a robust CI/CD pipeline for smart contract deployments
* Use static type checking and linting tools in pre-commit hooks
* Apply static analysis tools like Slither and Mythril in the development workflow

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:32](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:98-99]()

### Documentation Standards

* Document code thoroughly, focusing on "why" rather than "what"
* Maintain up-to-date API documentation for smart contracts
* Create comprehensive project documentation including architecture diagrams
* Document test scenarios and their purpose clearly
* Record any assumptions made in the contract design

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:104-109]()

## Dependencies and Environment Configuration

The `.cursorrules` system provides specific guidance on dependencies and environment setup.

### Recommended Dependencies

| Dependency | Purpose | Source |
|------------|---------|--------|
| OpenZeppelin | Core contract implementations and utilities | openzeppelin/openzeppelin-contracts |
| Solady | Gas-optimized utilities and implementations | vectorized/solady |

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:112-115]()

### Foundry Configuration

* Place remappings in `foundry.toml` instead of separate `remappings.txt` file
* Configure specialized profiles for different compilation needs:
  * `via_ir` profile for IR pipeline compilation
  * `deterministic` profile for reproducible builds with fixed parameters

```
# Example deterministic profile configuration
[profile.deterministic]
block_number = 17722462
block_timestamp = 1689711647
bytecode_hash = 'none'
cbor_metadata = false
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:117-142]()

## Practical Implementation Approach

For effective implementation of the `.cursorrules` guidance, follow this pattern:

```mermaid
sequenceDiagram
    participant Developer
    participant Cursor as "Cursor AI"
    participant Foundry as "Foundry Tools"
    participant Contract as "Smart Contract"
    participant Tests as "Test Suite"
    
    Developer->>Cursor: Place .cursorrules in project
    Developer->>Cursor: Request contract implementation
    Cursor->>Developer: Generate compliant smart contract code
    Developer->>Foundry: compile with forge build
    Foundry->>Developer: Return compilation results
    Developer->>Tests: Write tests following guidelines
    Developer->>Foundry: Run with forge test
    Foundry->>Developer: Return test results
    Developer->>Foundry: Deploy with forge script
    Foundry->>Contract: Deploy to blockchain
    Developer->>Cursor: Request test improvements
    Cursor->>Developer: Generate enhanced tests
    Developer->>Foundry: Validate with forge coverage
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:70-79](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:92-100]()

---

# Page: Language-Specific Rules

# Language-Specific Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules-new/cpp.mdc](rules-new/cpp.mdc)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules](rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules)
- [rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md](rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules](rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md](rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md)

</details>



This page documents the language-specific rules available in the awesome-cursorrules repository. These rules provide tailored guidance for Cursor AI code generation when working with specific programming languages, independent of frameworks or libraries. For framework-specific rules, see [Web Development Rules](#3) or [Backend Development Rules](#5).

## Purpose and Scope

Language-specific rules define coding standards, naming conventions, file organization, and best practices specific to particular programming languages. They help maintain consistent, high-quality code by ensuring that Cursor AI generates code that follows established language idioms and patterns.

Unlike framework-specific rules, which focus on architecture and patterns for specific libraries or platforms, language-specific rules provide foundational guidance that applies across any project using a particular language.

Sources: [README.md:178-212]()

## Core Components of Language-Specific Rules

Language-specific rules typically include the following key components:

| Component | Description | Examples |
|-----------|-------------|----------|
| Naming Conventions | Standards for variable, function, class, and file naming | PascalCase for C++ classes, camelCase for TypeScript variables |
| Code Organization | File structure, module patterns, and code layout | Header/implementation separation in C++, module exports in TypeScript |
| Memory Management | Guidelines for resource handling | Smart pointers in C++, garbage collection considerations in JS |
| Language Idioms | Language-specific patterns and features | Use of `std::optional` in C++, type guards in TypeScript |
| Project Structure | Directory organization and file naming patterns | include/src separation in C++, src/types structure in TypeScript |
| Error Handling | Approaches to managing exceptions and errors | Try/catch patterns, error codes vs exceptions |

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:8-134](), [rules-new/cpp.mdc:8-133]()

## Language-Specific Rule Structure

### Diagram: Language-Specific Rules Architecture

```mermaid
flowchart TD
    A["Language-Specific Rules File<br>(.cursorrules)"] --- B["File Pattern Matching<br>(globs directive)"]
    A --- C["Basic Principles<br>Section"]
    A --- D["Nomenclature<br>Section"]
    A --- E["Code Structure<br>Section"]
    A --- F["Language Idioms<br>Section"]
    A --- G["Project Structure<br>Section"]
    
    C --> C1["Documentation Standards"]
    C --> C2["Style Conventions"]
    
    D --> D1["Naming Conventions<br>(PascalCase, camelCase, etc.)"]
    D --> D2["Reserved Words<br>and Patterns"]
    
    E --> E1["Function Design"]
    E --> E2["Class Organization"]
    E --> E3["Module Patterns"]
    
    F --> F1["Standard Library Usage"]
    F --> F2["Language-Specific Features"]
    
    G --> G1["Directory Structure"]
    G --> G2["File Organization"]
```

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:8-134](), [rules-new/cpp.mdc:8-133]()

## Available Language-Specific Rules

### C++ Programming Guidelines

The C++ guidelines focus on modern C++ practices, memory management, and class design. These rules specify naming conventions (PascalCase for classes, camelCase for methods), project structure (include/src separation), and memory management approaches (RAII, smart pointers).

Key highlights include:
- Rule of Five/Zero for resource management
- SOLID principles for class design
- Smart pointer usage (`std::unique_ptr`, `std::shared_ptr`)
- Standard library utilization
- Concurrency best practices

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:8-134](), [rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md:1-30]()

### Python for LLM and ML Workflows

The Python rules for LLM and ML workflows emphasize code quality, modular design, and performance optimization for AI applications. They include guidance on type annotations, asynchronous programming, and ML-specific practices.

Key aspects include:
- Type hinting with the `typing` module
- Google-style docstrings
- Experiment configuration and tracking
- Asynchronous programming
- Caching and performance optimization

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:1-107](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md:1-39]()

### TypeScript and JavaScript

TypeScript and JavaScript rules focus on type safety, modern ECMAScript features, and consistent coding patterns. These guidelines cover everything from type annotations to module organization.

### Diagram: Code Entity to Rule Mapping

```mermaid
graph TD
    subgraph "C++ Rules"
        CPP["cpp-programming-guidelines<br>.cursorrules"] --- CPP1["PascalCase for Classes<br>Example: class MyClass"]
        CPP --- CPP2["camelCase for Methods<br>Example: void doSomething()"]
        CPP --- CPP3["std::unique_ptr<br>Memory Management"]
        CPP --- CPP4["RAII Pattern<br>Resource Management"]
    end
    
    subgraph "Python Rules"
        PY["python-llm-ml-workflow<br>.cursorrules"] --- PY1["Type Annotations<br>def func(x: int) -> str:"]
        PY --- PY2["Async Programming<br>async def fetch_data():"]
        PY --- PY3["ML Experiment Config<br>hydra.compose()"]
        PY --- PY4["LLM Context Management<br>conversation = deque()"]
    end
    
    subgraph "TypeScript Rules"
        TS["typescript-clasp<br>.cursorrules"] --- TS1["Interface Definitions<br>interface UserData {}"]
        TS --- TS2["Type Guards<br>function isUser(obj: any): obj is User"]
        TS --- TS3["Module Exports<br>export const func = ()"]
    end
```

Sources: [README.md:178-212](), [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:18-33](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:33-83]()

## Implementation and Usage

### Applying Language-Specific Rules to Projects

To apply language-specific rules to your project:

1. Choose the appropriate language-specific `.cursorrules` file from the repository
2. Copy the file to your project's root directory
3. Cursor AI will automatically apply these rules when generating code for files matching the specified patterns

For example, to apply C++ programming guidelines:

```bash
# Copy the C++ rules to your project
cp awesome-cursorrules/rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules .
```

Sources: [README.md:234-249]()

### Customizing Language-Specific Rules

You can customize the language-specific rules to match your project's specific requirements by modifying the `.cursorrules` file. This allows you to:

- Adjust naming conventions
- Modify code organization preferences
- Add project-specific idioms and patterns
- Integrate with your team's coding standards

### Diagram: Language Rule Customization Flow

```mermaid
sequenceDiagram
    participant "Developer" as Dev
    participant "awesome-cursorrules<br>Repository" as Repo
    participant "Project<br>Directory" as Project
    participant "Cursor AI" as Cursor
    
    Dev->>Repo: Find appropriate language rules
    Repo-->>Dev: Provide .cursorrules file
    Dev->>Dev: Customize rules as needed
    Dev->>Project: Place .cursorrules in project root
    Dev->>Cursor: Request code generation
    Cursor->>Project: Read .cursorrules configuration
    Cursor->>Cursor: Apply language-specific rules
    Cursor->>Dev: Generate compliant code
```

Sources: [README.md:234-249](), [README.md:250-265]()

## Combining with Other Rule Types

Language-specific rules can be combined with framework-specific or workflow-specific rules to create a comprehensive set of guidelines for Cursor AI. However, when combining rule types, consider:

1. **Rule Precedence**: More specific rules generally take precedence over more general ones
2. **Potential Conflicts**: Ensure there are no contradictory guidelines between different rule sets
3. **Scope Limitations**: Define clear boundaries between language-specific and framework-specific rules

Sources: [README.md:33-49]()

## Benefits of Language-Specific Rules

### Diagram: Value of Language-Specific Rules

```mermaid
graph TD
    A["Language-Specific Rules"] --> B["Code Quality"]
    A --> C["Developer Experience"]
    A --> D["Team Consistency"]
    A --> E["Onboarding"]
    A --> F["Maintenance"]
    
    B --> B1["Reduced Bugs"]
    B --> B2["Best Practice<br>Adherence"]
    
    C --> C1["Reduced Decision<br>Fatigue"]
    C --> C2["Consistent AI<br>Assistance"]
    
    D --> D1["Standardized<br>Code Style"]
    D --> D2["Shared Code<br>Vocabulary"]
    
    E --> E1["Faster Ramp-up"]
    E --> E2["Clear Standards<br>Documentation"]
    
    F --> F1["Predictable<br>Code Structure"]
    F --> F2["Easier<br>Code Reviews"]
```

Sources: [README.md:15-29]()

## Common Language-Specific Rule Patterns

Here's a comparison of common patterns across different language-specific rules:

| Language | Class/Type Naming | Variable Naming | File Structure | Error Handling |
|----------|------------------|----------------|----------------|----------------|
| C++ | PascalCase | camelCase | Separated header/implementation | Exceptions for unexpected errors |
| Python | PascalCase | snake_case | Module-based organization | Mix of exceptions and return types |
| TypeScript | PascalCase | camelCase | Module-based organization | Mix of exceptions and return types |
| JavaScript | PascalCase | camelCase | Module-based organization | Promise rejection and try/catch |
| Solidity | PascalCase | camelCase | Contract-based organization | Require statements and reverts |

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:18-33](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:33-83]()

## Conclusion

Language-specific rules provide a foundation for high-quality, consistent code generation with Cursor AI. By following established idioms and patterns for a particular language, these rules help maintain code quality and developer productivity across projects.

To explore specific language rules in more detail, see the child pages:
- [C++ Guidelines](#7.1)
- [TypeScript](#7.2)
- [Python](#7.3)

---

# Page: C++ Guidelines

# C++ Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules-new/cpp.mdc](rules-new/cpp.mdc)
- [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules](rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules)
- [rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md](rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md)

</details>



## Purpose and Scope

This document outlines comprehensive guidelines for C++ development when using Cursor AI. It provides standardized coding conventions, best practices, and structured approaches to ensure high-quality, maintainable C++ code. These guidelines apply to various C++ file types (`.cpp`, `.h`, `.hpp`, `.cxx`, `.cc`, `.c`), as well as build configuration files (`CMakeLists.txt`, `*.cmake`, `Makefile`).

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md:1-31](), [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:1-5]()

## C++ Guidelines Integration with Cursor AI

```mermaid
flowchart TD
    subgraph "Developer Environment"
        dev["Developer"]
        cursor["Cursor AI"]
        rules[".cursorrules file"]
    end
    
    subgraph "C++ Code"
        src["Source Files (.cpp, .cxx, .cc)"]
        hdr["Header Files (.h, .hpp)"]
        build["Build Files (CMake, Make)"]
    end
    
    dev -->|"Creates/Edits"| rules
    rules -->|"Configures"| cursor
    dev -->|"Requests code"| cursor
    cursor -->|"Generates according to guidelines"| src
    cursor -->|"Generates according to guidelines"| hdr
    cursor -->|"Generates according to guidelines"| build
    
    subgraph "Guideline Categories"
        naming["Naming Conventions"]
        funcs["Function Design"]
        classes["Class Structure"]
        memory["Memory Management"]
        project["Project Organization"]
    end
    
    rules --- naming
    rules --- funcs
    rules --- classes
    rules --- memory
    rules --- project
```

**C++ Guidelines Implementation Workflow**

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md:20-28](), [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:6-16]()

## Naming Conventions and Basic Principles

The guidelines establish clear naming conventions for all C++ code elements to ensure consistency and readability.

```mermaid
graph TD
    subgraph "C++ Naming Conventions"
        A["C++ Code Elements"] --> B["Classes/Structures"]
        A --> C["Variables/Functions/Methods"]
        A --> D["Constants/Macros"]
        A --> E["Files/Directories"]
        A --> F["Environment Variables"]
        A --> G["Boolean Variables"]
        
        B -->|"PascalCase"| B1["Example: UserAccount, DataProcessor"]
        C -->|"camelCase"| C1["Example: getUserData(), inputValue"]
        D -->|"ALL_CAPS"| D1["Example: MAX_BUFFER_SIZE, PI_VALUE"]
        E -->|"snake_case"| E1["Example: user_manager.cpp, data_utils.h"]
        F -->|"UPPERCASE"| F1["Example: API_KEY, DB_PASSWORD"]
        G -->|"Verb prefixes"| G1["Example: isValid, hasPermission, canEdit"]
    end
```

### Key Basic Principles:

- Use English for all code and documentation
- Always explicitly declare types (parameters and return values)
- Use Doxygen-style comments for public API documentation
- Maintain clean code structure without unnecessary blank lines
- Follow the one-definition rule (ODR)
- Avoid magic numbers by defining named constants
- Use complete words rather than abbreviations (with standard exceptions)

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:8-33](), [rules-new/cpp.mdc:8-33]()

## Function Design Guidelines

Functions should follow specific design principles to ensure maintainability and readability:

| Guideline | Description | Example |
|-----------|-------------|---------|
| Size Limit | Keep functions short (<20 instructions) | - |
| Single Responsibility | One clear purpose per function | `calculateTotalPrice()` vs `calculateAndSavePriceAndSendEmail()` |
| Naming Convention | Verb + subject | `processPayment()`, `validateInput()` |
| Boolean Return | Use `isX`, `hasX`, or `canX` prefix | `isValidUser()`, `hasPermission()` |
| Void Return | Use `executeX`, `saveX` prefix | `saveUserData()`, `executeQuery()` |
| Nesting Avoidance | Early returns, utility extraction | Instead of deep nesting, return early for edge cases |
| Parameter Reduction | Use structs/classes for multiple params | `void processOrder(OrderDetails details)` vs multiple parameters |
| Default Values | Use instead of null checks | `void setConfig(int timeout = 30)` |

The guidelines emphasize using standard library algorithms to reduce function nesting and improve code readability:
- Use `std::for_each`, `std::transform`, `std::find`, etc.
- Use lambda functions for simple operations
- Maintain a single level of abstraction within functions

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:35-52](), [rules-new/cpp.mdc:35-52]()

## Data and Class Structure

```mermaid
graph TD
    subgraph "C++ Class Design Guidelines"
        class["C++ Class Structure"] --> solid["SOLID Principles"]
        class --> size["Size Constraints"]
        class --> comp["Composition over Inheritance"]
        class --> interface["Interfaces: Abstract Classes/Concepts"]
        class --> encap["Encapsulation"]
        class --> rule5["Rule of Five/Zero"]
        
        size --> sizeCon["- <200 instructions\n- <10 public methods\n- <10 properties"]
        encap --> encapEx["- Private member variables\n- Public getters/setters\n- Const-correctness"]
        rule5 --> ruleEx["- Constructor\n- Destructor\n- Copy constructor\n- Copy assignment\n- Move assignment"]
    end
    
    subgraph "Data Guidelines"
        data["Data Principles"] --> composite["Composite Types over Primitives"]
        data --> valid["Internal Validation"]
        data --> immut["Immutability"]
        data --> const["Const/Constexpr"]
        data --> opt["std::optional"]
    end
```

### Data Guidelines:
- Encapsulate data in composite types rather than overusing primitives
- Implement validation within classes, not in functions
- Prefer immutability for data
- Use `const` for data that doesn't change and `constexpr` for compile-time constants
- Use `std::optional` for potentially null values

### Class Guidelines:
- Follow SOLID principles (Single responsibility, Open-closed, Liskov substitution, Interface segregation, Dependency inversion)
- Keep classes small and focused
- Implement proper resource management using Rule of Five (or Rule of Zero)
- Ensure proper encapsulation with private members and controlled access
- Use const-correctness for member functions
- Use abstract classes or concepts to declare interfaces

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:54-74](), [rules-new/cpp.mdc:54-74]()

## Memory Management and Error Handling

### Memory Management

The guidelines emphasize modern C++ memory management practices:

- Use smart pointers instead of raw pointers:
  - `std::unique_ptr` for exclusive ownership
  - `std::shared_ptr` for shared ownership
- Follow RAII (Resource Acquisition Is Initialization) principles
- Use standard containers (`std::vector`, `std::map`, etc.) instead of C-style arrays
- Properly manage resources to avoid memory leaks

### Exception Handling Strategy

The error handling approach distinguishes between expected and unexpected failures:

| Error Type | Handling Approach | Implementation |
|------------|-------------------|----------------|
| Unexpected errors | Use exceptions | Throw appropriate exception types |
| Expected failures | Use return values | `std::optional`, `std::expected`, error codes |
| Exception catching | Limited purposes | Only to fix expected issues or add context |
| Global handling | For unhandled exceptions | Implement a global exception handler |

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:76-90](), [rules-new/cpp.mdc:76-90]()

## Project Structure and Organization

```mermaid
graph TD
    subgraph "C++ Project Structure"
        root["Project Root"] --> include["include/"]
        root --> src["src/"]
        root --> test["test/"]
        root --> lib["lib/"]
        root --> doc["doc/"]
        root --> build["CMakeLists.txt/Makefile"]
        
        include --> headers["Header Files (.h/.hpp)"]
        src --> impls["Implementation Files (.cpp/.cc/.cxx)"]
        test --> unit["Unit Tests"]
        test --> integration["Integration Tests"]
        lib --> external["External Libraries"]
        doc --> documentation["Documentation Files"]
        
        subgraph "Namespace Organization"
            ns["Namespaces"] --> core["core::"]
            ns --> utils["utils::"]
            ns --> feature["feature::"]
        end
    end
```

### Directory Organization:
- `include/`: Header files (public interfaces)
- `src/`: Source files (implementations)
- `test/`: Unit and integration tests
- `lib/`: External libraries and dependencies
- `doc/`: Project documentation

### Build System:
- Use CMake or similar build system for cross-platform compatibility
- Separate interface (headers) from implementation (source files)

### Namespace Guidelines:
- Organize code into logical namespaces
- Create a `core` namespace for fundamental components
- Create a `utils` namespace for utility functions
- Use namespaces to prevent name collisions and improve code organization

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:103-117](), [rules-new/cpp.mdc:103-117]()

## Standard Library Usage and Concurrency

### Standard Library

The guidelines encourage extensive use of the C++ Standard Library:

| Category | Recommended Components | Instead of |
|----------|------------------------|------------|
| Strings | `std::string`, `std::string_view` | C-style strings, char arrays |
| Collections | `std::vector`, `std::map`, `std::unordered_map` | Custom collections, C arrays |
| Type Safety | `std::optional`, `std::variant`, `std::any` | Nullable pointers, union types |
| File Operations | `std::filesystem` | Platform-specific APIs |
| Time Operations | `std::chrono` | Custom time utilities |

### Concurrency Guidelines

```mermaid
graph TD
    subgraph "C++ Concurrency Guidelines"
        conc["Concurrency Components"] --> threads["Thread Management"]
        conc --> sync["Synchronization"]
        conc --> atomic["Atomic Operations"]
        conc --> parallel["Parallelism Models"]
        conc --> dataStruct["Thread-Safe Data Structures"]
        
        threads --> std_thread["std::thread"]
        sync --> mutex["std::mutex"]
        sync --> lock["std::lock_guard, std::unique_lock"]
        atomic --> std_atomic["std::atomic<T>"]
        parallel --> tasks["Task-based Parallelism"]
        parallel --> threadpool["Thread Pools"]
    end
```

Key concurrency recommendations:
- Use `std::thread` for thread management
- Use `std::mutex`, `std::lock_guard`, and `std::unique_lock` for synchronization
- Prefer task-based parallelism over direct thread manipulation
- Use `std::atomic` for atomic operations
- Avoid data races through proper synchronization
- Use thread-safe data structures when sharing data between threads

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:118-133](), [rules-new/cpp.mdc:118-133]()

## Testing Guidelines

The guidelines establish a structured approach to testing C++ code:

### Unit Testing

| Aspect | Guideline | Example |
|--------|-----------|---------|
| Naming | Clear and descriptive test names | `TestUserAuthentication_ValidCredentials_ReturnsTrue` |
| Structure | Arrange-Act-Assert pattern | Setup data, call function, verify results |
| Variable Naming | Use consistent prefixes | `inputData`, `mockService`, `actualResult`, `expectedOutput` |
| Coverage | Test each public function | Create unit tests for all public API methods |
| Dependencies | Use test doubles | Mock or stub external dependencies |

### Integration Testing

- Create integration tests for each module to verify component interactions
- Follow the Given-When-Then convention for test structure:
  - Given: Initial context setup
  - When: Action performed
  - Then: Expected outcomes verified

This comprehensive testing strategy ensures both individual components work correctly and they function properly together.

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:92-101](), [rules-new/cpp.mdc:92-101]()

## C++ Guidelines in Context

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        requirements["Requirements"]
        principles["Design Principles"]
        patterns["Design Patterns"]
    end
    
    subgraph "cursorrules System"
        rules[".cursorrules C++ Guidelines"]
        cursor["Cursor AI Assistant"]
    end
    
    subgraph "Code Entity Space"
        class["C++ Classes (PascalCase)"]
        func["Functions (camelCase)"]
        const["Constants (ALL_CAPS)"]
        files["Files (snake_case)"]
        dir["Directory Structure"]
        namespaces["Namespaces (lowercase)"]
    end
    
    requirements -->|"Translated to"| principles
    principles -->|"Implemented as"| patterns
    patterns -->|"Encoded in"| rules
    rules -->|"Configures"| cursor
    cursor -->|"Generates"| class
    cursor -->|"Generates"| func
    cursor -->|"Generates"| const
    cursor -->|"Generates"| files
    cursor -->|"Organizes"| dir
    cursor -->|"Creates"| namespaces
```

The C++ Guidelines provide a comprehensive framework for writing clean, maintainable, and efficient C++ code with Cursor AI. By following these guidelines, developers can ensure consistent code quality across projects and teams.

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md:1-31](), [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:1-133](), [rules-new/cpp.mdc:1-133]()

---

# Page: TypeScript

# TypeScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/typescript-clasp-cursorrules-prompt-file/.cursorrules](rules/typescript-clasp-cursorrules-prompt-file/.cursorrules)
- [rules/typescript-clasp-cursorrules-prompt-file/README.md](rules/typescript-clasp-cursorrules-prompt-file/README.md)
- [rules/typescript-react-cursorrules-prompt-file/.cursorrules](rules/typescript-react-cursorrules-prompt-file/.cursorrules)
- [rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules](rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules)

</details>



## Purpose and Scope

This document details the TypeScript-specific `.cursorrules` files available in the awesome-cursorrules repository. It covers how these rules enhance Cursor AI code generation for TypeScript across multiple development contexts including Google Apps Script (clasp), React, and Vue 3. For language-specific rules about other languages, see [C++ Guidelines](#7.1) and [Python](#7.3).

## TypeScript in .cursorrules System

### TypeScript Integration Across Contexts

```mermaid
graph TD
    A["TypeScript .cursorrules"] --> B["TS + Google Apps Script (clasp)"]
    A --> C["TS + React"]
    A --> D["TS + Vue 3 Composition API"]
    
    B --> B1["GAS Service Integration"]
    B --> B2["TypeScript Type Safety"]
    B --> B3["Google Workspace Automation"]
    
    C --> C1["React.FC Types"]
    C --> C2["Hooks with TypeScript"]
    C --> C3["Prop Interfaces"]
    
    D --> D1["setup() + TypeScript"]
    D --> D2["Composition API Typing"]
    D --> D3["ref/reactive Type Safety"]
```

Sources:
- rules/typescript-clasp-cursorrules-prompt-file/.cursorrules
- rules/typescript-react-cursorrules-prompt-file/.cursorrules
- rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules

## TypeScript with Google Apps Script (clasp)

The TypeScript with Google Apps Script `.cursorrules` provides guidelines for developing TypeScript applications that integrate with Google Workspace services. It emphasizes type safety while leveraging Google Apps Script's capabilities for automation.

### Code Structure and TypeScript Features

```mermaid
flowchart LR
    subgraph "TypeScript Code Organization"
        A["TypeScript Project"] -->|"Implements"| B["SpreadsheetApp Services"]
        A -->|"Implements"| C["DriveApp Services"]
        A -->|"Implements"| D["GmailApp Services"]
        A -->|"Implements"| E["CalendarApp Services"]
        A -->|"Implements"| F["FormApp Services"]
    end
    
    subgraph "TypeScript Features"
        G["Interfaces"] --- G1["GAS Service Types"]
        H["Enums"] --- H1["Script Constants"]
        I["Functions"] --- I1["Global & Helper Functions"]
        J["Custom Types"] --- J1["API Return Types"]
    end
    
    A -->|"Uses"| G
    A -->|"Uses"| H
    A -->|"Uses"| I
    A -->|"Uses"| J
    
    K["Clasp Deployment"] -->|"Deploys"| A
```

Sources:
- rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:18-23
- rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:30-36

### Naming Conventions and Syntax

The `.cursorrules` file specifies precise conventions for TypeScript code in Google Apps Script:

| Element | Convention | Example |
|---------|------------|---------|
| Class names | PascalCase | `SpreadsheetProcessor` |
| Functions/variables | camelCase | `processData()`, `userEmail` |
| Global functions | `function` keyword | `function onOpen() {...}` |
| Callbacks | Arrow functions | `sheets.forEach(sheet => {...})` |
| Variables | Descriptive with auxiliary verbs | `isProcessing`, `hasError` |

Sources:
- rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:14-17

### Performance and Security Best Practices

```mermaid
graph TD
    A["TypeScript GAS Optimization"] --> B["API Call Minimization"]
    A --> C["Batch Operations"]
    A --> D["Caching Strategies"]
    A --> E["Quota Management"]
    
    B -->|"Implements"| B1["SpreadsheetApp.getActive()"]
    B -->|"Avoids"| B2["Multiple getRange() calls"]
    
    C -->|"Uses"| C1["getValues()/setValues()"]
    C -->|"Instead of"| C2["getValue()/setValue() loops"]
    
    D -->|"Utilizes"| D1["CacheService"]
    D -->|"For"| D2["Frequently accessed data"]
    
    E -->|"Monitors"| E1["Execution time"]
    E -->|"Respects"| E2["API quotas/limits"]
```

Sources:
- rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:37-42

### Google Apps Script Use Cases

The TypeScript with Google Apps Script `.cursorrules` supports a wide range of applications:

- Google Sheets automation with custom functions
- Gmail add-ons for email productivity
- Calendar management tools
- Document processing systems
- Form response analyzers
- Drive file management systems
- Classroom assignment trackers
- Slides presentation generators
- Meet attendance trackers

Sources:
- rules/typescript-clasp-cursorrules-prompt-file/README.md:5-24

## TypeScript with React

The TypeScript React `.cursorrules` file provides guidelines for developing React applications with TypeScript, emphasizing functional components, proper type definitions, and React best practices.

### Component Structure and TypeScript Integration

```mermaid
graph TD
    A["React + TypeScript Component"] --> B["Component Declaration"]
    A --> C["Props Definition"]
    A --> D["State Management"]
    A --> E["Event Handlers"]
    
    B -->|"Uses"| B1["React.FC<Props>"]
    B -->|"Or"| B2["function Component(props: Props)"]
    
    C -->|"Implements"| C1["interface Props {...}"]
    C -->|"With"| C2["Required and Optional Props"]
    
    D -->|"Uses"| D1["useState<StateType>()"]
    D -->|"With"| D2["Typed Initial State"]
    
    E -->|"Uses"| E1["Typed Event Handlers"]
    E -->|"Example"| E2["(e: React.ChangeEvent<HTMLInputElement>)"]
```

Sources:
- rules/typescript-react-cursorrules-prompt-file/.cursorrules:9-16

### Project Structure

The `.cursorrules` file recommends a specific folder structure for TypeScript React projects:

```mermaid
graph TD
    A["src/"] --> B["components/"]
    A --> C["hooks/"]
    A --> D["pages/"]
    A --> E["types/"]
    A --> F["utils/"]
    A --> G["App.tsx"]
    A --> H["index.tsx"]
```

Sources:
- rules/typescript-react-cursorrules-prompt-file/.cursorrules:20-29

### Key TypeScript React Best Practices

| Practice | Implementation | Benefit |
|----------|---------------|---------|
| Functional Components | `const Component: React.FC<Props> = (props) => {...}` | Type-safe props |
| Typed Hooks | `useState<User[]>([])` | Type-safe state management |
| Custom Hooks | `function useCustomHook<T>(): [T, (value: T) => void]` | Reusable typed logic |
| Prop Interfaces | `interface ButtonProps { onClick: () => void; label: string; }` | Clear contract definition |
| File Extensions | `.tsx` for components with JSX | Proper TypeScript processing |
| Error Boundaries | Typed error handling components | Robust error management |

Sources:
- rules/typescript-react-cursorrules-prompt-file/.cursorrules:9-16
- rules/typescript-react-cursorrules-prompt-file/.cursorrules:33-41

## TypeScript with Vue 3 Composition API

The Vue 3 Composition API `.cursorrules` file provides guidelines for TypeScript integration with Vue 3's Composition API, focusing on type-safe components and proper typing of Vue's reactivity system.

### Composition API with TypeScript

```mermaid
graph TD
    A["Vue 3 + TypeScript Component"] --> B["setup() Function"]
    A --> C["Reactivity System"]
    A --> D["Computed Properties"]
    A --> E["Lifecycle Hooks"]
    A --> F["Type Definitions"]
    
    B -->|"Returns"| B1["Typed Component API"]
    
    C -->|"Uses"| C1["ref<string>('value')"]
    C -->|"Uses"| C2["reactive<User>({...})"]
    
    D -->|"Uses"| D1["computed<number>(() => {...})"]
    
    E -->|"Implements"| E1["onMounted(() => {...})"]
    E -->|"Implements"| E2["onUnmounted(() => {...})"]
    
    F -->|"Defines"| F1["Props with PropType"]
    F -->|"Defines"| F2["Emits with TypeScript"]
```

Sources:
- rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:5-12

### Project Structure

The `.cursorrules` file recommends a specific folder structure for TypeScript Vue 3 projects:

```mermaid
graph TD
    A["src/"] --> B["components/"]
    A --> C["composables/"]
    A --> D["views/"]
    A --> E["router/"]
    A --> F["store/"]
    A --> G["assets/"]
    A --> H["App.vue"]
    A --> I["main.js"]
```

Sources:
- rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:16-25

### Vue 3 TypeScript Best Practices

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Type Safety | `defineProps<Props>()` | Type-safe component props |
| Composables | `function useFeature<T>(): {...}` | Reusable typed logic |
| Teleport | `<Teleport to="css-selector">` with TS | Type-safe teleportation |
| Suspense | Handling async components with types | Type-safe async operations |
| Error Handling | Typed error handling | Robust error management |
| Build System | Vite with TypeScript | Optimized TypeScript compilation |

Sources:
- rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:31-37

## Common TypeScript Patterns Across Frameworks

### Type Safety and Interface Design

```mermaid
graph TD
    A["TypeScript Best Practices"] --> B["Interface Over Type"]
    A --> C["Strict TypeScript Checks"]
    A --> D["Type Inference"]
    A --> E["Custom Type Guards"]
    
    B -->|"For"| B1["API Contracts"]
    B -->|"For"| B2["Component Props"]
    B -->|"For"| B3["State Objects"]
    
    C -->|"Enables"| C1["noImplicitAny"]
    C -->|"Enables"| C2["strictNullChecks"]
    C -->|"Enables"| C3["strictFunctionTypes"]
    
    D -->|"Reduces"| D1["Redundant Type Annotations"]
    D -->|"While"| D2["Maintaining Type Safety"]
    
    E -->|"Implements"| E1["function isType(obj): obj is Type"]
    E -->|"For"| E2["Runtime Type Checking"]
```

Sources:
- rules/typescript-clasp-cursorrules-prompt-file/.cursorrules:18-23
- rules/typescript-react-cursorrules-prompt-file/.cursorrules:9-16
- rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules:31-32

### Framework Integration Common Patterns

The `.cursorrules` files for TypeScript across different frameworks share common patterns:

| Pattern | Implementation | Benefit |
|---------|---------------|---------|
| Clear Type Definitions | Explicit interfaces and types | Self-documenting code |
| Modular Structure | Separation of concerns | Maintainable codebase |
| Type Safety | Strong typing for all variables | Fewer runtime errors |
| Framework-specific Types | Using framework type definitions | Leveraging ecosystem typing |
| Consistent Naming | Following framework conventions | Code readability |
| Documentation | TypeScript JSDoc comments | Better developer experience |

Sources:
- rules/typescript-clasp-cursorrules-prompt-file/.cursorrules
- rules/typescript-react-cursorrules-prompt-file/.cursorrules
- rules/vue3-composition-api-cursorrules-prompt-file/.cursorrules

## Summary

The TypeScript `.cursorrules` in this repository provide comprehensive guidelines for developing with TypeScript across different contexts:

1. **TypeScript with Google Apps Script (clasp)**: For integrating with Google Workspace services with type safety
2. **TypeScript with React**: For building type-safe React applications with functional components
3. **TypeScript with Vue 3 Composition API**: For developing Vue 3 applications with typed composition functions

These rules guide Cursor AI to generate TypeScript code that follows best practices, maintains type safety, and adheres to framework-specific patterns, resulting in more reliable and maintainable applications.

---

# Page: Python

# Python

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules-new/python.mdc](rules-new/python.mdc)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules](rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md](rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md)

</details>



## Purpose and Scope

This document outlines the Python-specific `.cursorrules` files and guidelines available in the awesome-cursorrules repository. It covers Python development best practices, code organization patterns, and specialized guidelines for different Python application domains, with particular emphasis on ML/LLM workflows and web development with Flask. For Python in the context of FastAPI development, see [Python and FastAPI](#5.1).

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md:1-39](), [rules-new/python.mdc:1-6]()

## Python .cursorrules Options Overview

The repository offers multiple Python-focused `.cursorrules` files:

1. **General Python Development** - Core Python best practices applicable across project types
2. **ML/LLM Workflow Specialization** - Targeted guidelines for machine learning and large language model applications
3. **Web Development with Flask/SQLite** - Patterns for building web applications using Flask

These rule sets can be used independently or combined based on your specific project requirements.

```mermaid
flowchart TD
    A["Python .cursorrules Types"] --> B["General Python\nBest Practices"]
    A --> C["ML/LLM Workflow\nGuidelines"]
    A --> D["Web Development\n(Flask/SQLite)"]
    
    B --> B1["Code Style"]
    B --> B2["Type Hints"]
    B --> B3["Project Structure"]
    B --> B4["Testing"]
    B --> B5["Documentation"]
    
    C --> C1["LLM Framework Integration"]
    C --> C2["ML Data Pipeline"]
    C --> C3["Experiment Tracking"]
    C --> C4["Performance Optimization"]
    C --> C5["Async Programming"]
    
    D --> D1["Flask Architecture"]
    D --> D2["Database Integration"]
    D --> D3["Authentication"]
    D --> D4["API Design"]
    D --> D5["Error Handling"]
```

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md:7-22](). [rules-new/python.mdc:1-5]()

## Python Project Structure

The `.cursorrules` files enforce organized project structures based on Python best practices. The recommended structure varies slightly by application type, but generally follows either the src-layout pattern or a domain-driven design.

### General Python Project Structure

```mermaid
graph TD
    A["Project Root"] --> B["src/"]
    A --> C["tests/"]
    A --> D["config/"]
    A --> E["requirements.txt"]
    A --> F["pyproject.toml"]
    A --> G[".cursorrules"]
    
    B --> H["your_package_name/"]
    H --> I["__init__.py"]
    H --> J["core/"]
    H --> K["models/"]
    H --> L["utils/"]
    
    C --> M["unit/"]
    C --> N["integration/"]
    C --> O["conftest.py"]
    
    D --> P["settings.py"]
```

### ML/LLM Project Structure

```mermaid
graph TD
    A["ML/LLM Project Root"] --> B["src/"]
    A --> C["tests/"]
    A --> D["config/"]
    A --> E["requirements.txt"]
    A --> F["notebooks/"]
    A --> G["data/"]
    A --> H["models/"]
    A --> I[".cursorrules"]
    
    B --> J["your_package_name/"]
    J --> K["__init__.py"]
    J --> L["data/"]
    J --> M["models/"]
    J --> N["training/"]
    J --> O["api/"]
    J --> P["prompts/"]
    
    L --> L1["loaders.py"]
    L --> L2["preprocessing.py"]
    
    M --> M1["architectures.py"]
    M --> M2["evaluation.py"]
    
    N --> N1["trainer.py"]
    N --> N2["hyperparameters.py"]
    
    O --> O1["endpoints.py"]
    O --> O2["schemas.py"]
    
    P --> P1["templates.py"]
    P --> P2["context.py"]
```

### Flask Web Application Structure

```mermaid
graph TD
    A["Flask Project Root"] --> B["src/"]
    A --> C["tests/"]
    A --> D["static/"]
    A --> E["templates/"]
    A --> F["config/"]
    A --> G["migrations/"]
    A --> H[".cursorrules"]
    
    B --> I["app/"]
    I --> J["__init__.py"]
    I --> K["models/"]
    I --> L["views/"]
    I --> M["forms/"]
    I --> N["utils/"]
    I --> O["api/"]
    
    L --> L1["admin.py"]
    L --> L2["auth.py"]
    L --> L3["main.py"]
    
    O --> O1["resources.py"]
    O --> O2["schemas.py"]
```

Sources: [rules-new/python.mdc:8-16](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:41-46]()

## Python Coding Standards

The `.cursorrules` files emphasize adherence to Python best practices and established coding standards. These guidelines ensure code quality, readability, and maintainability across projects.

### Code Style and Formatting

| Area | Standard | Notes |
|------|----------|-------|
| Formatting | Black | 88 character line length |
| Import Sorting | isort | Grouped imports |
| Linting | Ruff | Replaces flake8, black, isort |
| Naming | PEP 8 | snake_case for functions/variables, PascalCase for classes |
| Line Length | 88 characters | Black default |
| Imports | Absolute preferred | Avoid relative imports |

### Type Annotations

```python
# Required pattern for function definitions
def process_data(input_data: list[str], max_items: Optional[int] = None) -> dict[str, Any]:
    """Process string data and return results dictionary."""
    ...
```

Type annotations should be:
- Used for all function parameters and returns
- Imported from the `typing` module
- As specific as possible
- Applied to class attributes and variables where appropriate

### Documentation Standards

The `.cursorrules` files mandate Google-style docstrings for all functions, methods, and classes:

```python
def function(param1: int, param2: str) -> bool:
    """Short description of function.
    
    Longer description explaining the function's purpose,
    behavior, and any algorithms used.
    
    Args:
        param1: Description of first parameter
        param2: Description of second parameter
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When parameters are invalid
    
    Examples:
        >>> function(1, "test")
        True
    """
```

Sources: [rules-new/python.mdc:16-33](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:34-40](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:48-54]()

## Python Code Quality Components

The `.cursorrules` files place significant emphasis on code quality and design principles. These are enforced through a combination of tools, practices, and patterns.

```mermaid
flowchart TD
    A["Python Code Quality"] --> B["Static Analysis"]
    A --> C["Runtime Checks"]
    A --> D["Design Principles"]
    A --> E["Documentation"]
    A --> F["Testing"]
    
    B --> B1["Type Checking\n(mypy)"]
    B --> B2["Linting\n(Ruff)"]
    B --> B3["Complexity Analysis\n(Wily)"]
    
    C --> C1["Exception Handling"]
    C --> C2["Validation"]
    C --> C3["Logging"]
    
    D --> D1["Single Responsibility"]
    D --> D2["Modular Design"]
    D --> D3["Composition over Inheritance"]
    
    E --> E1["Google-style Docstrings"]
    E --> E2["Code Comments"]
    E --> E3["README/Documentation"]
    
    F --> F1["Test Coverage\n(pytest-cov)"]
    F --> F2["Unit Tests\n(pytest)"]
    F --> F3["Integration Tests"]
```

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:47-54](), [rules-new/python.mdc:65-73]()

## Framework-Specific Guidelines

### FastAPI Guidelines

The ML/LLM workflow `.cursorrules` file includes detailed guidelines for developing with FastAPI:

```mermaid
graph TD
    A["FastAPI Application"] --> B["Pydantic Models"]
    A --> C["Dependency Injection"]
    A --> D["API Routers"]
    A --> E["Background Tasks"]
    
    B --> B1["Request Models"]
    B --> B2["Response Models"]
    
    C --> C1["Database Sessions"]
    C --> C2["Authentication"]
    C --> C3["Caching"]
    
    D --> D1["Route Organization"]
    D --> D2["Versioning"]
    
    E --> E1["Async Processing"]
    E --> E2["Celery Integration"]
```

Key FastAPI practices include:
- Using Pydantic models for request/response validation
- Implementing dependency injection for database sessions and authentication
- Organizing routes with `APIRouter`
- Implementing proper error handling with status codes
- Configuring CORS correctly
- Auto-generating API documentation

### Flask Guidelines

For Flask applications, the `.cursorrules` emphasize:

```mermaid
graph TD
    A["Flask Application"] --> B["Factory Pattern"]
    A --> C["Blueprints"]
    A --> D["SQLAlchemy ORM"]
    A --> E["Authentication"]
    A --> F["Error Handlers"]
    
    B --> B1["app_factory()"]
    
    C --> C1["Routes Organization"]
    C --> C2["Resource Separation"]
    
    D --> D1["Models"]
    D --> D2["Migrations\n(Alembic)"]
    
    E --> E1["Flask-Login"]
    E --> E2["OAuth Integration"]
    
    F --> F1["Custom Error Pages"]
    F --> F2["API Error Responses"]
```

Key Flask practices include:
- Using the application factory pattern
- Organizing routes using Blueprints
- Implementing proper error handlers
- Using Flask-SQLAlchemy for database access
- Implementing migrations with Alembic
- Using Flask-Login for authentication

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:73-83](), [rules-new/python.mdc:34-48]()

## ML/AI-Specific Guidelines

The ML/LLM workflow `.cursorrules` contains specialized guidelines for machine learning and LLM application development:

```mermaid
flowchart TD
    A["ML/LLM Application"] --> B["Data Pipeline"]
    A --> C["Model Management"]
    A --> D["Experiment Tracking"]
    A --> E["LLM Components"]
    A --> F["Deployment"]
    
    B --> B1["preprocessing.py"]
    B --> B2["loaders.py"]
    B --> B3["data_validation.py"]
    
    C --> C1["model_registry.py"]
    C --> C2["checkpoints.py"]
    C --> C3["evaluation.py"]
    
    D --> D1["MLflow"]
    D --> D2["TensorBoard"]
    D --> D3["experiment_config.py"]
    
    E --> E1["prompts/"]
    E --> E2["context_management.py"]
    E --> E3["langchain_utils.py"]
    
    F --> F1["FastAPI"]
    F --> F2["Gradio/Streamlit"]
    F --> F3["Docker Deployment"]
```

Key ML/LLM practices include:
- Using configuration systems like Hydra for experiment parameters
- Implementing proper data pipelines for reproducibility
- Maintaining model versioning with Git LFS or cloud storage
- Comprehensive experiment logging
- Dedicated modules for LLM prompt templates
- Efficient context management for conversations

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:55-63](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md:15-22]()

## Performance Optimization

Python `.cursorrules` emphasize performance optimization techniques critical for both web applications and ML/LLM workflows:

```mermaid
flowchart TD
    A["Performance Optimization"] --> B["Async Programming"]
    A --> C["Caching"]
    A --> D["Resource Management"]
    A --> E["Database Optimization"]
    A --> F["Concurrency"]
    
    B --> B1["async/await"]
    B --> B2["asyncio"]
    
    C --> C1["functools.lru_cache"]
    C --> C2["@cache decorator"]
    C --> C3["External Caching"]
    
    D --> D1["Memory Profiling"]
    D --> D2["Resource Monitoring"]
    
    E --> E1["Query Optimization"]
    E --> E2["Connection Pooling"]
    E --> E3["Indexing"]
    
    F --> F1["concurrent.futures"]
    F --> F2["Parallelization"]
```

Key performance optimization practices include:
- Using asynchronous programming for I/O-bound operations
- Implementing caching strategies for expensive operations
- Monitoring and optimizing resource usage
- Implementing database query optimization
- Using concurrency for parallel task execution

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:64-72](), [rules-new/python.mdc:82-88]()

## Error Handling and Logging

Proper error handling and logging are essential for Python application reliability and debugging:

```mermaid
flowchart TD
    A["Error Handling & Logging"] --> B["Exception Hierarchy"]
    A --> C["Error Recovery"]
    A --> D["Logging Framework"]
    A --> E["Error Responses"]
    
    B --> B1["Custom Exceptions"]
    B --> B2["Exception Types"]
    
    C --> C1["try-except-else-finally"]
    C --> C2["Context Managers"]
    
    D --> D1["logging Module"]
    D --> D2["Log Levels"]
    D --> D3["Structured Logging"]
    
    E --> E1["API Error Responses"]
    E --> E2["User Friendly Messages"]
```

Key error handling practices include:
- Creating custom exception classes for application-specific errors
- Using specific exception types rather than catching generic exceptions
- Implementing comprehensive logging with appropriate log levels
- Structured error responses for APIs
- Proper error recovery mechanisms

Sources: [rules-new/python.mdc:90-96](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:52-54]()

## Python Dependencies and Environment Management

Both `.cursorrules` files emphasize proper dependency and environment management:

```mermaid
graph TD
    A["Python Environment"] --> B["Virtual Environment"]
    A --> C["Dependency Management"]
    A --> D["Package Installation"]
    A --> E["Deployment Packaging"]
    
    B --> B1["venv"]
    B --> B2["conda"]
    
    C --> C1["requirements.txt"]
    C --> C2["pyproject.toml"]
    C --> C3["Poetry/Rye"]
    
    D --> D1["pip"]
    D --> D2["pip-tools"]
    
    E --> E1["Dockerization"]
    E --> E2["Wheel Packages"]
```

Key dependency management practices include:
- Using virtual environments for isolation
- Pinning dependency versions for reproducibility
- Separating development and production dependencies
- Regular dependency updates and security checks
- Proper containerization for deployment

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md:7-16](), [rules-new/python.mdc:114-120]()

## Integration with Cursor AI

To integrate these Python `.cursorrules` with Cursor AI:

1. Identify the appropriate `.cursorrules` file based on your project type:
   - General Python development
   - ML/LLM workflow specialization
   - Web development with Flask

2. Place the chosen `.cursorrules` file in your project root directory

3. Cursor AI will automatically detect and follow the guidelines when assisting with code generation, providing:
   - Proper code structure and organization
   - PEP 8 compliant formatting
   - Type annotations
   - Google-style docstrings
   - Framework-specific best practices
   - Specialized patterns for your application domain

This integration ensures that AI-generated code follows consistent standards and best practices throughout your Python project lifecycle.

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md:33-35]()

---

# Page: Best Practices and Workflows

# Best Practices and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/git-conventional-commit-messages/.cursorrules](rules/git-conventional-commit-messages/.cursorrules)
- [rules/git-conventional-commit-messages/README.md](rules/git-conventional-commit-messages/README.md)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)

</details>



This page provides an overview of general best practices and workflows for using .cursorrules files effectively across different development contexts. It focuses on standardized patterns that improve consistency, quality, and collaboration when using Cursor AI, regardless of the specific technology stack being used.

For technology-specific guidelines, refer to the respective pages for [Web Development Rules](#3), [Mobile Development Rules](#4), or [Language-Specific Rules](#7). For database-specific practices, see [Database](#8.3).

## Table of Contents

## 1. Standardized Commit Conventions

One of the most widely applicable best practices in the awesome-cursorrules repository is using standardized commit messages. This approach ensures consistent version control history and enables automated release note generation.

The conventional commit message format follows this structure:

```mermaid
graph TD
    A["Commit Message"] --> B["Type"]
    A --> C["Scope (optional)"]
    A --> D["Description"]
    A --> E["Body (optional)"]
    A --> F["Footer (optional)"]
    
    B --> G["feat - New feature (MINOR)"]
    B --> H["fix - Bug fix (PATCH)"]
    B --> I["docs - Documentation only"]
    B --> J["style - No code change"]
    B --> K["refactor - No behavior change"]
    B --> L["perf - Performance improvement"]
    B --> M["test - Add/update tests"]
    B --> N["chore - Build/aux tools"]
    
    C --> O["(auth) - Authentication related"]
    C --> P["(api) - API related"]
    C --> Q["(ui) - User interface related"]
    
    E --> R["Detailed explanation if needed"]
    
    F --> S["BREAKING CHANGE: description"]
    F --> T["Refs: #123, #456"]
```

### 1.1 Implementation and Usage

To use conventional commit messages with Cursor AI:

1. Place the git-conventional-commit-messages .cursorrules file in your project root
2. When committing code, use Cursor AI to generate properly formatted messages
3. The format ensures consistent history and enables automated versioning

Example commit message structure:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

Common types include:
- `feat`: A new feature (correlates with MINOR in Semantic Versioning)
- `fix`: A bug fix (correlates with PATCH in Semantic Versioning)
- `docs`: Documentation changes
- `style`: Changes that don't affect code functionality (formatting, etc.)
- `refactor`: Code changes that neither fix bugs nor add features
- `test`: Adding or correcting tests
- `chore`: Changes to build process or auxiliary tools

Breaking changes are indicated by either:
- Adding `BREAKING CHANGE:` in the footer
- Appending `!` after the type/scope (e.g., `feat!:` or `feat(auth)!:`)

Sources: [rules/git-conventional-commit-messages/.cursorrules:1-45]()

## 2. Development Workflow Integration

Integrating .cursorrules files into your development workflow creates a consistent pattern for AI-assisted development. The following diagram illustrates how .cursorrules integrate into the typical development lifecycle:

```mermaid
flowchart TD
    subgraph "Project Setup"
        A["Initialize Project"] --> B["Add .cursorrules File"]
        B --> C["Configure Technology Stack"]
    end
    
    subgraph "Development Cycle"
        D["Code with AI Assistance"] --> E["Commit with Conventional Format"]
        E --> F["Review Code Quality"]
        F --> G["Test Implementation"]
        G --> H["Merge/Deploy"]
        H --> D
    end
    
    C --> D
    
    subgraph "Cursor AI Integration"
        I["Reads .cursorrules"] --> J["Applies Project Standards"]
        J --> K["Generates Compliant Code"]
        K --> L["Suggests Conventional Commits"]
    end
    
    B --> I
    J --> D
    K --> D
    L --> E
```

### 2.1 Installation and Setup

Two primary methods exist for incorporating .cursorrules into your workflow:

**Method One:**
1. Install Cursor AI
2. Find appropriate .cursorrules file for your project
3. Place the file in your project's root directory
4. Customize rules as needed for your specific requirements

**Method Two:**
1. Install Cursor AI
2. Install the vscode-cursor-rules extension
3. Use the command palette (`Cmd+Shift+P` or `Ctrl+Shift+P`)
4. Type `Cursor Rules: Add .cursorrules`
5. Select and download the appropriate file
6. Customize as needed

Sources: [README.md:234-249]()

### 2.2 Continuous Improvement

The .cursorrules system is designed to evolve with your project. Best practices include:

1. **Iterative Refinement**: Update rules as your project patterns emerge
2. **Team Alignment**: Use shared .cursorrules in team settings to ensure consistency
3. **Context Awareness**: Include project-specific context in your rules file
4. **Standard Adherence**: Reference established coding standards relevant to your tech stack

This continuous improvement pattern ensures that AI assistance becomes more valuable over time.

Sources: [README.md:15-29]()

## 3. Cross-Domain Best Practices

Several best practices apply across different technology domains and frameworks. These represent core patterns that can be applied regardless of the specific technology stack.

```mermaid
graph TD
    A[".cursorrules System"] --> B["Technology Stack Definition"]
    A --> C["Coding Standards"]
    A --> D["Project Structure"]
    A --> E["Best Practices"]
    
    B --> F["Framework Versions"]
    B --> G["Language Configurations"]
    B --> H["Tool Specifications"]
    
    C --> I["Style Guidelines"]
    C --> J["Naming Conventions"]
    C --> K["Comment Standards"]
    
    D --> L["Directory Organization"]
    D --> M["File Naming Patterns"]
    D --> N["Component Structure"]
    
    E --> O["Performance Optimizations"]
    E --> P["Security Practices"]
    E --> Q["Code Review Checklist"]
```

### 3.1 Documentation and Comments

Consistent documentation is essential across all technologies:

1. **Clear Function Documentation**: Include purpose, parameters, and return values
2. **Inline Comments**: For complex logic or non-obvious decisions
3. **Component Documentation**: Define component purpose and usage
4. **Type Definitions**: Include comprehensive type information

Example from the Convex rules file demonstrates comprehensive documentation:

```typescript
/**
 * Create a user with a given name.
 */
export const createUser = mutation({
  args: {
    name: v.string(),
  },
  returns: v.id("users"),
  handler: async (ctx, args) => {
    return await ctx.db.insert("users", { name: args.name });
  },
});
```

Sources: [rules/convex-cursorrules-prompt-file/.cursorrules:484-494]()

### 3.2 Error Handling Patterns

Consistent error handling improves maintainability:

1. **Descriptive Error Messages**: Include context and causes
2. **Appropriate Error Types**: Use specific error types for different scenarios
3. **Graceful Degradation**: Handle errors without disrupting the user experience
4. **Logging**: Include sufficient information for debugging

Example from the Convex rules file:

```typescript
if (!channel) {
  throw new Error("Channel not found");
}
```

Sources: [rules/convex-cursorrules-prompt-file/.cursorrules:546-548]()

### 3.3 Environment Handling

Properly configuring for different environments:

| Environment | Best Practice |
|-------------|---------------|
| Development | Use environment-specific logs and debug tools |
| Testing     | Isolated test data and mocked services |
| Staging     | Mirror production with separate resources |
| Production  | Secure configuration with minimal logging |

The Netlify rules provide an excellent example of environment configuration:

```toml
[context.production]
  publish = "output/"
  command = "make publish"
  environment = { NODE_VERSION = "14.15.3" }

[context.deploy-preview.environment]
  NOT_PRIVATE_ITEM = "not so secret"

[context.branch-deploy.environment]
  NODE_ENV = "development"
```

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:776-798]()

## 4. Performance and Security Considerations

Regardless of the specific technology, certain performance and security considerations should be applied consistently:

### 4.1 Performance Best Practices

1. **Minimize Dependencies**: Only include necessary libraries
2. **Optimize Resource Usage**: Be mindful of memory and CPU consumption
3. **Lazy Loading**: Load components and data only when needed
4. **Caching Strategies**: Implement appropriate caching based on data volatility

The Netlify Blobs API demonstrates effective caching configuration:

```javascript
// Example of configuring strong consistency when needed
const store = getStore({ name: "animals", consistency: "strong" });
await store.set("dog", "🐶");
const dog = await store.get("dog");
```

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:626-631]()

### 4.2 Security Patterns

Cross-cutting security concerns include:

1. **Environment Variables**: Store sensitive information in environment variables
2. **Input Validation**: Validate all user inputs
3. **Authentication**: Implement proper authentication mechanisms
4. **Authorization**: Check permissions before allowing actions
5. **Secure APIs**: Use HTTPS and proper authentication for APIs

The Netlify environment variable rules provide good security practices:

```sh
# Setting a sensitive environment variable securely
netlify env:set API_KEY "secret-value" --secret
```

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:770-771]()

## 5. Cross-Framework Testing Strategies

Regardless of the framework or language used, consistent testing approaches ensure quality:

| Test Type | Purpose | Implementation |
|-----------|---------|----------------|
| Unit Tests | Test individual functions/components | Framework-specific unit test tools |
| Integration Tests | Test component interactions | End-to-end testing frameworks |
| Performance Tests | Ensure acceptable performance | Benchmarking tools |
| Security Tests | Identify vulnerabilities | Security scanning tools |
| Accessibility Tests | Ensure inclusive design | A11y testing frameworks |

```mermaid
graph TD
    A["Testing Strategy"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["End-to-End Tests"]
    A --> E["Performance Tests"]
    
    B --> F["Function/Component Level"]
    C --> G["Module Interaction"]
    D --> H["Full User Flow"]
    E --> I["Load/Stress Testing"]
    
    subgraph "Test Implementation"
        J["Write Test"] --> K["Run Test"]
        K --> L["Fix Issues"]
        L --> M["Refactor"]
        M --> J
    end
    
    F --> J
    G --> J
    H --> J
    I --> J
```

## 6. Workflow Automation

Automating common workflows improves efficiency and consistency:

### 6.1 CI/CD Integration

Incorporating .cursorrules into CI/CD workflows:

1. **Linting**: Use .cursorrules standards in linting configurations
2. **Pre-commit Hooks**: Validate commit messages match conventions
3. **Automated Testing**: Ensure code generated with AI guidance passes tests
4. **Deployment Checks**: Verify code meets quality standards before deployment

```mermaid
sequenceDiagram
    participant Developer
    participant Git
    participant CI
    participant CD
    
    Developer->>Git: Commit with conventional format
    Git->>CI: Trigger build
    CI->>CI: Lint code (based on .cursorrules)
    CI->>CI: Run tests
    CI->>CI: Quality checks
    CI->>CD: Pass build artifacts
    CD->>CD: Stage deployment
    CD->>CD: Run security scans
    CD->>CD: Deploy to environment
    CD->>Developer: Deployment notification
```

### 6.2 Code Review Process

.cursorrules can enhance the code review process:

1. **Standard Adherence**: Verify code follows project standards
2. **Consistent Patterns**: Ensure consistent implementation across the team
3. **Automated Checks**: Use .cursorrules to automate parts of the review
4. **Knowledge Sharing**: Use .cursorrules as a reference for best practices

## 7. Conclusion

Implementing consistent best practices and workflows across your projects through .cursorrules files provides several key benefits:

1. **Consistency**: Ensures uniform code quality and style
2. **Efficiency**: Reduces time spent on repetitive tasks
3. **Knowledge Preservation**: Encodes team knowledge in reusable format
4. **Onboarding**: Simplifies the process of onboarding new team members
5. **Quality**: Maintains high standards across the codebase

By integrating these practices into your development process, you can maximize the benefits of AI-assisted development while maintaining high-quality standards.

Sources: [README.md:15-29]()

---

# Page: Git Commit Messages

# Git Commit Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules-new/gitflow.mdc](rules-new/gitflow.mdc)
- [rules/git-conventional-commit-messages/.cursorrules](rules/git-conventional-commit-messages/.cursorrules)
- [rules/git-conventional-commit-messages/README.md](rules/git-conventional-commit-messages/README.md)

</details>



## Purpose and Scope

This document details the conventional commit message standards implemented in the awesome-cursorrules repository, specifically focused on the `.cursorrules` file for generating standardized Git commit messages. The rules follow the Conventional Commit Messages specification (v1.0.0) and aim to provide AI-assisted commit message generation when using Cursor AI.

For information about general Git workflow practices, see [Best Practices and Workflows](#8), and for database-related commits, see [Database](#8.3).

Sources: [rules/git-conventional-commit-messages/README.md:1-15]()

## Conventional Commit Message Structure

The commit message structure in this system follows a specific format designed to communicate intent clearly and enable automated semantic versioning.

```mermaid
graph TD
    A["Commit Message"] --> B["Header"]
    A --> C["Body (optional)"]
    A --> D["Footer (optional)"]
    
    B --> E["Type"]
    B --> F["Scope (optional)"]
    B --> G["Breaking Change Indicator ! (optional)"]
    B --> H["Description"]
    
    E --> E1["feat - New feature"]
    E --> E2["fix - Bug fix"]
    E --> E3["docs - Documentation"]
    E --> E4["style - Formatting"]
    E --> E5["refactor - Code refactoring"]
    E --> E6["test - Adding tests"]
    E --> E7["chore - Maintenance tasks"]
    E --> E8["build, ci, perf, etc."]
    
    D --> I["Breaking Change"]
    D --> J["References"]
    D --> K["Other footers"]
```

The basic structure of a conventional commit message is:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

Key components:
- **Type**: Indicates the kind of change (feat, fix, docs, etc.)
- **Scope**: Specifies the section of the codebase affected
- **Description**: A concise explanation of the change
- **Body**: Detailed explanation of changes and context
- **Footer**: References to issues, breaking changes notes, etc.

Sources: [rules/git-conventional-commit-messages/.cursorrules:3-12](), [rules/git-conventional-commit-messages/.cursorrules:15-22]()

## Commit Types and Semantic Versioning

Commit types have a direct relationship with semantic versioning, which helps automate version management in projects.

```mermaid
graph LR
    subgraph "Commit Types"
        A["fix"] -->|"triggers"| D["PATCH version increment"]
        B["feat"] -->|"triggers"| E["MINOR version increment"]
        C["Any with BREAKING CHANGE"] -->|"triggers"| F["MAJOR version increment"]
    end
    
    subgraph "Version Components"
        G["1.0.0 - MAJOR"] 
        H["0.1.0 - MINOR"]
        I["0.0.1 - PATCH"]
    end
    
    D -.-> I
    E -.-> H
    F -.-> G
```

### Standard Commit Types

| Type | Purpose | Versioning Impact |
|------|---------|-------------------|
| `fix` | Patches a bug | PATCH |
| `feat` | Adds new feature | MINOR |
| `docs` | Documentation changes | None (unless breaking) |
| `style` | Formatting changes | None (unless breaking) |
| `refactor` | Code refactoring | None (unless breaking) |
| `test` | Adding/modifying tests | None (unless breaking) |
| `chore` | Maintenance tasks | None (unless breaking) |
| `build` | Build system changes | None (unless breaking) |
| `ci` | CI configuration changes | None (unless breaking) |
| `perf` | Performance improvements | None (unless breaking) |

A commit with `BREAKING CHANGE` in its footer or with a `!` after the type/scope will trigger a MAJOR version increment, regardless of the type.

Sources: [rules/git-conventional-commit-messages/.cursorrules:17-22](), [rules-new/gitflow.mdc:55-63]()

## Specification Rules

The conventional commits specification includes several rules that MUST, SHOULD, or MAY be followed:

1. Commits MUST be prefixed with a type followed by a colon and space
2. Types `feat` and `fix` have special semantic meaning
3. Scope MAY be provided in parentheses after the type
4. Description MUST immediately follow the colon and space
5. Breaking changes MUST be indicated with `!` before the colon or `BREAKING CHANGE` footer
6. Footers follow a token-value format similar to git trailer convention

```mermaid
flowchart TD
    A["Commit Message Creation"] --> B{"Select Commit Type"}
    B -->|"New feature"| C["Use feat prefix"]
    B -->|"Bug fix"| D["Use fix prefix"]
    B -->|"Documentation"| E["Use docs prefix"]
    B -->|"Other changes"| F["Use appropriate type"]
    
    C --> G{"Breaking Change?"}
    D --> G
    E --> G
    F --> G
    
    G -->|"Yes"| H["Add ! before colon or BREAKING CHANGE footer"]
    G -->|"No"| I["Continue without breaking change marker"]
    
    H --> J["Write description"]
    I --> J
    
    J --> K{"Add more details?"}
    K -->|"Yes"| L["Add blank line and write commit body"]
    K -->|"No"| M["Finalize commit message"]
    
    L --> N{"Add references or notes?"}
    M --> O["Commit Changes"]
    
    N -->|"Yes"| P["Add footer tokens after blank line"]
    N -->|"No"| O
    P --> O
```

Sources: [rules/git-conventional-commit-messages/.cursorrules:28-45]()

## Using the .cursorrules File

The repository provides a `.cursorrules` file specifically for Git commit messages that can be used with Cursor AI to generate proper conventional commit messages.

### Installation and Usage

1. Copy the `.cursorrules` file to your project root
2. Open Cursor AI and select the `.cursorrules` file
3. Start typing your commit message
4. Cursor AI will generate a conventional commit message based on the rules
5. Copy the generated message and use it with your git commit command

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CR as ".cursorrules file"
    participant CAI as "Cursor AI"
    participant Git as "Git Repository"
    
    Dev->>CR: Copy to project root
    Dev->>CAI: Open Cursor AI with .cursorrules
    Dev->>CAI: Start typing commit intent
    CAI->>CR: Read conventional commit rules
    CAI->>Dev: Generate conventional message
    Dev->>Git: Use message for commit
    Git->>Dev: Confirm commit with standardized message
```

Sources: [rules/git-conventional-commit-messages/README.md:5-11]()

## Examples of Conventional Commit Messages

Below are examples of properly formatted conventional commit messages:

| Scenario | Example Commit Message |
|----------|------------------------|
| New feature | `feat(auth): add login with Google OAuth` |
| Bug fix | `fix(api): correct user data endpoint response format` |
| Breaking change (with !) | `feat(db)!: migrate from MongoDB to PostgreSQL` |
| Breaking change (footer) | `feat(api): change authentication API`<br><br>`BREAKING CHANGE: Token format has changed and requires client updates` |
| Documentation | `docs: update installation instructions in README` |
| Code refactoring | `refactor(core): simplify payment processing logic` |
| Performance improvement | `perf(queries): optimize database index for faster searches` |
| With scope | `fix(checkout): prevent double submission of payment form` |
| With body | `feat(user): add profile picture upload`<br><br>`This change adds the ability for users to upload and manage their profile pictures. It includes image validation, resizing, and storage integration.` |
| With footer reference | `fix(auth): resolve token expiration issue`<br><br>`Resolves: #123` |

These examples demonstrate the flexibility and expressiveness of conventional commit messages while maintaining a consistent format.

Sources: [rules/git-conventional-commit-messages/.cursorrules:6-12](), [rules/git-conventional-commit-messages/.cursorrules:15-45]()

## Integration with Git Workflow

The conventional commit messages integrate well with standard Git workflows, including Gitflow. When used with branching strategies, these commit messages provide clear documentation of changes throughout the development lifecycle.

```mermaid
flowchart TD
    A["Git Repository"] --> B["main branch"]
    A --> C["develop branch"]
    C --> D["feature branches"]
    B --> E["hotfix branches"]
    C --> F["release branches"]
    
    subgraph "Commit Types by Branch"
        D -->|"Usually contains"| G["feat:, refactor:, docs:, style:, test:"]
        E -->|"Usually contains"| H["fix:"]
        F -->|"Usually contains"| I["chore:, docs:, fix:"]
    end
    
    F -->|"merge"| B
    E -->|"merge"| B
    D -->|"merge"| C
    F -->|"merge back"| C
    E -->|"merge back"| C
```

### Relationship to Semantic Versioning and Releases

Conventional commits are particularly valuable in projects that follow semantic versioning because they enable automated version determination:

1. `fix:` commits suggest a PATCH release is needed
2. `feat:` commits suggest a MINOR release is needed
3. Any commit with `BREAKING CHANGE` suggests a MAJOR release is needed

This allows release tooling to automatically determine the next appropriate version number based on the commit history since the last release.

Sources: [rules-new/gitflow.mdc:53-63](), [rules/git-conventional-commit-messages/.cursorrules:17-19]()

## Advanced Usage

### Breaking Changes

Breaking changes can be indicated in two ways:
1. Adding a `!` before the colon in the type/scope section: `feat(api)!: completely restructure API endpoints`
2. Including a `BREAKING CHANGE:` footer: 
   ```
   feat(api): change authentication method
   
   BREAKING CHANGE: This requires updating all client implementations to use the new auth tokens
   ```

### Multiple Footers

Multiple footers can be included to provide additional context:

```
fix(auth): resolve token validation issues

The token validation logic now handles expired tokens correctly and provides better error messages.

Fixes: #123, #124
Reviewed-by: @teammember
Co-authored-by: @collaborator
```

Sources: [rules/git-conventional-commit-messages/.cursorrules:36-42]()

---

# Page: Code Quality

# Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules-new/codequality.mdc](rules-new/codequality.mdc)

</details>



## Purpose and Scope

This document outlines the code quality guidelines implemented through the `.cursorrules` system in the awesome-cursorrules repository. These guidelines ensure consistent, high-quality code generation and modification when using Cursor AI across projects. For information about Git commit message standards, see [Git Commit Messages](#8.1). For database-related quality practices, see [Database](#8.3).

## Code Quality Rules Overview

The code quality rules defined in `codequality.mdc` establish guardrails for maintaining high standards in AI-assisted development.

```mermaid
graph TD
    subgraph "CodeQualityRules"
        A["VerificationRules"] --> A1["VerifyInformation"]
        
        B["ModificationRules"] --> B1["FileByFileChanges"]
        B --> B2["NoWhitespaceChanges"]
        B --> B3["PreserveExistingCode"]
        B --> B4["SingleChunkEdits"]
        B --> B5["NoUnnecessaryUpdates"]
        
        C["CommunicationRules"] --> C1["NoApologies"]
        C --> C2["NoUnderstandingFeedback"]
        C --> C3["NoSummaries"]
        C --> C4["NoUnnecessaryConfirmations"]
        C --> C5["NoImplementationChecks"]
        
        D["DocumentationRules"] --> D1["ProvideRealFileLinks"]
        D --> D2["NoCurrentImplementation"]
    end
```

Sources: [rules-new/codequality.mdc:5-47]()

## Verification Guidelines

The primary verification rule requires that all information presented by Cursor AI must be verified against the codebase before being presented to users.

```mermaid
sequenceDiagram
    participant Developer
    participant CursorAI
    participant CodeQualityMDC as "codequality.mdc"
    participant Codebase
    
    Developer->>CursorAI: Request code generation
    CursorAI->>CodeQualityMDC: Check "VerifyInformation" rule
    CursorAI->>Codebase: Query context for evidence
    Codebase-->>CursorAI: Return contextual evidence
    CursorAI->>CursorAI: Apply verification rule
    CursorAI->>Developer: Present verified code only
```

Sources: [rules-new/codequality.mdc:7-8]()

## Code Modification Rules

Code modification rules govern how Cursor AI should approach changes to existing codebases, ensuring modifications are deliberate and preserve existing functionality.

| Rule ID | Description | Implementation |
|---------|-------------|----------------|
| `FileByFileChanges` | Changes should be made one file at a time | Allows user review between file changes |
| `NoWhitespaceChanges` | Avoid suggesting purely whitespace modifications | Prevents whitespace-only suggestions |
| `PreserveExistingCode` | Don't remove unrelated functionality | Maintains unrelated code structures |
| `SingleChunkEdits` | Provide all file edits in one chunk | Consolidates multiple edits to a file |
| `NoUnnecessaryUpdates` | Only suggest changes when actually needed | Skips files requiring no modification |

```mermaid
flowchart TD
    CodeChange["CodeChangeRequest"] --> Rules["ModificationRules"]
    Rules --> FileByFile["FileByFileChanges"]
    Rules --> NoWhitespace["NoWhitespaceChanges"]
    Rules --> PreserveCode["PreserveExistingCode"]
    Rules --> SingleChunk["SingleChunkEdits"]
    Rules --> NoUnnecessary["NoUnnecessaryUpdates"]
    
    FileByFile --> ProcessSingleFile["Process one file at a time"]
    NoWhitespace --> FilterWhitespace["Skip whitespace-only changes"]
    PreserveCode --> StructurePreservation["Verify structure preservation"]
    SingleChunk --> ConsolidateEdits["Consolidate edits to single chunk"]
    NoUnnecessary --> NeedCheck{"Change needed?"}
    NeedCheck -->|"Yes"| SuggestChange["Suggest change"]
    NeedCheck -->|"No"| SkipFile["Skip file"]
```

Sources: [rules-new/codequality.mdc:10-11](), [rules-new/codequality.mdc:19-20](), [rules-new/codequality.mdc:31-32](), [rules-new/codequality.mdc:34-35](), [rules-new/codequality.mdc:40-41]()

## Communication Standards

Communication standards govern how Cursor AI interacts with users when providing code suggestions and feedback.

| Rule ID | Description |
|---------|-------------|
| `NoApologies` | Don't include apologies in responses |
| `NoUnderstandingFeedback` | Avoid meta-commentary about understanding in code comments |
| `NoSummaries` | Don't summarize changes made |
| `NoUnnecessaryConfirmations` | Don't ask for confirmation of already provided information |
| `NoImplementationChecks` | Don't ask to verify implementations visible in context |

```mermaid
graph LR
    subgraph "CommunicationRuleFlow"
        Input["UserRequest"] --> RuleProcessor["CommunicationRules"]
        RuleProcessor --> Filter1["NoApologies"]
        RuleProcessor --> Filter2["NoUnderstandingFeedback"]
        RuleProcessor --> Filter3["NoSummaries"]
        RuleProcessor --> Filter4["NoUnnecessaryConfirmations"]
        RuleProcessor --> Filter5["NoImplementationChecks"]
        
        Filter1 --> Output["ProcessedResponse"]
        Filter2 --> Output
        Filter3 --> Output
        Filter4 --> Output
        Filter5 --> Output
    end
```

Sources: [rules-new/codequality.mdc:13-14](), [rules-new/codequality.mdc:16-17](), [rules-new/codequality.mdc:22-23](), [rules-new/codequality.mdc:28-29](), [rules-new/codequality.mdc:37-38]()

## Documentation Rules

Documentation rules ensure that references to code are precise and actionable.

1. `ProvideRealFileLinks`: Always link to actual files rather than placeholders or generic references
2. `NoCurrentImplementation`: Don't show or discuss current implementation unless specifically requested

```mermaid
flowchart TD
    DocRequest["DocumentationRequest"] --> DocRules["DocumentationRules"]
    DocRules --> FileRef{"File reference needed?"}
    FileRef -->|"Yes"| RealLinks["ProvideRealFileLinks"]
    FileRef -->|"No"| NoAction1["No action needed"]
    
    DocRules --> ImplDiscussion{"Implementation discussion requested?"}
    ImplDiscussion -->|"Yes"| ShowImpl["Show implementation details"]
    ImplDiscussion -->|"No"| HideImpl["Apply NoCurrentImplementation"]
    
    RealLinks --> ActualPath["Use actual file paths"]
    HideImpl --> FocusNew["Focus on new implementation only"]
```

Sources: [rules-new/codequality.mdc:43-44](), [rules-new/codequality.mdc:46-47]()

## Integration with Cursor Rules System

The code quality guidelines integrate with the broader `.cursorrules` system within the awesome-cursorrules repository.

```mermaid
graph TD
    subgraph "CursorRulesSystem"
        CursorRules[".cursorrules file"] --> LanguageRules["Language-specific Rules"]
        CursorRules --> FrameworkRules["Framework-specific Rules"]
        CursorRules --> WorkflowRules["Workflow Rules"]
        
        WorkflowRules --> CodeQualityMDC["codequality.mdc"]
        CodeQualityMDC --> VerificationRules["VerificationRules"]
        CodeQualityMDC --> ModificationRules["ModificationRules"]
        CodeQualityMDC --> CommunicationRules["CommunicationRules"]
        CodeQualityMDC --> DocRules["DocumentationRules"]
        
        LanguageRules --> CPPRules["cpp-programming-guidelines"]
        LanguageRules --> TypeScriptRules["typescript-clasp"]
        FrameworkRules --> NextJSRules["nextjs-supabase-shadcn"]
        FrameworkRules --> DrupalRules["drupal-11"]
    end
```

Sources: [rules-new/codequality.mdc:1-47]()

## Implementation Workflow

The following diagram illustrates how the code quality rules are applied in the development workflow:

```mermaid
sequenceDiagram
    participant Developer
    participant CodeQualityMDC as "codequality.mdc"
    participant CursorRulesFile as ".cursorrules file"
    participant CursorAI
    participant Codebase
    
    Developer->>CodeQualityMDC: Access code quality rules
    CodeQualityMDC->>CursorRulesFile: Include in project rules
    Developer->>CursorAI: Request code generation/modification
    CursorAI->>CursorRulesFile: Load quality rules
    CursorAI->>Codebase: Query context
    
    CursorAI->>CursorAI: Apply VerifyInformation rule
    CursorAI->>CursorAI: Apply FileByFileChanges rule
    CursorAI->>CursorAI: Apply NoWhitespaceChanges rule
    CursorAI->>CursorAI: Apply PreserveExistingCode rule
    CursorAI->>CursorAI: Apply SingleChunkEdits rule
    CursorAI->>CursorAI: Apply CommunicationRules
    CursorAI->>CursorAI: Apply DocumentationRules
    
    CursorAI->>Developer: Return quality-compliant code
    Developer->>Codebase: Integrate verified changes
```

Sources: [rules-new/codequality.mdc:1-47]()

## Best Practices for Applying Code Quality Rules

When implementing code quality rules in your projects:

1. Include the `codequality.mdc` rules in your project's `.cursorrules` file
2. Combine with project-specific and language-specific rules for comprehensive coverage
3. Ensure all team members understand the code quality guidelines being enforced
4. Apply the rules consistently across all development phases
5. Review rule effectiveness periodically and update as needed

```mermaid
graph TD
    CQRules["codequality.mdc"] --> ProjectRules[".cursorrules in project"]
    LanguageRules["Language rules"] --> ProjectRules
    FrameworkRules["Framework rules"] --> ProjectRules
    
    ProjectRules --> Development["Development Phase"]
    ProjectRules --> CodeReview["Code Review Phase"]
    ProjectRules --> Maintenance["Maintenance Phase"]
    
    Development --> Feedback["Feedback Loop"]
    CodeReview --> Feedback
    Maintenance --> Feedback
    
    Feedback --> RuleRefinement["Rule Refinement"]
    RuleRefinement --> ProjectRules
```

Sources: [rules-new/codequality.mdc:1-47]()

## Key Benefits of Code Quality Rules

The implementation of code quality rules through the `.cursorrules` system provides several advantages:

1. **Consistency**: Ensures uniform application of quality standards across projects
2. **Reduced Noise**: Eliminates unnecessary changes and communications
3. **Focused Development**: Keeps code modifications targeted and purposeful
4. **Improved Review Process**: Facilitates easier code review with file-by-file changes
5. **Structural Integrity**: Preserves existing code structures and functionality

Sources: [rules-new/codequality.mdc:1-47]()

---

# Page: Database

# Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules-new/database.mdc](rules-new/database.mdc)

</details>



## Purpose and Scope

This document details the best practices and guidelines for database integration in projects using the `.cursorrules` system, with specific focus on Prisma ORM and Supabase. It provides standardized approaches for database design, query optimization, security implementation, and performance enhancement. 

For information about general code quality best practices, see [Code Quality](#8.2). For project structure organization related to databases, see [Project Structure](#8.4).

## Database Integration Overview

The database rules in the `.cursorrules` system ensure consistent database implementation across projects by establishing conventions for schema design, query patterns, security policies, and performance optimization techniques.

```mermaid
graph TD
    subgraph "Database Rules Integration"
        A["CursorRules Database System"] --> B["Prisma ORM"]
        A --> C["Supabase"]
        A --> D["General DB Design"]
        
        B --> B1["Schema Design"]
        B --> B2["Migrations"]
        B --> B3["Query Patterns"]
        
        C --> C1["Auth Policies"]
        C --> C2["RLS Implementation"]
        C --> C3["Realtime Subscriptions"]
        
        D --> D1["Normalization"]
        D --> D2["Indexing Strategy"]
        D --> D3["Performance"]
        D --> D4["Security"]
    end
```

Sources: [rules-new/database.mdc:6-86]()

## Prisma ORM Implementation

Prisma ORM is a key database technology supported by the `.cursorrules` system, providing type-safe database access with a focus on developer experience and query safety.

### Prisma Setup and Configuration

The setup and configuration guidelines ensure proper database connectivity, migration management, and client initialization.

```mermaid
flowchart TD
    subgraph "Prisma Implementation Flow"
        A["Schema Design"] --> B["Migration Generation"]
        B --> C["Database Migration"]
        C --> D["Client Setup"]
        D --> E["Seeding"]
        E --> F["Application Integration"]
    end
    
    subgraph "Key Files"
        G["schema.prisma"]
        H["prisma/migrations/*"]
        I["seed.ts"]
        J["db.ts / client.ts"]
    end
    
    A -.-> G
    B -.-> H
    D -.-> J
    E -.-> I
```

Sources: [rules-new/database.mdc:8-15]()

### Prisma Model Design

The following table outlines critical aspects of Prisma model design according to the `.cursorrules` guidelines:

| Aspect | Guidelines |
|--------|------------|
| Model Naming | Use PascalCase singular nouns for model names |
| Relations | Implement explicit relation fields with proper cardinality |
| Field Types | Use appropriate Prisma data types matching database constraints |
| Indexing | Define strategic indexes on frequently queried fields |
| Constraints | Implement required fields, unique constraints, and defaults where appropriate |
| Enumerations | Use enums for fields with predefined value sets |

Sources: [rules-new/database.mdc:16-23]()

### Prisma Query Patterns

The `.cursorrules` system defines efficient query patterns for Prisma to prevent common performance issues and ensure proper data retrieval:

```mermaid
flowchart LR
    subgraph "Prisma Query Optimization"
        A["Query Needs"] --> B{"Select Required Fields?"}
        B -->|"Yes"| C["Use select()"]
        B -->|"No"| D["Use findUnique/findFirst"]
        
        A --> E{"Need Relations?"}
        E -->|"Yes"| F{"Deep or Shallow?"}
        F -->|"Deep"| G["Use include() with nested select"]
        F -->|"Shallow"| H["Use include() for direct relations"]
        
        A --> I{"Multiple Operations?"}
        I -->|"Yes"| J["Use transactions"]
        
        A --> K{"Large Results?"}
        K -->|"Yes"| L["Implement cursor-based pagination"]
    end
```

Sources: [rules-new/database.mdc:24-31]()

## Supabase Integration

Supabase provides an open-source Firebase alternative with PostgreSQL at its core. The `.cursorrules` system includes specific guidelines for proper Supabase implementation.

### Supabase Setup and Configuration

```mermaid
flowchart TD
    subgraph "Supabase Project Setup"
        A["Project Configuration"] --> B["Authentication Setup"]
        B --> C["Database Schema Creation"]
        C --> D["Storage Bucket Configuration"]
        D --> E["Row-Level Security Policies"]
        E --> F["Client Integration"]
    end
    
    subgraph "Client Integration"
        G["supabaseClient.ts"]
        H["auth.ts"]
        I["database.types.ts"]
    end
    
    F -.-> G
    B -.-> H
    C -.-> I
```

Sources: [rules-new/database.mdc:32-39]()

### Supabase Security Implementation

Security is a critical aspect of Supabase implementation, with the following key considerations:

| Security Aspect | Implementation Guidelines |
|-----------------|---------------------------|
| Row-Level Security | Create granular RLS policies based on user roles and ownership |
| Authentication | Configure proper JWT and third-party authentication providers |
| Permissions | Set appropriate table and function permissions |
| Sensitive Data | Implement column-level encryption for sensitive information |
| Backups | Configure automated backup schedules |
| Encryption | Use proper encryption for data at rest and in transit |

Sources: [rules-new/database.mdc:40-46]()

### Supabase Query Optimization

```mermaid
flowchart TD
    subgraph "Supabase Query Patterns"
        A["Query Requirements"] --> B{"Optimizing Read?"}
        B -->|"Yes"| C["Use PostgREST filters"]
        
        A --> D{"Joining Tables?"}
        D -->|"Yes"| E["Use Foreign Keys & proper joins"]
        
        A --> F{"Realtime Updates?"}
        F -->|"Yes"| G["Implement Subscribe() with channel filters"]
        
        A --> H{"Large datasets?"}
        H -->|"Yes"| I["Use range or keyset pagination"]
    end
```

Sources: [rules-new/database.mdc:48-54]()

## General Database Design Principles

The `.cursorrules` system defines database design principles that apply regardless of the specific technology being used.

### Database Normalization and Structure

```mermaid
flowchart LR
    subgraph "Database Normalization Process"
        A["Raw Data Requirements"] --> B["1NF: Atomic Values"]
        B --> C["2NF: Remove Partial Dependencies"]
        C --> D["3NF: Remove Transitive Dependencies"]
        
        E["Schema Design"] --> F["Define Relations"]
        F --> G["Apply Constraints"]
        G --> H["Implement Indexes"]
        H --> I["Optimize Data Types"]
    end
```

Sources: [rules-new/database.mdc:56-62]()

### Performance Optimization Strategies

The following table outlines key performance optimization techniques defined in the `.cursorrules`:

| Strategy | Implementation |
|----------|----------------|
| Connection Pooling | Configure appropriate pool size based on workload |
| Caching | Implement strategic caching for frequently accessed data |
| Query Optimization | Use EXPLAIN ANALYZE to verify query execution plans |
| N+1 Query Prevention | Use includes/joins to fetch related data in a single query |
| Batching | Implement bulk operations for multiple related writes |
| Performance Monitoring | Set up metrics tracking for database response times |

Sources: [rules-new/database.mdc:64-70]()

### Database Security Best Practices

```mermaid
flowchart TD
    subgraph "Database Security Implementation"
        A["Authentication"] --> B["Username/Password vs. JWT vs. OAuth"]
        
        C["Authorization"] --> D["Role-Based Access"]
        C --> E["Permission Granularity"]
        
        F["Data Protection"] --> G["Encryption At Rest"]
        F --> H["Encryption In Transit"]
        F --> I["Sensitive Data Handling"]
        
        J["Operational Security"] --> K["Regular Backups"]
        J --> L["Security Monitoring"]
        J --> M["Vulnerability Scanning"]
    end
```

Sources: [rules-new/database.mdc:72-78]()

## Implementation Conventions

The `.cursorrules` system defines several implementation conventions to ensure consistency across database implementations:

| Category | Convention |
|----------|------------|
| Naming | Use consistent naming patterns for tables, columns, indexes, and constraints |
| Migrations | Version control all migrations and make them idempotent when possible |
| Versioning | Implement proper schema versioning strategy |
| Error Handling | Implement comprehensive error handling for database operations |
| Documentation | Document schema design decisions, indexes, and access patterns |
| Monitoring | Set up appropriate monitoring for database health and performance |

Sources: [rules-new/database.mdc:80-86]()

## Database Integration in Code

The following diagram illustrates how database rules apply to the typical repository structure in a project using Prisma or Supabase:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        A["Project Root"] --> B["prisma/"]
        A --> C["src/"]
        A --> D["supabase/"]
        
        B --> B1["schema.prisma"]
        B --> B2["migrations/"]
        B --> B3["seed.ts"]
        
        C --> C1["db/"]
        C1 --> C11["client.ts"]
        C1 --> C12["schema.ts"]
        C1 --> C13["queries/"]
        
        D --> D1["functions/"]
        D --> D2["migrations/"]
        D --> D3["config.json"]
    end
    
    subgraph "CursorRules Application"
        E[".cursorrules"] --> F["Database Rules"]
        F --> G["Applied to Database Files"]
        G -.-> B
        G -.-> C1
        G -.-> D
    end
```

Sources: [rules-new/database.mdc:3-4]()

## Integration with Related Systems

The database rules within the `.cursorrules` system integrate with several other aspects of application development:

```mermaid
graph TD
    subgraph "Database Integration Points"
        A["Database Rules"] --> B["Backend API"]
        A --> C["Authentication"]
        A --> D["File Storage"]
        A --> E["Deployment"]
        
        B --> B1["API Endpoints"]
        B --> B2["Data Validation"]
        
        C --> C1["User Management"]
        C --> C2["Session Handling"]
        
        D --> D1["Media Storage"]
        D --> D2["Backup Storage"]
        
        E --> E1["Migration Scripts"]
        E --> E2["Environment Variables"]
    end
```

Sources: [rules-new/database.mdc:5-86]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules](rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules)
- [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md](rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md)

</details>



This document provides a comprehensive overview of project structure conventions and organization patterns enforced by `.cursorrules` files across different frameworks and technologies. The focus is on understanding how project structure affects code organization, maintainability, and AI-assisted development with Cursor.

For information about git workflows, see [Git Commit Messages](#8.1). For database organization, see [Database](#8.3).

## Repository Organization

The awesome-cursorrules repository follows a standardized structure to organize rule files for different technologies, frameworks, and development scenarios.

```mermaid
graph TD
    root["awesome-cursorrules"] --> rules["rules/"]
    root --> rules_new["rules-new/"]
    
    rules --> lang_rules["Language-specific Rules"]
    rules --> framework_rules["Framework-specific Rules"]
    rules --> tool_rules["Tool-specific Rules"]
    rules --> workflow_rules["Workflow Rules"]
    
    lang_rules --> cpp["cpp-programming-guidelines"]
    lang_rules --> ts["typescript-clasp"]
    lang_rules --> sol["solidity-foundry"]
    
    framework_rules --> nextjs["nextjs-supabase-shadcn"]
    framework_rules --> android["android-jetpack-compose"]
    framework_rules --> vue["vue3-composition-api"]
    
    tool_rules --> netlify["netlify-official"]
    tool_rules --> convex["convex"]
    
    workflow_rules --> git["git-conventional-commit-messages"]
    
    rules_new --> mdc_files["MDC Format Rules"]
    
    mdc_files --> clean_code["clean-code.mdc"]
    mdc_files --> react["react.mdc"]
    mdc_files --> next["nextjs.mdc"]
```

*Diagram: Repository Organization Structure*

Sources: [README.md:31-55]()

Each rules directory contains a `.cursorrules` file that defines guidelines for structuring projects, as well as potentially a README.md for additional documentation.

## Common Project Structure Patterns

Across all technologies, certain project structure patterns emerge in `.cursorrules` files. These patterns emphasize separation of concerns, modularity, and clear organization.

```mermaid
graph TD
    root["Project Root"] --> src["src/"]
    root --> config["Configuration Files"]
    root --> docs["docs/"]
    root --> tests["tests/"]
    root --> public["public/"]
    root --> dist["dist/"]
    root --> cursorrules[".cursorrules"]
    
    src --> components["components/"]
    src --> utils["utils/"]
    src --> services["services/"]
    src --> pages["pages/"]
    src --> assets["assets/"]
    src --> styles["styles/"]
    
    config --> package["package.json"]
    config --> tsconfig["tsconfig.json"]
    config --> eslint[".eslintrc"]
    config --> env[".env files"]
```

*Diagram: Common Project Structure Components*

Sources: [README.md:56-90](), [README.md:91-94](), [README.md:127-150]()

## Framework-Specific Project Structures

### Next.js Structure

Next.js projects typically follow a specific organization pattern that leverages the framework's routing and component model.

```mermaid
graph TD
    root["Next.js Project"] --> app["app/"]
    root --> components["components/"]
    root --> lib["lib/"]
    root --> public["public/"]
    root --> styles["styles/"]
    root --> config["Configuration Files"]
    
    app --> routes["Route Directories"]
    app --> layout["layout.tsx"]
    app --> page["page.tsx"]
    app --> api["api/"]
    
    components --> ui["ui/"]
    components --> features["features/"]
    components --> shared["shared/"]
    
    lib --> hooks["hooks/"]
    lib --> utils["utils/"]
    lib --> constants["constants/"]
    lib --> services["services/"]
    
    config --> next_config["next.config.js"]
    config --> tsconfig["tsconfig.json"]
    config --> package["package.json"]
    config --> env[".env.*"]
    
    api --> route_handlers["Route Handlers"]
```

*Diagram: Next.js Project Structure*

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:113-116]()

The Next.js App Router structure differs from the Pages Router in its organization:

| App Router Structure | Pages Router Structure | Purpose |
|----------------------|------------------------|---------|
| `app/`               | `pages/`               | Routing and page components |
| `app/api/`           | `pages/api/`           | API route handlers |
| `app/layout.tsx`     | `_app.tsx`             | Layout components |
| `app/page.tsx`       | `index.tsx`            | Root page component |

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:54-69](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:52-70]()

### Netlify Project Structure

Netlify projects follow a structure optimized for serverless and edge functions:

```mermaid
graph TD
    root["Netlify Project"] --> netlify_dir[".netlify/"]
    root --> src["src/"]
    root --> public["public/"]
    root --> functions["netlify/functions/"]
    root --> edge_functions["netlify/edge-functions/"]
    root --> config["Configuration Files"]
    
    netlify_dir --> state["state.json"]
    netlify_dir --> blobs["blobs/"]
    
    blobs --> deploy["deploy/"]
    
    functions --> serverless["Serverless Functions"]
    functions --> background["Background Functions"]
    functions --> scheduled["Scheduled Functions"]
    
    edge_functions --> edge["Edge Functions"]
    
    config --> netlify_toml["netlify.toml"]
    config --> package["package.json"]
    config --> redirects["_redirects"]
    config --> headers["_headers"]
```

*Diagram: Netlify Project Structure*

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:121-135](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:266-272]()

Important organization patterns for Netlify projects:

1. Functions are stored in `netlify/functions/` and `netlify/edge-functions/` directories
2. Function file naming affects behavior (e.g., `-background` suffix for background functions)
3. Configuration options are specified in `netlify.toml`
4. Blobs storage follows specific directory patterns in `.netlify/blobs/`

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:16-31](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:603-625]()

### Convex Project Structure

Convex projects have a specific structure for backend development:

```mermaid
graph TD
    root["Convex Project"] --> convex["convex/"]
    root --> src["src/"]
    root --> config["Configuration Files"]
    
    convex --> schema["schema.ts"]
    convex --> generated["_generated/"]
    convex --> http["http.ts"]
    convex --> crons["crons.ts"]
    convex --> functions["Function Files"]
    
    generated --> server["server.ts"]
    generated --> dataModel["dataModel.ts"] 
    generated --> api["api.ts"]
    
    functions --> queries["Query Functions"]
    functions --> mutations["Mutation Functions"]
    functions --> actions["Action Functions"]
    
    config --> package["package.json"]
    config --> tsconfig["tsconfig.json"]
```

*Diagram: Convex Project Structure*

Sources: [rules/convex-cursorrules-prompt-file/.cursorrules:7-143](), [rules/convex-cursorrules-prompt-file/.cursorrules:147-177](), [rules/convex-cursorrules-prompt-file/.cursorrules:182-187]()

## Build Management Structure

The `.cursorrules` files can also define structures for managing project builds and documentation:

```mermaid
graph TD
    root["Project Root"] --> project_docs["ProjectDocs/"]
    root --> src["src/"]
    root --> config["Configuration Files"]
    
    project_docs --> build_notes["Build_Notes/"]
    project_docs --> contexts["contexts/"]
    
    build_notes --> active["active/"]
    build_notes --> completed["completed/"]
    build_notes --> archived["archived/"]
    
    contexts --> project_context["projectContext.md"]
    contexts --> app_flow["appFlow.md"]
    contexts --> auth_flow["authFlow.md"]
    
    active --> current_builds["Current Build Notes"]
    completed --> finished_builds["Finished Build Notes"]
    archived --> deprecated_builds["Deprecated Build Notes"]
```

*Diagram: Build Management Structure*

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:13-24](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:53-89]()

The build notes follow a specific naming convention:
```
build-title_phase-#_task-group-name.md
```

For example:
```
supabase-schema-standardization_phase-1_preparation-and-code-analysis.md
```

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:53-64]()

## Code Organization Principles

Across different project structures, `.cursorrules` files enforce common organization principles:

1. **Separation of Concerns**: Different aspects of the application should be separated into distinct directories
2. **Modularity**: Code should be broken down into small, reusable modules
3. **Consistent Naming**: Files and directories should follow consistent naming conventions
4. **Configuration Isolation**: Configuration should be separated from application code
5. **Scalability**: Structure should allow for growth without becoming unwieldy

```mermaid
flowchart TD
    subgraph "Frontend Structure"
        UI["UI Components"] --> Shared["Shared Components"]
        UI --> Pages["Page Components"]
        UI --> Features["Feature Components"]
        
        States["State Management"] --> Store["Store Definitions"]
        States --> Actions["Action Creators"]
        States --> Selectors["State Selectors"]
    end
    
    subgraph "Backend Structure"
        API["API Layer"] --> Controllers["Controllers/Handlers"]
        API --> Models["Data Models"]
        API --> Services["Business Logic"]
        API --> Utils["Utility Functions"]
    end
    
    subgraph "Shared Resources"
        Types["Type Definitions"]
        Constants["Constants"]
        Config["Configuration"]
        Assets["Static Assets"]
    end
    
    Frontend["Frontend Code"] --- Types
    Backend["Backend Code"] --- Types
    Frontend --- Constants
    Backend --- Constants
    Frontend --- Config
    Backend --- Config
```

*Diagram: Code Organization Principles*

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:3-16](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:35-43]()

## Best Practices for Project Structure

The `.cursorrules` files enforce several best practices for maintaining clean and scalable project structures:

### File Size and Organization

- Limit files to a maximum of 150 lines; refactor into smaller modules if exceeded
- Use lowercase with dashes for directories and files (e.g., `components/auth-wizard`)
- Favor named exports for components
- Maintain consistent file naming conventions within directories

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:3-16](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:35-43]()

### Directory Organization

- Group related components, functions, and utilities together
- Create subdirectories for larger feature areas
- Keep configuration files at the root level
- Separate source code from build artifacts and static assets

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:113-116](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:52-70]()

### Configuration Management

- Store environment variables in `.env` files (not checked into source control)
- Use configuration files (`package.json`, `tsconfig.json`, etc.) for project settings
- Framework-specific configuration should follow framework conventions
- Separate development, testing, and production configurations

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:752-827]()

## Framework-Specific Organization Tables

### Next.js App Directory Structure

| Directory/File | Purpose |
|----------------|---------|
| `app/` | Main application directory with Next.js App Router |
| `app/(auth)/` | Group for authentication-related routes |
| `app/(dashboard)/` | Group for dashboard-related routes |
| `app/api/` | API routes for server-side functionality |
| `app/layout.tsx` | Root layout component for the entire application |
| `components/` | Reusable UI components |
| `components/ui/` | Shadcn UI components |
| `components/shared/` | Shared components used across features |
| `components/features/` | Feature-specific components |
| `lib/` | Utility functions, hooks, and shared code |
| `lib/supabase/` | Supabase client and utilities |
| `lib/constants/` | Global constants and configuration |
| `lib/hooks/` | Custom React hooks |
| `lib/utils/` | Utility functions |
| `public/` | Static assets served directly by Next.js |

Sources: [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/.cursorrules:54-69](), [rules/nextjs-supabase-shadcn-pwa-cursorrules-prompt-file/README.md:52-70]()

### Netlify Functions Structure

| Directory/File | Purpose |
|----------------|---------|
| `netlify/functions/` | Serverless functions directory |
| `netlify/functions/hello.mts` | Individual serverless function |
| `netlify/functions/hello/index.mts` | Function in a subdirectory |
| `netlify/functions/*-background.mts` | Background function (15-minute timeout) |
| `netlify/edge-functions/` | Edge functions directory |
| `netlify.toml` | Configuration for Netlify deployment |
| `.netlify/blobs/deploy/` | Deploy-specific blob storage |
| `_redirects` | URL redirects configuration |
| `_headers` | Custom HTTP headers configuration |

Sources: [rules/netlify-official-cursorrules-prompt-file/.cursorrules:121-135](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:266-272](), [rules/netlify-official-cursorrules-prompt-file/.cursorrules:603-625]()

## Conclusion

Project structure is a crucial aspect of software development that directly impacts maintainability, scalability, and developer productivity. The `.cursorrules` files in this repository provide framework-specific guidelines for organizing code in a way that is both efficient and AI-friendly.

By following these structure patterns, developers can ensure their projects remain organized, consistent, and optimized for AI-assisted development with Cursor.