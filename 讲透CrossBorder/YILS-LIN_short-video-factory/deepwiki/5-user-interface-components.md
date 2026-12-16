<!-- source: DeepWiki mcp.deepwiki.com · repo YILS-LIN/short-video-factory · page 5 User Interface Components · fetched 2026-11-17 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/main.ts](electron/main.ts)
- [index.html](index.html)
- [src/App.vue](src/App.vue)
- [src/assets/base.scss](src/assets/base.scss)
- [src/layout/default.vue](src/layout/default.vue)
- [src/main.ts](src/main.ts)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

This document describes the Vue.js-based user interface architecture of the AI Short Video Factory application. It covers the component hierarchy, layout structure, individual component responsibilities, and user interaction patterns in the renderer process.

For information about the main process window management and native menus, see [Application Architecture](#2). For state management details, see [State Management](#2.5). For the complete video generation workflow coordinated by these components, see [Video Generation Pipeline](#3).

---

## Component Architecture Overview

The application uses Vue 3 with Vuetify for UI components, vue-toastification for notifications, and Pinia for state management. The interface consists of a frameless window with custom controls, a main orchestrator view, and four specialized components that handle distinct stages of video generation.

### Component Hierarchy

```mermaid
graph TB
    App["App.vue<br/>(Root)"]
    Layout["default.vue<br/>(Layout Container)"]
    HomeView["Home/index.vue<br/>(Orchestrator)"]
    
    subgraph "Window Controls"
        Logo["Application Logo"]
        LangSelector["Language Selector<br/>(v-menu)"]
        WinControls["Window Controls<br/>(Min/Max/Close)"]
    end
    
    subgraph "Specialized Components"
        TextGen["TextGenerate.vue<br/>(LLM Interface)"]
        VideoMgmt["VideoManage.vue<br/>(Asset Management)"]
        TtsCtrl["TtsControl.vue<br/>(Speech Synthesis)"]
        VideoRender["VideoRender.vue<br/>(Render Control)"]
    end
    
    subgraph "Infrastructure"
        Router["Vue Router"]
        Store["Pinia Store<br/>(useAppStore)"]
        Toast["vue-toastification"]
        Vuetify["Vuetify Components"]
        I18n["I18NextVue Plugin"]
    end
    
    App --> Router
    Router --> Layout
    Layout --> Logo
    Layout --> LangSelector
    Layout --> WinControls
    Layout --> HomeView
    
    HomeView --> TextGen
    HomeView --> VideoMgmt
    HomeView --> TtsCtrl
    HomeView --> VideoRender
    
    HomeView --> Store
    HomeView --> Toast
    
    LangSelector --> I18n
    TextGen --> Vuetify
    VideoMgmt --> Vuetify
    TtsCtrl --> Vuetify
    VideoRender --> Vuetify
```

**Sources:** [src/App.vue:1-11](), [src/layout/default.vue:1-147](), [src/views/Home/index.vue:1-29](), [src/main.ts:1-62]()

---

## Vue Application Initialization

The application bootstrap process initializes plugins, establishes IPC communication, and mounts the Vue application.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as main.ts
    participant Vuetify as Vuetify Plugin
    participant Toast as vue-toastification
    participant Router as Vue Router
    participant Store as Pinia Store
    participant I18n as i18next
    participant App as Vue Application
    participant IPC as IPC Bridge
    
    Main->>Vuetify: createVuetify({components, directives})
    Main->>Toast: app.use(Toast, {position: 'bottom-left'})
    Main->>Router: app.use(router)
    Main->>Store: app.use(store)
    Main->>I18n: i18nInitialized()
    I18n-->>Main: Promise resolved
    Main->>I18n: app.use(I18NextVue, {i18next})
    Main->>App: app.mount('#app')
    App->>IPC: Listen 'main-process-message'
    App->>IPC: Listen 'i18n-changeLanguage'
    IPC-->>Store: updateLocale(lng)
```

**Sources:** [src/main.ts:23-61]()

### Plugin Configuration

| Plugin | Configuration | Purpose |
|--------|---------------|---------|
| `Vuetify` | Material Design Icons (mdi) | UI component library |
| `vue-toastification` | Position: bottom-left, pauseOnFocusLoss: false | User notifications |
| `Vue Router` | Default configuration | View navigation |
| `Pinia` | Default store | State management |
| `I18NextVue` | i18next instance | Internationalization |

**Sources:** [src/main.ts:23-44]()

---

## Layout Container System

The `default.vue` layout provides a frameless window with custom controls, application branding, and navigation structure.

### Layout Structure

The layout implements a custom title bar for the frameless Electron window, consisting of three main regions:

```mermaid
graph LR
    Container["Layout Container<br/>(100vw × 100vh)"]
    
    subgraph "Title Bar (40px height)"
        Logo["Logo + App Name<br/>(left aligned)"]
        Controls["Control Bar<br/>(right aligned)"]
    end
    
    subgraph "Control Bar Elements"
        LangBtn["Language Selector<br/>(v-menu + v-list)"]
        MinBtn["Minimize Button<br/>(window.electron.winMin)"]
        MaxBtn["Maximize Button<br/>(window.electron.winMax)"]
        CloseBtn["Close Button<br/>(window.electron.winClose)"]
    end
    
    Content["RouterView<br/>(Main Content)"]
    
    Container --> Logo
    Container --> Controls
    Container --> Content
    
    Controls --> LangBtn
    Controls --> MinBtn
    Controls --> MaxBtn
    Controls --> CloseBtn
```

**Sources:** [src/layout/default.vue:1-147]()

### Window Control Implementation

The layout implements custom window controls by calling IPC methods exposed through the preload script:

| Button | Icon | IPC Method | Functionality |
|--------|------|------------|---------------|
| Minimize | `mdi-window-minimize` | `window.electron.winMin()` | Minimizes window |
| Maximize | `mdi-window-maximize` / `mdi-window-restore` | `window.electron.winMax()` | Toggles maximize state |
| Close | `mdi-window-close` | `window.electron.winClose()` | Closes application |

The maximize button dynamically switches icons based on window state, tracked through a `windowIsMaxed` ref that updates on window resize events [src/layout/default.vue:62-73]().

### Language Selection Interface

The language selector uses a Vuetify `v-menu` component with an activatable `v-list`:

```
<v-menu location="bottom right">
  <v-list :activated="i18next.language" @update:activated="handleChangeLanguage">
    <v-list-item v-for="item in i18nLanguages" :value="item.code">
```

When a language is selected, the `handleChangeLanguage` method invokes `window.i18n.changeLanguage()` [src/layout/default.vue:64-69](), which triggers IPC synchronization to update both renderer and main process language settings.

**Sources:** [src/layout/default.vue:7-44](), [src/layout/default.vue:64-83]()

---

## Home View Orchestrator

The Home view (`src/views/Home/index.vue`) serves as the central coordinator for the video generation pipeline, managing component lifecycles, status transitions, and error handling.

### Layout Structure

The Home view divides the screen into three equal columns:

```mermaid
graph TB
    HomeView["Home View Container<br/>(Full Height)"]
    
    subgraph "Left Column (33%)"
        TextGen["TextGenerate Component<br/>ref='TextGenerateInstance'"]
    end
    
    subgraph "Middle Column (33%)"
        VideoMgmt["VideoManage Component<br/>ref='VideoManageInstance'"]
    end
    
    subgraph "Right Column (33%)"
        TtsCtrl["TtsControl Component<br/>ref='TtsControlInstance'"]
        Render["VideoRender Component<br/>(No ref needed)"]
    end
    
    HomeView --> TextGen
    HomeView --> VideoMgmt
    HomeView --> TtsCtrl
    HomeView --> Render
```

**Sources:** [src/views/Home/index.vue:2-28]()

### Component Reference Pattern

The Home view accesses child component methods through template refs:

```typescript
const TextGenerateInstance = ref<InstanceType<typeof TextGenerate> | null>()
const VideoManageInstance = ref<InstanceType<typeof VideoManage> | null>()
const TtsControlInstance = ref<InstanceType<typeof TtsControl> | null>()
```

These refs enable method invocation on child components:
- `TextGenerateInstance.value?.getCurrentOutputText()`
- `TextGenerateInstance.value?.handleGenerate()`
- `TtsControlInstance.value?.synthesizedSpeechToFile()`
- `VideoManageInstance.value?.getVideoSegments()`

**Sources:** [src/views/Home/index.vue:50-52]()

### Render Pipeline Orchestration

The `handleRenderVideo` method implements the complete four-stage pipeline:

```mermaid
stateDiagram-v2
    [*] --> Validate: handleRenderVideo()
    Validate --> GenerateText: Validation passed
    Validate --> [*]: Validation failed (toast.warning)
    
    GenerateText --> SynthesizedSpeech: Text generated
    GenerateText --> [*]: User cancels
    
    SynthesizedSpeech --> SegmentVideo: Audio ready (duration > 0)
    SynthesizedSpeech --> Failed: Duration = 0 or undefined
    
    SegmentVideo --> Rendering: Segments computed
    SegmentVideo --> [*]: User cancels
    
    Rendering --> Completed: FFmpeg success
    Rendering --> Failed: FFmpeg error
    
    Completed --> GenerateText: autoBatch enabled
    Completed --> [*]: autoBatch disabled
    
    Failed --> [*]: Error displayed
```

**Sources:** [src/views/Home/index.vue:53-196]()

### Status Transition Management

The orchestrator updates `appStore.renderStatus` at each pipeline stage:

| Stage | RenderStatus Value | Component Method Invoked |
|-------|-------------------|--------------------------|
| Validation | N/A | Configuration checks |
| Stage 1 | `RenderStatus.GenerateText` | `TextGenerateInstance.value?.handleGenerate()` |
| Stage 2 | `RenderStatus.SynthesizedSpeech` | `TtsControlInstance.value?.synthesizedSpeechToFile()` |
| Stage 3 | `RenderStatus.SegmentVideo` | `VideoManageInstance.value?.getVideoSegments()` |
| Stage 4 | `RenderStatus.Rendering` | `window.electron.renderVideo()` |
| Success | `RenderStatus.Completed` | N/A |
| Error | `RenderStatus.Failed` | N/A |
| Cancel | `RenderStatus.None` | N/A |

Each status update enables conditional UI rendering through component `:disabled` props [src/views/Home/index.vue:11-24]().

**Sources:** [src/views/Home/index.vue:106-163]()

### Component Disabling Logic

Components are disabled during their respective execution stages:

```vue
<TextGenerate :disabled="appStore.renderStatus === RenderStatus.GenerateText" />
<VideoManage :disabled="appStore.renderStatus === RenderStatus.SegmentVideo" />
<TtsControl :disabled="appStore.renderStatus === RenderStatus.SynthesizedSpeech" />
```

This prevents user modifications during processing and provides visual feedback through the disabled state.

**Sources:** [src/views/Home/index.vue:11-24]()

---

## Error Handling and User Feedback

The Home view implements comprehensive error handling using toast notifications with custom action components.

### Error Display Pattern

Errors are displayed using the `ActionToastEmbed` component rendered through Vue's `h()` function:

```mermaid
graph LR
    Error["Error Caught"]
    Toast["toast.error()"]
    VNode["h(ActionToastEmbed)"]
    Display["Toast UI"]
    Action["Copy Error Button"]
    Clipboard["navigator.clipboard"]
    
    Error --> Toast
    Toast --> VNode
    VNode --> Display
    Display --> Action
    Action --> Clipboard
    Clipboard --> SuccessToast["toast.success()"]
```

**Sources:** [src/views/Home/index.vue:170-194]()

### Error Information Structure

The error toast displays:

| Field | Source | Example |
|-------|--------|---------|
| `message` | i18n translation key | `t('features.render.errors.failed')` |
| `detail` | `error?.error?.message \|\| error?.message \|\| error` | FFmpeg error output |
| `actionText` | i18n translation key | `t('common.buttons.copyErrorDetail')` |

When the user clicks the action button, the error is serialized to JSON and copied to clipboard [src/views/Home/index.vue:182-190]().

### Cancel Operation Handling

The `handleCancelRender` method terminates the current pipeline stage:

```typescript
const handleCancelRender = () => {
  switch (appStore.renderStatus) {
    case RenderStatus.GenerateText:
      TextGenerateInstance.value?.handleStopGenerate()
      break
    case RenderStatus.Rendering:
      window.ipcRenderer.send('cancel-render-video')
      break
    // Other stages: no-op
  }
  appStore.updateRenderStatus(RenderStatus.None)
  toast.info(t('features.render.info.canceled'))
}
```

Only the text generation and rendering stages support cancellation [src/views/Home/index.vue:197-219]().

**Sources:** [src/views/Home/index.vue:197-219]()

---

## Toast Notification System

The application uses `vue-toastification` for user feedback throughout the interface.

### Toast Configuration

Toast notifications are configured with the following settings:

```typescript
app.use(Toast, {
  position: 'bottom-left',
  pauseOnFocusLoss: false,
  closeOnClick: false,
} as PluginOptions)
```

**Sources:** [src/main.ts:38-42]()

### Toast Usage Pattern

Components access the toast API through the `useToast()` composable:

```typescript
const toast = useToast()

// Success notification
toast.success(t('features.render.success.succeeded'))

// Warning notification
toast.warning(t('features.render.errors.outputFileNameRequired'))

// Info notification
toast.info(t('features.render.info.canceled'))

// Error notification with custom component
toast.error({
  component: {
    render: () => h(ActionToastEmbed, { /* props */ })
  }
})
```

**Sources:** [src/views/Home/index.vue:45-100]()

### ActionToastEmbed Component

This custom component renders error details with a copy action:

```mermaid
graph TB
    ActionToast["ActionToastEmbed Component"]
    
    subgraph "Props"
        Message["message: string"]
        Detail["detail: string"]
        ActionText["actionText: string"]
    end
    
    subgraph "Layout"
        Display["Message + Detail Display"]
        Button["Action Button"]
    end
    
    subgraph "Event"
        Trigger["onActionTrigger()"]
        Copy["Copy to clipboard"]
        Success["Show success toast"]
    end
    
    ActionToast --> Message
    ActionToast --> Detail
    ActionToast --> ActionText
    
    Message --> Display
    Detail --> Display
    ActionText --> Button
    
    Button --> Trigger
    Trigger --> Copy
    Copy --> Success
```

The component is referenced but not defined in the provided files. It is imported from `@/components/ActionToastEmbed.vue` [src/views/Home/index.vue:42]().

**Sources:** [src/views/Home/index.vue:82-98]()

---

## Component Communication Patterns

### Parent-to-Child Method Invocation

The Home view uses template refs to invoke methods on child components:

| Component | Ref Variable | Methods Called |
|-----------|--------------|----------------|
| TextGenerate | `TextGenerateInstance` | `getCurrentOutputText()`, `handleGenerate()`, `clearOutputText()`, `handleStopGenerate()` |
| VideoManage | `VideoManageInstance` | `getVideoSegments({duration})` |
| TtsControl | `TtsControlInstance` | `synthesizedSpeechToFile({text, withCaption})` |
| VideoRender | No ref | Event listeners only |

**Sources:** [src/views/Home/index.vue:50-52](), [src/views/Home/index.vue:108-168]()

### Child-to-Parent Event Emission

The VideoRender component emits events handled by the Home view:

```vue
<VideoRender 
  @render-video="handleRenderVideo" 
  @cancel-render="handleCancelRender" 
/>
```

This pattern allows child components to trigger orchestrator methods without direct coupling.

**Sources:** [src/views/Home/index.vue:25]()

### State-Based Communication

Components read shared state from the Pinia store:

```typescript
const appStore = useAppStore()

// Components react to renderStatus changes
:disabled="appStore.renderStatus === RenderStatus.GenerateText"

// Components access configuration
appStore.renderConfig.outputFileName
appStore.renderConfig.outputPath
appStore.renderConfig.outputSize
```

The store serves as a single source of truth for application state across all components.

**Sources:** [src/views/Home/index.vue:38-65]()

---

## Styling and Layout System

### CSS Architecture

The application uses multiple styling approaches:

| Technology | Purpose | Example |
|------------|---------|---------|
| SCSS | Component-specific styles | [src/layout/default.vue:86-147]() |
| Tailwind CSS (UnoCSS) | Utility classes | `class="w-full h-full flex flex-col"` |
| Vuetify | Material Design components | `<v-menu>`, `<v-list>`, `<v-icon>` |

**Sources:** [src/views/Home/index.vue:7](), [src/layout/default.vue:86-147](), [src/main.ts:11]()

### Window Drag Regions

The frameless window requires careful management of draggable regions:

```scss
.logo {
  -webkit-app-region: drag; // Enables dragging
}

.control-btn {
  // No drag region specified - remains interactive
}
```

The title bar area in Home view includes a drag region with a no-drag mask for controls [src/views/Home/index.vue:3-4]().

**Sources:** [src/layout/default.vue:95-113](), [src/views/Home/index.vue:3-4]()

### Scrollbar Customization

Custom scrollbar styles are defined globally:

```scss
::-webkit-scrollbar {
  width: 10px;
  height: 10px;
  
  &-track {
    background: #f1f1f1;
    border-radius: 10px;
  }
  
  &-thumb {
    background: #9e9e9e;
    border-radius: 10px;
    
    &:hover {
      background: #555;
    }
  }
}
```

**Sources:** [src/assets/base.scss:15-38]()

---

## Global Styles and Fonts

### Typography Configuration

The application uses system font stacks for optimal readability:

```scss
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 
  'Helvetica Neue', Arial, 'Noto Sans', 'Source Han Sans', 'PingFang SC', 
  'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
```

This stack prioritizes platform-native fonts and includes CJK (Chinese, Japanese, Korean) fonts for international support.

**Sources:** [src/assets/base.scss:1-13]()

### Background Gradient

The application background uses a subtle gradient:

```scss
body {
  background: linear-gradient(180deg, #f3f3f3, #ffffff);
}
```

This matches the `backgroundColor: '#F3F3F3'` set in the main process window configuration [electron/main.ts:47]().

**Sources:** [src/assets/base.scss:12](), [electron/main.ts:47]()

---

## Summary Table: Component Responsibilities

| Component | Location | Primary Responsibility | Communication Pattern |
|-----------|----------|------------------------|----------------------|
| `App.vue` | [src/App.vue:1-11]() | Root component with RouterView | N/A |
| `default.vue` | [src/layout/default.vue:1-147]() | Layout, window controls, language selector | IPC for window operations |
| `Home/index.vue` | [src/views/Home/index.vue:1-225]() | Pipeline orchestration, error handling | Template refs, events, store |
| `TextGenerate` | Referenced at [src/views/Home/index.vue:32]() | LLM text generation interface | Method invocation via ref |
| `VideoManage` | Referenced at [src/views/Home/index.vue:33]() | Asset selection and segmentation | Method invocation via ref |
| `TtsControl` | Referenced at [src/views/Home/index.vue:34]() | Speech synthesis control | Method invocation via ref |
| `VideoRender` | Referenced at [src/views/Home/index.vue:35]() | Render trigger UI | Event emission |
| `ActionToastEmbed` | Referenced at [src/views/Home/index.vue:42]() | Custom error toast with actions | VNode rendering |

---

