<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 7 react-native-skills Skill · fetched 2026-11-19 -->

# react-native-skills Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/SKILL.md](skills/composition-patterns/SKILL.md)
- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/SKILL.md](skills/react-native-skills/SKILL.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)

</details>



This page documents the `react-native-skills` skill: what it covers, when it activates, how its rules are organized, and where each rule lives on disk. For documentation on the build pipeline that compiles individual rule files into `AGENTS.md`, see [Build System and Test Generation](#4.10). For information on a related skill that covers React component composition patterns, see [composition-patterns Skill](#8).

---

## Purpose and Scope

`react-native-skills` is a compiled instructional skill that provides 35+ performance and best-practice rules for React Native and Expo applications. Rules cover areas from crash-prevention rendering patterns (CRITICAL) to low-impact configuration hints (LOW). The skill is loaded into an agent's context when it detects tasks related to React Native, Expo, mobile performance, or native platform APIs. The compiled rule document is `AGENTS.md`; individual source rules live in `rules/`.

---

## Skill Activation

The skill is defined in [skills/react-native-skills/SKILL.md:1-12]() with the name `vercel-react-native-skills`. Its `description` field is used by the agent framework for trigger matching.

**Trigger conditions** ([skills/react-native-skills/SKILL.md:24-29]()):

- Building React Native or Expo apps
- Optimizing list and scroll performance
- Implementing animations with Reanimated
- Working with images and media
- Configuring native modules or fonts
- Structuring monorepo projects with native dependencies

---

## Directory Structure

**Diagram: File layout of `react-native-skills`**

```mermaid
graph TD
    RNS["skills/react-native-skills/"]
    RNS --> SKILL["SKILL.md\n(name, description, trigger conditions,\nquick-reference index)"]
    RNS --> AGENTS["AGENTS.md\n(compiled output — all rules inline)"]
    RNS --> META["metadata.json\n(version 1.0.0, abstract)"]
    RNS --> RULES["rules/"]
    RULES --> SECTIONS["_sections.md\n(section titles and impacts)"]
    RULES --> TEMPLATE["_template.md\n(rule authoring template)"]
    RULES --> RENDERING1["rendering-no-falsy-and.md"]
    RULES --> RENDERING2["rendering-text-in-text-component.md"]
    RULES --> LIST1["list-performance-virtualize.md"]
    RULES --> LIST2["list-performance-inline-objects.md"]
    RULES --> LIST3["list-performance-callbacks.md"]
    RULES --> LISTDOT["... 5 more list-performance-*.md"]
    RULES --> ANIM1["animation-gpu-properties.md"]
    RULES --> ANIM2["animation-gesture-detector-press.md"]
    RULES --> ANIM3["animation-derived-value.md"]
    RULES --> SCROLL["scroll-position-no-state.md"]
    RULES --> NAV["navigation-native-navigators.md"]
    RULES --> STATE["react-state-*.md\nstate-ground-truth.md"]
    RULES --> COMPILER["react-compiler-*.md"]
    RULES --> UI["ui-*.md\n(9 rules)"]
    RULES --> DESIGN["design-system-compound-components.md"]
    RULES --> MONO["monorepo-*.md"]
    RULES --> MISC["imports-design-system-folder.md\njs-hoist-intl.md\nfonts-config-plugin.md"]
```

Sources: [skills/react-native-skills/SKILL.md:1-122](), [skills/react-native-skills/AGENTS.md:21-73]()

---

## Rule Categories

`AGENTS.md` is organized into 14 numbered sections. The `SKILL.md` quick-reference groups them into 8 priority tiers. The table below reconciles both views.

| Section | Category | Priority | Rule Count | File Prefix |
|---------|----------|----------|------------|-------------|
| 1 | Core Rendering | CRITICAL | 2 | `rendering-` |
| 2 | List Performance | HIGH | 8 | `list-performance-` |
| 3 | Animation | HIGH | 3 | `animation-` |
| 4 | Scroll Performance | HIGH | 1 | `scroll-` |
| 5 | Navigation | HIGH | 1 | `navigation-` |
| 6 | React State | MEDIUM | 3 | `react-state-` |
| 7 | State Architecture | MEDIUM | 1 | `state-` |
| 8 | React Compiler | MEDIUM | 2 | `react-compiler-` |
| 9 | User Interface | MEDIUM | 9 | `ui-` |
| 10 | Design System | MEDIUM | 1 | `design-system-` |
| 11 | Monorepo | LOW | 2 | `monorepo-` |
| 12 | Third-Party Dependencies | LOW | 1 | `imports-` |
| 13 | JavaScript | LOW | 1 | `js-` |
| 14 | Fonts | LOW | 1 | `fonts-` |

Sources: [skills/react-native-skills/AGENTS.md:22-73](), [skills/react-native-skills/SKILL.md:33-102]()

---

## Rule Map: Filename to Compiled Section

**Diagram: Rule file → section mapping (code entities)**

```mermaid
graph LR
    subgraph "Section 1: Core Rendering (CRITICAL)"
        RNF["rendering-no-falsy-and.md"] --> R11["1.1 Never Use && with Falsy Values"]
        RTT["rendering-text-in-text-component.md"] --> R12["1.2 Wrap Strings in Text Components"]
    end

    subgraph "Section 2: List Performance (HIGH)"
        LPV["list-performance-virtualize.md"] --> R26["2.6 Use a List Virtualizer"]
        LPF["list-performance-function-references.md"] --> R24["2.4 Stable Object References"]
        LPC["list-performance-callbacks.md"] --> R22["2.2 Hoist Callbacks"]
        LPI["list-performance-inline-objects.md"] --> R21["2.1 Avoid Inline Objects"]
        LPM["list-performance-item-memo.md"] --> R25["2.5 Pass Primitives for Memoization"]
        LPE["list-performance-item-expensive.md"] --> R23["2.3 Keep Items Lightweight"]
        LPIM["list-performance-images.md"] --> R27["2.7 Compressed Images"]
        LPIT["list-performance-item-types.md"] --> R28["2.8 Item Types for Heterogeneous Lists"]
    end

    subgraph "Section 3-5: Animation & Navigation (HIGH)"
        AGP["animation-gpu-properties.md"] --> R31["3.1 Animate Transform/Opacity"]
        ADV["animation-derived-value.md"] --> R32["3.2 useDerivedValue over useAnimatedReaction"]
        AGD["animation-gesture-detector-press.md"] --> R33["3.3 GestureDetector for Press States"]
        SPS["scroll-position-no-state.md"] --> R41["4.1 Never Track Scroll in useState"]
        NNN["navigation-native-navigators.md"] --> R51["5.1 Use Native Navigators"]
    end

    subgraph "Section 6-8: State & Compiler (MEDIUM)"
        RSD["react-state-dispatcher.md"] --> R63["6.3 Functional setState"]
        RSF["react-state-fallback.md"] --> R62["6.2 Fallback State Pattern"]
        RSM["react-state-minimize.md"] --> R61["6.1 Minimize State Variables"]
        SGT["state-ground-truth.md"] --> R71["7.1 State as Ground Truth"]
        RCD["react-compiler-destructure-functions.md"] --> R81["8.1 Destructure Functions Early"]
        RCR["react-compiler-reanimated-shared-values.md"] --> R82["8.2 Use .get()/.set()"]
    end
```

Sources: [skills/react-native-skills/SKILL.md:46-102](), [skills/react-native-skills/AGENTS.md:22-73]()

---

## CRITICAL Rules: Core Rendering

These rules prevent hard runtime crashes and must be addressed before any performance work.

**Diagram: Rule 1.1 — Falsy `&&` guard pattern**

```mermaid
flowchart LR
    subgraph "Incorrect (crash risk)"
        A["count && \n<Text>{count}</Text>"]
        A -->|"count === 0"| B["React Native renders 0\nas text node → crash"]
    end
    subgraph "Correct patterns"
        C["count > 0 ?\n<Text/> : null\n(ternary)"]
        D["!!count &&\n<Text/>\n(boolean coercion)"]
        E["if (!count)\nreturn null\n(early return)"]
    end
```

| Rule | File | Crash Scenario |
|------|------|----------------|
| 1.1 Never Use `&&` with Falsy Values | `rendering-no-falsy-and.md` | `count === 0` or `name === ""` renders bare text node outside `<Text>` |
| 1.2 Wrap Strings in Text Components | `rendering-text-in-text-component.md` | String literal as direct child of `<View>` throws immediately |

Both rules are enforced by the lint rule `react/jsx-no-leaked-render`. See [skills/react-native-skills/AGENTS.md:83-156]().

---

## HIGH Priority Rules

### List Performance (Section 2)

List rules address the most common source of scroll jank. The recommended virtualizers include `LegendList` (`@legendapp/list`) and `FlashList` (`@shopify/flash-list`).

| Rule ID | Rule | Key API |
|---------|------|---------|
| 2.1 | Avoid Inline Objects in `renderItem` | `memo()`, `StyleSheet.create` |
| 2.2 | Hoist Callbacks to Root | `useCallback` |
| 2.3 | Keep List Items Lightweight | Avoid heavy logic in `renderItem` |
| 2.4 | Stable Object References | Avoid inline `.map()` or `.filter()` in props |
| 2.5 | Pass Primitives for Memoization | `memo()` shallow comparison |
| 2.6 | Use a List Virtualizer | `LegendList`, `FlashList` |
| 2.7 | Compressed Images in Lists | `expo-image` |
| 2.8 | Item Types for Heterogeneous Lists | `getItemType`, `recycleItems` |

Rule 2.8 highlights that when a list has different layouts (messages, images, headers), using `getItemType` allows the list to recycle items into separate pools, preventing layout thrashing. See [skills/react-native-skills/rules/list-performance-item-types.md:8-69]().

### Animation (Section 3)

All animation rules assume `react-native-reanimated` and `react-native-gesture-handler`.

| Rule | Incorrect API | Correct API |
|------|--------------|-------------|
| 3.1 GPU Properties | `width`, `height`, `top` (layout) | `transform`, `opacity` |
| 3.2 Derived Values | `useAnimatedReaction` for derivation | `useDerivedValue` |
| 3.3 Press Animations | `Pressable` style callback | `GestureDetector` + Reanimated |

For details, see [Animation and Scroll Performance](#7.3).

### Navigation (Section 5)

Always use native navigators for platform-appropriate UI and performance.

| Category | Incorrect (JS-based) | Correct (Native) |
|-----------|---------|---------|
| Stacks | `@react-navigation/stack` | `@react-navigation/native-stack` |
| Tabs | `@react-navigation/bottom-tabs` | `react-native-bottom-tabs` |
| Headers | Custom `header` components | Native options (`headerLargeTitleEnabled`) |

For details, see [Navigation](#7.4).

---

## MEDIUM Priority Rules

### React State (Section 6) and State Architecture (Section 7)

**Diagram: State pattern relationships**

```mermaid
graph TD
    subgraph "react-state-minimize.md (6.1)"
        A["Redundant useState\n+ useEffect sync"] -->|"Replace with"| B["Derive during render\nconst total = items.reduce(...)"]
    end
    subgraph "react-state-fallback.md (6.2)"
        C["useState(defaultEnabled)\nstale if prop changes"] -->|"Replace with"| D["useState(undefined)\nconst val = _val ?? fallbackProp"]
    end
    subgraph "react-state-dispatcher.md (6.3)"
        E["setCount(count + 1)\nstale closure risk"] -->|"Replace with"| F["setCount(prev => prev + 1)\nfunctional updater"]
    end
    subgraph "state-ground-truth.md (7.1)"
        G["useSharedValue scale\nstores visual output"] -->|"Replace with"| H["useSharedValue pressed\ninterpolate to scale"]
    end
```

Sources: [skills/react-native-skills/AGENTS.md:43-48](), [skills/react-native-skills/SKILL.md:79-82]()

### React Compiler (Section 8)

Two rules ensure compatibility with the React Compiler's automatic memoization:
- **8.1 Destructure Functions Early**: Destructure callback props at the top of the render function.
- **8.2 Use `.get()` / `.set()`**: Use `sharedValue.get()` and `sharedValue.set()` instead of the `.value` property for Reanimated shared values.

For details, see [State Management and React Compiler](#7.5).

### User Interface (Section 9)

| Rule | File | Replaces |
|------|------|---------|
| 9.1 Measuring Views | `ui-measure-views.md` | `measure()` → `onLayout` |
| 9.2 Modern Styling | `ui-styling.md` | Legacy `StyleSheet` → `gap`, `boxShadow` |
| 9.5 `expo-image` | `ui-expo-image.md` | RN `Image` → `expo-image` |
| 9.7 Native Menus | `ui-menus.md` | Custom dropdowns → Native context menus |
| 9.9 Pressable | `ui-pressable.md` | `TouchableOpacity` → `Pressable` |

For details, see [UI Patterns](#7.6).

---

## LOW Priority Rules

| Section | Rule | File |
|---------|------|------|
| 11 Monorepo | Install native deps in app directory | `monorepo-native-deps-in-app.md` |
| 11 Monorepo | Single dependency versions | `monorepo-single-dependency-versions.md` |
| 13 JavaScript | Hoist `Intl` formatter creation | `js-hoist-intl.md` |
| 14 Fonts | Load fonts natively at build time | `fonts-config-plugin.md` |

Sources: [skills/react-native-skills/AGENTS.md:64-73](), [skills/react-native-skills/SKILL.md:92-102]()

---

## Sub-Pages

Detailed per-category rule documentation is split across the following pages:

| Page | Coverage |
|------|----------|
| [Skill Overview and Rule Categories](#7.1) | Activation conditions, priority levels, and full category list. |
| [Core Rendering and List Performance](#7.2) | CRITICAL crash prevention and HIGH list optimization rules. |
| [Animation and Scroll Performance](#7.3) | Reanimated best practices and scroll state management. |
| [Navigation](#7.4) | Native navigators, Expo Router, and native header configuration. |
| [State Management and React Compiler](#7.5) | State derivation patterns and React Compiler compatibility. |
| [UI Patterns](#7.6) | Modern styling, native components (modals, menus), and configuration. |

---

