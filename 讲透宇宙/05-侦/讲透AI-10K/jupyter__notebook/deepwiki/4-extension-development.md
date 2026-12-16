<!-- source: DeepWiki mcp.deepwiki.com · repo jupyter/notebook · page 4 Extension Development · fetched 2026-11-19 -->

# Extension Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/package.json](app/package.json)
- [buildutils/package.json](buildutils/package.json)
- [packages/application-extension/package.json](packages/application-extension/package.json)
- [packages/application-extension/src/index.ts](packages/application-extension/src/index.ts)
- [packages/application/package.json](packages/application/package.json)
- [packages/application/src/app.ts](packages/application/src/app.ts)
- [packages/application/src/shell.ts](packages/application/src/shell.ts)
- [packages/application/style/base.css](packages/application/style/base.css)
- [packages/application/style/sidepanel.css](packages/application/style/sidepanel.css)
- [packages/application/test/shell.spec.ts](packages/application/test/shell.spec.ts)
- [packages/console-extension/src/index.ts](packages/console-extension/src/index.ts)
- [packages/docmanager-extension/package.json](packages/docmanager-extension/package.json)
- [packages/docmanager-extension/src/index.ts](packages/docmanager-extension/src/index.ts)
- [packages/help-extension/package.json](packages/help-extension/package.json)
- [packages/lab-extension/package.json](packages/lab-extension/package.json)
- [packages/lab-extension/src/index.ts](packages/lab-extension/src/index.ts)
- [packages/notebook-extension/package.json](packages/notebook-extension/package.json)
- [packages/notebook-extension/src/index.ts](packages/notebook-extension/src/index.ts)
- [packages/terminal-extension/package.json](packages/terminal-extension/package.json)
- [packages/terminal-extension/src/index.ts](packages/terminal-extension/src/index.ts)
- [packages/terminal-extension/tsconfig.json](packages/terminal-extension/tsconfig.json)
- [packages/tree-extension/package.json](packages/tree-extension/package.json)
- [packages/ui-components/package.json](packages/ui-components/package.json)
- [setup.py](setup.py)
- [yarn.lock](yarn.lock)

</details>



This page provides a comprehensive guide for developing extensions for Jupyter Notebook v7. Extensions let you customize and enhance Jupyter Notebook by adding new functionality or modifying existing behavior.

