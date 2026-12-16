<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Layout and Styling System · fetched 2026-11-22 -->

# Layout and Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/frontend/package-lock.json](examples/lennys-memory/frontend/package-lock.json)
- [examples/lennys-memory/frontend/package.json](examples/lennys-memory/frontend/package.json)
- [examples/lennys-memory/frontend/public/favicon.svg](examples/lennys-memory/frontend/public/favicon.svg)
- [examples/lennys-memory/frontend/src/app/layout.tsx](examples/lennys-memory/frontend/src/app/layout.tsx)
- [examples/lennys-memory/frontend/src/app/page.tsx](examples/lennys-memory/frontend/src/app/page.tsx)
- [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx](examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx)
- [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx](examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx)
- [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx](examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx)
- [examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx](examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx)
- [examples/lennys-memory/frontend/src/components/ui/provider.tsx](examples/lennys-memory/frontend/src/components/ui/provider.tsx)
- [examples/lennys-memory/frontend/tsconfig.tsbuildinfo](examples/lennys-memory/frontend/tsconfig.tsbuildinfo)

</details>



This document describes the frontend styling architecture for Lenny's Memory demo application, including the Chakra UI v3 integration, custom typography system, responsive layout components, and Neo4j Labs theme configuration.

For documentation on specific UI visualization components (maps, graphs, cards), see [Visualization Components](4.3.2). For chat interface components, see [Chat Interface](4.3.1).

---

## Purpose and Scope

The layout and styling system provides the visual foundation for the demo application. It consists of:

1. **Chakra UI v3** integration with custom theme.
2. **Typography system** using Neo4j Labs fonts.
3. **Responsive layout components** with mobile/desktop adaptations.
4. **Theme provider** with dark mode support.
5. **Design tokens** for colors, spacing, and typography.
6. **Reusable component patterns** for consistent UI.

Sources: [examples/lennys-memory/frontend/package.json:11-31](), [examples/lennys-memory/frontend/src/components/ui/provider.tsx:1-16]()

---

## Architecture Overview

### Styling Stack Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        Pages["Page Components<br/>(app/page.tsx)"]
        Layout["Layout Components<br/>(AppLayout, Sidebar, Footer)"]
        Containers["Container Components<br/>(ChatContainer, MemoryContextPanel)"]
        UI["UI Components<br/>(Button, Modal, Card)"]
    end
    
    subgraph "Provider Layer"
        Provider["Provider Component<br/>src/components/ui/provider.tsx"]
        ChakraProvider["ChakraProvider<br/>value={neo4jLabsSystem}"]
        ThemeProvider["ThemeProvider<br/>next-themes"]
    end
    
    subgraph "Theme System"
        ThemeConfig["neo4jLabsSystem<br/>src/theme"]
        Tokens["Design Tokens<br/>colors, spacing, typography"]
        Breakpoints["Breakpoints<br/>base, sm, md, lg, xl"]
    end
    
    subgraph "Font System"
        RootLayout["layout.tsx<br/>Font Definitions"]
        Syne["Syne<br/>--font-syne<br/>Headings"]
        PublicSans["Public Sans<br/>--font-public-sans<br/>Body"]
        JetBrains["JetBrains Mono<br/>--font-jetbrains-mono<br/>Code"]
    end
    
    subgraph "External Libraries"
        ChakraUI["@chakra-ui/react<br/>v3.2.0"]
        Emotion["@emotion/react<br/>v11.13.0"]
        NextThemes["next-themes<br/>v0.4.0"]
        ReactIcons["react-icons<br/>v5.3.0"]
    end
    
    Pages --> Layout
    Layout --> Containers
    Containers --> UI
    
    UI --> Provider
    Provider --> ChakraProvider
    Provider --> ThemeProvider
    
    ChakraProvider --> ThemeConfig
    ThemeConfig --> Tokens
    ThemeConfig --> Breakpoints
    
    RootLayout --> Syne
    RootLayout --> PublicSans
    RootLayout --> JetBrains
    
    ChakraProvider --> ChakraUI
    ChakraProvider --> Emotion
    ThemeProvider --> NextThemes
    UI --> ReactIcons
