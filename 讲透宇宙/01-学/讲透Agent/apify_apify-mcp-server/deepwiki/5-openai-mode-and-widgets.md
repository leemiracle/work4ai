<!-- source: DeepWiki mcp.deepwiki.com · repo apify/apify-mcp-server · page 5 OpenAI Mode and Widgets · fetched 2026-11-13 -->

# OpenAI Mode and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/web/src/components/actor/ActorCard.tsx](src/web/src/components/actor/ActorCard.tsx)
- [src/web/src/components/ui/SkeletonBlock.tsx](src/web/src/components/ui/SkeletonBlock.tsx)
- [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx](src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx)
- [src/web/src/pages/ActorSearch/ActorSearch.tsx](src/web/src/pages/ActorSearch/ActorSearch.tsx)
- [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx](src/web/src/pages/ActorSearch/ActorSearchDetail.tsx)

</details>



## Purpose and Scope

This document covers the OpenAI integration mode (`ui=openai`), which provides rich interactive UI widgets for ChatGPT instead of plain JSON responses. When enabled, the server renders React-based widgets that display actor information, monitor execution status, and provide interactive search interfaces.

For general widget state management across all server modes, see [Widget System Overview](#5.1). For details on actor execution and monitoring outside of OpenAI mode, see [Actor Run Widget](#5.3). For information on how actors are discovered and invoked through tools (without UI), see [Actor Tools](#4.2).

**Sources:** Diagram 4 from high-level system architecture, cluster-src/web/src/components/actor/ActorCard.tsx

---

## Widget System Architecture

The OpenAI Mode widget system is built as a React application that integrates with ChatGPT's `window.openai` JavaScript API. The system provides three primary widgets, all built using components from the Apify UI library.

```mermaid
graph TB
    subgraph "ChatGPT Environment"
        WindowOpenAI["window.openai API"]
        ChatGPTUI["ChatGPT Interface"]
        Theme["Theme Context<br/>(light/dark)"]
    end
    
    subgraph "Widget Root [src/web/src/]"
        InitWidget["initwidget.tsx<br/>Widget initialization"]
        WidgetRouter["Widget routing logic"]
        UseWidgetProps["useWidgetProps()<br/>Hook for tool output"]
    end
    
    subgraph "Widget Pages [src/web/src/pages/]"
        ActorSearchPage["ActorSearch.tsx<br/>Search results widget"]
        ActorSearchDetailPage["ActorSearchDetail.tsx<br/>Actor details widget"]
        ActorRunPage["ActorRun.tsx<br/>Run monitoring widget"]
    end
    
    subgraph "Shared Components [src/web/src/components/]"
        ActorCard["ActorCard.tsx<br/>Reusable actor display"]
        WidgetLayout["WidgetLayout.tsx<br/>Container & structure"]
        SkeletonBlock["SkeletonBlock.tsx<br/>Loading animations"]
        Skeletons["*.skeleton.tsx<br/>Page-specific skeletons"]
    end
    
    subgraph "Apify UI Library [@apify/ui-library]"
        UIComponents["Text, Box, Badge, etc."]
        ActorAvatar["ActorAvatar"]
        Markdown["Markdown renderer"]
        StyledComponents["styled-components<br/>Theme tokens"]
    end
    
    WindowOpenAI -->|"setWidgetState()"| InitWidget
    WindowOpenAI -->|"callTool()"| InitWidget
    Theme -->|"theme mode"| InitWidget
    
    InitWidget --> WidgetRouter
    WidgetRouter --> ActorSearchPage
    WidgetRouter --> ActorSearchDetailPage
    WidgetRouter --> ActorRunPage
    
    UseWidgetProps -->|"toolOutput"| ActorSearchPage
    UseWidgetProps -->|"toolOutput"| ActorSearchDetailPage
    UseWidgetProps -->|"toolOutput"| ActorRunPage
    
    ActorSearchPage --> ActorCard
    ActorSearchDetailPage --> ActorCard
    ActorRunPage --> ActorCard
    
    ActorSearchPage --> Skeletons
    ActorSearchDetailPage --> Skeletons
    
    ActorCard --> UIComponents
    ActorCard --> ActorAvatar
    ActorSearchDetailPage --> Markdown
    WidgetLayout --> UIComponents
    Skeletons --> SkeletonBlock
    
    UIComponents --> StyledComponents
    
    ChatGPTUI -.renders.-> ActorSearchPage
    ChatGPTUI -.renders.-> ActorSearchDetailPage
    ChatGPTUI -.renders.-> ActorRunPage
```

**Key Integration Points:**

| Integration Point | Code Entity | Purpose |
|------------------|-------------|---------|
| Widget State API | `window.openai.setWidgetState()` | Persist widget state across requests |
| Tool Execution | `window.openai.callTool()` | Invoke MCP tools from widget |
| Display Mode | `window.openai.requestDisplayMode()` | Toggle fullscreen/inline mode |
| Theme System | `window.openai` theme context | Light/dark mode synchronization |

**Sources:** [src/web/src/components/actor/ActorCard.tsx:1-244](), [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-89](), [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:1-246]()

---

## Core Widget Components

### ActorCard Component

The `ActorCard` component is the fundamental building block for displaying actor information across all widgets. It provides a consistent visual representation with responsive layout and optional detail view.

```mermaid
graph TB
    subgraph "ActorCard Component [ActorCard.tsx:190-244]"
        ActorCardProps["ActorCardProps<br/>{actor, isDetail, customActionButton}"]
        Container["Container<br/>Styled Box with border"]
        ActorHeader["ActorHeader<br/>Avatar + Title + Username"]
        DescriptionText["DescriptionText<br/>Clamped or full"]
        StatsRow["StatsRow<br/>Users, Reviews, Pricing"]
    end
    
    subgraph "Visual Elements"
        ActorAvatar["ActorAvatar<br/>40x40 icon"]
        TitleText["Title<br/>Bold, clampToOneLine"]
        UsernameText["username/name<br/>Code type, subtle"]
        Description["Description<br/>1 line or full"]
    end
    
    subgraph "Stats Components [ActorCard.tsx:158-188]"
        PeopleStat["Users Stat<br/>PeopleIcon + count"]
        StarStat["Rating Stat<br/>StarEmptyIcon + rating"]
        CoinStat["Pricing Stat<br/>CoinIcon + formatted"]
    end
    
    subgraph "Responsive Behavior"
        ShowOnMobile["ShowOnMobile<br/>Stats below description"]
        ShowOnTabletAndDesktop["ShowOnTabletAndDesktop<br/>Stats inline"]
    end
    
    subgraph "UI Library Types"
        ActorType["Actor type<br/>{id, title, name, username, description, pictureUrl, url, stats, currentPricingInfo}"]
        ActorStats["ActorStats<br/>{totalUsers, actorReviewCount, actorReviewRating}"]
        StructuredPricingInfo["StructuredPricingInfo<br/>Pricing model data"]
    end
    
    ActorCardProps --> Container
    Container --> ActorHeader
    Container --> DescriptionText
    Container --> StatsRow
    
    ActorHeader --> ActorAvatar
    ActorHeader --> TitleText
    ActorHeader --> UsernameText
    
    StatsRow --> PeopleStat
    StatsRow --> StarStat
    StatsRow --> CoinStat
    
    StatsRow -.mobile.-> ShowOnMobile
    StatsRow -.tablet+.-> ShowOnTabletAndDesktop
    
    ActorCardProps -.uses.-> ActorType
    ActorType --> ActorStats
    ActorType --> StructuredPricingInfo
```

**Component Variants:**

| Variant | isDetail | customActionButton | Border | Description Display |
|---------|----------|-------------------|--------|---------------------|
| Search Result | `false` | `undefined` | Yes | Clamped to 1 line |
| Detail View | `true` | Fullscreen button | No | Full text, pre-wrap |
| Custom Action | Any | Provided | Yes/No | Based on isDetail |

**Responsive Layout:**

- **Mobile:** Stats appear below description [src/web/src/components/actor/ActorCard.tsx:241]()
- **Tablet+:** Stats appear inline with username [src/web/src/components/actor/ActorCard.tsx:221]()
- **Threshold:** `theme.device.tablet` media query [src/web/src/components/actor/ActorCard.tsx:145-156]()

**Sources:** [src/web/src/components/actor/ActorCard.tsx:1-244]()

---

### ActorSearch Widget

The `ActorSearch` widget displays search results from the `search-actors` tool. It handles three distinct states: loading skeleton, search results list, and actor details view.

```mermaid
graph TB
    subgraph "ActorSearch Widget [ActorSearch.tsx:33-74]"
        UseWidgetProps["useWidgetProps<ToolOutput>()<br/>Get tool output"]
        ToolOutput["ToolOutput<br/>{actors?, query?, actorDetails?}"]
        StateLogic["State determination logic"]
    end
    
    subgraph "View States"
        InitialLoading["Initial Loading<br/>!hasLoadedOnce && !actorDetails"]
        ShowDetails["Show Details<br/>hasToolActorDetails && actorDetails"]
        ShowDetailsSkeleton["Details Skeleton<br/>shouldForceDetailsView && !actorDetails"]
        ShowResults["Show Results<br/>actors.length > 0"]
        EmptyState["Empty State<br/>actors.length === 0"]
    end
    
    subgraph "Rendered Components"
        ActorSearchResultsSkeleton["ActorSearchResultsSkeleton<br/>{items: 3}"]
        ActorSearchDetailComp["ActorSearchDetail<br/>{details}"]
        ActorSearchDetailSkeleton["ActorSearchDetailSkeleton"]
        ActorCardList["ActorCard list<br/>Map over actors"]
        MessageComponent["Message<br/>type='info'"]
    end
    
    subgraph "Tool Output Fields [ActorSearch.tsx:27-31]"
        ActorsArray["actors: Actor[]<br/>Search results"]
        QueryString["query: string<br/>Search term"]
        ActorDetailsObj["actorDetails: ActorDetails<br/>Detail view data"]
        WidgetActors["widgetActors: Actor[]<br/>Widget-formatted"]
    end
    
    UseWidgetProps --> ToolOutput
    ToolOutput --> StateLogic
    
    ToolOutput --> ActorsArray
    ToolOutput --> QueryString
    ToolOutput --> ActorDetailsObj
    ToolOutput --> WidgetActors
    
    StateLogic --> InitialLoading
    StateLogic --> ShowDetails
    StateLogic --> ShowDetailsSkeleton
    StateLogic --> ShowResults
    StateLogic --> EmptyState
    
    InitialLoading --> ActorSearchResultsSkeleton
    ShowDetails --> ActorSearchDetailComp
    ShowDetailsSkeleton --> ActorSearchDetailSkeleton
    ShowResults --> ActorCardList
    EmptyState --> MessageComponent
    
    ActorCardList -.maps.-> ActorsArray
    ActorSearchDetailComp -.uses.-> ActorDetailsObj
```

**State Determination Logic:**

```typescript
// From ActorSearch.tsx:36-46
const hasToolActorDetails = Boolean(toolOutput?.actorDetails);
const actorsFromTool = (toolOutput as any)?.widgetActors || toolOutput?.actors;
const actors = hasToolActorDetails ? [] : actorsFromTool || [];
const shouldForceDetailsView = hasToolActorDetails;
const showDetails = (shouldForceDetailsView) && Boolean(actorDetails);
const hasLoadedOnce = Boolean(toolOutput && ("actors" in toolOutput || "actorDetails" in toolOutput));
```

**Data Format Priority:**
1. `widgetActors` (widget-optimized format) - preferred
2. `actors` (schema-compliant format) - fallback

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-89]()

