# explain-01 · 根治理与打包：门面、构建链与两包发布

> 覆盖图谱层 1（根目录治理与原生构建，13 文件）与层 2（Python 打包与仓库脚本，12 文件），合计 25 文件全部点名。

## 1 角色定位

这一层是仓库的「门面 + 装配线」：`README.md` 对外讲清 InterpretML 是什么，治理文档（`GOVERNANCE.md:1` Governance Policy、`MAINTAINERS.md:1` 维护者名单、`CONTRIBUTING.md:1` 贡献指引、`CHANGELOG.md:1` 821 行更新日志、`ACKNOWLEDGEMENTS.md:1` 致谢名单）交代协作规则，而 `build.sh` / `build.bat` 与 `python/interpret-core/setup.py` 共同保证一条核心承诺：**用户 `pip install interpret` 时原生 C++ 库 libebm 与前端 JS bundle 都能从源码现场编出来**。理解这一层的关键是：InterpretML 不是一个纯 Python 包，它发布的 wheel 里嵌着 C 动态库和 webpack 产物，因此根目录的构建脚本与 setup.py 是一体的发布机制，不是附属品。

## 2 内部结构

**治理文档群**：`README.md` 共 831 行，结构上前 160 行是实用信息——`:28` Installation、`:37` Introducing the Explainable Boosting Machine、`:51` Supported Techniques、`:65` Train a glassbox model、`:110` 差分隐私示例、`:139` Acknowledgements、`:162` Citations；从 `:595` 到 `:777` 是 Videos / External links / Papers / Books / External tools / Contact 六节纯文献（`README.md:831` 是全仓最后一行的一句口号）。`AGENTS.md` 是给编码代理的协作守则：`:3` 自我定位「provides guidance to coding agents」，`:7` 明确「不要 reset/覆盖其他 agent 的改动」，`:11-18` 列出四个「生成物勿手改」目录（`python/interpret-core/interpret/root/`、`R/src/libebm/`、`shared/vis/dist/`、`docs/requirements.txt`）——新人把它当「哪些产物不要碰」的清单最有效。`.gitattributes:1` 做行尾归一（`* text=auto`）。

**原生构建**：`build.sh`（810 行，`:810` 收尾）是 Linux/macOS 侧的多 zone 编译矩阵。九个 shell 函数：`:5` `sanitize`（路径单引号转义防空格注入）、`:13` `get_file_body`（取文件名主体）、`:18` `check_install`（`:27-32` 探测 apt-get/dnf 自动装系统依赖、`:23-25` 非 root 自动加 sudo）、`:66` `make_paths`、`:82` `compile_file`（`:104` 起 `-asm` 分支附带汇编导出，注释 `:105-110` 解释了为何不用 `--save-temps=obj`）、`:124` `compile_directory`、`:145` `link_file`、`:164` `copy_bin_files`、`:176` `copy_asm_files`。参数循环在 `:235-276`（zone/SIMD 配置矩阵），`:299` 把 `src_path` 指向 `shared/libebm`，`:303` 判断 conda 环境选择调用方式。Windows 侧 `build.bat`（84 行）走 MSBuild：`:56` / `:63` / `:70` / `:77` 四次调用 `shared\libebm\libebm.vcxproj`，覆盖 Release/Debug × x64/Win32 四配置（vcxproj 工程文件本身被 `.understandignore` 裁掉未入图）。`scripts/Makefile:12-13` 按平台选择 `BUILD_NATIVE` 默认值（Windows_NT → `build.bat`）。

**打包**：`python/interpret-core/setup.py` 是发布的心脏——`:13` `version = "0.7.8"`；`:39` `build_libebm()` 在 `:46`（Windows）调 `build.bat`、`:49` 用 `["/bin/sh", build_script]` 以 `cwd=sym_path` 执行 `build.sh`；`:52` `build_vis_if_needed()` 在 `:63-64` 跑 `npm install && npm run build-prod`。这两个函数被 `:83` `BuildCommand`（继承 build）和 `:118` `SDistCommand`（继承 sdist）挂进 setuptools 生命周期；`:188-206` 六个 `interpret_ext_*` entry_points 组注册了官方示例插件；`:208` 起 `install_requires`。`python/interpret-core/pyproject.toml:5-10` 还带 mypy 配置（permissive 基线）。`python/interpret-core/MANIFEST.in:2-7` 把 `interpret/root/` 打包树（原生源码拷贝 + 构建产物 + `build.sh`/`build.bat` + LICENSE）收进 sdist；`python/interpret-core/pytest.ini:2-4` 定义 `slow` / `selenium` 两个 marker。

