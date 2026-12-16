<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/roomGPT · page 2 Frontend Components · fetched 2026-11-19 -->

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/dream/page.tsx](app/dream/page.tsx)
- [components/Footer.tsx](components/Footer.tsx)
- [components/Header.tsx](components/Header.tsx)
- [tailwind.config.js](tailwind.config.js)

</details>



This document provides an overview of the frontend UI structure and main components of the RoomGPT application. The frontend is built with React and Next.js, creating an intuitive interface for users to transform room images using AI. For information about the backend API that processes these transformations, see [Backend API](#3).

## Component Architecture

```mermaid
flowchart TD
    subgraph "Page Structure"
        DreamPage["Dream Page"]
    end

    subgraph "Layout Components"
        Header["Header Component"]
        Footer["Footer Component"]
    end

    subgraph "UI Components"
        UploadWidget["UploadDropzone"]
        CompareSlider["CompareSlider"]
        Toggle["Toggle View"]
        DropDown["DropDown Selector"]
        LoadingDots["LoadingDots"]
        ResizablePanel["ResizablePanel"]
    end

    DreamPage --> Header
    DreamPage --> Footer
    DreamPage --> UploadWidget
    DreamPage --> CompareSlider
    DreamPage --> Toggle
    DreamPage --> DropDown
    DreamPage --> LoadingDots
    DreamPage --> ResizablePanel
```

Sources: 
- [app/dream/page.tsx:9-14]()
- [components/Header.tsx]()
- [components/Footer.tsx]()

The frontend architecture follows a component-based design pattern where each UI element is encapsulated in its own component. The main page users interact with is the Dream page, which integrates various smaller components to create a cohesive experience.

## Component Hierarchy

```mermaid
flowchart TD
    DreamPage["DreamPage"] --> Header
    DreamPage --> MainContent["Main Content Area"]
    DreamPage --> Footer
    
    MainContent --> Title["Page Title"]
    MainContent --> ResizablePanel
    
    ResizablePanel --> AnimatePresence
    AnimatePresence --> MotionDiv["motion.div"]
    
    MotionDiv --> ThemeSection["Theme Selection"]
    MotionDiv --> RoomSection["Room Type Selection"]
    MotionDiv --> UploadSection["Image Upload"]
    MotionDiv --> ResultsSection["Results Display"]
    MotionDiv --> ActionButtons["Action Buttons"]
    
    ThemeSection --> ThemeDropDown["DropDown (Themes)"]
    RoomSection --> RoomDropDown["DropDown (Rooms)"]
    UploadSection --> UploadDropzone
    
    ResultsSection --> Toggle
    ResultsSection --> CompareSlider
    ResultsSection --> ImageDisplay["Image Display (Original/Generated)"]
    
    ActionButtons --> GenerateNewButton["Generate New Button"]
    ActionButtons --> DownloadButton["Download Button"]
```

Sources:
- [app/dream/page.tsx:103-278]()

## Core UI Components

### Header Component

The Header component provides the RoomGPT branding and navigation elements at the top of the application.

```mermaid
classDiagram
    class Header {
        +render() JSX
    }
    
    class Link {
        +href: string
    }
    
    class Image {
        +alt: string
        +src: string
        +width: number
        +height: number
    }
    
    class Github {
        +className: string
        +render() SVG
    }
    
    Header --> Link: uses
    Header --> Image: uses
    Header --> Github: uses
```

The Header includes:
- App logo (`/bed.svg`) and "roomGPT.io" text that links to the home page
- "Star on GitHub" button with a custom GitHub SVG icon implementation

Sources:
- [components/Header.tsx:4-45]()

### Footer Component

The Footer component appears at the bottom of the application and displays attribution information and social links.

```mermaid
classDiagram
    class Footer {
        +render() JSX
    }
    
    class Link {
        +href: string
        +className: string
    }
    
    Footer --> Link: uses
```

The Footer includes:
- Credits for technologies powering the app (Replicate, Bytescale, and Vercel)
- Social media links to Twitter and GitHub with SVG icons

Sources:
- [components/Footer.tsx:3-62]()

### Dream Page Component

The Dream Page is the main page where users interact with the application to transform their room images. It manages the entire user flow from selection of theme and room type to uploading an image and viewing results.

#### State Management

The Dream Page component maintains several pieces of state to control the UI flow:

| State Variable    | Type             | Purpose                                           |
|-------------------|------------------|---------------------------------------------------|
| originalPhoto     | string \| null   | URL of the uploaded room image                    |
| restoredImage     | string \| null   | URL of the AI-generated room image               |
| loading           | boolean          | Indicates if image generation is in progress      |
| restoredLoaded    | boolean          | Indicates if generated image has loaded           |
| sideBySide        | boolean          | Controls comparison view mode                     |
| error             | string \| null   | Error message, if any                             |
| photoName         | string \| null   | Original filename of the uploaded image           |
| theme             | themeType        | Selected room theme (e.g., "Modern")              |
| room              | roomType         | Selected room type (e.g., "Living Room")          |

Sources:
- [app/dream/page.tsx:45-53]()

## Interactive UI Elements

### Upload Widget

```mermaid
sequenceDiagram
    participant User
    participant UploadDropzone
    participant BytescaleAPI as "Bytescale Upload API"
    participant DreamPage
    
    User->>UploadDropzone: Drops or selects image
    UploadDropzone->>BytescaleAPI: Uploads image
    BytescaleAPI->>UploadDropzone: Returns accountId, filePath
    UploadDropzone->>DreamPage: Calls onUpdate callback with uploadedFiles
    DreamPage->>DreamPage: Extracts imageUrl using UrlBuilder
    DreamPage->>DreamPage: Sets photoName & originalPhoto
    DreamPage->>DreamPage: Calls generatePhoto(imageUrl)
```

The upload functionality is implemented using the Bytescale Upload Widget, configured with specific options:

```javascript
const options: UploadWidgetConfig = {
  apiKey: process.env.NEXT_PUBLIC_UPLOAD_API_KEY || "free",
  maxFileCount: 1,
  mimeTypes: ["image/jpeg", "image/png", "image/jpg"],
  editor: { images: { crop: false } },
  styles: {
    colors: {
      primary: "#2563EB",
      // ... other color configurations
    },
  },
};
```

Sources:
- [app/dream/page.tsx:20-42]()
- [app/dream/page.tsx:55-78]()

### Dropdown Selectors

The application uses dropdown selectors for theme and room type selection, implemented through the `DropDown` component:

```mermaid
flowchart TD
    ThemeDropdown["Theme DropDown"] -->|Sets| ThemeState["theme state"]
    RoomDropdown["Room DropDown"] -->|Sets| RoomState["room state"]
    ThemeState -->|Used in| GenerateAPIRequest["Generate API Request"]
    RoomState -->|Used in| GenerateAPIRequest
```

The dropdown implementations include:
- Theme selector (Modern, Minimalist, etc.)
- Room type selector (Living Room, Bedroom, etc.)

Both are rendered with numbered icons to guide users through the selection process.

Sources:
- [app/dream/page.tsx:114-151]()

### Image Comparison Tools

```mermaid
flowchart TD
    Toggle["Toggle Component"] -->|Controls| ViewMode["View Mode State"]
    ViewMode -->|true| CompareSlider["CompareSlider"]
    ViewMode -->|false| SeparateViews["Original & Generated Images"]
```

After generating a transformed room image, the application provides two viewing modes:
1. Side-by-side comparison with an interactive slider (using `CompareSlider`)
2. Two separate images displayed with labels

The `Toggle` component allows users to switch between these viewing modes.

Sources:
- [app/dream/page.tsx:178-188]()
- [app/dream/page.tsx:200-226]()

## Image Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Dream Page UI"
    participant API as "/generate API Route"
    participant Replicate as "Replicate AI API"
    
    User->>UI: 1. Select theme & room type
    User->>UI: 2. Upload room image
    UI->>UI: 3. Set originalPhoto state
    UI->>UI: 4. Call generatePhoto(imageUrl)
    UI->>UI: 5. Set loading = true
    UI->>API: 6. POST /generate with imageUrl, theme, room
    API->>Replicate: 7. Send image for processing
    Replicate-->>API: 8. Return generated image URL
    API-->>UI: 9. Return generated image URL
    UI->>UI: 10. Set restoredImage state
    UI->>UI: 11. Set loading = false
    UI->>User: 12. Display results
```

The `generatePhoto` function handles the API communication:

```javascript
async function generatePhoto(fileUrl: string) {
  await new Promise((resolve) => setTimeout(resolve, 200));
  setLoading(true);
  const res = await fetch("/generate", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ imageUrl: fileUrl, theme, room }),
  });

  let newPhoto = await res.json();
  if (res.status !== 200) {
    setError(newPhoto);
  } else {
    setRestoredImage(newPhoto[1]);
  }
  setTimeout(() => {
    setLoading(false);
  }, 1300);
}
```

Sources:
- [app/dream/page.tsx:80-100]()

## User Interface States

The Dream Page UI adapts based on the current state of the application:

1. **Initial State**: Shows theme selection, room type selection, and upload widget
2. **Loading State**: Shows loading indicator while generating the transformed image
3. **Result State**: Shows original and generated images with comparison options
4. **Error State**: Shows error message if something goes wrong

Each state transition is managed through conditional rendering based on state variables.

Sources:
- [app/dream/page.tsx:112-272]()

## Styling and Responsiveness

RoomGPT uses TailwindCSS for styling, with custom configuration for responsive breakpoints:

```mermaid
flowchart TD
    TailwindConfig["tailwind.config.js"] --> ContentPaths["Content Paths (.js, .ts, .jsx, .tsx)"]
    TailwindConfig --> CustomBreakpoints["Custom Breakpoints"]
    TailwindConfig --> Plugins["Plugins"]
    
    CustomBreakpoints --> XS["xs: 330px"]
    
    Plugins --> Forms["@tailwindcss/forms"]
    Plugins --> HeadlessUI["@headlessui/tailwindcss"]
```

The application implements responsive design patterns:
- Flexible layouts that adapt to different screen sizes
- Column layout on mobile, row layout on larger screens
- Responsive text sizes and padding

Sources:
- [tailwind.config.js:1-16]()
- [app/dream/page.tsx:103-278]()

## Action Buttons and User Controls

The Dream Page includes several action buttons that appear contextually:
- **Generate New Room**: Resets the application state to allow a new transformation
- **Download Generated Room**: Saves the transformed image to the user's device

These buttons appear only when appropriate based on the current state.

Sources:
- [app/dream/page.tsx:245-272]()

---

