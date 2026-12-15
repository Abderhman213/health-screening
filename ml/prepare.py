"""Read the raw BRFSS XPT files once, keep only mapped columns, save as parquet."""
import sys
import warnings
from pathlib import Path

import pandas as pd

from feature_map import RAW_COLUMNS, map_brfss

warnings.filterwarnings("ignore")
RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "../data_raw")
OUT = Path(__file__).parent / "data"

for year in (2021, 2022, 2023, 2024, 2025):
    path = next(RAW.glob(f"LLCP{year}.XPT*"))
    parts = [c[[x for x in RAW_COLUMNS if x in c.columns]]
             for c in pd.read_sas(path, format="xport", chunksize=50_000)]
    raw = pd.concat(parts, ignore_index=True)
    mapped = map_brfss(raw)
    mapped["year"] = year
    mapped.to_parquet(OUT / f"brfss{year}.parquet")
    print(year, mapped.shape, mapped.notna().mean().round(3).to_dict())
