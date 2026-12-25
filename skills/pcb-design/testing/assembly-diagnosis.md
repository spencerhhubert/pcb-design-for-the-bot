# Assembly failure diagnosis

Use after [incoming inspection](manufacturing.md) and
[electrical localization](fault-localization.md). Preserve an unreworked
failure and an appropriate control. Define permitted stimulus, sample
identity, stop conditions and lab disposition before changing the evidence.
These methods are engineering synthesis, not hardware results or a
qualification procedure. Use exact component/process requirements for limits.

## Preserve the failure through analysis

Reproduce the reported electrical symptom before deeper analysis. Give the
lab handling/rework history, application conditions, failure rate and prior
findings. Agree non-destructive inspection before removal, cleaning or
sectioning, with electrical retest checkpoints. Stop and record any changed
or vanished symptom. Require a supported connection between physical
anomaly and electrical failure; an interesting defect alone is insufficient. [J01]

## Separate residue identity from electrical risk

Preserve uncleaned suspect regions and process-matched controls. For
localized leakage/corrosion, request targeted extraction and species
analysis with area, blanks and chemistry recorded. Correlate with
[biased-humidity/SIR evidence](environment-and-intermittents.md).
Whole-board ROSE averages, local chemical results and SIR answer different
questions. Extraction changes the sampled evidence; stop before cleaning
away the only failing region. No single result establishes service life. [J02]

## Define hidden-joint inspection coverage

For inaccessible joints, identify electrically implicated pins and request
views and defect coverage appropriate to the suspected interface. Compare
joint shapes, but retain unresolved hypotheses after negative X-ray.
Closely cupped uncoalesced interfaces can lack sufficient contrast. Ask the
lab whether CT, dye analysis or microsection is warranted; obtain sample
disposition before destructive work. Bridge/void coverage does not prove
metallurgical coalescence or explain an intermittent. [J03]

## Do not clear a suspected MLCC from one electrical pass

When handling history and symptoms implicate an MLCC, retain numeric
capacitance, loss and leakage with voltage, temperature and measurement
time. Fitted parallel paths can mask the part. Isolate only through an
agreed rework plan and seek corroborating lab evidence. Nominal capacitance
or insulation resistance cannot exclude fine cracks. Do not bend, chemically
stress or deliberately damage an assembled board you intend to use to expose them. [J04]

## Account for preparation artifacts

Give the lab pre-section images and implicated locations. Require section
orientation, preparation history and assessment of cutting/grinding cracks,
mounting deformation and polishing smear. Preserve an unsectioned control.
For residue, choose chemistry-specific analysis with a process reference.
A section samples one plane; an elemental spectrum or identified flux
constituent does not alone establish the failure mechanism. [J05]

## Escalate package-interface hypotheses deliberately

Ask a qualified lab whether depth-resolved C-SAM/AMI suits the exact package
when delamination or nonbonded interfaces remain plausible. Record scan
plane, construction reference, coverage and unresolved regions. Review
coupling/sample preparation before inspection. Correlate acoustic results
with electrical evidence and corroborating methods; a bright region is not
automatically damage. Acoustic and X-ray contrast are complementary, and
neither is a universal joint-integrity test. [J06]

## Measure the loaded connector path

Within the allowed load envelope, measure actual current and endpoint
voltage drop; separate connector, crimp/wire and PCB contributions where
accessible. Monitor contact-region temperature to a declared stabilization
criterion under representative adjacent-contact loading and enclosure.
Stop before exact connector/wire/board limits. An isolated-pin rating,
unloaded continuity pass or cool housing cannot establish the hottest
contact's margin. [J07]

## Investigate warpage across the assembly profile

For repeated hidden-joint faults, request representative package and local
PCB mating-surface measurements across the qualified thermal profile.
Correlate predicted pin locations/timing with electrical and joint evidence;
use process-specific criteria. Room-temperature flatness or a peak-only
image cannot clear this hypothesis. Separate-surface geometry does not
represent post-attach constraint, prove nonwetting chemistry or establish
lifetime. Do not reflow the sole failing sample merely to test a hypothesis. [J08]

## Treat cooling response as sensitivity evidence

Prefer controlled, measured temperature changes within a specimen envelope.
If local cooling is justified, review exact product compatibility, ESD
controls and condensation risk. Record neighboring temperatures, rails,
reset and symptom through recovery; compare a control region. Stop on
unplanned electrical disturbance or temperature excursion. Recovery does
not distinguish semiconductor temperature dependence, interconnect
contraction, moisture or aerosol electrical effects, and does not justify
replacement/reflow by itself. [J09]

Sources: [J01–J09 assembly-diagnosis evidence](../../../sources/testing/assembly-diagnosis.md).
