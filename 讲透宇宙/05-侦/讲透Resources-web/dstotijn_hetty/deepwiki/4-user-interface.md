<!-- source: DeepWiki mcp.deepwiki.com · repo dstotijn/hetty · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/.eslintrc.json](admin/.eslintrc.json)
- [admin/next.config.js](admin/next.config.js)
- [admin/package.json](admin/package.json)
- [admin/src/pages/_app.tsx](admin/src/pages/_app.tsx)
- [admin/src/pages/index.tsx](admin/src/pages/index.tsx)
- [admin/src/pages/proxy/index.tsx](admin/src/pages/proxy/index.tsx)
- [admin/src/pages/proxy/logs/index.tsx](admin/src/pages/proxy/logs/index.tsx)
- [admin/tsconfig.json](admin/tsconfig.json)
- [admin/yarn.lock](admin/yarn.lock)

</details>



This document provides a comprehensive overview of Hetty's web-based admin interface, focusing on its architecture, components, and key features. For information about the HTTP proxy implementation itself, see [HTTP Proxy and MITM](#3.2), and for storage mechanisms, see [Database and Storage](#3.3).

## UI Technologies

Hetty's admin interface is built as a modern single-page application (SPA) using the following technologies:

| Technology | Purpose |
|------------|---------|
| Next.js | React framework for the admin interface |
| Material UI | Component library for UI elements |
| Apollo Client | GraphQL client for data fetching |
| Emotion | CSS-in-JS styling solution |
| Monaco Editor | Code editor for HTTP requests |

Sources: [admin/package.json:13-32]()

## UI Architecture

### Overall Structure

The admin interface follows a standard Next.js application structure with centralized state management through React Context API and data fetching via GraphQL.

```mermaid
flowchart TD
    subgraph "Admin UI Architecture"
        Browser["Web Browser"] --> NextApp["Next.js App (_app.tsx)"]
        
        NextApp --> ApolloProvider["Apollo Provider"]
        NextApp --> ContextProviders["Context Providers"]
        NextApp --> ThemeProvider["MUI Theme Provider"]
        
        ApolloProvider --> GraphQLAPI["GraphQL API"]
        
        ContextProviders --> ActiveProjectContext["Active Project Context"]
        ContextProviders --> InterceptedRequestsContext["Intercepted Requests Context"]
        
        NextApp --> Pages["Pages (index, proxy, etc.)"]
        Pages --> Layout["Layout Component"]
        
        Layout --> MainContent["Main Content (Page-specific)"]
        Layout --> Navigation["Navigation"]
    end
```

Sources: [admin/src/pages/_app.tsx:1-46]()

### Page Structure

The admin interface is organized into several main pages, each serving a specific function:

```mermaid
flowchart LR
    subgraph "Page Structure"
        Home["Home (/)"] --> Projects["Projects (/projects)"]
        Home --> Proxy["Proxy Setup (/proxy)"]
        Proxy --> ProxyLogs["Proxy Logs (/proxy/logs)"]
        Proxy --> Intercept["Request Interception (/proxy/intercept)"]
        Projects --> ProjectDetails["Project Details (/projects/[id])"]
        Home --> Sender["Request Sender (/sender)"]
        Home --> Scope["Scope Configuration (/scope)"]
    end
```

Sources: [admin/src/pages/index.tsx:1-56](), [admin/src/pages/proxy/index.tsx:1-22](), [admin/src/pages/proxy/logs/index.tsx:1-13]()

### Component Structure

Hetty's UI uses a hierarchical component structure to organize functionality:

