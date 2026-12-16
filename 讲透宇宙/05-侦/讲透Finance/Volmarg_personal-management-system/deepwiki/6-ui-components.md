<!-- source: DeepWiki mcp.deepwiki.com · repo Volmarg/personal-management-system · page 6 UI Components · fetched 2026-11-12 -->

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Action/Core/DialogsAction.php](src/Action/Core/DialogsAction.php)
- [src/Action/Modules/Payments/MyPaymentsBillsAction.php](src/Action/Modules/Payments/MyPaymentsBillsAction.php)
- [src/Controller/Core/Forms.php](src/Controller/Core/Forms.php)
- [src/Form/Modules/Payments/MyPaymentsBills.php](src/Form/Modules/Payments/MyPaymentsBills.php)
- [src/assets/scripts/core/ajax/Ajax.ts](src/assets/scripts/core/ajax/Ajax.ts)
- [src/assets/scripts/core/ajax/AjaxEvents.ts](src/assets/scripts/core/ajax/AjaxEvents.ts)
- [src/assets/scripts/core/ui/Actions/AbstractAction.ts](src/assets/scripts/core/ui/Actions/AbstractAction.ts)
- [src/assets/scripts/core/ui/Actions/CreateAction.ts](src/assets/scripts/core/ui/Actions/CreateAction.ts)
- [src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts](src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts)
- [src/assets/scripts/core/ui/Actions/RemoveAction.ts](src/assets/scripts/core/ui/Actions/RemoveAction.ts)
- [src/assets/scripts/core/ui/Actions/UpdateAction.ts](src/assets/scripts/core/ui/Actions/UpdateAction.ts)
- [src/assets/scripts/core/ui/DataProcessor/Entity.ts](src/assets/scripts/core/ui/DataProcessor/Entity.ts)
- [src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts](src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts)
- [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts](src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts)
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts](src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts)
- [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts](src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts)
- [src/assets/scripts/core/ui/Ui.ts](src/assets/scripts/core/ui/Ui.ts)
- [src/assets/scripts/core/ui/list.js](src/assets/scripts/core/ui/list.js)
- [src/assets/scripts/libs/datatable/DataTable.ts](src/assets/scripts/libs/datatable/DataTable.ts)
- [src/assets/translations/en/dialogs.en.yaml](src/assets/translations/en/dialogs.en.yaml)
- [templates/modules/common/components/datatable-mass-actions.html.twig](templates/modules/common/components/datatable-mass-actions.html.twig)
- [templates/modules/my-files/components/files-list.html.twig](templates/modules/my-files/components/files-list.html.twig)
- [templates/modules/my-payments/bills.html.twig](templates/modules/my-payments/bills.html.twig)
- [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig](templates/page-elements/components/dialogs/bodies/files-transfer.html.twig)

</details>



This document provides an overview of the reusable UI components in the Personal Management System, their architecture, and how they interact. The UI components system creates a consistent user experience while enabling complex interactions through dialogs, data tables, actions, and AJAX integration.

