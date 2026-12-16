<!-- source: DeepWiki mcp.deepwiki.com · repo PatrickJS/awesome-cursorrules · page 4 Mobile Development Rules · fetched 2026-11-19 -->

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

