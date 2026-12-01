"""AlSi10Mg_PSP_feature_table.xlsx -> samples, process parameters, calculated and measured values."""
import math, sys
import pandas as pd
from kg_common import *

XLSX = sys.argv[1] if len(sys.argv) > 1 else "../input/AlSi10Mg_PSP_feature_table.xlsx"
raw = pd.read_excel(XLSX, header=None)
kg = init_kg()

# ---- what each column is (class, origin, quantity kind, unit) -----------------------
PARAMS = {2: ("power", "Laser power", "Power", "W"), 3: ("speed", "Scan speed", "ScanSpeed", "mm-per-s"),
          4: ("layer", "Layer thickness", "LayerThickness", "mm"), 5: ("hatch", "Hatch spacing", "HatchSpacing", "mm")}
CALC = {6: ("led", "LED", "LED", "LinearEnergyDensity", "J-per-mm", ["power", "speed"]),
        7: ("ved", "VED", "VED", "VolumetricEnergyDensity", "J-per-mm3", ["power", "speed", "hatch", "layer"]),
        8: ("med", "MED", "MED", "MED", "W-per-sqrt-mm-per-s", ["power", "speed"]),
        9: ("pv", "PV", "PV", "PowerSpeedProduct", "W-m-per-s", ["power", "speed"])}
# (group header, property header) -> (method, quantity kind, unit)
MEAS = {("Surface roughness", "Avg value"): ("SurfaceRoughness", "SurfaceRoughness", None),
        ("Surface roughness", "RMS value"): ("SurfaceRoughness", "SurfaceRoughness", None),
        ("EBSD grain morphology", "Equivalent Diameter (um)"): ("EBSD", "EquivalentGrainDiameter", "um"),
        ("EBSD grain morphology", "Circularity"): ("EBSD", "Circularity", None),
        ("EBSD grain morphology", "Eccentricity"): ("EBSD", "Eccentricity", None),
        ("SEM cell scan", "Equivalent Diameter (um)"): ("SEMCellScan", "CellDiameter", "um"),
        ("X-ray tomography (voxel size=10 μm)", "Pore sphericity"): ("XrayTomography", "PoreSphericity", None),
        ("X-ray tomography (voxel size=10 μm)", "Pore equivalent Diameter (μm)"): ("XrayTomography", "PoreEquivalentDiameter", "um"),
        ("X-ray tomography (voxel size=10 μm)", "Porosity (%)"): ("XrayTomography", "Porosity", "percent"),
        ("Archimedes", "Porosity (%)"): ("Archimedes", "Porosity", "percent"),
        ("Vicker Hardness Test", ""): ("VickersHardness", "Hardness", "HV"),
        ("Unaxial Tensile (UT) Test", "Ultimate Tensile Strength (MPa)"): ("UniaxialTensile", "UltimateTensileStrength", "MPa"),
        ("Unaxial Tensile (UT) Test", "Yield Strength  (MPa)"): ("UniaxialTensile", "YieldStrength", "MPa"),
        ("Unaxial Tensile (UT) Test", "Ductility, elongation to fracture (%)"): ("UniaxialTensile", "Elongation", "percent"),
        ("Unaxial Tensile (UT) Test", "Young's Modulus E (GPa)"): ("UniaxialTensile", "YoungsModulus", "GPa")}

# ---- headers: forward-fill the group and property names across the merged cells ----
group, prop, cols = None, "", {}
for c in range(10, raw.shape[1]):
    if pd.notna(raw.iat[1, c]): group, prop = str(raw.iat[1, c]).strip(), ""
    if pd.notna(raw.iat[2, c]): prop = str(raw.iat[2, c]).strip()
    stat = str(raw.iat[3, c]).strip()
    cols[c] = (group, prop, stat)

def descriptor(slg, label, origin, kind, unit=None):
    d = D[f"descriptor/{slg}"]
    if (d, a, S.MeasurementDescriptor) not in kg:
        kg.add((d, a, S.MeasurementDescriptor)); kg.add((d, RDFS.label, Literal(label)))
        kg.add((d, S.hasOrigin, ORIGIN(origin))); kg.add((d, S.hasQuantityKind, KIND(kind)))
    return d

