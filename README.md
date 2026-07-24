# Meta Ads Plan Validator

在广告发布前检查 Meta Campaign、Ad Set 和 Ad 投放计划，提前发现命名错误、缺失字段、预算异常、日期问题和重复素材。

它只读取本地 CSV/Excel 文件，不登录 Meta、不调用广告 API，也不会上传数据。

## 能检查什么

- 中英文表头自动识别
- Campaign、Ad Set、Ad 命名格式
- 产品、国家、事件、日期在三层名称中是否一致
- 国家代码、预算、开始日期等基础字段
- 重复广告名称和重复素材
- CSV 原生支持；Excel `.xlsx` 可选支持
- 终端、JSON、Markdown 三种报告格式
- 使用 JSON 自定义团队规则

## 快速开始

Python 3.9 或更高版本即可运行：

```bash
python -m meta_ads_validator examples/valid_plan.csv
```

开发模式安装后可以使用更短的命令：

```bash
python -m pip install -e .
meta-ads-validate examples/valid_plan.csv
```

Excel 支持：

```bash
python -m pip install -e ".[excel]"
meta-ads-validate plan.xlsx --sheet 投放计划
```

生成 Markdown 报告：

```bash
meta-ads-validate plan.csv --format markdown --output report.md
```

校验失败时程序退出码为 `1`，适合接入 GitHub Actions 或其他发布流程。

## 默认表格字段

| 标准字段 | 可识别的中文表头 | 是否必填 |
| --- | --- | --- |
| `campaign_name` | 广告系列名称、Campaign名称 | 是 |
| `adset_name` | 广告组名称、Ad Set名称 | 是 |
| `ad_name` | 广告名称、Ad名称 | 是 |
| `country` | 国家、国家/地区 | 是 |
| `daily_budget` | 日预算、日预算USD | 是 |
| `start_date` | 开始日期、排期开始 | 是 |
| `objective` | 投放目标、目标 | 是 |
| `creative_id` | 素材ID、Creative ID | 是 |

完整示例见 [`examples/valid_plan.csv`](examples/valid_plan.csv)。

## 默认命名规则

```text
Campaign: PRODUCT_US_PURCHASE_20260725_C01
Ad Set:  PRODUCT_US_PURCHASE_B50D_20260725_AS01
Ad:      PRODUCT_US_PURCHASE_20260725_CRVID001_AD01
```

默认规则并不是 Meta 官方要求，而是一套可替换的团队规范。复制
[`examples/custom_rules.json`](examples/custom_rules.json)，修改正则表达式和预算范围，然后运行：

```bash
meta-ads-validate plan.csv --rules my_rules.json
```

## 隐私与安全

- 工具完全离线运行。
- 仓库示例均为虚构数据。
- 不要提交访问令牌、Cookie、真实广告账户 ID、客户名单或未公开素材。
- 发现安全问题请参阅 [SECURITY.md](SECURITY.md)。

## 项目状态

当前为 `0.1.0` 初始版本。欢迎提交真实但已匿名化的表头兼容需求、规则建议和错误报告。

## English summary

Meta Ads Plan Validator is a privacy-first CLI that checks CSV or Excel media
plans before launch. It validates required fields, naming conventions,
cross-level consistency, budgets, dates, and duplicate creatives. Data stays on
your computer. See `--help` for all options.

## 许可证

[MIT](LICENSE)
