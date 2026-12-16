<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Routing and Navigation · fetched 2026-11-12 -->

# Routing and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/README.md](frontend/README.md)
- [frontend/bun.lock](frontend/bun.lock)
- [frontend/package.json](frontend/package.json)
- [frontend/src-tauri/Cargo.lock](frontend/src-tauri/Cargo.lock)
- [frontend/src-tauri/Cargo.toml](frontend/src-tauri/Cargo.toml)
- [frontend/src-tauri/capabilities/default.json](frontend/src-tauri/capabilities/default.json)
- [frontend/src-tauri/hooks.nsh](frontend/src-tauri/hooks.nsh)
- [frontend/src-tauri/src/backend.rs](frontend/src-tauri/src/backend.rs)
- [frontend/src-tauri/src/lib.rs](frontend/src-tauri/src/lib.rs)
- [frontend/src-tauri/src/system.rs](frontend/src-tauri/src/system.rs)
- [frontend/src/app/agent/chat.tsx](frontend/src/app/agent/chat.tsx)
- [frontend/src/app/agent/components/agent-view/common-agent-area.tsx](frontend/src/app/agent/components/agent-view/common-agent-area.tsx)
- [frontend/src/hooks/use-sse.ts](frontend/src/hooks/use-sse.ts)
- [frontend/src/lib/sse-client.ts](frontend/src/lib/sse-client.ts)
- [frontend/src/root.tsx](frontend/src/root.tsx)

</details>



## Purpose and Scope

This document explains the routing structure, agent-specific view rendering, and navigation patterns in the ValueCell frontend. It covers how React Router manages route transitions, how the application selects different UI components based on agent type, and how URL parameters control conversation state. For state management details, see page [4.1.3]. For real-time communication, see page [4.2].

---

## Overview

ValueCell uses **React Router v7** for client-side routing, with special handling for agent-based navigation:

- **Dynamic agent routing**: `/agent/:agentName` routes select different view components based on agent type
- **Agent view switching**: `StrategyAgentArea` vs `CommonAgentArea` rendering logic
- **URL-based state**: Conversation IDs passed via query parameters (`?id=conversation-123`)
- **Programmatic navigation**: React Router hooks enable navigation from user interactions
- **Global sidebar**: `AppSidebar` provides navigation to all agent instances

The routing system integrates with the `AgentConversationsStore` to maintain conversation state across navigation and supports deep linking to specific agent conversations.

**Sources**: [frontend/package.json:20-72](), [frontend/src/app/agent/chat.tsx:1-24]()
</thinking>

## Agent-Specific Routing

### Route-to-Component Mapping

The `/agent/:agentName` route dynamically selects which view component to render based on the `agentName` parameter:

**Agent View Selection Logic**

```mermaid
graph TB
    Route["/agent/:agentName"]
    ChatComponent["chat.tsx<br/>AgentChat Component"]
    
    subgraph "Route Parameter Extraction"
        UseParams["useParams()"]
        AgentName["agentName: string"]
    end
    
    subgraph "View Selection Switch"
        SwitchStatement["switch(agentName)"]
        StrategyCase["case 'StrategyAgent'"]
        DefaultCase["default"]
    end
    
    subgraph "Agent View Components"
        StrategyView["StrategyAgentArea<br/>Trading interface"]
        CommonView["CommonAgentArea<br/>Chat interface"]
    end
    
    Route --> ChatComponent
    ChatComponent --> UseParams
    UseParams --> AgentName
    AgentName --> SwitchStatement
    
    SwitchStatement --> StrategyCase
    SwitchStatement --> DefaultCase
    
    StrategyCase --> StrategyView
    DefaultCase --> CommonView
```

[frontend/src/app/agent/chat.tsx:6-23]()
```typescript
export default function AgentChat() {
  const { agentName } = useParams<Route.LoaderArgs["params"]>();

  if (!agentName) return <Navigate to="/" replace />;

  return (
    <main className="relative flex flex-1 flex-col overflow-hidden">
      {(() => {
        switch (agentName) {
          case "StrategyAgent":
            return <StrategyAgentArea agentName={agentName} />;
          default:
            return <CommonAgentArea agentName={agentName} />;
        }
      })()}
    </main>
  );
}
```

