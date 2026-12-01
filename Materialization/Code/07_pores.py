"""Defect_pore_morphology.zip (60 CSV files, one per set) -> one Raw Data per pore.

Output is split into files of 10 sets each so every upload to Fuseki stays small.
Only the equivalent diameter is loaded by default; add "sphericity" to COLUMNS to load it too (doubles the size)."""
import sys, glob, os, re
import pandas as pd
from kg_common import *

FOLDER = sys.argv[1] if len(sys.argv) > 1 else "../input/pores"
COLUMNS = ["EqDiameter"]                                 # or ["EqDiameter", "sphericity"]
XCT = "X-ray tomography (voxel size=10 μm)"
# column in the pore file -> (short name, label, quantity kind, unit in the file, property in the feature table)
INFO = {"EqDiameter": ("eqdiam", "Pore equivalent diameter reading", "PoreEquivalentDiameter", "mm", "Pore equivalent Diameter (μm)"),
        "sphericity": ("spher", "Pore sphericity reading", "PoreSphericity", None, "Pore sphericity")}

files = {int(re.search(r"G3S(\d+)\.csv$", f).group(1)): f for f in glob.glob(os.path.join(FOLDER, "*.csv"))}
chunk, kg = 0, None
for i, n in enumerate(sorted(files)):
    if i % 10 == 0:                                      # start a new output file every 10 sets
        if kg is not None: kg.serialize(format="turtle", destination=f"../data/pores_{chunk:02d}.ttl")
        chunk += 1; kg = init_kg()
    table = pd.read_csv(files[n], skiprows=1)            # line 1 is a title, line 2 is the header
    for col in COLUMNS:
        short, label, kind, unit, prop = INFO[col]
        desc = make_descriptor(kg, f"raw-pore-{short}", label, "Measured", kind)
        targets = feeds(n, XCT, prop)
        for idx, value in zip(table["index"], table[col]):
            if pd.isna(value): continue
            add_raw(kg, D[f"raw/{n}_pore{int(idx)}_{short}"], value, desc, "PoreFiles", unit, targets)
    print("set", n, len(table), "pores")
kg.serialize(format="turtle", destination=f"../data/pores_{chunk:02d}.ttl")
