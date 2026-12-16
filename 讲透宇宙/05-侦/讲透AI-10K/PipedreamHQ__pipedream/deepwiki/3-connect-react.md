<!-- source: DeepWiki mcp.deepwiki.com · repo PipedreamHQ/pipedream · page 3 Connect React · fetched 2026-11-19 -->

# Connect React

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/connect-react/CHANGELOG.md](packages/connect-react/CHANGELOG.md)
- [packages/connect-react/README.md](packages/connect-react/README.md)
- [packages/connect-react/package.json](packages/connect-react/package.json)
- [packages/connect-react/src/components/Alert.tsx](packages/connect-react/src/components/Alert.tsx)
- [packages/connect-react/src/components/ComponentForm.tsx](packages/connect-react/src/components/ComponentForm.tsx)
- [packages/connect-react/src/components/Control.tsx](packages/connect-react/src/components/Control.tsx)
- [packages/connect-react/src/components/ControlApp.tsx](packages/connect-react/src/components/ControlApp.tsx)
- [packages/connect-react/src/components/ControlArray.tsx](packages/connect-react/src/components/ControlArray.tsx)
- [packages/connect-react/src/components/ControlHttpRequest.tsx](packages/connect-react/src/components/ControlHttpRequest.tsx)
- [packages/connect-react/src/components/ControlObject.tsx](packages/connect-react/src/components/ControlObject.tsx)
- [packages/connect-react/src/components/ControlSelect.tsx](packages/connect-react/src/components/ControlSelect.tsx)
- [packages/connect-react/src/components/Description.tsx](packages/connect-react/src/components/Description.tsx)
- [packages/connect-react/src/components/Errors.tsx](packages/connect-react/src/components/Errors.tsx)
- [packages/connect-react/src/components/Field.tsx](packages/connect-react/src/components/Field.tsx)
- [packages/connect-react/src/components/InternalComponentForm.tsx](packages/connect-react/src/components/InternalComponentForm.tsx)
- [packages/connect-react/src/components/InternalField.tsx](packages/connect-react/src/components/InternalField.tsx)
- [packages/connect-react/src/components/RemoteOptionsContainer.tsx](packages/connect-react/src/components/RemoteOptionsContainer.tsx)
- [packages/connect-react/src/components/SelectApp.tsx](packages/connect-react/src/components/SelectApp.tsx)
- [packages/connect-react/src/components/SelectComponent.tsx](packages/connect-react/src/components/SelectComponent.tsx)
- [packages/connect-react/src/hooks/customization-context.tsx](packages/connect-react/src/hooks/customization-context.tsx)
- [packages/connect-react/src/hooks/form-context.tsx](packages/connect-react/src/hooks/form-context.tsx)
- [packages/connect-react/src/hooks/form-field-context.tsx](packages/connect-react/src/hooks/form-field-context.tsx)
- [packages/connect-react/src/hooks/frontend-client-context.tsx](packages/connect-react/src/hooks/frontend-client-context.tsx)
- [packages/connect-react/src/hooks/use-app.tsx](packages/connect-react/src/hooks/use-app.tsx)
- [packages/connect-react/src/hooks/use-apps.tsx](packages/connect-react/src/hooks/use-apps.tsx)
- [packages/connect-react/src/hooks/use-components.tsx](packages/connect-react/src/hooks/use-components.tsx)
- [packages/connect-react/src/hooks/use-mounted-ref.ts](packages/connect-react/src/hooks/use-mounted-ref.ts)
- [packages/connect-react/src/hooks/use-paginated-sdk-list.ts](packages/connect-react/src/hooks/use-paginated-sdk-list.ts)
- [packages/connect-react/src/index.ts](packages/connect-react/src/index.ts)
- [packages/connect-react/src/styles/control-styles.ts](packages/connect-react/src/styles/control-styles.ts)
- [packages/connect-react/src/theme.ts](packages/connect-react/src/theme.ts)
- [packages/connect-react/src/types.ts](packages/connect-react/src/types.ts)
- [packages/connect-react/src/utils/component.ts](packages/connect-react/src/utils/component.ts)
- [packages/connect-react/src/utils/pagination.ts](packages/connect-react/src/utils/pagination.ts)
- [packages/connect-react/src/utils/select-styles.ts](packages/connect-react/src/utils/select-styles.ts)
- [packages/connect-react/src/utils/type-guards.ts](packages/connect-react/src/utils/type-guards.ts)