This pattern enables:
- **Agent-specific UIs**: `StrategyAgent` renders portfolio/trading interface; other agents render chat interface
- **Type safety**: `useParams` typed with route loader arguments
- **Fallback handling**: Missing `agentName` redirects to home
- **Extensibility**: Additional `case` statements can add custom views for other agents

**Sources**: [frontend/src/app/agent/chat.tsx:1-24]()

### Agent View Component Architecture

Both view components share common patterns but render different UIs:

**Agent View Component Comparison**

| Aspect | CommonAgentArea | StrategyAgentArea |
|--------|----------------|-------------------|
| Primary UI | Chat thread display | Portfolio + strategy management |
| Input method | Text input area | Strategy creation modals |
| SSE handling | Chat messages streaming | Trade execution updates |
| Sections | Subagent conversations | Trade history, positions |
| State source | `AgentConversationsStore` threads | `AgentConversationsStore` + strategy API |

**Sources**: [frontend/src/app/agent/chat.tsx:4](), [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:1-290]()

---

## Navigation Patterns with URL Parameters

### Conversation ID Management

The application uses URL query parameters to preserve and restore conversation state:

**Conversation Navigation Flow**

```mermaid
sequenceDiagram
    participant User
    participant Sidebar as "AppConversationSheet"
    participant Router as "React Router"
    participant Agent as "CommonAgentArea"
    participant Store as "AgentConversationsStore"
    participant SSE as "SSE Connection"
    
    User->>Sidebar: Click conversation item
    Sidebar->>Router: navigate(`/agent/${agentName}?id=${conversationId}`)
    Router->>Agent: Mount with search params
    
    Agent->>Agent: useSearchParams()
    Note over Agent: conversationId = params.get("id")
    
    Agent->>Agent: useGetConversationHistory(conversationId)
    Agent->>Store: dispatchAgentStoreHistory(conversationId, history)
    Note over Store: Load conversation threads
    
    Agent->>Agent: setCurConversationId(conversationId)
    Note over Store: Update current conversation
    
    User->>Agent: Send message
    Agent->>SSE: connect(AgentStreamRequest)
    SSE-->>Agent: Stream events
    Agent->>Store: dispatchAgentStore(sseData)
```

[frontend/src/app/agent/components/agent-view/common-agent-area.tsx:49-77]()
```typescript
const conversationId = useSearchParams()[0].get("id") ?? "";
const navigate = useNavigate();
const inputValueFromLocation = useLocation().state?.inputValue;

const { curConversation, curConversationId } = useCurrentConversation();
const { dispatchAgentStore, setCurConversationId, dispatchAgentStoreHistory } = 
  useAgentStoreActions();

const { data: conversationHistory } = useGetConversationHistory(conversationId);

// Load conversation history (only once when conversation changes)
useEffect(() => {
  if (!conversationId || !conversationHistory || conversationHistory.length === 0)
    return;

  dispatchAgentStoreHistory(conversationId, conversationHistory, true);
}, [conversationId, conversationHistory, dispatchAgentStoreHistory]);
```

**Key Navigation Features**:
1. **Query parameter extraction**: `useSearchParams()[0].get("id")` retrieves conversation ID
2. **History loading**: `useGetConversationHistory` fetches messages from backend
3. **Store hydration**: `dispatchAgentStoreHistory` populates conversation state
4. **URL updates**: SSE events trigger navigation with new conversation IDs

**Sources**: [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:44-84]()

### Programmatic Navigation Triggers

The application uses several patterns for programmatic navigation:

**Navigation Trigger Patterns**

```mermaid
graph TB
    subgraph "Navigation Triggers"
        SSE["SSE Event<br/>conversation_started"]
        UserAction["User Action<br/>Send message"]
        LocationState["location.state.inputValue<br/>Passed from previous page"]
    end
    
    subgraph "Navigation Actions"
        Navigate1["navigate(`/agent/${agentName}?id=${convId}`)<br/>Replace history entry"]
        Navigate2["navigate('.', { replace: true, state: {} })<br/>Clear location state"]
        SendMsg["sendMessage(inputValue)<br/>Trigger SSE connection"]
    end
    
    subgraph "Side Effects"
        QueryInvalidate["queryClient.invalidateQueries<br/>Refresh conversation list"]
        URLUpdate["URL updates with conversation ID"]
        StateCleanup["Clear transient navigation state"]
    end
    
    SSE --> Navigate1
    UserAction --> SendMsg
    LocationState --> SendMsg
    LocationState --> Navigate2
    
    Navigate1 --> QueryInvalidate
    Navigate1 --> URLUpdate
    Navigate2 --> StateCleanup
```

