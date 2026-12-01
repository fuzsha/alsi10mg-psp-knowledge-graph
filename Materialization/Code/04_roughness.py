"""_FR__Surface_roughness_table.xlsx -> Raw Data for the individual roughness readings."""
import sys
import pandas as pd
from kg_common import *

XLSX = sys.argv[1] if len(sys.argv) > 1 else "../input/_FR__Surface_roughness_table.xlsx"
raw = pd.read_excel(XLSX, header=None)
kg = init_kg()
# (first column, short name, label, property name used in the feature table)
BLOCKS = [(1, "avg", "Average surface roughness reading", "Avg value"),
          (9, "rms", "RMS surface roughness reading", "RMS value")]

for r in range(1, raw.shape[0]):                        # row 0 is the header
    n = int(raw.iat[r, 0])                              # column 0 = sample number
    for first, name, label, prop in BLOCKS:
        desc = make_descriptor(kg, f"raw-roughness-{name}", label, "Measured", "SurfaceRoughness")
        for k in range(8):                              # 8 readings per block
            value = raw.iat[r, first + k]
            if pd.isna(value): continue
            add_raw(kg, D[f"raw/{n}_rough_{name}_{k+1}"], value, desc, "RoughnessTable",
                    feeds=feeds(n, "Surface roughness", prop))

kg.serialize(format="turtle", destination="../data/roughness_raw.ttl")
print(len(kg), "triples -> ../data/roughness_raw.ttl")
