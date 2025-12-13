<div align=center>
<img src="static/logo.svg" alt="We-MP-RSS Logo" width="20%">
<h1>WeRSS - 微信公众号订阅助手</h1>

[![Python Version](https://img.shields.io/badge/python-3.13.1+-red.svg)]()
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

快速运行
```
docker run -d  --name we-mp-rss  -p 8001:8001 -v ./data:/app/data  ghcr.io/rachelos/we-mp-rss:latest
```
http://<您的ip>:8001/  即可开启

# 官方镜像和代理镜像
```
docker run -d  --name we-mp-rss  -p 8001:8001 -v ./data:/app/data  rachelos/we-mp-rss:latest
docker run -d  --name we-mp-rss  -p 8001:8001 -v ./data:/app/data  docker.1ms.run/rachelos/we-mp-rss:latest  docker.1ms.run/rachelos/we-mp-rss:latest
```

 <br/>
 <img src="https://github.com/user-attachments/assets/cbe924f2-d8b0-48b0-814e-7c06ccb1911c" height="60" />
    <img src="https://github.com/user-attachments/assets/6997a236-3df3-49d5-98a4-514f6d1a02c4" height="60" />
    <br />
    <br />
    <a href="https://github.com/RSSNext/Folo/stargazers"><img src="https://img.shields.io/github/stars/RSSNext/Follow?color=ffcb47&labelColor=black&style=flat-square&logo=github&label=Stars" /></a>
    <a href="https://github.com/RSSNext/Folo/graphs/contributors"><img src="https://img.shields.io/github/contributors/RSSNext/Folo?style=flat-square&logo=github&label=Contributors&labelColor=black" /></a>
    <a href="https://status.follow.is/" target="_blank"><img src="https://status.follow.is/api/badge/18/uptime?color=%2344CC10&labelColor=black&style=flat-square"/></a>
    <a href="https://github.com/RSSNext/Folo/releases"><img src="https://img.shields.io/github/downloads/RSSNext/Folo/total?color=369eff&labelColor=black&logo=github&style=flat-square&label=Downloads" /></a>
    <a href="https://x.com/intent/follow?screen_name=folo_is"><img src="https://img.shields.io/badge/Follow-blue?color=1d9bf0&logo=x&labelColor=black&style=flat-square" /></a>
    <a href="https://discord.gg/followapp" target="_blank"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fdiscord.com%2Fapi%2Finvites%2Ffollowapp%3Fwith_counts%3Dtrue&query=approximate_member_count&color=5865F2&label=Discord&labelColor=black&logo=discord&logoColor=white&style=flat-square"/></a>
    <br />
一个用于订阅和管理微信公众号内容的工具，提供RSS订阅功能。
</div>
<p align="center">
  <a href="https://github.com/DIYgod/sponsors">
    <img src="https://raw.githubusercontent.com/DIYgod/sponsors/main/sponsors.wide.svg" />
  </a>
</p>

## 功能特性

- 微信公众号内容抓取和解析
- RSS订阅生成
- 用户友好的Web管理界面
- 定时自动更新内容
- 支持多种数据库（默认SQLite，可选MySQL）
- 支持多种抓取方式
- 支持多种RSS客户端
- 支持授权过期提醒
- **🤖 AI智能分析** (新功能)
  - 基于Google Gemini AI的文章深度分析
  - 自动提取学校名称、主题分类、关键词
  - 多维度评分系统（主题重要性、洞察深度、内容稀缺性）
  - 商业价值分析和市场洞察
  - 精美的分析结果展示仪表盘
  - 支持筛选、排序和数据可视化



# ❤️ 赞助
如果觉得 We-MP-RSS 对你有帮助，欢迎给我来一杯啤酒！<br/>
<img src="docs/赞赏码.jpg" width=180/>
[Paypal](https://www.paypal.com/ncp/payment/PUA72WYLAV5KW)

## 界面截图
- 登录界面  
<img src="docs/登录.png" alt="登录" width="80%"/><br/>
- 主界面  
<img src="docs/主界面.png" alt="主界面" width="80%"/><br/>
- 扫码授权  
<img src="docs/扫码授权.png" alt="扫码授权" width="80%"/><br/>
- 添加订阅  
<img src="docs/添加订阅.png" alt="添加订阅" width="80%"/><br/>

- 客户端应用<br/>
<img src="docs/folo.webp" alt="FOLO客户端应用" width="80%"/><br/>



## 系统架构

项目采用前后端分离架构：
- 后端：Python + FastAPI
- 前端：Vue 3 + Vite
- 数据库：SQLite (默认)/MySQL

## 安装指南

### 后端服务

1. 克隆项目
```bash
git clone https://github.com/rachelos/we-mp-rss.git
cd we-mp-rss
```

2. 安装Python依赖
```bash
pip install -r requirements.txt
```

3. 配置数据库
复制并修改配置文件：
```bash
cp config.example.yaml config.yaml
copy config.example.yaml config.yaml
```

### 环境变量配置

以下是 `config.yaml` 中支持的环境变量配置：

| 环境变量 | 默认值 | 描述 |
|----------|--------|------|
| `APP_NAME` | `we-mp-rss` | 应用名称 |
| `SERVER_NAME` | `we-mp-rss` | 服务名称 |
| `WEB_NAME` | `WeRSS微信公众号订阅助手` | 前端显示名称 |
| `SEND_CODE` | `True` | 是否发送授权二维码通知 |
| `CODE_TITLE` | `WeRSS授权二维码` | 二维码通知标题 |
| `ENABLE_JOB` | `True` | 是否启用定时任务 |
| `DB` | `sqlite:///data/db.db` | 数据库连接字符串 |
| `DINGDING_WEBHOOK` | 空 | 钉钉通知Webhook地址 |
| `WECHAT_WEBHOOK` | 空 | 微信通知Webhook地址 |
| `FEISHU_WEBHOOK` | 空 | 飞书通知Webhook地址 |
| `CUSTOM_WEBHOOK` | 空 | 自定义通知Webhook地址 |
| `SECRET_KEY` | `we-mp-rss` | 密钥 |
| `USER_AGENT` | `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36/WeRss` | 用户代理 |
| `SPAN_INTERVAL` | `10` | 定时任务执行间隔（秒） |
| `WEBHOOK.CONTENT_FORMAT` | `html` | 文章内容发送格式 |
| `PORT` | `8001` | API服务端口 |
| `MAX_PAGE` | `5` | 最大采集页数 |
| `RSS_BASE_URL` | 空 | RSS域名地址 |
| `RSS_LOCAL` | `False` | 是否为本地RSS链接 |
| `RSS_TITLE` | 空 | RSS标题 |
| `RSS_DESCRIPTION` | 空 | RSS描述 |
| `RSS_COVER` | 空 | RSS封面 |
| `RSS_FULL_CONTEXT` | `True` | 是否显示全文 |
| `RSS_ADD_COVER` | `True` | 是否添加封面图片 |
| `RSS_CDATA` | `False` | 是否启用CDATA |
| `RSS_PAGE_SIZE` | `30` | RSS分页大小 |
| `TOKEN_EXPIRE_MINUTES` | `60` | 登录会话有效时长（分钟） |
| `CACHE.DIR` | `./data/cache` | 缓存目录 |
| `ARTICLE.TRUE_DELETE` | `False` | 是否真实删除文章 |
| `GATHER.CONTENT` | `True` | 是否采集内容 |
| `GATHER.MODEL` | `app` | 采集模式 |
| `GATHER.CONTENT_AUTO_CHECK` | `False` | 是否自动检查未采集文章内容 |
| `GATHER.CONTENT_AUTO_INTERVAL` | `59` | 自动检查未采集文章内容的时间间隔（分钟） |
| `GATHER.CONTENT_MODE` | `web` | 内容修正模式 |
| `GEMINI_API_KEY` | 空 | **Google Gemini API密钥（AI分析必需）** |
| `GEMINI_MODEL` | `gemini-1.5-pro` | Gemini模型名称 |
| `GEMINI_ENABLE_ANALYSIS` | `True` | 是否启用AI分析 |
| `GEMINI_ANALYSIS_INTERVAL` | `30` | AI分析任务间隔（分钟） |
| `SAFE_HIDE_CONFIG` | `db,secret,token,notice.wechat,notice.feishu,notice.dingding,gemini.api_key` | 需要隐藏的配置信息 |
| `SAFE_LIC_KEY` | `RACHELOS` | 授权加密KEY |
| `LOG_FILE` | 空 | 日志文件路径 |
| `LOG_LEVEL` | `INFO` | 日志级别 |

## 使用说明

1. 启动服务后，访问 `http://<您的IP>:8001` 进入管理界面。
2. 使用微信扫码授权后，即可添加和管理订阅。
3. 定时任务会自动更新内容，并生成RSS订阅链接。

### AI智能分析功能

#### 1. 配置Gemini API密钥

在 `config.yaml` 中配置您的Google Gemini API密钥：

```yaml
gemini:
  api_key: "your-gemini-api-key-here"  # 必填
  model: "gemini-1.5-pro"              # 可选
  enable_analysis: True                # 可选
  analysis_interval: 30                # 可选，分析间隔（分钟）
```

> 💡 **获取API密钥**：访问 [Google AI Studio](https://makersuite.google.com/app/apikey) 获取免费的Gemini API密钥

#### 2. 运行数据库迁移

首次使用AI功能需要运行数据库迁移：

```bash
python migrate_database.py
```

#### 3. 访问AI分析仪表盘

启动服务后，访问 `http://<您的IP>:8001/static/dashboard.html` 查看分析结果。

#### 4. 功能说明

- **自动分析**：系统会自动抓取文章内容并使用AI进行深度分析
- **多维评分**：
  - 主题重要性（1-10分）：衡量文章与K12教育核心业务的关联度
  - 洞察深度（1-10分）：衡量文章提供信息的可操作性和深度
  - 内容稀缺性（1-10分）：衡量文章内容的创新性和独特性
  - 综合得分（0-100分）：加权综合评估
- **智能分类**：自动识别学校名称、文章主题、目标受众、内容形式
- **关键词提取**：自动提取3-5个核心关键词
- **商业价值分析**：针对K12教育公司提供产品经理视角的价值洞察
- **数据可视化**：主题分布、得分分布等图表展示
- **高级筛选**：按主题、学校、分数等多维度筛选文章

### 默认登录账号

- **用户名**: `Administrator`
- **密码**: `admin@123`

> 💡 提示：如果忘记了账号密码，可以通过环境变量 `USERNAME` 和 `PASSWORD` 重新初始化，或者执行 `python main.py -init True` 重置账号。

## 常见问题

- **如何修改数据库连接？**
  在 `config.yaml` 中修改 `db` 配置项，或通过环境变量 `DB` 覆盖。

- **如何启用钉钉通知？**
  在 `config.yaml` 中填写 `notice.dingding` 或通过环境变量 `DINGDING_WEBHOOK` 设置。

- **如何调整定时任务间隔？**
  修改 `config.yaml` 中的 `interval` 或通过环境变量 `SPAN_INTERVAL` 设置。

- **如何配置AI分析功能？**
  1. 获取Google Gemini API密钥（免费）
  2. 在 `config.yaml` 中配置 `gemini.api_key`
  3. 运行 `python migrate_database.py` 进行数据库迁移
  4. 重启服务即可自动开始分析

- **AI分析不工作怎么办？**
  1. 检查Gemini API密钥是否正确配置
  2. 确保已运行数据库迁移脚本
  3. 检查 `gemini.enable_analysis` 是否为 `True`
  4. 查看日志文件确认是否有错误信息
  
- **如何手动触发文章分析？**
  访问API端点 `POST /api/analysis/trigger/{article_id}` 或使用仪表盘的手动触发功能。

## 后续计划

- 支持更多通知方式（如邮件、短信）。
- 优化RSS生成逻辑。
- 增加多语言支持。


 
 # #   ��'1��R�? Z e a b u r  
  
 ȓ�0)���ne��wO�z����4Q�c�W  Z e a b u r ���Pjn��'1��Ó��}�t�^e���_�N�m*[�V�xv0} 
  
 # # #   1 .   ��h�Y�@jzV���]�u 
 f�? Z e a b u r   (��RGnT�� ����Q���\��#Z��Y`m�0{��h�Y�@jzV�?  
  
 |   Y�@jzVZ�? |   G�mT^�  |   �i?j{�J�? |   �tX[�i  |  
 |   : - - -   |   : - - -   |   : - - -   |   : - - -   |  
 |   ` G E M I N I _ A P I _ K E Y `   |   * * ē? *   |   Ó? |   ��'1�k  G o o g l e   G e m i n i   A P I   K e y   |  
 |   ` G E M I N I _ M O D E L `   |   Z�? |   ` g e m i n i - 2 . 5 - f l a s h `   |   cm�de(��Rh�*[�`�~? |  
 |   ` G E M I N I _ E N A B L E _ A N A L Y S I S `   |   Z�? |   ` T r u e `   |   ē��`Z��de  A I   R��U=p  |  
 |   ` G E M I N I _ A N A L Y S I S _ I N T E R V A L `   |   Z�? |   ` 3 0 `   |   R��U=p`m��Y�d�k�X�W���q}  |  
 |   ` D B `   |   Z�? |   ` s q l i t e : / / / d b . d b `   |   ��HrA]4d�d[~���0�t�~?���  |  
  
 # # #   2 .   �m�q�iȓ� ���]��(��R0}��wO�{V�'h�tL�? ( V o l u m e )  
 �o�PIp��$1Z"�)1�|�t�0�k  S Q L i t e   ��HrA]4d�d}* * G�tT0* * ���PGm�m� �mE��[�mmT�[p:jMPW��Q}Z�@��W�Y�_�ಕ�]�g��'1����HrA]��b0}�m 2Q0��?  
  
 * * ��(1]���]�u�? *  
 1 .   �tgR�u��h�Y�@jzV  ` D B `   �m? ` s q l i t e : / / / d a t a / d b . d b `  
 2 .   f�? Z e a b u r   �m_��[^gb�z�m? V o l u m e   R�? ` / a p p / d a t a `   )���} 
  
 # # #   3 .   Z���Y[�b�b 
 �mp�!|Z��dew�D��Y���dG_\�? A I   R��U=p`m��Y��\��Op�U�`T�%1�a`m�0ha�����?  
 ` ` ` b a s h  
 p y t h o n   m a i n . p y   - j o b   T r u e  
 ` ` `  
  
 # # #   4 .   O�5g�|	Z&1pR\m.[0 
 -   $i-W0m�i?j{�cm�de  S Q L i t e �~\�hǕ� �h�o;�(�? M y S Q L   ȓ�]�Y��?  
 -   �o�PIpǕ� UtwOZ"�? M y S Q L ��\��f�'1F^�o�QI_��? ` D B `   �m^�^�O��0lu���[�k  M y S Q L   ig�p4^pCi���m�}����jn  Z e a b u r   �m_�JWT�? M y S Q L   ȓ�]�Y��?  
 