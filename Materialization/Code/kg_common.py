"""Shared helpers for the AlSi10Mg knowledge graph ingestion scripts."""
import re
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib import RDF, RDFS, OWL, XSD
from rdflib.namespace import SKOS

S = Namespace("https://fuzsha.github.io/alsi10mg-psp-kg#")          # ontology (schema.ttl)
D = Namespace("https://fuzsha.github.io/alsi10mg-psp-kg/data/")      # instances
QUDT_KIND = Namespace("http://qudt.org/vocab/quantitykind/")
QUDT_UNIT = Namespace("http://qudt.org/vocab/unit/")
a = RDF.type

def init_kg():
    kg = Graph()
    for p, ns in {"": S, "d": D, "rdf": RDF, "rdfs": RDFS, "owl": OWL, "xsd": XSD,
                  "skos": SKOS, "qk": QUDT_KIND, "unit": QUDT_UNIT}.items():
        kg.bind(p, ns)
    return kg

def slug(text):
    t = text.lower().replace("μ", "u").replace("µ", "u")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def num(x):
    return Literal(float(x), datatype=XSD.double)

# ---------------- controlled vocabularies (made once by 00_vocabularies.py) ----------------
GROUPS = {"Small": "Small hatch spacing group (sets 1 to 32)", "Large": "Large hatch spacing group (sets 33 to 60)"}
POROSITY = {"Dense": "Dense: XCT porosity under 0.5 %", "Porous": "Porous: XCT porosity over 0.5 %"}
ORIGINS = {"Set": "typed in by the researchers before printing", "Measured": "obtained from a test",
           "Calculated": "worked out from other numbers"}
METHODS = {"VickersHardness": "Vickers hardness test", "XrayTomography": "X-ray computed tomography (voxel size 10 um)",
           "Archimedes": "Archimedes weighing", "UniaxialTensile": "Uniaxial tensile test",
           "SurfaceRoughness": "Surface roughness measurement", "EBSD": "Electron backscatter diffraction",
           "SEMCellScan": "SEM cell scan"}
SOURCES = {"FeatureTable": "Dataset file AlSi10Mg_PSP_feature_table.xlsx (Luo et al. 2023, Zenodo 10008435)",
           "VickersTable": "Dataset file _FR__Vickers_microhardness_table.xlsx",
           "ArchimedesTable": "Dataset file _FR__Archimedes_porosity_table.xlsx",
           "RoughnessTable": "Dataset file _FR__Surface_roughness_table.xlsx",
           "MechanicalTable": "Dataset file _FR__Mechanical_property_table.xlsx",
           "GeometryTable": "Dataset file _FR__Sample_geometry_table.xlsx",
           "PoreFiles": "Dataset folder Defect_pore_morphology (60 CSV files, one per processing parameter set)",
           "GrainSummary": "Dataset file [FR] Grain morphology.xlsx (mean, standard deviation, median per set)",
           "CellSummary": "Dataset file [FR] Cell morphology.xlsx (mean, standard deviation, median per set)",
           "GrainRaw": "Dataset folder AlSi10Mg grain/raw data (one CSV per metric and set; not loaded reading by reading)",
           "CellRaw": "Dataset folder AlSi10Mg cell/raw data (one CSV per metric and set; not loaded reading by reading)",
           "Derived": "Worked out by the ingestion script from raw readings"}
ALGORITHMS = {"LED": ("Linear energy density", "LED = P / v"),
              "VED": ("Volumetric energy density", "VED = P / (v * h * t)"),
              "MED": ("MED as named in the dataset", "MED = P / sqrt(v)"),
              "PV": ("Power times speed", "PV = P * v / 1000 (W*m/s, v in mm/s)"),
              "Average": ("Arithmetic mean", "mean = sum of the readings / number of readings")}