[frontend/src/app/agent/components/agent-view/common-agent-area.tsx:95-104]()
```typescript
const { connect, close, isStreaming } = useSSE({
  url: getServerUrl("/agents/stream"),
  handlers: {
    onData: (sseData: SSEData) => {
      dispatchAgentStore(sseData);
      
      const { event, data } = sseData;
      switch (event) {
        case "conversation_started":
          navigate(`/agent/${agentName}?id=${data.conversation_id}`, {
            replace: true,
          });
          queryClient.invalidateQueries({
            queryKey: API_QUERY_KEYS.CONVERSATION.conversationList,
          });
          break;
        // ... other cases
      }
    },
  },
});
```

**Navigation Patterns**:
- **SSE-driven navigation**: `conversation_started` event updates URL with new conversation ID
- **Replace mode**: `{ replace: true }` prevents back button from navigating to blank conversation
- **State clearing**: After using `location.state.inputValue`, navigate with `state: {}` to clear it
- **Query invalidation**: New conversations trigger sidebar refresh via React Query

**Sources**: [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:86-184]()

---

## Route Configuration System

### RouteConfig Structure

ValueCell defines routes using React Router v7's route builder functions:

**Route Configuration Pattern**

```mermaid
graph TB
    RoutesTS["routes.ts<br/>RouteConfig[]"]
    
    subgraph "Route Builders"
        Index["index(component)<br/>Index routes"]
        Route["route(path, component)<br/>Standard routes"]
        Layout["layout(component, children)<br/>Nested layouts"]
        Prefix["prefix(path, routes)<br/>Route grouping"]
    end
    
    subgraph "Agent Routes"
        AgentPrefix["prefix('/agent', [...])<br/>Agent route group"]
        AgentChat["route('/:agentName', 'app/agent/chat.tsx')<br/>Dynamic agent route"]
        AgentConfig["route('/:agentName/config', 'app/agent/config.tsx')<br/>Agent configuration"]
    end
    
    subgraph "Other Routes"
        HomeRoutes["prefix('/home', [...])<br/>Home dashboard routes"]
        SettingRoutes["prefix('/setting', [...])<br/>Settings routes"]
        MarketRoute["route('/market', 'app/market/agents.tsx')<br/>Market discovery"]
    end
    
    RoutesTS --> Index
    RoutesTS --> Route
    RoutesTS --> Layout
    RoutesTS --> Prefix
    
    Prefix --> AgentPrefix
    Prefix --> HomeRoutes
    Prefix --> SettingRoutes
    Route --> MarketRoute
    
    AgentPrefix --> AgentChat
    AgentPrefix --> AgentConfig
```

**Sources**: [frontend/package.json:39]()

### Key Route Definitions

The most important routes for the agent system:

| Route Pattern | Component | Purpose |
|--------------|-----------|---------|
| `/agent/:agentName` | `agent/chat.tsx` | Agent interaction interface |
| `/agent/:agentName/config` | `agent/config.tsx` | Agent configuration view |
| `/home` | `home/home.tsx` | Agent discovery dashboard |
| `/setting` | `setting/models.tsx` | Model provider configuration |

**Sources**: [frontend/src/app/agent/chat.tsx:1-24]()


---

## Global Navigation with AppSidebar

### Sidebar Navigation Architecture

The `AppSidebar` component provides persistent navigation across all routes:

**Sidebar Data Flow and Rendering**

