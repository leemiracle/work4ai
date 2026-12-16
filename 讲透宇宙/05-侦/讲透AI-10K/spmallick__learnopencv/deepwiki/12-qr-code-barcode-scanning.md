<!-- source: DeepWiki mcp.deepwiki.com · repo spmallick/learnopencv · page 12 QR Code & Barcode Scanning · fetched 2026-11-19 -->

# QR Code & Barcode Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QRCode-OpenCV/.gitignore](QRCode-OpenCV/.gitignore)
- [QRCode-OpenCV/CMakeLists.txt](QRCode-OpenCV/CMakeLists.txt)
- [QRCode-OpenCV/README.md](QRCode-OpenCV/README.md)
- [QRCode-OpenCV/qrCodeOpencv.cpp](QRCode-OpenCV/qrCodeOpencv.cpp)
- [QRCode-OpenCV/qrCodeOpencv.py](QRCode-OpenCV/qrCodeOpencv.py)
- [QRCode-OpenCV/readme-images/qr-code-scanner-opencv-featured-2026.jpg](QRCode-OpenCV/readme-images/qr-code-scanner-opencv-featured-2026.jpg)
- [QRCode-OpenCV/requirements-zbar.txt](QRCode-OpenCV/requirements-zbar.txt)
- [QRCode-OpenCV/requirements.txt](QRCode-OpenCV/requirements.txt)
- [QRCode-OpenCV/tests/test_qr_code.py](QRCode-OpenCV/tests/test_qr_code.py)
- [QRCode-OpenCV/zbar-opencv-comparison.py](QRCode-OpenCV/zbar-opencv-comparison.py)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/CMakeLists.txt](WeChat-QRCode-Scanner-OpenCV/Cpp/CMakeLists.txt)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/README.md](WeChat-QRCode-Scanner-OpenCV/Cpp/README.md)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/sample-qrcode.jpg](WeChat-QRCode-Scanner-OpenCV/Cpp/sample-qrcode.jpg)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp](WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp)
- [WeChat-QRCode-Scanner-OpenCV/Python/QRCode-comparision.py](WeChat-QRCode-Scanner-OpenCV/Python/QRCode-comparision.py)
- [WeChat-QRCode-Scanner-OpenCV/Python/README.md](WeChat-QRCode-Scanner-OpenCV/Python/README.md)
- [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb](WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb)
- [WeChat-QRCode-Scanner-OpenCV/Python/qRcode-sample.mp4](WeChat-QRCode-Scanner-OpenCV/Python/qRcode-sample.mp4)
- [WeChat-QRCode-Scanner-OpenCV/Python/requirements.txt](WeChat-QRCode-Scanner-OpenCV/Python/requirements.txt)
- [WeChat-QRCode-Scanner-OpenCV/Python/sample-qrcode.jpg](WeChat-QRCode-Scanner-OpenCV/Python/sample-qrcode.jpg)
- [WeChat-QRCode-Scanner-OpenCV/README.md](WeChat-QRCode-Scanner-OpenCV/README.md)
- [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp](barcode-QRcodeScanner/barcode-QRcodeScanner.cpp)
- [barcode-QRcodeScanner/barcode-QRcodeScanner.py](barcode-QRcodeScanner/barcode-QRcodeScanner.py)
- [barcode-QRcodeScanner/zbar-test.jpg](barcode-QRcodeScanner/zbar-test.jpg)

</details>



This section provides an overview of QR code and barcode detection and decoding implementations within the LearnOpenCV repository. It covers various approaches, including OpenCV's native `QRCodeDetector`, the WeChat QR scanner, and comparisons with the ZBar library. The goal is to demonstrate different techniques for handling these common visual codes in computer vision applications.

## OpenCV QR Code Detection

This sub-section details the use of OpenCV's built-in `cv::QRCodeDetector` (C++) and `cv2.QRCodeDetector` (Python) for detecting, decoding, and rectifying QR codes. It includes examples of how to extract the data, identify the four corners of the QR code, and obtain a straightened binary image of the code. The implementation also features regression testing and a comparison with the ZBar library to highlight performance and accuracy differences.

