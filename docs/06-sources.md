# 信息来源与取证规范

> 配套：[docs/00-plan.md](00-plan.md)、[CHECKLIST.md](../CHECKLIST.md)
> 目标：让每条“AI 引起行业变革”的记录都有可追溯、可复核、可复现的来源链。

## 1. 来源分级与取证规则

| 级别 | 定义 | 用途 | 例子 |
|---|---|---|---|
| A 一手来源 | 当事机构/政府/法院/论文/统计机构直接发布 | 事实性结论的主要依据 | 公司公告、财报、监管文件、论文、官方统计、专利 |
| B 高质量二手 | 有编辑审核、署名、可追溯的媒体或研究机构 | 补充背景、交叉验证、解读 | Reuters、FT、财新、行业垂直媒体、研究机构报告 |
| C 线索来源 | 社区、社交平台、厂商营销、个人博客 | 只用于发现线索，不能单独支撑事实 | X/Twitter、Hacker News、厂商博客、播客 |

**基本规则**

1. 关键事实（金额、人数、时间、产品能力、监管要求）至少 **1 个 A 级来源**；没有 A 级时，至少 **2 个相互独立的 B 级来源**并注明“未能获取一手来源”。
2. C 级来源不得单独作为事实依据；引用时必须补到 A/B 级来源，否则标为“传闻/未证实”。
3. 来源要交叉验证：优先原文，不看聚合站转述；注意发布日期与更新时间。
4. 链接必须附 `published` 与 `accessed`；重要来源用 `https://web.archive.org/` 存档并在 frontmatter 记录 `archive`。
5. 来源有立场（厂商宣传、咨询公司报告、投资机构报告）时必须标注利益相关方与口径。
6. 每条记录在 frontmatter 的 `sources` 中列出：`title / publisher / type / url / published / accessed / archive`。

## 2. 一手来源（A 级，优先）

### 2.1 企业官方与资本市场披露

- 公司 Newsroom / Blog / Product 页面（如 OpenAI、Anthropic、Google DeepMind、Microsoft、Meta、NVIDIA、Amazon、Salesforce）。
- 上市公司财报、电话会记录、股东信：SEC EDGAR（https://www.sec.gov/edgar/search/）、港交所 HKEXnews（https://www.hkexnews.hk）、巨潮资讯（http://www.cninfo.com.cn）。
- 企业招聘页面、岗位描述（反映技能与岗位变化）、供应商案例页。
- 企业发布的基准测试、模型卡、系统卡（model/system card）。

### 2.2 政府、监管与司法

- 欧盟：EU AI Act 官方页面（https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai）、EDPB、各国数据保护机构。
- 美国：NIST AI（https://www.nist.gov/artificial-intelligence）、FTC、SEC、DOJ、国会听证与法案、各州立法。
- 英国：DSIT、AI Safety Institute；日本：METI / 个人情报保护委员会；新加坡：PDPC / IMDA。
- 中国：中央网信办（https://www.cac.gov.cn）、工信部（https://www.miit.gov.cn）、发改委、科技部、国务院政策文件库（https://www.gov.cn/zhengce/）、国家标准化管理委员会。
- 国际组织：OECD AI Policy Observatory（https://oecd.ai）、UNESCO、世界银行、IMF、ILO、WHO。
- 诉讼与执法：法院判决、监管处罚决定、集体诉讼起诉书（PACER、中国裁判文书网、监管机构公告）。

### 2.3 学术论文与研究机构

- 论文预印本：arXiv（https://arxiv.org，cs.AI / cs.CL / cs.CV / econ.GN / q-fin / stat.ML）。
- 同行评审期刊：Nature、Science、NEJM、JAMA、The Lancet、Nature Medicine、Management Science 等。
- 研究机构：Stanford HAI AI Index（https://aiindex.stanford.edu）、MIT CSAIL / NANDA、Oxford Martin School、Brookings、Carnegie Endowment、RAND、Epoch AI（https://epoch.ai）、METR（https://metr.org）、AI Now Institute、Ada Lovelace Institute、清华 AIR、中国信通院（http://www.caict.ac.cn）、北大/清华/中科院相关院系。
- 工作论文与会议：NBER、SSRN、NeurIPS、ICML、ICLR、CVPR、ACL、AAAI、AIES。

