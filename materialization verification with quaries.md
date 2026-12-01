## CQ1:

**Question**

For a measurement descriptor L and a group G, which samples have a value that is more than the limit X away from the average of L in G?

**Query Findings**

Find the samples in the Small group whose XCT porosity is more than 2 spreads away from the average XCT porosity of the Small group.

**Example**

L = XCT porosity (mean), G = Small, X = 2 spreads (population standard deviation; the query compares squares, so no square root is needed).

**Answers**

Samples 16 and 13. Their XCT porosity is 3.99% and 2.58%, while the Small-group average is 0.43%.

| sample | value | groupMean |
|---|---|---|
| sample/16 | 3.98918 | 0.430667 |
| sample/13 | 2.57625 | 0.430667 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?sample ?value ?groupMean
WHERE {
  ?sample :memberOf group:Small ;
          :hasValue ?rv .
  ?rv :hasMeasurementDescriptor desc:x-ray-tomography-voxel-size-10-um-porosity-mean-value ;
      :hasNumericValue ?value .
  { SELECT (AVG(?v) AS ?groupMean) (AVG(?v * ?v) AS ?meanSquare)
    WHERE {
      ?s :memberOf group:Small ;
         :hasValue ?r .
      ?r :hasMeasurementDescriptor desc:x-ray-tomography-voxel-size-10-um-porosity-mean-value ;
         :hasNumericValue ?v .
    } }
  FILTER ( (?value - ?groupMean) * (?value - ?groupMean)
           > 4 * (?meanSquare - ?groupMean * ?groupMean) )
}
ORDER BY DESC(?value)
```

## CQ2:

**Question**

For a measurement descriptor L and a group G, bring out all the raw readings behind every value that is over the limit X, and show if each one was caused by one raw reading or by the whole sample.

**Query Findings**

Find the Large-group samples whose mean Vickers hardness is more than 2 spreads from the group average. For each one, go to the 10 indents behind its value, count how many indents are odd (more than 2 spreads from that sample's own indent average), and give the average without the odd indents.

**Example**

L = Vickers hardness (mean), G = Large, X = 2 spreads. Per outlier sample the query returns the number of readings behind the value, how many are odd (more than 2 spreads from the other readings of the same sample), and the mean without the odd readings. If the mean without the odd readings is back inside the limit, the cause is the odd readings; if not, the whole sample.

**Answers**

Samples 36, 39 and 43. Samples 36 and 39 each have 1 odd indent, and removing it still leaves a low mean (88.2 and 81.7 against a group mean of 111.7). Sample 43 has no odd indent.

| sample | value | groupMean | readings | odd | meanWithoutOdd |
|---|---|---|---|---|---|
| sample/36 | 84.9882 | 111.67 | 10 | 1 | 88.1741 |
| sample/39 | 78.4346 | 111.67 | 10 | 1 | 81.7028 |
| sample/43 | 82.3277 | 111.67 | 10 | 0 | 82.3277 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?sample ?value ?groupMean ?readings ?odd ?meanWithoutOdd
WHERE {
  # step 1: the outlier values of the group (same test as CQ1)
  { SELECT ?sample ?rv ?value ?groupMean
    WHERE {
      ?sample :memberOf group:Large ; :hasValue ?rv .
      ?rv :hasMeasurementDescriptor desc:vicker-hardness-test-mean-value ; :hasNumericValue ?value .
      { SELECT (AVG(?v) AS ?groupMean) (AVG(?v * ?v) AS ?meanSquare)
        WHERE { ?s :memberOf group:Large ; :hasValue ?r .
                ?r :hasMeasurementDescriptor desc:vicker-hardness-test-mean-value ; :hasNumericValue ?v . } }
      FILTER ( (?value - ?groupMean) * (?value - ?groupMean) > 4 * (?meanSquare - ?groupMean * ?groupMean) )
    } }
  # step 2: the readings behind each outlier value
  { SELECT ?rv (COUNT(?x) AS ?readings) (SUM(?x) AS ?sum)
    WHERE { { SELECT ?sample ?rv ?value ?groupMean
    WHERE {
      ?sample :memberOf group:Large ; :hasValue ?rv .
      ?rv :hasMeasurementDescriptor desc:vicker-hardness-test-mean-value ; :hasNumericValue ?value .
      { SELECT (AVG(?v) AS ?groupMean) (AVG(?v * ?v) AS ?meanSquare)
        WHERE { ?s :memberOf group:Large ; :hasValue ?r .
                ?r :hasMeasurementDescriptor desc:vicker-hardness-test-mean-value ; :hasNumericValue ?v . } }
      FILTER ( (?value - ?groupMean) * (?value - ?groupMean) > 4 * (?meanSquare - ?groupMean * ?groupMean) )
    } } ?rv :builtFrom ?raw . ?raw :hasNumericValue ?x . }
    GROUP BY ?rv }
  # step 3: odd readings = more than 2 spreads from the mean of the same sample's readings
  OPTIONAL { SELECT ?rv (COUNT(?y) AS ?oddReadings) (SUM(?y) AS ?oddSum)
    WHERE {
      { SELECT ?rv (AVG(?z) AS ?mm) (AVG(?z * ?z) AS ?mm2)
        WHERE { { SELECT ?sample ?rv ?value ?groupMean
    WHERE {
      ?sample :memberOf group:Large ; :hasValue ?rv .
      ?rv :hasMeasurementDescriptor desc:vicker-hardness-test-mean-value ; :hasNumericValue ?value .
      { SELECT (AVG(?v) AS ?groupMean) (AVG(?v * ?v) AS ?meanSquare)
        WHERE { ?s :memberOf group:Large ; :hasValue ?r .
                ?r :hasMeasurementDescriptor desc:vicker-hardness-test-mean-value ; :hasNumericValue ?v . } }
      FILTER ( (?value - ?groupMean) * (?value - ?groupMean) > 4 * (?meanSquare - ?groupMean * ?groupMean) )
    } } ?rv :builtFrom ?r3 . ?r3 :hasNumericValue ?z . } GROUP BY ?rv }
      ?rv :builtFrom ?raw2 . ?raw2 :hasNumericValue ?y .
      FILTER ( (?y - ?mm) * (?y - ?mm) > 4 * (?mm2 - ?mm * ?mm) )
    } GROUP BY ?rv }
  BIND( COALESCE(?oddReadings, 0) AS ?odd )
  BIND( (?sum - COALESCE(?oddSum, 0)) / (?readings - ?odd) AS ?meanWithoutOdd )
}
ORDER BY ?sample
```