For information about the frontend architecture as a whole, see [Frontend Architecture](#2.1). For navigation system details, see [Navigation System](#2.3).

## Component Architecture Overview

```mermaid
flowchart TD
    subgraph "User Interface Components"
        A["Dialogs System"] --> B["UI Rendering"]
        C["Actions System"] --> B
        D["DataTable System"] --> B
        E["Forms System"] --> B
        F["AJAX System"] --> B
    end
    
    subgraph "Dialog Components"
        A --> A1["DialogsAction (PHP)"]
        A --> A2["DialogLogic (TypeScript)"]
        A --> A3["CallableViaDataAttrsDialogs"]
    end
    
    subgraph "Actions Components"
        C --> C1["CreateAction"]
        C --> C2["UpdateAction"]
        C --> C3["RemoveAction"]
        C --> C4["EditViaTinyMceAction"]
    end
    
    subgraph "DataProcessor Components"
        DP["DataProcessor"] --> DP1["Entity"]
        DP --> DP2["SpecialAction"]
        C1 -.-> DP
        C2 -.-> DP
        C3 -.-> DP
    end
    
    subgraph "AJAX Components"
        F --> F1["Ajax Core"]
        F --> F2["AjaxEvents"]
        F --> F3["AjaxResponseDto"]
    end
    
    B --> UI["User Interface"]
```

Sources: [src/Action/Core/DialogsAction.php]()](https://github.com/Volmarg/personal-management-system/blob/master/src/Action/Core/DialogsAction.php), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts](), [src/assets/scripts/core/ui/Actions/AbstractAction.ts](), [src/assets/scripts/core/ui/DataProcessor/Entity.ts](), [src/assets/scripts/core/ajax/AjaxEvents.ts]()

## Dialog System

The Dialog System provides a standardized way to present modal dialogs throughout the application. It handles both the backend template generation and frontend display logic.

### Components of the Dialog System

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Element with data-call-dialog-on-click"
    participant CallableDialogs as "CallableViaDataAttrsDialogs"
    participant DialogLogic as "DialogLogicLoader"
    participant Ajax as "Ajax System"
    participant Backend as "DialogsAction (PHP)"
    participant DOM as "DOM (Dialog Display)"

    User->>UI: Clicks element
    UI->>CallableDialogs: Triggers event
    CallableDialogs->>DialogLogic: Gets DialogDataDto for dialog name
    CallableDialogs->>Ajax: Makes Ajax request
    Ajax->>Backend: POST request to dialog body endpoint
    Backend->>Backend: Builds dialog content
    Backend-->>Ajax: Returns AjaxResponse with template
    Ajax-->>CallableDialogs: Returns response
    CallableDialogs->>DOM: Renders dialog using BootboxWrapper
    CallableDialogs->>DialogLogic: Executes dialog callback
    DialogLogic->>DOM: Initializes components in dialog
```

Sources: [src/Action/Core/DialogsAction.php:34-548](), [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts:10-153](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts:33-289](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogicLoader.ts:9-43]()

### Backend Dialog Templates

The backend provides a collection of dialog templates that are loaded based on the requested dialog type. The `DialogsAction` class handles these requests and returns the appropriate template through Ajax responses.

Key dialog templates include:

| Dialog Type | Template Constant | Purpose |
|-------------|-------------------|---------|
| Files Transfer | `TWIG_TEMPLATE_DIALOG_BODY_FILES_TRANSFER` | Transfer files between modules |
| Update Tags | `TWIG_TEMPLATE_DIALOG_BODY_UPDATE_TAGS` | Update file tags |
| New Folder | `TWIG_TEMPLATE_DIALOG_BODY_NEW_FOLDER` | Create a new folder |
| Upload | `TWIG_TEMPLATE_DIALOG_BODY_FILES_UPLOAD` | Upload files |
| Create Note | `TWIG_TEMPLATE_DIALOG_BODY_CREATE_NOTE` | Create a new note |
| Contact Card | `TWIG_TEMPLATE_DIALOG_BODY_EDIT_CREATE_CONTACT_CARD` | Create or edit contact cards |
| Issue Management | Multiple templates | Create, update, and view issues |

Sources: [src/Action/Core/DialogsAction.php:36-56](), [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig:1-43]()

### Frontend Dialog Logic

On the frontend, dialogs are handled through a series of TypeScript classes:

1. `CallableViaDataAttrsDialogs`: Attaches click events to elements with the `data-call-dialog-on-click` attribute.
2. `DialogLogicLoader`: Loads the appropriate dialog logic based on the dialog name.
3. `DialogLogic`: Contains specific initialization logic for each dialog type.

Example of dialog initialization through data attributes:

```html
<button data-call-dialog-on-click="true"
        data-dialog-name="updateBill"
        data-dialog-call-request-url="/dialog/body/update-bill"
        data-dialog-call-request-method="POST"
        data-dialog-call-request-post-parameters='{"entityId": "123"}'>
    Edit Bill
</button>
```

Sources: [src/assets/scripts/core/ui/Dialogs/CallableViaDataAttrsDialogs.ts:14-154](), [src/assets/scripts/core/ui/Dialogs/LogicLoader/DialogLogic.ts:33-289](), [templates/modules/my-payments/bills.html.twig:70-86]()

## Action System

The Action System provides standardized ways to handle common user interactions like creating, updating, and removing records.

### Action Types

```mermaid
classDiagram
    AbstractAction <|-- CreateAction
    AbstractAction <|-- UpdateAction
    AbstractAction <|-- RemoveAction
    AbstractAction <|-- EditViaTinyMceAction
    AbstractAction <|-- FontawesomeAction
    
    class AbstractAction {
        #elements: Object
        #classes: Object
        #data: Object
        #methods: Object
        #toggleActionIconsVisibility()
        #toggleDisabledClassForTableRow()
        #toggleContentEditable()
        +static preventAccordionEventPropagation()
    }
    
    class CreateAction {
        +init()
        -attachRecordAddViaAjaxOnSubmit()
    }
    
    class UpdateAction {
        +init()
        -attachContentEditEventOnEditIcon()
        -attachContentSaveEventOnSaveIcon()
        -attachRecordUpdateViaAjaxOnSubmitForSingleForm()
        -ajaxUpdateDatabaseRecord()
        -makeAjaxRecordUpdateCall()
    }
    
    class RemoveAction {
        +init()
        +removeDataTableTableRow()
        -removeTableRow()
        -attachRemovingEventOnElementsViaDataProcessorEntry()
        -attachEntityRemovalEventViaHtmlDataAttrForSelector()
        -removeEntityById()
    }
    
    class EditViaTinyMceAction {
        +init()
        -attachEventOnButtonToTransformTargetSelectorToTinyMceInstance()
        -attachEventOnButtonForEditingViaTinyMce()
    }
    
    class FontawesomeAction {
        +init()
    }
```

Sources: [src/assets/scripts/core/ui/Actions/AbstractAction.ts:17-268](), [src/assets/scripts/core/ui/Actions/CreateAction.ts:11-150](), [src/assets/scripts/core/ui/Actions/UpdateAction.ts:12-205](), [src/assets/scripts/core/ui/Actions/RemoveAction.ts:14-216](), [src/assets/scripts/core/ui/Actions/EditViaTinyMceAction.ts:5-80]()

The Action System works in conjunction with the DataProcessor system to handle data extraction and submission.

### Action Flow Example

For a `CreateAction`:

1. User submits a form with the `.add-record-form` class
2. The `CreateAction` intercepts the form submission event
3. It uses `DataProcessorLoader` to get the appropriate data processor
4. The data processor extracts form data
5. The data is submitted via Ajax
6. Based on the response, success/error messages are displayed
7. The page content is updated as needed

Sources: [src/assets/scripts/core/ui/Actions/CreateAction.ts:25-149](), [src/assets/scripts/core/ui/Actions/UpdateAction.ts:123-204](), [src/assets/scripts/core/ui/Actions/RemoveAction.ts:50-120]()

## DataProcessor System

The DataProcessor System is responsible for determining what data to gather from the frontend UI (forms, tables, etc.) and how to process it for Ajax requests.

### Entity vs SpecialAction

The system has two main types of data processors:

1. **Entity**: For forms/tables that operate with whole entities
2. **SpecialAction**: For special forms or single field modifications

```mermaid
flowchart TD
    subgraph "DataProcessor System"
        A["AbstractDataProcessor"] --> B["Entity"]
        A --> C["SpecialAction"]
        
        B --> B1["MySchedules"]
        B --> B2["MyPaymentsProduct"]
        B --> B3["MyPaymentsMonthly"]
        B --> B4["MyJobHolidays"]
        
        C --> C1["UserAvatar"]
        C --> C2["UserPassword"]
        C --> C3["CreateFolder"]
        C --> C4["UpdateTags"]
    end
    
    subgraph "Action System"
        D["Actions"] --> D1["CreateAction"]
        D --> D2["UpdateAction"]
        D --> D3["RemoveAction"]
    end
    
    subgraph "DataProcessorLoader"
        E["DataProcessorLoader"] --> E1["getCreateDataProcessorDto()"]
        E --> E2["getUpdateDataProcessorDto()"]
        E --> E3["getRemoveDataProcessorDto()"]
    end
    
    D1 --> E1
    D2 --> E2
    D3 --> E3
    
    E1 --> B
    E1 --> C
    E2 --> B
    E2 --> C
    E3 --> B
    E3 --> C
```

Sources: [src/assets/scripts/core/ui/DataProcessor/Entity.ts:35-598](), [src/assets/scripts/core/ui/DataProcessor/SpecialAction.ts:24-602](), [src/assets/scripts/core/ui/Actions/CreateAction.ts:54-58](), [src/assets/scripts/core/ui/Actions/UpdateAction.ts:70-74](), [src/assets/scripts/core/ui/Actions/RemoveAction.ts:59-63]()

### DataProcessor Implementation Example

Each data processor implements the `DataProcessorInterface` with three key methods:

- `makeCreateData()`: Extracts data for creating new records
- `makeUpdateData()`: Extracts data for updating existing records
- `makeRemoveData()`: Extracts data for removing records

Example from the Entity class for MySchedules:

```typescript
public static MySchedules: DataProcessorInterface = {
    makeCreateData($baseElement?: JQuery<HTMLElement>): DataProcessorDto | null {
        let schedulesType = JSON.parse(Navigation.getCurrentGetAttrs()).schedulesType;
        let url = '/my-schedules/' + schedulesType;
        // ...
        return dataProcessorsDto;
    },
    
    makeUpdateData($baseElement?: JQuery<HTMLElement>): DataProcessorDto | null {
        let id = $($baseElement).find('.id').html();
        let name = $($baseElement).find('.name').html();
        // Extract other fields...
        let url = '/my-schedule/update/';
        let ajaxData = { /* field values */ };
        // ...
        return dataProcessorsDto;
    },
    
    makeRemoveData($baseElement?: JQuery<HTMLElement>): DataProcessorDto | null {
        let id = $($baseElement).find('.id').html();
        let url = '/my-schedule/remove/';
        // ...
        return dataProcessorsDto;
    },
    
    // Required for messages
    processorName: "Schedule"
};
```

Sources: [src/assets/scripts/core/ui/DataProcessor/Entity.ts:37-109]()

## DataTable Component

The DataTable component provides a standardized way to display and interact with tabular data.

### Features

1. **Basic Table Display**: Sorting, pagination, and searching
2. **Row Selection**: Checkbox-based row selection
3. **Mass Actions**: Operations on multiple selected rows (remove, transfer)
4. **Filtering**: Table filtering capabilities

### Integration with Other Components

```mermaid
flowchart TD
    subgraph "DataTable Component"
        A["DataTable"] --> A1["init()"]
        A --> A2["reinit()"]
        A --> A3["destroyDatatableInstanceForTableId()"]
        A --> A4["initSelectOptions()"]
    end
    
    subgraph "HTML Template"
        B["Table with data-table=true"] --> B1["Checkboxes (optional)"]
        B --> B2["Action Buttons"]
        B3["Mass Action Buttons"] 
    end
    
    subgraph "Actions"
        C["RemoveAction"] --> C1["removeDataTableTableRow()"]
    end
    
    A1 --> B
    B3 --> A4
    A4 --> B1
    A4 --> D["Files Transfer Dialog"]
    A4 --> E["Files Removal Confirmation"]
    C1 --> A2
```

Sources: [src/assets/scripts/libs/datatable/DataTable.ts:28-617](), [templates/modules/my-files/components/files-list.html.twig:12-78](), [templates/modules/common/components/datatable-mass-actions.html.twig:1-18]()

### Example Usage in Files List

The DataTable component is used to display files with options for mass selection and actions:

```html
<table id="MyFilesListTable" class="table table-striped table-bordered" 
       data-table="true" data-table-checkboxes="true" width="100%">
    <!-- Table headers and content -->
</table>

<!-- Mass actions for the table -->
<div class="datatable-mass-actions">
    <button class="datatable-remove-files" data-target-table-selector="#MyFilesListTable">
        Remove Files
    </button>
    <button class="datatable-transfer-files" data-target-table-selector="#MyFilesListTable">
        Transfer Files
    </button>
</div>
```

Sources: [templates/modules/my-files/components/files-list.html.twig:12-78](), [templates/modules/common/components/datatable-mass-actions.html.twig:1-18](), [src/assets/scripts/libs/datatable/DataTable.ts:163-302]()

## AJAX System

The AJAX System facilitates communication between the frontend and backend components.

### Core Components

1. **Ajax**: Core class with common AJAX calls
2. **AjaxEvents**: Handles events that trigger AJAX calls
3. **AjaxResponseDto**: Standardized response format

### AJAX Flow for Module Loading

```mermaid
sequenceDiagram
    participant User
    participant Element as "Element with .ajax-content-load"
    participant AjaxEvents as "AjaxEvents"
    participant Backend as "Backend Controller"
    participant UI as "UI Component"
    
    User->>Element: Clicks link
    Element->>AjaxEvents: Triggers loadModuleContentByUrl()
    AjaxEvents->>AjaxEvents: Shows loader
    AjaxEvents->>Backend: Makes AJAX request
    Backend->>Backend: Processes request
    Backend-->>AjaxEvents: Returns AjaxResponse
    AjaxEvents->>UI: Calls Ui.insertIntoMainContent()
    AjaxEvents->>AjaxEvents: reinitializeLogic()
    AjaxEvents->>AjaxEvents: Hides loader
    AjaxEvents->>UI: Updates history, title, etc.
```

Sources: [src/assets/scripts/core/ajax/AjaxEvents.ts:48-85](), [src/assets/scripts/core/ajax/AjaxEvents.ts:94-159](), [src/assets/scripts/core/ui/Ui.ts:11-15]()

### Integration with Other Components

The AJAX System is integrated with various components:

1. **Dialog System**: Loading dialog content via AJAX
2. **Action System**: Submitting form data via AJAX
3. **DataTable**: Performing mass actions via AJAX
4. **UI Components**: Loading module content via AJAX

Common response handling pattern:

```typescript
$.ajax({
    url: url,
    method: method,
    data: data
}).always((data) => {
    let ajaxResponseDto = AjaxResponseDto.fromArray(data);
    
    if (ajaxResponseDto.isSuccessCode()) {
        // Handle success case
        if (ajaxResponseDto.isTemplateSet()) {
            Ui.insertIntoMainContent(ajaxResponseDto.template);
        }
        bootstrapNotify.showGreenNotification(ajaxResponseDto.message);
    } else {
        // Handle error case
        bootstrapNotify.showRedNotification(ajaxResponseDto.message);
    }
    
    // Handle page reload if needed
    if (ajaxResponseDto.reloadPage) {
        location.reload();
    }
});
```

Sources: [src/assets/scripts/core/ajax/Ajax.ts:113-153](), [src/assets/scripts/core/ui/Actions/CreateAction.ts:61-146](), [src/assets/scripts/core/ui/Actions/UpdateAction.ts:166-204]()

## Forms System

The Forms system provides a standardized way to create, display, and process forms throughout the application.

### Backend Form Creation

The `Forms` class in the backend provides methods to create various form types:

```php
// Creating a form in a controller
$billsForm = $this->app->forms->paymentsBillsForm();
```

The form is then passed to a template for rendering:

```php
$data = [
    'bills_form' => $billsForm->createView(),
    // Other template data
];
return $this->render('modules/my-payments/bills.html.twig', $data);
```

Sources: [src/Controller/Core/Forms.php:52-235](), [src/Action/Modules/Payments/MyPaymentsBillsAction.php:210-232](), [src/Form/Modules/Payments/MyPaymentsBills.php:14-86]()

### Form Integration with UI Components

Forms are integrated with other UI components:

1. **Dialog System**: Forms are often displayed in dialogs
2. **Action System**: Forms are processed by CreateAction and UpdateAction
3. **DataProcessor**: Extracts data from forms for processing

Example form in bills.html.twig:

```html
<div class="add-record-form">
    {{ form_start(bills_form) }}
    <!-- Form fields -->
    {{ form_end(bills_form) }}
</div>
```

When this form is submitted, the CreateAction handles the submission, uses a DataProcessor to extract the data, and submits it via AJAX.

Sources: [templates/modules/my-payments/bills.html.twig:119-129](), [src/assets/scripts/core/ui/Actions/CreateAction.ts:25-149]()

## Conclusion

The UI Components in the Personal Management System create a cohesive user experience through a set of interconnected systems:

1. **Dialog System**: Standardized way to present modal dialogs
2. **Action System**: Handles common user interactions (create, update, remove)
3. **DataProcessor System**: Extracts data from UI components for processing
4. **DataTable Component**: Displays and interacts with tabular data
5. **AJAX System**: Facilitates communication between frontend and backend
6. **Forms System**: Creates, displays, and processes forms

These components work together to create a consistent, interactive user interface that allows users to manage their personal data effectively.

---