```mermaid
graph TB
    subgraph "Data Sources"
        LocationHook["useLocation()<br/>pathname"]
        AgentListQuery["useGetAgentList()<br/>enabled_only: true"]
        NavConfig["navItems<br/>Static config"]
    end
    
    subgraph "Computed Values"
        PathPrefix["prefix = /agent/StrategyAgent<br/>or /home or /setting"]
        AgentItems["agentItems[]<br/>Transform AgentInfo"]
        VerifyActive["verifyActive(to)<br/>Comparison function"]
    end
    
    subgraph "Rendered Components"
        StaticNav["Static NavLinks<br/>Home, Strategy, Market"]
        DynamicNav["Dynamic NavLinks<br/>Agent list"]
        SettingNav["Settings NavLink<br/>Footer"]
    end
    
    LocationHook --> PathPrefix
    AgentListQuery --> AgentItems
    NavConfig --> StaticNav
    
    PathPrefix --> VerifyActive
    AgentItems --> DynamicNav
    
    VerifyActive -.active state.-> StaticNav
    VerifyActive -.active state.-> DynamicNav
    VerifyActive -.active state.-> SettingNav
```

**Active Route Detection Logic**:

The sidebar extracts the current route prefix to determine which navigation item should be highlighted:

```typescript
// Extract prefix from pathname
const pathArray = useLocation().pathname.split("/");
const prefix = useMemo(() => {
  const subPath = pathArray[1] ?? "";
  switch (subPath) {
    case "agent":
      return `/${subPath}/${pathArray[2]}`; // e.g., /agent/StrategyAgent
    default:
      return `/${subPath}`; // e.g., /home or /setting
  }
}, [pathArray]);

// Comparison function used in NavLink rendering
const verifyActive = (to: string) => prefix === to;
```

**Prefix Extraction Examples**:
- URL: `/agent/StrategyAgent?id=conv-123` → Prefix: `/agent/StrategyAgent`
- URL: `/home/stock/AAPL` → Prefix: `/home`
- URL: `/setting/general` → Prefix: `/setting`

**Sources**: [frontend/src/root.tsx:1-71]()

### Dynamic Agent List Generation

The sidebar fetches enabled agents and generates navigation links dynamically:

```typescript
const { data: agentList } = useGetAgentList({ enabled_only: "true" });
const agentItems = useMemo(() => {
  return agentList?.map((agent) => ({
    id: agent.agent_name,
    label: agent.display_name,
    to: `/agent/${agent.agent_name}`,
  }));
}, [agentList]);
```

This pattern:
- Queries backend `/api/v1/agents?enabled_only=true` for available agents
- Transforms `AgentInfo[]` into navigation item format
- Renders a `NavLink` for each agent to its respective route
- Updates automatically when agents are enabled/disabled

**Sources**: [frontend/src/root.tsx:53-61]()

## React Router Navigation Hooks

### useNavigate for Programmatic Navigation

Components use `useNavigate()` to trigger route changes from event handlers:

[frontend/src/app/agent/components/agent-view/common-agent-area.tsx:50-51]()
```typescript
const navigate = useNavigate();
const inputValueFromLocation = useLocation().state?.inputValue;
```

**Navigation Patterns in Agent Views**:

1. **SSE-triggered navigation**: Update URL when new conversation starts
```typescript
case "conversation_started":
  navigate(`/agent/${agentName}?id=${data.conversation_id}`, {
    replace: true,
  });
  break;
```

2. **State-clearing navigation**: Remove transient location state after use
```typescript
if (inputValueFromLocation) {
  sendMessage(inputValueFromLocation);
  navigate(".", { replace: true, state: {} });
}
```

3. **Conditional redirects**: Return to home when agent not found
```typescript
if (!agent) return <Navigate to="/" replace />;
```

**Navigation Options**:
- **`replace: true`**: Replace current history entry instead of pushing new one
- **`state: {}`**: Pass data between routes without URL parameters
- **Relative paths**: `"."` navigates to current route (useful for clearing state)

**Sources**: [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:50-184](), [frontend/src/app/agent/chat.tsx:9]()

### useSearchParams for Query String State

URL query parameters manage conversation state across page refreshes:

[frontend/src/app/agent/components/agent-view/common-agent-area.tsx:49]()
```typescript
const conversationId = useSearchParams()[0].get("id") ?? "";
```

**Query Parameter Usage Patterns**:

| Parameter | Route | Purpose | Example |
|-----------|-------|---------|---------|
| `id` | `/agent/:agentName` | Conversation identifier | `?id=conv-550e8400` |
| `enabled_only` | `/market` | Filter agent list | `?enabled_only=true` |