## CQ2b:

**Question**

Follow-up of CQ2: for a sample S with an odd value, which other measurement descriptors of S are also over the limit X?

**Query Findings**

Take one sample with an odd value (sample 16) and find every other measured mean of that sample that is also more than 2 spreads from the average of its own group.

**Example**

S = sample 16 (an outlier of CQ1), X = 2 spreads, limit taken inside the sample's own group, all measured mean values.

**Answers**

Sample 16 is also unusual in 6 measurement descriptors: Archimedes porosity, both roughness means, pore equivalent diameter, pore sphericity and XCT porosity.

| measurementDescriptor | value | groupMean |
|---|---|---|
| Archimedes \| Porosity (%) \| Mean Value | 4.01451 | 1.15814 |
| Surface roughness \| Avg value \| Mean Value | 24.6189 | 15.8017 |
| Surface roughness \| RMS value \| Mean Value | 31.393 | 20.0398 |
| X-ray tomography (voxel size=10 μm) \| Pore equivalent Diameter (μm) \| Mean Value | 88.6445 | 61.4676 |
| X-ray tomography (voxel size=10 μm) \| Pore sphericity \| Mean Value | 0.917145 | 0.845101 |
| X-ray tomography (voxel size=10 μm) \| Porosity (%) \| Mean Value | 3.98918 | 0.430667 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?measurementDescriptor ?value ?groupMean
WHERE {
  sample:16 :memberOf ?g ;
            :hasValue ?rv .
  ?rv :hasMeasurementDescriptor ?d ;
      :hasNumericValue ?value .
  ?d :hasOrigin <https://fuzsha.github.io/alsi10mg-psp-kg/data/origin/Measured> ;
     rdfs:label ?measurementDescriptor .
  FILTER( CONTAINS(?measurementDescriptor, "Mean") )
  { SELECT ?g ?d (AVG(?v) AS ?groupMean) (AVG(?v * ?v) AS ?meanSquare)
    WHERE {
      ?s :memberOf ?g ; :hasValue ?r .
      ?r :hasMeasurementDescriptor ?d ; :hasNumericValue ?v .
    } GROUP BY ?g ?d }
  FILTER ( (?value - ?groupMean) * (?value - ?groupMean)
           > 4 * (?meanSquare - ?groupMean * ?groupMean) )
}
ORDER BY ?measurementDescriptor
```

## CQ3:

**Question**

For two samples A and B and a measurement descriptor L, which process parameters are different between them?

**Query Findings**

Compare sample 1 and sample 2, and find the process parameters that have different values. Also give the tensile strength of each sample.

**Example**

A = sample 1, B = sample 2, L = ultimate tensile strength (mean).

**Answers**

Only laser power differs (60 vs 160 W). Tensile strength is 372 MPa for sample 1 and 384.5 MPa for sample 2.

| parameter | valueA | valueB | L_A | L_B |
|---|---|---|---|---|
| Laser power | 60 | 160 | 372 | 384.5 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?parameter ?valueA ?valueB ?L_A ?L_B
WHERE {
  sample:1 :hasProcessParameter ?pa .
  sample:2 :hasProcessParameter ?pb .
  ?pa :hasParameterMeasurementDescriptor ?d ; :hasNumericValue ?valueA .
  ?pb :hasParameterMeasurementDescriptor ?d ; :hasNumericValue ?valueB .
  ?d rdfs:label ?parameter .
  FILTER (?valueA != ?valueB)
  sample:1 :hasValue ?ra . ?ra :hasMeasurementDescriptor desc:unaxial-tensile-ut-test-ultimate-tensile-strength-mpa-mean-value ; :hasNumericValue ?L_A .
  sample:2 :hasValue ?rb . ?rb :hasMeasurementDescriptor desc:unaxial-tensile-ut-test-ultimate-tensile-strength-mpa-mean-value ; :hasNumericValue ?L_B .
}
```

## CQ3b:

**Question**

Follow-up of CQ3: for a sample A and a process parameter P, which samples differ from A only in P, and is the value of L different?

**Query Findings**

Start from sample 1 and find the other samples that have the same process parameters except laser power. Give their laser power and tensile strength.

**Example**