---

### ActorSearchDetail Widget

The `ActorSearchDetail` widget displays comprehensive actor information with an expandable README section. It integrates with ChatGPT's fullscreen API to provide an optimal reading experience.

```mermaid
graph TB
    subgraph "ActorSearchDetail [ActorSearchDetail.tsx:204-246]"
        ActorSearchDetailProps["ActorSearchDetailProps<br/>{details: ActorDetails}"]
        IsExpandedState["isExpanded state<br/>boolean"]
        ManuallyCollapsed["manuallyCollapsed ref<br/>User collapsed?"]
        ManuallyExpanded["manuallyExpanded ref<br/>User expanded?"]
    end
    
    subgraph "Layout Structure"
        Container["Container<br/>Full height, centered"]
        CardWrapper["CardWrapper<br/>max-width: 796px"]
        ActorCardComp["ActorCard<br/>{actor, isDetail: true, customActionButton}"]
        ReadmeSectionComp["ReadmeSection<br/>{readme, isExpanded, setIsExpanded}"]
    end
    
    subgraph "ReadmeSection [ActorSearchDetail.tsx:128-202]"
        SectionContent["SectionContent<br/>$isExpanded prop"]
        ReadmeWrapper["ReadmeWrapper<br/>gap: space16"]
        ReadmeHeader["ReadmeHeader<br/>Badge + controls"]
        MarkdownContent["Markdown<br/>{markdown, allowElement, lazyLoadImages}"]
        GradientOverlay["GradientOverlay<br/>155px gradient fade"]
    end
    
    subgraph "Fullscreen Integration"
        FullscreenButton["IconButton<br/>FullscreenIcon / MinimizeIcon"]
        RequestDisplayMode["window.openai.requestDisplayMode()<br/>{mode: 'fullscreen'|'inline'}"]
        ResizeObserver["ResizeObserver<br/>Detect viewport changes"]
    end
    
    subgraph "Auto-Expand Logic [ActorSearchDetail.tsx:133-173]"
        ViewportWidth["viewportWidth<br/>window.innerWidth"]
        WidthThreshold["FULLSCREEN_WIDTH_THRESHOLD<br/>900px"]
        ShouldBeExpanded["shouldBeExpanded<br/>width > 900"]
        ManualOverride["Manual override checks"]
    end
    
    ActorSearchDetailProps --> Container
    Container --> CardWrapper
    CardWrapper --> ActorCardComp
    CardWrapper --> ReadmeSectionComp
    
    ActorCardComp --> FullscreenButton
    FullscreenButton -->|"onClick"| RequestDisplayMode
    
    ReadmeSectionComp --> SectionContent
    SectionContent --> ReadmeWrapper
    ReadmeWrapper --> ReadmeHeader
    ReadmeWrapper --> MarkdownContent
    SectionContent -.when collapsed.-> GradientOverlay
    
    ResizeObserver -->|"observes"| ViewportWidth
    ViewportWidth --> WidthThreshold
    WidthThreshold --> ShouldBeExpanded
    ShouldBeExpanded --> ManualOverride
    ManualOverride --> IsExpandedState
    
    IsExpandedState --> SectionContent
    ManuallyCollapsed --> ManualOverride
    ManuallyExpanded --> ManualOverride
```

