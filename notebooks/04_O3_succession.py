"""Stage 5: O3 role succession (D42-D44). Run: python notebooks/04_O3_succession.py (needs stages 1 and 4)."""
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
from barca import io, roles, succession as su  # noqa: E402

TAB, FIG = ROOT / "report" / "tables", ROOT / "report" / "figures"
TAB.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)
N_BOOT = 200
SEASONS = [f"{y}/{y + 1}" for y in range(2008, 2012)] + [f"{y}/{y + 1}" for y in range(2014, 2017)]


def main():
    t0 = time.time()
    ms = roles.match_stats()
    units = roles.unit_table(ms)
    U = roles.build_player_season_features(ms=ms, units=units)
    O = pd.read_parquet(io.PROCESSED / "o2_roles.parquet")
    assert len(U) == 101 and len(O) == 101
    U = U.merge(O[["season", "player_id", "role_name"]], on=["season", "player_id"], how="left", validate="1:1")
    assert U.role_name.notna().all()
    Oc = O.set_index(["season", "player_id"]).loc[list(zip(U.season, U.player_id))]
    assert np.allclose(Oc[roles.FEATURES].to_numpy(), U[roles.FEATURES].to_numpy())   # same features as O2

    prof = su.era_profiles(U)
    D = su.drift_table(prof)
    D["short"] = D.player.map(su.short_name)
    ids = {s: i for i, s in zip(D.index, D.short)}
    core_missing = [c for c in su.CORE if c not in ids]
    print("drift population:", sorted(D.short), "| core missing:", core_missing)
    assert not core_missing
    core_ids = [ids[c] for c in su.CORE]
    S = su.sanity_check(D.drift, core_ids, ids["Messi"], ids["Busquets"])
    print("sanity:", S)

    # ---- bootstrap
    all_ids = {su.short_name(n): i for i, n in zip(prof.index.get_level_values("player_id"), prof.player)}
    ref_missing = [r for r in su.REFERENCES if r not in all_ids or (all_ids[r], "Guardiola") not in prof.index]
    assert not ref_missing, f"no qualifying Guardiola season: {ref_missing}"
    ref_ids = {r: all_ids[r] for r in su.REFERENCES}
    B = su.bootstrap_o3(ms, units, U, core_ids, ids["Messi"], ids["Busquets"], list(ref_ids.values()), n_boot=N_BOOT)
    print(f"bootstrap done: {time.time() - t0:.1f}s")

    # ---- drift table
    dr = B["drifts"]
    D["ci_lo"] = [np.percentile(dr[i], 2.5) for i in D.index]
    D["ci_hi"] = [np.percentile(dr[i], 97.5) for i in D.index]
    D["boot_median"] = [np.median(dr[i]) for i in D.index]
    D["rank"] = D.drift.rank(ascending=False, method="min").astype(int)
    D["core"] = D.index.isin(core_ids)
    D = D.sort_values("drift", ascending=False)
    out = D.rename(columns=dict(player="player_full", short="player"))
    out[["player", "player_full", "n_pep", "n_le", "min_pep", "min_le", "drift", "ci_lo", "ci_hi", "boot_median", "rank", "core"]] \
        .to_csv(TAB / "o3_drift.csv", index_label="player_id")

    # ---- sanity
    bs = B["sanity"]
    messi_rank1 = float((dr[core_ids].idxmax(axis=1) == ids["Messi"]).mean())
    sanity_rows = [("messi_drift_largest_of_core5", S["messi_first"], "PASS" if S["messi_first"] else "FAIL"),
            ("messi_drift", S["messi"], ""), ("busquets_drift", S["busquets"], ""),
            ("population_median_drift", S["median"], ""), ("population_size", len(D), ""),
            ("busquets_below_median", S["busquets_below_median"], "PASS" if S["busquets_below_median"] else "FAIL"),
            ("SANITY_CHECK_OVERALL", S["passed"], "PASS" if S["passed"] else "FAIL"),
            ("boot_share_sanity_passes", float(bs.passed.mean()), ""),
            ("boot_share_messi_first_of_core5", messi_rank1, ""),
            ("boot_share_busquets_below_median", float(bs.busquets_below_median.mean()), ""),
            ("n_boot", N_BOOT, "")]
    pd.DataFrame(sanity_rows, columns=["item", "value", "result"]).to_csv(TAB / "o3_sanity.csv", index=False)

    # ---- successors
    rows = []
    for r, rid in ref_ids.items():
        top = su.successors(prof, rid)
        for rk, t in enumerate(top.itertuples(), 1):
            freq = float(np.mean([t.player_id in s for s in B["top3"][rid]]))
            rows.append(dict(reference=r, rank=rk, candidate=su.short_name(t.player), similarity=t.similarity,
                             candidate_LE_role=su.modal_role(U, t.player_id), top_features=t.top_features,
                             boot_top3_freq=freq, candidate_id=t.player_id))
    SU = pd.DataFrame(rows)
    SU.to_csv(TAB / "o3_successors.csv", index=False)

    # ---- role sequences
    pop_ids = list(D.index)
    rs = U[U.player_id.isin(pop_ids)].copy()
    rs["short"] = rs.player.map(su.short_name)
    wide = rs.pivot(index="short", columns="season", values="role_name").reindex(columns=SEASONS)
    order = [su.short_name(p) for p in D.player]
    wide = wide.reindex(order)
    wide.index.name = "player"
    wide.to_csv(TAB / "o3_role_sequences.csv")

    plot_drift(D, S)
    plot_successors(SU, ref_ids, prof)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 120)
    print(out[["player", "n_pep", "n_le", "min_pep", "min_le", "drift", "ci_lo", "ci_hi", "rank", "core"]].round(3).to_string(index=False))
    print(pd.DataFrame(sanity_rows, columns=["item", "value", "result"]).to_string(index=False))
    print(SU.drop(columns="candidate_id").round(3).to_string(index=False))
    print(wide.fillna("-").to_string())
    print(f"total O3 stage: {time.time() - t0:.1f}s")


