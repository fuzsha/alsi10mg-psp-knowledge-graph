"""_FR__Archimedes_porosity_table.xlsx -> Raw Data for the dry, submerged and soaked weighings."""
import sys
import pandas as pd
from kg_common import *

XLSX = sys.argv[1] if len(sys.argv) > 1 else "../input/_FR__Archimedes_porosity_table.xlsx"
raw = pd.read_excel(XLSX, header=None)
kg = init_kg()
# column groups: (first column, short name, label)
WEIGHTS = [(1, "dry", "Dry weight"), (5, "submerged", "Submerged weight"), (9, "soaked", "Soaked weight")]

for r in range(2, raw.shape[0]):
    n = int(raw.iat[r, 0])
    for first, name, label in WEIGHTS:
        desc = make_descriptor(kg, f"raw-archimedes-{name}", f"Archimedes {label.lower()}", "Measured", "Mass")
        for k in range(3):                              # three weighings of each kind
            value = raw.iat[r, first + k]
            if pd.isna(value): continue
            add_raw(kg, D[f"raw/{n}_arch_{name}_{k+1}"], value, desc, "ArchimedesTable", "g",
                    [ft_rv(n, "Archimedes", "Porosity (%)", "Mean Value"),
                     ft_rv(n, "Archimedes", "Porosity (%)", "Standard Deviation")])

kg.serialize(format="turtle", destination="../data/archimedes_raw.ttl")
print(len(kg), "triples -> ../data/archimedes_raw.ttl")