**Expansion Behavior:**

| Viewport Width | Default State | User Can Override |
|---------------|---------------|-------------------|
| ≤ 900px | Collapsed (max-height: 408px) | Yes, via expand button |
| > 900px | Expanded (full height) | Yes, via minimize button |

**Manual Override Logic:**

- **User collapses:** `manuallyCollapsed.current = true` - prevents auto-expand until width drops below 900px
- **User expands:** `manuallyExpanded.current = true` - prevents auto-collapse until width exceeds 900px
- **Automatic transition:** Clears manual flags when threshold crossed

**Markdown Rendering:**

- **Heading Filter:** [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:130]() applies `useActorTitleHeadingFilter("Readme")`
- **Lazy Loading:** Images are lazy-loaded for performance [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:195]()
- **Custom Styling:** Font sizes, list styles, and code blocks styled via CSS [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:71-95]()

**Sources:** [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:1-246]()

---

## Loading States and Skeletons

The widget system provides optimistic UI through skeleton loading states that match the final rendered layouts. This creates a seamless user experience during data fetching.

```mermaid
graph TB
    subgraph "Skeleton Architecture"
        SkeletonBlock["SkeletonBlock.tsx<br/>Base pulsing element"]
        ResultsSkeleton["ActorSearchResultsSkeleton<br/>List view skeleton"]
        DetailSkeleton["ActorSearchDetailSkeleton<br/>Detail view skeleton"]
    end
    
    subgraph "SkeletonBlock [SkeletonBlock.tsx:1-27]"
        PulseKeyframes["pulse keyframes<br/>0%→50%→100% opacity"]
        StyledSkeleton["StyledSkeletonBlock<br/>backgroundSubtle + animation"]
        StyleProp["style: React.CSSProperties<br/>Dynamic sizing"]
    end
    
    subgraph "ActorListItemSkeleton [ActorSearch.skeleton.tsx:50-79]"
        Logo["40x40 avatar<br/>borderRadius: radius8"]
        TitleLine["20px height<br/>66% width"]
        StatsLine["16px height<br/>80% width"]
        DescLine1["14px height<br/>100% width"]
        DescLine2["14px height<br/>100% width"]
        IconButton["32x32 button<br/>borderRadius: radius8"]
    end
    
    subgraph "ActorSearchDetailSkeleton [ActorSearch.skeleton.tsx:149-186]"
        DetailIcon["64x64 icon<br/>radius8"]
        DetailTitle["20px height<br/>50% width"]
        DetailUsername["16px height<br/>33% width"]
        DetailDesc1["16px height<br/>100% width"]
        DetailDesc2["16px height<br/>80% width"]
        DetailStats["16px height<br/>66% width"]
        SectionHeaders["5x SectionHeaderSkeleton<br/>24px + 16px elements"]
    end
    
    subgraph "Usage Pattern"
        InitialLoad["Initial loading state"]
        ResultsLoad["Search results loading"]
        DetailsLoad["Detail view loading"]
    end
    
    SkeletonBlock --> PulseKeyframes
    PulseKeyframes --> StyledSkeleton
    StyledSkeleton --> StyleProp
    
    StyleProp --> Logo
    StyleProp --> TitleLine
    StyleProp --> StatsLine
    StyleProp --> DescLine1
    StyleProp --> DescLine2
    StyleProp --> IconButton
    
    StyleProp --> DetailIcon
    StyleProp --> DetailTitle
    StyleProp --> DetailUsername
    StyleProp --> DetailDesc1
    StyleProp --> DetailDesc2
    StyleProp --> DetailStats
    
    Logo --> ResultsSkeleton
    TitleLine --> ResultsSkeleton
    StatsLine --> ResultsSkeleton
    DescLine1 --> ResultsSkeleton
    DescLine2 --> ResultsSkeleton
    IconButton --> ResultsSkeleton
    
    DetailIcon --> DetailSkeleton
    DetailTitle --> DetailSkeleton
    DetailUsername --> DetailSkeleton
    DetailDesc1 --> DetailSkeleton
    DetailDesc2 --> DetailSkeleton
    DetailStats --> DetailSkeleton
    SectionHeaders --> DetailSkeleton
    
    InitialLoad --> ResultsSkeleton
    ResultsLoad --> ResultsSkeleton
    DetailsLoad --> DetailSkeleton
```

