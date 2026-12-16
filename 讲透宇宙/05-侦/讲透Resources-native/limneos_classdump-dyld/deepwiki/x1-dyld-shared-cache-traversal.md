<!-- source: DeepWiki mcp.deepwiki.com · repo limneos/classdump-dyld · extra page dyld Shared Cache Traversal · fetched 2026-11-16 -->

# dyld Shared Cache Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iphoneos/classdump-dyld](iphoneos/classdump-dyld)
- [main.xm](main.xm)

</details>



## Purpose and Scope

This page details the implementation of dynamic linker (`dyld`) shared cache processing and image discovery within `classdump-dyld`. Specifically, it covers memory mapping of the shared cache, parsing the `cache_header`, per-image iteration, platform-specific cache path resolutions, and the runtime resolution of image information structures via `_dyld_get_all_image_infos`.

---

## Platform Cache Paths and Shared Cache Architecture

On Apple platforms (iOS, macOS, tvOS, watchOS), system frameworks are consolidated into a single prelinked file known as the `dyld_shared_cache`. `classdump-dyld` interacts with these caches to extract Objective-C runtime metadata without needing to load every individual library separately from disk when scanning system paths.

* **Cache Location on iOS:** `/System/Library/Caches/com.apple.dyld/dyld_shared_cache_arm64` (or architecture-specific variants).
* **Cache Location on macOS:** `/System/Library/Caches/com.apple.dyld/dyld_shared_cache_x86_64`.

The engine maintains global pointers to track the mapped cache buffer and its header structure:

```objc
static uint8_t *_cacheData;
static struct cache_header *_cacheHead;
```
[main.xm:24-25]()

Sources: [main.xm:24-25]()

---

## Image Info Resolution (`_dyld_get_image_infos`)

To inspect loaded binaries and their load addresses, `classdump-dyld` resolves `_dyld_get_all_image_infos` or its internal equivalent `__dyld_get_all_image_infos`. This is handled dynamically via `findDyldGetAllImageInfosSymbol()` to support different OS versions and execution contexts (including the iOS Simulator).

```mermaid
graph TD
    A["findDyldGetAllImageInfosSymbol()"] --> B{"dlsym(_dyld_get_all_image_infos)"}
    B -- "Found" --> C["my_dyld_get_all_image_infos assigned directly"]
    B -- "Not Found" --> D["objc_copyImageNames()"]
    D --> E{"Search for /libdyld.dylib"}
    E -- "Found" --> F["Resolve MSGetImageByName & MSFindSymbol"]
    F --> G{"Simulator / Runtime check"}
    G -- "Fallback dlopen" --> H["dlopen /opt/theos/lib/libsubstrate.dylib"]
    H --> I["Retrieve __dyld_get_all_image_infos symbol"]
    I --> J["my_dyld_get_all_image_infos assigned via Substrate"]
```

### Implementation Details

The function first attempts a standard symbol lookup using `dlsym`:

```c
static const struct dyld_all_image_infos *(*my_dyld_get_all_image_infos)();

static void findDyldGetAllImageInfosSymbol(){
    if (dlsym(RTLD_DEFAULT,"_dyld_get_all_image_infos")){
        my_dyld_get_all_image_infos=(const struct dyld_all_image_infos*(*)(void))dlsym(RTLD_DEFAULT,"_dyld_get_all_image_infos");
    }
...
```
[main.xm:41-48]()

If the primary export is stripped or unavailable, it enumerates loaded image names via `objc_copyImageNames()` to locate `libdyld.dylib`, then uses MobileSubstrate symbols (`MSGetImageByName` and `MSFindSymbol`) to extract `__dyld_get_all_image_infos`:

```c
        unsigned int count;
        const char *dyldImage=NULL;
        const char **names=objc_copyImageNames(&count);
        for (unsigned int i=0; i<count; i++){
            if (strstr(names[i],"/libdyld.dylib")){
                dyldImage=names[i];
                break;
            }
        }
...
```
[main.xm:51-60]()

Sources: [main.xm:41-83]()

---

## Per-Image Iteration and File System Traversal

When operating in recursive traversal mode (`-r`), the CLI tool utilizes `list_dir()` to scan directories, filter out symbolic links and excluded system volumes, and identify valid application bundles, frameworks, and dynamic libraries.

```mermaid
graph TD
    A["list_dir(dir_name)"] --> B["opendir(dir_name)"]
    B --> C{"readdir(d)"}
    C -- "End of Stream" --> D["Return"]
    C -- "Entry Found" --> E{"Check d_type == DT_LNK"}
    E -- "Is Symlink" --> C
    E -- "Not Symlink" --> F{"Filter System Paths /dev /bin"}
    F -- "Excluded Path" --> C
    F -- "Valid Path" --> G["Construct imageToPass path string"]
    G --> H{"Check bundle extension .app / .framework / .bundle"}
    H -- "Match" --> I["parseImage() dispatched"]
    H -- "No Match" --> C
```

### Directory Scanning and Filtering Logic

The `list_dir()` function iterates through filesystem entries while skipping symbolic links (`DT_LNK`) and restricted directories (such as `/dev` or `/bin`):

```c
static void list_dir(const char *dir_name,BOOL writeToDisk,NSString *outputDir,BOOL getSymbols,BOOL recursive,BOOL simpleHeader,BOOL skipAlreadyFound,BOOL skipApplications){
    
    DIR * d;
    d = opendir (dir_name);
    
    if (! d) {
        return;
    }
    
    while (1) {
        struct dirent * entry;
        const char * d_name;
        
        entry = readdir (d);
        if (! entry) {
            break;
        }
        while (entry && entry->d_type == DT_LNK){
            entry = readdir (d);
        }
...
```
[main.xm:88-109]()

Once a valid file path is assembled, `list_dir` inspects the path components to ensure it targets an application, framework, or bundle before invoking `parseImage()`:

```c
                if ([[imageWithoutLastPart lastPathComponent] rangeOfString:@".app"].location!=NSNotFound  || [[imageWithoutLastPart lastPathComponent] rangeOfString:@".framework"].location!=NSNotFound || [[imageWithoutLastPart lastPathComponent] rangeOfString:@".bundle"].location!=NSNotFound){
                    NSString *skipString=[imageWithoutLastPart lastPathComponent];
                    skipString=[skipString stringByReplacingOccurrencesOfString:@".framework" withString:@""];
                    skipString=[skipString stringByReplacingOccurrencesOfString:@".bundle" withString:@""];
                    skipString=[skipString stringByReplacingOccurrencesOfString:@".app" withString:@""];
                    
                    if ([skipString isEqualToString:[imageToPass lastPathComponent]]){
                        parseImage((char *)[imageToPass UTF8String ],writeToDisk,outputDir,getSymbols,recursive,YES,simpleHeader,skipAlreadyFound,skipApplications,0);
                    }
                }
```
[main.xm:146-157]()

Sources: [main.xm:88-159]()

---