</details>



**@pipedream/connect-react** is a React component library that provides pre-built UI components for embedding Pipedream integration configuration forms in React applications. It allows developers to present end users with forms to configure Pipedream actions and triggers without building custom UIs.

This package consumes the `@pipedream/sdk` browser client (see [BrowserClient (Client-Side)](#2.3)) and renders dynamic forms that adapt based on component prop definitions, handle OAuth flows, load remote options, and validate user input.

For server-side token generation required by this library, see [BackendClient (Server-Side)](#2.2). For information about the underlying Connect API methods, see [Connect API Reference](#2.4).

---

## Architecture Overview

Connect React wraps the browser SDK client in a React context and provides a component-based architecture for rendering integration forms. The library handles complex interactions including OAuth account connection, dynamic prop loading, remote options fetching, and form validation.

### Package Structure

```mermaid
graph TB
    subgraph "Developer Application"
        APP["React Application"]
        BACKEND["Backend Server<br/>(Token Generation)"]
    end
    
    subgraph "@pipedream/connect-react"
        PROVIDER["FrontendClientProvider<br/>Context wrapper"]
        FORM_CONTAINER["ComponentFormContainer<br/>Component loader"]
        FORM["ComponentForm<br/>Form renderer"]
        FORM_CTX["FormContext<br/>State management"]
        CONTROLS["Control Components<br/>Input rendering"]
        SELECTORS["SelectApp/SelectComponent<br/>Pickers"]
        CUSTOMIZE["CustomizeProvider<br/>Theming system"]
    end
    
    subgraph "@pipedream/sdk/browser"
        BROWSER_CLIENT["BrowserClient"]
    end
    
    subgraph "Pipedream Connect API"
        API["api.pipedream.com"]
    end
    
    APP --> BACKEND
    BACKEND -.generates tokens.-> APP
    APP --> PROVIDER
    PROVIDER --> BROWSER_CLIENT
    PROVIDER --> FORM_CONTAINER
    PROVIDER --> SELECTORS
    FORM_CONTAINER --> FORM
    FORM --> FORM_CTX
    FORM_CTX --> CONTROLS
    BROWSER_CLIENT --> API
    CUSTOMIZE -.wraps.-> PROVIDER
    
    style PROVIDER fill:#ffe1f5
    style FORM_CTX fill:#e1f5ff
    style BROWSER_CLIENT fill:#e1ffe1
```

**Sources:** [packages/connect-react/package.json:1-51](), [packages/connect-react/src/index.ts:1-44]()

---

## Core Components

### FrontendClientProvider

The `FrontendClientProvider` component wraps the application and provides the SDK browser client to all descendant components via React context. It also initializes a `QueryClient` for react-query.

```mermaid
graph LR
    APP["Application Root"]
    PROVIDER["FrontendClientProvider"]
    QUERY_CLIENT["QueryClient<br/>(TanStack Query)"]
    CLIENT_CTX["FrontendClientContext"]
    CHILDREN["Child Components"]
    
    APP --> PROVIDER
    PROVIDER --> QUERY_CLIENT
    PROVIDER --> CLIENT_CTX
    CLIENT_CTX -.provides.-> CHILDREN
    QUERY_CLIENT -.wraps.-> CHILDREN
    
    style PROVIDER fill:#ffe1f5
```

The provider expects a `client` prop created via `createFrontendClient` from the SDK and a `tokenCallback` function that fetches tokens from the backend.

**Sources:** [packages/connect-react/src/hooks/frontend-client-context.tsx:1-52]()

### ComponentForm and ComponentFormContainer

`ComponentFormContainer` loads a component by key and renders a `ComponentForm`. The form system dynamically generates fields based on the component's `configurableProps`.

```mermaid
graph TB
    CONTAINER["ComponentFormContainer<br/>componentKey prop"]
    QUERY["useComponent hook<br/>Fetch component definition"]
    FORM["ComponentForm<br/>Render form"]
    FORM_PROVIDER["FormContextProvider<br/>Initialize state"]
    INTERNAL["InternalComponentForm<br/>Render fields"]
    FIELDS["InternalField components<br/>One per configurable prop"]
    
    CONTAINER --> QUERY
    QUERY --> FORM
    FORM --> FORM_PROVIDER
    FORM_PROVIDER --> INTERNAL
    INTERNAL --> FIELDS
    
    style CONTAINER fill:#ffe1f5
    style FORM_PROVIDER fill:#e1f5ff
```

The `ComponentForm` accepts:
- `component`: Component definition from SDK
- `externalUserId`: End user identifier
- `configuredProps`: Current form values (controlled mode)
- `onUpdateConfiguredProps`: Callback for value changes
- `onSubmit`: Optional submit handler
- `propNames`: Filter to specific props
- `oauthAppConfig`: Custom OAuth app IDs

**Sources:** [packages/connect-react/src/components/ComponentForm.tsx:1-52](), [packages/connect-react/src/components/ComponentFormContainer.tsx]()

### SelectApp and SelectComponent

These components provide searchable dropdowns for selecting apps and components (actions/triggers) from the Pipedream registry.

```mermaid
graph TB
    SELECT_APP["SelectApp<br/>App picker"]
    SELECT_COMP["SelectComponent<br/>Action/Trigger picker"]
    
    USE_APPS["useApps hook<br/>Paginated app list"]
    USE_COMPS["useComponents hook<br/>Paginated component list"]
    
    PAGINATED["usePaginatedSdkList<br/>Pagination state"]
    
    SELECT_APP --> USE_APPS
    SELECT_COMP --> USE_COMPS
    USE_APPS --> PAGINATED
    USE_COMPS --> PAGINATED
    
    style SELECT_APP fill:#ffe1f5
    style SELECT_COMP fill:#ffe1f5
```

Both support infinite scroll pagination, search filtering, and can be styled via the customization system.

**Sources:** [packages/connect-react/src/components/SelectApp.tsx:1-241](), [packages/connect-react/src/components/SelectComponent.tsx:1-168](), [packages/connect-react/src/hooks/use-apps.tsx:1-78](), [packages/connect-react/src/hooks/use-components.tsx:1-78]()

---

## Form System Architecture

### FormContext and State Management

The `FormContext` manages all form state including configured prop values, dynamic props, validation errors, and field registration. It provides methods for updating prop values and enabling optional props.

```mermaid
graph TB
    FORM_CTX["FormContext<br/>Central state container"]
    
    subgraph "State"
        CONFIG_PROPS["configuredProps<br/>Current form values"]
        DYN_PROPS["dynamicProps<br/>From reloadProps API"]
        ERRORS["errors<br/>Validation messages"]
        FIELDS["fields<br/>Registered field contexts"]
        OPTIONAL["enabledOptionalProps<br/>Optional prop toggles"]
    end
    
    subgraph "Methods"
        SET_PROP["setConfiguredProp<br/>Update value"]
        SET_OPTIONAL["optionalPropSetEnabled<br/>Toggle optional prop"]
        REGISTER["registerField<br/>Register field context"]
    end
    
    FORM_CTX --> CONFIG_PROPS
    FORM_CTX --> DYN_PROPS
    FORM_CTX --> ERRORS
    FORM_CTX --> FIELDS
    FORM_CTX --> OPTIONAL
    FORM_CTX --> SET_PROP
    FORM_CTX --> SET_OPTIONAL
    FORM_CTX --> REGISTER
    
    style FORM_CTX fill:#e1f5ff
```

The context tracks validation state with `isValid`, manages loading states with `dynamicPropsQueryIsFetching`, and prevents cascading re-queries with `queryDisabledIdx`.

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:1-760]()

### Dynamic Props and ReloadProps

When a prop has `reloadProps: true`, changing its value triggers a call to the Connect API's `reloadProps` endpoint, which can return new `dynamicProps` containing additional configurable props.

```mermaid
sequenceDiagram
    participant User
    participant FormContext
    participant ReactQuery
    participant SDK
    participant API
    
    User->>FormContext: Change prop value
    FormContext->>FormContext: setReloadPropIdx(idx)
    FormContext->>ReactQuery: Query enabled
    ReactQuery->>SDK: components.reloadProps()
    SDK->>API: POST /components/reload
    API-->>SDK: dynamicProps response
    SDK-->>ReactQuery: Result
    ReactQuery-->>FormContext: Update dynamicProps
    FormContext->>FormContext: Merge configurableProps
    FormContext->>User: Render new fields
```

The query key for reloadProps includes only props with `reloadProps: true` to prevent unnecessary refetches:

[packages/connect-react/src/hooks/form-context.tsx:209-223]()

The reloadProps mechanism allows for conditional field display based on previous selections (e.g., showing database-specific fields after selecting a database).

**Sources:** [packages/connect-react/src/hooks/form-context.tsx:200-271]()

### Validation System

Validation occurs at multiple levels:

1. **Type-specific validation** in `utils/component.ts`:
   - `appPropErrors`: Validates OAuth tokens and custom fields
   - `stringPropErrors`: Checks required strings
   - `integerPropErrors`: Validates number ranges
   - `arrayPropErrors`: Ensures non-empty arrays
   - `booleanPropErrors`: Checks boolean presence

2. **Form-level validation** in `FormContext`:
   - Tracks errors per prop name in `errors` state
   - Computes `isValid` flag
   - Maintains `propsNeedConfiguring` list

3. **SDK error handling**:
   - Parses error responses from API
   - Displays as Alert components
   - Controlled by `enableDebugging` flag

**Sources:** [packages/connect-react/src/utils/component.ts:1-199](), [packages/connect-react/src/hooks/form-context.tsx:317-356](), [packages/connect-react/src/hooks/form-context.tsx:624-730]()

---

## Control Components

### Control Routing

The `Control` component routes to the appropriate input component based on prop type:

```mermaid
graph TB
    CONTROL["Control<br/>Router component"]
    
    REMOTE["RemoteOptionsContainer<br/>prop.remoteOptions"]
    OPTIONS["ControlSelect<br/>prop.options defined"]
    APP["ControlApp<br/>type: app"]
    BOOLEAN["ControlBoolean<br/>type: boolean"]
    INPUT["ControlInput<br/>type: string/integer"]
    ARRAY["ControlArray<br/>type: string[]"]
    OBJECT["ControlObject<br/>type: object"]
    SQL["ControlSql<br/>type: sql"]
    HTTP["ControlHttpRequest<br/>type: http_request"]
    
    CONTROL --> REMOTE
    CONTROL --> OPTIONS
    CONTROL --> APP
    CONTROL --> BOOLEAN
    CONTROL --> INPUT
    CONTROL --> ARRAY
    CONTROL --> OBJECT
    CONTROL --> SQL
    CONTROL --> HTTP
    
    style CONTROL fill:#e1f5ff
```

**Sources:** [packages/connect-react/src/components/Control.tsx:1-93]()

### ControlApp - OAuth Account Connection

`ControlApp` handles OAuth account selection and connection. It displays existing accounts in a dropdown and provides a "Connect new account" option that initiates the OAuth flow.

The component:
1. Fetches accounts via `useAccounts` hook with optional `oauthAppId`
2. Displays accounts in a `react-select` dropdown
3. On "Connect new account", calls `client.connectAccount()` which opens an iframe
4. After successful connection, refetches accounts and updates the form value

**Sources:** [packages/connect-react/src/components/ControlApp.tsx:1-237]()

### ControlSelect - Dropdown with Options

`ControlSelect` renders dropdowns for props with static options or remote options. It handles:

- Single and multi-select (`type.endsWith("[]")`)
- Label-value format (`__lv` wrapper)
- Creatable options for remote options
- Load more button for paginated options
- Dark mode theming

The component sanitizes options to ensure consistent `{label, value}` format and wraps selected values in `__lv` format when they have labels.

**Sources:** [packages/connect-react/src/components/ControlSelect.tsx:1-308]()

### ControlHttpRequest - HTTP Request Builder

`ControlHttpRequest` provides a structured UI for building HTTP requests:

| Section | Fields | Purpose |
|---------|--------|---------|
| URL | Method dropdown, URL input | Define request endpoint |
| Headers | Key-value pairs | Add custom headers |
| Body | Content type dropdown, textarea | Configure request body |

The component serializes to the format expected by the component runtime:

[packages/connect-react/src/components/ControlHttpRequest.tsx:37-55]()

**Sources:** [packages/connect-react/src/components/ControlHttpRequest.tsx:1-479]()

### ControlArray and ControlObject

These components allow dynamic addition/removal of array items and object key-value pairs:

- **ControlArray**: Multiple text inputs with "Add more" button
- **ControlObject**: Key-value pairs for building objects

Both follow a similar pattern of managing local state that syncs with form state on change.

**Sources:** [packages/connect-react/src/components/ControlArray.tsx:1-181](), [packages/connect-react/src/components/ControlObject.tsx:1-256]()

---

## Remote Options System

`RemoteOptionsContainer` handles asynchronous loading of dropdown options via the Connect API's `configureProp` endpoint.

```mermaid
graph TB
    CONTAINER["RemoteOptionsContainer"]
    QUERY["useQuery<br/>components.configureProp"]
    STATE["Local State"]
    SELECT["ControlSelect<br/>Render dropdown"]
    
    subgraph "State Management"
        OPTIONS["accumulatedData<br/>Accumulated options"]
        CONTEXT["context/nextContext<br/>Pagination tokens"]
        PAGE["page<br/>Current page number"]
        LOADING["canLoadMore<br/>More available?"]
    end
    
    subgraph "Effects"
        RESET["Reset on account change"]
        PAGINATE["Load more pagination"]
        DEDUP["Deduplicate options"]
    end
    
    CONTAINER --> QUERY
    CONTAINER --> STATE
    STATE --> OPTIONS
    STATE --> CONTEXT
    STATE --> PAGE
    STATE --> LOADING
    QUERY --> DEDUP
    DEDUP --> OPTIONS
    OPTIONS --> SELECT
    
    RESET -.monitors.-> STATE
    PAGINATE -.increments.-> PAGE
    
    style CONTAINER fill:#e1f5ff
```

### Query Enablement Logic

The query is conditionally enabled based on:

1. `queryDisabledIdx`: Only query if all preceding props are configured
2. Account prop: If an app prop exists, it must be set
3. `disableQueryDisabling`: Override for debugging

[packages/connect-react/src/components/RemoteOptionsContainer.tsx:177-186]()

### Pagination and Context

The component maintains pagination state:
- `page`: Current page number
- `context`: Opaque token from previous response
- `nextContext`: Token for next page from current response

When props change, pagination resets:

[packages/connect-react/src/components/RemoteOptionsContainer.tsx:332-352]()

### Account Change Handling

When the account prop changes, the component:
1. Clears the field value
2. Refetches options with new account context
3. Resets pagination state

This prevents stale options from a previous account.

**Sources:** [packages/connect-react/src/components/RemoteOptionsContainer.tsx:1-427]()

---

## Customization System

### Theme Architecture

The theme system provides consistent styling across all components:

```mermaid
graph TB
    THEME["Theme Object"]
    
    subgraph "Theme Properties"
        COLORS["colors<br/>Color palette"]
        SPACING["spacing<br/>Layout units"]
        RADIUS["borderRadius<br/>Border rounding"]
        SHADOWS["boxShadow<br/>Shadow styles"]
    end
    
    subgraph "Color Categories"
        PRIMARY["primary colors<br/>Brand colors"]
        NEUTRAL["neutral0-90<br/>Grayscale"]
        DANGER["danger/dangerLight<br/>Error states"]
        OPTION["option* colors<br/>Dropdown states"]
    end
    
    THEME --> COLORS
    THEME --> SPACING
    THEME --> RADIUS
    THEME --> SHADOWS
    
    COLORS --> PRIMARY
    COLORS --> NEUTRAL
    COLORS --> DANGER
    COLORS --> OPTION
    
    style THEME fill:#e1ffe1
```

The `defaultTheme` provides a complete baseline, while `unstyledTheme` removes all styling:

[packages/connect-react/src/theme.ts:106-157]()

**Sources:** [packages/connect-react/src/theme.ts:1-204]()

### CustomizeProvider

`CustomizeProvider` wraps the application and accepts customization configuration:

| Property | Type | Purpose |
|----------|------|---------|
| `theme` | `CustomThemeConfig` | Override theme values |
| `styles` | `CustomStylesConfig` | Component-specific styles |
| `classNames` | `CustomClassNamesConfig` | Component class names |
| `classNamePrefix` | `string` | Prefix for all classes |
| `components` | `CustomComponentsConfig` | Replace components |
| `unstyled` | `boolean` | Remove all default styles |

The customization system uses a context-based approach where components call `useCustomize()` to access:

- `getProps()`: Merges base styles with custom styles
- `getClassNames()`: Computes final class names
- `getComponents()`: Returns component overrides
- `theme`: Resolved theme object

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:1-336]()

### React-Select Customization

The library uses `react-select` for dropdowns, requiring special handling for customization:

```mermaid
graph TB
    CUSTOMIZE["useCustomize hook"]
    SELECT_OBJ["select object"]
    
    subgraph "Select Customization"
        PREFIX["getClassNamePrefix"]
        CLASSES["getClassNames"]
        COMPS["getComponents"]
        STYLES["getStyles"]
        PROPS["getProps"]
    end
    
    subgraph "Base Styles"
        BASE["createBaseSelectStyles"]
        COLORS["resolveSelectColors"]
    end
    
    CUSTOMIZE --> SELECT_OBJ
    SELECT_OBJ --> PREFIX
    SELECT_OBJ --> CLASSES
    SELECT_OBJ --> COMPS
    SELECT_OBJ --> STYLES
    SELECT_OBJ --> PROPS
    
    STYLES --> BASE
    BASE --> COLORS
    
    style CUSTOMIZE fill:#e1f5ff
```

Each select component (ControlApp, ControlSelect, SelectApp, SelectComponent) calls `select.getProps()` to merge base dark-mode-compatible styles with user customizations.

**Sources:** [packages/connect-react/src/hooks/customization-context.tsx:179-255](), [packages/connect-react/src/utils/select-styles.ts:1-132]()

### Dark Mode Support

The color resolution system supports dark mode by using theme colors directly without hardcoded fallbacks:

[packages/connect-react/src/utils/select-styles.ts:28-53]()

Components can override `optionHover`, `optionSelected`, and `appIconBackground` for custom dark mode behavior.

**Sources:** [packages/connect-react/src/utils/select-styles.ts:1-132]()

---

## Integration with Connect API

The library makes the following Connect API calls through the SDK:

| Component/Hook | API Method | Purpose |
|----------------|------------|---------|
| `useApp` | `apps.retrieve()` | Get app definition |
| `useApps` | `apps.list()` | List available apps |
| `useComponent` | `components.retrieve()` | Get component definition |
| `useComponents` | `components.list()` | List actions/triggers |
| `useAccounts` | `accounts.list()` | List user accounts |
| `ControlApp` | `connectAccount()` | OAuth flow |
| `FormContext` | `components.reloadProps()` | Dynamic props |
| `RemoteOptionsContainer` | `components.configureProp()` | Remote options |

All API calls use the `BrowserClient` which automatically manages token refresh via the `tokenCallback`.

**Sources:** [packages/connect-react/src/hooks/use-app.tsx:1-29](), [packages/connect-react/src/hooks/use-apps.tsx:1-78](), [packages/connect-react/src/hooks/use-components.tsx:1-78](), [packages/connect-react/src/hooks/use-accounts.tsx](), [packages/connect-react/src/components/ControlApp.tsx:128-142](), [packages/connect-react/src/hooks/form-context.tsx:228-271](), [packages/connect-react/src/components/RemoteOptionsContainer.tsx:188-236]()

---

