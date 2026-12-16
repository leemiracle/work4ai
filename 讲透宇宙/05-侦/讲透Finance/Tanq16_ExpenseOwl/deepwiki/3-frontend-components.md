<!-- source: DeepWiki mcp.deepwiki.com · repo Tanq16/ExpenseOwl · page 3 Frontend Components · fetched 2026-11-12 -->

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/notifications.yml](.github/workflows/notifications.yml)
- [internal/web/templates/index.html](internal/web/templates/index.html)
- [internal/web/templates/settings.html](internal/web/templates/settings.html)
- [internal/web/templates/style.css](internal/web/templates/style.css)
- [internal/web/templates/table.html](internal/web/templates/table.html)
- [scripts/mock-data-populate.sh](scripts/mock-data-populate.sh)

</details>



This page documents the frontend architecture of ExpenseOwl, explaining the organization and interaction of its web-based user interface components. For information about backend components, see [Backend Components](#4).

## Overview

ExpenseOwl's frontend is a simple yet complete web interface that allows users to track, visualize, and manage their expenses. The frontend is built with vanilla JavaScript (no framework), HTML templates, and CSS, following a progressive web app approach.

```mermaid
graph TD
    User(("User"))
    
    subgraph "Views"
        Dashboard["Dashboard View"]
        TableView["Table View"]
        SettingsView["Settings View"]
    end
    
    subgraph "Core Components"
        ChartViz["Chart Visualization"]
        ExpForm["Expense Form"]
        TableComp["Expense Table"]
        MonthNav["Month Navigation"]
        CatMgmt["Category Management"]
        ImportExport["Import/Export"]
        ThemeSystem["Theme System"]
    end
    
    User --> Dashboard
    User --> TableView
    User --> SettingsView
    
    Dashboard --> ChartViz
    Dashboard --> ExpForm
    Dashboard --> MonthNav
    
    TableView --> TableComp
    TableView --> ExpForm
    TableView --> MonthNav
    
    SettingsView --> CatMgmt
    SettingsView --> ImportExport
    
    ChartViz --> API("API Requests")
    ExpForm --> API
    TableComp --> API
    MonthNav --> API
    CatMgmt --> API
    ImportExport --> API
```

Sources: [internal/web/templates/index.html](), [internal/web/templates/table.html](), [internal/web/templates/settings.html]()

## HTML Templates

ExpenseOwl uses three main HTML templates that correspond to the primary views of the application:

| Template | Purpose | Key Components |
|----------|---------|----------------|
| index.html | Dashboard with chart visualization | Pie chart, expense form, month navigation |
| table.html | Tabular view of expenses | Sortable table, editing/deletion controls |
| settings.html | Configuration interface | Category management, currency settings, import/export |

Each template includes a common header with navigation links to switch between views, and they share styling from a single CSS file.

```mermaid
classDiagram
    class "index.html" {
        +chartPieChart
        +expenseForm
        +monthNavigation
        +formMessage
    }
    
    class "table.html" {
        +tableContainer
        +expenseForm
        +monthNavigation
        +deleteModal
    }
    
    class "settings.html" {
        +categoriesManager
        +currencySelect
        +startDateInput
        +importExportTools
    }
    
    class "style.css" {
        +darkTheme
        +lightTheme
        +responsiveStyles
        +componentStyles
    }
    
    "index.html" --> "style.css"
    "table.html" --> "style.css"
    "settings.html" --> "style.css"
```

Sources: [internal/web/templates/index.html](), [internal/web/templates/table.html](), [internal/web/templates/settings.html](), [internal/web/templates/style.css]()

## Key Frontend Components

### Navigation System

The navigation system includes:

1. **View Navigation Bar** - Allows switching between dashboard, table, and settings views
2. **Month Navigation** - Enables browsing expenses by month with previous/next buttons

The month navigation component is present in both the dashboard and table views, providing a consistent way to filter expenses by time period.

```javascript
// Month navigation example from index.html
document.getElementById('prevMonth').addEventListener('click', () => {
    currentDate = new Date(
        currentDate.getFullYear(),
        currentDate.getMonth() - 1,
        1
    );
    updateMonthDisplay();
    updateChartAndLegend();
});
```

Sources: [internal/web/templates/index.html:426-447](), [internal/web/templates/table.html:30-34]()

### Expense Form

The expense form component appears in both the dashboard and table views. It allows users to:

1. Add new expenses
2. Edit existing expenses (when accessed from the table view)

The form includes fields for name, category, amount, and date, and submits data via API requests to the backend.

```mermaid
flowchart TD
    UserInput["User Input"] --> ExpenseForm["Expense Form"]
    ExpenseForm --> FormValidation["Validate Form Data"]
    FormValidation --> |"Valid"| APIRequest["PUT /expense API Request"]
    FormValidation --> |"Invalid"| ShowError["Show Error Message"]
    APIRequest --> |"Success"| RefreshData["Refresh Data Display"]
    APIRequest --> |"Error"| ShowAPIError["Show API Error Message"]
```

Sources: [internal/web/templates/index.html:73-110](), [internal/web/templates/table.html:36-72]()

### Chart Visualization

The dashboard view includes a pie chart visualization powered by Chart.js. The chart:

1. Displays expenses grouped by category
2. Updates dynamically when navigating between months
3. Features interactive custom legend with toggle functionality

The chart component relies on several helper functions to process and format data:

| Function | Purpose |
|----------|---------|
| `calculateCategoryBreakdown()` | Groups expenses by category and calculates percentages |
| `createPieChart()` | Renders the Chart.js pie chart with configuration |
| `updateLegend()` | Creates and updates the interactive legend elements |
| `toggleCategory()` | Enables showing/hiding categories in the visualization |

Sources: [internal/web/templates/index.html:49-56](), [internal/web/templates/index.html:143-301]()

### Table Component

The table view provides a detailed list of expenses with the following features:

1. Tabular presentation of all expenses for the selected month
2. Edit and delete functions for each expense entry
3. Sorting capability (by date by default)
4. Confirmation modal for delete operations

```javascript
// Table creation from table.html
function createTable(expenses) {
    if (expenses.length === 0) {
        return `<div class="no-data">No expenses recorded for this month</div>`;
    }
    return `
        <table class="expense-table">
            <thead>...</thead>
            <tbody>
                ${expenses.map(expense => `
                    <tr>
                        <td>${expense.name}</td>
                        <td>${expense.category}</td>
                        <td class="amount">${formatCurrency(expense.amount)}</td>
                        <td class="date-column">${formatDateFromUTC(expense.date)}</td>
                        <td>
                            <button class="delete-button" onclick="editExpense('${expense.id}', ...)">
                                <i class="fa-solid fa-pen-to-square"></i>
                            </button>
                            <button class="delete-button" onclick="showDeleteModal('${expense.id}')">
                                <i class="fa-solid fa-trash-can"></i>
                            </button>
                        </td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}
```

Sources: [internal/web/templates/table.html:75-77](), [internal/web/templates/table.html:195-230]()

### Category Management

The settings view includes a category management system that allows users to:

1. Add new expense categories
2. Remove existing categories
3. Reorder categories using drag and drop
4. Save category changes to the configuration

The component uses modern browser drag-and-drop APIs for intuitive reordering.

```mermaid
flowchart TD
    User --> |"Add"| AddCategory["addCategory()"]
    User --> |"Remove"| RemoveCategory["removeCategory()"]
    User --> |"Reorder"| DragDrop["Drag & Drop Handlers"]
    User --> |"Save"| SaveCategories["saveCategories()"]
    
    AddCategory --> RenderCategories["renderCategories()"]
    RemoveCategory --> RenderCategories
    DragDrop --> RenderCategories
    
    SaveCategories --> API["PUT /categories/edit API"]
```

Sources: [internal/web/templates/settings.html:30-44](), [internal/web/templates/settings.html:142-292]()

### Import/Export System

The settings view provides an import/export system that allows users to:

1. Export expenses as CSV or JSON
2. Import expenses from CSV or JSON files
3. View summaries of import results

The frontend handles file selection and uploads, while the backend processes the files and returns results.

Sources: [internal/web/templates/settings.html:70-92](), [internal/web/templates/settings.html:386-442]()

### Currency and Start Date Settings

The settings view includes configuration options for:

1. Currency symbol selection
2. Start date selection for custom monthly periods

These settings affect how expenses are displayed and how the month navigation works.

Sources: [internal/web/templates/settings.html:46-68](), [internal/web/templates/settings.html:294-356]()

## Styling and Theme System

ExpenseOwl uses a CSS-based theme system with the following features:

1. Dark mode by default
2. Light mode based on system preferences
3. Responsive design that adapts to different screen sizes

### Theme Variables

The application uses CSS variables for theming:

```css
:root {
    /* Dark mode - modern dark blue theme */
    --bg-primary: #081528;
    --bg-secondary: #101f3b;
    --text-primary: #f4f4f4;
    --text-secondary: #b3b3b3;
    --border: #1a365d;
    --accent: #69afde;
}

@media (prefers-color-scheme: light) {
    :root {
        --bg-primary: #f2e5d7;
        --bg-secondary: #faecdd;
        --text-primary: #2e2e2e;
        --text-secondary: #3e3e3e;
        --border: #e6ddd4;
        --accent: #69afde;
    }
}
```

### Responsive Design

The application uses media queries to adapt the UI for different screen sizes:

```mermaid
flowchart TD
    CSS["style.css"] --> BaseStyles["Base Styles"]
    CSS --> ThemeSystem["Theme Variables"]
    CSS --> MediaQueries["Media Queries"]
    
    ThemeSystem --> DarkTheme["Dark Theme (Default)"]
    ThemeSystem --> LightTheme["Light Theme (prefers-color-scheme)"]
    
    MediaQueries --> Desktop["Desktop Styles"]
    MediaQueries --> Tablet["Tablet Styles"]
    MediaQueries --> Mobile["Mobile Styles (max-width: 768px)"]
```

For mobile devices (screens narrower than 768px), the application makes several adjustments:
- Chart container switches to vertical layout
- Date column is hidden in the expense table
- Navigation buttons use more compact spacing
- Currency and import/export sections use vertical layout

Sources: [internal/web/templates/style.css:1-20](), [internal/web/templates/style.css:555-641]()

## Progressive Web App Features

ExpenseOwl implements Progressive Web App (PWA) features to enable offline access and app-like installation:

1. **Service Worker** - Enables offline functionality and caching
2. **Web App Manifest** - Provides metadata for installation

The service worker is registered in the index.html file:

```javascript
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js');
    });
}
```

Sources: [internal/web/templates/index.html:13-19]()

## Data Flow and Component Interaction

The frontend components interact with each other and the backend through a series of JavaScript functions and API calls.

```mermaid
sequenceDiagram
    participant User
    participant DashboardView
    participant TableView
    participant SettingsView
    participant API
    participant Storage

    User->>DashboardView: View expenses chart
    DashboardView->>API: GET /expenses
    API->>Storage: Read expenses
    Storage-->>API: Return expense data
    API-->>DashboardView: JSON response
    DashboardView->>DashboardView: Render chart

    User->>DashboardView: Add expense
    DashboardView->>API: PUT /expense
    API->>Storage: Store expense
    Storage-->>API: Confirm storage
    API-->>DashboardView: Success response
    DashboardView->>DashboardView: Update chart

    User->>TableView: View expense list
    TableView->>API: GET /expenses
    API->>Storage: Read expenses
    Storage-->>API: Return expense data
    API-->>TableView: JSON response
    TableView->>TableView: Render table

    User->>TableView: Edit/Delete expense
    TableView->>API: PUT /expense/edit or DELETE /expense
    API->>Storage: Update storage
    Storage-->>API: Confirm update
    API-->>TableView: Success response
    TableView->>TableView: Update table

    User->>SettingsView: Manage categories
    SettingsView->>API: GET /categories
    API->>Storage: Read configuration
    Storage-->>API: Return configuration
    API-->>SettingsView: JSON response
    SettingsView->>SettingsView: Render categories
```

Sources: [internal/web/templates/index.html:303-327](), [internal/web/templates/table.html:253-269](), [internal/web/templates/settings.html:358-383]()

## Initialization Process

Each frontend view follows a similar initialization process:

1. Load the HTML template
2. Register event listeners
3. Fetch configuration from the backend
4. Fetch expense data from the backend
5. Render the appropriate components

For example, the dashboard initialization:

```javascript
async function initialize() {
    try {
        // Fetch config response
        const configResponse = await fetch('/categories');
        if (!configResponse.ok) throw new Error('Failed to fetch configuration');
        const config = await configResponse.json();
        const categorySelect = document.getElementById('category');
        categorySelect.innerHTML = config.categories.map(cat => 
            `<option value="${cat}">${cat}</option>`
        ).join('');
        currencySymbol = config.currency;
        startDate = config.startDate;
        // Fetch expenses
        const response = await fetch('/expenses');
        if (!response.ok) throw new Error('Failed to fetch data');
        allExpenses = await response.json();
        // Get unique categories and assign colors
        const uniqueCategories = [...new Set(allExpenses.map(exp => exp.category))];
        assignCategoryColors(uniqueCategories);
        updateMonthDisplay();
        updateChartAndLegend();
    } catch (error) {
        console.error('Failed to initialize dashboard:', error);
    }
}
```

Sources: [internal/web/templates/index.html:303-327](), [internal/web/templates/table.html:253-269](), [internal/web/templates/settings.html:358-383]()

## Error Handling

The frontend implements error handling for API requests and user interactions:

1. Form validation with error messages
2. API error handling and user feedback
3. Fallback displays for when data is unavailable

For example, in the expense form submission:

```javascript
try {
    const response = await fetch('/expense', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
    });
    const messageDiv = document.getElementById('formMessage');
    if (response.ok) {
        messageDiv.textContent = 'Expense added successfully!';
        messageDiv.className = 'form-message success';
        // Reset form and refresh data...
    } else {
        const error = await response.json();
        messageDiv.textContent = `Error: ${error.error || 'Failed to add expense'}`;
        messageDiv.className = 'form-message error';
    }
} catch (error) {
    console.error('Error adding expense:', error);
    const messageDiv = document.getElementById('formMessage');
    messageDiv.textContent = 'Error: Failed to add expense';
    messageDiv.className = 'form-message error';
}
```

Sources: [internal/web/templates/index.html:456-491](), [internal/web/templates/table.html:346-383]()

---