**Pulse Animation:**

```typescript
// From SkeletonBlock.tsx:9-16
const pulse = keyframes`
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
`;
// Applied with: animation: ${pulse} 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
```

**Skeleton Sizing Strategy:**

| Element | Actual Size | Skeleton Size | Rationale |
|---------|-------------|---------------|-----------|
| Actor Avatar | 40x40 | 40x40 | Exact match |
| Title Text | Variable | 66% width | Average title length |
| Description | 1-2 lines | 2x 100% + 100% width | Maximum collapsed state |
| Stats Row | Variable | 80% width | Conservative estimate |
| Icon Button | 32x32 | 32x32 | Exact match |

**Sources:** [src/web/src/components/ui/SkeletonBlock.tsx:1-27](), [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx:1-205]()

---

## Widget State Management

Widget state flows from tool execution to widget rendering through the `useWidgetProps` hook, which integrates with ChatGPT's state management system.

```mermaid
graph TB
    subgraph "Tool Execution Flow"
        UserPrompt["User prompt in ChatGPT"]
        ToolCall["MCP tool invocation"]
        ServerExecution["Server processes tool"]
        ToolOutput["Tool output JSON"]
    end
    
    subgraph "Widget State Flow"
        ToolResponseMetadata["toolResponseMetadata<br/>{toolOutput, usage, cost}"]
        WindowOpenAIState["window.openai state<br/>Managed by ChatGPT"]
        UseWidgetPropsHook["useWidgetProps<T>()<br/>Type-safe accessor"]
        WidgetComponent["Widget component<br/>Renders output"]
    end
    
    subgraph "State Persistence"
        SetWidgetState["window.openai.setWidgetState()<br/>Persist across requests"]
        GetWidgetState["window.openai.getWidgetState()<br/>Retrieve state"]
        SessionState["Session-scoped state<br/>Survives navigation"]
    end
    
    subgraph "Type Safety [ActorSearch.tsx:27-31]"
        ToolOutputInterface["interface ToolOutput<br/>{actors?, query?, actorDetails?}"]
        TypeParam["Type parameter T"]
        TypedOutput["Typed widget data"]
    end
    
    UserPrompt --> ToolCall
    ToolCall --> ServerExecution
    ServerExecution --> ToolOutput
    
    ToolOutput --> ToolResponseMetadata
    ToolResponseMetadata --> WindowOpenAIState
    WindowOpenAIState --> UseWidgetPropsHook
    UseWidgetPropsHook --> WidgetComponent
    
    WidgetComponent -->|"Optional"| SetWidgetState
    SetWidgetState --> SessionState
    SessionState --> GetWidgetState
    GetWidgetState --> WindowOpenAIState
    
    ToolOutputInterface --> TypeParam
    TypeParam --> UseWidgetPropsHook
    UseWidgetPropsHook --> TypedOutput
    TypedOutput --> WidgetComponent
```

