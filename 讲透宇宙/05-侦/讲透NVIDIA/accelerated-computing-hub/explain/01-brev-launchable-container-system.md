# 01 · brev Launchable 容器系统：四级 dispatch 与教程即容器

## 角色定位

`brev/` 是全仓的运行时骨架：六条教程线共 25 个脚本全部共享这一套容器启动协议。它解决的问题是「一份教程定义（docker-compose.yml）要在三种环境跑通」——NVIDIA Brev 云实例（Docker）、本地开发（Docker/Podman 双引擎）、CSCS Daint 超算（rootless Podman+Slurm）。理解 brev 就理解了仓内一切教程的行为边界：为什么 Jupyter 会自动重启、为什么普通用户能跑 nsys、为什么测试在 base 服务里跑而不是 CI 里。

## 内部结构

**四级 dispatch 启动链**是核心：

1. 总入口 `brev/entrypoint.bash:123-129` 按 `<service>` 参数拼 `entrypoint-${SERVICE}.bash` 并 exec；合法值 base/jupyter/nsight/shell 列在 entrypoint.bash:7。root 分支先做用户管理：entrypoint.bash:45-67 建目标用户（UID/GID 被占时兜底复用既有用户/组），entrypoint.bash:81-85 定义 `run_as_target`（无 gosu 的 Streamer 镜像现场 apt 安装）；entrypoint.bash:89-97 链接 Jupyter server 配置与 IPython startup 脚本；entrypoint.bash:111-112 放宽 `kernel.perf_event_paranoid` 让 Nsight 工具非 root 可跑。rootless Podman 兼容层在 entrypoint.bash:21-37（主机驱动单文件 bind-mount 进容器后手工补 libcuda.so soname 链接）与 entrypoint.bash:39-41（LD_LIBRARY_PATH 注入）。
2. 服务 root 包装器：`brev/entrypoint-jupyter.bash:10` 设 TERMINATING 标志+信号 trap；entrypoint-jupyter.bash:31-37 检测 Jupyter 非请求退出且 `ACH_RESTART_COMPOSE_SERVICES=1` 时调 restart-compose-services.py 重启兄弟服务——容器内简易进程监管（操作员主动停容器则不重启，让 compose down 收尾）。
3. 用户级入口：`brev/entrypoint-jupyter-user.bash:16` 调配置生成器；entrypoint-jupyter-user.bash:22-28 为每个 `ACH_PORT_FORWARDS` 项起 socat 把兄弟服务端口转发到 localhost（jupyter-server-proxy 只代理 localhost，socat 语句在 :26）；entrypoint-jupyter-user.bash:31-37 设 preferred_dir/default_url 后 exec jupyter lab。
4. 配置生成：`brev/jupyter-generate-settings.bash:7-15` 渲染暗色主题、jupyter-generate-settings.bash:16-22 开 recordTiming。

base 服务的用户级入口 `brev/entrypoint-base-user.bash:44` 按需起 `tutorials/${ACH_TUTORIAL}/brev/test.bash`（测试入口）；nsight 入口 `brev/entrypoint-nsight.bash:25` 做 X4 socket 兼容 symlink、entrypoint-nsight.bash:38 补同名组。

**五个工具脚本**：`brev/discover-tutorials.bash:14-18` 以 docker-compose.yml 存在性枚举教程（CI 与本地共用清单）；`brev/test-docker-compose.bash`（680 行全仓最大）验 Jupyter 关停重启（test-docker-compose.bash:186）与 CuPy cache 隔离（test-docker-compose.bash:318）；`brev/dev-common.bash:17` 引擎选择函数（dev-common.bash:63 podman 分支）被 6 个 dev-* 脚本 source；`brev/generate-tagged-docker-composes.py:1-5` 生成指定 commit/分支 tag 的 Compose 变体；`brev/generate-cscs-edf.bash:5-7` 生成 CSCS Slurm EDF。

## 外部连接

上游消费者是 GitHub Actions：build/test 两条 workflow 按 discover-tutorials 清单构建镜像并起容器验证。下游连三个运行环境：Brev Launchable 平台（docs/brev_create_launchable.md 定义 create/deploy 流程）、本地 `dev-start.bash`/`dev-test.bash`、CSCS（prepare-podman-compose.py 适配 rootless Podman+EDF）。各教程的 `brev/test.bash` 是被 entrypoint-base-user.bash:44 回调的下游接口。

## 数据流

容器启动流：Compose 把共享卷+docker.sock 挂进容器（docker-compose.yml:37-43）→ entrypoint.bash 建用户→gosu 降权→服务脚本→jupyter 最终 exec。数据面三条：①测试日志写 `/accelerated-computing-hub/logs/test.log`；②TURN 凭据由 base 服务生成到共享卷 `.turn-credentials` 供 nsys/ncu/jupyter 共读；③GPU 统一经 gpu-config 锚点（docker-compose.yml:20-30）的 device reservations 声明。

## 设计决策

- **root 包装器常驻而非 fork 后退出**（entrypoint-jupyter.bash:31-37）：为了捕获「Jupyter 崩了但容器还没死」的中间态去重启兄弟服务，而不是让 restart policy 干等整容器重启。
- **gosu 而非 sudo**：镜像以 root 起步、以普通用户跑服务，gosu 不留 daemon、环境干净；Podman rootless 直接以 root 跑则跳过切换（entrypoint.bash:78）。
- **socat 端口转发**：jupyter-server-proxy 的 localhost 限制是硬约束，加一层 sidecar 转发比 patch proxy 更稳。
- **五工具全部幂等、无状态**：discover 清单是唯一事实来源，tag/EDF 生成器只读 Compose——保证 CI 与本地路径一致。

## 新人提示

改启动行为先读 `docs/brev_launchable_architecture.md`（规范出处）；调试时直接 `brev/dev-shell.bash` 进容器看 `/accelerated-computing-hub/logs/`；记住 ACH_* 环境变量族（ACH_TUTORIAL/ACH_RUN_TESTS/ACH_RESTART_COMPOSE_SERVICES/ACH_ROOTLESS_PODMAN）是全部行为开关，Compose 的 common-env 锚点是单一注入点。