# (label, QUDT quantity kind or None)
KINDS = {"Power": ("Power", QUDT_KIND.Power), "ScanSpeed": ("Scan speed", None),
         "LayerThickness": ("Layer thickness", None), "HatchSpacing": ("Hatch spacing", None),
         "LinearEnergyDensity": ("Linear energy density", None), "VolumetricEnergyDensity": ("Volumetric energy density", None),
         "MED": ("MED (P/sqrt(v))", None), "PowerSpeedProduct": ("Power-speed product", None),
         "SurfaceRoughness": ("Surface roughness", None), "EquivalentGrainDiameter": ("Equivalent grain diameter", None),
         "Circularity": ("Circularity", None), "Eccentricity": ("Eccentricity", None),
         "CellDiameter": ("Cell equivalent diameter", None), "PoreSphericity": ("Pore sphericity", None),
         "PoreEquivalentDiameter": ("Pore equivalent diameter", None), "Porosity": ("Porosity", None),
         "Hardness": ("Hardness", None), "UltimateTensileStrength": ("Ultimate tensile strength", None),
         "YieldStrength": ("Yield strength", None), "Elongation": ("Elongation to fracture", None),
         "YoungsModulus": ("Young's modulus", None),
         "Mass": ("Mass", None), "Width": ("Width", None), "Thickness": ("Thickness", None),
         "Area": ("Area", None), "AspectRatio": ("Aspect ratio", None), "MajorAxisLength": ("Major axis length", None),
         "MinorAxisLength": ("Minor axis length", None), "MaxFeret": ("Maximum Feret diameter", None),
         "MinFeret": ("Minimum Feret diameter", None), "Perimeter": ("Perimeter", None), "Size": ("Size", None)}
# (label, QUDT unit or None)
UNITS = {"W": ("W", QUDT_UNIT.W), "mm-per-s": ("mm/s", QUDT_UNIT["MilliM-PER-SEC"]), "mm": ("mm", QUDT_UNIT.MilliM),
         "J-per-mm": ("J/mm", None), "J-per-mm3": ("J/mm3", None), "W-per-sqrt-mm-per-s": ("W/(mm/s)^0.5", None),
         "W-m-per-s": ("W*m/s", None), "um": ("um", QUDT_UNIT.MicroM), "percent": ("%", QUDT_UNIT.PERCENT),
         "HV": ("HV (Vickers)", None), "MPa": ("MPa", QUDT_UNIT.MegaPA), "GPa": ("GPa", QUDT_UNIT.GigaPA),
         "g-per-cc": ("g/cm3", None), "um2": ("um2", None), "g": ("g", QUDT_UNIT.GM)}

def v(path, key):                       # IRI of a vocabulary member
    return D[f"{path}/{key}"]
G = lambda k: v("group", k)
PC = lambda k: v("porosity-class", k)
ORIGIN = lambda k: v("origin", k)
METHOD = lambda k: v("test-method", k)
SOURCE = lambda k: v("source", k)
ALGO = lambda k: v("algorithm", k)
KIND = lambda k: v("quantity-kind", k)
UNIT = lambda k: v("unit", k)

# ---------------- helpers used by the raw-data scripts ----------------
def ft_rv(n, group, prop, stat):
    """IRI of a Reported Value made by 01_feature_table.py (same slug rule as in that script)."""
    return D[f"rv/{n}_{slug(f'{group}-{prop}-{stat}')}"]

def make_descriptor(kg, slg, label, origin, kind):
    d = D[f"descriptor/{slg}"]
    if (d, a, S.MeasurementDescriptor) not in kg:
        kg.add((d, a, S.MeasurementDescriptor)); kg.add((d, RDFS.label, Literal(label)))
        kg.add((d, S.hasOrigin, ORIGIN(origin))); kg.add((d, S.hasQuantityKind, KIND(kind)))
    return d

def add_raw(kg, iri, value, desc, source, unit=None, feeds=()):
    """One Raw Data item: a number, a descriptor, a source, an optional unit, and builtFrom links from final values."""
    kg.add((iri, a, S.RawData)); kg.add((iri, S.hasNumericValue, num(value)))
    kg.add((iri, S.hasRawMeasurementDescriptor, desc)); kg.add((iri, S.recordedIn, SOURCE(source)))
    if unit: kg.add((iri, S.hasUnit, UNIT(unit)))
    for rv in feeds: kg.add((rv, S.builtFrom, iri))

def feeds(n, group, prop):
    """Mean and standard deviation values in the feature table that come from the same readings."""
    return [ft_rv(n, group, prop, "Mean Value"), ft_rv(n, group, prop, "Standard Deviation")]
