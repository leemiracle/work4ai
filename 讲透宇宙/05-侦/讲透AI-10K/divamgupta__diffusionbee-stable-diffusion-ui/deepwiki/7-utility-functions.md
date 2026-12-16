<!-- source: DeepWiki mcp.deepwiki.com · repo divamgupta/diffusionbee-stable-diffusion-ui · page 7 Utility Functions · fetched 2026-11-19 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron_app/src/utils.js](electron_app/src/utils.js)

</details>



This page documents the key utility functions that support DiffusionBee's operations throughout the application. These utility functions provide essential services like UI calculations, time formatting, data processing, image handling, and sharing capabilities.

## Overview

The utility functions in DiffusionBee handle a wide range of supporting tasks that are used across different components of the application. They can be categorized into several functional groups:

```mermaid
graph TD
    A["Utility Functions"]
    A --> B["UI Helpers"]
    A --> C["Data Processing"]
    A --> D["Image Handling"]
    A --> E["Security Functions"]
    A --> F["Sharing Capabilities"]
    A --> G["Data Migration"]
    
    B --> B1["compute_n_cols()"]
    B --> B2["compute_time_remaining()"]
    B --> B3["open_popup()"]
    
    C --> C1["simple_hash()"]
    C --> C2["form_params_to_readable_dict()"]
    C --> C3["form_params_to_text()"]
    C --> C4["find_in_form_recursive()"]
    
    D --> D1["resolve_asset_illustration()"]
    D --> D2["addImageProcess()"]
    
    E --> E1["escapeHtml()"]
    
    F --> F1["temp_upload_img()"]
    F --> F2["share_on_arthub()"]
    
    G --> G1["migrate_history_only_once()"]
```

Sources: [electron_app/src/utils.js:1-327]()

## UI Helper Functions

These functions assist with user interface calculations and presentations.

### Responsive Layout

The `compute_n_cols()` function calculates the appropriate number of columns for display based on the current window width, enabling responsive layouts throughout the application.

```javascript
// Calculates number of columns based on window width
function compute_n_cols() {
    let w = window.innerWidth;
    let n_col;
    if (w < 576) { n_col = 2 } 
    else if (w < 668) { n_col = 3 }
    // ... additional width checks
    
    n_col -= 1;
    return n_col;
}
```

Sources: [electron_app/src/utils.js:2-9]()

### Time Formatting

The `compute_time_remaining()` function formats time remaining for generation processes into human-readable strings:

```javascript
function compute_time_remaining(time_remaining) {
    if (time_remaining.asSeconds() < 1) return "";
    if (time_remaining.hours() > 0) 
        return `(${time_remaining.hours()}h${time_remaining.minutes()}m left)`;
    else 
        return `(${time_remaining.minutes()}m${time_remaining.seconds()}s left)`;
}
```

Sources: [electron_app/src/utils.js:11-15]()

### Popup Window

The `open_popup()` function creates and displays a popup window for showcasing images or text content with appropriate styling based on the system's color scheme.

Sources: [electron_app/src/utils.js:51-112]()

## Data Processing Functions

These utilities help with processing, transforming, and searching through data structures.

### String Hashing

The `simple_hash()` function generates a simple hash from a string input, useful for creating unique identifiers:

```javascript
function simple_hash(strr) {
    var hash = 0;
    for (var i = 0; i < strr.length; i++) {
        var char = strr.charCodeAt(i);
        hash = ((hash<<5)-hash)+char;
        hash = hash & hash; // Convert to 32bit integer
    }
    return hash;
}
```

Sources: [electron_app/src/utils.js:17-25]()

### Form Parameter Processing

The application uses several functions to handle form parameters:

1. `form_params_to_readable_dict()` - Converts technical parameter names to user-friendly names
2. `form_params_to_text()` - Formats parameters as a readable text string
3. `find_in_form_recursive()` - Recursively searches for elements by ID in nested form structures

