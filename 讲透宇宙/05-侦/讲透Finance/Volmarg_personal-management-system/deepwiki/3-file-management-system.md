<!-- source: DeepWiki mcp.deepwiki.com · repo Volmarg/personal-management-system · page 3 File Management System · fetched 2026-11-12 -->

# File Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controller/Core/Controllers.php](src/Controller/Core/Controllers.php)
- [src/Controller/Files/FileUploadController.php](src/Controller/Files/FileUploadController.php)
- [src/Controller/Files/FilesController.php](src/Controller/Files/FilesController.php)
- [src/Controller/Files/FilesUploadSettingsController.php](src/Controller/Files/FilesUploadSettingsController.php)
- [src/Controller/Modules/Files/MyFilesController.php](src/Controller/Modules/Files/MyFilesController.php)
- [src/Controller/Modules/Images/MyImagesController.php](src/Controller/Modules/Images/MyImagesController.php)
- [src/Controller/Utils/Utils.php](src/Controller/Utils/Utils.php)
- [src/Form/Files/ModuleAndDirectorySelectType.php](src/Form/Files/ModuleAndDirectorySelectType.php)
- [src/Form/Files/MoveSingleFileType.php](src/Form/Files/MoveSingleFileType.php)
- [src/Form/Files/UploadSubdirectoryCopyDataType.php](src/Form/Files/UploadSubdirectoryCopyDataType.php)
- [src/Form/Files/UploadSubdirectoryCreateType.php](src/Form/Files/UploadSubdirectoryCreateType.php)
- [src/Form/Files/UploadSubdirectoryRenameType.php](src/Form/Files/UploadSubdirectoryRenameType.php)
- [src/Form/UploadFormType.php](src/Form/UploadFormType.php)
- [src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts](src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts)
- [templates/modules/common/components/datatable-mass-actions.html.twig](templates/modules/common/components/datatable-mass-actions.html.twig)
- [templates/modules/common/files-upload-settings.html.twig](templates/modules/common/files-upload-settings.html.twig)
- [templates/modules/my-files/components/files-list.html.twig](templates/modules/my-files/components/files-list.html.twig)
- [templates/modules/my-files/my-files.html.twig](templates/modules/my-files/my-files.html.twig)
- [templates/modules/my-images/my-images.html.twig](templates/modules/my-images/my-images.html.twig)
- [templates/page-elements/components/dialogs/bodies/files-transfer.html.twig](templates/page-elements/components/dialogs/bodies/files-transfer.html.twig)
- [templates/page-elements/components/dialogs/bodies/remove-files.html.twig](templates/page-elements/components/dialogs/bodies/remove-files.html.twig)

</details>



The File Management System in the Personal Management System (PMS) provides comprehensive functionality for organizing, storing, and managing various types of files. This includes regular files, images, and videos, each with their own specialized views and handling mechanisms.

