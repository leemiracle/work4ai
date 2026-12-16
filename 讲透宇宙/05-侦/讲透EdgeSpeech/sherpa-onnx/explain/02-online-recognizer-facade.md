# 02 · 门面、pimpl 与工厂——online-recognizer.cc + online-recognizer-impl.cc：`OnlineRecognizer` 只是一个壳

> 基于 sherpa-onnx commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/csrc/online-recognizer.cc` 322 行、impl 370 行）。

## 角色定位

`OnlineRecognizer` 是 C++ 用户唯一握住的句柄，但它**不做识别**：唯一成员是 `std::unique_ptr<OnlineRecognizerImpl> impl_`（`sherpa-onnx/csrc/online-recognizer.h:243`），构造函数只调工厂 `Create(config)` 填充它（`sherpa-onnx/csrc/online-recognizer.cc:222-223`）。工厂按"哪个模型路径非空"挑一个具体实现（共 9 个子类）。用户链路 `CreateStream → IsReady → DecodeStreams → GetResult → IsEndpoint → Reset` 每步都是一行转发。

## 内部结构

`online-recognizer.cc`（门面层）：

- `sherpa-onnx/csrc/online-recognizer.cc:32-86` 匿名命名空间 `VecToString<T>` + `Result::AsJsonString`：12 个字段序列化成 JSON。
- `sherpa-onnx/csrc/online-recognizer.cc:88-196` `Config::Register` / `Validate`：级联注册子配置与各开关并校验，最后转交 `model_config.Validate()`。
- `sherpa-onnx/csrc/online-recognizer.cc:222-310` 门面方法：两个构造（普通 + `Manager*` 模板）、`= default` 析构、8 个一行转发。
- `sherpa-onnx/csrc/online-recognizer.cc:262-304` 自由函数 `RemoveLeadingPunct(Result*)`：去首标点并同步裁掉对应 token 的时间戳/分数。

`online-recognizer-impl.cc`（工厂与公共基类实现）：

- `sherpa-onnx/csrc/online-recognizer-impl.cc:47-59` 两个 `static` 辅助：QNN transducer 是否配置、是否 NeMo Parakeet Unified。
- `sherpa-onnx/csrc/online-recognizer-impl.cc:61-236` `Create` 两版：路由主体（`Manager*` 模板版逻辑相同）。
- `sherpa-onnx/csrc/online-recognizer-impl.cc:238-330` 基类构造两版：装配 ITN 链与同音替换器。
- `sherpa-onnx/csrc/online-recognizer-impl.cc:332-352` `ApplyInverseTextNormalization` / `ApplyHomophoneReplacer`：供子类 `GetResult` 末尾调用。

所有权：门面持有 `impl_`；基类 `config_` 按值、`itn_list_`/`hr_` 持 unique_ptr（`sherpa-onnx/csrc/online-recognizer-impl.h:64-69`）；`OnlineStream*` 一律裸指针借用。

## 外部连接

门面 include 自身头、`online-recognizer-impl.h`、`file-utils.h`、`text-utils.h`；调用 `RemoveLeadingSpaces`、`RemoveLeadingPunct(std::string)`（字符串版 `sherpa-onnx/csrc/text-utils.cc:1297`）、`FileExists`。impl.cc include 各具体实现头、`session.h`、`onnx-utils.h`、`fst-utils.h`、kaldifst/far。门面头 `online-recognizer.h` 被全仓 20 个文件 include（csrc 下 16，含 2 个测试文件：主程序 `sherpa-onnx.cc`、alsa/microphone/vad-with-online-asr 三个示例、门面与实现头、7 个后端实现头〔含 QNN 2、RKNN 1〕、websocket 实现头；csrc 外是 c-api.cc、jni 1、`python/csrc` 2）；`online-recognizer-impl.h` 被 11 个（全在 csrc）。

## 数据流

1. 构造 `OnlineRecognizer(config)` → `impl_ = Create(config)`；`Create` 先看 provider 是否 `rknn`/`qnn`（未编译对应宏则 `_Exit(-1)`）。
2. ONNX 路径：`transducer.encoder` 非空 → 用 **1 线程**临时建 decoder 会话探元数据（`sherpa-onnx/csrc/online-recognizer-impl.cc:108-116`），Parakeet 命中走 Parakeet 实现；否则看 decoder **输出个数**：1 个 → `OnlineRecognizerTransducerImpl`，否则 NeMo transducer（`sherpa-onnx/csrc/online-recognizer-impl.cc:123-129`）。
3. 否则按 `paraformer.encoder`、四个 CTC 路径依次判；全空则报错退出。子类构造先跑基类构造装 ITN 链。
4. 运行期各步一行转发；只有 `GetResult` 加两步后处理——去前导空格、去前导标点（`sherpa-onnx/csrc/online-recognizer.cc:255-260`）。

## 设计决策

1. **pimpl 隔离**。头文件只前向声明 `OnlineRecognizerImpl`，把 9 个子类和 ORT/kaldifst/fst 头挡在 .cc 里；代价是每步多一层虚函数间接。
2. **工厂靠"哪个路径非空"而非显式类型字段**。顺序 transducer → paraformer → CTC，同时填多个路径会静默选前面的；为区分两种 transducer，启动时多建一次 decoder 会话，模型越大初始化越慢。`Manager*` 模板版把同一路由再写一遍，维护要改两处。
3. **默认实现用 `_Exit` 而非异常**：`CreateStream(hotwords)` 与 `WarmpUpRecognizer` 的基类默认版直接退出（`sherpa-onnx/csrc/online-recognizer-impl.h:38-50`），只有 zipformer2 覆写了 warmup。
4. **`GetResult` 后处理放在门面**：`RemoveLeadingPunct` 同步裁掉 token 变空时对应的 `timestamps/ys_probs/lm_probs/context_scores`，保证各向量长度一致（实现见内部结构第 4 条）。

## 新人提示

- **线程数**：两文件里唯一的线程设置是工厂探测用的临时会话（`sherpa-onnx/csrc/online-recognizer-impl.cc:111-112`，固定 1 线程），与识别性能无关；真正的 `num_threads` 在 `session.cc`（第 01 篇）。门面不并行，`DecodeStreams` 批处理在第 03 篇。
- `IsEndpoint`/`Reset` 门面版只是转发（`sherpa-onnx/csrc/online-recognizer.cc:306-310`）；`enable_endpoint` 默认 `true`（`sherpa-onnx/csrc/online-recognizer.h:107`），判定式在第 05 篇。`WarmpUpRecognizer(0, mbs)` 被门面吞掉不转发。

## 附：勘误与未核实项

1. 图谱 `Config::ToString` 摘要称"多行缩进字符串"：源码是单行拼接（`sherpa-onnx/csrc/online-recognizer.cc:198-220`）；`Config::Validate` 摘要写 "num_active_paths"，字段名是 `max_active_paths`。
2. 图谱 `RemoveLeadingPunct` 摘要称"逐 UTF-8 码点判断标点"：码点判断在 text-utils 字符串版，本文件版只做 token/向量同步裁剪；基类构造摘要提到的 `LoadTextNormalizers` 不存在。
3. 图谱 `Create`/构造各漏了 `Manager*` 模板版（`sherpa-onnx/csrc/online-recognizer-impl.cc:148-236`）与两个 `static` 辅助；两文件的边偏少但不是 0（`online-recognizer.cc` imports 出 4 / calls 出 1，`online-recognizer-impl.cc` imports 出 15 / calls 出 5）。
4. 图谱文件摘要称"实例化 7 类后端"：grep 现查 9 个 `OnlineRecognizerImpl` 子类。笔记称 "DecodeStreams 后统一 RemoveLeadingSpaces"（NOTES-DIGEST.md:162）：实际在 `GetResult`。
5. 未核实项：无。