A = sample 1, P = laser power, L = ultimate tensile strength (mean).

**Answers**

6 samples differ from sample 1 only in laser power, for example sample 15 (460 W, 375.5 MPa) and sample 2 (160 W, 384.5 MPa).

| other | powerA | powerOther | L_A | L_other |
|---|---|---|---|---|
| sample/15 | 60 | 460 | 372 | 375.5 |
| sample/2 | 60 | 160 | 372 | 384.5 |
| sample/21 | 60 | 110 | 372 | 381.5 |
| sample/22 | 60 | 210 | 372 | 379 |
| sample/5 | 60 | 260 | 372 | 374.5 |
| sample/9 | 60 | 360 | 372 | 376 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?other ?powerA ?powerOther ?L_A ?L_other
WHERE {
  sample:1 :hasProcessParameter ?pa . ?pa :hasParameterMeasurementDescriptor desc:param-power ; :hasNumericValue ?powerA .
  ?other :hasProcessParameter ?pb . ?pb :hasParameterMeasurementDescriptor desc:param-power ; :hasNumericValue ?powerOther .
  FILTER (?powerA != ?powerOther)
  # every other parameter must be equal
  FILTER NOT EXISTS {
    sample:1 :hasProcessParameter ?qa . ?qa :hasParameterMeasurementDescriptor ?d ; :hasNumericValue ?x .
    ?other   :hasProcessParameter ?qb . ?qb :hasParameterMeasurementDescriptor ?d ; :hasNumericValue ?y .
    FILTER (?d != desc:param-power && ?x != ?y)
  }
  sample:1 :hasValue ?ra . ?ra :hasMeasurementDescriptor desc:unaxial-tensile-ut-test-ultimate-tensile-strength-mpa-mean-value ; :hasNumericValue ?L_A .
  ?other   :hasValue ?rb . ?rb :hasMeasurementDescriptor desc:unaxial-tensile-ut-test-ultimate-tensile-strength-mpa-mean-value ; :hasNumericValue ?L_other .
}
ORDER BY ?other
```

## CQ4:

**Question**

For a measurement descriptor L, is it a setting, an observed value, calculated from settings, or calculated from observed data? If it is calculated, how and from what?

**Query Findings**

For the chosen measurement descriptors (VED, laser power, XCT porosity mean, mean width), find whether each one is a setting, a measurement or a calculation. If it is calculated, find the algorithm, the formula and the inputs.

**Example**

L = VED, laser power, XCT porosity (mean), and the mean width of a replicate specimen (one of each kind).

**Answers**

Laser power is a Set value. VED is Calculated by the Volumetric energy density algorithm (VED = P / (v * h * t)) from power, speed, hatch spacing and layer thickness. The mean width is Calculated by the Arithmetic mean from the caliper width readings. XCT porosity is measured.

| measurementDescriptor | origin | algorithm | formula | input |
|---|---|---|---|---|
| Laser power | Set |  |  |  |
| Mean width of a replicate specimen | Calculated | Arithmetic mean | mean = sum of the readings / number of readings | Caliper width reading |
| VED | Calculated | Volumetric energy density | VED = P / (v * h * t) | Hatch spacing |
| VED | Calculated | Volumetric energy density | VED = P / (v * h * t) | Laser power |
| VED | Calculated | Volumetric energy density | VED = P / (v * h * t) | Layer thickness |
| VED | Calculated | Volumetric energy density | VED = P / (v * h * t) | Scan speed |
| X-ray tomography (voxel size=10 μm) \| Porosity (%) \| Mean Value | Measured |  |  |  |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT DISTINCT ?measurementDescriptor ?origin ?algorithm ?formula ?input
WHERE {
  VALUES ?d { desc:calc-ved desc:param-power desc:x-ray-tomography-voxel-size-10-um-porosity-mean-value desc:geometry-width-mean }
  ?d rdfs:label ?measurementDescriptor ;
     :hasOrigin ?o .
  ?o rdfs:label ?origin .
  OPTIONAL {
    ?rv :hasMeasurementDescriptor ?d ;
        :calculatedBy ?calc .
    ?calc :usesAlgorithm ?a ;
          :hasInput ?in .
    ?a rdfs:label ?algorithm ; rdfs:comment ?formula .
    ?in rdfs:label ?input .
  }
}
ORDER BY ?measurementDescriptor ?input
```

## CQ5:

**Question**

For a value V, where did it come from: how was it made, which raw readings are behind it, which file are they in, and what test method was used?

**Query Findings**

For two values (the mean roughness and the mean width of sample 1), find how each was made, how many raw readings are behind it, which file the readings are in, and which test method was used.

**Example**

V1 = the mean of the average roughness of sample 1 (measured, from raw readings); V2 = the mean width of sample 1, replicate group 1 (calculated from raw readings).

**Answers**

The mean roughness of sample 1 is measured: 8 readings from RoughnessTable, surface roughness test. The mean width is calculated by the arithmetic mean from 5 caliper readings in GeometryTable (it has no test method of its own).

| v | rawReadings | rawSource | testMethod | algorithm |
|---|---|---|---|---|
| rv/1_surface-roughness-avg-value-mean-value | 8 | RoughnessTable | SurfaceRoughness |  |
| rv/1_width_g1 | 5 | GeometryTable |  | Arithmetic mean |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?v (COUNT(DISTINCT ?raw) AS ?rawReadings)
       (SAMPLE(?rs) AS ?rawSource) (SAMPLE(?ms) AS ?testMethod) (SAMPLE(?alg) AS ?algorithm)
