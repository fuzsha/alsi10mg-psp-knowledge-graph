"""_FR__Vickers_microhardness_table.xlsx -> one Raw Data per hardness indent."""
import sys
import pandas as pd
from kg_common import *

XLSX = sys.argv[1] if len(sys.argv) > 1 else "../input/_FR__Vickers_microhardness_table.xlsx"
raw = pd.read_excel(XLSX, header=None)
kg = init_kg()
desc = make_descriptor(kg, "raw-vickers-indent", "Vickers hardness indent", "Measured", "Hardness")

# The sheet is 4 blocks of 12 rows: [set numbers], [Indent], then indents 1..10. Each block has 15 sets.
for top in range(0, raw.shape[0], 12):
    for c in range(1, raw.shape[1]):
        n = int(raw.iat[top, c])                       # set (= sample) number, in the header row
        for k in range(10):                            # the 10 indents of this sample
            value = raw.iat[top + 2 + k, c]
            if pd.isna(value): continue
            add_raw(kg, D[f"raw/{n}_vickers_{k+1}"], value, desc, "VickersTable", "HV",
                    feeds(n, "Vicker Hardness Test", ""))

kg.serialize(format="turtle", destination="../data/vickers_raw.ttl")
print(len(kg), "triples -> ../data/vickers_raw.ttl")
