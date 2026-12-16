<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · extra page Accessibility Screen Capture and Tools · fetched 2026-11-13 -->

# Accessibility Screen Capture and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneControl.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneControl.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneGuest.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneGuest.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SystemActions.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SystemActions.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCorePromptOwnerTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCorePromptOwnerTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolSchemaTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolSchemaTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/CollectedItemsPageTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/CollectedItemsPageTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigestTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigestTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservationFormatTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservationFormatTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservationTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservationTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdictTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdictTest.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContentTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContentTest.kt)
- [app/lib/l10n/parts/a11y_restore_en.arb](app/lib/l10n/parts/a11y_restore_en.arb)
- [app/lib/l10n/parts/a11y_restore_zh.arb](app/lib/l10n/parts/a11y_restore_zh.arb)
- [app/test/phone/a11y_restore_test.dart](app/test/phone/a11y_restore_test.dart)
- [docs/guide/en/11-faq.md](docs/guide/en/11-faq.md)
- [docs/guide/zh/11-faq.md](docs/guide/zh/11-faq.md)

</details>



## Purpose and Scope
This page documents the Android accessibility automation and screen capture subsystem in `dsh-Go`, located primarily under `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/` and `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/`. This subsystem enables the AI model to observe the device's UI via accessibility trees and screenshots, execute actions with strict safety checks, maintain token-efficient screen digests, and render interactive overlay controls.

---

## 1. Accessibility Tree Capture and Window Analysis
The accessibility capture pipeline queries the system for active windows, filters chrome elements, handles sensitive or unreadable views, and builds a lightweight intermediate representation (`UiNode`, `UiWindow`) used by formatting and driver layers.

### Key Classes and Functions
* `TreeCapture`: Singleton object responsible for scanning accessibility windows via `AccessibilityService.windows`, sorting them by layer, and converting raw nodes into platform-agnostic structures [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt:59-137]().
* `Capture`: Represents a single read of windows on the main display, holding native node references (`AccessibilityNodeInfo`), keyboard state, and window meta flags like `hiddenWindowTitle` and `unreadableWindowTitle` [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt:16-48]().
* `WindowContent`: Utility object that distinguishes between empty layout shells, usable text-poor views, and missing root gaps (such as secure or filtered application dialogs) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt:1-36]().
* `UiNode` / `UiWindow` / `Box`: Plain data classes modeling nodes, windows, and rectangular pixel boundaries without depending on Android UI framework classes directly, enabling JVM unit testing [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt:1-85]().
* `CollectedItems`: Manages deduplicated list collection during scroll-and-collect loops, ensuring items are matched by text and order [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt:91-126]().

```mermaid
graph TD
    AccessibilityService["AccessibilityService.windows"] --> TreeCapture["TreeCapture.capture()"]
    TreeCapture --> WindowAnalysis["WindowContent.usable() / rootGap()"]
    WindowAnalysis --> CaptureResult["Capture (List<UiWindow>, List<AccessibilityNodeInfo>)"]
    CaptureResult --> ScreenFormat["ScreenFormat.format()"]

    sub5["Sources"]
    sub5 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt:59-137"]
    sub5 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt:1-36"]
    sub5 --- f3["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt:1-85"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/TreeCapture.kt:59-137](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/WindowContent.kt:1-36](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/UiTree.kt:1-85]()

---

## 2. Screen Formatting, Digestion, and Verdicts
To minimize token usage and prevent models from processing stale or verbose trees, raw accessibility trees are formatted into concise text representations, digested against previous observations, and paired with verifiable action verdicts.

### Key Components
* `ScreenFormat`: Converts `ScreenInput` into a `FormattedScreen` containing numbered interactive elements, zone markers (`顶部`, `中部`, `底部`), and character budget limitations [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt:24-167]().
* `ScreenDigest`: Compares the current formatted screen against the previous screen. If elements match in order and count, unchanged lines are collapsed (e.g., `（与 s7 相同，编号不变）`), saving model tokens [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt:12-48]().
* `ScreenVerdict`: Generates status notes after actions (such as `界面没有明显变化。`, `内容没有变化，可能已经到头了。`, or keyboard state transitions) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt:11-35]().
* `ScreenObservation`: Tracks context stability, package names, window lists, and keyboard visibility across observation steps [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt:4-43]().

```mermaid
graph TD
    FormattedScreen["FormattedScreen"] --> ScreenDigest["ScreenDigest.text()"]
    PreviousScreen["Previous FormattedScreen"] --> ScreenDigest
    ScreenDigest --> OutputText["Concise Delta Text"]
    ActionExecution["PhoneAction execution"] --> ScreenVerdict["ScreenVerdict.note()"]

    sub6["Sources"]
    sub6 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt:24-167"]
    sub6 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt:12-48"]
    sub6 --- f3["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt:11-35"]
    sub6 --- f4["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt:4-43"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenFormat.kt:24-167](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenDigest.kt:12-48](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenVerdict.kt:11-35](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenObservation.kt:4-43]()

