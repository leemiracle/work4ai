<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/skills · extra page Flutter Development Skill · fetched 2026-11-19 -->

# Flutter Development Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/flutter-dev/SKILL.md](skills/flutter-dev/SKILL.md)
- [skills/flutter-dev/references/animations.md](skills/flutter-dev/references/animations.md)
- [skills/flutter-dev/references/bloc-state.md](skills/flutter-dev/references/bloc-state.md)
- [skills/flutter-dev/references/forms.md](skills/flutter-dev/references/forms.md)
- [skills/flutter-dev/references/gorouter-navigation.md](skills/flutter-dev/references/gorouter-navigation.md)
- [skills/flutter-dev/references/localization.md](skills/flutter-dev/references/localization.md)
- [skills/flutter-dev/references/networking.md](skills/flutter-dev/references/networking.md)
- [skills/flutter-dev/references/performance.md](skills/flutter-dev/references/performance.md)
- [skills/flutter-dev/references/platform-specific.md](skills/flutter-dev/references/platform-specific.md)
- [skills/flutter-dev/references/project-structure.md](skills/flutter-dev/references/project-structure.md)
- [skills/flutter-dev/references/riverpod-state.md](skills/flutter-dev/references/riverpod-state.md)
- [skills/flutter-dev/references/testing.md](skills/flutter-dev/references/testing.md)
- [skills/flutter-dev/references/widget-patterns.md](skills/flutter-dev/references/widget-patterns.md)

</details>



The `flutter-dev` skill provides a comprehensive guide for building high-performance, cross-platform applications using **Flutter 3** and **Dart**. It covers architectural patterns, state management with Riverpod and Bloc, advanced navigation via GoRouter, and deep platform integrations.

## Core Principles & Architecture

The skill emphasizes a feature-based directory structure to ensure scalability and maintainability. This architecture separates concerns into data, domain, and presentation layers [skills/flutter-dev/references/project-structure.md:7-68]().

