# Russian Investment Business Plan Skill

Codex skill for structuring Russian investment business plans, TOR (ТОР) and SPV (СПВ) applications, and auditable financial models. The workflow distinguishes verified source data from assumptions and maps Word report figures to a specific Excel model version.

## Local installation

1. Extract or copy the entire `ru-investment-business-plan` directory, including the `references`, `assets`, and `scripts` folders.
2. Place it under `$CODEX_HOME/skills/`. If `CODEX_HOME` is not set, use `~/.codex/skills/`. The resulting file should be `~/.codex/skills/ru-investment-business-plan/SKILL.md` with the default home. Do not replace an existing skill without reviewing differences.
3. In a new Codex session, look for or invoke `$ru-investment-business-plan`. Existing sessions may not refresh their skill list immediately.

## Fictional fixture

From inside the skill folder, run:

```sh
python3 scripts/check_cashflow.py --self-test
python3 scripts/check_cashflow.py assets/synthetic-cashflow.json
```

The Python standard-library checker validates the supplied fictional RUB case against project NPV, operating free cash flow, and cash roll-forwards. Its positive case expects project NPV of 24.793388 thousand RUB. Its four negative cases check invalid closing cash, a broken opening balance link, financing wrongly included in project free cash flow, and incorrect NPV.

Independent pilot validation also matched seven Russian DOCX figures to a recalculated XLSX with the same fictional inputs and rejected an intentionally stale Word value. Those binary pilot files are not included here. This is not an official application, a regulatory or tax determination, an Excel IRR test, or a finance model for a live project.

The package contains only original instructions, source code, and wholly synthetic input. Third-party templates, original workbooks, macros, customer materials, and private financial inputs are not included.

## 验证地图 / Verification map

见 [docs/verification-map.md](docs/verification-map.md)（版本绑定的验证入口、正反例与未核边界）。
See [docs/verification-map.md](docs/verification-map.md) for the version-bound verification map.
