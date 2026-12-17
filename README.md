# 3242 · 工作台文案走查试点样章（mock 3 页）

这是 3242「工作台界面文案走查」投标方案里提到的**试点样章**：用 3 个页面的 mock 文案真跑一遍「6 类抓取 → 判据比对 → 对照表归并 → 体检脚本」，证明方法与产物格式不是口头承诺。

- **数据全是虚构的**：`mock/pages.json` 里 3 页 × 12–14 条 UI 文案，不含任何真实会员信息，也没有接客户系统。
- **正式交付**的 34 页真实走查，就是把 `mock/` 换成真实抓取结果，脚本和格式化方式不用改。

## 真跑结果（2026-12-17）

```
$ python3 scripts/scan.py
pages=3 texts=37 issues=21 groups=8   (高 3 / 中 14 / 低 4)

$ python3 scripts/check_deliverable.py
[1] 页面覆盖 3 页 (样例=3) 文案 37 条
[2] 问题 21 条 (样例>=6, 高3)
[3] 对照表 8 组 (样例>=4)
RESULT: PASS  (3/3 表通过, 0 FAIL)

$ pytest tests/test_pilot.py -q
3 passed in 0.20s
```

## 目录

| 路径 | 是什么 |
|:--|:--|
| `mock/pages.json` | 3 页 mock UI 文案（概览-工作台首页 / 会员-会员列表 / 资源-资源审核），每条带 类别、区块、定位路径 |
| `scripts/scan.py` | 6 类抓取 + 9 条判据扫描 + 8 组用词归并，纯标准库，同输入同输出 |
| `scripts/check_deliverable.py` | 交付物体检：页面覆盖、六类齐全、每条问题含建议文案+原因+判据号、对照表字段齐全；fail-closed（有问题 exit 1） |
| `tests/test_pilot.py` | 3 条 pytest 用例 |
| `out/ui_texts.csv` | 37 条抓取结果（utf-8-sig，Excel 直接打开） |
| `out/问题清单_样章.csv` | 21 条问题：严重度 / 页面 / 区块 / 定位路径 / 原文案 / 建议文案 / 原因 / 判据号 |
| `out/用词对照表_样章.csv` | 8 组：出现写法 / 统一为 / 理由 / 首次出现页面 |
| `out/report.txt`、`out/pytest.txt` | 体检与测试的原始输出 |

## 复跑

```bash
python3 scripts/scan.py
python3 scripts/check_deliverable.py --scan
pytest tests/test_pilot.py -q    # 需要 pytest
```

## 正式范围（与本样章的差距，照实说）

| 项 | 本样章（已跑） | 正式交付（中标后 4 天） |
|:--|:--|:--|
| 页面 | 3 页（mock） | 8 个一级菜单 34 页（真实页面） |
| 问题条数 | 21 条 | 60+ 条（高危 100% 人工复核） |
| 对照表 | 8 组 | 42 组（≥30 组达标） |
| 截图 | 0（mock 无页面可截） | 34 张 1440×900，按菜单编号命名 |
| 判据附录 | `判据9条_样章.md` | 判据.md + README.md |

边界：不改代码、不改设计稿、不做翻译与无障碍审查、不含小程序与官网；交付后 1 轮免费修订（同范围）。
