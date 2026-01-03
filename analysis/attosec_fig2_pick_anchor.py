#!/usr/bin/env python3
from __future__ import annotations
import math
from pathlib import Path
import pandas as pd

FIG2_DIR = Path("data/raw/attosecond_hom")  # <-- set this
FILES = ["fig2a", "fig2b", "fig2c", "fig2d"]  # adjust extensions below if needed

def load_fig(path: Path) -> pd.DataFrame:
    # Try common formats. Update if your files are named differently.
    if path.with_suffix(".csv").exists():
        return pd.read_csv(path.with_suffix(".csv"), header=None)
    if path.with_suffix(".txt").exists():
        # whitespace or comma separated; pandas will usually infer with sep=None
        return pd.read_csv(path.with_suffix(".txt"), header=None, sep=None, engine="python")
    if path.with_suffix(".dat").exists():
        return pd.read_csv(path.with_suffix(".dat"), header=None, sep=None, engine="python")
    raise FileNotFoundError(f"No file found for {path} with .csv/.txt/.dat")

def main():
    rows = []
    for stem in FILES:
        df = load_fig(FIG2_DIR / stem)

        # README says "6 x rows" and "rows 1-3 repeated delay", so assume:
        # row indices 0..5 correspond to those 6 rows.
        # Columns are samples. We want τ and coincidence series.
        tau = pd.to_numeric(df.iloc[0, :], errors="coerce")  # row 1
        tau2 = pd.to_numeric(df.iloc[1, :], errors="coerce") # row 2
        tau3 = pd.to_numeric(df.iloc[2, :], errors="coerce") # row 3
        y = pd.to_numeric(df.iloc[5, :], errors="coerce")    # row 6 (coincidence)

        m = pd.concat([tau, tau2, tau3, y], axis=1)
        m.columns = ["tau1", "tau2", "tau3", "y"]
        m = m.dropna()

        # sanity: delays should match across repeated rows
        max_dev = (m["tau1"] - m["tau2"]).abs().max()
        max_dev = max(max_dev, (m["tau1"] - m["tau3"]).abs().max())

        # choose tau1 as τ
        m = m.sort_values("tau1")
        ymin = float(m["y"].min())
        tau_at_min = float(m.loc[m["y"].idxmin(), "tau1"])

        # baseline proxy: median of far wings (top 10% |tau|)
        abs_tau = (m["tau1"] - tau_at_min).abs()
        q = abs_tau.quantile(0.90)
        wings = m.loc[abs_tau >= q, "y"]
        baseline = float(wings.median()) if len(wings) else float("nan")

        rows.append((stem, ymin, tau_at_min, baseline, float(max_dev), int(len(m))))

    rows.sort(key=lambda r: (r[1], r[3], -r[5], r[0]))  # min dip, then baseline, then density, then name

    print("FIG2 anchor selection (locked: deepest dip):")
    for r in rows:
        stem, ymin, tau_min, baseline, max_dev, n = r
        print(f"  {stem}: min_y={ymin:.6g} at tau={tau_min:.6g} ps | baseline~{baseline:.6g} | n={n} | max_delay_row_dev={max_dev:.3g}")

    print("\nANCHOR =", rows[0][0])

if __name__ == "__main__":
    main()