WHERE {
  VALUES ?v { rv:1_surface-roughness-avg-value-mean-value rv:1_width_g1 }
  OPTIONAL { ?v (:builtFrom | :calculatedBy/:hasRawInput) ?raw }
  OPTIONAL { ?raw :recordedIn ?src . BIND(STRAFTER(STR(?src), "/source/") AS ?rs) }
  OPTIONAL { ?v :measuredWith ?method . BIND(STRAFTER(STR(?method), "/test-method/") AS ?ms) }
  OPTIONAL { ?v :calculatedBy ?calc . ?calc :usesAlgorithm/rdfs:label ?alg }
}
GROUP BY ?v
```

## CQ6:

**Question**

Which measurement descriptors are measured by more than one method, and for a sample S, what value does each method give?

**Query Findings**

Find the quantities that are measured by more than one test method, and list the methods.

**Example**

Part 1: the quantity kinds that more than one test method gives (a measurement descriptor with a method in its name, such as 'Archimedes | Porosity', counts as the same quantity as 'XCT | Porosity'). Part 2: S = sample 1, kind = Porosity.

**Answers**

Porosity is measured by two methods, Archimedes and X-ray tomography. Ten grain and cell quantities also appear because grain and cell metrics share the same quantity kinds (a known limit of the current vocabulary).

| kind | methods | methodList |
|---|---|---|
| Porosity | 2 | Archimedes, XrayTomography |
| MajorAxisLength | 2 | SEMCellScan, EBSD |
| Area | 2 | EBSD, SEMCellScan |
| MinFeret | 2 | SEMCellScan, EBSD |
| Perimeter | 2 | EBSD, SEMCellScan |
| Circularity | 2 | SEMCellScan, EBSD |
| MinorAxisLength | 2 | SEMCellScan, EBSD |
| AspectRatio | 2 | SEMCellScan, EBSD |
| Eccentricity | 2 | EBSD, SEMCellScan |
| MaxFeret | 2 | EBSD, SEMCellScan |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

# Part 1
SELECT ?kind (COUNT(DISTINCT ?method) AS ?methods)
       (GROUP_CONCAT(DISTINCT STRAFTER(STR(?method), "/test-method/"); separator=", ") AS ?methodList)
WHERE {
  ?rv :hasMeasurementDescriptor ?d ; :measuredWith ?method .
  ?d :hasQuantityKind ?k .
  BIND(STRAFTER(STR(?k), "/quantity-kind/") AS ?kind)
}
GROUP BY ?kind
HAVING (COUNT(DISTINCT ?method) > 1)
```

## CQ6b:

**Question**

Part 2 of CQ6: for a sample S, the value each method gives for the same quantity kind.

**Query Findings**

For sample 1, find the porosity value that each test method gives, with its unit.

**Example**

S = sample 1, quantity kind = Porosity.

**Answers**

Archimedes gives 0.973% and X-ray tomography gives 0.045%.

| method | value | unit |
|---|---|---|
| Archimedes | 0.973411 | % |
| XrayTomography | 0.0446431 | % |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?method ?value ?unit
WHERE {
  sample:1 :hasObservation ?obs .
  ?obs :observedProperty kind:Porosity ;
       :observedWith ?m ;
       :hasResult ?rv .
  ?rv :hasNumericValue ?value .
  OPTIONAL { ?rv :hasUnit ?u . ?u rdfs:label ?unit }
  BIND(STRAFTER(STR(?m), "/test-method/") AS ?method)
}
ORDER BY ?method
```

## CQ7:

**Question**

For a mechanical measurement descriptor L and a range of values, which samples are in the range, and what are their process parameters and structure values?

**Query Findings**

Find the samples whose mean tensile strength is between 380 and 400 MPa, and give their laser power, scan speed, hatch spacing, layer thickness and XCT porosity.

**Example**

L = ultimate tensile strength (mean), range 380 to 400 MPa. Structure value = XCT porosity (mean). Each value is fetched in its own sub-select so the query stays fast.

**Answers**

12 samples are in the range, for example sample 29 (388 MPa, 460 W, 500 mm/s, XCT porosity 0.14%).

| sample | uts | power | speed | hatch | layer | porosity |
|---|---|---|---|---|---|---|
| sample/29 | 388 | 460 | 500 | 0.1 | 0.06 | 0.143023 |
| sample/23 | 384.5 | 60 | 500 | 0.1 | 0.06 | 0.196684 |
| sample/2 | 384.5 | 160 | 250 | 0.1 | 0.06 | 0.270462 |
| sample/26 | 383.5 | 210 | 500 | 0.1 | 0.06 | 0.127538 |
| sample/25 | 382.5 | 160 | 500 | 0.1 | 0.06 | 0.247743 |
| sample/12 | 382 | 360 | 1900 | 0.1 | 0.06 | 0.28203 |
| sample/21 | 381.5 | 110 | 250 | 0.1 | 0.06 | 0.20448 |
| sample/20 | 381 | 460 | 3000 | 0.1 | 0.06 | 0.169407 |
| sample/27 | 381 | 260 | 500 | 0.1 | 0.06 | 0.244394 |
| sample/28 | 380.5 | 360 | 500 | 0.1 | 0.06 | 0.196326 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?sample ?uts ?power ?speed ?hatch ?layer ?porosity
WHERE {
  { SELECT ?sample ?uts WHERE { ?sample :hasValue ?r_uts . ?r_uts :hasMeasurementDescriptor desc:unaxial-tensile-ut-test-ultimate-tensile-strength-mpa-mean-value ; :hasNumericValue ?uts . } }
  FILTER (?uts >= 380 && ?uts <= 400)
  { SELECT ?sample ?power WHERE { ?sample :hasProcessParameter ?p_power . ?p_power :hasParameterMeasurementDescriptor desc:param-power ; :hasNumericValue ?power . } }
  { SELECT ?sample ?speed WHERE { ?sample :hasProcessParameter ?p_speed . ?p_speed :hasParameterMeasurementDescriptor desc:param-speed ; :hasNumericValue ?speed . } }
  { SELECT ?sample ?hatch WHERE { ?sample :hasProcessParameter ?p_hatch . ?p_hatch :hasParameterMeasurementDescriptor desc:param-hatch ; :hasNumericValue ?hatch . } }
  { SELECT ?sample ?layer WHERE { ?sample :hasProcessParameter ?p_layer . ?p_layer :hasParameterMeasurementDescriptor desc:param-layer ; :hasNumericValue ?layer . } }
  { SELECT ?sample ?porosity WHERE { ?sample :hasValue ?r_porosity . ?r_porosity :hasMeasurementDescriptor desc:x-ray-tomography-voxel-size-10-um-porosity-mean-value ; :hasNumericValue ?porosity . } }
}
ORDER BY DESC(?uts)
```

