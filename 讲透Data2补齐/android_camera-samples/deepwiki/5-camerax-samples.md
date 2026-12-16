<!-- source: DeepWiki mcp.deepwiki.com · repo android/camera-samples · page 5 CameraX Samples · fetched 2026-11-22 -->

# CameraX Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt](app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt)
- [app/src/main/res/values/strings.xml](app/src/main/res/values/strings.xml)

</details>



This page provides a high-level overview of the CameraX sample modules included in the Android Camera Samples Catalog [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:56-145](). These samples demonstrate the practical application of the Jetpack CameraX library across various domains, including still image capture, video recording, machine learning integration, image effects, extensions, and hardware controls. 

As a parent overview, this page summarizes the categorization of CameraX modules. For in-depth technical walkthroughs, implementations, and code snippets, refer to the dedicated child pages linked below.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CatImages["Image Capture & RAW/HDR"]
        CatVideo["Video Recording & High-Speed"]
        CatML["ML & Image Analysis"]
        CatEffects["Effects & Vendor Extensions"]
        CatControls["Controls & Concurrent Camera"]
    end

    subgraph "CodeEntitySpace"
        SC["SampleCatalog.kt"]
        TakeAPhoto["CameraXTakeAPhotoScreen"]
        RawCapture["CameraXRawCaptureScreen"]
        UltraHdr["CameraXUltraHdrScreen"]
        TakeAVideo["CameraXTakeAVideoScreen"]
        SlowMotion["CameraXSlowMotionScreen"]
        HdrVideo["CameraXHdrVideo"]
        QrScanner["CameraXQrScannerScreen"]
        ImageLabeling["CameraXImageLabelingScreen"]
        Luminosity["CameraXLuminosityScreen"]
        GreenScreen["CameraXGreenScreenScreen"]
        Effects["CameraXEffectsScreen"]
        Media3Effects["CameraXMedia3EffectsScreen"]
        Extensions["CameraXExtensionsScreen"]
        LowLightBoost["CameraXLowLightBoost"]
        FeatureCombination["CameraXFeatureCombination"]
        ZoomAndTorch["CameraXZoomAndTorchScreen"]
        Exposure["CameraXExposureScreen"]
        ConcurrentCamera["CameraXConcurrentCameraScreen"]
    end

    CatImages --> SC
    CatVideo --> SC
    CatML --> SC
    CatEffects --> SC
    CatControls --> SC

    SC --> TakeAPhoto & RawCapture & UltraHdr
    SC --> TakeAVideo & SlowMotion & HdrVideo
    SC --> QrScanner & ImageLabeling & Luminosity & GreenScreen
    SC --> Effects & Media3Effects & Extensions & LowLightBoost & FeatureCombination
    SC --> ZoomAndTorch & Exposure & ConcurrentCamera
```
Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:34-54](), [app/src/main/res/values/strings.xml:23-50]()

---

## 5.1 CameraX Photo Capture (TakeAPhoto, RawCapture, UltraHDR)

The still-capture modules showcase how to leverage the CameraX `ImageCapture` use case to capture standard JPEGs, uncompressed RAW (DNG) sensor data, and high-dynamic-range Ultra HDR gain-map images. These samples illustrate proper lifecycle management, background disk saving via `MediaStoreSaver`, and advanced image viewing pipelines.

For details, see [CameraX Photo Capture (TakeAPhoto, RawCapture, UltraHDR)](#5.1).

Sources: [app/src/main/res/values/strings.xml:24-25](), [app/src/main/res/values/strings.xml:40-41](), [app/src/main/res/values/strings.xml:84-85]()

---

## 5.2 CameraX Video Samples

The video modules demonstrate the CameraX `Recorder` and `VideoCapture` APIs [app/src/main/res/values/strings.xml:26-27](). They cover standard recording, pause/resume operations [app/src/main/res/values/strings.xml:44-45](), high-speed slow-motion capture [app/src/main/res/values/strings.xml:82-83](), 10-bit HDR video [app/src/main/res/values/strings.xml:70-71](), video stabilization [app/src/main/res/values/strings.xml:76-77](), and camera flipping mid-recording [app/src/main/res/values/strings.xml:78-79]().

For details, see [CameraX Video Samples](#5.2).

Sources: [app/src/main/res/values/strings.xml:26-27](), [app/src/main/res/values/strings.xml:44-45](), [app/src/main/res/values/strings.xml:70-83]()

---

## 5.3 CameraX ML and Image Analysis Samples

Driven by the `ImageAnalysis` use case and ML Kit integrations, these samples process live camera frames in real-time [app/src/main/res/values/strings.xml:28-31](). Topics include QR code and barcode scanning [app/src/main/res/values/strings.xml:28-29](), on-device image labeling [app/src/main/res/values/strings.xml:30-31](), luminosity metering for scene brightness [app/src/main/res/values/strings.xml:38-39](), and green-screen subject segmentation combining concurrent cameras with ML Kit [app/src/main/res/values/strings.xml:48-49]().

For details, see [CameraX ML and Image Analysis Samples](#5.3).

Sources: [app/src/main/res/values/strings.xml:28-31](), [app/src/main/res/values/strings.xml:38-39](), [app/src/main/res/values/strings.xml:48-49]()

---

## 5.4 CameraX Effects and Extensions

These modules highlight advanced visual manipulation and hardware-accelerated vendor extensions. They cover `CameraEffect`-based real-time color filtering [app/src/main/res/values/strings.xml:46-47](), Media3 effects integration, OEM vendor extensions (Night, Bokeh, HDR) [app/src/main/res/values/strings.xml:32-33](), low-light boost capabilities [app/src/main/res/values/strings.xml:74-75](), and feature combination querying [app/src/main/res/values/strings.xml:80-81]().

For details, see [CameraX Effects and Extensions](#5.4).

Sources: [app/src/main/res/values/strings.xml:32-33](), [app/src/main/res/values/strings.xml:46-47](), [app/src/main/res/values/strings.xml:74-75](), [app/src/main/res/values/strings.xml:80-81]()

---

## 5.5 CameraX Camera Controls and Concurrent Camera

Focusing on `CameraControl` and `CameraInfo` APIs, these samples demonstrate fine-grained hardware manipulation such as zoom ratio and torch toggling [app/src/main/res/values/strings.xml:34-35](), exposure compensation adjustments [app/src/main/res/values/strings.xml:36-37](), and concurrent front-and-back camera previewing [app/src/main/res/values/strings.xml:42-43]().

For details, see [CameraX Camera Controls and Concurrent Camera](#5.5).

Sources: [app/src/main/res/values/strings.xml:34-43]()

---

