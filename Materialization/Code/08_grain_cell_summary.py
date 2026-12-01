"""[FR] Grain morphology.xlsx and [FR] Cell morphology.xlsx -> mean, standard deviation and median per set.

The raw CSV files (about 5.8 million readings) are not loaded; they are named as a second Source of each value."""
import sys, re
import pandas as pd
from kg_common import *

FOLDER = sys.argv[1] if len(sys.argv) > 1 else "../input"
kg = init_kg()
KINDS_BY_HEADER = {"area": ("Area", "um2"), "aspect ratio": ("AspectRatio", None), "circularity": ("Circularity", None),
                   "eccentricity": ("Eccentricity", None), "major axis length": ("MajorAxisLength", "um"),
                   "minor axis": ("MinorAxisLength", "um"), "maximum feret": ("MaxFeret", "um"),
                   "minimum feret": ("MinFeret", "um"), "perimeter": ("Perimeter", "um"), "size": ("Size", "um")}
# (file, word in labels, summary source, raw-folder source, test method)
JOBS = [("[FR] Grain morphology.xlsx", "Grain", "GrainSummary", "GrainRaw", "EBSD"),
        ("[FR] Cell morphology.xlsx", "Cell", "CellSummary", "CellRaw", "SEMCellScan")]

for fname, word, src, raw_src, method in JOBS:
    raw = pd.read_excel(f"{FOLDER}/{fname}", header=None)
    metric = {}
    for c in range(1, raw.shape[1]):                     # forward-fill the merged metric names
        if pd.notna(raw.iat[0, c]): current = str(raw.iat[0, c]).strip()
        metric[c] = (current, str(raw.iat[1, c]).strip())
    for r in range(2, raw.shape[0]):
        n = int(raw.iat[r, 0])
        for c, (name, stat) in metric.items():
            value = raw.iat[r, c]
            if pd.isna(value): continue
            key = next(k for k in KINDS_BY_HEADER if name.lower().startswith(k))
            kind, unit = KINDS_BY_HEADER[key]
            stat_word = "Standard Deviation" if stat.startswith("standard") else stat.capitalize()
            slg = slug(f"{word}-{name}-{stat_word}")
            desc = make_descriptor(kg, slg, f"{word} | {name} | {stat_word}", "Measured", kind)
            rv = D[f"rv/{n}_{slg}"]
            kg.add((rv, a, S.ReportedValue)); kg.add((rv, S.hasMeasurementDescriptor, desc))
            kg.add((rv, S.hasNumericValue, num(value)))
            if unit: kg.add((rv, S.hasUnit, UNIT(unit)))
            kg.add((rv, S.hasSource, SOURCE(src))); kg.add((rv, S.hasSource, SOURCE(raw_src)))
            kg.add((rv, S.measuredWith, METHOD(method)))
            kg.add((D[f"sample/{n}"], S.hasValue, rv)); kg.add((D[f"sample/{n}"], S.testedWith, METHOD(method)))

kg.serialize(format="turtle", destination="../data/grain_cell_summary.ttl")
print(len(kg), "triples -> ../data/grain_cell_summary.ttl")
