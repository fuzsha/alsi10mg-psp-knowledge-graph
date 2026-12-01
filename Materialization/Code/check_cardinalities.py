"""Checks the loaded data against the cardinality axioms of schema.ttl (min/max/exactly)."""
import sys
from rdflib import Graph, BNode, RDF, RDFS, OWL, Namespace
S = Namespace("https://fuzsha.github.io/alsi10mg-psp-kg#")
g = Graph()
for f in sys.argv[1:]: g.parse(f)
bad = 0
for cls in g.subjects(RDF.type, OWL.Class):
    for r in g.objects(cls, RDFS.subClassOf):
        if not isinstance(r, BNode): continue
        p = g.value(r, OWL.onProperty)
        for kind, pred in (("min", OWL.minQualifiedCardinality), ("exactly", OWL.qualifiedCardinality), ("max", OWL.maxQualifiedCardinality)):
            k = g.value(r, pred)
            if k is None: continue
            for x in g.subjects(RDF.type, cls):
                n = len(set(g.objects(x, p)))
                if (kind == "min" and n < int(k)) or (kind == "max" and n > int(k)) or (kind == "exactly" and n != int(k)):
                    bad += 1
                    if bad <= 15: print("VIOLATION", kind, int(k), str(p).split('#')[-1], "on", str(x).split('/')[-1], "has", n)
print("violations:", bad)