## CQ8:

**Question**

For a sample S, how many raw readings are behind each of its values (per measurement descriptor), how many in total, and how many of them were used?

**Query Findings**

For sample 1, find how many raw readings are behind each of its values, one row per measurement descriptor.

**Example**

S = sample 1. 'Used' = a raw reading that has a final value built from it; the loaded raw readings all have one, so used = total.

**Answers**

Sample 1 has 2,738 readings behind its pore equivalent diameter mean and standard deviation, 10 behind its hardness, and so on (18 rows).

| measurementDescriptor | rawReadings |
|---|---|
| X-ray tomography (voxel size=10 μm) \| Pore equivalent Diameter (μm) \| Mean Value | 2738 |
| X-ray tomography (voxel size=10 μm) \| Pore equivalent Diameter (μm) \| Standard Deviation | 2738 |
| Vicker Hardness Test \| hardness \| Mean Value | 10 |
| Vicker Hardness Test \| hardness \| Standard Deviation | 10 |
| Archimedes \| Porosity (%) \| Mean Value | 9 |
| Archimedes \| Porosity (%) \| Standard Deviation | 9 |
| Surface roughness \| Avg value \| Mean Value | 8 |
| Surface roughness \| Avg value \| Standard Deviation | 8 |
| Surface roughness \| RMS value \| Mean Value | 8 |
| Surface roughness \| RMS value \| Standard Deviation | 8 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?measurementDescriptor (COUNT(DISTINCT ?raw) AS ?rawReadings)
WHERE {
  sample:1 :hasValue ?rv .
  ?rv :hasMeasurementDescriptor ?d ;
      :builtFrom ?raw .
  ?d rdfs:label ?measurementDescriptor .
}
GROUP BY ?measurementDescriptor
ORDER BY DESC(?rawReadings) ?measurementDescriptor
```

## CQ8b:

**Question**

Follow-up of CQ8: for a measurement descriptor L, which sample has the most raw readings behind its value?

**Query Findings**

Find the samples that have the most raw readings behind their pore equivalent diameter, highest first.

**Example**

L = XCT pore equivalent diameter (mean).

**Answers**

Sample 51 has the most (16,394 pores), then sample 54 (14,669).

| sample | rawReadings |
|---|---|
| sample/51 | 16394 |
| sample/54 | 14669 |
| sample/40 | 11909 |
| sample/16 | 11372 |
| sample/44 | 9388 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?sample (COUNT(DISTINCT ?raw) AS ?rawReadings)
WHERE {
  ?sample :hasValue ?rv .
  ?rv :hasMeasurementDescriptor desc:x-ray-tomography-voxel-size-10-um-pore-equivalent-diameter-um-mean-value ;
      :builtFrom ?raw .
}
GROUP BY ?sample
ORDER BY DESC(?rawReadings)
LIMIT 5
```

## CQ9:

**Question**

For a test method M (such as X-ray CT), which samples were tested with it?

**Query Findings**

Find all the samples that were tested with X-ray tomography.

**Example**

M = X-ray tomography.

**Answers**

All 60 samples.

