"""_FR__Sample_geometry_table.xlsx -> caliper readings, plus a mean width and thickness worked out from them.

The schema attaches Raw Data to a sample only through a Reported Value, and this table has no final value.
So the script works out the mean width and mean thickness of each replicate specimen (a Calculation with
`hasRawInput`), and those are the Reported Values the readings are linked to."""
import sys
import pandas as pd
from kg_common import *

XLSX = sys.argv[1] if len(sys.argv) > 1 else "../input/_FR__Sample_geometry_table.xlsx"
sheets = pd.read_excel(XLSX, sheet_name=None, header=None)      # Group1, Group2, Group3
kg = init_kg()
# (first column, short name, label, quantity kind)
BLOCKS = [(2, "width", "Width", "Width"), (7, "thickness", "Thickness", "Thickness")]

for sheet_name, raw in sheets.items():
    g = int("".join(ch for ch in sheet_name if ch.isdigit()))        # replicate group 1, 2 or 3
    for r in range(2, raw.shape[0]):
        n = int(raw.iat[r, 0])
        for first, name, label, kind in BLOCKS:
            raw_desc = make_descriptor(kg, f"raw-geometry-{name}", f"Caliper {name} reading", "Measured", kind)
            readings = []
            rv, calc = D[f"rv/{n}_{name}_g{g}"], D[f"calc/{n}_{name}_g{g}"]
            for k in range(5):                           # 5 readings of each dimension
                value = raw.iat[r, first + k]
                if pd.isna(value): continue
                iri = D[f"raw/{n}_{name}_g{g}_{k+1}"]
                add_raw(kg, iri, value, raw_desc, "GeometryTable", "mm")
                kg.add((calc, S.hasRawInput, iri)); readings.append(float(value))
            if not readings: continue
            desc = make_descriptor(kg, f"geometry-{name}-mean", f"Mean {name} of a replicate specimen", "Calculated", kind)
            kg.add((rv, a, S.ReportedValue)); kg.add((rv, S.hasMeasurementDescriptor, desc))
            kg.add((rv, S.hasNumericValue, num(sum(readings) / len(readings)))); kg.add((rv, S.hasUnit, UNIT("mm")))
            kg.add((rv, S.hasSource, SOURCE("Derived"))); kg.add((rv, S.calculatedBy, calc))
            kg.add((calc, a, S.Calculation)); kg.add((calc, S.usesAlgorithm, ALGO("Average")))
            kg.add((calc, S.hasInput, raw_desc))
            kg.add((D[f"sample/{n}"], S.hasValue, rv))

kg.serialize(format="turtle", destination="../data/geometry_raw.ttl")
print(len(kg), "triples -> ../data/geometry_raw.ttl")