```mermaid
component
    subgraph "Component Hierarchy"
        App["App Component (_app.tsx)"] --> Layout["Layout Component"]
        Layout --> NavBar["Navigation Bar"]
        Layout --> PageContent["Page Content"]
        
        PageContent --> RequestLogs["Request Logs Component"]
        PageContent --> RequestInterceptor["Request Interceptor"]
        PageContent --> RequestSender["Request Sender"]
        PageContent --> ProjectManagement["Project Management"]
        PageContent --> ScopeSettings["Scope Settings"]
        
        RequestLogs --> RequestTable["Request Table"]
        RequestLogs --> RequestDetails["Request Details"]
        RequestLogs --> ResponseViewer["Response Viewer"]
        
        RequestInterceptor --> InterceptRules["Intercept Rules"]
        RequestInterceptor --> InterceptedList["Intercepted Requests List"]
        RequestInterceptor --> RequestEditor["Request Editor"]
        
        RequestSender --> HttpMethodSelector["HTTP Method Selector"]
        RequestSender --> UrlInput["URL Input"]
        RequestSender --> HeadersEditor["Headers Editor"]
        RequestSender --> BodyEditor["Body Editor"]
    end
```

Sources: [admin/src/pages/_app.tsx:24-46]()

## Key UI Features

### Layout System

All pages in the admin interface share a common layout that provides consistent navigation and structure. The Layout component accepts a `page` enum to indicate which section is active and renders the appropriate content.

```mermaid
flowchart TD
    subgraph "Layout System"
        LayoutComponent["Layout Component"] --> AppBar["App Bar"]
        LayoutComponent --> Drawer["Navigation Drawer"]
        LayoutComponent --> MainContent["Main Content Area"]
        LayoutComponent --> StatusBar["Status Bar"]
        
        AppBar --> ProjectSelector["Project Selector"]
        AppBar --> Title["Page Title"]
        AppBar --> ActionButtons["Action Buttons"]
        
        Drawer --> NavItems["Navigation Items"]
        NavItems --> HomeLink["Home"]
        NavItems --> ProjectsLink["Projects"]
        NavItems --> ProxyLink["Proxy"]
        NavItems --> LogsLink["Logs"]
        NavItems --> SenderLink["Sender"]
        NavItems --> ScopeLink["Scope"]
    end
```

Sources: [admin/src/pages/index.tsx:11-52](), [admin/src/pages/proxy/logs/index.tsx:6-8](), [admin/src/pages/proxy/index.tsx:10-17]()

### State Management

The admin interface uses React Context API for global state management:

| Context | Purpose |
|---------|---------|
| ActiveProjectContext | Manages the currently selected project |
| InterceptedRequestsContext | Manages intercepted HTTP requests |
| Apollo Client | Manages GraphQL query/mutation state |

Sources: [admin/src/pages/_app.tsx:9-11](), [admin/src/pages/_app.tsx:35-41]()

### GraphQL Integration

Hetty's admin interface uses Apollo Client to communicate with the backend GraphQL API:

```mermaid
sequenceDiagram
    participant UI as "Admin UI Components"
    participant Apollo as "Apollo Client"
    participant API as "GraphQL API"
    participant Backend as "Hetty Backend Services"
    
    UI->>Apollo: Execute query/mutation
    Apollo->>API: HTTP request
    API->>Backend: Process request
    Backend->>API: Return data
    API->>Apollo: Return response
    Apollo->>UI: Update UI with data
```

Sources: [admin/src/pages/_app.tsx:26](), [admin/src/pages/_app.tsx:34]()

## UI Workflow Examples

### HTTP Request Logs

The Request Logs page shows HTTP traffic captured by the proxy:

```mermaid
flowchart TD
    subgraph "Request Logs Workflow"
        User["User"] -->|"Views"| LogsPage["Proxy Logs Page"]
        LogsPage -->|"Displays"| RequestTable["Request Table"]
        RequestTable -->|"Lists"| RequestItems["Request Items"]
        RequestItems -->|"Click"| RequestDetails["Request/Response Details"]
        RequestDetails -->|"Shows"| RequestView["Request View"]
        RequestDetails -->|"Shows"| ResponseView["Response View"]
        RequestView -->|"Contains"| Headers["Headers"]
        RequestView -->|"Contains"| Body["Request Body"]
        ResponseView -->|"Contains"| StatusCode["Status Code"]
        ResponseView -->|"Contains"| ResponseHeaders["Response Headers"]
        ResponseView -->|"Contains"| ResponseBody["Response Body"]
    end
```

