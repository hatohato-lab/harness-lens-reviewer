# CLAUDE.md — harness-lens-reviewer

このリポジトリは「設計・計画を“ハーネス思考の6レンズ”で点検する」エージェントと、その採点係（検出力をラベル付き見本で測る）です。

## 確認のしかた

- `python eval/oracle.py --selftest` … 採点係が正しいか（正しい評価=PASS／雑な評価=FAIL）
- `python eval/oracle.py --verdicts <評価結果JSONのパス>` … 評価結果を採点
- `python eval/oracle.py` … お手本の評価結果(reference)を採点

## いじるときの約束（評価駆動 / EDD）

- 先に eval（仕込んだ見本で正しいレンズを赤にできる）を満たすことを確認してから「完成」とする。
- `eval/corpus/` の見本と `eval/selftest/*.json` は採点係の検証用。むやみに変えない。
- Python 標準ライブラリのみ。秘密情報・個人情報・客先コードを入れない。

## ファイルの役割

- `.claude/agents/harness-lens-reviewer.md` … 査読エージェント定義（6レンズ・depth 対応）
- `eval/oracle.py` … 採点係（検出力）／`eval/corpus/` … 見本／`eval/selftest/` … 採点係検証用
- `design/design.md` … 設計／`README.md` … 説明
