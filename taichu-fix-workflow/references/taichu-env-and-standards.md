# 紫东太初研发环境、负责人与编码标准速查

本参考文件不含任何密码、Token 或 Access Key；所有平台账号按「事项 → 找谁」申请并妥善保管个人凭据。

## 1. 账号与权限负责人

| 事项 | 负责人 | 说明 |
|---|---|---|
| 公司邮箱 | HR 赵海霞 | `@taichu.ai` |
| 飞书邮箱 | 行政 牛倩倩 | 公司邮箱配好后开通 |
| 门禁卡 | HR / 行政 | 入职线下领取 |
| Gitee 代码权限 | 赵雄伟 | 提供公司邮箱，按 `wair-ac` 组织/仓库授权 |
| ApiFox 接口文档权限 | 蔡跃亮 | 联调前申请对应项目权限 |
| 基础组件与集群账密 | 运维 **刘城** | VPN、k8s / Rancher、Jenkins、Harbor、Nacos、Grafana / Prometheus、日志平台、MinIO、Higress、Casdoor、跳板机统一找刘城开通；禁止复用他人 key |

## 2. 集群、环境与入口总表

| 环境 | 用途 | 关键入口与说明 |
|---|---|---|
| **Rancher 控制台** | 集群管理与 kubeconfig 下载 | `https://ee.wair.ac.cn/`（分清 `ai-dx` 测试与 `local` 生产） |
| **Jenkins（`maas` 视图）** | 构建与发布流水线 | `https://d.wair.ac.cn/view/maas/` |
| **`ai-dx` 训推测试平台** | 日常开发联调主入口 | `https://ai-dx.wair.ac.cn/taichu/#/`（新门户入口 `/taichu-new/#/`） |
| **`ai-dx` 开发内网端点** | 需连公司 VPN | 前端 `172.16.10.55:15497`、管理端 `172.16.10.55:9628/dashboard/models`、Higress `172.16.10.55:21919/ai/route`、Casdoor `172.16.10.55:8000/login`、Nacos `172.16.10.55:28848/nacos`、测试 Grafana `ai-dx.wair.ac.cn/grafana/dashboards`、测试 Prometheus `172.16.10.51:9090/rules` |
| **银川 A100 测试集群** | `ai-yc-test-a100` | 独立测试环境，前端 `220.200.151.154:15496`；与 `ai-dx` 相互独立 |
| **生产环境（`local` 集群）** | 对外正式环境（需 VPN，禁练手） | 门户 `cloud.zidongtaichu.com`、训推 `ai-cds.wair.ac.cn/taichu`、后管 `taichuyun-admin-web.wair.ac.cn`、线上 Grafana `platform.wair.ac.cn/grafana/dashboards`、线上日志 `platform.wair.ac.cn/logging/app/discover`、生产 Prometheus `10.100.100.102:9090/rules`、生产 Nacos `10.100.100.103:28848/nacos`、预发布 Nacos `220.200.151.154:60080/nacos/`、生产 Higress `10.100.100.103:6501/` |
| **Harbor 与对象存储** | 镜像与存储 | 电信测试 Harbor `registry-dx.wair.ac.cn`、证通生产 Harbor `twr.wair.ac.cn`、测试 AI 镜像 `twr-dx.wair.ac.cn`、MinIO 控制台 `obj.wair.ac.cn/login`、对象存储 CLI `obj-cli.wair.ac.cn` |

## 3. `taichu-studio` 9 条判断类编码标准（`docs/CODING_STANDARDS.md`）

| # | 标准 | 核心检查点 |
|---|---|---|
| 1 | 唯一真源读写同口径 | 同一判定在写入校验、SQL 列表筛选、前端渲染三处复用同一函数/枚举；前端不按角色或用户名自行推断 |
| 2 | 写一个域时保留相邻配置 | JSON/子域配置按键合并，不得覆盖无关相邻键（如覆盖 `train.runtime`） |
| 3 | 最小修改 | 只改需求/缺陷所需行，不顺手格式化或重构整个存量文件 |
| 4 | 回填脚本幂等且自证收敛 | 默认 dry-run；`--apply` 后自动复跑自检，剩余非 0 则非零退出，不猜测推断缺失数据 |
| 5 | 注释解释 WHY | 用中文写明“为什么这样、为什么不能那样、踩过什么坑”，不复述代码逻辑 |
| 6 | 错误走 `BizError` + 稳定错误码 | 业务失败返回稳定错误码；不用裸 `Exception` / `assert` 做业务分支判断 |
| 7 | 单测真表 + 组合语义进用例名 | SQLite 真表验证查询语义；列表接口覆盖“仅筛选 / 默认范围+筛选 / 放宽范围+筛选”三类组合 |
| 8 | legacy fallback 退役节奏 | 双写 → 回填 → 删读侧 fallback → 删列，每步可独立回滚 |
| 9 | 契约先于实现落地 | 覆盖路径（`/finetune/v2/*`、`/dataset/v2/*`）先改 `taichu-infra-api` 并打 tag，再实现并同批次提交 |

## 4. `taichu-studio` 核心发布与验收脚本

| 脚本路径 | 用途 |
|---|---|
| `scripts/dev/assert-feature-branch.sh` | 提交前校验分支纪律，`tmp/deploy-*` 上仅 `MERGE_HEAD` 合并中放行，普通开发提交直接失败 |
| `scripts/dev/build_image_in_cluster.sh` | 本机无 Docker daemon 时，在 dev 集群内构建并推送测试镜像 |
| `scripts/dev/acceptance/run_migration_job.sh` | 用 `<完整镜像地址>` 执行 migrate-only Job（需在构建新镜像后、滚动 web 前执行） |
| `scripts/dev/acceptance/check_db_migration.sh` | 校验 `kubeflow-dashboard` Pod 内迁移指针（`current == heads`）及指定新表是否存在 |
| `scripts/dev/backend/verify_deploy_ready.sh` | 部署后确定性检查（rollout、Pod Ready、镜像 tag、前端 bundle grep） |
| `scripts/dev/acceptance/dev_login.py` | 通过 `kubectl port-forward svc/casdoor` 获取测试管理员 token 用于冒烟 |
| `scripts/dev/acceptance/verify_deploy.sh` | dev 业务验收脚本 |

## 5. 第一周常见卡点排查

| 现象 | 常见原因 | 处理方式 |
|---|---|---|
| 内网地址全部打不开 | 公司 VPN 未连接或路由被代理抢占 | 检查 VPN 连接与测试网段排除配置，或找刘城确认账号 |
| `kubectl` 报 Forbidden | kubeconfig 过期或缺 namespace 权限 | 从 Rancher 重新下载并确认权限 |
| Harbor push 报 401 | 账号未加入对应项目 | 找刘城将个人账号加入目标 Harbor 项目 |
| `git push` 要密码或 Permission denied | SSH 公钥未配置或缺少仓写权限 | `ssh -T git@gitee.com` 验证密钥；仓权限找赵雄伟 |
| 改了 Nacos 但不生效 | 改错 namespace / dataId 或服务未热刷新 | 核对环境与 namespace，必要时按流程重启测试服务 |