def plot_drift(D, S):
    D = D.sort_values("drift")
    fig, ax = plt.subplots(figsize=(7, 4.5))
    col = ["#d1495b" if c else "#9aa5b1" for c in D.core]
    ax.barh(D.short, D.drift, color=col, xerr=[D.drift - D.ci_lo, D.ci_hi - D.drift], ecolor="k", capsize=3, error_kw=dict(lw=1))
    ax.axvline(S["median"], ls="--", color="#1f4e9c", lw=1.2)
    ax.text(S["median"], -0.75, f" median {S['median']:.2f}", color="#1f4e9c", fontsize=8, va="top")
    ax.set(xlabel="Role drift: cosine distance, Guardiola vs Luis Enrique profile (bars: 95% bootstrap CI)",
           title="Role drift by player (red: core five)")
    ax.xaxis.label.set_size(8)
    fig.tight_layout(); fig.savefig(FIG / "o3_drift.png", dpi=200); plt.close(fig)


def plot_successors(SU, ref_ids, prof):
    fig, axs = plt.subplots(2, 2, figsize=(10, 6), sharex=True)
    for ax, r in zip(axs.ravel(), ref_ids):
        s = SU[SU.reference == r].sort_values("rank", ascending=False)
        ax.barh([f"{c}\n({role})" for c, role in zip(s.candidate, s.candidate_LE_role)], s.similarity, color="#1f4e9c")
        for y, (v, f) in enumerate(zip(s.similarity, s.boot_top3_freq)):
            ax.text(v + 0.01, y, f"{v:.2f} (top-3 in {f:.0%})", va="center", fontsize=7)
        ax.set_title(f"Successors to {r} (Guardiola profile)", fontsize=9)
        ax.tick_params(axis="y", labelsize=7)
        ax.set_xlim(0, 1.3); ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    for ax in axs[1]:
        ax.set_xlabel("Cosine similarity to reference's Guardiola profile", fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "o3_successors.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    main()
