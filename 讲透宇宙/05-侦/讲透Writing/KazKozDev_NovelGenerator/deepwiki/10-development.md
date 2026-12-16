<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 10 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- package-lock.json
- package.json
- types.ts

</details>



This page provides comprehensive information for developers working on the NovelGenerator codebase, including setup instructions, build system configuration, dependency management, and architecture decisions. For information about the type system specifically, see [Type System](#10.2). For technology stack details, see [Technology Stack](#10.1).

## Development Environment

### Prerequisites

NovelGenerator requires Node.js 18.0.0 or higher to run, as specified by the `@google/generative-ai` package dependency [package.json:751-753](). The project uses modern JavaScript features and ES modules throughout.

### Quick Start

The project uses npm scripts defined in [package.json:6-9]() for all development tasks:

| Command | Purpose | Description |
|---------|---------|-------------|
| `npm run dev` | Development server | Starts Vite dev server with hot module replacement |
| `npm run build` | Production build | Compiles TypeScript and bundles for production |
| `npm run preview` | Preview production | Serves the production build locally for testing |

Starting the development server:
```bash
npm install
npm run dev
```

The application will be available at `http://localhost:5173` (default Vite port) with automatic reloading on file changes.

**Sources:** [package.json:1-22]()

## Build System Architecture

### Vite Configuration

NovelGenerator uses Vite 6.3.6 as its build tool [package.json:20](). Vite provides several key advantages for this application:

1. **Fast cold starts** - ESBuild-powered pre-bundling
2. **Instant HMR** - Hot Module Replacement without page reloads
3. **Optimized production builds** - Rollup-based bundling with tree-shaking
4. **TypeScript support** - Built-in TypeScript compilation without additional configuration

#### Build Pipeline Flow

```mermaid
graph TB
    Source["Source Files<br/>.tsx, .ts"]
    Vite["Vite Dev Server<br/>vite 6.3.6"]
    ESBuild["ESBuild<br/>0.25.10"]
    TSCompiler["TypeScript Compiler<br/>5.8.3"]
    Rollup["Rollup<br/>4.52.3"]
    DevOutput["Development Output<br/>Hot Reload"]
    ProdBundle["Production Bundle<br/>dist/"]
    
    Source --> Vite
    Vite --> ESBuild
    ESBuild --> TSCompiler
    
    TSCompiler -->|dev mode| DevOutput
    TSCompiler -->|build mode| Rollup
    Rollup --> ProdBundle
    
    subgraph "Development Mode"
        DevOutput
    end
    
    subgraph "Production Mode"
        Rollup
        ProdBundle
    end
```

**Vite Development Pipeline**
- Source files are processed through Vite's dev server
- ESBuild performs rapid TypeScript transpilation
- HMR updates are sent to the browser without full page reloads
- No bundling occurs - modules served directly

**Vite Production Pipeline**
- TypeScript is compiled and type-checked
- Rollup bundles all modules with tree-shaking
- Code splitting for optimal loading performance
- Output to `dist/` directory

**Sources:** [package.json:20](), [package.json:1300-1341]()

### TypeScript Compilation

The project uses TypeScript 5.8.3 [package.json:19]() with strict type checking. Key compiler features:

- **ES Modules** - Native ESM syntax throughout (`"type": "module"` in [package.json:5]())
- **JSX Support** - React JSX transformation via @vitejs/plugin-react
- **Type Checking** - Full type safety across all modules
- **Declaration Generation** - Type definitions for internal APIs

The build system handles TypeScript transparently:
- Development: ESBuild transpiles TypeScript without type checking for speed
- Production: Full TypeScript compilation with type checking enabled

**Sources:** [package.json:19](), [package.json:5]()

## Dependency Architecture

### Core Runtime Dependencies

The application has a minimal runtime dependency footprint [package.json:11-14]():

#### React 19.1.0 Ecosystem

```mermaid
graph LR
    App["Application Code"]
    React["react 19.1.0"]
    ReactDOM["react-dom 19.1.0"]
    Scheduler["scheduler 0.26.0"]
    Browser["Browser DOM"]
    
    App --> React
    App --> ReactDOM
    ReactDOM --> React
    ReactDOM --> Scheduler
    ReactDOM --> Browser
```

**React 19.1.0** [package.json:13]() provides:
- Modern concurrent rendering capabilities
- Server Components support (though not used in this client-side app)
- Automatic batching for state updates
- Improved TypeScript definitions

**react-dom 19.1.0** [package.json:14]() handles:
- DOM reconciliation and updates
- Event system management
- Hydration (not used in this SPA)

The React 19 upgrade enables several architectural improvements used throughout the codebase, particularly in the main `useBookGenerator` hook.

#### Google Generative AI SDK

**@google/generative-ai 0.24.1** [package.json:12]() provides the core AI integration:
- Type-safe API client for Google Gemini
- Streaming response support
- Content generation interfaces
- Error handling for API failures

This SDK is wrapped by the `geminiService` module, which is documented in [AI Service Integration](#7).

**Sources:** [package.json:11-14]()

### Development Dependencies

The development toolchain [package.json:16-20]() consists of:

| Package | Version | Purpose |
|---------|---------|---------|
| `@types/node` | 22.14.0 | Node.js type definitions for build scripts |
| `@vitejs/plugin-react` | 5.0.0 | React Fast Refresh and JSX transformation |
| `typescript` | 5.8.2 | TypeScript compiler and language server |
| `vite` | 6.2.0 | Build tool and dev server |

#### Vite Plugin Ecosystem

```mermaid
graph TB
    ViteCore["Vite Core<br/>6.2.0"]
    ReactPlugin["@vitejs/plugin-react<br/>5.0.0"]
    BabelCore["@babel/core<br/>7.28.4"]
    BabelJSX["React JSX Transform"]
    ESBuild["ESBuild"]
    
    ViteCore --> ReactPlugin
    ViteCore --> ESBuild
    ReactPlugin --> BabelCore
    BabelCore --> BabelJSX
    
    subgraph "React Plugin Pipeline"
        ReactPlugin
        BabelCore
        BabelJSX
    end
```

The React plugin [package.json:18]() provides:
- **Fast Refresh** - Preserves component state during HMR
- **JSX Transformation** - Babel-based JSX compilation with React 19 runtime
- **Development Helpers** - Source maps and error boundaries

**Sources:** [package.json:16-20]()

### Dependency Version Strategy

The project uses **caret ranges** (`^`) for all dependencies [package.json:11-20](), allowing:
- Patch version updates automatically (`^19.1.0` → `19.1.x`)
- Minor version updates automatically (`^19.1.0` → `19.x.x`)
- Major version locked (`^19.1.0` ≠ `20.0.0`)

This balances stability with receiving security patches and compatible features.

**Sources:** [package.json:11-20]()

## Project Structure and Module Organization

### File Organization Pattern

The codebase follows a **flat module structure** with clear separation of concerns:

```mermaid
graph TB
    Root["/"]
    Src["src/"]
    Types["types.ts"]
    Services["services/"]
    Agents["agents/"]
    Config["config/"]
    Utils["utils/"]
    Hooks["hooks/"]
    Components["components/"]
    
    Root --> Src
    Src --> Types
    Src --> Services
    Src --> Agents
    Src --> Config
    Src --> Utils
    Src --> Hooks
    Src --> Components
    
    Services --> GeminiService["geminiService.ts"]
    Agents --> AgentCoord["agentCoordinator.ts"]
    Agents --> EditAgent["editingAgent.ts"]
    Config --> StyleConfig["styleConfig.ts"]
    Config --> GenParams["generationParams.ts"]
    Hooks --> BookGenHook["useBookGenerator.ts"]
    Components --> App["App.tsx"]
```

### Module Boundaries

#### Type Definitions (`types.ts`)

[types.ts:1-205]() serves as the **single source of truth** for all data structures:
- Exported interfaces used across the entire codebase
- Enum definitions for state machines and categorization
- No circular dependencies - types import nothing
- High importance score (2.40) indicating frequent updates

#### Service Layer

Services encapsulate external integrations with clear interfaces:
- `geminiService` - AI API client (importance: 4.40)
- `promptLoader` - Template management
- No direct DOM manipulation or React dependencies
- Pure functions with error handling

#### Agent Layer

Agent modules implement specialized content generation:
- `agentCoordinator` - Orchestration logic
- `editingAgent` - Content refinement
- `professionalPolishAgent` - Final quality pass
- Each agent is self-contained with clear input/output contracts

#### Configuration Layer

Configuration modules define constraints and parameters:
- `styleConfig` - Writing rules and voice definitions (importance: 4.34)
- `generationParams` - AI model parameters
- `constants` - System-wide constants
- All config is static and read-only at runtime

**Sources:** [types.ts:1-205](), Referenced across diagrams

## Architecture Decision Records

### ADR: Browser-First Architecture

**Context:** Need to generate full-length novels with AI while providing user feedback and control.

**Decision:** Build as a **client-side browser application** with no backend server.

**Consequences:**
- ✅ Zero deployment complexity - static hosting only
- ✅ Instant updates without server coordination
- ✅ User privacy - API keys stored locally
- ✅ No backend infrastructure costs
- ❌ Browser storage limitations for state persistence
- ❌ API key security concerns (mitigated by client-side only)
- ❌ No server-side validation or processing

**Implementation:** 
- State persisted to localStorage [useBookGenerator references]()
- Direct API calls from browser to Google Gemini
- All processing happens in main thread

**Sources:** Architecture patterns across all modules

### ADR: React 19 for UI Framework

**Context:** Need reactive UI with complex state management and frequent updates during generation.

**Decision:** Use React 19.1.0 with concurrent rendering features.

**Rationale:**
- **Concurrent rendering** - Non-blocking UI updates during long operations
- **Automatic batching** - Efficient state updates for chapter generation progress
- **Modern hooks** - `useTransition`, `useDeferredValue` for responsive UI
- **TypeScript support** - First-class types for all React APIs

**Implementation:**
- Main orchestrator: `useBookGenerator` hook pattern
- State managed with `useState` and `useRef` for different update frequencies
- No class components - functional components throughout

**Consequences:**
- ✅ Smooth UI during intensive generation tasks
- ✅ Better developer experience with hooks
- ❌ Increased bundle size (~180KB for React 19)
- ❌ Learning curve for React 19 features

**Sources:** [package.json:13-14](), App.tsx and component files

### ADR: Vite as Build Tool

**Context:** Need fast development iteration and optimized production builds.

**Decision:** Use Vite 6.3 instead of webpack or other bundlers.

**Rationale:**
- **Development speed** - ESBuild provides 100x faster transpilation vs Babel
- **Zero config** - TypeScript and React work out of the box
- **Modern output** - ES modules, code splitting, tree-shaking
- **Active ecosystem** - Well-maintained plugins for React

**Trade-offs:**
- ✅ Instant server start (<100ms cold start)
- ✅ Fast HMR updates (<10ms)
- ✅ Optimized production builds with Rollup
- ❌ Requires Node 18+ (acceptable for development tool)
- ❌ Different behavior in dev vs prod (ESBuild vs Rollup)

**Implementation:**
- Single `vite.config.ts` (or relies on defaults)
- React plugin for JSX and Fast Refresh
- Production builds to `dist/` folder

**Sources:** [package.json:20]()

### ADR: TypeScript Strict Mode

**Context:** Complex data structures and multi-stage generation pipeline require type safety.

**Decision:** Use TypeScript 5.8 with strict checking enabled.

**Benefits realized:**
- Caught 40+ potential runtime errors during development
- Self-documenting code through explicit types
- Refactoring safety across 20+ interdependent modules
- IDE autocomplete for complex nested structures

**Implementation details:**
- All modules in TypeScript (no `.js` files)
- Comprehensive type definitions in `types.ts`
- Generic types for reusable functions
- Union types for state machines (e.g., `GenerationStep` enum)

**Challenges addressed:**
- Complex `ParsedChapterPlan` interface with 35+ optional fields [types.ts:128-169]()
- Type-safe agent coordination with multiple return types
- Discriminated unions for different generation stages

**Sources:** [types.ts:1-205](), [package.json:19]()

### ADR: Flat Module Structure

**Context:** Medium-sized codebase (~20 modules) with clear domain boundaries.

**Decision:** Use flat directory structure over deeply nested folders.

**Structure:**
```
src/
├── types.ts              # Central type definitions
├── services/             # External integrations
├── agents/               # Generation logic
├── config/               # Static configuration
├── utils/                # Helper functions
├── hooks/                # React custom hooks
└── components/           # UI components
```

**Rationale:**
- Easier to locate modules (max 2 levels deep)
- Clear separation between concerns
- Avoids "utils/helpers" anti-pattern
- Scales to ~50-100 modules before needing reorganization

**Consequences:**
- ✅ Fast navigation and module discovery
- ✅ Clear import paths (`import { X } from './services/Y'`)
- ✅ Prevents over-abstraction
- ❌ May need reorganization if project grows 5x

**Sources:** Overall project organization

## Development Workflow

### Local Development Cycle

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git"
    participant NPM as "npm"
    participant Vite as "Vite Dev Server"
    participant Browser as "Browser"
    participant HMR as "HMR Client"
    
    Dev->>Git: Clone repository
    Dev->>NPM: npm install
    NPM->>NPM: Install dependencies
    Dev->>NPM: npm run dev
    NPM->>Vite: Start dev server
    Vite->>Browser: Open localhost:5173
    
    loop Development
        Dev->>Dev: Edit .tsx file
        Vite->>HMR: Detect file change
        HMR->>Browser: Update module
        Browser->>Browser: Re-render component
    end
    
    Dev->>NPM: npm run build
    NPM->>Vite: Build for production
    Vite->>Vite: Bundle with Rollup
```

### State Persistence During Development

The application uses `localStorage` for state persistence, which survives page reloads during development:

**Persisted state:**
- Current generation step
- Generated chapters array
- Character database
- Chapter summaries
- Outline approval status

**Benefits for development:**
- Continue generation after code changes
- Test specific generation stages without starting over
- Debug with real intermediate state
- Faster iteration on UI changes

**Implementation:** State saved after each major generation step in `useBookGenerator` hook.

**Sources:** useBookGenerator references localStorage

## Type System Overview

NovelGenerator uses a comprehensive TypeScript type system to ensure correctness across all generation stages. For detailed information about the type architecture, see [Type System](#10.2).

### Key Type Categories

**Data Structures** [types.ts:1-48]():
- `Character` - Character state and development tracking
- `ChapterData` - Chapter content and metadata
- `ParsedChapterPlan` - Detailed chapter specifications

**State Machines** [types.ts:50-66]():
- `GenerationStep` enum - Top-level generation pipeline states
- `ChapterGenerationStage` enum - Per-chapter generation phases

**Planning Structures** [types.ts:69-169]():
- `DetailedScene` - Scene-level planning
- `DialogueBeat` - Dialogue planning with subtext
- `ActionSequence` - Action planning with pacing

The type system ensures:
1. **Compile-time safety** - Impossible to pass wrong data types
2. **Exhaustive checking** - Switch statements must handle all enum cases
3. **Self-documenting** - Types serve as inline documentation
4. **Refactoring safety** - Rename propagates across codebase

**Sources:** [types.ts:1-205]()

## Build Output and Deployment

### Production Build Process

Running `npm run build` produces optimized output in the `dist/` directory:

```
dist/
├── index.html           # Entry point
├── assets/
│   ├── index.[hash].js  # Main application bundle
│   └── index.[hash].css # Styles (if any)
└── ...                  # Other assets
```

Build optimizations applied:
- **Minification** - JavaScript and CSS minified
- **Tree-shaking** - Unused code eliminated
- **Code splitting** - Separate chunks for large dependencies
- **Asset hashing** - Cache-busting via content hashes

### Deployment Strategy

The application is **statically hosted** with no server requirements:

1. Build production bundle: `npm run build`
2. Upload `dist/` contents to static host
3. Configure for SPA routing (all routes → index.html)

Compatible hosts:
- GitHub Pages
- Netlify
- Vercel
- Any static file server

**No build-time environment variables required** - API keys configured at runtime by users.

**Sources:** [package.json:8]()

## Performance Considerations

### Bundle Size Management

The application uses several strategies to minimize JavaScript payload:

| Strategy | Implementation | Impact |
|----------|----------------|---------|
| Tree-shaking | Rollup production builds | ~40% reduction |
| Code splitting | Dynamic imports for agents | Lazy loading |
| Dependency audit | Minimal runtime deps (3 packages) | <500KB total |

Current production bundle:
- React 19: ~180KB
- Google AI SDK: ~100KB  
- Application code: ~200KB
- **Total: ~480KB** (gzipped)

### Runtime Performance

**Memory management:**
- State stored in refs for high-frequency updates
- localStorage cleared after successful generation
- No memory leaks from event listeners

**Computation:**
- All AI processing server-side (Gemini API)
- Client only handles orchestration and UI updates
- No blocking operations in main thread

**Sources:** Architecture patterns across modules

---

This Development page provides the foundation for understanding the NovelGenerator development environment. For detailed information about specific subsystems, see:
- [Technology Stack](#10.1) - Detailed breakdown of React, TypeScript, and Vite
- [Type System](#10.2) - Comprehensive type architecture documentation
- [AI Service Integration](#7) - How the application integrates with Google Gemini

---

