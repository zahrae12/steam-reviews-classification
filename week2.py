import argparse
import json
import re
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CANDIDATES = {
    "text": ["review", "review_text", "text", "content"],
    "label": ["voted_up", "recommended", "label", "is_recommended"],
    "game": ["app_name", "game", "name", "title"],
    "lang": ["language", "lang"],
    "playtime": ["author.playtime_forever", "author_playtime_forever", "playtime_forever", "hours"],
    "votes": ["votes_up", "helpful", "votes_helpful"],
    "time": ["timestamp_created", "timestamp", "date", "created"],
}

ASPECTS = {
    "Gameplay": ["gameplay", "mechanic", "mechanics", "controls", "combat", "difficulty", "levels", "fun", "addictive"],
    "Graphics": ["graphics", "visuals", "textures", "art style", "animation", "resolution", "looks"],
    "Story": ["story", "plot", "characters", "writing", "ending", "narrative", "lore"],
    "Audio": ["music", "soundtrack", "voice acting", "sound effects", "audio", "sound"],
    "Performance and bugs": ["crash", "crashes", "lag", "fps", "freeze", "glitch", "stutter", "bug", "bugs", "optimization"],
    "Price and value": ["price", "refund", "worth", "overpriced", "sale", "dlc", "expensive", "money"],
    "Multiplayer": ["multiplayer", "online", "servers", "matchmaking", "co-op", "coop", "community"],
}

STOP = set(
    "the a an and or but if so of to in on at for with is it this that i you he she we they my your its are was were be been "
    "am do does did have has had not no yes as by from up out about just very really can will would could should than then "
    "there their them our what which who when where how all any some more most one get got also too even much many".split()
)

LATEX_ESC = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def esc(s):
    return "".join(LATEX_ESC.get(c, c) for c in str(s))


def fmt(n):
    return f"{int(n):,}".replace(",", r"\,")


def pick(columns, key):
    for c in CANDIDATES[key]:
        if c in columns:
            return c
    return None