Query parameters enable:
- **Deep linking**: Share URLs that restore specific conversations
- **Browser history**: Back/forward buttons preserve conversation context
- **Bookmarkability**: Conversations persist across browser sessions

**Sources**: [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:49-77]()

### useLocation for Route Inspection

The `useLocation()` hook provides access to current route information:

```typescript
const { pathname } = useLocation();
const pathArray = pathname.split("/");
```

**Location Properties Used**:
- **`pathname`**: Current URL path string (e.g., `/agent/StrategyAgent`)
- **`state`**: Data passed via `navigate(path, { state })` (e.g., `inputValue` from home page)
- **`search`**: Query string (accessed via `useSearchParams` instead)

**Pattern: Extract Agent Name from Path**:
```typescript
const pathArray = pathname.split("/");
const agentName = pathArray[2]; // /agent/:agentName → index 2
```

**Sources**: [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:51]()

## SSE Integration with Navigation

### Conversation Creation Flow

Server-Sent Events trigger navigation when new conversations are created:

**SSE-Driven Navigation Pattern**

```mermaid
sequenceDiagram
    participant User
    participant Input as "ChatInputArea"
    participant SSE as "useSSE Hook"
    participant Backend as "Backend /agents/stream"
    participant Navigate as "navigate()"
    participant Store as "AgentConversationsStore"
    
    User->>Input: Type message (no conversation ID)
    Input->>SSE: sendMessage(text)
    SSE->>Backend: POST { query, agent_name, conversation_id: "" }
    
    Backend-->>SSE: event: conversation_started
    Note over Backend,SSE: data: { conversation_id: "conv-abc123" }
    
    SSE->>Store: dispatchAgentStore(sseData)
    Note over Store: Create new conversation entry
    
    SSE->>Navigate: navigate(`/agent/${agentName}?id=${conversationId}`)
    Note over Navigate: replace: true (no back to empty state)
    
    SSE->>SSE: queryClient.invalidateQueries(conversationList)
    Note over SSE: Update sidebar conversation list
    
    Backend-->>SSE: event: assistant_message
    SSE->>Store: dispatchAgentStore(message)
    
    Backend-->>SSE: event: done
    SSE->>SSE: close()
```

[frontend/src/app/agent/components/agent-view/common-agent-area.tsx:95-104]()
```typescript
const { connect, close, isStreaming } = useSSE({
  url: getServerUrl("/agents/stream"),
  handlers: {
    onData: (sseData: SSEData) => {
      dispatchAgentStore(sseData);
      
      const { event, data } = sseData;
      switch (event) {
        case "conversation_started":
          navigate(`/agent/${agentName}?id=${data.conversation_id}`, {
            replace: true,
          });
          queryClient.invalidateQueries({
            queryKey: API_QUERY_KEYS.CONVERSATION.conversationList,
          });
          break;
      }
    },
  },
});
```

**Key Integration Points**:
1. **URL updates**: `conversation_started` event adds `?id=` parameter
2. **History management**: `replace: true` prevents "back to empty conversation" behavior
3. **Sidebar refresh**: Query invalidation updates conversation list in `AppConversationSheet`
4. **State synchronization**: Store updates and URL changes happen atomically

**Sources**: [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:86-141]()

### Location State for One-Time Messages

Navigation state passes transient data that should not persist in the URL:

[frontend/src/app/agent/components/agent-view/common-agent-area.tsx:51-184]()
```typescript
const inputValueFromLocation = useLocation().state?.inputValue;

useEffect(() => {
  if (inputValueFromLocation) {
    sendMessage(inputValueFromLocation);
    // Clear state after using it once
    navigate(".", { replace: true, state: {} });
  }
}, [inputValueFromLocation, sendMessage, navigate]);
```

**Use Case**: User clicks agent from home page with pre-filled message
1. Home page: `navigate(`/agent/${agentName}`, { state: { inputValue: "Analyze AAPL" } })`
2. Agent page: Detects `location.state.inputValue`, sends message immediately
3. Agent page: Clears state to prevent re-sending on page refresh

**Sources**: [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:51-184]()

## Complete Navigation Flow: Home to Agent Conversation

