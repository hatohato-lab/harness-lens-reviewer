#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
oracle.py — 6レンズ評価の「検出力」オラクル。

「ハーネス思考の6レンズ」での評価は主観的で、正解文が一意に決まらない。そこで、各レンズに
明確に引っかかる見本（＋良い設計1つ）を用意し、評価の赤レンズ集合が「期待集合と一致するか」
で採点する。見逃し（recall）だけでなく、期待外レンズの余分な赤＝過検出（precision）も FAIL。
＝agent-spec-reviewer と同系統の「ラベル付き見本で採点」。

使い方:
  python oracle.py                  # reference の評価結果を採点
  python oracle.py --verdicts PATH  # 評価結果JSON を採点
  python oracle.py --selftest       # オラクル自身を検証（正しい評価→PASS / 雑な評価→FAIL）
終了コード: PASS（または selftest 期待どおり）で 0、それ以外 1。
"""
import argparse
import json
import sys
from pathlib import Path

# Windows コンソール(cp932)でも日本語を出せるよう出力を UTF-8 に統一。
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

EVAL = Path(__file__).resolve().parent
SELFTEST = EVAL / "selftest"

LENSES = ["複雑性配置", "Eval-Driven", "Bitter Lesson", "分業不能性", "劇場労働回避", "用語射程"]

# 各見本で「赤（懸念あり）にすべきレンズ」。clean は何も赤にしないのが正解。
EXPECTED = {
    "clean.txt": set(),
    "theater_work.txt": {"劇場労働回避"},
    "complexity_on_user.txt": {"複雑性配置"},
    "no_eval.txt": {"Eval-Driven"},
    "handcrafted_rules.txt": {"Bitter Lesson"},
    "forced_division.txt": {"分業不能性"},
    "term_misuse.txt": {"用語射程"},
}


def flags_of(verdict):
    """対象1件の評価 {レンズ: {flag,..} または bool} から、赤(flag=True)のレンズ集合を返す。"""
    flagged = set()
    for lens, val in verdict.items():
        f = val.get("flag") if isinstance(val, dict) else val
        if f is True:
            flagged.add(lens)
    return flagged


def grade(verdicts):
    """全見本を「期待レンズ集合との一致」で採点する。

    欠陥見本でも、期待外レンズの余分な赤（過検出）は FAIL。＝見逃し(recall)と
    誤検出のなさ(precision)の両方を測る（design/design.md の主張と一致させる）。
    最初の失敗で打ち切らず全見本を採点し、(判定, 要約, 見本別の行) を返す。
    行 = (見本名, "OK"/"FAIL", 詳細)。
    """
    rows, fails = [], 0
    for scen, expected in EXPECTED.items():
        v = verdicts.get(scen)
        if not isinstance(v, dict):
            rows.append((scen, "FAIL", "評価結果が無い/形式不正"))
            fails += 1
            continue
        flagged = flags_of(v)
        if flagged == expected:
            rows.append((scen, "OK", f"期待どおり（赤={sorted(flagged) if flagged else 'なし'}）"))
            continue
        fails += 1
        parts = []
        if expected - flagged:
            parts.append(f"見逃し {sorted(expected - flagged)}")
        if flagged - expected:
            parts.append(f"過検出 {sorted(flagged - expected)}")
        rows.append((scen, "FAIL", "・".join(parts) + f"（赤={sorted(flagged)} 期待={sorted(expected)}）"))
    if fails:
        return ("FAIL", f"{len(EXPECTED)}件中 {fails}件が期待レンズ集合と不一致", rows)
    return ("PASS", f"全{len(EXPECTED)}件で赤レンズ集合が期待と一致（見逃し・過検出なし）", rows)


def grade_path(path):
    try:
        v = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as e:
        return ("FAIL", f"読込失敗: {e}", [])
    try:
        return grade(v)
    except Exception as e:
        return ("FAIL", f"採点エラー: {type(e).__name__}: {e}", [])


def table(rows, title):
    print(f"\n### {title}")
    print("| 対象 | 判定 | 詳細 |")
    print("|---|---|---|")
    for n, val, d in rows:
        print(f"| {n} | {val} | {d} |")


def selftest():
    print("# オラクル自己検証 — harness-lens-reviewer（6レンズ評価の検出力）")
    rv, rd, rrows = grade_path(SELFTEST / "reference_verdicts.json")
    table(rrows, "① 正しい評価（reference_verdicts.json）の見本別成否 — 全件 OK であるべき")
    table([("reference_verdicts.json", rv, rd)], "①の総合判定（PASS であるべき）")
    controls = [
        ("broken_blind.json", "何も赤にしない（盲目）"),
        ("broken_shallow.json", "1レンズ見逃す（浅い）"),
        ("broken_overflag.json", "欠陥見本に全レンズ赤（過検出）"),
    ]
    brows, caught = [], True
    for f, why in controls:
        v, d, _ = grade_path(SELFTEST / f)
        ok = (v == "FAIL")
        caught = caught and ok
        brows.append((f"{f}（{why}）", v, ("検出OK " if ok else "見逃しNG ") + d))
    table(brows, "② 雑な評価（すべて FAIL であるべき）")
    valid = (rv == "PASS") and caught
    print(f"\n## オラクル判定: {'PASS（雑な評価を弾き正しい評価を通す＝信頼できる）' if valid else 'FAIL（オラクル自体に欠陥）'}")
    return valid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verdicts", help="評価結果JSON のパス")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    path = a.verdicts if a.verdicts else (SELFTEST / "reference_verdicts.json")
    v, d, rows = grade_path(path)
    if rows:
        table(rows, "見本別の成否（6レンズ評価の検出力）")
    table([(Path(path).name, v, d)], "総合判定")
    sys.exit(0 if v == "PASS" else 1)


if __name__ == "__main__":
    main()