**Type-Safe Widget Props:**

```typescript
// Pattern used in ActorSearch.tsx:34
const toolOutput = useWidgetProps<ToolOutput>();

// ToolOutput interface defines expected shape
interface ToolOutput extends Record<string, unknown> {
    actors?: Actor[];
    query?: string;
    actorDetails?: ActorDetails;
}
```

**Data Flow Example:**

1. **User Action:** "Search for web scrapers"
2. **Tool Call:** `search-actors` with `{query: "web scrapers"}`
3. **Server Response:** `{actors: [...], query: "web scrapers"}`
4. **Widget Rendering:** `ActorSearch` receives typed `toolOutput`
5. **Display:** Renders list of `ActorCard` components

**State Persistence Use Cases:**

- **Scroll Position:** Save scroll position when navigating to details
- **Expanded State:** Remember which sections are expanded
- **Filter State:** Preserve search filters across tool calls
- **Selection State:** Track selected actors for batch operations

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:34](), Diagram 4 from high-level system architecture

---

## Theme System Integration

Widgets automatically adapt to ChatGPT's light and dark theme modes using the Apify UI library's theming system and styled-components.

```mermaid
graph TB
    subgraph "Theme Sources"
        ChatGPTTheme["ChatGPT theme mode<br/>(light/dark)"]
        WindowOpenAITheme["window.openai theme API"]
        SystemTheme["System preference<br/>(fallback)"]
    end
    
    subgraph "Apify UI Theme [@apify/ui-library]"
        ThemeObject["theme object<br/>{color, space, radius, device}"]
        ColorTokens["color tokens<br/>{neutral, brand, semantic}"]
        SpaceTokens["space tokens<br/>{space2, space4, ..., space32}"]
        RadiusTokens["radius tokens<br/>{radius4, radius6, radius8, radius12}"]
        DeviceTokens["device tokens<br/>{mobile, tablet, desktop}"]
    end
    
    subgraph "Styled Components [ActorCard.tsx]"
        StyledContainer["Container<br/>background: theme.color.neutral.background"]
        StyledText["Text<br/>color: theme.color.neutral.text"]
        StyledSeparator["Separator<br/>border-color: theme.color.neutral.separatorSubtle"]
        StyledButton["ExternalLinkButton<br/>background: theme.color.neutral.backgroundMuted"]
    end
    
    subgraph "Theme-Aware Colors"
        Background["background<br/>Light: white / Dark: gray-900"]
        Text["text<br/>Light: black / Dark: white"]
        TextMuted["textMuted<br/>Light: gray-600 / Dark: gray-400"]
        Border["border<br/>Light: gray-200 / Dark: gray-700"]
    end
    
    ChatGPTTheme --> WindowOpenAITheme
    SystemTheme --> WindowOpenAITheme
    WindowOpenAITheme --> ThemeObject
    
    ThemeObject --> ColorTokens
    ThemeObject --> SpaceTokens
    ThemeObject --> RadiusTokens
    ThemeObject --> DeviceTokens
    
    ColorTokens --> Background
    ColorTokens --> Text
    ColorTokens --> TextMuted
    ColorTokens --> Border
    
    Background --> StyledContainer
    Text --> StyledText
    Border --> StyledSeparator
    Background --> StyledButton
```

