<!-- source: DeepWiki mcp.deepwiki.com · repo tobspr-games/shapez.io · page 6 Build Pipeline · fetched 2026-11-12 -->

# Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gulp/babel.config.js
- gulp/buildutils.js
- gulp/css.js
- gulp/docs.js
- gulp/ftp.js
- gulp/gulpfile.js
- gulp/image-resources.js
- gulp/package.json
- gulp/sounds.js
- gulp/yarn.lock
- package.json
- res_raw/atlas.json
- src/css/animations.scss
- src/js/platform/browser/sound.js
- src/js/platform/sound.js
- src/js/translations.js
- yarn.lock

</details>



## Purpose and Overview

The build pipeline in shapez.io is responsible for transforming the source code, assets, and other resources into deployable formats for different platforms. This includes processing JavaScript code, bundling assets, optimizing images, compiling SCSS to CSS, processing sounds, and generating deployable packages for web browsers and standalone applications.

This document focuses on the build system architecture and process. For information about the asset pipeline specifically, see [Asset Pipeline](#6.1).

Sources: [gulp/gulpfile.js:1-318](), [package.json:1-106]()

## Architecture Overview

The build pipeline is built on [Gulp](https://gulpjs.com/), a task runner that automates various development workflows. The system is organized into modular task sets for different aspects of the build process.

```mermaid
flowchart TD
    subgraph "Build Pipeline Architecture"
        gulpfile["gulpfile.js"] --> imgres["Image Resources"]
        gulpfile --> css["CSS Processing"]
        gulpfile --> sounds["Sounds Processing"]
        gulpfile --> js["JavaScript Bundling"]
        gulpfile --> html["HTML Generation"]
        gulpfile --> ftp["FTP Deployment"]
        gulpfile --> standalone["Standalone Builds"]
        gulpfile --> translations["Translations"]
        
        imgres --> atlas["Atlas Generation"]
        imgres --> imageOpt["Image Optimization"]
        
        sounds --> sfx["SFX Processing"]
        sounds --> music["Music Processing"]
        
        js --> webpack["Webpack Bundling"]
        js --> babel["Babel Transpilation"]
        
        standalone --> steam["Steam Packaging"]
        standalone --> electron["Electron Packaging"]
    end
```

Sources: [gulp/gulpfile.js:43-55](), [gulp/package.json:1-124]()

## Build Configuration

The build system is configured through several files:

- **package.json**: Defines dependencies and scripts for running various build tasks
- **gulp/package.json**: Dependencies specific to the build system
- **gulp/babel.config.js**: Configuration for JavaScript transpilation
- **gulp/build_variants.js**: Defines different build targets

### Build Variants

The build pipeline supports multiple build variants for different platforms and distribution channels:

```mermaid
flowchart TD
    subgraph "Build Variants"
        root["Build Variants"] --> web["Web Variants"]
        root --> standalone["Standalone Variants"]
        
        web --> webDev["web-dev\n(Development)"]
        web --> webLocalhost["web-localhost\n(Local Testing)"]
        web --> webShapezio["web-shapezio\n(Production)"]
        web --> webShapezioBeta["web-shapezio-beta\n(Beta)"]
        
        standalone --> steam["standalone-steam\n(Steam Release)"]
        standalone --> steamDemo["standalone-steam-demo\n(Steam Demo)"]
        standalone --> steamChina["standalone-steam-china\n(China)"]
        standalone --> steamChinaDemo["standalone-steam-china-demo\n(China Demo)"]
    end
```

For each variant, the build system generates appropriate task chains to build, bundle, and serve the application.

Sources: [gulp/gulpfile.js:238-278]()

## Build Process

The build process consists of several stages that run in sequence for a complete build:

```mermaid
flowchart LR
    subgraph "Build Process Flow"
        start["Start Build"] --> cleanup["Clean Up"]
        cleanup --> prepare["Prepare Resources"]
        prepare --> buildResources["Build Resources"]
        buildResources --> buildCode["Build Code"]
        buildCode --> postBuild["Post-Build Tasks"]
        postBuild --> bundle["Bundle (If Standalone)"]
    end
```

### 1. Cleanup

The first stage cleans up previous build artifacts to ensure a fresh build.

```javascript
// Clean up tasks
gulp.task("utils.cleanup", 
    gulp.series("utils.cleanBuildFolder", "utils.cleanImageBuildFolder", "utils.cleanBuildTempFolder")
);
```

Sources: [gulp/gulpfile.js:94-97]()

### 2. Preparation

This stage sets up the build environment:

```javascript
// Preparation tasks
gulp.task("build.prepare.dev",
    gulp.series(
        "utils.cleanup",
        "utils.copyAdditionalBuildFiles",
        "localConfig.findOrCreate",
        "imgres.buildAtlas",
        "imgres.atlasToJson",
        "imgres.atlas",
        "sounds.dev",
        "imgres.copyImageResources",
        "imgres.copyNonImageResources",
        "translations.fullBuild",
        "css.dev"
    )
);
```

Sources: [gulp/gulpfile.js:220-235]()

### 3. Resource Building

The system builds and processes various resources:

- **Texture Atlas**: Images are packed into atlases for efficient rendering
- **Sounds**: Processed and optimized
- **Translations**: Converted from YAML to JSON
- **CSS**: Compiled from SCSS and optimized

Sources: [gulp/gulpfile.js:209-209](), [gulp/image-resources.js:1-206](), [gulp/sounds.js:1-135]()

### 4. Code Building

JavaScript code is transpiled using Babel and bundled with Webpack:

```javascript
// Code building tasks
gulp.task(buildName + ".code",
    gulp.series(
        data.standalone ? "sounds.fullbuildHQ" : "sounds.fullbuild",
        "translations.fullBuild",
        "js." + variant + ".prod"
    )
);
```

Sources: [gulp/gulpfile.js:243-251]()

### 5. Post-Build

Post-build tasks include final optimizations and cleanup:

```javascript
gulp.task("step.postbuild", gulp.series("imgres.cleanupUnusedCssInlineImages", "step.deleteEmpty"));
```

Sources: [gulp/gulpfile.js:215-215]()

### 6. Bundling (for Standalone)

For standalone variants, the system packages the application:

```javascript
gulp.task("bundle." + variant + ".from-windows", 
    gulp.series(buildName, "standalone." + variant + ".build-from-windows")
);
```

Sources: [gulp/gulpfile.js:263-270]()

## Asset Processing Pipeline

The build system includes specialized pipelines for different types of assets:

```mermaid
flowchart TD
    subgraph "Asset Processing Pipeline"
        assets["Source Assets"] --> images["Image Assets"]
        assets --> soundFiles["Sound Files"]
        assets --> cssFiles["CSS/SCSS Files"]
        assets --> jsFiles["JavaScript"]
        
        images --> buildAtlas["Build Atlas"]
        images --> atlasToJson["Convert Atlas to JSON"]
        images --> optimizeImages["Optimize Images"]
        
        buildAtlas --> atlasTexture["Atlas Textures"]
        
        soundFiles --> sfxSprites["Generate SFX Sprites"]
        soundFiles --> musicProcess["Process Music"]
        
        sfxSprites --> optimizeSfx["Optimize SFX"]
        
        cssFiles --> sassCompile["Compile SCSS"]
        sassCompile --> postCssProcess["PostCSS Processing"]
        postCssProcess --> minifyCss["Minify CSS"]
        
        jsFiles --> babelTranspile["Babel Transpilation"]
        babelTranspile --> webpackBundle["Webpack Bundle"]
    end
```

### Image Processing

Images are processed using a LibGDX texture packer to create optimized sprite atlases:

```javascript
gulp.task("imgres.buildAtlas", cb => {
    const config = JSON.stringify("../res_raw/atlas.json");
    const source = JSON.stringify("../res_raw");
    const dest = JSON.stringify("../res_built/atlas");
    
    // Execute texture packer
    execute(`java -jar runnable-texturepacker.jar ${source} ${dest} atlas0 ${config}`);
    // ...
});
```

Sources: [gulp/image-resources.js:75-115](), [res_raw/atlas.json:1-22]()

### Sound Processing

Sounds are processed into sprites for efficient loading and playback:

```javascript
gulp.task("sounds.sfxGenerateSprites", () => {
    return gulp
        .src([path.join(soundsDir, "sfx", "**", "*.wav"), path.join(soundsDir, "sfx", "**", "*.mp3")])
        .pipe($.plumber())
        .pipe(
            audiosprite({
                format: "howler",
                output: "sfx",
                gap: 0.1,
                export: "mp3",
            })
        )
        .pipe(gulp.dest(path.join(builtSoundsDir)));
});
```

Sources: [gulp/sounds.js:76-89](), [src/js/platform/sound.js:1-294](), [src/js/platform/browser/sound.js:1-209]()

### CSS Processing

CSS files are processed using SASS and PostCSS for optimizations:

```javascript
function mainTask({ cachebust, isProd }) {
    return gulp
        .src("../src/css/main.scss", { cwd: __dirname })
        .pipe($.plumber())
        .pipe($.dartSass.sync().on("error", $.dartSass.logError))
        .pipe(
            $.postcss([
                $.postcssCriticalSplit({
                    blockTag: "@load-async",
                    output: "rest",
                }),
            ])
        )
        .pipe($.postcss(postcssPlugins(isProd, { cachebust })))
        .pipe(gulp.dest(buildFolder))
        .pipe(browserSync.stream());
}
```

Sources: [gulp/css.js:93-109](), [src/css/animations.scss:1-19]()

## Deployment Process

The build pipeline supports deployment to various environments:

```mermaid
flowchart TD
    subgraph "Deployment Workflows"
        build["Build Complete"] --> webDeploy["Web Deployment"]
        build --> standaloneDeploy["Standalone Deployment"]
        
        webDeploy --> ftpUpload["FTP Upload"]
        ftpUpload --> env["Environment"]
        
        env --> staging["Staging"]
        env --> production["Production"]
        
        standaloneDeploy --> steamBuild["Steam Build"]
        standaloneDeploy --> steam["Steam Platform"]
    end
```

### Web Deployment

Web deployment is handled through FTP:

```javascript
gulp.task("ftp.upload.${deployEnv}", 
    gulp.series(
        "ftp.writeVersion",
        `ftp.upload.${deployEnv}.game`,
        `ftp.upload.${deployEnv}.indexHtml`,
        `ftp.upload.${deployEnv}.additionalFiles`
    )
);
```

Sources: [gulp/ftp.js:87-95](), [gulp/buildutils.js:1-48]()

### Standalone Deployment

Standalone builds are bundled for distribution platforms like Steam:

```javascript
gulp.task("bundle.steam.from-windows",
    gulp.series(
        "utils.cleanBuildOutputFolder",
        "bundle.standalone-steam.from-windows",
        "bundle.standalone-steam-china.from-windows"
    )
);
```

Sources: [gulp/gulpfile.js:296-302]()

## Development Workflow

The development workflow is streamlined for efficient iteration:

```mermaid
flowchart LR
    subgraph "Development Workflow"
        start["Start Development"] --> serveTask["gulp (default)"]
        serveTask --> watchFiles["Watch Files"]
        watchFiles --> buildAuto["Automatic Rebuild"]
        buildAuto --> browserSync["Browser Refresh"]
        browserSync --> develop["Continue Development"]
        develop --> watchFiles
    end
```

The default gulp task sets up a development server with live reloading:

```javascript
gulp.task("default", gulp.series("serve.web-localhost"));
```

Sources: [gulp/gulpfile.js:317-317]()

File watching is configured to monitor changes and trigger appropriate rebuilds:

```javascript
function serveHTML({ version = "web-dev" }) {
    browserSync.init({
        server: [buildFolder, path.join(baseDir, "mod_examples")],
        port: 3005,
        // ...
    });

    // Watch for file changes
    gulp.watch(["../src/**/*.scss"], gulp.series("css.dev"));
    gulp.watch("../src/**/*.html", gulp.series("html." + version + ".dev"));
    // ...
}
```

Sources: [gulp/gulpfile.js:147-205]()

## Translation Pipeline

Translations are processed from YAML files to JSON for use in the game:

```javascript
gulp.task("translations.convertToJson", () => {
    // Process YAML to JSON
    // ...
});
```

The game loads translations through a central system:

```javascript
export function updateApplicationLanguage(id) {
    logger.log("Setting application language:", id);

    const data = LANGUAGES[id];

    if (!data) {
        logger.error("Unknown language:", id);
        return;
    }

    if (data.data) {
        logger.log("Applying translations ...");
        matchDataRecursive(T, data.data);
    }
}
```

Sources: [src/js/translations.js:1-138]()

## Build Scripts

The package.json file defines several useful scripts for the build process:

| Script | Purpose |
|--------|---------|
| `dev` | Start local development server |
| `devStandalone` | Start standalone development server |
| `tslint` | Run TypeScript linting |
| `lint` | Run ESLint |
| `publishOnItch` | Publish to Itch.io platform |
| `publishOnSteam` | Publish to Steam platform |
| `publishWeb` | Deploy web version |
| `syncTranslations` | Sync translation files |

Sources: [package.json:9-23]()

## Conclusion

The shapez.io build pipeline is a comprehensive system for transforming source code and assets into deployable packages for different platforms. It efficiently handles various asset types, supports multiple build variants, and provides streamlined workflows for both development and deployment.

---

