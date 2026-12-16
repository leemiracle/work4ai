<!-- source: DeepWiki mcp.deepwiki.com · repo android/camera-samples · page 6 Camera2 Samples · fetched 2026-11-22 -->

# Camera2 Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt](app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt)
- [app/src/main/res/values/strings.xml](app/src/main/res/values/strings.xml)

</details>



The Camera2 samples suite provides direct, low-level access to Android camera hardware through the `CameraManager`, `CameraDevice`, `CameraCaptureSession`, and `CaptureRequest` APIs [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24-33](). Unlike CameraX, which abstracts lifecycle and threading complexity, Camera2 samples expose granular control over pipeline setup, capture templates, hardware buffers, and vendor extensions. 

The catalog hosts ten dedicated Camera2 modules, ranging from basic still capture (`camera2-takeaphoto`) to advanced RAW/DNG processing (`camera2-rawcapture`), high-speed slow motion, HDR video, and manual sensor controls [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24-55, app/src/main/res/values/strings.xml:52-73]().

```mermaid
graph TD
    subgraph "Catalog Domain Space"
        Catalog[SampleCatalog.kt] --> C2Photo[Camera2TakeAPhotoScreen]
        Catalog --> C2Video[Camera2TakeAVideoScreen]
        Catalog --> C2Slow[Camera2SlowMotionScreen]
        Catalog --> C2Ext[Camera2ExtensionsScreen]
        Catalog --> C2Man[Camera2ManualControlsScreen]
    end

    subgraph "Low-Level Camera2 API Space"
        C2Photo --> ImgReader[ImageReader JPEG/RAW]
        C2Video --> Rec[MediaRecorder / TEMPLATE_RECORD]
        C2Slow --> HighSpeed[CameraCaptureSession.createConstrainedHighSpeedCaptureSession]
        C2Ext --> ExtSession[CameraExtensionSession]
        C2Man --> ReqBuilder[CaptureRequest.Builder SENSOR_EXPOSURE_TIME / SENSOR_SENSITIVITY]
    end
```
Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24-33](), [app/src/main/res/values/strings.xml:52-73]()

---

## 6.1. Camera2 Photo Capture (TakeAPhoto, RawCapture)

The still-capture modules (`camera2-takeaphoto` and `camera2-rawcapture`) demonstrate how to configure `ImageReader` surfaces alongside preview outputs to capture compressed JPEGs or uncompressed DNG sensor data [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:29-31, app/src/main/res/values/strings.xml:52-53,68-69](). These samples manage capture session lifecycles, trigger auto-focus/auto-exposure convergence locks, and serialize raw Bayer patterns or encoded bitmaps via `MediaStoreSaver`.

For detailed implementation specifics, capture session configurations, and the RAW DNG editor pipeline, see [Camera2 Photo Capture (TakeAPhoto, RawCapture)](#6.1).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:29-31](), [app/src/main/res/values/strings.xml:52-53,68-69]()

---

## 6.2. Camera2 Video Recording

Video modules (`camera2-takeavideo` and `camera2-hdrvideo`) utilize `MediaRecorder` or `MediaCodec` integrated with `CameraCaptureSession` using `TEMPLATE_RECORD` capture requests [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:25,32, app/src/main/res/values/strings.xml:54-55,72-73](). They handle surface creation for video encoding, dynamic range profile configurations (`DynamicRangeProfiles`), orientation hints, and file finalization through `MediaStore`.

For detailed architecture on recording pipelines, multi-stream setups, and HDR profiles, see [Camera2 Video Recording](#6.2).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:25,32](), [app/src/main/res/values/strings.xml:54-55,72-73]()

---

## 6.3. Camera2 Slow Motion (High-Speed Capture)

The `camera2-slowmotion` sample demonstrates high-speed video recording by leveraging constrained high-speed capture sessions (`CameraCaptureSession.createConstrainedHighSpeedCaptureSession`) [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:30, app/src/main/res/values/strings.xml:58-59](). It queries supported high-speed FPS ranges from camera characteristics, configures fixed frame-rate batches, and synchronizes `MediaRecorder` capture rates.

For detailed explanation of constrained high-speed session setup and stream combinations, see [Camera2 Slow Motion (High-Speed Capture)](#6.3).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:30](), [app/src/main/res/values/strings.xml:58-59]()

---

## 6.4. Camera2 Extensions and Manual Controls

The `camera2-extensions` and `camera2-manualcontrols` modules expose advanced device-specific vendor features and hardware parameters [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24,27, app/src/main/res/values/strings.xml:56-57,64-65](). `Camera2ExtensionsScreen` interacts with `CameraExtensionSession` for vendor-backed HDR, Night, and Bokeh effects, while `Camera2ManualControlsScreen` allows direct manipulation of `SENSOR_EXPOSURE_TIME`, `SENSOR_SENSITIVITY` (ISO), and lens focus distance via `CaptureRequest` keys.

For detailed usage of extension sessions and manual sensor override configurations, see [Camera2 Extensions and Manual Controls](#6.4).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24,27](), [app/src/main/res/values/strings.xml:56-57,64-65]()

---

## 6.5. Camera2 Viewfinder, Zoom and Torch Samples

This group includes `camera2-hdrviewfinder`, `camera2-zoomandtorch`, and `camera2-qrscanner` [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:26,28,33, app/src/main/res/values/strings.xml:60-63,66-67](). They demonstrate real-time frame processing pipelines without RenderScript, hardware-accelerated zoom scaling through `SCALER_CROP_REGION`, torch flash control via `FLASH_MODE`, and ML Kit barcode integration on `ImageReader` analysis streams.

For detailed analysis pipelines, zoom scaling calculations, and torch state management, see [Camera2 Viewfinder, Zoom and Torch Samples](#6.5).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:26,28,33](), [app/src/main/res/values/strings.xml:60-63,66-67]()

---

