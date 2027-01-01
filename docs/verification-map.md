# ru-investment-business-plan-skill 验证地图（Verification map）

本文件记录本仓当前可执行的验证入口、固定正例/负例与尚未验证的边界，供改动前后定位回归范围。
它是文档，不改变既有行为、验收合同或授权；如与源码/测试不一致，以仓库当前实现与独立审查为准。

## 1. 版本绑定

| 项 | 值 |
| --- | --- |
| 仓库 | `reknottycat/ru-investment-business-plan-skill`（github） |
| 默认分支 | `main` |
| 地图绑定 commit | `9fe5c0d8de0d506841ce44708b1ceb64e1800251` |
| 采集日期（UTC） | 2027-01-01 |

## 2. 核心行为、入口与可观察结果

| 核心行为 / 模块 | 具体入口 | 可观察结果 / 已验证事实 | 错误 / 取消 / 边界 |
| --- | --- | --- | --- |
| 标准库现金流检查器自测（正例 + 4 负例） | cd ru-investment-business-plan && python3 scripts/check_cashflow.py --self-test | PASS positive: project NPV 24.793388 thousand RUB；4 个负例全部按预期拒绝（exit 0） | 期末现金/期初链接/FCF 误含融资/NPV 错误必须拒绝 |
| 虚构样例行完整校验 | python3 scripts/check_cashflow.py assets/synthetic-cashflow.json | PASS: project NPV 24.793388 thousand RUB; links hold | 样本是虚构 fixture，不是真实项目或官方申请 |
| Skill 合同与参考（融资模型/来源/申请大纲/Word↔Excel 数字对应） | ru-investment-business-plan/SKILL.md、references/*.md | 文档存在且与脚本口径一致（README 说明） | 真实 DOCX/XLSX pilot 二进制不在仓内，未复核 |

## 3. 已执行的验证（隔离副本；精确绑定上述 commit）

| 命令（隔离副本） | 退出码 | 结果 | 说明 |
| --- | ---: | --- | --- |
| `python3 scripts/check_cashflow.py --self-test` | 0 | PASS positive 24.793388 thousand RUB；PASS negative ×4（closing cash / opening link / financing misclassified / incorrect NPV） | 正例/常规检查 |
| `python3 scripts/check_cashflow.py assets/synthetic-cashflow.json` | 0 | PASS: project NPV 24.793388 thousand RUB; links hold | 正例/常规检查 |
| `python3 scripts/check_cashflow.py assets/synthetic-cashflow.json` | 1 | 将副本 period 1 closing_cash 20→70 改成 70 后：FAIL: period 1 closing cash: reported 70; expected 65（exit 1） | 负例（预期拒绝） |

环境：macOS arm64，Python 3.13.17 / Node v26.13.1 / Apple Swift 6.4.2（按各检查需要）；所有命令在隔离副本内运行，不写远端。

## 4. 固定负例与边界预期

- 期末现金与期初+经营+投资+融资滚动不符 → 拒绝（实测）
- 期初现金链接断裂 → 拒绝（实测）
- 融资现金流误计入项目 FCF → 拒绝（实测）
- NPV 错误/被篡改 → 拒绝（实测）
- 把虚构 fixture 通过当作真实项目或官方申请获批 → 禁止

## 5. 未验证 / 限制（必须保留，不得当作通过）

- 真实俄方投资项目的 Word/Excel 建模、卢布/税率/监管口径核对与外部事实核查
- 历史 DOCX/XLSX pilot（二进制未包含于仓库）
- GitHub Actions（仓库无 workflows）
- 非 Fast 档位回执未核
- CI 状态：本文件所在 PR 的 checks 以平台实时读回为准；若仓库没有相应 workflow，则不存在 CI 结果，不能声称满足「必需 CI 绿」。
- 真实外部系统/生产/模型/设备/支付或交易等环境均未因本文件而获得授权或验证。

## 6. 维护

- scripts/check_cashflow.py、assets/synthetic-cashflow.json、SKILL.md 或 references/** 变化时；main head 变化时。
- 维护触发：默认分支 head 变化，或本文件列出的入口/脚本/测试/策略发生变化时，重新运行并更新绑定 commit 与实测记录。
- 维护者：仓库所有者/维护者；请勿把本文件当作生产验收或合并授权。