```mermaid
flowchart TD
    F["Form Parameters"] --> A["form_params_to_readable_dict()"]
    A --> B["Convert parameter names"]
    B --> B1["'seed' → 'Seed'"]
    B --> B2["'guidence_scale' → 'Scale'"]
    B --> B3["'num_steps' → 'Steps'"]
    B --> B4["...other conversions"]
    
    F --> C["form_params_to_text()"]
    C --> D["Call form_params_to_readable_dict()"]
    D --> E["Format as 'key : value | key : value'"]
    
    FF["Form Elements"] --> G["find_in_form_recursive()"]
    G --> H["Search for element by ID"]
    H --> I{"Found?"}
    I -->|"Yes"| J["Return element"]
    I -->|"No"| K["Search in child elements"]
```

Sources: [electron_app/src/utils.js:171-214]()

## Image Handling Functions

These utilities manage image assets and processing.

### Asset Resolution

The `resolve_asset_illustration()` function resolves paths for image assets, handling different file types (SVG, PNG) and both local and remote URLs:

```javascript
function resolve_asset_illustration(name) {
    // Arrays of pre-defined assets
    let pre_assets_list_svg = [];
    let pre_assets_list_png = [];
    
    if (pre_assets_list_svg.includes(name))
        return require("@/assets/" + name + ".svg")
    else if (pre_assets_list_png.includes(name))
        return require("@/assets/" + name + ".png")
    else if (name.startsWith("https://") || name.startsWith("http://"))
        return name;
    else
        return "file://" + name;
}
```

Sources: [electron_app/src/utils.js:28-41]()

### Image Loading

The `addImageProcess()` function provides a Promise-based approach to loading images:

```javascript
function addImageProcess(src) {
    return new Promise((resolve, reject) => {
        let img = new Image()
        img.onload = () => resolve(img)
        img.onerror = reject
        img.src = src
    })
}
```

Sources: [electron_app/src/utils.js:115-122]()

## Security Functions

### HTML Escaping

The `escapeHtml()` function escapes HTML special characters to prevent XSS attacks:

```javascript
const escapeHtml = (unsafe) => {
    return unsafe.replaceAll('&', '&amp;')
                .replaceAll('<', '&lt;')
                .replaceAll('>', '&gt;')
                .replaceAll('"', '&quot;')
                .replaceAll("'", '&#039;');
}
```

Sources: [electron_app/src/utils.js:46-48]()

## Sharing Capabilities

DiffusionBee includes functions for sharing generated images with external platforms.

### Image Sharing Flow

```mermaid
sequenceDiagram
    participant User
    participant App as "DiffusionBee App"
    participant TempUpload as "temp_upload_img()"
    participant ArtHub as "arthub.ai"
    
    User->>App: Clicks share button
    App->>App: Prepares image(s) and parameters
    loop For Each Image
        App->>TempUpload: temp_upload_img(imagePath)
        TempUpload->>TempUpload: Convert to blob
        TempUpload->>+ArtHub: Upload to temporary server
        ArtHub-->>-TempUpload: Return URL
        TempUpload-->>App: Return URL
    end
    App->>App: Format parameters as metadata
    App->>ArtHub: share_on_arthub() with images and metadata
    App->>User: Open browser with ArtHub link
```

Sources: [electron_app/src/utils.js:125-168]()

### Temporary Image Upload

The `temp_upload_img()` function uploads an image to a temporary server for sharing purposes:

```javascript
async function temp_upload_img(img_path) {
    let img_tag = await addImageProcess("file://" + img_path)
    let file = await fetch(img_tag.src);
    let blob = await file.blob()
    file = await new File([blob], 'bee_file'+Math.random()+'.png', blob)

    try {
        let x = await fetch('https://bee.transfr.one/file.png', {
            method: 'PUT',
            body: file 
        });
        if(x.status != 200)
            throw 'Could not upload';
        x = await (await x.text()).toString().replaceAll("\n" , "");
        return x;
    } catch (error) {
        throw 'Could not upload';
    }
}
```

Sources: [electron_app/src/utils.js:125-144]()

### ArtHub Integration

The `share_on_arthub()` function enables sharing generated images along with their generation parameters on the arthub.ai platform:

