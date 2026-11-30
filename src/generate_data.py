"""Generate synthetic e-commerce data:
  - sessions.csv : one row per session with the furthest funnel step reached,
                   traffic channel, device and A/B checkout variant
  - orders.csv   : purchases over 12 months, used for cohort retention
"""
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(2025)
OUT = Path(__file__).resolve().parents[1] / "data"
STEPS = ["visit", "product_view", "add_to_cart", "checkout", "purchase"]


def sessions() -> pd.DataFrame:
    n = 40000
    channel = RNG.choice(["Organic Search", "Paid Social", "Email", "Direct", "Referral"], n,
                         p=[.32, .30, .12, .18, .08])
    device = RNG.choice(["Mobile", "Desktop", "Tablet"], n, p=[.68, .27, .05])
    variant = RNG.choice(["A_control", "B_one_page_checkout"], n)

    # Step-through probabilities (visit→view, view→cart, cart→checkout, checkout→purchase)
    base = np.array([0.62, 0.30, 0.55, 0.52])
    ch_adj = {"Organic Search": 1.00, "Paid Social": 0.80, "Email": 1.25, "Direct": 1.10, "Referral": 1.05}
    dev_adj = {"Mobile": 0.90, "Desktop": 1.15, "Tablet": 1.00}

    furthest = np.zeros(n, dtype=int)
    for i in range(n):
        p = base * ch_adj[channel[i]] * dev_adj[device[i]]
        if variant[i] == "B_one_page_checkout":
            p[3] *= 1.12  # redesign lifts checkout → purchase
        step = 0
        while step < 4 and RNG.random() < min(p[step], 0.95):
            step += 1
        furthest[i] = step

    dates = pd.to_datetime("2025-10-01") + pd.to_timedelta(RNG.integers(0, 61, n), unit="D")
    return pd.DataFrame({
        "session_id": [f"S{1_000_000 + i}" for i in range(n)],
        "session_date": dates.date,
        "channel": channel,
        "device": device,
        "checkout_variant": variant,
        "furthest_step": [STEPS[s] for s in furthest],
    })


def orders() -> pd.DataFrame:
    rows = []
    cid = 1
    months = pd.period_range("2025-01", "2025-12", freq="M")
    for mi, month in enumerate(months):
        new_customers = int(RNG.normal(900, 80) * (1 + 0.03 * mi))
        for _ in range(new_customers):
            first = month.to_timestamp() + pd.Timedelta(days=int(RNG.integers(0, 28)))
            rows.append((cid, first.date(), round(RNG.gamma(2.5, 1400))))
            loyal = RNG.random() < 0.35  # loyal customers keep returning
            for k in range(1, len(months) - mi):
                p = (0.42 if loyal else 0.08) * (0.93 ** k) * (1.15 if mi >= 6 else 1)  # loyalty program from Jul
                if RNG.random() < p:
                    d = (month + k).to_timestamp() + pd.Timedelta(days=int(RNG.integers(0, 28)))
                    rows.append((cid, d.date(), round(RNG.gamma(2.5, 1500))))
            cid += 1
    return pd.DataFrame(rows, columns=["customer_id", "order_date", "order_value_pkr"])


def main() -> None:
    OUT.mkdir(exist_ok=True)
    s = sessions()
    s.to_csv(OUT / "sessions.csv", index=False)
    o = orders()
    o.to_csv(OUT / "orders.csv", index=False)
    print(f"sessions: {len(s):,}   orders: {len(o):,}   customers: {o.customer_id.nunique():,}")


if __name__ == "__main__":
    main()