### 2.4 数据与统计（用于定量判断）

- 官方统计：中国国家统计局（https://www.stats.gov.cn）、美国 BLS、Eurostat、OECD、World Bank、ILO、IMF、WHO。
- 就业与招聘：Indeed Hiring Lab（https://www.hiringlab.org）、LinkedIn Economic Graph、Lightcast、WEF Future of Jobs、Challenger 裁员报告、WARN 公告。
- 技术与生态：GitHub Octoverse、Stack Overflow 开发者调查、Hugging Face、LMArena、Epoch AI 算力数据、Our World in Data。
- 融资与市场：Crunchbase、PitchBook、CB Insights、IT桔子、Dealroom。
- 安全与事件：AI Incident Database（https://incidentdatabase.ai）、OECD AI Incidents Monitor（https://oecd.ai/en/incidents）。

### 2.5 专利、标准与开源

- 专利：USPTO（https://www.uspto.gov）、EPO（https://www.epo.org）、WIPO PATENTSCOPE（https://patentscope.wipo.int）、Google Patents、国家知识产权局（http://epub.cnipa.gov.cn）。
- 标准：ISO/IEC JTC 1/SC 42、IEEE、NIST、全国标准信息公共服务平台（https://std.samr.gov.cn）。
- 开源与模型：GitHub 仓库、Hugging Face 模型卡/数据集卡、官方技术报告、许可证变更记录。

## 3. 高质量二手来源（B 级，补充与验证）

### 3.1 综合新闻与调查报道

- 国际：Reuters、Financial Times、Bloomberg、The Wall Street Journal、The New York Times、The Information、Wired、MIT Technology Review、Rest of World、Semafor、Axios。
- 中文：财新（https://www.caixin.com）、第一财经、晚点 LatePost、澎湃新闻、界面新闻、36氪、虎嗅、经济观察报。
- AI 专业媒体：机器之心、量子位、新智元、The Batch（DeepLearning.AI）、Import AI（Jack Clark）、Interconnects（Nathan Lambert）。

### 3.2 行业垂直媒体（按行业）

| 行业 | 代表来源 |
|---|---|
| 医疗健康 | STAT（https://www.statnews.com）、Fierce Healthcare、Healthcare IT News、MobiHealthNews、NEJM Catalyst |
| 金融保险 | American Banker、Finextra、Insurance Journal、The Banker、Payments Dive |
| 教育 | EdSurge、Inside Higher Ed、The Chronicle of Higher Education、教育信息化相关官方通报 |
| 制造与工业 | IndustryWeek、Manufacturing Dive、Automation World、Hannover Messe 资料 |
| 零售电商 | Retail Dive、Modern Retail、eMarketer、Digital Commerce 360 |
| 法律合规 | Law360、Artificial Lawyer、Above the Law、律所 AI 报告 |
| 交通物流 | FreightWaves、Supply Chain Dive、Aviation Week、Automotive News |
| 能源与公用事业 | Utility Dive、E&E News、IEA（https://www.iea.org） |
| 农业 | AgriTech Tomorrow、USDA / 农业农村部公开信息、FAO |
| 政务与公共部门 | GovTech、Nextgov、Apolitical、各国政府数字化部门公告 |
| 人力资源与职场 | HR Dive、SHRM、Workforce Management、LinkedIn 报告 |
| 媒体与娱乐 | Variety、Hollywood Reporter、Digiday、Press Gazette |

### 3.3 研究报告与咨询机构

- 综合性：Stanford AI Index、McKinsey Global Institute / State of AI、BCG、Bain、Deloitte、PwC、Accenture、Gartner、IDC、Forrester、WEF。
- 投资与市场：a16z、Menlo Ventures、Sequoia、CB Insights、PitchBook。
- 智库与政策：OECD、Brookings、Carnegie、RAND、Chatham House、AI Now、Ada Lovelace、清华/北大/信通院/腾讯研究院/阿里研究院。
- 使用时注明报告口径、样本、发布方利益相关性与是否可公开验证；付费报告只引用公开摘要并标注。

