# accio1688-skill

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

一个专为 **Codex、Antigravity、Claude Code、Cursor** 等桌面端 AI 智能体打造的开源 Skill：通过本机 **Accio Desktop** 本地网关与官方 `accio-mcp-cli`，**零积分消耗**直接调用 **1688 商家后台第一方数据接口**。

> **核心优势：可在 Codex 等桌面端智能体中直接调用 Accio 的 1688 数据接口，且批量取数过程不消耗 Accio 积分。**

---

## 为什么值得用？

1. **跨智能体复用，不绑定单一客户端**
   只要本机运行着 Accio Desktop，**Codex、Antigravity、Claude Code、Cursor** 等任何支持终端/Python 的桌面端智能体，都可以直接调用本脚本拉取 1688 店铺的真实经营数据，无需手填 Cookie、AK/SK 或使用脆弱的浏览器爬虫。
2. **命令行直连，取数阶段 0 积分消耗**
   脚本直接读取本机 Accio Desktop 维护的运行时网关配置（`localhost:4097`）并调用官方 `accio-mcp-cli`，绕过桌面端对话计费链路。**批量拉取近 7 天、30 天甚至 180 天询盘与流量数据时完全不消耗 Accio 积分**，沉淀到本地 JSON/CSV 后再交给智能体分析即可。
3. **开箱即用的 1688 运营高频命令**
   - `traffic-trend <days>`：近 N 天商品级流量趋势（UV / PV / 点击率）
   - `traffic-overview [yyyy-MM-dd]`：全店口径流量概览（当日 vs 同比历史）
   - `top-offer <uv|payAmt|payNewByrCnt|itemMultiByrCnt>`：优秀商品榜
   - `inquiry <yyyyMMdd>`：单日询盘对话明细
   - `inquiry-range <days> --out <file.json>`：多日自动游标翻页、分段对话拼接，并自动 Base64 解码买家旺旺名
   - `call <tool> '<json>'` / `search <keyword>`：透传调用任意 `ali1688-mcp-server` 接口

---

## 下载与安装

### 方式一：直接下载压缩包（无需 Git）

- **一键下载最新源码包（ZIP）**：[点击下载 accio1688-skill-main.zip](https://github.com/wjf321zzz-byte/accio1688-skill/archive/refs/heads/main.zip)
- **稳定版本发布页（Releases）**：[前往 Releases 下载 `v1.0.0`](https://github.com/wjf321zzz-byte/accio1688-skill/releases/latest)

下载解压后，将文件夹重命名为 `accio1688` 并放到对应桌面端智能体的 Skill 目录即可：

| 智能体 / 工具 | 推荐安装路径 |
|---|---|
| **Antigravity** | `~/.gemini/config/skills/accio1688/` |
| **Codex / 通用 `.agents` 规范** | `~/.agents/skills/accio1688/` 或项目根目录 `.agents/skills/accio1688/` |

### 方式二：Git 克隆安装

```bash
git clone https://github.com/wjf321zzz-byte/accio1688-skill.git ~/.gemini/config/skills/accio1688
```

---

## 前置条件

1. 本机已安装并正在运行 **Accio Desktop**（Windows 下 `Accio.exe` 运行中，本地代理端口 `4097` 处于 `LISTENING` 状态）。
2. 已在 Accio Desktop 中完成 **1688 店铺授权**（连接器状态为已连接）。
3. 本机已安装 **Python 3.8+** 与 **Node.js**。

> 注：本工具依赖本机 Accio Desktop 维护的登录态与本地代理，不支持脱离桌面端在无登录态的远程服务器上独立运行。

---

## 快速使用

```bash
# 近 7 天流量趋势
python scripts/accio1688.py traffic-trend 7

# 昨日全店流量概览
python scripts/accio1688.py traffic-overview

# 优秀商品榜（uv / payAmt / payNewByrCnt / itemMultiByrCnt）
python scripts/accio1688.py top-offer uv

# 拉取指定日期全部询盘
python scripts/accio1688.py inquiry 20261207

# 拉取最近 30 天全部询盘并自动翻页、解码买家名、保存为 JSON
python scripts/accio1688.py inquiry-range 30 --out inquiries_30d.json

# 透传调用任意 1688 接口
python scripts/accio1688.py call get_channel_traffic '{"query_date":"2026-12-07"}'
python scripts/accio1688.py search 流量
```

---

## 数据口径与注意事项

- **UV 口径区分**：`get_traffic_trend` 返回的是**商品级访客**，`get_traffic_overview` 返回的是**全店口径访客**，做报表时请勿直接混比。
- **询盘保留上限**：`inquiry_data_batch_query` 最长可查近 **180 天** 的 1688 站内询盘对话原文，不含“是否成单/失单原因”独立字段，建议配合分析模型做二次归因。
- **自动版本适配**：脚本会自动扫描本机最新版 `accio-mcp.mjs`，也可通过环境变量 `ACCIO_MCP_CLI` 手动指定路径；多店铺时可通过 `ACCIO_MCP_STORE_REF` 指定目标店铺。

---

## 安全与隐私说明

- 本项目仅在本地运行，读取当前用户本机 Accio Desktop 维护的运行时配置并调用本地代理 `http://localhost:4097/mcp/proxy`。
- 仓库内不包含任何硬编码账号、店铺 ID、Token 或业务数据，也不会向任何第三方服务器上传凭证。

## License

MIT