**Theme Token Usage Patterns:**

| Use Case | Token | Light Mode | Dark Mode |
|----------|-------|------------|-----------|
| Background | `theme.color.neutral.background` | `#FFFFFF` | `#1A1A1A` |
| Primary Text | `theme.color.neutral.text` | `#000000` | `#FFFFFF` |
| Muted Text | `theme.color.neutral.textMuted` | `#666666` | `#999999` |
| Subtle Text | `theme.color.neutral.textSubtle` | `#999999` | `#666666` |
| Border | `theme.color.neutral.border` | `#E0E0E0` | `#404040` |
| Separator | `theme.color.neutral.separatorSubtle` | `#F0F0F0` | `#2A2A2A` |
| Icon | `theme.color.neutral.icon` | `#666666` | `#999999` |
| Hover | `theme.color.neutral.hover` | `#F5F5F5` | `#252525` |

**Spacing System:**

```typescript
// From ActorCard.tsx:20, 49, 90
gap: ${theme.space.space8};  // 8px
gap: ${theme.space.space4};  // 4px
gap: ${theme.space.space2};  // 2px
```

**Border Radius:**

```typescript
// From ActorCard.tsx:21, 60, 101
borderRadius: ${theme.radius.radius12};  // 12px - containers
borderRadius: ${theme.radius.radius8};   // 8px - avatars
borderRadius: ${theme.radius.radius6};   // 6px - buttons
```

