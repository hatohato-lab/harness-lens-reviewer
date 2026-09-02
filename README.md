# harness-lens-reviewer

*A Claude Code sub-agent that reviews designs and plans through six "harness thinking" lenses,
paired with a labeled-fixture oracle that checks the reviewer catches planted flaws without over-flagging.*

設計・計画・タスクを **「ハーネス思考の6レンズ」で点検する**エージェントと、**その評価が信頼できるかをラベル付き見本で採点する**オラクル。

専門用語を使わない説明は [説明書.md](説明書.md) にあります。

## 概要

良い設計かどうかを、6つの観点——複雑性配置・Eval-Driven・Bitter Lesson・分業不能性・劇場労働回避・用語射程——で点検します。
出力は構造化レポート（JSON）：レンズごとに「懸念フラグ＋一言」。

評価そのものが当てになるかは、**わざと特定レンズに引っかかる見本**を用意し、「正しいレンズを赤にし、良い設計は赤にしない」かで測ります。

## クイックスタート

必要なもの：Python 3 のみ。**リポジトリのルートで実行**。

```bash
python eval/oracle.py            # 正しい評価(reference)を採点 → PASS
python eval/oracle.py --selftest # オラクル自身を検証（雑な評価が FAIL になるのが正常）
```

→ ①は採点表に `PASS`、②は最後に `## オラクル判定: PASS`。どちらも終了コード 0。

## エージェントの動かし方

`.claude/agents/harness-lens-reviewer.md` の指示で `eval/corpus/` の各見本を6レンズ点検し、結果を `{対象名: {レンズ: {flag, comment}}}` の JSON にする。それを `python eval/oracle.py --verdicts <JSONパス>` で採点。

## しくみ

```mermaid
%%{init: {'theme':'neutral'}}%%
flowchart TD
  A["設計・計画（テキスト）"] --> R["6レンズ評価エージェント<br/>(depth: quick/standard/deep)"]
  R --> V["レポート(JSON)<br/>レンズごとに 懸念フラグ＋一言"]
  V --> O{"oracle: 仕込んだ見本で<br/>正しいレンズを赤に・良い設計は通す？"}
  O -->|Yes| P["PASS"]
  O -->|No| F["FAIL（見逃し/誤検出）"]
```

## 6レンズ

複雑性配置 ／ Eval-Driven ／ Bitter Lesson ／ 分業不能性 ／ 劇場労働回避 ／ 用語射程。

## ファイル構成

- `.claude/agents/harness-lens-reviewer.md` … 評価エージェント定義
- `eval/oracle.py` … 採点係（検出力・`--selftest` 内蔵）
- `eval/corpus/` … 見本（clean＋各レンズに引っかかる例）／`eval/selftest/` … 採点係検証用の評価サンプル
- `design/design.md` … 設計の考え方
- `説明書.md` … 専門用語を使わない説明
- `.github/workflows/ci.yml` … CI（selftest を自動実行）

---
自作 AI エージェント集（評価駆動開発の実証）の一つ。背景は [design/design.md](design/design.md)。
