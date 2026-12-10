#!/usr/bin/env python3
"""
XPT -> CSV sans perte.

    pip install pyreadstat pandas
    python transform-to-csv.py data.xpt   # -> data.csv
"""
import sys
from pathlib import Path

import pyreadstat

src = Path(sys.argv[1])
dst = src.with_suffix(".csv")

# Dates gardées en valeur brute SAS, nombres en précision double complète.
df, meta = pyreadstat.read_xport(str(src), disable_datetime_conversion=True)
df.to_csv(dst, index=False, lineterminator="\n", chunksize=200_000)

print(f"{len(df):,} lignes × {len(df.columns)} colonnes -> {dst}")
