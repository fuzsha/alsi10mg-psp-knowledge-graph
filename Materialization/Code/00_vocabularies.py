"""Controlled vocabularies: written once, loaded once into the triplestore."""
from kg_common import *

kg = init_kg()
def member(cls, iri, label, comment=None):
    kg.add((iri, a, cls)); kg.add((iri, RDFS.label, Literal(label)))
    if comment: kg.add((iri, RDFS.comment, Literal(comment)))

for k, t in GROUPS.items():   member(S.Group, G(k), k, t)
for k, t in POROSITY.items(): member(S.PorosityClass, PC(k), k, t)
for k, t in ORIGINS.items():  member(S.ValueOrigin, ORIGIN(k), k, t)
for k, t in METHODS.items():  member(S.TestMethod, METHOD(k), t)
for k, t in SOURCES.items():  member(S.Source, SOURCE(k), t)
for k, (t, f) in ALGORITHMS.items(): member(S.Algorithm, ALGO(k), t, f)
for k, (t, q) in KINDS.items():
    member(S.QuantityKind, KIND(k), t)
    if q: kg.add((KIND(k), SKOS.closeMatch, q))
for k, (t, q) in UNITS.items():
    member(S.Unit, UNIT(k), t)
    if q: kg.add((UNIT(k), SKOS.closeMatch, q))

kg.serialize(format="turtle", destination="../data/vocabularies.ttl")
print(len(kg), "triples ->", "../data/vocabularies.ttl")