For information about integrated file search capabilities, see [File Search System](#8).

## System Architecture Overview

The File Management System is designed with a modular architecture that separates concerns between file upload mechanisms, directory management, and specialized file type handling.

```mermaid
graph TD
    subgraph "File Management Controllers"
        A["FileUploadController"] --> B["FilesHandler"]
        A --> C["DirectoriesHandler"]
        D["MyFilesController"] --> B
        E["MyImagesController"] --> B
        F["MyVideoController"] --> B
    end
    
    subgraph "Storage"
        G["upload/files/"] <-- "Read/Write" --> B
        H["upload/images/"] <-- "Read/Write" --> B
        I["upload/videos/"] <-- "Read/Write" --> B
    end
    
    subgraph "UI Components"
        J["Files Table View"] <-- "Display" --> D
        K["Light Gallery"] <-- "Display" --> E
        L["Video Player"] <-- "Display" --> F
    end
    
    subgraph "Supporting Services"
        M["FileTagger"] <-- "Tags" --> B
        N["System Lock"] <-- "Access Control" --> A
    end
    
    O["User"] --> P["Upload Forms"]
    P --> A
    O --> J
    O --> K
    O --> L
```

Sources:
- [src/Controller/Files/FileUploadController.php:19-170]()
- [src/Controller/Modules/Files/MyFilesController.php:15-90]()
- [src/Controller/Modules/Images/MyImagesController.php:12-72]()

## Key Components

The File Management System consists of several key components that work together to provide a complete file management solution:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| File Upload | Handles the upload process for all file types | `FileUploadController`, `UploadFormType` |
| Directory Management | Manages folder structure and file organization | `DirectoriesHandler`, `FileUploadController` |
| File Type Handlers | Specialized controllers for each file type | `MyFilesController`, `MyImagesController`, `MyVideoController` |
| File Operations | Provides capabilities for moving, copying, and deleting files | `FilesHandler`, `Utils` |
| File Tagging | Enables organization of files with tags | `FileTagger`, `FilesTags` |
| UI Components | Specialized views for different file types | Files table, Light Gallery, Video player |

Sources:
- [src/Controller/Files/FileUploadController.php:19-170]()
- [src/Controller/Modules/Files/MyFilesController.php:15-90]()
- [src/Form/UploadFormType.php:18-97]()

## File Organization

Files in the system are organized by type and within a hierarchical directory structure:

```mermaid
graph TD
    subgraph "upload/"
        A["files/"] --- A1["Main folder"]
        A --- A2["User-created subdirectories"]
        
        B["images/"] --- B1["Main folder"]
        B --- B2["User-created subdirectories"]
        
        C["videos/"] --- C1["Main folder"]
        C --- C2["User-created subdirectories"]
    end
    
    D["FileUploadController"] --> |"Manages"| A
    D --> |"Manages"| B
    D --> |"Manages"| C
    
    E["MyFilesController"] --> |"Retrieves from"| A
    F["MyImagesController"] --> |"Retrieves from"| B
    G["MyVideoController"] --> |"Retrieves from"| C
```

Sources:
- [src/Controller/Files/FileUploadController.php:21-23]()
- [src/Controller/Files/FileUploadController.php:46-56]()
- [src/Controller/Modules/Files/MyFilesController.php:49-78]()

### Module Upload Directories

The system defines three main upload directories for different file types:

```php
const MODULE_UPLOAD_DIR_FOR_IMAGES  = 'images';
const MODULE_UPLOAD_DIR_FOR_VIDEO   = 'videos';
const MODULE_UPLOAD_DIR_FOR_FILES   = 'files';
```

Each of these directories maps to a specific module in the system:

```php
const MODULE_UPLOAD_DIR_TO_MODULE_NAME = [
   self::MODULE_UPLOAD_DIR_FOR_IMAGES => ModulesController::MODULE_NAME_IMAGES,
   self::MODULE_UPLOAD_DIR_FOR_FILES  => MyFilesController::MODULE_NAME,
   self::MODULE_UPLOAD_DIR_FOR_VIDEO  => ModulesController::MODULE_NAME_VIDEO,
];
```

Sources:
- [src/Controller/Files/FileUploadController.php:21-23]()
- [src/Controller/Files/FileUploadController.php:52-56]()

## File Upload Process

The file upload process is managed by the `FileUploadController` in conjunction with several form types that allow users to specify upload destinations.

```mermaid
sequenceDiagram
    participant User
    participant UploadForm as "UploadFormType"
    participant FileUploadController
    participant DirectoriesHandler
    participant FilesHandler
    participant FileSystem as "File System"
    
    User->>UploadForm: Select module directory
    User->>UploadForm: Select subdirectory
    User->>UploadForm: Select files
    User->>UploadForm: Submit
    
    UploadForm->>FileUploadController: Upload request
    
    FileUploadController->>FileUploadController: getTargetDirectoryForUploadModuleDir()
    
    alt uploadModuleDir is "files"
        FileUploadController-->>FileUploadController: Return files upload dir
    else uploadModuleDir is "images"
        FileUploadController-->>FileUploadController: Return images upload dir
    else uploadModuleDir is "videos"
        FileUploadController-->>FileUploadController: Return videos upload dir
    end
    
    FileUploadController->>DirectoriesHandler: Check subdirectory exists
    
    alt Subdirectory doesn't exist
        FileUploadController->>DirectoriesHandler: Create subdirectory
        DirectoriesHandler->>FileSystem: Create directory
    end
    
    FileUploadController->>FilesHandler: processUploadedFile()
    FilesHandler->>FileSystem: Save files to appropriate location
    
    FileUploadController-->>User: Success response
```

Sources:
- [src/Controller/Files/FileUploadController.php:90-109]()
- [src/Form/UploadFormType.php:39-88]()

### Upload Form

The upload form allows users to select:
1. The target module directory (files, images, or videos)
2. A subdirectory within the selected module directory
3. The files to upload

```php
$builder
    ->add(FileUploadController::KEY_UPLOAD_MODULE_DIR, ChoiceType::class,[
        'choices' => $this->controllers->getFileUploadController()->getUploadModulesDirsForNonLockedModule(),
        'attr'    => [
            'data-dependent-list-selector' => '#upload_form_subdirectory'
        ],
        'label' => $this->app->translator->translate('forms.UploadFormType.labels.uploadModuleDir')
    ])
    ->add('file', FileType::class, [
        'multiple' => true,
        'label' => $this->app->translator->translate('forms.UploadFormType.labels.file')
    ]);

$builder
    ->add('subdirectory', UploadrecursiveoptionsType::class, [
        'choices'  => [], 
        'required' => false,
        'attr' => [
            'class' => 'form-control align-self-center',
            'style' => 'height:50px;',
        ],
        'label' => $this->app->translator->translate('forms.UploadFormType.labels.subdirectory')
    ]);
```

Sources:
- [src/Form/UploadFormType.php:41-63]()

## Directory Management

The File Management System provides comprehensive directory management features, allowing users to:

1. Create new directories
2. Rename existing directories
3. Copy files between directories
4. Move files between directories
5. Remove directories and their contents

### Directory Creation

Users can create new directories using the `UploadSubdirectoryCreateType` form, which allows specifying:
1. The module upload directory (files, images, or videos)
2. The name of the new directory
3. The parent directory (where the new directory will be created)

Sources:
- [src/Form/Files/UploadSubdirectoryCreateType.php:41-78]()

### Directory Renaming

Directory renaming is handled by the `UploadSubdirectoryRenameType` form and the `FilesUploadSettingsController`:

```php
public function renameSubdirectory(?string $uploadType, ?string $currentDirectoryPathInModuleUploadDir, ?string $newName){
    $response = $this->directoriesHandler->renameSubdirectory($uploadType, $currentDirectoryPathInModuleUploadDir, $newName);
    return $response;
}
```

Sources:
- [src/Controller/Files/FilesUploadSettingsController.php:44-47]()
- [src/Form/Files/UploadSubdirectoryRenameType.php:40-78]()

### File Transfer Between Directories

Files can be transferred (copied or moved) between directories using the `UploadSubdirectoryCopyDataType` form:

```mermaid
graph TD
    A["User"] --> B["UploadSubdirectoryCopyDataType Form"]
    B --> C{{"Select Source Module"}}
    B --> D{{"Select Target Module"}}
    B --> E{{"Select Source Subdirectory"}}
    B --> F{{"Select Target Subdirectory"}}
    B --> G{{"Move Instead of Copy?"}}
    B --> H{{"Submit"}}
    
    H --> I["FilesHandler"]
    I --> J["Copy Files"]
    I --> K["Move Files"]
    
    G --> |"Yes"| K
    G --> |"No"| J
```

Sources:
- [src/Form/Files/UploadSubdirectoryCopyDataType.php:42-87]()
- [src/Controller/Utils/Utils.php:49-84]()

## File Display and Management

Each file type in the system has a specialized display mechanism:

### Files Table View

Regular files are displayed in a data table with the following columns:
- Checkbox for selection
- File icon (based on file type)
- File name
- File extension
- File size
- Tags
- Actions (edit, download, delete)

The table also supports mass actions for multiple selected files:
- Removing multiple files
- Transferring multiple files to another directory

Sources:
- [templates/modules/my-files/components/files-list.html.twig:12-84]()
- [templates/modules/common/components/datatable-mass-actions.html.twig:1-17]()

### Image Gallery

Images are displayed in a gallery view using LightGallery, allowing for a visual browsing experience with thumbnails and full-screen viewing capabilities.

Sources:
- [templates/modules/my-images/my-images.html.twig:31-31]()
- [src/Controller/Modules/Images/MyImagesController.php:40-61]()

### File Tagging System

The File Management System includes a tagging mechanism that allows users to organize files with custom tags. These tags are stored in the database and can be used for filtering and organizing files.

```php
$fileFullPath = $file->getPath() . '/' . $file->getFilename();
$fileTags     = $this->app->repositories->filesTagsRepository->getFileTagsEntityByFileFullPath($fileFullPath);
$tagsJson     = ( $fileTags instanceof FilesTags ? $fileTags->getTags() : "" );

$allFiles[$index] = [
    static::KEY_FILE_NAME           => $file->getFilenameWithoutExtension(),
    static::KEY_FILE_SIZE           => $file->getSize(),
    static::KEY_FILE_EXTENSION      => $file->getExtension(),
    static::KEY_FILE_FULL_PATH      => $fileFullPath,
    static::KEY_FILE_MODIFIED_DATE  => (new DateTime())->setTimestamp($file->getMTime())->format("Y-m-d H:i:s"),
    FileTagger::KEY_TAGS            => $tagsJson,
];
```

Sources:
- [src/Controller/Modules/Files/MyFilesController.php:63-74]()

## Security Features

The File Management System includes several security features to protect file access:

### Module Locking

The system integrates with the System Lock feature to restrict access to file modules:

```php
public function getUploadModulesDirsForNonLockedModule(): array
{
    $uploadDirsForModulesNames = [];
    foreach(self::MODULES_UPLOAD_DIRS_FOR_MODULES_NAMES as $moduleName => $uploadDir){
        if( $this->lockedResourceController->isAllowedToSeeResource("", LockedResource::TYPE_ENTITY, $moduleName, false) ){
            $uploadDirsForModulesNames[$moduleName] = $uploadDir;
        }
    }

    return $uploadDirsForModulesNames;
}
```

This ensures that when a module is locked, users cannot upload files to its directory or access files within it.

Sources:
- [src/Controller/Files/FileUploadController.php:159-169]()

## Widgets and UI Elements

The File Management System provides several widgets for common file operations:

1. Upload files widget
2. Create new folder widget
3. File settings widget (for directory management)
4. Mass action widgets for file operations

These widgets are integrated into the UI via a dialog system:

```javascript
case WidgetData.widgetsIds.myFilesNewFolderWidget:
{
    return WidgetData.myFilesNewFolder();
}

case WidgetData.widgetsIds.myImagesNewFolderWidget:
{
    return WidgetData.myImagesNewFolder();
}

case WidgetData.widgetsIds.myVideoNewFolderWidget:
{
    return WidgetData.myVideoNewFolder();
}

case WidgetData.widgetsIds.filesUploadWidget:
{
    return WidgetData.filesUpload();
}
```

Sources:
- [src/assets/scripts/core/ui/Widgets/DialogBased/WidgetDataLoader.ts:23-46]()
- [templates/modules/my-files/my-files.html.twig:54-72]()
- [templates/modules/my-images/my-images.html.twig:33-84]()

## Integration with Other Modules

The File Management System integrates with other modules in the Personal Management System:

```mermaid
graph TD
    A["File Management System"] --> B["Notes Module"]
    A --> C["Passwords Module"]
    A --> D["Calendar Module"]
    
    A --> E["FileTagger Service"]
    
    F["FileUploadController"] --> G["Security System"]
    F --> H["Module Data"]
    
    I["MyFilesController"] --> E
    J["MyImagesController"] --> E
    K["MyVideoController"] --> E
    
    L["LockedResourceController"] --> F
```

This integration allows files to be associated with notes, passwords, calendar events, and other system entities, providing a unified personal data management experience.

Sources:
- [src/Controller/Files/FileUploadController.php:73-76]()
- [src/Controller/Modules/Files/MyFilesController.php:63-65]()
- [src/Controller/Core/Controllers.php:706-711]()

## Conclusion

The File Management System provides a comprehensive solution for managing personal files, images, and videos. With features for organizing files in directories, tagging for better organization, and specialized views for different file types, the system offers a powerful yet user-friendly experience for managing personal digital assets.

---