The following diagram shows the complete flow from clicking an agent on the home page to displaying a streaming conversation:

**End-to-End Agent Navigation Flow**

```mermaid
sequenceDiagram
    participant User
    participant Home as "Home Page<br/>/home"
    participant Router as "React Router"
    participant Chat as "chat.tsx<br/>/agent/:agentName"
    participant Common as "CommonAgentArea"
    participant API as "useGetAgentInfo<br/>useGetConversationHistory"
    participant Store as "AgentConversationsStore"
    participant SSE as "SSE /agents/stream"
    
    User->>Home: Click agent card
    Home->>Router: navigate(`/agent/${agentName}`)
    
    Router->>Chat: Mount with params
    Chat->>Chat: useParams() → agentName
    Chat->>Chat: switch(agentName)
    Note over Chat: Route to CommonAgentArea<br/>or StrategyAgentArea
    
    Chat->>Common: Render CommonAgentArea
    Common->>Common: useSearchParams() → conversationId
    Note over Common: conversationId = "" (new conversation)
    
    Common->>API: useGetAgentInfo(agentName)
    API-->>Common: agent metadata
    
    Common->>Store: setCurConversationId("")
    Common->>Common: Render ChatWelcomeScreen
    Note over Common: No messages yet
    
    User->>Common: Type message and send
    Common->>SSE: connect(AgentStreamRequest)
    Note over SSE: { query, agent_name, conversation_id: "" }
    
    SSE-->>Common: event: conversation_started
    Common->>Router: navigate(`/agent/${agentName}?id=${newConvId}`)
    Common->>Store: dispatchAgentStore(sseData)
    
    SSE-->>Common: event: assistant_message
    Common->>Store: dispatchAgentStore(message)
    
    Common->>Common: Re-render ChatThreadArea
    Common-->>User: Display streaming response
```

**Sources**: [frontend/src/app/agent/chat.tsx:1-24](), [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:44-224]()

## Nested Layouts

### Layout Component Pattern

Layouts wrap groups of related routes with shared UI elements:

**Home Layout Structure**

```mermaid
graph TB
    HomeLayout["home/_layout.tsx<br/>Layout wrapper"]
    
    subgraph "Layout Components"
        Outlet["Outlet component<br/>Renders child routes"]
        StockList["StockList sidebar<br/>Watchlist display"]
    end
    
    subgraph "Child Routes"
        HomeIndex["home.tsx<br/>/home"]
        StockDetail["stock.tsx<br/>/home/stock/:stockId"]
    end
    
    HomeLayout --> StockList
    HomeLayout --> Outlet
    
    Outlet -.renders.-> HomeIndex
    Outlet -.renders.-> StockDetail
    
    HomeIndex --> MainContent1["Agent discovery<br/>Sparkline stocks"]
    StockDetail --> MainContent2["Stock charts<br/>Price history"]
```

The `<Outlet>` component from React Router renders the matched child route while preserving the layout's shared UI.

**Sources**: [frontend/src/routes.ts:12-16]()

### Setting Layout with Navigation

The settings layout demonstrates nested navigation:

**Setting Layout Structure**

```mermaid
graph TB
    SettingLayout["setting/_layout.tsx<br/>Layout with nav sidebar"]
    
    subgraph "Navigation Items"
        ModelsNav["Models<br/>/setting"]
        GeneralNav["General<br/>/setting/general"]
        MemoryNav["Memory<br/>/setting/memory"]
    end
    
    subgraph "Layout Sections"
        Aside["aside element<br/>Navigation sidebar"]
        Main["main element<br/>Content area with Outlet"]
    end
    
    subgraph "Child Routes"
        ModelsPage["models.tsx<br/>Model providers"]
        GeneralPage["general.tsx<br/>General settings"]
        MemoryPage["memory.tsx<br/>Memory settings"]
    end
    
    SettingLayout --> Aside
    SettingLayout --> Main
    
    Aside --> ModelsNav
    Aside --> GeneralNav
    Aside --> MemoryNav
    
    Main --> Outlet["Outlet"]
    
    Outlet -.renders.-> ModelsPage
    Outlet -.renders.-> GeneralPage
    Outlet -.renders.-> MemoryPage
```