| sample |
|---|
| sample/1 |
| sample/10 |
| sample/11 |
| sample/12 |
| sample/13 |
| sample/14 |
| sample/15 |
| sample/16 |
| sample/17 |
| sample/18 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?sample
WHERE { ?sample :testedWith method:XrayTomography }
ORDER BY ?sample
```

## CQ10:

**Question**

Which samples share the same VED but have different MED, and which input differs?

**Query Findings**

Find the pairs of samples that have the same VED but a different MED, and find which process parameters are different between them.

**Example**

Two samples have the 'same' VED when the values agree to 0.001; MED differs when the values differ by more than 0.001.

**Answers**

Samples 14 and 23 have the same VED (20) but different MED (6.57 vs 2.68). Laser power (360 vs 60 W) and scan speed (3000 vs 500 mm/s) differ.

| a | b | ved | medA | medB | differingInput | valueA | valueB |
|---|---|---|---|---|---|---|---|
| sample/14 | sample/23 | 20 | 6.57267 | 2.68328 | Laser power | 360 | 60 |
| sample/14 | sample/23 | 20 | 6.57267 | 2.68328 | Scan speed | 3000 | 500 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?a ?b ?ved ?medA ?medB ?differingInput ?valueA ?valueB
WHERE {
  { SELECT ?a ?vedA ?medA WHERE {
      ?a :hasValue ?r1 . ?r1 :hasMeasurementDescriptor desc:calc-ved ; :hasNumericValue ?vedA .
      ?a :hasValue ?r2 . ?r2 :hasMeasurementDescriptor desc:calc-med ; :hasNumericValue ?medA . } }
  { SELECT ?b ?vedB ?medB WHERE {
      ?b :hasValue ?r3 . ?r3 :hasMeasurementDescriptor desc:calc-ved ; :hasNumericValue ?vedB .
      ?b :hasValue ?r4 . ?r4 :hasMeasurementDescriptor desc:calc-med ; :hasNumericValue ?medB . } }
  FILTER ( STR(?a) < STR(?b) && ABS(?vedA - ?vedB) < 0.001 && ABS(?medA - ?medB) > 0.001 )
  BIND(?vedA AS ?ved)
  ?a :hasProcessParameter ?pa . ?pa :hasParameterMeasurementDescriptor ?d ; :hasNumericValue ?valueA .
  ?b :hasProcessParameter ?pb . ?pb :hasParameterMeasurementDescriptor ?d ; :hasNumericValue ?valueB .
  FILTER (?valueA != ?valueB)
  ?d rdfs:label ?differingInput .
}
ORDER BY ?a ?b ?differingInput
```

## CQ11:

**Question**

Which pairs of samples differ in exactly one process parameter, where one is dense (XCT porosity under 0.5%) and the other porous?

**Query Findings**

Find the pairs of samples where one is dense and the other is porous and they differ in exactly one process parameter, and give that parameter and both values.

**Example**

None.

**Answers**

100 rows, for example samples 1 and 15 (laser power 60 vs 460 W) and samples 1 and 33 (hatch spacing 0.1 vs 0.15 mm).

| dense | porous | parameter | denseValue | porousValue |
|---|---|---|---|---|
| sample/1 | sample/15 | Laser power | 60 | 460 |
| sample/1 | sample/33 | Hatch spacing | 0.1 | 0.15 |
| sample/10 | sample/13 | Scan speed | 800 | 2450 |
| sample/10 | sample/16 | Laser power | 360 | 460 |
| sample/10 | sample/40 | Hatch spacing | 0.1 | 0.15 |
| sample/11 | sample/13 | Scan speed | 1350 | 2450 |
| sample/11 | sample/32 | Laser power | 360 | 210 |
| sample/12 | sample/13 | Scan speed | 1900 | 2450 |
| sample/12 | sample/42 | Hatch spacing | 0.1 | 0.15 |
| sample/14 | sample/13 | Scan speed | 3000 | 2450 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?dense ?porous ?parameter ?denseValue ?porousValue
WHERE {
  ?dense  :hasClass pclass:Dense .
  ?porous :hasClass pclass:Porous .
  ?dense  :hasProcessParameter ?pa . ?pa :hasParameterMeasurementDescriptor ?d ; :hasNumericValue ?denseValue .
  ?porous :hasProcessParameter ?pb . ?pb :hasParameterMeasurementDescriptor ?d ; :hasNumericValue ?porousValue .
  FILTER (?denseValue != ?porousValue)
  ?d rdfs:label ?parameter .
  # no second parameter may differ
  FILTER NOT EXISTS {
    ?dense  :hasProcessParameter ?qa . ?qa :hasParameterMeasurementDescriptor ?d2 ; :hasNumericValue ?x .
    ?porous :hasProcessParameter ?qb . ?qb :hasParameterMeasurementDescriptor ?d2 ; :hasNumericValue ?y .
    FILTER (?d2 != ?d && ?x != ?y)
  }
}
ORDER BY ?dense ?porous
```

## CQ12:

**Question**

For a sample S, what are all of its values, with their measurement descriptors?

**Query Findings**

Find every value stored for sample 1, with its measurement descriptor and unit.

**Example**

S = sample 1.

**Answers**

Sample 1 has 106 values (first 25 shown).

| measurementDescriptor | value | unit |
|---|---|---|
| Archimedes \| Porosity (%) \| Mean Value | 0.973411 | % |
| Archimedes \| Porosity (%) \| Standard Deviation | 0.165069 | % |
| Cell \| Area (um^2) \| Mean | 0.47853 | um2 |
| Cell \| Area (um^2) \| Median | 0.28355 | um2 |
| Cell \| Area (um^2) \| Standard Deviation | 0.64471 | um2 |
| Cell \| Aspect ratio \| Mean | 2.1075 |  |
| Cell \| Aspect ratio \| Median | 1.8921 |  |
| Cell \| Aspect ratio \| Standard Deviation | 0.86556 |  |
| Cell \| Circularity \| Mean | 0.56207 |  |
| Cell \| Circularity \| Median | 0.4932 |  |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?measurementDescriptor ?value ?unit
WHERE {
  sample:1 :hasValue ?rv .
  ?rv :hasMeasurementDescriptor ?d ; :hasNumericValue ?value .
  ?d rdfs:label ?measurementDescriptor .
  OPTIONAL { ?rv :hasUnit ?u . ?u rdfs:label ?unit }
}
ORDER BY ?measurementDescriptor
```