```

Sources: [examples/lennys-memory/frontend/src/components/ui/provider.tsx:1-16](), [examples/lennys-memory/frontend/src/app/layout.tsx:1-50](), [examples/lennys-memory/frontend/package.json:11-32]()

---

## Component Library: Chakra UI v3

The application uses Chakra UI v3 as its component library, which provides a comprehensive set of accessible, composable components with built-in styling utilities.

### Provider Setup

The root provider configures both Chakra UI and theme support:

```typescript
// src/components/ui/provider.tsx
<ChakraProvider value={neo4jLabsSystem}>
  <ThemeProvider attribute="class" disableTransitionOnChange>
    {children}
  </ThemeProvider>
</ChakraProvider>
```

| Provider | Purpose | Configuration |
|----------|---------|---------------|
| `ChakraProvider` | Injects Chakra UI context and theme | `value={neo4jLabsSystem}` - custom theme object [examples/lennys-memory/frontend/src/components/ui/provider.tsx:9-9]() |
| `ThemeProvider` | Handles dark/light mode switching | `attribute="class"` - uses CSS classes for themes [examples/lennys-memory/frontend/src/components/ui/provider.tsx:10-10]() |

The `neo4jLabsSystem` is a custom theme configuration that extends Chakra's default theme with Neo4j Labs branding.

Sources: [examples/lennys-memory/frontend/src/components/ui/provider.tsx:1-16]()

### Chakra UI v3 Features Used

| Feature | Usage in Application | Example Components |
|---------|---------------------|-------------------|
| Layout primitives | `Flex`, `Box`, `Stack`, `HStack`, `SimpleGrid` | `AppLayout`, `Sidebar`, `ChatContainer` |
| Typography | `Text`, `Heading`, `Span` | All text content |
| Form controls | `Button`, `IconButton`, `CloseButton` | Chat input, action buttons |
| Overlay components | `Drawer`, `Portal`, `DialogRoot` | Mobile sidebar, welcome modal |
| Design tokens | `bg.canvas`, `border.subtle`, `fg.muted` | Semantic color references |
| Responsive props | `hideBelow="md"`, `hideFrom="md"` | Mobile/desktop visibility |
| Utility props | `px`, `py`, `gap`, `borderRadius` | Inline styling |

Sources: [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:1-236](), [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:1-110]()

---

## Typography System

### Font Loading and Configuration

The application uses three Google Fonts configured in the root layout:

```typescript
// src/app/layout.tsx
const syne = Syne({ subsets: ["latin"], variable: "--font-syne", display: "swap" });
const publicSans = Public_Sans({ subsets: ["latin"], variable: "--font-public-sans", display: "swap" });
const jetbrainsMono = JetBrains_Mono({ subsets: ["latin"], variable: "--font-jetbrains-mono", display: "swap" });
```

### Typography Hierarchy

```mermaid
graph LR
    subgraph "Font Families"
        Syne["Syne<br/>CSS Var: --font-syne"]
        PublicSans["Public Sans<br/>CSS Var: --font-public-sans"]
        JetBrains["JetBrains Mono<br/>CSS Var: --font-jetbrains-mono"]
    end
    
    subgraph "Usage Contexts"
        Headings["Headings<br/>fontFamily='heading'"]
        Body["Body Text<br/>fontFamily='body'"]
        Code["Code Blocks<br/>fontFamily='mono'"]
        Brand["Brand Text<br/>Lenny's Memory"]
    end
    
    subgraph "Components"
        AppTitle["AppLayout Title<br/>fontFamily='heading'"]
        ModalTitle["WelcomeModal Title<br/>fontFamily='heading'"]
        DefaultText["Default Text<br/>Inherits body"]
        ChatMessages["Chat Messages<br/>Code snippets"]
    end
    
    Syne --> Headings
    PublicSans --> Body
    JetBrains --> Code
    
    Headings --> Brand
    Headings --> AppTitle
    Headings --> ModalTitle
    Body --> DefaultText
    Code --> ChatMessages
