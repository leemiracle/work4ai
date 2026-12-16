<!-- source: DeepWiki mcp.deepwiki.com · repo andreafeccomandi/bibisco · page 8 Error Handling and Logging · fetched 2026-11-12 -->

# Error Handling and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- bibisco/app/app.module.js
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js
- bibisco/app/components/error/error.html
- bibisco/app/components/error/error.js
- bibisco/app/components/menu/menu.js
- bibisco/app/css/bibisco.css
- bibisco/app/index.html
- bibisco/app/services/LocaleService.js
- bibisco/app/services/LoggerService.js

</details>



This page documents the error handling and logging system in bibisco. It covers how errors are captured, logged, displayed to users, and the architecture of the logging system. For related topics on debugging and development workflows, see [Development Environment](#9.1).

## Overview

Bibisco implements a centralized logging system and structured error handling process to:

1. Capture runtime errors and exceptions 
2. Record diagnostic information for troubleshooting
3. Present user-friendly error messages
4. Maintain logs for debugging and analysis

The system uses inter-process communication (IPC) between the Electron renderer process and main process for logging operations, with a dedicated component for displaying errors to users.

## Logging Architecture

The logging system in bibisco follows a simple but effective design that leverages Electron's IPC mechanism to send log messages from the renderer process to the main process.

### Logging Flow Diagram

```mermaid
flowchart TD
    A["Angular Components"] --> B["LoggerService"]
    B -- "IPC Channel" --> C["Main Process Logger"]
    C --> D["Log Files"]
    
    subgraph "Renderer Process"
        A
        B
    end
    
    subgraph "Main Process"
        C
        D
    end
```

Sources: [app/services/LoggerService.js]()

### LoggerService

The `LoggerService` is the primary interface for logging throughout the application. It provides three logging levels:

- `debug`: For detailed debugging information
- `info`: For general operational information
- `error`: For error conditions

The service uses Electron's IPC to send log messages to the main process, which handles the actual writing to log files.

```javascript
// Key functions in LoggerService
debug: function(text) {
  ipc.send('logger-debug', text);
},
info: function (text) {
  ipc.send('logger-info', text);
},
error: function (text) {
  ipc.send('logger-error', text);
}
```

Sources: [app/services/LoggerService.js:22-30]()

## Error Handling

Bibisco uses a centralized approach to error handling with dedicated components for capturing, processing, and displaying errors.

### Error Handling Flow

```mermaid
flowchart TD
    A["Code Execution"] -->|"Exception thrown"| B["Error Capture"]
    B -->|"Store error info"| C["ContextService"]
    C -->|"getLastError()"| D["Error Component"]
    D -->|"Display to user"| E["Error UI"]
    
    subgraph "Error Processing"
        B
        C
    end
    
    subgraph "Error Presentation"
        D
        E
    end
```

Sources: [app/components/error/error.js](), [app/components/error/error.html]()

### Error Component

The application has a dedicated error component for displaying errors to users. This component:

1. Retrieves error information from `ContextService`
2. Determines the error type and displays appropriate messages
3. Provides recovery options (e.g., returning to the home screen)

The component handles special cases, such as permission errors, with targeted messages explaining the issue and potential solutions.

```javascript
// Error component retrieves error information
let exception = ContextService.getLastError().exception;
self.cause = ContextService.getLastError().cause || exception.message;
self.stacktrace = exception.stack;
```

Sources: [app/components/error/error.js:28-30]()

### Error Display

The error display adapts to different error types:

1. **Permission Errors**: Shows detailed information about directory access issues and suggests solutions
2. **Generic Errors**: Displays the error cause and stacktrace

```html
<div ng-if="$ctrl.showPermissionErrorMessage" class="permissionerrordescription">
  <p ng-bind-html="$ctrl.showPermissionErrorMessage"></p> 
  <p ng-bind-html="$ctrl.showPermissionErrorPath"></p> 
  <p>{{"directory_permission_solution" | translate}}</p>
</div>
<div ng-if="!$ctrl.showPermissionErrorMessage" class="genericoerrordescription">
  <p>
    <b>Cause</b>: {{$ctrl.cause}}
  </p>
  <p>
    <b>Stacktrace</b>: {{$ctrl.stacktrace}}
  </p>
</div>
```

Sources: [app/components/error/error.html:5-17]()

## Error Integration with Internationalization

Error messages in bibisco are integrated with the application's internationalization system, ensuring that users see error messages in their selected language.

### Internationalization Integration

```mermaid
flowchart TD
    A["ErrorComponent"] --> B["$translate Service"]
    B --> C["LocaleService"]
    C --> D["Language Resources"]
    D --> E["Localized Error Messages"]
    
    F["User"] -->|"selects language"| C
    A -->|"displays"| E
    E -->|"shown to"| F
```

Sources: [app/services/LocaleService.js](), [app/components/error/error.js:41-43]()

The application uses Angular's translate service to load language-specific error messages:

```javascript
// Example of translating error messages
self.showPermissionErrorMessage = $translate.instant('directory_permission_error', { 
  projectsDirectory: projectsDirectory, 
  backupDirectory: backupDirectory 
});
```

Sources: [app/components/error/error.js:41-42]()

## Rich Text Editor Error Handling

The Rich Text Editor component in bibisco implements specific error handling for user interactions within the editor.

### Rich Text Editor Error Handling Workflow

```mermaid
flowchart LR
    A["User Input Event"] --> B["Event Handler"]
    B -->|"Check for errors"| C{"Error?"}
    C -->|"Yes"| D["Handle Error"]
    C -->|"No"| E["Process Action"]
    D --> F["Update UI"]
    E --> F
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js]()

The Rich Text Editor includes various error handling mechanisms:

1. **Input Validation**: Checks user input for errors before processing
2. **Error Recovery**: Provides mechanisms to recover from input errors
3. **UI Feedback**: Shows visual feedback for error conditions

## Application Closing Error Handling

The application implements specific error handling for the application closing process, particularly for ensuring backups are properly created.

```javascript
// Application closing handler with error handling
ipc.on('APP_CLOSING', (event) => {
  let autoBackupOnExit = BibiscoPropertiesService.getProperty('autoBackupOnExit') === 'true';
  let projectactive = ProjectService.getProjectInfo() ? true : false;
  LoggerService.debug('Catched APP_CLOSING event! Auto backup on exit? ' + autoBackupOnExit + ' - Project active ? ' + projectactive);
  
  // if I am inside a project I make a backup
  if (projectactive && autoBackupOnExit) {
    ProjectService.executeBackupIfSomethingChanged({
      showWaitingModal: true,
      callback: function() {
        ipc.sendSync('closeApp');
      }
    });
  } else {
    ipc.sendSync('closeApp');
  }
});
```

Sources: [app/app.module.js:180-197]()

## Best Practices for Using Logging in Bibisco

When developing for bibisco, follow these guidelines for logging and error handling:

### Logging

| Level | Usage | Example |
|-------|-------|---------|
| debug | Detailed information for debugging | `LoggerService.debug('User selected chapter: ' + chapterId);` |
| info  | General operational information | `LoggerService.info('Project backup completed successfully');` |
| error | Error conditions | `LoggerService.error('Failed to save document: ' + err.message);` |

### Error Handling

1. **Catch Specific Exceptions**: Catch specific types of exceptions when possible
2. **Provide Context**: Include meaningful context in error messages
3. **Use LoggerService**: Always log errors through LoggerService
4. **User-Friendly Messages**: Show user-friendly messages while logging detailed technical information

```javascript
// Example of recommended error handling pattern
try {
  // Operation that may fail
} catch (err) {
  LoggerService.error('Failed to perform operation: ' + err.message);
  // Show user-friendly message
  PopupBoxesService.alert('Error', 'An error occurred. Please try again.');
}
```

## Integration with UI Components

Error handling is integrated with UI components to provide visual feedback to users.

### Modal Dialog System

The application uses a modal dialog system to display errors and other messages to users:

```mermaid
flowchart TD
    A["Error Detection"] --> B["PopupBoxesService"]
    B --> C["Modal Dialog Component"]
    C --> D["User Interaction"]
    D -->|"User acknowledges"| E["Error Recovery Flow"]
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js](), [app/css/bibisco.css:1338-1368]()

## Conclusion

The error handling and logging system in bibisco provides a robust infrastructure for:

1. Capturing and reporting errors during runtime
2. Providing user-friendly error messages
3. Maintaining logs for debugging and troubleshooting
4. Handling specific error conditions differently (e.g., permission errors)

Developers should leverage this system to ensure that errors are properly handled and logged, providing a better experience for users and easier debugging for developers.

---

