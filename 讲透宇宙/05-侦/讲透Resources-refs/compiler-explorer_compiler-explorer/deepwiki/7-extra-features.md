<!-- source: DeepWiki mcp.deepwiki.com · repo compiler-explorer/compiler-explorer · page 7 Extra Features · fetched 2026-11-16 -->

# Extra Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/config/pascal.defaults.properties](etc/config/pascal.defaults.properties)
- [etc/config/sponsors.yaml](etc/config/sponsors.yaml)
- [lib/sponsors.interfaces.ts](lib/sponsors.interfaces.ts)
- [lib/sponsors.ts](lib/sponsors.ts)
- [test/properties-test.ts](test/properties-test.ts)
- [test/sponsors-test.ts](test/sponsors-test.ts)
- [views/bits/icons.pug](views/bits/icons.pug)
- [views/bits/sponsors-content.pug](views/bits/sponsors-content.pug)
- [views/bits/sponsors.pug](views/bits/sponsors.pug)
- [views/sponsor-icons.pug](views/sponsor-icons.pug)

</details>



This document covers additional features in Compiler Explorer that extend beyond the core compilation functionality. These features enhance the user experience but operate separately from the main compilation pipeline. For information about the core compilation pipeline, see [Compilation Pipeline](#3).

## Sponsor System

The Sponsor System manages the display of sponsor information throughout Compiler Explorer. It handles how sponsors are configured, categorized, and presented to users, including the rotation of sponsor icons in the site header.

```mermaid
flowchart TD
    subgraph "Configuration"
        SponsorsYAML["sponsors.yaml"]
    end
    
    subgraph "Processing"
        Parser["loadSponsorsFromString()"]
        SponsorsImpl["SponsorsImpl Class"]
        IconRotation["makeIconSets()"]
    end
    
    subgraph "Display"
        Templates["PUG Templates"]
        Header["Site Header Icons"]
        SponsorsPage["Sponsors Page"]
    end
    
    SponsorsYAML --> Parser
    Parser --> SponsorsImpl
    SponsorsImpl --> IconRotation
    SponsorsImpl --> Templates
    Templates --> Header
    Templates --> SponsorsPage
```

Sources: [lib/sponsors.ts:125-155](), [lib/sponsors.ts:157-169](), [etc/config/sponsors.yaml:1-517]()

### Configuration Structure

Sponsors are configured in a YAML file that defines different sponsorship levels and the sponsors within each level. The configuration allows for flexible display options and icon rotation settings.

```mermaid
classDiagram
    class "Sponsors YAML" {
        maxTopIcons: number
        levels: Level[]
    }
    
    class "Level" {
        name: string
        description: string
        class: string
        sponsors: Sponsor[]
    }
    
    class "Sponsor" {
        name: string
        description: string[]
        img: string
        icon: string
        icon_dark: string
        url: string
        priority: number
        topIconShowEvery: number
        displayType: string
        statsId: string
    }
    
    "Sponsors YAML" --> "Level" : contains
    "Level" --> "Sponsor" : contains
```

Sources: [lib/sponsors.interfaces.ts:25-54](), [etc/config/sponsors.yaml:1-10]()

The sponsor configuration includes the following key components:

| Component | Description |
|-----------|-------------|
| `maxTopIcons` | Maximum number of sponsor icons to display in the header |
| `levels` | Array of sponsorship tiers (e.g., "Corporate Sponsors", "Patreon Legends") |
| `sponsors` | Individual sponsors within each level |
| `topIconShowEvery` | Controls how often a sponsor's icon appears in rotation |
| `displayType` | How the sponsor is displayed ("Above", "SideBySide", "LogoOnly") |

Sources: [etc/config/sponsors.yaml:2-48](), [lib/sponsors.interfaces.ts:25-39]()

### Implementation Details

The sponsor system implementation is centered around the `SponsorsImpl` class, which processes the YAML configuration and manages sponsor data and icon rotation.

```mermaid
flowchart TD
    LoadConfig["loadSponsorsFromString()"] --> ParseYAML["yaml.parse()"]
    ParseYAML --> ProcessSponsors["parse() - Process Each Sponsor"]
    ProcessSponsors --> CreateSponsorsImpl["new SponsorsImpl()"]
    CreateSponsorsImpl --> GenerateIconSets["makeIconSets()"]
    
    subgraph "SponsorsImpl Methods"
        GetLevels["getLevels()"]
        GetTopIcons["getAllTopIcons()"]
        PickIcons["pickTopIcons()"]
    end
    
    CreateSponsorsImpl --> GetLevels
    CreateSponsorsImpl --> GetTopIcons
    CreateSponsorsImpl --> PickIcons
```

Sources: [lib/sponsors.ts:29-50](), [lib/sponsors.ts:126-154](), [lib/sponsors.ts:161-169]()

#### Sponsor Icon Rotation Algorithm

The sponsor system uses a sophisticated algorithm to fairly rotate sponsor icons in the website header. The algorithm ensures that each sponsor appears with the frequency specified by their `topIconShowEvery` setting.

The `makeIconSets` function generates sets of icons to display, ensuring fair distribution:

1. Icons with lower `topIconShowEvery` values appear more frequently
2. The algorithm balances appearance frequency across sponsors with similar priorities
3. Statistical measures ensure fair distribution over time

Sources: [lib/sponsors.ts:94-124](), [test/sponsors-test.ts:174-215]()

### Display Integration

Sponsor information is displayed in two main locations:

1. **Header Icons** - Rotating sponsor icons at the top of the page
2. **Sponsors Page** - A dedicated page listing all sponsors by level

The PUG templates handle the actual rendering of sponsor information, with different display formats based on sponsor settings.

Sources: [views/bits/icons.pug:1-7](), [views/bits/sponsors.pug:1-7](), [views/bits/sponsors-content.pug:1-49]()

## Themes System

Compiler Explorer supports both light and dark themes, with certain elements adapting based on the selected theme. The sponsor system integrates with this by supporting separate icons for light and dark themes.

```mermaid
flowchart TD
    ThemeSelection["User Theme Selection"] --> ThemeSystem["Theme System"]
    ThemeSystem --> ThemeClasses["CSS Theme Classes"]
    ThemeClasses --> SponsorIcons["Themed Sponsor Icons"]
    
    subgraph "Icon Display Logic"
        CheckIconDark["Check for icon_dark"]
        ConditionalDisplay["Conditional Display Based on Theme"]
    end
    
    SponsorIcons --> CheckIconDark
    CheckIconDark --> ConditionalDisplay
```

Sources: [views/bits/icons.pug:1-7](), [etc/config/sponsors.yaml:33-35]()

Theme integration for sponsors works by:

1. Sponsors can specify both standard icons (`icon`) and dark theme icons (`icon_dark`)
2. The template checks if a separate dark theme icon exists
3. If no dark variant exists, the standard icon is used for all themes
4. If a dark variant exists, different icons are shown based on the current theme

Sources: [views/bits/icons.pug:1-7]()

## Statistics Tracking

The sponsor system includes capabilities for tracking sponsor visibility and click-through rates via the `statsId` property.

```mermaid
flowchart TD
    SponsorIcon["Sponsor Icon Display"] --> StatsID["data-statsid Attribute"]
    StatsID --> ClickTracking["Click Tracking System"]
    SponsorLink["Sponsor Link Click"] --> OnSponsorClick["window.onSponsorClick()"]
    OnSponsorClick --> ClickTracking
    ClickTracking --> Analytics["Analytics System"]
```

Sources: [lib/sponsors.ts:41](), [views/bits/icons.pug:3-6](), [etc/config/sponsors.yaml:14]()

Each sponsor can be assigned a `statsId` that enables tracking of:

1. How often their icon/information is displayed
2. Click-through rates when users interact with sponsor content
3. Performance analytics for different sponsor display strategies

Sources: [lib/sponsors.interfaces.ts:37](), [etc/config/sponsors.yaml:14-23]()

## Summary

The Extra Features in Compiler Explorer, particularly the Sponsor System, enhance the platform's functionality beyond core compilation services. The Sponsor System provides a flexible, fair way to acknowledge and display sponsor support while integrating seamlessly with the site's theme system and analytics capabilities.

The implementation demonstrates sophisticated algorithms for fair sponsor rotation and elegant integration with the site's display infrastructure. This system allows Compiler Explorer to acknowledge its sponsors while maintaining a clean, unobtrusive user experience.

---