[frontend/src/app/setting/_layout.tsx:45-92]()
```typescript
export default function SettingLayout() {
  const location = useLocation();

  return (
    <div className="flex size-full overflow-hidden bg-gray-100">
      {/* Left navigation */}
      <aside className="flex w-52 flex-col gap-4 ...">
        <ItemGroup className="gap-1">
          {settingNavItems.map((navItem) => {
            const isActive = location.pathname === navItem.path;
            return (
              <Item key={navItem.id} variant={isActive ? "muted" : "default"} asChild>
                <NavLink to={navItem.path}>
                  <ItemMedia><Icon className="size-5" /></ItemMedia>
                  <ItemContent><ItemTitle>{navItem.label}</ItemTitle></ItemContent>
                </NavLink>
              </Item>
            );
          })}
        </ItemGroup>
      </aside>

      {/* Right content area */}
      <main className="flex flex-1 overflow-hidden ...">
        <Outlet />
      </main>
    </div>
  );
}
```

**Sources**: [frontend/src/app/setting/_layout.tsx:1-92]()

---

## Advanced Routing Patterns

### Conversation Query Parameters

Agent chat routes support conversation restoration via query parameters:

**Conversation Navigation Pattern**

```mermaid
graph LR
    ConvSheet["AppConversationSheet<br/>Conversation list"]
    NavLink["NavLink component"]
    AgentChat["Agent Chat Page<br/>/agent/:agentName?id={conversationId}"]
    SearchParams["useSearchParams hook"]
    ConvID["Extract conversation ID"]
    
    ConvSheet -->|Click conversation| NavLink
    NavLink -->|to="/agent/{agentName}?id={convId}"| AgentChat
    AgentChat --> SearchParams
    SearchParams --> ConvID
    ConvID -->|Restore conversation| AgentChat
```

[frontend/src/components/valuecell/app-conversation-sheet.tsx:71-73]()
```typescript
<NavLink
  to={`/agent/${conversation.agent_name}?id=${conversation.conversation_id}`}
>
```

This pattern enables:
- **Conversation restoration**: Load specific conversation history
- **Deep linking**: Share URLs to specific conversations
- **Browser history**: Back/forward navigation preserves conversation context

**Sources**: [frontend/src/components/valuecell/app-conversation-sheet.tsx:1-131]()

### Replace Navigation

The `replace` prop prevents creating new history entries:

[frontend/src/app/home/components/stock-list.tsx:42-47]()
```typescript
<StockMenuListItem
  stock={transformedStock}
  to={`/home/stock/${stock.ticker}`}
  isActive={stockTicker === stock.ticker}
  replace={!!stockTicker}  // Replace if already viewing a stock
/>
```

**Navigation Modes**:
- **`replace={false}`** (default): Push new history entry, allows back navigation
- **`replace={true}`**: Replace current entry, prevents history buildup when switching between similar items

**Sources**: [frontend/src/app/home/components/stock-list.tsx:42-47]()

---

## Link Props and Customization

### Common Link Props

React Router's `Link` and `NavLink` components accept several props:

| Prop | Type | Description | Usage |
|------|------|-------------|-------|
| `to` | string | Target path | Required for all links |
| `replace` | boolean | Replace history entry | Prevents back button |
| `state` | object | Navigation state | Pass data between routes |
| `preventScrollReset` | boolean | Preserve scroll position | Keep scroll on navigation |
| `relative` | string | Path resolution | "route" or "path" |
| `reloadDocument` | boolean | Full page reload | Forces browser navigation |

**Sources**: [frontend/src/components/valuecell/menus/stock-menus.tsx:1-177](), [frontend/src/app/home/components/stock-list.tsx:42-47]()

### NavLink-Specific Props

`NavLink` extends `Link` with active state features:

| Prop | Type | Description | Usage |
|------|------|-------------|-------|
| `caseSensitive` | boolean | Case-sensitive matching | Exact path matching |
| `end` | boolean | Exact path match | Prevents child route matches |
| `className` | function | Dynamic class name | `({ isActive }) => string` |
| `style` | function | Dynamic styles | `({ isActive }) => CSSProperties` |

