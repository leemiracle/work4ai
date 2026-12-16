<!-- source: DeepWiki mcp.deepwiki.com · repo yubowen123/AIYOU_open-ai-video-drama-generator · page 8 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- pnpm-lock.yaml
- services/videoProviders/lumaProvider.ts
- utils/nodeHelpers.test.ts
- utils/nodeValidation.test.ts
- vite.config.ts
- vitest.config.ts

</details>



This guide provides comprehensive documentation for developers working on the AIYOU codebase. It covers the development environment setup, project organization, build processes, testing strategies, and extension points for adding new features.

For specific topics, see:
- [Project Structure](#8.1) - Directory organization and file purposes
- [Build Configuration and Testing](#8.2) - Build setup and test infrastructure
- [Extending with New Node Types](#8.3) - Adding custom node types
- [Adding New AI Providers](#8.4) - Integrating new AI services

---

## Technology Stack Overview

AIYOU is built using modern web technologies packaged as a desktop application:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Desktop Runtime** | Tauri 2.10.0 | Native desktop wrapper (Rust + Webview) |
| **Frontend Framework** | React 19.2.0 | UI component system |
| **Build Tool** | Vite 6.2.0 | Fast development server and bundler |
| **State Management** | Zustand 5.0.10 | Lightweight stores with Immer integration |
| **Styling** | Tailwind CSS 4.1.18 | Utility-first CSS framework |
| **Type System** | TypeScript 5.8.2 | Static type checking |
| **Package Manager** | pnpm | Fast, disk-efficient package management |
| **Testing Framework** | Vitest 4.0.18 | Unit and integration testing |
| **Backend Server** | Node.js + Express | Sidecar server for API proxying |

**Sources:** [package.json:1-57](), [vite.config.ts:1-79]()

---

## Development Environment Setup

### Development Server Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        Dev["Developer"]
        
        subgraph "Frontend (Port 5173)"
            ViteDev["Vite Dev Server<br/>pnpm dev"]
            HMR["Hot Module Replacement"]
            ReactApp["React Application"]
        end
        
        subgraph "Backend (Port 3001)"
            NodeServer["Node.js Sidecar<br/>src-tauri/server.js"]
            APIProxy["API Proxy Routes"]
            FileUpload["File Upload Handler"]
        end
        
        subgraph "Desktop Runtime (Optional)"
            TauriDev["Tauri Dev Mode<br/>pnpm tauri:dev"]
            WebView["System WebView"]
        end
    end
    
    subgraph "External Services"
        GeminiAPI["Google Gemini API"]
        VideoAPIs["Video Generation APIs"]
        TencentCOS["Tencent Cloud Storage"]
    end
    
    Dev -->|"pnpm dev"| ViteDev
    Dev -->|"pnpm tauri:dev"| TauriDev
    
    ViteDev --> HMR
    HMR --> ReactApp
    
    TauriDev --> WebView
    WebView --> ViteDev
    TauriDev --> NodeServer
    
    ReactApp -.->|"HTTP requests"| NodeServer
    
    NodeServer --> APIProxy
    NodeServer --> FileUpload
    
    APIProxy --> GeminiAPI
    APIProxy --> VideoAPIs
    FileUpload --> TencentCOS
    
    style ViteDev fill:#4a9eff
    style TauriDev fill:#8b5cf6
    style NodeServer fill:#f59e0b
```

**Development Modes:**

1. **Web-only Development** (`pnpm dev`)
   - Fastest iteration cycle
   - Frontend runs on `localhost:5173`
   - Backend sidecar must be started separately
   - Suitable for UI/logic development

2. **Full Desktop Development** (`pnpm tauri:dev`)
   - Complete desktop environment
   - Tauri spawns both frontend and backend
   - Tests desktop-specific features
   - Slower startup but more realistic

**Sources:** [package.json:15-24](), [vite.config.ts:11-16]()

---

## Key Development Scripts

### Frontend Development

```bash
# Start Vite dev server (web-only mode)
pnpm dev

# Build production frontend
pnpm build

# Preview production build
pnpm preview
```

### Testing

```bash
# Run all tests once
pnpm test

# Run tests in watch mode (for TDD)
pnpm test:watch

# Generate coverage report
pnpm test:coverage
```

### Desktop Application

```bash
# Start Tauri development mode
pnpm tauri:dev

# Build sidecar server bundle
pnpm tauri:build-server

# Build complete desktop app (includes server build)
pnpm tauri:build
```

**Sources:** [package.json:15-24]()

---

## Code Organization Patterns

### Service Layer Architecture

```mermaid
graph TB
    subgraph "Component Layer"
        Components["React Components<br/>components/"]
        Hooks["Custom Hooks<br/>hooks/"]
    end
    
    subgraph "State Management Layer"
        UIStore["useUIStore<br/>stores/uiStore.ts"]
        EditorStore["useEditorStore<br/>stores/editorStore.ts"]
        WorkflowStore["useWorkflowStore<br/>stores/workflowStore.ts"]
    end
    
    subgraph "Service Layer"
        GeminiService["geminiService.ts<br/>AI text/image generation"]
        SoraService["soraService.ts<br/>Video generation"]
        CharacterService["characterActionHandler.ts<br/>Character generation"]
        VideoService["videoGenerationService.ts<br/>Multi-provider abstraction"]
        StorageService["ossService.ts<br/>File uploads"]
    end
    
    subgraph "Provider Layer"
        SoraProviders["Sora Providers<br/>services/soraProviders/"]
        VideoProviders["Video Providers<br/>services/videoPlatforms/"]
        LLMProviders["LLM Providers<br/>Gemini/Yunwu/Custom"]
    end
    
    subgraph "Utility Layer"
        NodeHelpers["nodeHelpers.ts<br/>Layout & collision"]
        NodeValidation["nodeValidation.ts<br/>Connection rules"]
        PromptManager["promptManager.ts<br/>Prompt templates"]
    end
    
    Components --> Hooks
    Hooks --> UIStore
    Hooks --> EditorStore
    
    Components --> GeminiService
    Components --> CharacterService
    
    EditorStore --> VideoService
    EditorStore --> SoraService
    
    GeminiService --> LLMProviders
    SoraService --> SoraProviders
    VideoService --> VideoProviders
    
    CharacterService --> GeminiService
    CharacterService --> PromptManager
    
    Components --> NodeHelpers
    EditorStore --> NodeValidation
    
    style EditorStore fill:#8b5cf6
    style GeminiService fill:#10b981
    style SoraService fill:#f59e0b
```

**Architectural Principles:**

1. **Layer Separation**: Components never import from providers directly; they use services as intermediaries
2. **Service Abstraction**: Services provide stable APIs that hide provider implementation details
3. **Store Centralization**: All state mutations go through Zustand stores
4. **Utility Purity**: Helper functions in `utils/` are pure and testable

**Sources:** [vite.config.ts:34-65]()

---

## Testing Strategy

### Test Configuration

The project uses Vitest with jsdom for component testing:

```typescript
// vitest.config.ts structure
{
  test: {
    globals: true,           // Enable global test functions
    environment: 'jsdom',    // Browser-like environment
    include: ['**/*.test.{ts,tsx}'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'lcov'],
      include: ['utils/**', 'hooks/**', 'stores/**', 'services/**']
    }
  }
}
```

**Sources:** [vitest.config.ts:1-21]()

### Test Organization Pattern

Tests follow a co-located pattern with `.test.ts` suffixes:

```
utils/
├── nodeHelpers.ts
├── nodeHelpers.test.ts      ✓ Tests utility functions
├── nodeValidation.ts
└── nodeValidation.test.ts   ✓ Tests validation logic
```

### Example Test Structure

```typescript
// From nodeHelpers.test.ts
describe('getNodeNameCN', () => {
  it('returns Chinese name for known node types', () => {
    expect(getNodeNameCN(NodeType.PROMPT_INPUT)).toBe('创意描述');
  });
  
  it('returns the type string for unknown types', () => {
    expect(getNodeNameCN('UNKNOWN_TYPE' as NodeType)).toBe('UNKNOWN_TYPE');
  });
});
```

**Testing Utilities:**

| Helper | Purpose | Example |
|--------|---------|---------|
| `makeNode()` | Create test node fixtures | [nodeHelpers.test.ts:14-26]() |
| `makeConnection()` | Create test connections | [nodeValidation.test.ts:26-29]() |
| `describe()` | Group related tests | All test files |
| `it()` | Individual test case | All test files |
| `expect()` | Assertion API | All test files |

**Sources:** [utils/nodeHelpers.test.ts:1-169](), [utils/nodeValidation.test.ts:1-222](), [vitest.config.ts:4-21]()

---

## Build Configuration

### Vite Build Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        TSX["React Components<br/>.tsx files"]
        TS["TypeScript<br/>.ts files"]
        CSS["Tailwind CSS"]
    end
    
    subgraph "Vite Build Process"
        Transform["TypeScript Transform<br/>target: es2022"]
        TailwindProcess["Tailwind Processing<br/>@tailwindcss/vite"]
        CodeSplit["Manual Code Splitting<br/>manualChunks()"]
        Minify["esbuild Minification<br/>Drop console/debugger"]
    end
    
    subgraph "Output Bundles"
        VendorReact["vendor-react.js<br/>React/ReactDOM"]
        VendorGenai["vendor-genai.js<br/>@google/genai"]
        ServicesAI["services-ai.js<br/>Gemini services"]
        ServicesSora["services-sora.js<br/>Sora providers"]
        EditorsVideo["editor-video.js<br/>Video editors (lazy)"]
        PanelsUI["panels-ui.js<br/>UI panels"]
    end
    
    TSX --> Transform
    TS --> Transform
    CSS --> TailwindProcess
    
    Transform --> CodeSplit
    TailwindProcess --> CodeSplit
    
    CodeSplit --> Minify
    
    Minify --> VendorReact
    Minify --> VendorGenai
    Minify --> ServicesAI
    Minify --> ServicesSora
    Minify --> EditorsVideo
    Minify --> PanelsUI
    
    style CodeSplit fill:#fbbf24
    style Minify fill:#8b5cf6
```

### Code Splitting Strategy

The build uses intelligent chunking to optimize load performance:

**Vendor Chunks** (loaded upfront):
- `vendor-react`: React core libraries
- `vendor-genai`: Google Gemini SDK (~36KB gzipped)
- `vendor-icons`: Lucide icon library
- `vendor-utils`: Zustand, SWR, jszip

**Service Chunks** (loaded on demand):
- `services-ai`: Gemini service layer
- `services-sora`: Sora video providers
- `services-storage`: OSS and storage
- `services-character`: Character generation
- `services-video-platforms`: Video platform adapters

**UI Chunks** (lazy loaded):
- `editor-video`: VideoEditor component
- `editor-image`: ImageCropper, SketchEditor
- `editor-audio`: SonicStudio
- `editor-character`: CharacterLibrary
- `panels-settings`: Settings panels
- `panels-ui`: Sidebar, Assistant, SmartSequence

**Sources:** [vite.config.ts:27-69]()

### Build Optimization Settings

```typescript
build: {
  target: 'es2022',              // Modern JS for better perf
  minify: 'esbuild',             // Fast minification
  sourcemap: !isProd,            // Source maps in dev only
  cssCodeSplit: true,            // Split CSS per chunk
  chunkSizeWarningLimit: 600,    // Alert if chunk > 600KB
}

esbuild: {
  drop: isProd ? ['console', 'debugger'] : [],  // Remove in prod
}
```

**Sources:** [vite.config.ts:27-73]()

---

## Development Workflow

### Typical Development Cycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant Vite as Vite Dev Server
    participant Tests as Vitest
    participant Browser as Browser
    
    Dev->>Git: git checkout -b feature/new-node
    Dev->>Vite: pnpm dev
    Vite->>Browser: Load app on localhost:5173
    
    loop Development Iteration
        Dev->>Dev: Write code
        Vite->>Browser: HMR update
        Browser-->>Dev: Visual feedback
        
        Dev->>Tests: pnpm test:watch
        Tests-->>Dev: Test results
        
        alt Tests failing
            Dev->>Dev: Fix issues
        end
    end
    
    Dev->>Tests: pnpm test:coverage
    Tests-->>Dev: Coverage report
    
    Dev->>Git: git add . && git commit
    Dev->>Git: git push origin feature/new-node
```

### Code Quality Checklist

Before submitting changes:

1. **Type Safety**
   - No TypeScript errors (`tsc --noEmit`)
   - All types properly defined in `types.ts`

2. **Testing**
   - Unit tests pass (`pnpm test`)
   - Coverage maintained (`pnpm test:coverage`)
   - New features have tests

3. **Build Validation**
   - Production build succeeds (`pnpm build`)
   - No chunk size warnings
   - Bundle size reasonable

4. **Code Organization**
   - Services in `services/`
   - Components in `components/`
   - Utilities in `utils/`
   - Types in `types.ts`

**Sources:** [package.json:15-24](), [vitest.config.ts:10-14]()

---

## Extension Points

The AIYOU platform provides several well-defined extension points for adding functionality:

### 1. New Node Types

Add custom node types to the workflow system. See [Extending with New Node Types](#8.3) for detailed implementation guide.

**Key Files:**
- `types.ts` - Add to `NodeType` enum
- `utils/nodeValidation.ts` - Define connection rules
- `components/nodes/` - Create node UI component
- `services/nodes/` - Implement node execution logic

### 2. New AI Providers

Integrate additional AI services. See [Adding New AI Providers](#8.4) for provider pattern documentation.

**Implementation Pattern:**

```typescript
// Example from lumaProvider.ts
export class LumaVideoProvider implements VideoProvider {
  readonly name = 'luma' as const;
  readonly displayName = 'Luma Dream Machine';
  
  async submitTask(params: VideoSubmitParams, apiKey: string) {
    // Provider-specific API call
  }
  
  async checkStatus(taskId: string, apiKey: string) {
    // Poll for task completion
  }
}
```

**Sources:** [services/videoProviders/lumaProvider.ts:1-63]()

### 3. Custom Storage Backends

Extend the storage system to support new cloud providers:

**Key Files:**
- `services/storage/ossService.ts` - Storage interface
- `services/storage/tencentCOS.ts` - Example implementation
- Configuration in LocalStorage

### 4. Workflow Templates

Add pre-built workflow templates:

**Key Files:**
- `stores/workflowStore.ts` - Workflow persistence
- `components/SidebarDock.tsx` - Template UI
- LocalStorage schema for templates

---

## Common Development Tasks

### Adding a New Test

```typescript
// 1. Create test file alongside source
// utils/myNewUtil.test.ts

import { describe, it, expect } from 'vitest';
import { myNewFunction } from './myNewUtil';

describe('myNewFunction', () => {
  it('handles basic case', () => {
    expect(myNewFunction('input')).toBe('expected');
  });
  
  it('handles edge case', () => {
    expect(myNewFunction('')).toBeUndefined();
  });
});

// 2. Run test in watch mode
// pnpm test:watch

// 3. Verify coverage
// pnpm test:coverage
```

**Sources:** [utils/nodeHelpers.test.ts:1-30]()

### Debugging the Sidecar Server

The Node.js backend runs on port 3001 and proxies API calls:

```bash
# View server logs during Tauri development
pnpm tauri:dev

# Server health check endpoint
curl http://localhost:3001/api/health

# Test API proxy routes
curl http://localhost:3001/api/yunwu/v1/models
```

### Profiling Build Performance

```bash
# Analyze bundle size
pnpm build

# Inspect chunk composition
ls -lh dist/assets/

# Vite bundle analyzer (if added as dev dependency)
pnpm dlx vite-bundle-visualizer
```

---

## Next Steps

For detailed implementation guides, see:

- **[Project Structure](#8.1)** - Learn the directory layout and file organization
- **[Build Configuration and Testing](#8.2)** - Deep dive into Vite config and test setup
- **[Extending with New Node Types](#8.3)** - Step-by-step node type implementation
- **[Adding New AI Providers](#8.4)** - Provider interface and integration patterns

**Sources:** [package.json:1-57](), [vite.config.ts:1-79](), [vitest.config.ts:1-21]()

---