**外壳包**：`python/interpret/setup.py:8` 同版 `0.7.8`，`:16-28` `interpret_core_extra` 列出 extras（`:20` `lime`、`:23` `skoperules`、`:26` `treeinterpreter` 三项被注释并标注 no longer maintained），`:54-55` 把 `interpret-core[debug,notebook,plotly,...]==0.7.8` 钉成同版唯一依赖——`interpret` 包自己没有一行功能代码，纯壳。`python/interpret/pyproject.toml:1-3` 仅声明 build-system。版本号全仓同步靠 `python/scripts/update-version.py:3-4`（两参 `old-version new-version` 的正则替换脚本）。

**质量配置**：`ruff.toml:2`（`target-version = "py310"`，配合 `[lint] extend-select` 的 bugbear 等规则族）、`codecov.yml:1`（coverage status 配置）、`lgtm.yml:1`（排除 `py/modification-of-locals` 查询）。

**extras 全景**（`python/interpret-core/setup.py:212-234`）：`install_requires` 只有 numpy+joblib 两件（`:208-211`）——连 sklearn 都是可选：`:230` `linear`、`:231` `tree`、`:232` `skoperules`、`:234` `aplr`，外加 `:226` `lime`、`:227` `sensitivity`、`:229` `shap`（`:228` 注释解释为何附带 ipywidgets——防 SHAP notebook 拟合期刷垃圾输出）——**这份 extras 表逐项对应一个「延迟导入的第三方解释器」**（见 explain-10 的现读结论：全部在 fit 方法体内 import，装不装不影响包导入）；`:213` `debug`（psutil，供 `interpret develop` 用）、`:214` `notebook`（ipython）。它就是「interpret-core 最小依赖集」的权威定义：`pip install interpret-core` 装完只有 numpy/joblib，`import interpret` 也必须成功。

**元数据与治理细节**：`python/interpret-core/setup.py:141` `python_requires=">=3.10"`（与 `ruff.toml:2` 的 py310 对齐，README 的 Installation 同口径）；`:142-145` 把 `SDistCommand`/`BuildCommand` 挂进 cmdclass；`:147` 起 `package_data` 逐文件列出 `root/bld/lib/` 下的原生库——`:149-151` 可见 `libebm.dll`/`libebm.pdb`/`libebm_debug.dll` 三件，wheel 的「夹带产物」是白名单制。治理侧：`CONTRIBUTING.md:5` Developer certificate of origin——贡献须签 DCO，`:6` 说明 PR 由 DCO-bot 自动判定并 decorate；`:10` Code of conduct 采用 GitHub 社区准则。`CHANGELOG.md:2`「All notable changes」、`:4-5` 声明格式基于 Keep a Changelog、版本派生自 SemVar——821 行日志本身就是发版史的权威源。

## 3 外部连接

- `scripts/Makefile` 是开发者入口的依赖图：`:64` `install` → `:75` `build` → `:76` `build-wheel` → `:84` `build-javascript`（npm install + build-prod，`:87-89` 把 `interpret-inline.js` 拷进 `interpret/root/bld/lib/`）＋ `:91` `build-native`；`:51` `prepare-docker` 会先 build 镜像再在 `:55` 调 `scripts/mirror-repo-docker.sh`（`:7` 用 rsync 排除 node_modules/tmp/.git 把仓镜像进 docker volume）。
- 两份 Dockerfile用途不同：`scripts/DOCKERFILE:1` 同为 `FROM python:3.10-slim-bookworm`，但它是给 `prepare-docker` 用的构建环境镜像（`:4` 起 /usr/staging）；`scripts/deploy/Dockerfile:1-6` 则是演示/部署镜像，`:6` 直接 `pip install interpret`。
- `scripts/release_process.txt:1-10` 是发版 checklist：先收尾 feature/fix、检查 issue/PR/文档与构建告警，再跑 stash 里的精确值比对测试。
- `CHANGELOG.md` / `ACKNOWLEDGEMENTS.md` 连接 GitHub 发布页与贡献者；`MAINTAINERS.md` 与 `GOVERNANCE.md` 连接 Microsoft 开源治理规范。

## 4 数据流

