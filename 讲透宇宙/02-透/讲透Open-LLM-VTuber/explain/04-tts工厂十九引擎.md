# 04｜TTS 工厂——十九个引擎的统一大门

## 角色定位

`tts_factory.py` 是语音合成子系统唯一的分发入口：LLM 文本要变成声音必须过 `TTSFactory.get_tts_engine(engine_type, **kwargs)`（tts_factory.py:6-7）——按一个字符串分发到 19 个引擎之一。云 API（azure/edge/minimax/elevenlabs）、本地模型（sherpa_onnx/piper/pyttsx3）、自建克隆服务（gpt_sovits/cosyvoice）全部收敛到同一同步签名后。生产代码唯一调用方在 service_context.py:338，配置不变则复用实例（:336）。:8-215 就是一张"字符串→构造器"路由表。

## 内部结构

主体是 19 连 if-elif，分支起始行：azure :8、bark :18、edge :22、pyttsx3 :26、cosyvoice :30、cosyvoice2 :44、melo :60、x_tts :69、gpt_sovits :77、siliconflow :91、coqui :105、fish_api :115、minimax :124、sherpa_onnx :134、openai :138、spark :158、elevenlabs :175、cartesia :188、piper :201，兜底 `raise ValueError`（:214-215）。每个分支两步：惰性 `from .xxx_tts import TTSEngine`，再 `kwargs.get()` 逐参解包传构造器。两个异类：sherpa_onnx 直接 `SherpaOnnxTTSEngine(**kwargs)` 整体透传（:137）；openai 挂五条"Will use default"注释（:143-155）。文件尾 :221-227 是 spark_tts `__main__` 演示块，硬编码作者 Windows 本地路径 `D:\python\spark_tts\收集的语音\纳西妲-完整.mp3`（:225）。

契约面在 tts_interface.py（不足百行）：抽象方法 `generate_audio(text, file_name_no_ext=None) -> str` 返回音频文件路径（:27-40）；`async_generate_audio` 默认 `await asyncio.to_thread(self.generate_audio, ...)`（:25）——引擎只写同步代码，异步包装免费获得；`remove_file` 清理缓存文件（:42-59）；`generate_cache_file_name` 统一生成 `cache/` 下跨平台路径（:61-81）。

## 外部连接

三个标本代表三类生态位。edge_tts.py（免费云）：默认音色 `en-US-AvaMultilingualNeural`（:17），`edge_tts.Communicate(text, self.voice)` 加 `save_sync` 落盘 mp3（:21、:43-44）；失败时提示"edge-tts 可能被区域封锁"并返回 None（:46-48）。sherpa_onnx_tts.py（本地）：构造器内就加载 `sherpa_onnx.OfflineTts`（:48、:77），生成 `self.tts.generate(text, sid=self.sid, speed=self.speed)`（:93），soundfile 写 16bit PCM wav（:101-106）。注意它是 OfflineTts 整句离线合成、并非流式——外部资料常把这个引擎说成"本地流式"，与源码不符。gpt_sovits_tts.py（声音克隆 API）：向默认 `http://127.0.0.1:9880/tts` 发 GET（:14、:51），靠 `ref_audio_path` 参考音频克隆音色（:41），生成前正则剥掉 `[...]` 括注（:36）。

上游接线在 service_context.init_tts：`getattr(tts_config, tts_config.tts_model.lower()).model_dump()` 把 pydantic 子配置摊平成 kwargs（service_context.py:338-340）——tts_model 字符串同时选中工厂分支与 TTSConfig 的同名子配置属性。下游两处消费：主链路 conversations/tts_manager.py:169-172（文件名=时间戳+uuid）；routes.py:221-228 是按句循环合成的第二条路径。

## 数据流

一次合成的走位：TTSConfig.tts_model → init_tts 配置变才重建（service_context.py:336）→ 工厂惰性 import 构造 → tts_manager._generate_audio 调异步门面（tts_manager.py:169）→ to_thread 丢线程池（tts_interface.py:25）→ 引擎写 `cache/<名>.<扩展名>` 返回路径 → prepare_audio_payload 按序号入队（tts_manager.py:143-149）→ finally `remove_file` 删缓存（:161-164）。cache/ 是中转站，文件活不过一次播放。扩展名各引擎自报：edge mp3（edge_tts.py:21）、sherpa wav（sherpa_onnx_tts.py:42）、gpt_sovits 跟随配置（gpt_sovits_tts.py:35）。

## 设计决策

一是惰性导入，这是全文件的灵魂：19 个引擎背后是 19 套依赖，bark/coqui/sherpa_onnx 动辄数 GB，分支内 import 保证用户只安装所选引擎的依赖。二是有意不用注册表/插件机制——if-elif 直白可 grep，加第 20 个引擎就是加一个分支，对社区项目简单性优先于扩展性。三是"同步契约+基类异步门面"（tts_interface.py:25），把 asyncio 责任收进基类，引擎作者零异步心智负担。

但若干细节经不起推敲（均为源码实证）：方法返回注解写 `-> Type[TTSInterface]`（tts_factory.py:7），实际返回的是实例而非类；gpt_sovits 默认 `streaming_mode: str = "ture"` 拼写错误（gpt_sovits_tts.py:22），且注释写 "Send POST request" 实为 `requests.get`（:50-51）；openai 分支注释声称缺参时用 openai_tts.py 的默认 "kokoro" 兜底（tts_factory.py:143），但配置层默认就是 None（config_manager/tts.py:454），model_dump 摊出的 None 经 `kwargs.get` 后仍以显式参数覆盖构造器默认（openai_tts.py:25-28）——配置驱动路径上那组构造器默认值实际用不到，model=None 会被原样发给兼容端点（openai_tts.py:92）。

## 新人提示

- 接新引擎四步：写 `xxx_tts.py` 继承 TTSInterface、实现同步 `generate_audio` → 在 config_manager/tts.py 加子配置与 tts_model 枚举 → 工厂加一个分支 → 别从老引擎抄 `sys.path.append(current_dir)` 这类遗留（edge_tts.py:8-9）。
- 这 500 行里注释/签名与实现打架不止一处（见上节四例），读代码时以代码为准。
- `file_name_no_ext` 文档标注 deprecated（tts_interface.py:18、:33），但 tts_manager 仍在传它生成唯一文件名（tts_manager.py:171）——想改签名前先理清这对矛盾。
- 排查"没声音"：各引擎失败路径普遍静默返回 None（edge :48、sherpa :99、gpt_sovits :64），先看日志再查 cache/ 是否落盘、扩展名与播放端是否匹配。
- `__main__` 演示块传的 `used_voices` 参数 spark 分支根本不读取（分支读的是 prompt_wav_upload，tts_factory.py:169），这段示例已腐烂，勿当文档照抄。
