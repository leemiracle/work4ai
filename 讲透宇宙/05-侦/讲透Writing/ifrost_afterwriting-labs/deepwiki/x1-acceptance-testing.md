<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · extra page Acceptance Testing · fetched 2026-11-12 -->

# Acceptance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- acceptance.html
- test/acceptance/helper/assert.js
- test/acceptance/helper/browser.js
- test/acceptance/helper/dom.js
- test/acceptance/helper/scenarios.js
- test/acceptance/helper/server/fake-dropbox.js
- test/acceptance/helper/user.js
- test/acceptance/spec/editor.js
- test/acceptance/tests.js
- test/data/test_screenplays.js

</details>



Acceptance testing in afterwriting-labs provides a way to validate the application from an end-user perspective. These tests simulate user interactions with the application to verify that key features work as expected. Unlike unit tests ([Unit Testing](#5.2.1)) or integration tests ([Integration Testing](#5.2.2)), acceptance tests in this project focus on complete user workflows and use a BDD-style (Behavior-Driven Development) approach with Given-When-Then syntax.

## Test Environment Overview

The acceptance testing framework in afterwriting-labs uses a custom environment that simulates user interactions, browser behaviors, and external services. Tests are run in a special mode where time can be controlled, and external dependencies like Dropbox and Google Drive are mocked.

```mermaid
flowchart TD
    subgraph "Test Entry Point"
        AcceptanceHTML["acceptance.html"]
        AcceptanceBootstrap["js/bootstrap/acceptance.js"]
        MochaRunner["Mocha Test Runner"]
    end

    subgraph "Test Environment"
        Env["Acceptance Env"]
        Scenarios["Test Scenarios"]
        
        subgraph "User Simulation"
            User["User Helper"]
            Browser["Browser Helper"]
            DOM["DOM Helper"]
        end
        
        subgraph "Verification"
            Assert["Assert Helper"]
        end
        
        subgraph "Mock Services"
            FakeDropbox["Fake Dropbox"]
            FakeGDrive["Fake Google Drive"]
        end
    end

    subgraph "Application Under Test"
        AppCore["Application Core"]
        Plugins["Plugin System"]
    end

    AcceptanceHTML --> AcceptanceBootstrap
    AcceptanceBootstrap --> MochaRunner
    MochaRunner --> Env
    
    Env --> User
    Env --> Browser
    Env --> DOM
    Env --> Assert
    Env --> Scenarios
    Env --> FakeDropbox
    Env --> FakeGDrive
    
    User --> DOM
    Assert --> DOM
    
    Env --> AppCore
    AppCore --> Plugins
```

Sources: [acceptance.html:1-47](), [test/acceptance/helper/dom.js:1-66](), [test/acceptance/helper/assert.js:1-59](), [test/acceptance/helper/browser.js:1-98](), [test/acceptance/helper/user.js:1-56](), [test/acceptance/helper/server/fake-dropbox.js:1-132]()

## Environment Setup

For acceptance tests, the application runs in a special mode with:

1. Disabled workers (for deterministic testing)
2. Simulated browser environment
3. Controlled time using Sinon's fake timers
4. Mocked external services (Dropbox, Google Drive)

The environment is created using the `Env` class that initializes all necessary components and provides them to test cases.

```mermaid
classDiagram
    class Env {
        +user
        +browser
        +dom
        +assert
        +dropbox
        +google_drive
        +scenarios
        +create()
        +destroy()
    }
    
    class User {
        +editor
        +facts
        +info
        +open
        +popup
        +preview
        +save
        +settings
        +stats
        +theme
    }
    
    class Assert {
        +dropbox
        +editor
        +googleDrive
        +io
        +monitor
        +popup
        +facts
        +stats
        +preview
        +theme
    }
    
    class Browser {
        +files
        +setup()
        +has_local_file()
        +open_local_file()
        +read_files()
        +wait()
        +restore()
        +clear_cookies()
        +clear_local_storage()
        +tick()
        +trigger()
        +click()
    }
    
    class Scenarios {
        +load_local_file()
        +list_dropbox_files()
        +dropbox_file_is_uploaded()
        +load_dropbox_file()
        +load_google_drive_file()
        +dropbox_file_changes()
        +create_new_script()
    }

    Env --> User
    Env --> Browser
    Env --> Assert
    Env --> Scenarios
```

Sources: [test/acceptance/helper/user.js:1-56](), [test/acceptance/helper/assert.js:1-59](), [test/acceptance/helper/browser.js:1-98](), [test/acceptance/helper/scenarios.js:1-151]()

## Test Components

### DomHelper

The `DomHelper` class provides methods to interact with DOM elements, abstracting away the direct DOM manipulation:

- Translates DOM elements into meaningful UI descriptions
- Provides helper methods for each plugin/module of the application
- Handles checking visibility, manipulating attributes, and other DOM operations

```mermaid
classDiagram
    class DomHelper {
        +editor
        +facts
        +info
        +open
        +popup
        +preview
        +save
        +settings
        +stats
        +theme
        +is_visible(selector)
        +clean_href(selector)
    }
    
    class EditorDomHelper {
        +get_editor_content()
        +is_sync_visible()
        +is_sync_on()
        +is_auto_save_visible()
        +is_auto_save_on()
    }
    
    class ThemeDomHelper {
        +open_plugin(name)
        +current_plugin()
    }
    
    class PopupDomHelper {
        +get_dialog_message()
        +select_file(name)
        +confirm_popup()
    }
    
    DomHelper --> EditorDomHelper
    DomHelper --> ThemeDomHelper
    DomHelper --> PopupDomHelper
```

Sources: [test/acceptance/helper/dom.js:1-66]()

### User Actions

The `User` class simulates user interactions with the application:

- Navigates between plugins
- Manipulates editor content
- Interacts with dialogs
- Performs file operations (open, save)

Each module of the application has its own user helper (e.g., `EditorUserHelper`, `ThemeUserHelper`).

### Assertions

The `Assert` class provides methods to verify the application state:

- Checks content and state of UI elements
- Verifies file operations
- Validates application behaviors

Like with the User class, each module has its own assertion helper.

### Mock Services

External services are mocked to provide deterministic test behavior:

- `FakeDropbox`: Mocks the Dropbox API for file storage operations
- `FakeGoogleDrive`: Mocks the Google Drive API

These mocks simulate both success and failure scenarios, allowing tests to verify how the application handles different conditions.

## Test Structure

Acceptance tests in afterwriting-labs follow a BDD-style structure using Mocha's `describe` and `it` functions. Tests are organized by feature/plugin and typically follow this pattern:

```javascript
describe('Feature', function() {
    var env;
    
    beforeEach(function() {
        env = Env.create();
    });
    
    afterEach(function() {
        env.destroy();
    });
    
    it('WHEN action THEN expected result', function() {
        // GIVEN
        env.user.something.setup_initial_state();
        
        // WHEN
        env.user.something.perform_action();
        
        // THEN
        env.assert.something.verify_result();
    });
});
```

This structure makes tests readable and clearly separates the setup, action, and verification phases.

### Example: Editor Test

The following table shows a simplified example of an acceptance test for the editor functionality:

| Phase | Code | Description |
|-------|------|-------------|
| Setup | `env = Env.create();` | Creates test environment |
| Given | `env.user.open.open_sample('brick_and_steel');`<br>`env.user.theme.open_plugin('editor');` | Opens a sample script and navigates to editor |
| When | `env.user.save.save_fountain_locally('editor');` | Performs the save action |
| Then | `env.assert.popup.dialog_message_is('Select file name:');` | Verifies the dialog appears |
| Cleanup | `env.destroy();` | Cleans up the test environment |

Sources: [test/acceptance/spec/editor.js:1-287]()

## Acceptance Test Scenarios

The `Scenarios` class provides reusable test scenarios to simplify test cases. These scenarios encapsulate common workflows that are used across multiple tests:

```mermaid
flowchart TD
    TestSpec["Test Specification"] --> Scenario["Scenario"]
    
    subgraph "Common Scenarios"
        LoadLocal["load_local_file()"]
        LoadDropbox["load_dropbox_file()"]
        LoadGDrive["load_google_drive_file()"]
        FileChanges["dropbox_file_changes()"]
        NewScript["create_new_script()"]
    end
    
    Scenario --> LoadLocal
    Scenario --> LoadDropbox
    Scenario --> LoadGDrive
    Scenario --> FileChanges
    Scenario --> NewScript
    
    LoadLocal --> UserActions["User Actions"]
    LoadDropbox --> UserActions
    LoadGDrive --> UserActions
    FileChanges --> UserActions
    NewScript --> UserActions
    
    UserActions --> Assertions["Assertions"]
```

Sources: [test/acceptance/helper/scenarios.js:1-151]()

### Key Scenarios

1. **File Loading Scenarios**:
   - `load_local_file`: Loads a file from local storage
   - `load_dropbox_file`: Loads a file from Dropbox
   - `load_google_drive_file`: Loads a file from Google Drive

2. **Content Change Scenarios**:
   - `dropbox_file_changes`: Simulates changes to a file in Dropbox
   - `create_new_script`: Creates a new script with specified content

3. **Saving Scenarios**:
   - `dropbox_file_is_uploaded`: Simulates the file upload process
   - `initialise_saving_to_dropbox`: Sets up the environment for saving to Dropbox

## Time Control in Tests

One crucial aspect of acceptance testing in afterwriting-labs is time control. The testing framework uses Sinon's fake timers to allow tests to manipulate time:

```javascript
// Advancing time by 3 seconds
env.browser.tick(3000);
```

This is particularly useful for testing features that depend on timing, such as auto-save functionality or synchronization with external services.

## Writing Effective Acceptance Tests

### Best Practices

1. **Use Given-When-Then Pattern**: Clearly separate the setup, action, and verification phases.

2. **Extract Complex Scenarios**: If a test setup requires more than 4 lines, consider creating a reusable scenario.

   ```javascript
   // Instead of:
   env.dropbox.has_file(file);
   env.user.theme.open_plugin('open');
   env.user.open.open_from_dropbox();
   env.dropbox.auth_dropbox();
   env.browser.tick(3000);
   
   // Use:
   env.scenarios.load_dropbox_file(file, callback);
   ```

3. **Test One Behavior per Test**: Each test should focus on a single behavior or feature.

4. **Use Descriptive Test Names**: Test names should describe the behavior being tested, not the implementation.

## Running Acceptance Tests

Acceptance tests run in a special HTML environment defined in `acceptance.html`. The test runner loads the application and executes the tests defined in the `test/acceptance/spec` directory.

To run the tests:

1. Start the development server
2. Open `acceptance.html` in a browser
3. Tests will execute and results will be displayed in the browser

## Conclusion

Acceptance testing in afterwriting-labs provides a powerful way to verify application functionality from an end-user perspective. By simulating user interactions and external services, these tests can catch issues that might not be apparent from unit or integration tests alone.

The framework's structure makes tests readable and maintainable, with clear separation between setup, action, and verification. The reusable scenarios help reduce duplication and keep tests focused on the behavior being tested.

For more information about the testing approach in general, see [Testing](#5.2), and for implementation details of unit tests, see [Unit Testing](#5.2.1).

---