**Example of dynamic styling**:
```typescript
<NavLink
  to="/agent/StrategyAgent"
  className={({ isActive }) => 
    isActive ? "bg-black text-white" : "bg-neutral-200 text-gray-700"
  }
>
  Strategy Agent
</NavLink>
```

**Sources**: [frontend/src/components/valuecell/app-sidebar.tsx:193-234]()

---

## Route Transition Performance

### Code Splitting and Lazy Loading

React Router v7 automatically code-splits route components using dynamic imports. Each route component in the `app/` directory becomes a separate chunk loaded on-demand:

**Bundle Splitting Pattern**

```mermaid
graph TB
    MainBundle["Main Bundle<br/>App shell + routing"]
    
    subgraph "Lazy-Loaded Chunks"
        HomeChunk["home.tsx chunk<br/>Home page code"]
        AgentChunk["chat.tsx chunk<br/>Agent chat code"]
        StrategyChunk["Strategy components<br/>Trading UI code"]
        SettingChunk["Setting pages<br/>Configuration UI"]
    end
    
    MainBundle -.lazy load.-> HomeChunk
    MainBundle -.lazy load.-> AgentChunk
    MainBundle -.lazy load.-> StrategyChunk
    MainBundle -.lazy load.-> SettingChunk
    
    HomeChunk -->|First visit| Download1["Download & parse"]
    AgentChunk -->|Navigate to agent| Download2["Download & parse"]
    StrategyChunk -->|Open strategy modal| Download3["Download & parse"]
```

React Router handles:
- **Automatic chunking**: Each route component becomes a separate bundle
- **Prefetching**: Hover over links prefetches the target route's code
- **Error boundaries**: Failed chunk loads can be caught and handled
- **Loading states**: Display loading UI while chunks download

**Sources**: [frontend/package.json:38-41](), [frontend/src/routes.ts:1-36]()

---

## TypeScript Route Safety

### Type-Safe Route Parameters

While React Router v7 provides runtime parameter extraction, the codebase uses TypeScript for compile-time safety:

**Parameter Type Definitions**

```typescript
// Hypothetical type-safe parameter extraction (pattern used in codebase)
type RouteParams = {
  "/agent/:agentName": { agentName: string };
  "/agent/:agentName/config": { agentName: string };
  "/home/stock/:stockId": { stockId: string };
};

// Usage example from pathname parsing
const pathSegments = pathname.split("/");
const agentName: string = pathSegments[2]; // /agent/:agentName
const stockId: string = pathSegments[3];   // /home/stock/:stockId
```

The codebase consistently uses string type annotations when extracting route parameters to ensure type safety at compile time.

**Sources**: [frontend/src/app/home/components/stock-list.tsx:22](), [frontend/src/components/valuecell/app-sidebar.tsx:130-140]()

---

## Integration Points

### Backend API Endpoints

The Home screen consumes the following backend APIs:

| Endpoint | Method | Purpose | Response Type |
|----------|--------|---------|---------------|
| `/api/v1/agents` | GET | List all registered agents | `AgentInfo[]` |
| `/api/v1/stock/{ticker}/price` | GET | Current price and change | `StockPrice` |
| `/api/v1/stock/{ticker}/history` | GET | Historical price data | `StockHistory` |

**Sources**: [frontend/src/app/home/home.tsx:18-66]()

### Data Flow Summary

```mermaid
graph LR
    subgraph "Backend APIs"
        AgentAPI["/api/v1/agents"]
        StockAPI["/api/v1/stock"]
    end
    
    subgraph "Frontend State"
        ReactQuery["React Query Cache"]
        HomeMemo["useMemo Transforms"]
    end
    
    subgraph "UI Components"
        RecommendList["AgentRecommendList"]
        SuggestionsList["AgentSuggestionsList"]
        SparklineList["SparklineStockList"]
    end
    
    subgraph "User Actions"
        Click["Agent Selection"]
        Navigate["Route Transition"]
    end
    
    AgentAPI --> ReactQuery
    StockAPI --> ReactQuery
    ReactQuery --> HomeMemo
    
    HomeMemo --> RecommendList
    HomeMemo --> SparklineList
    
    RecommendList --> Click
    SuggestionsList --> Click
    Click --> Navigate
```

**Sources**: [frontend/src/app/home/home.tsx:1-170]()

---