## CQ13:

**Question**

Which values have no raw readings behind them?

**Query Findings**

Find the values that have no raw readings behind them, and count them by origin and source.

**Example**

None. The result is grouped by origin and source so that it stays readable.

**Answers**

240 calculated settings (LED, VED, MED, PV), 772 feature-table measured values, and the grain and cell summary values (1,920 values, counted once under each of their two sources, so 960 per source in the table).

| origin | source | valuesWithoutRaw |
|---|---|---|
| Calculated | FeatureTable | 240 |
| Measured | CellRaw | 960 |
| Measured | CellSummary | 960 |
| Measured | FeatureTable | 772 |
| Measured | GrainRaw | 960 |
| Measured | GrainSummary | 960 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?origin ?source (COUNT(?rv) AS ?valuesWithoutRaw)
WHERE {
  ?rv a :ReportedValue ;
      :hasMeasurementDescriptor ?d ;
      :hasSource ?s .
  ?d :hasOrigin/rdfs:label ?origin .
  FILTER NOT EXISTS { ?rv :builtFrom ?raw }
  FILTER NOT EXISTS { ?rv :calculatedBy/:hasRawInput ?raw2 }
  BIND(STRAFTER(STR(?s), "/source/") AS ?source)
}
GROUP BY ?origin ?source
ORDER BY ?origin ?source
```

## CQ14:

**Question**

For a source S (a file in the dataset, or a section of the paper), which values come from it?

**Query Findings**

Find how many values come from each source.

**Example**

S = every source (count of values per source). The follow-up (values from the paper and not from the dataset) is CQ14b.

**Answers**

FeatureTable 2,092 values; Derived 360; the four grain and cell sources 960 each (the same 1,920 values, listed under both the summary file and the raw folder).

| source | values |
|---|---|
| FeatureTable | 2092 |
| GrainRaw | 960 |
| CellSummary | 960 |
| CellRaw | 960 |
| GrainSummary | 960 |
| Derived | 360 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?source (COUNT(?rv) AS ?values)
WHERE { ?rv :hasSource ?s . BIND(STRAFTER(STR(?s), "/source/") AS ?source) }
GROUP BY ?source
ORDER BY DESC(?values)
```

## CQ14b:

**Question**

Follow-up of CQ14: which values come from the paper and not from the dataset?

**Query Findings**

Find the values that come from the paper and not from a dataset file.

**Example**

A source is 'from the paper' when its description does not start with 'Dataset' (the loaded sources are all dataset files, or the script).

**Answers**

No value comes from the paper only. The paper is not loaded as a Source. The 360 Derived values come from dataset readings.

| source | values |
|---|---|
| Derived | 360 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?source (COUNT(?rv) AS ?values)
WHERE {
  ?rv :hasSource ?s .
  ?s rdfs:label ?desc .
  FILTER NOT EXISTS { ?rv :hasSource ?s2 . ?s2 rdfs:label ?d2 . FILTER(STRSTARTS(?d2, "Dataset")) }
  BIND(STRAFTER(STR(?s), "/source/") AS ?source)
}
GROUP BY ?source
```

## CQ15:

**Question**

If a raw reading or a process parameter changes, which values would be affected?

**Query Findings**

Find which values would change if a chosen raw reading or process parameter changed (a roughness reading, the laser power of sample 1, and a caliper width reading).

**Example**

Changed items: roughness reading 1_rough_avg_1, laser power of sample 1, and caliper width reading 1_width_g1_1.

**Answers**

The laser power of sample 1 affects 4 values (LED, VED, MED, PV). A roughness reading affects the mean and the standard deviation. A caliper reading affects the mean width.

| changed | affectedValue | measurementDescriptor |
|---|---|---|
| pp/1_power | rv/1_led | LED |
| pp/1_power | rv/1_med | MED |
| pp/1_power | rv/1_pv | PV |
| pp/1_power | rv/1_ved | VED |
| raw/1_rough_avg_1 | rv/1_surface-roughness-avg-value-mean-value | Surface roughness \| Avg value \| Mean Value |
| raw/1_rough_avg_1 | rv/1_surface-roughness-avg-value-standard-deviation | Surface roughness \| Avg value \| Standard Deviation |
| raw/1_width_g1_1 | rv/1_width_g1 | Mean width of a replicate specimen |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?changed ?affectedValue ?measurementDescriptor
WHERE {
  VALUES ?changed { raw:1_rough_avg_1 pp:1_power raw:1_width_g1_1 }
  ?rv (:builtFrom | :calculatedBy/:hasRawInput | :calculatedBy/:hasParameterInput) ?changed ;
      :hasMeasurementDescriptor/rdfs:label ?measurementDescriptor .
  BIND(STRAFTER(STR(?changed), "/data/") AS ?c)
  BIND(STRAFTER(STR(?rv), "/data/") AS ?affectedValue)
}
ORDER BY ?changed ?affectedValue
```

## CQ16:

**Question**

For a group G, how many samples are dense and how many are porous?

**Query Findings**