## 4. 线索来源（C 级，仅用于发现线索）

- 社区与社交：Hacker News、Reddit、X/Twitter 专家列表、LinkedIn、微博、知乎。
- Newsletter 与播客：Import AI、Interconnects、The Algorithmic Bridge、Latent Space、No Priors 等。
- 会议与展会：NeurIPS、ICML、ICLR、CVPR、ACL、CES、MWC、HIMSS、Money20/20、Hannover Messe、WEF 达沃斯、WAIC（世界人工智能大会）。
- 厂商营销材料、产品发布直播、销售页面：只作为线索，需落到官方文档、财报或客户案例验证。

## 5. 采集渠道与工具

- RSS/Atom 订阅：目标机构官网博客、新闻室、arXiv 分类 feed、监管机构公告页。
- Google Alerts / Bing 新闻提醒：按“机构 + 行业 + 术语”组合订阅。
- 搜索式：`site:gov.cn 人工智能 医疗`、`site:sec.gov "artificial intelligence" "10-K"` 等。
- API/数据集：arXiv API、GDELT、GitHub API、Hugging Face Hub、官方统计数据库。
- 人工策展：统一先进入 `inbox/` 或 Issue，再按分类落库；不直接自动发布。
- 存档：`web.archive.org` 存档 + 记录访问日期，防止链接失效。

## 6. 入库与引用要求

- 每条条目 `sources` 至少 1 条；关键数据建议 2 条以上。
- 每条来源记录：标题、发布方、类型（`official | report | paper | news | data | legal | community`）、URL、发布时间、访问时间、存档链接（可选）。
- 正文写“据 …… 报告/公告”，不用“据说”“网上说”。
- 发现来源冲突时，正文并列各方说法并说明差异原因。
- 不复制第三方全文；只做摘要与短引用，并注明原作者/机构。

## 7. 谨慎或不采用的来源

- 无来源、匿名爆料、无法核实的截图。
- 聚合站、内容农场、SEO 洗稿、AI 生成的二手摘要站点。
- 厂商营销稿中无法验证的性能/客户数量宣称（除非有官方文档或财报佐证）。
- 付费墙后的全文转载、未授权数据集。
- 社区情绪与个人观点不得当作统计结论（可作为“行业情绪”线索并明确标注）。

## 8. 后续落地

- 在 `data/sources.yaml` 维护“已配置来源清单”（机构、RSS、类型、行业、更新频率）。
- 在 `scripts/check_links.py` 中检查来源可达性与存档情况。
- 每月复核关键来源是否失效，季度更新本清单。

## 9. 采集自动化方案

### 9.1 自动化边界

| 环节 | 自动化程度 | 说明 |
|---|---|---|
| RSS/Atom、arXiv API、GitHub/Hugging Face 发布、arXiv/PubMed/GDELT 等 API | 全自动 | 定时拉取元数据即可 |
| 政府/监管公告页、企业 Newsroom | 半自动 | 有 RSS 直接订阅；没有则按站点写适配器解析 |
| Google Alerts / 新闻提醒 | 半自动 | 无官方 API，用邮件解析或 RSS 桥接，稳定性有限 |
| 付费媒体（FT、Bloomberg、财新等） | 仅元数据 | 受付费墙与授权限制，不抓全文 |
| 社交平台（X/Twitter 等） | 受限 | API 收费、配额有限，只能作线索 |
| 去重、关键词过滤、初步分类 | 自动 | URL 归一化 + 哈希/相似度去重 + 关键词或 LLM 预分类 |
| 事实核实、双语写作、发布 | 必须人工 | 采集只产出候选，不直接发布 |

**原则**：自动化只负责“发现、抓取、去重、排序、预分类”，不负责“核实、定稿、发布”。任何候选进入 `industries/` 前必须经人工评审。

### 9.2 架构与数据流