---

## 3. Main Screen Driver and Screen Shooter
`MainScreenDriver` coordinates interaction loops on the primary display, managing timeouts, availability checks, and execution coordination with `ScreenShooter`.

### Implementation Details
* `MainScreenDriver`: Implements `PhoneDriver` for `PhoneScreen.MAIN`. Blocks bridge worker threads within strict time budgets (observe < 5s, actions < 15s, collection < 100s). Re-reads trees and verifies element fingerprints before executing any action [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt:42-139]().
* `ScreenShooter`: Captures window or display bitmaps (API 30+), hides overlays during capture if necessary, greys out sensitive word bounding boxes, draws element number markers, and compresses JPEGs with dimension scaling [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt:40-130]().
* `ImageGeometry`: Maps image pixel coordinates back to physical screen coordinates (`screen = origin + image / scale`) [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt:27-32]().

```mermaid
graph TD
    MainDriver["MainScreenDriver.observe()"] --> CheckAvailability["availability()"]
    CheckAvailability --> CaptureTree["TreeCapture.capture()"]
    CaptureTree --> PublishSnap["publish()"]
    PublishSnap --> MaybeShoot{image requested?}
    MaybeShoot -- Yes --> Shooter["ScreenShooter.shoot()"]
    Shooter --> GeometryMapping["ImageGeometry.toScreen()"]
    MaybeShoot -- No --> ReturnSnapshot["Return ScreenSnapshot"]

    sub7["Sources"]
    sub7 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt:42-139"]
    sub7 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt:27-130"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/MainScreenDriver.kt:42-139](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ScreenShooter.kt:27-130]()

---

## 4. Phone Core Tool Schemas and Safety Gates
The phone automation subsystem exposes tool schemas to the engine and enforces safety policies via `SafetyGate`.

### Key Components
* `PhoneCore` / `PhoneToolCatalog`: Defines tool definitions (such as `observe`, `tap`, `input_text`, `scroll`, `collect`) exposed to the execution harness.
* `SafetyGate`: Inspects actions and screen content against safety rules, flagging sensitive fields or triggering confirmation gates when risky keywords or protected package interactions are encountered.

```mermaid
graph TD
    ModelRequest["Model Tool Call"] --> PhoneCore["PhoneCore / PhoneToolCatalog"]
    PhoneCore --> SafetyGate["SafetyGate.validate()"]
    SafetyGate -- Approved --> Actuator["Actuator / MainScreenDriver"]
    SafetyGate -- Restricted --> Blocked["Return Safety Error"]

    sub8["Sources"]
    sub8 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt"]
    sub8 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt"]
    sub8 --- f3["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/SafetyGate.kt](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneToolCatalog.kt]()

---

## 5. UI Overlays
Visual feedback and control interfaces are rendered directly over other apps using system overlays.

### Key Components
* `ControlOverlay`: Manages the overall floating overlay hierarchy on the screen.
* `OverlayBall`: Floating pill or ball widget providing quick touch access, agent status indicators, and collapsible menu interactions.

```mermaid
graph TD
    AccessibilityService["PhoneA11yService"] --> ControlOverlay["ControlOverlay"]
    ControlOverlay --> OverlayBall["OverlayBall"]
    ControlOverlay --> ScreenShooterHide["hideForCapture()"]

    sub9["Sources"]
    sub9 --- f1["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt"]
    sub9 --- f2["app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt"]
```
Sources: [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt](), [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt]()

---