**Responsive Breakpoints:**

```typescript
// From ActorCard.tsx:145, 153
@media ${theme.device.tablet} {  // min-width: 768px
    display: flex;
}
```

**Sources:** [src/web/src/components/actor/ActorCard.tsx:17-104](), Diagram 4 from high-level system architecture

---

## Widget Development

Developing widgets for OpenAI mode follows established patterns using the Apify UI library and React best practices.

```mermaid
graph TB
    subgraph "Development Setup"
        SourceCode["src/web/src/<br/>Widget source files"]
        PackageJSON["package.json<br/>Dependencies"]
        BuildProcess["Build process<br/>dist/web/"]
    end
    
    subgraph "Component Structure"
        PageComponent["Page component<br/>pages/*.tsx"]
        UseWidgetPropsHook["useWidgetProps<T>()<br/>Get tool output"]
        SharedComponents["Shared components<br/>components/**/*.tsx"]
        SkeletonComponent["Skeleton component<br/>*.skeleton.tsx"]
    end
    
    subgraph "Apify UI Library Integration"
        ImportComponents["import {Text, Box, ...} from '@apify/ui-library'"]
        ImportIcons["import {Icon} from '@apify/ui-icons'"]
        ThemeAccess["theme object<br/>Access tokens"]
        StyledComponents["styled-components<br/>Create styled elements"]
    end
    
    subgraph "Design Patterns"
        TypedProps["Type-safe props<br/>Interface definitions"]
        StyledWrappers["Styled wrappers<br/>const Container = styled(Box)"]
        ConditionalRender["Conditional rendering<br/>Loading/Error/Success"]
        ResponsiveLayout["Responsive layout<br/>@media queries"]
    end
    
    subgraph "Testing Approach"
        MockData["Mock data setup<br/>Test fixtures"]
        VisualTesting["Visual testing<br/>Component isolation"]
        IntegrationTest["Integration testing<br/>Tool output flow"]
    end
    
    SourceCode --> PackageJSON
    PackageJSON --> BuildProcess
    
    BuildProcess --> PageComponent
    PageComponent --> UseWidgetPropsHook
    PageComponent --> SharedComponents
    PageComponent --> SkeletonComponent
    
    SharedComponents --> ImportComponents
    SharedComponents --> ImportIcons
    SharedComponents --> ThemeAccess
    SharedComponents --> StyledComponents
    
    StyledComponents --> StyledWrappers
    UseWidgetPropsHook --> TypedProps
    PageComponent --> ConditionalRender
    ThemeAccess --> ResponsiveLayout
    
    PageComponent -.needs.-> MockData
    SharedComponents -.needs.-> VisualTesting
    UseWidgetPropsHook -.needs.-> IntegrationTest
```

**Component Development Checklist:**

1. **Define Types:**
   - Create interface for tool output [src/web/src/pages/ActorSearch/ActorSearch.tsx:27-31]()
   - Define component props interface
   - Import shared types from `types.ts`

2. **Use Widget Props Hook:**
   ```typescript
   const toolOutput = useWidgetProps<ToolOutput>();
   ```

3. **Implement Loading States:**
   - Create skeleton component matching layout
   - Use `SkeletonBlock` for animated placeholders
   - Handle three states: loading, empty, success

4. **Apply Theme Tokens:**
   - Import `theme` from `@apify/ui-library`
   - Use color tokens for all colors
   - Use space tokens for gaps/padding
   - Use radius tokens for border-radius

5. **Create Styled Components:**
   ```typescript
   const Container = styled(Box)`
       display: flex;
       gap: ${theme.space.space8};
       background: ${theme.color.neutral.background};
   `;
   ```

6. **Implement Responsive Design:**
   - Use `theme.device.*` for media queries
   - Mobile-first approach
   - Test at mobile, tablet, desktop breakpoints

7. **Handle Edge Cases:**
   - Empty results
   - Error states
   - Missing optional data
   - Long text truncation

**Common Patterns:**

| Pattern | Example | File Reference |
|---------|---------|----------------|
| Clamp Lines | `${clampLines(1)}` | [ActorCard.tsx:25]() |
| Conditional Styling | `$withBorder: boolean` prop | [ActorCard.tsx:16-22]() |
| Responsive Show/Hide | `ShowOnMobile` / `ShowOnTabletAndDesktop` | [ActorCard.tsx:142-156]() |
| Icon + Text Stat | `Stat` component pattern | [ActorCard.tsx:112-126]() |
| Gradient Fade | `GradientOverlay` absolute positioning | [ActorSearchDetail.tsx:98-107]() |

