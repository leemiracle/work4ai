# 06 · topsdk 与资产层 —— 网关副本、语法残缺与三处资产勘误

## 一、角色定位

`WebWeaver/topsdk/` 是淘宝 TOP 开放平台网关 SDK 的裁剪副本：原版上百个能力域被砍到两个，只留 WebWeaver 读页真正用到的接口。它是报告管线的"内部后门"——`WebWeaver/tool/tool_visit.py:14-16` 直接 import 它，用 `alibaba.aidata.aignite.application.run` 应用做网页正文抓取与要点抽取，与 Jina 公网通道并存互补。同属资产层的还有三件：根 `assets/` 等配图目录、`WebWatcher/infer/docker_env/` 评测容器环境、vendored qwen_agent 的 `qwen.tiktoken` 分词词表。这四件都不在推理主链上，但每件都有值得钉板的勘误。

## 二、内部结构

topsdk 共 25 个 py 文件，三层骨架：`client.py` 是核心——`TopApiClient`（`client.py:25`）持有 appkey/app_sercet/top_gateway_url 三要素（`client.py:27`，注意 `app_sercet` 是上游遗留拼写错误，非本仓笔误），`execute_with_session` 组装 method/app_key/timestamp/sign_method 等公共参数（`client.py:44-53`，partner_id 固定 "new_python3_sdk" 见 `:52`）后交签名执行；`TopException`（`:82`）封装 error_response 五字段；`BaseRequest`（`:109`）是三方法抽象基类。`util.py:7` 的 get_sign 分发 md5（`:16`，secret+排序参数+secret 三明治拼接）与 hmac-sha256（`:34`，client 默认走后者，`client.py:33`）。两个能力域：`defaultability/defaultability.py:11` 起的 7 个方法里只有 aignite 一接口被消费；`ability304/ability304.py:3` 的 11 个授权/OpenUid 方法在本仓零调用。请求模型按 API 名一文件生成（ability304 下 10 个、defaultability 下 6 个），requirements.txt 仅 5 行 2021 年版本依赖（requests==2.26.0 等），是上游 SDK 的时代印记。

## 三、外部连接

topsdk 的活跃消费者只有 WebWeaver 一处；WebWatcher 私有链的 `jialong_visit.py:14` 虽也 import `qwen_agent.tools.private.topsdk`，但该路径在仓内不存在（private/ 下无 topsdk 子目录），属断链残留。Dockerfile 的消费方是 WebWatcher 的 scripts_eval 评测脚本群（知识图谱中 docker_env 节点连向 `agent_eval.py` 等）。qwen.tiktoken 由 vendored qwen_agent 的 tokenization 模块运行时加载。资产图目录按项目分布：根 assets/ 8 文件（performance/benchmark/family 等 2MB 级大图）、WebAgent/assets/ 7 图、各子项目各一份。

## 四、数据流

aignite 读页链：URL → 构造 `AlibabaAidataAigniteApplicationRunRequest`（inputs 带 urls 数组与 cache 开关）→ `Defaultability.alibaba_aidata_aignite_application_run` → `TopApiClient.execute_with_session` 签名 POST 到 gw.api.taobao.com → `client.py:66-78` 检查 error_response 并抛 TopException → 解析 outputs JSON 取正文。私有链版本（`jialong_visit.py:162-167`）每请求新建 TopApiClient 且凭据硬编码，`jialong_visit.py:184` 的 aignite token 与 `:212-215` 的 EAS wiki 服务 Authorization 头同样明文——三处泄露是本仓最大的卫生问题。

## 五、设计决策与勘误

四条硬勘误。其一，ability304/request 下 3 个文件语法残缺：`taobao_httpdns_get_request.py:9-14` 的 `def __init__` 空函数体缺 pass，py_compile 复现 IndentationError（appip/openuid_get 两兄弟同病同位置）。但这是休眠缺陷——三个 __init__.py 全空、`ability304.py` 只 import client、消费方 tool_visit 只碰 defaultability 链，整仓没有任何路径会加载这三个文件，只有手工 import 才炸。其二，根 `assets/README.md` 实为 PNG 图片（1290x414 RGB，file 命令实证），命名错位的孤儿资产，全仓 grep 零引用。其三，docker_env 物理上只有单个 Dockerfile（1177B）且是单 stage——`Dockerfile:1` 直接 `FROM nvidia/cuda:11.8.0-base-ubuntu22.04`，deadsnakes 装 py3.10、阿里 pip 源、287 行 pinned 的 requirements.txt；知识图谱里的 `Dockerfile:cuda` 是 service 变体节点（带一条指向自身的边），物理文件不存在，阅图时勿当真。其四，`client.py:63` 用 `is not 200` 比较字面量触发 SyntaxWarning，属上游原版代码质量。另有小 smells：`tool_visit.py:18-19` 连续两行重复 import AutoTokenizer；`tool_visit.py:44` 把 WEBCONTENT_MAXLENGTH 硬编码 24000（其余各代均走 env 默认 150000）；ScraperReader 在 tool_visit.py:50 与 tool_retrieve.py:40 双份复制。

## 六、新人提示

复用 topsdk 只走 defaultability+aignite 这条已验证路径，别 import ability304 整包（三个语法残缺文件会炸 import）；凭据一律改环境变量，上游硬编码的 appkey/token 已属泄露资产应视为作废。构建 WebWatcher 镜像时注意 build context 要在能解析 `docker_env/requirements.txt` 相对路径的目录层级。qwen.tiktoken（151643 行 base64 词表，`IQ== 0` 起头）是 vendored 框架的运行时资源，删除会导致 tokenization 退化。写仓内文档引用 Dockerfile 时统一按单文件表述，图谱的 :cuda 变体节点需在图中甄别。