Find how many samples are dense and how many are porous in each group.

**Example**

All groups.

**Answers**

Small: 28 dense and 4 porous. Large: 8 dense and 20 porous.

| group | class | samples |
|---|---|---|
| Large | Dense | 8 |
| Large | Porous | 20 |
| Small | Dense | 28 |
| Small | Porous | 4 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?group ?class (COUNT(?sample) AS ?samples)
WHERE {
  ?sample :memberOf ?g ; :hasClass ?c .
  BIND(STRAFTER(STR(?g), "/group/") AS ?group)
  BIND(STRAFTER(STR(?c), "/porosity-class/") AS ?class)
}
GROUP BY ?group ?class
ORDER BY ?group ?class
```

## CQ17:

**Question**

For a process parameter P with a given value, which samples use it?

**Query Findings**

Find the samples that used a laser power of 360 W.

**Example**

P = laser power, value 360 W.

**Answers**

13 samples, starting with samples 10, 11, 12 and 13.

| sample |
|---|
| sample/10 |
| sample/11 |
| sample/12 |
| sample/13 |
| sample/14 |
| sample/28 |
| sample/39 |
| sample/40 |
| sample/41 |
| sample/42 |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT ?sample
WHERE {
  ?sample :hasProcessParameter ?p .
  ?p :hasParameterMeasurementDescriptor desc:param-power ;
     :hasNumericValue ?value .
  FILTER (?value = 360)
}
ORDER BY ?sample
```

## CQ18:

**Question**

For a test method M, which measurement descriptors does it give?

**Query Findings**

Find all the measurement descriptors that X-ray tomography gives.

**Example**

M = X-ray tomography.

**Answers**

9 measurement descriptors, all for porosity, pore equivalent diameter and pore sphericity (means, standard deviations and volume-weighted statistics).

| measurementDescriptor |
|---|
| X-ray tomography (voxel size=10 μm) \| Pore equivalent Diameter (μm) \| Mean Value |
| X-ray tomography (voxel size=10 μm) \| Pore equivalent Diameter (μm) \| Standard Deviation |
| X-ray tomography (voxel size=10 μm) \| Pore equivalent Diameter (μm) \| Vol Mean |
| X-ray tomography (voxel size=10 μm) \| Pore equivalent Diameter (μm) \| Vol std |
| X-ray tomography (voxel size=10 μm) \| Pore sphericity \| Mean Value |
| X-ray tomography (voxel size=10 μm) \| Pore sphericity \| Standard Deviation |
| X-ray tomography (voxel size=10 μm) \| Pore sphericity \| Vol Mean |
| X-ray tomography (voxel size=10 μm) \| Porosity (%) \| Mean Value |
| X-ray tomography (voxel size=10 μm) \| Porosity (%) \| Standard Deviation |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT DISTINCT ?measurementDescriptor
WHERE {
  ?rv :measuredWith method:XrayTomography ;
      :hasMeasurementDescriptor/rdfs:label ?measurementDescriptor .
}
ORDER BY ?measurementDescriptor
```

## CQ19:

**Question**

For a measurement descriptor L, what is its unit and quantity kind, and which other measurement descriptors measure the same quantity kind?

**Query Findings**

Find the unit and quantity kind of XCT porosity (mean), and the other measurement descriptors that measure the same quantity kind.

**Example**

L = XCT porosity (mean).

**Answers**

The unit is % and the quantity kind is Porosity. The other porosity descriptors are the Archimedes mean and standard deviation and the XCT standard deviation.

| unit | kind | otherMeasurementDescriptor |
|---|---|---|
| % | Porosity | Archimedes \| Porosity (%) \| Mean Value |
| % | Porosity | Archimedes \| Porosity (%) \| Standard Deviation |
| % | Porosity | X-ray tomography (voxel size=10 μm) \| Porosity (%) \| Standard Deviation |

```sparql
PREFIX :        <https://fuzsha.github.io/alsi10mg-psp-kg#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sample:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/sample/>
PREFIX group:   <https://fuzsha.github.io/alsi10mg-psp-kg/data/group/>
PREFIX pclass:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/porosity-class/>
PREFIX desc:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/descriptor/>
PREFIX method:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/test-method/>
PREFIX source:  <https://fuzsha.github.io/alsi10mg-psp-kg/data/source/>
PREFIX kind:    <https://fuzsha.github.io/alsi10mg-psp-kg/data/quantity-kind/>
PREFIX rv:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/rv/>
PREFIX raw:     <https://fuzsha.github.io/alsi10mg-psp-kg/data/raw/>
PREFIX pp:      <https://fuzsha.github.io/alsi10mg-psp-kg/data/pp/>

SELECT DISTINCT ?unit ?kind ?otherMeasurementDescriptor
WHERE {
  ?rv :hasMeasurementDescriptor desc:x-ray-tomography-voxel-size-10-um-porosity-mean-value ; :hasUnit/rdfs:label ?unit .
  desc:x-ray-tomography-voxel-size-10-um-porosity-mean-value :hasQuantityKind ?k .
  ?other :hasQuantityKind ?k ; rdfs:label ?otherMeasurementDescriptor .
  FILTER (?other != desc:x-ray-tomography-voxel-size-10-um-porosity-mean-value)
  BIND(STRAFTER(STR(?k), "/quantity-kind/") AS ?kind)
}
ORDER BY ?otherMeasurementDescriptor
```