```

### Font Application Table

| Font Family | Variable | Primary Use | Example Components | Properties |
|-------------|----------|-------------|-------------------|------------|
| **Syne** | `--font-syne` | Headings, brand text | Logo, modal titles, section headers | `fontFamily="heading"` |
| **Public Sans** | `--font-public-sans` | Body text, UI elements | Paragraphs, buttons, labels | Default/inherited |
| **JetBrains Mono** | `--font-jetbrains-mono` | Code, monospace content | Tool result code blocks, IDs | `fontFamily="mono"` |

The fonts are applied to the `<body>` element via CSS variables:
[examples/lennys-memory/frontend/src/app/layout.tsx:42-44]()

Sources: [examples/lennys-memory/frontend/src/app/layout.tsx:1-50](), [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:145-161]()

---

## Layout Components

### AppLayout Component Hierarchy

```mermaid
graph TB
    AppLayout["AppLayout<br/>Flex container h='100vh'"]
    
    subgraph Desktop["Desktop Sidebar (hideBelow='md')"]
        DesktopSidebar["Box w='280px'<br/>borderRightWidth='1px'"]
        SidebarContent1["Sidebar Component"]
    end
    
    subgraph Mobile["Mobile Drawer (hideFrom='md')"]
        DrawerRoot["Drawer.Root"]
        DrawerBackdrop["Drawer.Backdrop"]
        DrawerPositioner["Drawer.Positioner"]
        DrawerContent["Drawer.Content maxW='280px'"]
        SidebarContent2["Sidebar Component"]
    end
    
    subgraph MainStack["Stack flex='1'"]
        Header["Header Flex h='14'"]
        Content["Content Box flex='1'"]
        Footer["Footer Component"]
    end
    
    subgraph HeaderContent["Header Contents"]
        MobileMenu["Mobile Menu Button<br/>hideFrom='md'"]
        DesktopToggle["Desktop Toggle<br/>hideBelow='md'"]
        Logo["Logo + Title"]
        DesktopActions["Desktop Actions<br/>hideBelow='md'"]
        MobileActions["Mobile Actions<br/>hideFrom='md'"]
    end
    
    AppLayout --> Desktop
    AppLayout --> Mobile
    AppLayout --> MainStack
    
    Desktop --> DesktopSidebar
    DesktopSidebar --> SidebarContent1
    
    Mobile --> DrawerRoot
    DrawerRoot --> DrawerBackdrop
    DrawerRoot --> DrawerPositioner
    DrawerPositioner --> DrawerContent
    DrawerContent --> SidebarContent2
    
    MainStack --> Header
    MainStack --> Content
    MainStack --> Footer
    
    Header --> HeaderContent
    HeaderContent --> MobileMenu
    HeaderContent --> DesktopToggle
    HeaderContent --> Logo
    HeaderContent --> DesktopActions
    HeaderContent --> MobileActions
```

### Responsive Layout Strategy

The `AppLayout` component implements a dual-rendering strategy for mobile and desktop:

| Viewport | Sidebar Implementation | Trigger | State Management |
|----------|----------------------|---------|------------------|
| **Desktop** (`md` and up) | Persistent `Box` container | Toggle button sets `sidebarOpen` state | `useState(true)` [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:49-49]() |
| **Mobile** (below `md`) | `Drawer` overlay | Hamburger menu sets `mobileMenuOpen` state | `useState(false)` [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:50-50]() |

#### Breakpoint Detection

```typescript
const isMobile = useBreakpointValue({ base: true, md: false }) ?? false;
```
[examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:54-54]()

The `?? false` fallback prevents hydration mismatches during server-side rendering.

Sources: [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:32-235]()

---

## Responsive Design System

### Breakpoint Strategy

Chakra UI v3 provides built-in breakpoint utilities used throughout the app:

| Breakpoint | Value | Usage Pattern | Component Examples |
|------------|-------|---------------|-------------------|
| `base` | `0px` | Mobile-first default | `fontSize={{ base: "lg", md: "xl" }}` [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:135-135]() |
| `sm` | `640px` | Small tablets | `hideBelow="sm"` [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:155-155]() |
| `md` | `768px` | Tablets/large phones | Primary mobile/desktop split |
| `lg` | `1024px` | Desktop | `columns={promptColumns}` logic [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:76-76]() |

### Memory Context Panel Adaptation

The `MemoryContextPanel` adapts its visibility and behavior based on the `isMobile` state derived from `useBreakpointValue`:

```typescript
// src/app/page.tsx
<MemoryContextPanel
  isVisible={isMobile ? mobileConfigOpen : true}
  onClose={() => setMobileConfigOpen(false)}
