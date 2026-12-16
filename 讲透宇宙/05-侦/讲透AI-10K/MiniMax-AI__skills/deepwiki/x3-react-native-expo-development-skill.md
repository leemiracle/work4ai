<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/skills · extra page React Native & Expo Development Skill · fetched 2026-11-19 -->

# React Native & Expo Development Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-native-dev/SKILL.md](skills/react-native-dev/SKILL.md)
- [skills/react-native-dev/references/animations.md](skills/react-native-dev/references/animations.md)
- [skills/react-native-dev/references/components.md](skills/react-native-dev/references/components.md)
- [skills/react-native-dev/references/engineering.md](skills/react-native-dev/references/engineering.md)
- [skills/react-native-dev/references/forms.md](skills/react-native-dev/references/forms.md)
- [skills/react-native-dev/references/native-capabilities.md](skills/react-native-dev/references/native-capabilities.md)
- [skills/react-native-dev/references/navigation.md](skills/react-native-dev/references/navigation.md)
- [skills/react-native-dev/references/networking.md](skills/react-native-dev/references/networking.md)
- [skills/react-native-dev/references/performance.md](skills/react-native-dev/references/performance.md)
- [skills/react-native-dev/references/state-management.md](skills/react-native-dev/references/state-management.md)
- [skills/react-native-dev/references/styling.md](skills/react-native-dev/references/styling.md)
- [skills/react-native-dev/references/testing.md](skills/react-native-dev/references/testing.md)

</details>



The `react-native-dev` skill provides a comprehensive framework for building production-ready mobile applications using React Native and the Expo ecosystem. It emphasizes high-performance UI patterns, file-based navigation via Expo Router, and robust state management while adhering to modern engineering standards like EAS (Expo Application Services) and the New Architecture.

## Core Technology Stack

The skill mandates specific library choices to ensure performance and maintainability:

| Category | Recommended Tool | Rationale |
| :--- | :--- | :--- |
| **Navigation** | `Expo Router` | File-based routing, deep linking, and native stack integration [skills/react-native-dev/references/navigation.md:1-5]() |
| **Animations** | `Reanimated 3` | GPU-composited animations via UI-thread worklets [skills/react-native-dev/references/animations.md:7-10]() |
| **Lists** | `FlashList` | View recycling for high-performance long lists [skills/react-native-dev/SKILL.md:46-46]() |
| **Images** | `expo-image` | Advanced caching, WebP support, and BlurHash placeholders [skills/react-native-dev/references/components.md:10-18]() |
| **State** | `Zustand` / `React Query` | Minimal boilerplate and powerful server-state synchronization [skills/react-native-dev/references/state-management.md:7-13]() |

**Sources:** [skills/react-native-dev/SKILL.md:42-56](), [skills/react-native-dev/references/navigation.md:1-5](), [skills/react-native-dev/references/animations.md:1-10]()

## Navigation & Project Structure

The codebase follows a strict directory convention centered around the `app/` directory for routing and `components/` for UI primitives.

### Directory Layout & Routing
Expo Router maps the filesystem to app routes. Groups (folders in parentheses) allow organizing code without affecting the URL/route structure.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Home Screen"]
    B["User Profile"]
    C["Authentication"]
    D["API Endpoints"]
  end

  subgraph "Code Entity Space (app/)"
    A --> E["app/(tabs)/home.tsx"]
    B --> F["app/user/[id].tsx"]
    C --> G["app/(auth)/login.tsx"]
    D --> H["app/api/users+api.ts"]
    I["app/_layout.tsx"] -- "Provides" --> J["Root Stack"]
    K["app/(tabs)/_layout.tsx"] -- "Provides" --> L["Tab Navigator"]
  end
```

**Sources:** [skills/react-native-dev/references/engineering.md:9-45](), [skills/react-native-dev/references/navigation.md:7-27]()

## Animation System (Reanimated 3)

The animation system relies on **Shared Values** and **Worklets** to execute animations on the UI thread, bypassing the asynchronous JS bridge for 60fps performance.

### Implementation Patterns
- **Rule of Thumb**: Only animate `transform` and `opacity` to avoid layout recalculation [skills/react-native-dev/references/animations.md:7-7]().
- **Worklets**: Use the `"worklet"` directive for functions running on the UI thread [skills/react-native-dev/references/performance.md:193-196]().

### Animation Data Flow
The following diagram illustrates how a gesture interacts with a shared value to drive UI updates.

```mermaid
sequenceDiagram
    participant U as User (Touch)
    participant G as GestureDetector
    participant W as UI Worklet (onUpdate)
    participant S as SharedValue (offsetX)
    participant V as Animated.View (Style)

    U->>G: "Pan Gesture"
    G->>W: "Execute Worklet"
    W->>S: "Update .value" [skills/react-native-dev/references/animations.md:148-151]()
    S-->>V: "Re-composite (GPU)" [skills/react-native-dev/references/animations.md:157-159]()
```

**Sources:** [skills/react-native-dev/references/animations.md:71-107](), [skills/react-native-dev/references/animations.md:137-164]()

## State Management & Networking

The skill differentiates between **Client State** (UI toggles, navigation) and **Server State** (API data).

### Server State Pattern (React Query)
`React Query` is used for fetching, caching, and optimistic updates.
- **Provider Setup**: The `QueryClientProvider` wraps the root layout [skills/react-native-dev/references/networking.md:39-52]().
- **Optimistic Updates**: On mutation, the cache is manually updated via `qc.setQueryData` before the server responds [skills/react-native-dev/references/networking.md:95-108]().

### Client State Pattern (Zustand)
`Zustand` provides a store-based approach for shared app state like authentication or settings.
- **Persistence**: Integration with `AsyncStorage` via the `persist` middleware [skills/react-native-dev/references/state-management.md:57-70]().
- **Selectors**: Components should use selectors (e.g., `useStore(s => s.user)`) to prevent unnecessary re-renders [skills/react-native-dev/references/state-management.md:174-176]().

**Sources:** [skills/react-native-dev/references/networking.md:34-108](), [skills/react-native-dev/references/state-management.md:38-98]()

## Performance & Engineering Standards

### FlashList Implementation
For lists exceeding 20 items, `FlashList` must be used with a `memo`ized item component to ensure smooth scrolling [skills/react-native-dev/SKILL.md:134-134]().

```tsx
// components/shared/PostCard.tsx
const Item = memo(({ title }) => (
  <View><Text>{title}</Text></View>
));

// app/(tabs)/home.tsx
<FlashList
  data={items}
  renderItem={({ item }) => <Item title={item.title} />}
  estimatedItemSize={80} // Critical for performance
/>
```
**Sources:** [skills/react-native-dev/references/components.md:22-36](), [skills/react-native-dev/references/performance.md:15-41]()

### Engineering Checklist
- **Path Aliases**: Use `@/components/*` instead of relative paths via `tsconfig.json` [skills/react-native-dev/references/engineering.md:69-95]().
- **Environment Variables**: Prefix client-side variables with `EXPO_PUBLIC_` [skills/react-native-dev/references/networking.md:181-184]().
- **Native Capabilities**: Use `useCameraPermissions` and other Expo hooks for permission handling [skills/react-native-dev/references/native-capabilities.md:5-21]().
- **EAS Build**: Use `eas.json` to manage build profiles (development, preview, production) [skills/react-native-dev/references/engineering.md:40-40]().

**Sources:** [skills/react-native-dev/SKILL.md:127-142](), [skills/react-native-dev/references/engineering.md:1-45](), [skills/react-native-dev/references/native-capabilities.md:1-32]()

---

