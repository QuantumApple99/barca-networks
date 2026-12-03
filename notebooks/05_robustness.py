"""Stage 5: robustness checks (D46), descriptive. Run: python notebooks/05_robustness.py
Needs stages 1-4 (processed data, o2_roles.parquet). Writes report/tables/robust_*.csv and report/figures/robust_o1.png."""
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from barca import io, roles, robustness as rb, stats  # noqa: E402

TAB, FIG = ROOT / "report" / "tables", ROOT / "report" / "figures"
TAB.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)
NAMES = {"M1": "M1 Gini of PageRank", "M2": "M2 Betweenness centralization", "M3": "M3 Midfield triangle share",
         "M4": "M4 Front-line reception", "M5": "M5 Progressive share"}
PROCESSES = 6


def o1_variants():
    L = rb._load
    D, De = L("o1_diffs"), L("o1_diffs_either")
    P, XI, T, W, A = L("passes"), L("starting_xi"), L("touches"), L("windows"), L("appearances")
    out, info = [], {}

    def add(name, D_):
        R, dec = rb.run_o1(D_, name)
        out.append(R); print(f"  {name}: n_matches={len(D_)} H1={dec['H1_text']} H2={dec['H2_text']}", flush=True)

    add("main", D)
    add("a_either_window", De)
    Db, nb = rb.drop_short_windows(D, W); info["b_dropped_matches"] = nb
    print(f"  (b) matches dropped: {nb}"); add("b_drop_short_windows", Db)
    t = time.time()
    tm_c = rb.team_match_metrics(rb.drop_set_pieces(P), XI, T, W)
    Dc = rb.diffs_from_tm(tm_c); print(f"  (c) metrics recomputed in {time.time() - t:.0f}s"); add("c_no_set_pieces", Dc)
    Dd, nd = rb.restrict_messi_season(D, A); info["d_dropped_2015_16"] = nd
    print(f"  (d) 2015/16 matches dropped: {nd}"); add("d_messi_2015_16", Dd)
    for e in (2, 5):
        tm_e = rb.team_match_metrics(P, XI, T, W, min_edge=e, only_m3=True)
        De_ = D.copy(); De_["dM3"] = rb.diffs_from_tm(tm_e)["dM3"].to_numpy()
        add(f"e_M3_edge{e}", De_)
    add("f_tiers_6_14", rb.restratify_alt(D))
    return pd.concat(out, ignore_index=True), info


def o1_figure(R):
    variants = list(dict.fromkeys(R.variant))
    fig, axes = plt.subplots(1, 5, figsize=(17, 5.2), sharey=True)
    y = np.arange(len(variants))[::-1]
    for ax, m in zip(axes, rb.O1_METRICS):
        g = R[R.metric == m].set_index("variant")
        for yi, v in zip(y, variants):
            r = g.loc[v]; main = v == "main"
            c = "#d1495b" if main else "#555555"
            ax.errorbar(r["T"], yi, xerr=[[r["T"] - r.ci_low], [r.ci_high - r["T"]]], fmt="o", color=c,
                        capsize=3, lw=2.6 if main else 1.4, ms=7 if main else 5)
        ax.axvline(0, color="k", lw=1)
        ax.set_title(NAMES[m] + f"\n(predicted: {'higher' if stats.PRED_SIGN[m] > 0 else 'lower'} in LE)", fontsize=9)
        ax.set_yticks(y); ax.set_yticklabels(variants, fontsize=8)
        ax.axhspan(y[0] - 0.5, y[0] + 0.5, color="#d1495b", alpha=0.08)
    fig.supxlabel("T: Luis Enrique minus Guardiola, in Barca minus opponent (95% bootstrap CI); main run highlighted", fontsize=9)
    fig.tight_layout(); fig.savefig(FIG / "robust_o1.png", dpi=200); plt.close(fig)


def o2_variants():
    ms = roles.match_stats()
    main_roles = pd.read_parquet(io.PROCESSED / "o2_roles.parquet")
    specs = [("main (900 min, 25 feat, k by silhouette)", dict()),
             ("minutes>=600", dict(min_minutes=600.0)), ("minutes>=1200", dict(min_minutes=1200.0)),
             ("forced k=5", dict(k=5)), ("forced k=7", dict(k=7)),
             ("spatial-only (18 feat)", dict(cols=roles.SPATIAL))]
    rows = []
    for tag, kw in specs:
        t = time.time()
        row, U = rb.run_o2_variant(ms, tag, processes=PROCESSES, **kw)
        row["ARI_vs_main_labels"], row["n_overlap_with_main"] = rb.compare_to_main(U, main_roles)
        row.update(rb.anchor_columns(U))
        rows.append(row); print(f"  {tag}: k={row['k']} sil={row['silhouette']:.3f} stab={row['stability_median_ARI']:.3f} ({time.time() - t:.0f}s)", flush=True)
    return pd.DataFrame(rows)


def main():
    t0 = time.time()
    print("O1 variants"); R, info = o1_variants()
    R.to_csv(TAB / "robust_o1.csv", index=False)
    S = rb.summarize(R)
    for k, v in info.items():
        S[k] = np.where(S.variant == {"b_dropped_matches": "b_drop_short_windows", "d_dropped_2015_16": "d_messi_2015_16"}[k], v, np.nan)
    S.to_csv(TAB / "robust_o1_summary.csv", index=False)
    o1_figure(R)
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40)
    print(S.to_string(index=False)); t1 = time.time(); print(f"O1 robustness: {t1 - t0:.0f}s")
    print("O2 variants"); O = o2_variants()
    O.to_csv(TAB / "robust_o2.csv", index=False)
    print(O.round(3).T.to_string()); print(f"O2 robustness: {time.time() - t1:.0f}s; total {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