For details, see [OpenCV QR Code Detection](#12.1).

### QR Code Detection Process

The core process involves initializing a `QRCodeDetector` object and then calling its `detectAndDecode` or `detectAndDecodeMulti` method. These methods return the decoded data, the corner points of the detected QR code, and a rectified image of the QR code.

```cpp
// C++ example
cv::QRCodeDetector detector;
cv::Mat points;
cv::Mat straight_code;
const std::string data = detector.detectAndDecode(image, points, straight_code);
```
[QRCode-OpenCV/qrCodeOpencv.cpp:73-79]()

```python
# Python example
detector = cv2.QRCodeDetector()
data, points, straight_code = detector.detectAndDecode(image)
```
[QRCode-OpenCV/qrCodeOpencv.py:42-44]()

The detected corners are then used to draw a bounding box around the QR code on the original image, and the `straight_code` provides a normalized view of the QR code's content.

### QR Code Detection Workflow

```mermaid
graph TD
    A["Input Image (e.g., qrcode-learnopencv.jpg)"] --> B{Initialize QRCodeDetector};
    B --> C{Call detectAndDecode()};
    C --> D{Output: Decoded Data};
    C --> E{Output: Corner Points};
    C --> F{Output: Rectified QR Code Image};
    E --> G{Draw Bounding Box on Original Image};
    G --> H["Annotated Image (qr-code-annotated.png)"];
    F --> I["Rectified Image (qr-code-rectified.png)"];
    H --> J{Display/Save Results};
    I --> J;
    J --> K{Validation (optional)};
```
Sources:
- [QRCode-OpenCV/qrCodeOpencv.cpp:73-79]()
- [QRCode-OpenCV/qrCodeOpencv.py:42-44]()
- [QRCode-OpenCV/qrCodeOpencv.cpp:140-152]()
- [QRCode-OpenCV/qrCodeOpencv.py:100-107]()

## WeChat & Barcode Scanners

This sub-section explores the integration of the WeChat QR code scanner, available as part of the OpenCV contrib module, for robust QR code detection. It also covers the use of the ZBar library for general barcode and QR code scanning, providing a comparative analysis with OpenCV's native capabilities. This section highlights the advantages and use cases for each approach, particularly for production environments where diverse barcode types might be encountered.

For details, see [WeChat & Barcode Scanners](#12.2).

### WeChat QR Code Scanner

The WeChat QR code scanner is integrated into OpenCV's `wechat_qrcode` module. It offers an alternative, often more robust, method for QR code detection, especially in challenging conditions. The implementation typically involves loading pre-trained models.

```cpp
// C++ example for WeChat QR Code Scanner
cv::wechat_qrcode::WeChatQRCode detector("detect.prototxt", "detect.caffemodel", "sr.prototxt", "sr.caffemodel");
std::vector<std::string> decoded_info = detector.detectAndDecode(image);
```
Sources:
- [WeChat-QRCode-Scanner-OpenCV/README.md:9]() (for model files)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp]() (conceptual usage)

### Barcode Detection with OpenCV

OpenCV also provides a `barcode` module for detecting and decoding various retail barcode types, such as EAN-8, EAN-13, UPC-A, and UPC-E. This functionality is distinct from QR code detection and is useful for applications requiring general barcode scanning.

```python
# Python example for BarcodeDetector
detector = cv2.barcode.BarcodeDetector()
detected, decoded_info, decoded_types, points = detector.detectAndDecodeWithType(image)
```
[barcode-QRcodeScanner/barcode-QRcodeScanner.py:78-80]()

### Scanner Comparison

```mermaid
graph TD
    A["Input Image"] --> B{QR Code Detection};
    B --> B1["OpenCV QRCodeDetector (cv::QRCodeDetector)"]
    B --> B2["WeChat QR Code Scanner (cv::wechat_qrcode::WeChatQRCode)"]
    B --> B3["ZBar Library (pyzbar)"]

    A --> C{Barcode Detection};
    C --> C1["OpenCV BarcodeDetector (cv::barcode::BarcodeDetector)"]
    C --> C2["ZBar Library (pyzbar)"]

    B1 --> D{Decoded QR Data};
    B2 --> D;
    B3 --> D;

    C1 --> E{Decoded Barcode Data};
    C2 --> E;

    D --> F["Output: QR Code Information"];
    E --> G["Output: Barcode Information"];

    F --> H{Comparison & Validation};
    G --> H;
```
Sources:
- [QRCode-OpenCV/qrCodeOpencv.cpp:73]()
- [QRCode-OpenCV/qrCodeOpencv.py:40]()
- [WeChat-QRCode-Scanner-OpenCV/README.md:9]()
- [barcode-QRcodeScanner/barcode-QRcodeScanner.py:78]()
- [QRCode-OpenCV/zbar-opencv-comparison.py:56]()
- [QRCode-OpenCV/zbar-opencv-comparison.py:63]()

---