发一条 wheel 的完整链路：开发者跑 `make install`（`scripts/Makefile:64`）→ 卸载旧两包（`:65-66`）→ `build-javascript`（`shared/vis/` 出 `dist/interpret-inline.js`）→ `build-native`（`build.sh` 编 `shared/libebm` 出 `.so`/`.dll`）→ `setup.py bdist_wheel`（`Makefile:77-78`，两包各一次；构建中 `python/interpret-core/setup.py:39` 把产物与源码拷进 `interpret/root/` 打包树，`MANIFEST.in:2-7` 决定 sdist 收纳范围）。CI 侧（`.github/` 未入图）按 `test` 目标（`Makefile:94`）分 `:96` test-python / `:99` test-javascript / `:102` test-native 三路。

镜像内开发流（`scripts/Makefile:26-33`）：`make docker` 先 `prepare-docker`（`:51`）把仓 rsync 进 docker volume，再在容器里对 `python/interpret-core` 与 `python/interpret` 各跑一次 `pip install -e .`（`:32-33`）——两条 editable 安装指向容器内源码，改 Python 即时生效；改 C++/JS 仍需容器内重跑 build。`:28-29` 把 8888/7001 两个端口绑定到 127.0.0.1（notebook 与 Dash 预留），`:30` `INTERPRET_DOCKER_MODE='dev'` 是镜像内脚本区分开发/演示模式的开关。这条路径的价值：宿主不装 npm/MSVC 也能全链开发。

## 5 设计决策

1. **原生库现编而非预编译**：`setup.py:49` 每次 build 都重跑 `build.sh`，不做 manylinux 预编译轮子矩阵——代价是用户装包需要 C++ 工具链，收益是免维护多平台二进制且 always-fresh；`AGENTS.md:15` 也确认 `interpret/root/` 打包树是本地构建生成、gitignored。
2. **两包拆分 + 同版钉死**：`python/interpret/setup.py:54-55` 用 extras 语法 `interpret-core[...]==0.7.8`，让重度 Dash 用户装 `interpret`、轻环境（如 streamlit/无 JS 依赖场景）只装 `interpret-core`；`update-version.py:3-4` 保证三处版本（`_version.py:5`、两个 setup.py、`package.json:3`）不漂移。
3. **构建脚本不依赖构建系统**：`build.sh` 纯 POSIX shell 手写编译矩阵（连 cmake 都不用），`build.bat` 直接 MSBuild vcxproj——把跨平台构建压到最低公共依赖。
4. **extras 里诚实标注弃用**：`python/interpret/setup.py:20`/`:23`/`:26` 三个被注释的 extras 是活文档，比 CHANGELOG 更早告诉维护者 `lime`/`skope-rules`/`treeinterpreter` 已停维护。
5. **治理与打包同层**：GOVERNANCE/MAINTAINERS/CONTRIBUTING/CHANGELOG/ACKNOWLEDGEMENTS 五份根文档与构建脚本同层——Microsoft 开源项目的标准治理件（DCO 签署、行为准则、维护者名单）与 pip 元数据（`setup.py:140` 的 url、license、classifiers）互为背书；提 PR 的检查单与发版检查单（`release_process.txt:1-10`）也都落在这层，形成「文档即流水线」的闭环。

## 6 新人提示

- 改 C++ 或 JS 后别忘 `make build` 全链重建；只改 Python 则 `pip install -e .` 已够（editable 安装跳过自定义 build 命令，见 `AGENTS.md:15`）。
- `README.md` 找代码信息只看前 160 行；`:595` 之后是文献，别当 API 文档读。
- `scripts/DOCKERFILE`（无扩展名、大写）与 `scripts/deploy/Dockerfile` 是两个文件——前者是构建环境，后者是演示镜像，别混用。
- 提 PR 前读 `AGENTS.md:7` 的「只 stage 自己的改动」条款——这个仓明确支持多 agent 并行开发。
- 发版前 `release_process.txt` 的「exact value comparison tests in stash」是隐藏关卡，新人接手发版要先找到这批 stash 测试。
- `python/interpret-core/setup.py:147-151` 的 `package_data` 是白名单制——新增原生产物忘了登记，wheel 里就少文件，症状是「源码装好用、pip 装崩」（ImportError 找不到 libebm）。
- 提交前记得 `git commit -s` 补 sign-off——`CONTRIBUTING.md:5-6` 的 DCO 要求没签会被 bot 挂标签等补签，CI 不红但合不进。
- 最低 Python 版本以 `setup.py:141` 的 `>=3.10` 为准；代码里用了更新语法时 ruff（`ruff.toml:2`）会先拦住，别只看本地解释器版本。