### Feature-Based Layering
| Layer | Responsibility |
|-------|----------------|
| **data/** | API calls (Dio), local storage (Hive/SharedPreferences), DTOs, and repository implementations [skills/flutter-dev/references/project-structure.md:74-74](). |
| **domain/** | Pure business logic, entities, abstract repository definitions, and use cases [skills/flutter-dev/references/project-structure.md:75-75](). |
| **presentation/** | UI components, screens, and view-specific logic [skills/flutter-dev/references/project-structure.md:76-76](). |
| **providers/blocs** | State management entities (Riverpod Providers or Bloc/Cubit) [skills/flutter-dev/references/project-structure.md:77-77](). |

### Natural Language to Code Entity Mapping: Application Bootstrap
The following diagram maps the conceptual "App Startup" to specific code entities defined in the skill.

**Diagram: Flutter App Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Entry Point"]
        B["Service Initialization"]
        C["App Root"]
    end

    subgraph "Code Entity Space"
        A1["main.dart: main()"]
        B1["WidgetsFlutterBinding.ensureInitialized()"]
        B2["Hive.initFlutter()"]
        C1["ProviderScope"]
        C2["class MyApp extends ConsumerWidget"]
        D1["MaterialApp.router"]
    end

    A --> A1
    B --> B1
    B --> B2
    C --> C1
    C1 --> C2
    C2 --> D1
```
Sources: [skills/flutter-dev/references/project-structure.md:143-183]()

---

## State Management

The skill supports two primary patterns: **Riverpod** for dependency injection and reactive state, and **Bloc/Cubit** for event-driven workflows.

### Riverpod (Reactive Pattern)
Riverpod 2.0 utilizes `Notifier` and `AsyncNotifier` for complex state logic [skills/flutter-dev/references/riverpod-state.md:42-95]().
*   **Selective Rebuilds**: Use `ref.watch(provider.select((s) => s.value))` to minimize widget rebuilds [skills/flutter-dev/references/riverpod-state.md:127-143]().
*   **Async Handling**: The `.when()` method is used to handle `data`, `loading`, and `error` states natively [skills/flutter-dev/references/riverpod-state.md:148-165]().

### Bloc (Event-Driven Pattern)
Bloc is recommended for complex business logic with explicit transitions [skills/flutter-dev/references/bloc-state.md:7-19]().
*   **BlocBuilder**: Rebuilds UI based on state changes [skills/flutter-dev/references/bloc-state.md:125-142]().
*   **BlocListener**: Handles side effects like navigation or snackbars [skills/flutter-dev/references/bloc-state.md:146-161]().

**Diagram: State Management Workflow (Bloc)**
```mermaid
sequenceDiagram
    participant UI as "Widget (CounterScreen)"
    participant B as "CounterBloc"
    participant S as "CounterState"

    UI->>B: add(CounterIncremented())
    Note right of B: _onIncremented(...)
    B->>S: emit(state.copyWith(value: new))
    S-->>UI: BlocBuilder triggers rebuild
```
Sources: [skills/flutter-dev/references/bloc-state.md:80-98](), [skills/flutter-dev/references/bloc-state.md:125-142]()

---

## Navigation & Routing

Navigation is handled by `GoRouter`, supporting declarative routing, deep linking, and sub-routes [skills/flutter-dev/references/gorouter-navigation.md:1-5]().

*   **Guards**: Redirect logic handles authentication at the router level [skills/flutter-dev/references/gorouter-navigation.md:13-24]().
*   **ShellRoute**: Used for persistent UI elements like Bottom Navigation Bars [skills/flutter-dev/references/gorouter-navigation.md:108-131]().
*   **Methods**: Use `context.go()` for stack replacement and `context.push()` to add to the stack [skills/flutter-dev/references/gorouter-navigation.md:71-93]().

---

## Performance Optimization

High performance is achieved through efficient widget builds and offloading heavy tasks.

| Technique | Implementation |
|-----------|----------------|
| **Rebuild Prevention** | Use `const` constructors for all static widgets [skills/flutter-dev/references/performance.md:25-43](). |
| **Repaint Isolation** | Wrap complex animations or frequently updating widgets in a `RepaintBoundary` [skills/flutter-dev/references/performance.md:120-137](). |
| **Lazy Loading** | Use `ListView.builder` for large datasets to only render visible items [skills/flutter-dev/references/performance.md:147-156](). |
| **Heavy Logic** | Offload CPU-intensive tasks to an isolate using the `compute()` function [skills/flutter-dev/references/performance.md:198-202](). |

Sources: [skills/flutter-dev/SKILL.md:37-47](), [skills/flutter-dev/references/performance.md:1-212]()

---

## Animations

Flutter provides two primary animation systems:

1.  **Implicit Animations**: Simple property changes using widgets like `AnimatedContainer` or `AnimatedOpacity` [skills/flutter-dev/references/animations.md:5-55]().
2.  **Explicit Animations**: Controlled transitions using `AnimationController` and `AnimatedBuilder` [skills/flutter-dev/references/animations.md:79-142]().

### Staggered Animations
Animations can be staggered by using `Interval` curves within a single `AnimationController` to trigger sequential effects [skills/flutter-dev/references/animations.md:176-240]().

---

## Platform Integration

The skill provides patterns for detecting platforms and implementing adaptive UI or native communication.

*   **Adaptive Widgets**: Implementation of buttons and dialogs that switch between `Material` (Android) and `Cupertino` (iOS) based on `Platform.isIOS` [skills/flutter-dev/references/platform-specific.md:22-100]().
*   **Method Channels**: Communication with native Swift (iOS) or Kotlin (Android) code via `MethodChannel` [skills/flutter-dev/references/platform-specific.md:141-245]().

---

## Testing Strategies

A multi-tiered testing strategy ensures application stability [skills/flutter-dev/references/testing.md:1-12]().

| Test Type | Tooling | Scope |
|-----------|---------|-------|
| **Unit** | `test` package | Business logic and validators [skills/flutter-dev/references/testing.md:195-229](). |
| **Widget** | `tester.pumpWidget` | Component-level UI testing [skills/flutter-dev/references/testing.md:15-38](). |
| **Bloc** | `bloc_test` | State transition verification [skills/flutter-dev/references/testing.md:146-191](). |
| **Mocking** | `mocktail` | Dependency stubbing for isolated tests [skills/flutter-dev/references/testing.md:233-266](). |

Sources: [skills/flutter-dev/SKILL.md:103-108](), [skills/flutter-dev/references/testing.md:1-272]()

---

