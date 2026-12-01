# Link Names
 
Each link is read in the direction of the arrow. Every pattern keeps its own version of its links. A data link ends in a datatype (xsd:double) and holds a number. Process Parameter, Reported Value and Raw Data are all kinds of Quantity Value, so they share one data link, hasNumericValue, and one unit link, hasUnit.
 
| Pattern | Link | From → To | Type |
|---|---|---|---|
| Quantity | hasMeasurementDescriptor | Reported Value → Measurement Descriptor | object |
| Quantity | hasNumericValue | Quantity Value → xsd:double | data |
| Quantity | hasParameterMeasurementDescriptor | Process Parameter → Measurement Descriptor | object |
| Quantity | hasProcessParameter | Sample → Process Parameter | object |
| Quantity | hasQuantityKind | Measurement Descriptor → Quantity Kind | object |
| Quantity | hasUnit | Quantity Value → Unit | object |
| Quantity | hasValue | Sample → Reported Value | object |
| Aggregation | builtFrom | Reported Value → Raw Data | object |
| Aggregation | hasMeasurementDescriptor | Reported Value → Measurement Descriptor | object |
| Aggregation | hasNumericValue | Quantity Value → xsd:double | data |
| Aggregation | hasRawMeasurementDescriptor | Raw Data → Measurement Descriptor | object |
| Aggregation | hasValue | Sample → Reported Value | object |
| Aggregation | memberOf | Sample → Group | object |
| Provenance | hasMeasurementDescriptor | Reported Value → Measurement Descriptor | object |
| Provenance | hasRawMeasurementDescriptor | Raw Data → Measurement Descriptor | object |
| Provenance | hasSource | Reported Value → Source | object |
| Provenance | hasValue | Sample → Reported Value | object |
| Provenance | measuredWith | Reported Value → Test Method | object |
| Provenance | recordedIn | Raw Data → Source | object |
| Provenance | testedWith | Sample → Test Method | object |
| Data Transformation | calculatedBy | Reported Value → Calculation | object |
| Data Transformation | hasInput | Calculation → Measurement Descriptor | object |
| Data Transformation | hasMeasurementDescriptor | Reported Value → Measurement Descriptor | object |
| Data Transformation | hasParameterInput | Calculation → Process Parameter | object |
| Data Transformation | hasParameterMeasurementDescriptor | Process Parameter → Measurement Descriptor | object |
| Data Transformation | hasRawInput | Calculation → Raw Data | object |
| Data Transformation | hasRawMeasurementDescriptor | Raw Data → Measurement Descriptor | object |
| Data Transformation | usesAlgorithm | Calculation → Algorithm | object |
| SOSA Observation | hasMeasurementDescriptor | Reported Value → Measurement Descriptor | object |
| SOSA Observation | hasObservation | Sample → Observation | object |
| SOSA Observation | hasQuantityKind | Measurement Descriptor → Quantity Kind | object |
| SOSA Observation | hasResult | Observation → Reported Value | object |
| SOSA Observation | observedProperty | Observation → Quantity Kind | object |
| SOSA Observation | observedWith | Observation → Test Method | object |
| Explicit Typing | hasClass | Sample → Porosity Class | object |
| Explicit Typing | hasOrigin | Measurement Descriptor → Value Origin | object |
 