def quantity(iri, cls, desc_pred, desc, value, unit):
    kg.add((iri, a, cls)); kg.add((iri, desc_pred, desc)); kg.add((iri, S.hasNumericValue, num(value)))
    if unit: kg.add((iri, S.hasUnit, UNIT(unit)))

samples = 0
group_name = None
for r in range(4, raw.shape[0]):
    n = int(raw.iat[r, 0])
    if pd.notna(raw.iat[r, 1]):
        group_name = "Small" if str(raw.iat[r, 1]).startswith("Small") else "Large"
    s = D[f"sample/{n}"]
    kg.add((s, a, S.Sample)); kg.add((s, RDFS.label, Literal(f"Sample {n}")))
    kg.add((s, S.memberOf, G(group_name)))
    samples += 1

    # process parameters (origin: set)
    pp = {}
    for c, (key, label, kind, unit) in PARAMS.items():
        p = D[f"pp/{n}_{key}"]; pp[key] = (p, descriptor(f"param-{key}", label, "Set", kind))
        quantity(p, S.ProcessParameter, S.hasParameterMeasurementDescriptor, pp[key][1], raw.iat[r, c], unit)
        kg.add((s, S.hasProcessParameter, p))

    # calculated values (origin: calculated), each with its Calculation
    for c, (key, label, algo, kind, unit, inputs) in CALC.items():
        if pd.isna(raw.iat[r, c]): continue
        desc = descriptor(f"calc-{key}", label, "Calculated", kind)
        rv, calc = D[f"rv/{n}_{key}"], D[f"calc/{n}_{key}"]
        quantity(rv, S.ReportedValue, S.hasMeasurementDescriptor, desc, raw.iat[r, c], unit)
        kg.add((rv, S.hasSource, SOURCE("FeatureTable"))); kg.add((rv, S.calculatedBy, calc))
        kg.add((calc, a, S.Calculation)); kg.add((calc, S.usesAlgorithm, ALGO(algo)))
        for i in inputs:
            kg.add((calc, S.hasParameterInput, pp[i][0])); kg.add((calc, S.hasInput, pp[i][1]))
        kg.add((s, S.hasValue, rv))

    # measured values (origin: measured); an Observation for each "Mean Value" column
    for c, (grp, prp, stat) in cols.items():
        if pd.isna(raw.iat[r, c]): continue
        method, kind, unit = MEAS[(grp, prp)]
        slg = slug(f"{grp}-{prp}-{stat}")
        desc = descriptor(slg, f"{grp} | {prp or 'hardness'} | {stat}", "Measured", kind)
        rv = D[f"rv/{n}_{slg}"]
        quantity(rv, S.ReportedValue, S.hasMeasurementDescriptor, desc, raw.iat[r, c], unit)
        kg.add((rv, S.hasSource, SOURCE("FeatureTable"))); kg.add((rv, S.measuredWith, METHOD(method)))
        kg.add((s, S.hasValue, rv)); kg.add((s, S.testedWith, METHOD(method)))   # chain, written out
        if stat.lower().startswith("mean"):
            ob = D[f"obs/{n}_{slg}"]
            kg.add((ob, a, S.Observation)); kg.add((s, S.hasObservation, ob)); kg.add((ob, S.hasResult, rv))
            kg.add((ob, S.observedWith, METHOD(method))); kg.add((ob, S.observedProperty, KIND(kind)))
        # porosity class from the XCT mean porosity
        if grp.startswith("X-ray") and prp == "Porosity (%)" and stat.lower().startswith("mean"):
            kg.add((s, S.hasClass, PC("Dense" if float(raw.iat[r, c]) < 0.5 else "Porous")))

kg.serialize(format="turtle", destination="../data/feature_table.ttl")
print(samples, "samples,", len(kg), "triples -> ../data/feature_table.ttl")