```text
来源配置 data/sources.yaml
        │
        ▼
scripts/collect/  ── 每类来源一个适配器（RSS / arXiv / GitHub / 政府站点 / 邮件提醒）
        │  产出：标题、URL、发布方、发布时间、抓取时间、摘要、内容哈希
        ▼
inbox/raw/（原始数据，gitignore，不入库）
        │
        ▼
scripts/triage.py ── 去重 → 关键词/相似度过滤 → LLM 预分类（行业/细分/类型/影响）
        │
        ▼
inbox/candidates/YYYY-MM-DD.json 或自动开 GitHub Issue
        │
        ▼
人工审核 → 按模板写入 industries/.../entries/ → validate → 发布
```

- 候选记录字段：`title / url / publisher / source_type / published_at / fetched_at / summary / content_hash / suggested_industry / suggested_subindustry / suggested_type / score / status`。
- `inbox/` 与生成物默认 `.gitignore`，只把人工确认后的内容写入 `industries/`。
- 每条候选保留“来源等级（A/B/C）”与原始链接；LLM 预分类结果仅作建议，不自动改 taxonomy。

### 9.3 配置示例

`data/sources.yaml`：

```yaml
sources:
  - id: openai-news
    name: OpenAI News
    type: rss
    url: https://openai.com/news/rss.xml
    source_level: A
    industries: [software-it-services]
    enabled: true
  - id: arxiv-cs-ai
    name: arXiv cs.AI
    type: arxiv
    query: cat:cs.AI
    source_level: A
    enabled: true
  - id: gov-cn-policy
    name: 中国政府网政策文件
    type: html
    adapter: gov_cn_policy
    source_level: A
    enabled: false   # 需按站点结构实现适配器后启用
```

### 9.4 调度与实现

- **调度**：GitHub Actions 定时任务（如每日北京时间 07:00，`cron: '0 23 * * *'`）；对时效要求高时可改服务器 cron 或增加午间运行。Actions 的 cron 可能延迟数分钟到数十分钟，属正常现象。
- **适配器**：`scripts/collect/` 下按类型拆分（`rss.py`、`arxiv.py`、`github.py`、`html.py`、`email_alert.py` 等），新增来源优先写配置而不是改代码。
- **增量与幂等**：记录已处理 URL 与 `content_hash`（如 `data/collect_state.json` 或本地缓存），重复抓取直接跳过；支持失败重试与断点续爬。
- **限流与礼貌抓取**：遵守 robots.txt 与站点 ToS，设置请求间隔与 User-Agent，避免高频访问；失败记录到日志，不无限重试。
- **产出方式**：每日生成候选摘要并自动创建/更新 GitHub Issue（标签 `candidate`），由人工筛选；不自动提交到 `industries/`，不自动合并 PR。
- **校验联动**：人工落库后由 `scripts/validate.py` 校验；`scripts/check_links.py` 检查来源可达性并补存档链接。

### 9.5 分阶段实施

1. **阶段一（最快见效）**：`data/sources.yaml` 配置约 20 个带 RSS/Atom 的来源（官方博客、arXiv、GitHub、监管机构），实现 `scripts/collect.py` 与 GitHub Actions 每日运行并开 Issue 汇总；`inbox/raw/` 加入 `.gitignore`。
2. **阶段二**：增加站点专用适配器（SEC EDGAR、GOV.CN 政策页、PubMed、ClinicalTrials.gov、GDELT），建立行业关键词库，接入 LLM 预分类与去重排序。
3. **阶段三**：候选按主题聚类与评分排序，来源健康检查（失效链接、停更来源），自动调用存档服务，形成“候选 → 人工 → 条目”的稳定流水线。

### 9.6 限制与边界

- 付费墙内容、反爬站点、需登录页面不绕过；只取公开元数据。
- Google Alerts 无 API，依赖邮件解析或第三方 RSS 桥，可能丢失或延迟。
- 社交平台 API 收费且规则多变，只作为线索，不依赖其做系统性采集。
- LLM 预分类有误差，必须人工确认行业/细分与来源等级。
- 采集不等于授权：第三方内容仍受原版权约束，仓库只保存元数据、短摘要与链接，不保存/转载全文。
- 定时任务失败要可见（Issue 或通知），避免“看起来在跑但没数据”。