**Sources:** [src/web/src/components/actor/ActorCard.tsx:1-244](), [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-89](), [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:1-246]()

---

## Data Flow and Tool Integration

The complete data flow from MCP tool execution to widget rendering involves multiple transformation stages and integration points.

```mermaid
graph TB
    subgraph "Server-Side Tool Execution"
        ToolCall["MCP Tool Call<br/>{name, arguments}"]
        ToolExecution["Tool.call(args)<br/>Execute logic"]
        ToolResult["Tool Result<br/>JSON object"]
        OutputTransform["Output transformation<br/>Widget-specific format"]
    end
    
    subgraph "Transport Layer"
        MCPResponse["MCP Response<br/>{toolOutput, metadata}"]
        HTTPTransport["HTTP Transport<br/>POST /mcp/v1/tools/execute"]
        ChatGPTClient["ChatGPT Client<br/>Receives response"]
    end
    
    subgraph "Widget Initialization"
        WindowOpenAI["window.openai API<br/>Available in iframe"]
        WidgetState["Widget state<br/>{toolOutput, ...}"]
        WidgetRouter["Widget router<br/>Determines widget type"]
        InitWidget["initwidget.tsx<br/>Widget bootstrap"]
    end
    
    subgraph "Widget Rendering"
        UseWidgetProps["useWidgetProps()<br/>Extract toolOutput"]
        TypedData["Typed data<br/>ToolOutput interface"]
        ComponentLogic["Component logic<br/>State determination"]
        ReactRender["React render<br/>UI components"]
    end
    
    subgraph "Output Formats"
        ActorsArray["actors: Actor[]<br/>Search results"]
        ActorDetailsObj["actorDetails: ActorDetails<br/>Single actor + readme"]
        WidgetActors["widgetActors: Actor[]<br/>Optimized format"]
        QueryString["query: string<br/>Search term"]
    end
    
    ToolCall --> ToolExecution
    ToolExecution --> ToolResult
    ToolResult --> OutputTransform
    
    OutputTransform --> ActorsArray
    OutputTransform --> ActorDetailsObj
    OutputTransform --> WidgetActors
    OutputTransform --> QueryString
    
    OutputTransform --> MCPResponse
    MCPResponse --> HTTPTransport
    HTTPTransport --> ChatGPTClient
    
    ChatGPTClient --> WindowOpenAI
    WindowOpenAI --> WidgetState
    WidgetState --> InitWidget
    InitWidget --> WidgetRouter
    
    WidgetRouter --> UseWidgetProps
    UseWidgetProps --> TypedData
    TypedData --> ComponentLogic
    ComponentLogic --> ReactRender
    
    ActorsArray -.provides.-> TypedData
    ActorDetailsObj -.provides.-> TypedData
    WidgetActors -.provides.-> TypedData
    QueryString -.provides.-> TypedData
```

**Tool Output Transformation:**

When `ui=openai` is enabled, tools can output widget-specific formats:

| Tool | Standard Output | Widget Output | Transformation |
|------|----------------|---------------|----------------|
| `search-actors` | `{actors: [...]}` | `{widgetActors: [...], actors: [...]}` | Adds widget-optimized format |
| `fetch-actor-details` | Actor metadata | `{actorDetails: {...}}` | Includes readme + stats |
| `call-actor` | Run metadata | Widget state for ActorRun | Adds progress tracking |

**Widget Routing Logic:**

```typescript
// Conceptual routing based on tool output shape
if (toolOutput.actorDetails) {
    // Render ActorSearchDetail with details view
} else if (toolOutput.actors || toolOutput.widgetActors) {
    // Render ActorSearch with results list
} else if (toolOutput.runId) {
    // Render ActorRun with monitoring
}
```

**Data Priority:**

1. **Widget-specific fields** (`widgetActors`, `actorDetails`) - Used when available
2. **Schema-compliant fields** (`actors`) - Fallback for compatibility
3. **Metadata fields** (`query`, `runId`) - Additional context

**Integration Requirements:**

- **Tool must output JSON:** Widget system expects structured data
- **Field names must match:** TypeScript interfaces define expected shapes
- **Optional fields handled:** All fields should be optional for flexibility
- **Type safety:** Use `useWidgetProps<T>()` with defined interface

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:34-46](), Diagram 4 from high-level system architecture

---

