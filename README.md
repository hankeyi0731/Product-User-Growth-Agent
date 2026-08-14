# 🔥 热点即创 · 产品用户增长 Agent

> 全链路 AI 驱动的产品用户增长自动化平台：热点抓取 → 产品匹配 → 多平台文案生成 → 内容自评 → 定时发布 → 数据分析

基于 **通义千问大模型 (qwen3.7-plus / deepseek-v4)** + **LangGraph Agent** + **Flask** + **Playwright 浏览器自动化**，内置三款产品画像，覆盖小红书/抖音/B站/公众号/微博/知乎六大主流平台。

---

## ✨ 核心功能

### 📊 全流程能力矩阵

| 模块 | 功能说明 |
|------|----------|
| **🔥 热点引擎** | 实时抓取微博/知乎/抖音/小红书/百度/头条六大平台热榜，7维AI评分（共鸣/争议/实用/娱乐/情感/信息密度/可执行） |
| **🎯 产品匹配** | 内置三款产品画像（解铃契/猫上有钱/轻于鸿毛），AI自动计算热点与产品契合度，智能推荐选题 |
| **📝 文案工厂** | 一键生成6大平台 × 3种角度（理性/情感/幽默）× 多种语调的完整文案，自动适配字数与 hashtag 规则 |
| **🤖 AI 自评与迭代** | 6维度自动打分（内容质量/平台适配/吸引力/转化力/原创性/情感共鸣），不满意自动重写优化 |
| **📅 内容日历** | 可视化排期看板，定时发布任务，支持批量操作，推荐最佳发布时段 |
| **🚀 自动发布** | Playwright 驱动自动化登录即创平台，数字人视频脚本一键生成与发布 |
| **🎨 素材中心** | 二维码生成、海报文案、视频脚本生成、ASO 关键词挖掘与监控 |
| **💬 LangGraph Agent** | 基于 LangGraph 的 Agent 智能对话，支持 Function Calling，自由增删改产品画像、API配置 |
| **📈 数据分析看板** | 内容数据、发布效果、热点评级的可视化大屏 |
| **👥 CRM 客户管理** | 客户线索管理、短信营销活动（阿里云短信）、召回模板 |
| **🎙️ 直播助手** | 多情感（兴奋/平静/俏皮/专业）× 多音色（冰糖/云汐/晨风等）直播话术生成 |
| **👨‍👩‍👧 团队协作** | 多成员空间管理、角色权限（编辑/管理员）、内容协同 |

---

## 🏗️ 项目结构

```
产品用户增长agent_副本/
├── app.py                          # 【主入口A】Flask Web 管理后台 (端口 5000)
├── streamlit_app.py                # 【主入口B】Streamlit Demo 演示版
├── requirements.txt                # Python 依赖清单
├── .env.example                    # 环境变量模板（复制为 .env 使用）
├── .gitignore                      # Git 忽略规则
│
├── config/
│   └── settings.py                 # 全局配置（模型、产品画像、平台规则、评分权重）
│
├── agent_core/                     # LangGraph Agent 核心
│   ├── __init__.py
│   ├── config_manager.py           # API 配置 & 产品画像持久化
│   ├── llm.py                      # 大模型调用封装
│   ├── graph.py                    # LangGraph 状态图定义
│   ├── state.py                    # Agent 状态类型
│   └── tools.py                    # Agent 工具（Function Calling）
│
├── crawler.py                      # 热点爬虫（6大平台热榜）
├── hotspot_scorer.py               # 热点评分引擎（7维AI打分）
├── matcher.py                      # 热点 × 产品匹配引擎
├── copywriter.py                   # 多平台多风格文案生成器
├── ai_self_eval.py                 # 文案自评与迭代优化
├── prompts/copywriting_prompts.py  # 文案生成 Prompt 库
│
├── publisher.py                    # 即创平台自动化发布（Playwright）
├── auto_publish.py                 # 批量定时自动发布
├── multi_platform_publisher.py     # 多平台发布配置管理
├── scheduler.py                    # 定时任务调度
│
├── asset_generator.py              # 素材生成（二维码/海报/视频脚本）
├── asset_manager.py                # 素材库管理
├── aso_monitor.py                  # ASO 关键词挖掘与监控
│
├── crm.py                          # CRM 客户管理 + 阿里云短信
├── live_buddy.py                   # 直播助手话术生成
├── team_collab.py                  # 团队协作空间
├── analytics_dashboard.py          # 数据分析看板
├── platform_rules.py               # 6大平台规则校验
├── jichuang_utils.py               # 即创平台工具函数
│
├── pages/                          # Streamlit 多页面
│   ├── 1_home.py                   # 热点排行榜
│   ├── 2_detail.py                 # 热点详情 & 匹配分析
│   ├── 3_copywriting.py            # 文案生成
│   └── 4_calendar.py               # 内容日历
│
└── templates/                      # Flask 模板（Jinja2）
    ├── base.html                   # 基础布局
    ├── index.html                  # 首页（热点+匹配）
    ├── copywriter.html             # 文案生成页
    ├── publisher.html              # 自动发布页
    ├── assets.html                 # 素材中心
    ├── aso.html                    # ASO 监控
    ├── crm.html                    # CRM 客户管理
    ├── live_buddy.html             # 直播助手
    ├── team.html                   # 团队协作
    ├── analytics.html              # 数据分析
    ├── dashboard.html              # 首页仪表盘
    ├── agent_chat.html             # Agent 智能对话
    ├── agent_settings.html         # Agent 配置页
    └── asset_manager.html          # 素材库
```