/>
```
[examples/lennys-memory/frontend/src/app/page.tsx:63-66]()

On mobile, it is hidden by default and toggled via a Floating Action Button (FAB) using the `LuBot` icon [examples/lennys-memory/frontend/src/app/page.tsx:69-83]().

Sources: [examples/lennys-memory/frontend/src/app/page.tsx:1-87](), [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:181-193]()

---

## Color System and Design Tokens

### Semantic Token Architecture

The application uses semantic tokens that adapt to light/dark modes:

| Token Category | Example Tokens | Usage |
|----------------|----------------|-------|
| **Backgrounds** | `bg.canvas`, `bg.panel`, `bg.muted` | Container backgrounds |
| **Foregrounds** | `fg.default`, `fg.muted` | Text colors |
| **Borders** | `border.subtle`, `border.emphasized` | Dividers, outlines |
| **Brand Colors** | `brand.500`, `brand.subtle` | Primary actions, accents |

### Memory Type Color Coding

Memory types are differentiated visually in the `WelcomeModal` and `MemoryContextPanel`:

| Memory Type | Background Token | Foreground Token | Icon |
|-------------|-----------------|------------------|------|
| **Short-Term** | `green.subtle` | `green.fg` | `LuMessageSquare` |
| **Long-Term** | `amber.subtle` | `amber.fg` | `LuDatabase` |
| **Reasoning** | `purple.subtle` | `purple.fg` | `LuSparkles` |

Sources: [examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx:138-200](), [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:57-64]()

---

## Component Patterns

### Modal Component Pattern

The `WelcomeModal` demonstrates the standard modal pattern using `DialogRoot`:

```typescript
<DialogRoot open={isOpen} onOpenChange={(e) => !e.open && handleClose()}>
  <Portal>
    <DialogBackdrop />
    <DialogPositioner>
      <DialogContent maxW={{ base: "95vw", sm: "500px" }}>
        <DialogHeader>
          <DialogTitle>...</DialogTitle>
          <DialogCloseTrigger asChild>
            <CloseButton size="sm" />
          </DialogCloseTrigger>
        </DialogHeader>
        <DialogBody>...</DialogBody>
      </DialogContent>
    </DialogPositioner>
  </Portal>
</DialogRoot>
```
[examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx:103-122]()

### Quick Start Sidebar Pattern

The `Sidebar` component manages conversation history and quick start suggestions:

```typescript
// src/components/layout/Sidebar.tsx
<Stack flex="1" gap="1" overflowY="auto">
  {isLoading ? (
    <Skeleton height="60px" borderRadius="md" />
  ) : (
    suggestions.map((suggestion) => (
      <Box key={suggestion.id} onClick={() => handleSelectSuggestion(suggestion)}>
        <Text fontSize="sm">{suggestion.firstMessage}</Text>
      </Box>
    ))
  )}
</Stack>
```
[examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:89-124]()

Sources: [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:1-230](), [examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx:102-275]()

---

## Branding and Assets

### Favicon Design

The application uses a custom SVG favicon with Neo4j Labs branding:

| Element | Description | Color |
|---------|-------------|-------|
| **Background** | Circular gradient | `#4F46E5` to `#7C3AED` |
| **Graph edges** | Connection lines | `rgba(255,255,255,0.4)` |
| **Graph nodes** | Nodes in graph | White and light indigo (`#A5B4FC`) |
| **Center node** | Memory brain node | White with stroke |

Sources: [examples/lennys-memory/frontend/public/favicon.svg:1-23](), [examples/lennys-memory/frontend/src/app/layout.tsx:26-33]()

---

## Summary

The layout and styling system provides a robust foundation for the Lenny's Memory frontend:

1. **Chakra UI v3** provides accessible components and design tokens.
2. **Custom typography** using Neo4j Labs fonts (Syne, Public Sans, JetBrains Mono).
3. **Responsive layout** with dual mobile/desktop sidebar and drawer implementations.
4. **Semantic tokens** enable consistent theming with dark mode support.
5. **Branding consistency** through custom SVG assets and color palettes.

Sources: [examples/lennys-memory/frontend/src/app/layout.tsx:1-50](), [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:1-236](), [examples/lennys-memory/frontend/src/components/ui/provider.tsx:1-16]()

---

