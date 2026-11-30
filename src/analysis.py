"""E-commerce funnel, cohort retention and A/B test analysis.

Run:  python src/generate_data.py && python src/analysis.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "images"
RES = ROOT / "results"
IMG.mkdir(exist_ok=True)
RES.mkdir(exist_ok=True)
STEPS = ["visit", "product_view", "add_to_cart", "checkout", "purchase"]
BLUE = "#2563eb"
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})


def funnel_counts(df: pd.DataFrame) -> pd.Series:
    idx = df["furthest_step"].map({s: i for i, s in enumerate(STEPS)})
    return pd.Series({s: int((idx >= i).sum()) for i, s in enumerate(STEPS)})


# ---------------------------------------------------------------- funnel
def funnel(sessions: pd.DataFrame) -> None:
    f = funnel_counts(sessions)
    table = pd.DataFrame({"sessions": f})
    table["step_conversion_pct"] = (f / f.shift(1) * 100).round(1)
    table["overall_conversion_pct"] = (f / f.iloc[0] * 100).round(2)
    table["drop_off"] = (f.shift(1) - f).fillna(0).astype(int)
    print("=== FUNNEL ===\n", table, sep="")
    table.to_csv(RES / "funnel.csv")

    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(STEPS[::-1], f.values[::-1], color=BLUE)
    ax.bar_label(bars, labels=[f"{v:,}  ({p}%)" for v, p in
                               zip(f.values[::-1], table["overall_conversion_pct"].values[::-1])], padding=4)
    ax.set_title("Purchase funnel: biggest leak is product view → cart", loc="left", fontweight="bold")
    ax.set_xlim(0, f.iloc[0] * 1.3)
    ax.set_xlabel("Sessions")
    fig.tight_layout()
    fig.savefig(IMG / "funnel.png")
    plt.close(fig)

    def conv(g: pd.DataFrame) -> pd.Series:
        c = funnel_counts(g)
        return pd.Series({"sessions": c["visit"], "purchases": c["purchase"],
                          "conversion_pct": round(c["purchase"] / c["visit"] * 100, 2),
                          "cart_abandon_pct": round((1 - c["purchase"] / c["add_to_cart"]) * 100, 1)})

    for col in ["channel", "device"]:
        t = sessions.groupby(col).apply(conv, include_groups=False).sort_values("conversion_pct", ascending=False)
        print(f"\n--- Conversion by {col} ---\n{t}")
        t.to_csv(RES / f"conversion_by_{col}.csv")


# ---------------------------------------------------------------- A/B test
def ab_test(sessions: pd.DataFrame) -> None:
    reached = sessions[sessions["furthest_step"].isin(["checkout", "purchase"])]
    g = reached.groupby("checkout_variant")["furthest_step"].agg(
        checkouts="count", purchases=lambda s: (s == "purchase").sum())
    g["conversion_pct"] = (g["purchases"] / g["checkouts"] * 100).round(2)

    a, b = g.loc["A_control"], g.loc["B_one_page_checkout"]
    p_pool = (a.purchases + b.purchases) / (a.checkouts + b.checkouts)
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / a.checkouts + 1 / b.checkouts))
    pa, pb = a.purchases / a.checkouts, b.purchases / b.checkouts
    z = (pb - pa) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    se_diff = np.sqrt(pa * (1 - pa) / a.checkouts + pb * (1 - pb) / b.checkouts)
    ci = ((pb - pa) - 1.96 * se_diff, (pb - pa) + 1.96 * se_diff)

    print("\n=== A/B TEST: one-page checkout ===")
    print(g)
    print(f"Absolute lift: {(pb - pa) * 100:+.2f} pts   Relative lift: {(pb / pa - 1) * 100:+.1f}%")
    print(f"95% CI for lift: [{ci[0] * 100:+.2f}, {ci[1] * 100:+.2f}] pts   z = {z:.2f}   p = {p_value:.4f}")
    pd.DataFrame({"metric": ["control_conv_pct", "variant_conv_pct", "abs_lift_pts", "rel_lift_pct",
                             "ci_low_pts", "ci_high_pts", "z", "p_value"],
                  "value": [pa * 100, pb * 100, (pb - pa) * 100, (pb / pa - 1) * 100,
                            ci[0] * 100, ci[1] * 100, z, p_value]}).round(4).to_csv(RES / "ab_test.csv", index=False)

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(["A: current checkout", "B: one-page checkout"], g["conversion_pct"], color=["#94a3b8", BLUE])
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    ax.set_ylabel("Checkout → purchase (%)")
    ax.set_title(f"A/B test: +{(pb / pa - 1) * 100:.1f}% relative lift (p = {p_value:.4f})", loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(IMG / "ab_test.png")
    plt.close(fig)


# ---------------------------------------------------------------- cohorts
def cohorts(orders: pd.DataFrame) -> None:
    orders["order_date"] = pd.to_datetime(orders["order_date"])
    orders["order_month"] = orders["order_date"].dt.to_period("M")
    orders["cohort"] = orders.groupby("customer_id")["order_month"].transform("min")
    orders["month_index"] = (orders["order_month"] - orders["cohort"]).apply(lambda x: x.n)

    active = orders.groupby(["cohort", "month_index"])["customer_id"].nunique().unstack()
    retention = (active.div(active[0], axis=0) * 100).round(1)
    retention.to_csv(RES / "cohort_retention.csv")
    print("\n=== COHORT RETENTION (%) ===")
    print(retention.iloc[:, :7])

    early = retention.loc[: pd.Period("2025-06"), 1].mean()
    late = retention.loc[pd.Period("2025-07"):, 1].mean()
    print(f"Avg month-1 retention: Jan–Jun cohorts {early:.1f}%  vs  Jul–Nov cohorts {late:.1f}%")

    first = orders.sort_values("order_date").groupby("customer_id").head(1)
    repeat_share = 1 - len(first) / len(orders)
    print(f"Share of orders from repeat purchases: {repeat_share:.1%}")

    fig, ax = plt.subplots(figsize=(10, 5.5))
    data = retention.iloc[:, 1:].values
    im = ax.imshow(data, cmap="Blues", aspect="auto", vmin=0, vmax=np.nanmax(data))
    ax.set_xticks(range(data.shape[1]), [f"M{i}" for i in range(1, data.shape[1] + 1)])
    ax.set_yticks(range(len(retention)), [str(c) for c in retention.index])
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            if not np.isnan(data[i, j]):
                ax.text(j, i, f"{data[i, j]:.0f}", ha="center", va="center", fontsize=8,
                        color="white" if data[i, j] > np.nanmax(data) * 0.6 else "black")
    ax.set_title("Monthly cohort retention (%): months since first purchase", loc="left", fontweight="bold")
    ax.set_ylabel("Acquisition cohort")
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    fig.savefig(IMG / "cohort_retention.png")
    plt.close(fig)


def main() -> None:
    sessions = pd.read_csv(ROOT / "data" / "sessions.csv")
    orders = pd.read_csv(ROOT / "data" / "orders.csv")
    funnel(sessions)
    ab_test(sessions)
    cohorts(orders)


if __name__ == "__main__":
    main()