For information about the general architecture, see [Architecture](#2). For details about the plugin system that powers extensions, see [Plugin System](#2.2).

## Extension System Overview

Jupyter Notebook v7 is built on JupyterLab components and uses its extension architecture. Extensions are plugin modules that can be registered and loaded in different areas of the application.

```mermaid
graph TD
    subgraph "Core Application"
        APP["NotebookApp"]
        SHELL["NotebookShell"]
    end
    
    subgraph "Extension System"
        PLUGIN_REG["Plugin Registry"]
        
        APP_EXT["application-extension"]
        NOTEBOOK_EXT["notebook-extension"]
        TREE_EXT["tree-extension"]
        DOCMAN_EXT["docmanager-extension"]
        TERM_EXT["terminal-extension"]
        
        JL_EXT["JupyterLab Extensions"]
    end
    
    APP --> SHELL
    APP --> PLUGIN_REG
    
    PLUGIN_REG --> APP_EXT
    PLUGIN_REG --> NOTEBOOK_EXT
    PLUGIN_REG --> TREE_EXT
    PLUGIN_REG --> DOCMAN_EXT
    PLUGIN_REG --> TERM_EXT
    PLUGIN_REG --> JL_EXT
```

Sources: [packages/application/src/app.ts](), [packages/application/src/shell.ts](), [app/package.json]()

## Plugin System

In Jupyter Notebook v7, extensions are defined as `JupyterFrontEndPlugin` objects with the following structure:

```mermaid
classDiagram
    class JupyterFrontEndPlugin {
        id: string
        description: string
        autoStart: boolean
        requires: Token[]
        optional: Token[]
        provides: Token
        activate(app, ...deps): any
    }
```

The plugin system uses dependency injection to provide services between plugins:

1. Plugins can **provide** a service by returning an implementation in the activate function
2. Other plugins can **require** that service by including its token in their requires array
3. Plugins can also list **optional** dependencies that might not be available

Sources: [packages/application-extension/src/index.ts](), [packages/notebook-extension/src/index.ts]()

## Application Areas

Extensions can be targeted to specific areas of the application:

| Extension Area | URL Path | Description |
|---------------|---------|-------------|
| Main | / | Extensions loaded in all views |
| Tree View | /tree | File browser extensions |
| Notebooks | /notebooks | Notebook-specific extensions |
| Consoles | /consoles | Console-specific extensions |
| Editor | /edit | Text editor extensions |

This is configured in the application's package.json:

```json
"jupyterlab": {
  "plugins": {
    "/": {
      "@jupyter-notebook/application-extension": true,
      "@jupyter-notebook/notebook-extension": true
    },
    "/tree": {
      "@jupyter-notebook/tree-extension": true
    },
    "/notebooks": {
      "@jupyterlab/cell-toolbar-extension": true,
      "@jupyterlab/notebook-extension": [...]
    }
  }
}
```

Sources: [app/package.json:222-374]()

## Creating Custom Extensions

The extension development workflow involves these key steps:

```mermaid
graph TD
    DIR["Create Package Directory"]
    PKG["Configure package.json"]
    TS["Configure tsconfig.json"]
    SRC["Create src/index.ts"]
    STYLE["Add style files (optional)"]
    SCHEMA["Create schema files (optional)"]
    BUILD["Build Extension (tsc -b)"]
    INSTALL["Install Extension"]
    TEST["Test Extension"]
    
    DIR --> PKG
    PKG --> TS
    TS --> SRC
    SRC --> STYLE
    STYLE --> SCHEMA
    SCHEMA --> BUILD
    BUILD --> INSTALL
    INSTALL --> TEST
```

Sources: [packages/notebook-extension/package.json](), [packages/terminal-extension/tsconfig.json]()

### Extension Package Structure

A typical extension package looks like this:

```
my-extension/
├── package.json         # Package metadata and dependencies
├── tsconfig.json        # TypeScript configuration
├── src/
│   └── index.ts         # Plugin definitions
├── style/
│   ├── index.css        # CSS styles
│   └── index.js         # Style loader
└── schema/
    └── plugin.json      # Settings schema (optional)
```

### Package Configuration

Your extension's `package.json` should include:

```json
{
  "name": "@my-org/my-extension",
  "version": "1.0.0",
  "description": "My custom extension",
  "main": "lib/index.js",
  "types": "lib/index.d.ts",
  "style": "style/index.css",
  "scripts": {
    "build": "tsc -b",
    "clean": "rimraf lib && rimraf tsconfig.tsbuildinfo",
    "watch": "tsc -b --watch"
  },
  "dependencies": {
    "@jupyter-notebook/application": "^7.4.0",
    "@jupyterlab/application": "~4.4.0"
  },
  "jupyterlab": {
    "extension": true,
    "schemaDir": "schema"
  }
}
```

Sources: [packages/application-extension/package.json](), [packages/notebook-extension/package.json]()

### Extension Implementation

In your `src/index.ts` file, define your plugin:

```typescript
import {
  JupyterFrontEnd,
  JupyterFrontEndPlugin
} from '@jupyterlab/application';

import { INotebookShell } from '@jupyter-notebook/application';

const myPlugin: JupyterFrontEndPlugin<void> = {
  id: '@my-org/my-extension:plugin',
  description: 'My custom extension',
  autoStart: true,
  requires: [INotebookShell],
  activate: (app: JupyterFrontEnd, shell: INotebookShell) => {
    console.log('My extension activated!');
    
    // Extension implementation here
  }
};

export default [myPlugin];
```

Sources: [packages/application-extension/src/index.ts](), [packages/notebook-extension/src/index.ts]()

## Extension APIs

Extensions have access to various APIs through dependency injection. The most important interfaces and services include:

```mermaid
graph TD
    subgraph "Core Interfaces"
        APP["JupyterFrontEnd"]
        SHELL["INotebookShell"]
        CMD["app.commands"]
    end
    
    subgraph "Service Tokens"
        TRACKER["INotebookTracker"]
        DOCMAN["IDocumentManager"]
        SETTINGS["ISettingRegistry"]
        TRANSLATOR["ITranslator"]
        TOOLBAR["IToolbarWidgetRegistry"]
        MAINMENU["IMainMenu"]
        ROUTER["IRouter"]
    end
    
    APP --> CMD
    APP --> SHELL
    
    CMD --> |"addCommand()"| CMD1["Register commands"]
    SHELL --> |"add(widget, area)"| SHELL1["Add UI elements"]
    TRACKER --> |"currentWidget"| TRACKER1["Access notebooks"]
    DOCMAN --> |"open(path)"| DOCMAN1["Manage documents"]
    SETTINGS --> |"load(id)"| SETTINGS1["Load settings"]
    MAINMENU --> |"addMenu()"| MAINMENU1["Add menu items"]
    ROUTER --> |"register()"| ROUTER1["Register routes"]
```

Sources: [packages/application/src/shell.ts](), [packages/application-extension/src/index.ts](), [packages/notebook-extension/src/index.ts]()

### Main Shell Areas

The NotebookShell defines several areas where widgets can be added:

| Area | Description |
|------|-------------|
| main | The main content area |
| left | Left sidebar panel |
| right | Right sidebar panel |
| top | Top area (header) |
| menu | Menu area |
| down | Bottom panel |

You can add widgets to these areas using the `shell.add()` method:

```typescript
shell.add(widget, 'main'); // Add to main area
shell.add(widget, 'left', { rank: 100 }); // Add to left sidebar with rank
```

Sources: [packages/application/src/shell.ts:328-380]()

### Adding Commands

You can register commands that users can invoke from menus, palettes, or keyboard shortcuts:

```typescript
app.commands.addCommand('my-command-id', {
  label: 'My Command',
  execute: () => {
    // Command implementation
  }
});
```

Sources: [packages/application-extension/src/index.ts:339-344](), [packages/notebook-extension/src/index.ts:271-282]()

### Using Toolbar Registry

To add widgets to toolbars, use the `IToolbarWidgetRegistry`:

```typescript
if (toolbarRegistry) {
  toolbarRegistry.addFactory('TopBar', 'myWidget', (toolbar) => {
    const widget = new Widget();
    return widget;
  });
}
```

Sources: [packages/notebook-extension/src/index.ts:342-348](), [packages/application-extension/src/index.ts:609-615]()

### Settings Registry

To handle user settings, use the `ISettingRegistry`:

```typescript
if (settingRegistry) {
  settingRegistry.load(plugin.id).then((settings) => {
    // Read settings
    const value = settings.get('mySetting').composite as boolean;
    
    // Connect to changes
    settings.changed.connect(() => {
      // Handle setting changes
    });
  });
}
```

Sources: [packages/notebook-extension/src/index.ts:247-268](), [packages/application-extension/src/index.ts:486-499]()

## Real-World Examples

Here are examples from the Jupyter Notebook codebase:

### Notebook Kernel Logo Extension

This extension displays the kernel logo in the notebook interface:

```typescript
const kernelLogo: JupyterFrontEndPlugin<void> = {
  id: '@jupyter-notebook/notebook-extension:kernel-logo',
  description: 'The kernel logo plugin.',
  autoStart: true,
  requires: [INotebookShell],
  optional: [IToolbarWidgetRegistry],
  activate: (app, shell, toolbarRegistry) => {
    // Create the logo widget
    const node = document.createElement('div');
    const img = document.createElement('img');
    
    // Update when the current notebook changes
    const onChange = async () => {
      const current = shell.currentWidget;
      if (!(current instanceof NotebookPanel)) {
        return;
      }
      
      // Get and display the kernel logo
      const name = current.sessionContext.session?.kernel?.name ?? '';
      const spec = serviceManager.kernelspecs?.specs?.kernelspecs[name];
      if (spec?.resources['logo-64x64']) {
        img.src = spec.resources['logo-64x64'];
        img.title = spec.display_name;
      }
    };
    
    // Register with the toolbar
    if (toolbarRegistry) {
      toolbarRegistry.addFactory('TopBar', 'kernelLogo', (toolbar) => {
        const widget = new Widget({ node });
        widget.addClass('jp-NotebookKernelLogo');
        return widget;
      });
    }
    
    shell.currentChanged.connect(onChange);
  }
};
```

Sources: [packages/notebook-extension/src/index.ts:295-353]()

### Application Logo Extension

This extension adds the Jupyter logo to the top of the application:

```typescript
const logo: JupyterFrontEndPlugin<void> = {
  id: '@jupyter-notebook/application-extension:logo',
  description: 'The logo plugin.',
  autoStart: true,
  activate: (app: JupyterFrontEnd) => {
    const baseUrl = PageConfig.getBaseUrl();
    const node = document.createElement('a');
    node.href = `${baseUrl}tree`;
    node.target = '_blank';
    node.rel = 'noopener noreferrer';
    const logo = new Widget({ node });

    jupyterIcon.element({
      container: node,
      elementPosition: 'center',
      padding: '2px 2px 2px 8px',
      height: '28px',
      width: 'auto',
      cursor: 'pointer',
      margin: 'auto',
    });
    logo.id = 'jp-NotebookLogo';
    app.shell.add(logo, 'top', { rank: 0 });
  }
};
```

Sources: [packages/application-extension/src/index.ts:181-205]()

## Building and Testing Extensions

The development workflow involves:

1. **Building**: Transpile TypeScript to JavaScript
   ```bash
   npm run build  # Build once
   npm run watch  # Build and watch for changes
   ```

2. **Installing**: Link your extension for development
   ```bash
   jupyter labextension develop --overwrite .
   ```

3. **Testing**: Launch Jupyter Notebook to test your extension
   ```bash
   jupyter notebook
   ```

Sources: [packages/notebook-extension/package.json:33-39](), [packages/lab-extension/package.json:32-44]()

## Conclusion

Developing extensions for Jupyter Notebook v7 allows you to customize and enhance the notebook experience. By leveraging the JupyterLab plugin architecture, you can create extensions that integrate seamlessly with the application.

For more detailed information about creating specific types of extensions, refer to the examples in the repository and the interfaces defined in the application and shell modules.

---

