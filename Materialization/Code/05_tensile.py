"""_FR__Mechanical_property_table.xlsx -> Raw Data: one value per replicate specimen (3 per sample)."""
import sys
import pandas as pd
from kg_common import *

XLSX = sys.argv[1] if len(sys.argv) > 1 else "../input/_FR__Mechanical_property_table.xlsx"
raw = pd.read_excel(XLSX, header=None)
kg = init_kg()
UT = "Unaxial Tensile (UT) Test"
# (first column, short name, label, quantity kind, unit, property name in the feature table)
BLOCKS = [(1, "uts", "Ultimate tensile strength of one specimen", "UltimateTensileStrength", "MPa", "Ultimate Tensile Strength (MPa)"),
          (4, "elong", "Elongation to fracture of one specimen", "Elongation", "percent", "Ductility, elongation to fracture (%)"),
          (7, "ys", "Yield strength of one specimen", "YieldStrength", "MPa", "Yield Strength  (MPa)"),
          (10, "e", "Young's modulus of one specimen", "YoungsModulus", "GPa", "Young's Modulus E (GPa)")]

for r in range(2, raw.shape[0]):
    n = int(raw.iat[r, 0])
    for first, name, label, kind, unit, prop in BLOCKS:
        desc = make_descriptor(kg, f"raw-tensile-{name}", label, "Measured", kind)
        for k in range(3):                              # replicate specimens 1, 2, 3
            value = raw.iat[r, first + k]
            if pd.isna(value): continue
            add_raw(kg, D[f"raw/{n}_tensile_{name}_{k+1}"], value, desc, "MechanicalTable", unit,
                    feeds(n, UT, prop))

kg.serialize(format="turtle", destination="../data/tensile_raw.ttl")
print(len(kg), "triples -> ../data/tensile_raw.ttl")