def words(s):
    return re.findall(r"[a-z']+", s.lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", default="week2_out")
    ap.add_argument("--games", type=int, default=8)
    ap.add_argument("--per-game", type=int, default=5000)
    ap.add_argument("--chunksize", type=int, default=200000)
    ap.add_argument("--max-rows", type=int, default=None)
    ap.add_argument("--language", default="english")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--text-col")
    ap.add_argument("--label-col")
    ap.add_argument("--game-col")
    ap.add_argument("--lang-col")
    args = ap.parse_args()

    out = Path(args.out)
    (out / "figures").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    head = pd.read_csv(args.input, nrows=5)
    cols = list(head.columns)
    col = {k: pick(cols, k) for k in CANDIDATES}
    for k, v in [("text", args.text_col), ("label", args.label_col), ("game", args.game_col), ("lang", args.lang_col)]:
        if v:
            col[k] = v
    if not col["text"]:
        raise SystemExit(f"Text column not found. Columns: {cols}. Use --text-col.")
    print("Columns used:", {k: v for k, v in col.items() if v})

    usecols = [c for c in col.values() if c]
    raw_rows = 0
    raw_lang = Counter()
    raw_missing = Counter()
    kept = []
    per_game_kept = Counter()
    per_game_seen = Counter()

    reader = pd.read_csv(args.input, usecols=usecols, chunksize=args.chunksize, low_memory=False)
    for chunk in reader:
        if args.max_rows and raw_rows >= args.max_rows:
            break
        raw_rows += len(chunk)
        for c in usecols:
            raw_missing[c] += int(chunk[c].isna().sum())
        if col["lang"]:
            raw_lang.update(chunk[col["lang"]].fillna("unknown").astype(str).str.lower())
            chunk = chunk[chunk[col["lang"]].astype(str).str.lower() == args.language]
        if col["game"]:
            per_game_seen.update(chunk[col["game"]].astype(str))
        chunk = chunk.sample(frac=1.0, random_state=int(rng.integers(0, 1_000_000)))
        if col["game"]:
            for g, sub in chunk.groupby(col["game"], sort=False):
                room = args.per_game - per_game_kept[str(g)]
                if room > 0:
                    take = sub.head(room)
                    kept.append(take)
                    per_game_kept[str(g)] += len(take)
        else:
            kept.append(chunk)

    df = pd.concat(kept, ignore_index=True)
    if col["game"]:
        top = [g for g, _ in Counter({k: v for k, v in per_game_kept.items()}).most_common(args.games)]
        df = df[df[col["game"]].astype(str).isin(top)].reset_index(drop=True)

    text = col["text"]
    n_before = len(df)
    missing_text = int(df[text].isna().sum() + (df[text].astype(str).str.strip() == "").sum())
    df[text] = df[text].fillna("").astype(str)
    dups = int(df.duplicated(subset=[text]).sum())

    df["n_chars"] = df[text].str.len()
    df["n_words"] = df[text].apply(lambda s: len(s.split()))
    alpha_ratio = df[text].apply(lambda s: (sum(ch.isalpha() or ch.isspace() for ch in s) / len(s)) if s else 0)
    ascii_art = int(((alpha_ratio < 0.5) & (df["n_chars"] > 20)).sum())
    very_short = int((df["n_words"] < 3).sum())
    rep_re = re.compile(r"(.)\1{5,}")
    repeated = int(df[text].apply(lambda s: bool(rep_re.search(s))).sum())
    non_ascii = int(df[text].apply(lambda s: any(ord(ch) > 127 for ch in s)).sum())
    urls = int(df[text].str.contains(r"https?://", regex=True).sum())

    lang_mismatch = None
    try:
        from langdetect import DetectorFactory, detect

        DetectorFactory.seed = 0
        sample = df[df["n_words"] >= 5][text].sample(min(1000, len(df)), random_state=1)
        bad = 0
        for s in sample:
            try:
                if detect(s) != "en":
                    bad += 1
            except Exception:
                bad += 1
        lang_mismatch = (bad, len(sample))
    except ImportError:
        pass

    label_counts = None
    if col["label"]:
        lab = df[col["label"]].astype(str).str.lower().map({"true": "Recommended", "1": "Recommended", "1.0": "Recommended", "false": "Not recommended", "0": "Not recommended", "0.0": "Not recommended"}).fillna("Other")
        df["label_clean"] = lab
        label_counts = lab.value_counts()

    clean = df[(df["n_words"] >= 1)].drop_duplicates(subset=[text])
    clean.to_csv(out / "sample_reviews.csv", index=False)

    lens = df["n_words"]
    stats = {
        "raw_rows": raw_rows,
        "english_rows_scanned": int(sum(per_game_seen.values())) if col["game"] else None,
        "sample_rows": n_before,
        "games": int(df[col["game"]].nunique()) if col["game"] else None,
        "missing_text": missing_text,
        "duplicates": dups,
        "very_short": very_short,
        "ascii_art": ascii_art,
        "repeated_chars": repeated,
        "non_ascii": non_ascii,
        "urls": urls,
        "lang_mismatch": lang_mismatch,
        "after_cleaning": len(clean),
        "words_mean": float(lens.mean()),
        "words_median": float(lens.median()),
        "words_p95": float(lens.quantile(0.95)),
        "words_max": int(lens.max()),
        "chars_mean": float(df["n_chars"].mean()),
        "chars_median": float(df["n_chars"].median()),
    }
    (out / "stats.json").write_text(json.dumps(stats, indent=2, default=str))

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.hist(lens.clip(upper=lens.quantile(0.99)), bins=50, color="#3b6ea5")
    ax.set_xlabel("Review length (words, clipped at 99th percentile)")
    ax.set_ylabel("Number of reviews")
    fig.tight_layout()
    fig.savefig(out / "figures" / "length_hist.png", dpi=200)
    plt.close(fig)

    if label_counts is not None:
        fig, ax = plt.subplots(figsize=(4.5, 3.2))
        ax.bar(label_counts.index, label_counts.values, color=["#3b6ea5", "#c0504d", "#999999"][: len(label_counts)])
        for i, v in enumerate(label_counts.values):
            ax.text(i, v, f"{v / label_counts.sum():.0%}", ha="center", va="bottom")
        ax.set_ylabel("Number of reviews")
        fig.tight_layout()
        fig.savefig(out / "figures" / "label_balance.png", dpi=200)
        plt.close(fig)

    games_tex = ""
    if col["game"]:
        g = df.groupby(col["game"]).agg(n=(text, "size"), words=("n_words", "median"))
        if label_counts is not None:
            g["pos"] = df.groupby(col["game"])["label_clean"].apply(lambda s: (s == "Recommended").mean())
        g = g.sort_values("n", ascending=False)
        fig, ax = plt.subplots(figsize=(6, 3.4))
        ax.barh([str(i)[:28] for i in g.index][::-1], g["n"].values[::-1], color="#3b6ea5")
        ax.set_xlabel("Number of reviews in the sample")
        fig.tight_layout()
        fig.savefig(out / "figures" / "reviews_per_game.png", dpi=200)
        plt.close(fig)
        rows = []
        for name, r in g.iterrows():
            pos = f"{r['pos']:.0%}".replace("%", r"\%") if "pos" in g.columns else "--"
            rows.append(f"{esc(name)} & {fmt(r['n'])} & {r['words']:.0f} & {pos} \\\\")
        games_tex = "\\begin{tabular}{@{}lrrr@{}}\n\\toprule\n\\textbf{Game} & \\textbf{Reviews} & \\textbf{Median words} & \\textbf{Recommended} \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n"
    (out / "games_table.tex").write_text(games_tex)

    wc = Counter()
    for s in df[text].head(200000):
        wc.update(w for w in words(s) if w not in STOP and len(w) > 2)
    common = wc.most_common(20)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh([w for w, _ in common][::-1], [c for _, c in common][::-1], color="#3b6ea5")
    ax.set_xlabel("Frequency (stop words removed)")
    fig.tight_layout()
    fig.savefig(out / "figures" / "top_words.png", dpi=200)
    plt.close(fig)

    low = df[text].str.lower()
    rows = []
    cover = {}
    for a, kws in ASPECTS.items():
        pat = r"\b(?:" + "|".join(re.escape(k) for k in kws) + r")\b"
        n = int(low.str.contains(pat, regex=True).sum())
        cover[a] = n
        rows.append(f"{esc(a)} & {esc(', '.join(kws[:5]))}, \\dots & {fmt(n)} & {n / len(df) * 100:.1f}\\,\\% \\\\")
    any_hit = int(low.str.contains("|".join(r"\b" + re.escape(k) + r"\b" for ks in ASPECTS.values() for k in ks), regex=True).sum())
    aspects_tex = "\\begin{tabular}{@{}lp{6.2cm}rr@{}}\n\\toprule\n\\textbf{Aspect} & \\textbf{Example keywords} & \\textbf{Reviews matched} & \\textbf{Share} \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n"
    (out / "aspects_table.tex").write_text(aspects_tex)

    col_rows = []
    for k, v in col.items():
        if v:
            miss = raw_missing.get(v, 0)
            col_rows.append(f"\\texttt{{{esc(v)}}} & {esc(k)} & {miss / max(raw_rows, 1) * 100:.2f}\\,\\% \\\\")
    cols_tex = "\\begin{tabular}{@{}llr@{}}\n\\toprule\n\\textbf{Column} & \\textbf{Role} & \\textbf{Missing} \\\\\n\\midrule\n" + "\n".join(col_rows) + "\n\\bottomrule\n\\end{tabular}\n"
    (out / "columns_table.tex").write_text(cols_tex)

    lang_tex = ""
    if raw_lang:
        top = raw_lang.most_common(6)
        lang_tex = ", ".join(f"{esc(k)} ({v / sum(raw_lang.values()) * 100:.1f}\\,\\%)" for k, v in top)

    def pct(n, d):
        return f"{n / max(d, 1) * 100:.1f}\\,\\%"

    macros = {
        "StatRawRows": fmt(raw_rows),
        "StatSampleRows": fmt(n_before),
        "StatGames": str(stats["games"] or "--"),
        "StatMissing": fmt(missing_text),
        "StatDups": fmt(dups),
        "StatDupsPct": pct(dups, n_before),
        "StatShort": fmt(very_short),
        "StatShortPct": pct(very_short, n_before),
        "StatArt": fmt(ascii_art),
        "StatArtPct": pct(ascii_art, n_before),
        "StatRepeated": fmt(repeated),
        "StatRepeatedPct": pct(repeated, n_before),
        "StatNonAscii": fmt(non_ascii),
        "StatNonAsciiPct": pct(non_ascii, n_before),
        "StatUrls": fmt(urls),
        "StatAfter": fmt(len(clean)),
        "StatAfterPct": pct(len(clean), n_before),
        "StatWordsMean": f"{stats['words_mean']:.1f}",
        "StatWordsMedian": f"{stats['words_median']:.0f}",
        "StatWordsP": f"{stats['words_p95']:.0f}",
        "StatWordsMax": fmt(stats["words_max"]),
        "StatCharsMean": f"{stats['chars_mean']:.0f}",
        "StatCharsMedian": f"{stats['chars_median']:.0f}",
        "StatLangMismatch": (f"{lang_mismatch[0]} of {lang_mismatch[1]} ({pct(lang_mismatch[0], lang_mismatch[1])})" if lang_mismatch else "not checked (install langdetect)"),
        "StatAnyAspect": pct(any_hit, len(df)),
        "StatRawLangs": lang_tex or "no language column",
        "StatLangFilter": esc(args.language),
        "StatLabelCol": esc(col["label"] or "none"),
        "StatTextCol": esc(col["text"]),
    }
    if label_counts is not None:
        macros["StatPosPct"] = pct(int(label_counts.get("Recommended", 0)), len(df))
        macros["StatNegPct"] = pct(int(label_counts.get("Not recommended", 0)), len(df))
    else:
        macros["StatPosPct"] = macros["StatNegPct"] = "--"
    (out / "stats_macros.tex").write_text("\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macros.items()) + "\n")

    print(json.dumps(stats, indent=2, default=str))
    print("Done. Outputs in", out)


if __name__ == "__main__":
    main()