Sources: [admin/src/pages/proxy/logs/index.tsx:1-13]()

### Project Management

Projects provide a way to organize different testing sessions:

```mermaid
flowchart TD
    subgraph "Project Management Workflow"
        User["User"] -->|"Visits"| ProjectsPage["Projects Page"]
        ProjectsPage -->|"Shows"| ProjectList["Project List"]
        ProjectsPage -->|"Create"| NewProject["New Project Dialog"]
        NewProject -->|"Submit"| CreateProject["Create Project Mutation"]
        ProjectList -->|"Select"| ActiveProject["Set Active Project"]
        ProjectList -->|"Delete"| DeleteProject["Delete Project"]
    end
```

Sources: [admin/src/pages/_app.tsx:35]()

## UI Components Deep Dive

### Material UI Integration

Hetty uses Material UI (MUI) v5 for UI components, with a custom theme for consistent styling:

```mermaid
flowchart TD
    subgraph "Material UI Integration"
        ThemeProvider["ThemeProvider"] -->|"Applies"| Theme["Custom Theme"]
        Theme -->|"Defines"| ColorPalette["Color Palette"]
        Theme -->|"Defines"| Typography["Typography"]
        Theme -->|"Defines"| Spacing["Spacing"]
        Theme -->|"Defines"| ComponentStyles["Component Styles"]
        
        Components["MUI Components"] -->|"Use"| Theme
        Components -->|"Include"| Buttons["Buttons"]
        Components -->|"Include"| Tables["Tables"]
        Components -->|"Include"| Tabs["Tabs"]
        Components -->|"Include"| TextFields["Text Fields"]
        Components -->|"Include"| Dialogs["Dialogs"]
    end
```

Sources: [admin/src/pages/_app.tsx:3-4](), [admin/src/pages/_app.tsx:37-38]()

### Monaco Editor

The admin interface uses Monaco Editor (the same editor that powers VS Code) for editing request bodies and viewing response data with syntax highlighting:

| Feature | Description |
|---------|-------------|
| Syntax Highlighting | For JSON, HTML, XML, and other formats |
| Request Editing | Editing request bodies before sending |
| Response Viewing | Viewing formatted response data |
| Code Completion | Intelligent code suggestions |

Sources: [admin/package.json:18-19](), [admin/package.json:27]()

## Development Guidelines

### Project Structure

The admin UI follows a structured organization pattern:

```
admin/
├── src/
│   ├── pages/            # Next.js pages
│   ├── features/         # Feature components
│   ├── lib/              # Utility functions
│   │   ├── graphql/      # GraphQL queries/mutations
│   │   ├── mui/          # Material UI customization
│   │   └── contexts/     # React contexts
│   └── components/       # Reusable UI components
```

Sources: [admin/tsconfig.json:1-26]()

### Data Flow

Data flows through the UI in a predictable pattern:

```mermaid
flowchart LR
    subgraph "UI Data Flow"
        User["User Action"] -->|"Triggers"| Event["Event Handler"]
        Event -->|"Executes"| GraphQLOp["GraphQL Operation"]
        GraphQLOp -->|"Updates"| Cache["Apollo Cache"]
        Cache -->|"Updates"| ReactState["React State/Context"]
        ReactState -->|"Re-renders"| Components["UI Components"]
        Components -->|"Displays to"| UserView["User View"]
    end
```

Sources: [admin/package.json:14]()

## Conclusion

Hetty's admin interface provides a modern, feature-rich UI for interacting with the HTTP toolkit's capabilities. The Next.js and Material UI foundation offers a responsive and intuitive experience, while Apollo Client integration enables efficient data exchange with the backend GraphQL API.

For more details on specific UI features, refer to the corresponding feature documentation pages: [Request Logs UI](#4.2), [Request Sender](#4.3), [Request Interception](#4.4), and [Project Management](#4.5).

---

