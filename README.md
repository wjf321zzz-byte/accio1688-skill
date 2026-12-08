# accio1688-skill

一个用于 AI Agent / 命令行本地调用 **1688 商家后台第一方数据接口** 的开源 Skill，基于本机 **Accio Desktop** 本地网关与官方 `accio-mcp-cli` 封装。

> 无需手填 Cookie、AK/SK 或反复登录，所有商家身份均由本机正在运行的 Accio Desktop 网关按授权状态自动注入。

## 功能特性

- 自动扫描本机 `~/.accio/accounts/*/.accio/runtime/gateway-cli.json` 与 `connectors/data/ali1688/state.json`，设置 `ACCIO_GATEWAY_TOKEN` 与 `ACCIO_MCP_STORE_REF`。
- 自动发现本机最新版本的 `accio-mcp.mjs`（支持通过 `ACCIO_MCP_CLI` 环境变量覆盖）。
- 内置常用快捷命令：
  - `traffic-trend <days>`：近 N 天流量趋势
  - `traffic-overview [yyyy-MM-dd]`：全店流量概览
  - `top-offer <uv|payAmt|payNewByrCnt|itemMultiByrCnt>`：优秀商品榜
  - `inquiry <yyyyMMdd>`：单日询盘明细
  - `inquiry-range <days> --out <file.json>`：多日自动翻页拉取、分段对话拼接并自动 Base64 解码买家昵称
  - `call <tool> '<json>'` / `search <keyword>`：透传调用任意 `ali1688-mcp-server` 工具

## 安装为 Agent Skill

将本仓库克隆或复制到对应 Agent 的全局技能目录即可生效：

- **Antigravity**：`~/.gemini/config/skills/accio1688/`
- **通用 `.agents` 规范**：`<workspace>/.agents/skills/accio1688/` 或 `~/.agents/skills/accio1688/`

## 前置条件

1. 本机已安装并运行 **Accio Desktop**（`localhost:4097` 监听中）。
2. 已在 Accio Desktop 中授权绑定 1688 店铺。
3. 本机已安装 Python 3.8+ 与 Node.js。

## 安全与隐私说明

- 本工具仅在本地运行，读取当前用户本机 Accio Desktop 维护的运行时配置并调用本地代理 `http://localhost:4097/mcp/proxy`。
- 不包含任何硬编码账号、店铺 ID、Token 或业务数据，也不会向任何第三方服务器上传凭证。

## License

MIT