---

## 🚀 快速开始

### 1. 环境要求

- **Python**：3.10 或更高版本
- **操作系统**：macOS / Linux / Windows（推荐 macOS/Linux）
- **网络**：可访问公网（调用通义千问 API）
- **浏览器**：Chrome / Edge（Playwright 自动发布功能需要）

### 2. 安装步骤

```bash
# ========== Step 1: 克隆项目 ==========
git clone <your-github-repo-url>
cd 产品用户增长agent_副本

# ========== Step 2: 创建并激活虚拟环境（强烈推荐） ==========
python3 -m venv venv
# macOS / Linux:
source venv/bin/activate
# Windows (PowerShell):
# venv\Scripts\Activate.ps1

# ========== Step 3: 安装 Python 依赖 ==========
pip install -r requirements.txt

# ========== Step 4: 安装 Playwright 浏览器（自动发布功能需要） ==========
# 如不需要自动发布功能，可跳过此步
playwright install chromium

# ========== Step 5: 配置环境变量 ==========
cp .env.example .env
# 然后编辑 .env 文件，填入你的 API Key（见下方「配置说明」）
```

### 3. 配置说明

编辑 `.env` 文件，填写以下必填项：

| 变量名 | 必填 | 说明 | 示例值 |
|--------|:----:|------|--------|
| `DASHSCOPE_API_KEY` | ✅ | **通义千问 API Key**，在 [阿里云 DashScope 控制台](https://dashscope.console.aliyun.com/) 申请 | `sk-xxxxxxxxxxxxxxxx` |
| `PORT` | ❌ | Flask 服务端口，默认 5000 | `5001` |
| `SECRET_KEY` | ❌ | Flask Session 密钥，建议改为随机字符串 | `your_random_secret` |
| `BASE_URL` | ❌ | 自定义兼容模式 API 地址，留空使用官方默认 | `https://dashscope.aliyuncs.com/...` |
| `ALIBABA_ACCESS_KEY_ID` | ❌ | 阿里云 AccessKey ID（CRM 短信功能需要） | `LTAI5t...` |
| `ALIBABA_ACCESS_KEY_SECRET` | ❌ | 阿里云 AccessKey Secret（CRM 短信功能需要） | `xxxxxxxx` |
| `SMS_SIGN_NAME` | ❌ | 阿里云短信签名（CRM 短信功能需要） | `你的签名` |
| `*_APPSTORE_URL` | ❌ | 三款产品的 App Store 链接（上架后填写） | `https://apps.apple.com/...` |

> 💡 **安全提示**：`.env` 文件已加入 `.gitignore`，绝不会被提交到 Git 仓库。

---

## 🎮 启动运行

项目提供两种启动方式，**选择其一即可**：

### 方式 A：Flask 完整管理后台（推荐，功能最全）

```bash
# 确保已激活虚拟环境并配置好 .env
python app.py
```

启动成功后看到：
```
🚀 推广自动化系统已启动！
   访问地址: http://127.0.0.1:5000
```

在浏览器打开 [http://127.0.0.1:5000](http://127.0.0.1:5000) 即可进入管理后台。

**可用页面路由**：
| 路由 | 页面 |
|------|------|
| `/` | 首页仪表盘 |
| `/copywriter` | 文案生成器 |
| `/publisher` | 自动发布中心 |
| `/assets` | 素材生成器 |
| `/aso` | ASO 关键词监控 |
| `/crm` | CRM 客户管理 |
| `/live_buddy` | 直播助手 |
| `/team` | 团队协作空间 |
| `/analytics` | 数据分析看板 |
| `/asset_manager` | 素材库管理 |
| `/agent/chat` | Agent 智能对话 |
| `/agent/settings` | Agent 配置页 |

---

### 方式 B：Streamlit 轻量 Demo（适合快速演示）

```bash
# 确保已激活虚拟环境并配置好 .env
streamlit run streamlit_app.py
```

启动后自动打开浏览器，包含 4 个核心页面：
- 🔥 **热点排行榜**：实时热榜 + AI 评分 + 产品匹配度
- 📊 **热点详情**：单条热点深度分析 + 产品契合度矩阵
- 📝 **文案生成**：多平台 × 多角度文案生成器
- 📅 **内容日历**：发布排期可视化看板

---

## 📱 内置产品画像示例

项目内置三款产品画像作为演示，可在「Agent 配置页」或编辑 `config/settings.py` 自定义修改：

| 产品 Key | 名称 | 定位 |
|----------|------|------|
| `jielingqi` | **解铃契** | AI 心理契约管理工具：青少年心理 / 亲子关系 / 情绪疏导 |
| `maoshangyouqian` | **猫上有钱** | 萌宠 + 理财游戏化 App：撸宠匹配 / 宠物服务撮合 |
| `qingyuhongmao` | **轻于鸿毛** | 数字遗产与生命回顾工具：重要信息加密存储 / 打卡确认 / 自动送达 |

---

## 🤖 Agent 功能说明

基于 **LangGraph** 构建的多轮对话 Agent，支持以下能力：

- 🔑 **配置管理**：运行时修改 API Key、模型、温度等，无需重启
- 🏷️ **产品 CRUD**：自由新增、修改、删除产品画像，支持动态扩展
- 🛠️ **Function Calling**：Agent 可主动调用热点抓取、文案生成、评分等工具
- 💾 **持久化配置**：所有 Agent 配置保存在 `agent_config.json`（已脱敏，可安全提交）

---

## 🧪 常见问题 FAQ

**Q1：启动报错 `ModuleNotFoundError: No module named 'flask'`？**
> A：依赖未安装，请执行 `pip install -r requirements.txt`

**Q2：调用 API 时报错 `DASHSCOPE_API_KEY 未定义`？**
> A：未配置 `.env` 文件，请复制 `.env.example` 为 `.env` 并填入真实 API Key

**Q3：Playwright 自动发布功能报错浏览器找不到？**
> A：执行 `playwright install chromium` 安装浏览器内核

**Q4：Streamlit 和 Flask 可以同时运行吗？**
> A：可以，两者端口不同（Streamlit 默认 8501，Flask 默认 5000），互不影响

**Q5：如何替换为自己的产品？**
> A：方法1 - 启动后访问 `/agent/settings` 页面可视化编辑；方法2 - 直接编辑 `config/settings.py` 的 `PRODUCTS` 字典

**Q6：需要 GPU 吗？**
> A：不需要，所有 AI 能力通过云端 API 调用，本地仅需 CPU 即可运行

---

## 📦 核心依赖说明

| 依赖 | 版本 | 用途 |
|------|------|------|
| `flask` | >=3.0 | Web 管理后台框架 |
| `streamlit` | >=1.28 | Demo 版 UI 框架 |
| `plotly` + `pandas` | >=5.18 / >=2.0 | 数据可视化图表 |
| `dashscope` | >=1.14 | 阿里云通义千问 SDK |
| `requests` | >=2.31 | HTTP 请求 |
| `langgraph` + `langchain-*` | >=0.2 | Agent 智能体框架 |
| `python-dotenv` | >=1.0 | `.env` 环境变量加载 |
| `playwright` | >=1.40 | 浏览器自动化（即创平台发布） |
| `numpy` | >=1.24 | 数值计算（评分矩阵） |

---

## 🔒 安全与脱敏

本开源版本已完成全面脱敏：
- ✅ 所有 API Key / Token / Cookie 已移除（仅保留占位符）
- ✅ 私有服务 URL 已统一改为环境变量配置
- ✅ `.gitignore` 已配置拦截 `.env`、`cookies/`、虚拟环境等
- ✅ Git 历史已重建，无任何敏感信息残留

> ⚠️ 使用前请务必在 `.env` 中配置你自己的 API Key，切勿将真实 Key 提交到公开仓库。

---

## 📄 License

本项目仅供学习与研究使用，请遵守阿里云 DashScope 服务条款及各平台内容发布规范。
