# Evidence and release decisions

This is an engineering synthesis for applying the testing guidance. It
defines what to record, not numerical acceptance limits for every board.

## Identify the thing being tested

Record the schematic/PCB commit, uncommitted diff if any, board revision,
assembly variant, exact BOM and CPL, fabrication archive hashes, firmware
build and pin-map version. For physical tests add the board serial or other
unique identifier, rework state, fitted modules and cables. Record the test
procedure and analysis-tool revisions as well; this guidance can evolve
while a board review is in progress.

Give concurrent checks separate run directories and stable design, model and
tool inputs. Do not rebuild a shared executable or edit a shared input while
a run depends on it. Record the snapshot actually used; mixed-state results
cannot certify either revision.

Every finding needs a concrete path back to that state. Mutating preparation
such as zone refill/save belongs on an authorized working copy; retain its
pre/post diff and identify the final checked source, not only the starting
commit. Hash the resulting files before generating the related outputs.
Regenerate outputs after changes; do not combine a revised CPL with an older
board or a DRC result with different copper.

## One row for each claim

| Field | Record |
|---|---|
| Claim and failure | What must work, and what defect this check detects |
| Requirement | Exact datasheet revision/section or product requirement |
| Method | File comparison, calculation, simulation, inspection or measurement |
| Conditions | Supply, load, temperature, cables, firmware, power sequence |
| Limit | Minimum/maximum and why it applies; include measurement uncertainty |
| Result | Actual value or artifact path; pass, fail, untested or not applicable |
| Coverage limit | What this result does not establish |
| Follow-up | Owner and resolution needed for an unresolved result |

Use explicit conditional decisions: for example, fabrication can be ready
while mechanical fit remains unverified. An inherited ERC waiver needs its
reason and affected nets, not merely the statement that it existed before.

## Check prerequisites before advancing

For a dependent design or release stage, list the required earlier claims and
check their evidence against the current candidate. Missing, stale or untested
evidence and unsupported assumptions cannot satisfy a prerequisite. Resolve
failures or record a reviewed,
bounded disposition before proceeding; preserve the failed result and the
changed conditions. A prototype experiment with open checks remains an
experiment, not completed qualification.

## Build a coverage matrix

Use one row per power rail, connector, controlled output, input, programming
path and protection function. Cross it against:

- unpowered continuity/pin mapping and assembly inspection;
- startup, steady operation, shutdown and restart;
- each legal combination of independently powered interfaces;
- unloaded, representative and maximum specified loads;
- intended cable lengths and module variants;
- defined recovery from brownout, communication loss and bounded faults.

Choose combinations from the circuit and product requirements rather than
blindly testing every permutation. Record omitted combinations and why.
Separate tests possible before ordering from those needing a physical board.

## Preserve useful evidence

Keep the actual instrument trace or CSV with its screenshot, settings,
probe location/reference, load and timestamp. Save full DRC/ERC reports and
the reviewed production package. Keep concise findings in the release note;
large captures belong in the project's artifact storage.

After a fix, record the old failure, exact change, successful repeat and
regression checks on circuits sharing the changed power/net/firmware path.
Never overwrite a failed result with a pass from a different revision.

Sources: engineering synthesis using the [review process](../review/process.md),
[fabrication outputs](../fabrication/outputs.md) and
[method sources](../../../sources/testing/measurement-and-method.md).