```javascript
async function share_on_arthub(imgs, params, prompt) {
    let urls = [];
    
    // Upload each image and collect URLs
    for(let im of imgs)
        if(im != 'nsfw')
            urls.push(await temp_upload_img(im))
    
    // Format parameters with DiffusionBee branding
    params = JSON.parse(JSON.stringify(params))
    params.model_version = "DiffusionBee" + params.model_version + (params.Model? "_"+params.Model : "");
    
    // Construct sharing URL with prompt, parameters, and image URLs
    let share_url = "https://arthub.ai/upload?";
    share_url += "description="+ prompt + "&";
    share_url += "params="+ JSON.stringify(params) + "&"
    share_url += "images="+ urls.join(',')
    
    // Open URL in browser
    window.ipcRenderer.sendSync('open_url', share_url);
}
```

Sources: [electron_app/src/utils.js:147-168]()

## Data Migration

### History Migration

The `migrate_history_only_once()` function handles the one-time migration of history data from an older format to a newer one:

```mermaid
flowchart TD
    A["migrate_history_only_once()"] --> B{"Already migrated?"}
    B -->|"Yes"| C["Return empty object"]
    B -->|"No"| D["Load old history data"]
    D --> E["For each history item"]
    E --> F["Convert to new format"]
    F --> G["Add to new history object"]
    E --> E
    G --> H["Mark migration as complete"]
    H --> I["Save migration status"]
    I --> J["Return new history object"]
```

This function handles migration of image generation history, including transforming parameters and preserving images properly. It marks the migration as complete after running to ensure it only executes once.

Sources: [electron_app/src/utils.js:217-326]()

## Utility Function Integration with DiffusionBee

The following diagram illustrates how these utility functions interact with the main components of the DiffusionBee application:

```mermaid
graph TD
    subgraph "Frontend Components"
        UI["Vue.js UI Components"]
        ImageDisplay["Image Display"]
        FormHandler["Form Handler"]
        ResponsiveLayout["Responsive Layout"]
        ShareComponent["Share Component"]
    end
    
    subgraph "Utility Functions"
        ComputeCols["compute_n_cols()"]
        TimeRemaining["compute_time_remaining()"]
        AssetResolver["resolve_asset_illustration()"]
        HTMLEscaper["escapeHtml()"]
        Popup["open_popup()"]
        ParamsToText["form_params_to_text()"]
        ParamsToDict["form_params_to_readable_dict()"]
        FindInForm["find_in_form_recursive()"]
        TempUpload["temp_upload_img()"]
        ShareArtHub["share_on_arthub()"]
        MigrateHistory["migrate_history_only_once()"]
    end
    
    subgraph "Backend / Data"
        HistoryData["Generation History"]
        Images["Generated Images"]
        ExternalServices["External Services"]
    end
    
    ResponsiveLayout -->|"Uses"| ComputeCols
    UI -->|"Uses"| TimeRemaining
    ImageDisplay -->|"Uses"| AssetResolver
    ImageDisplay -->|"Uses"| Popup
    UI -->|"Uses"| HTMLEscaper
    FormHandler -->|"Uses"| ParamsToText
    FormHandler -->|"Uses"| ParamsToDict
    FormHandler -->|"Uses"| FindInForm
    ShareComponent -->|"Uses"| TempUpload
    ShareComponent -->|"Uses"| ShareArtHub
    HistoryData -->|"Migrated by"| MigrateHistory
    TempUpload -->|"Uploads to"| ExternalServices
    ShareArtHub -->|"Shares with"| ExternalServices
```

Sources: [electron_app/src/utils.js:1-327]()

## Summary

The utility functions in DiffusionBee provide a foundation of common services that support the application's operation. These functions handle essential tasks such as:

- Responsive UI calculations
- Time formatting
- Form parameter processing and display
- Image handling and resolution
- Security measures
- Sharing capabilities
- Data migration

These utilities work together to enhance the user experience, maintain security, and enable integration with external services while keeping the main application code clean and focused on core functionality.