# Qualification scope and confidence

Use this conditional engineering method with [diagnosis and testability](diagnosis-and-testability.md)
and [evidence records](evidence-and-release.md). The cited examples support
planning decisions; they do not qualify a particular board, choose a sample
count or establish a certification requirement. Keep lifetime qualification,
production screening and diagnosis distinct.

## Agree the acceptance decision

Define the lot, defect classes, selection method and disposition before
ordering or acceptance. Specify acceptable-lot rejection and bad-lot
acceptance risks, then evaluate the sampling plan's operating-characteristic
curve under the applicable lot model. An AQL label is not a guarantee for
every accepted lot. Average outgoing quality also assumes rejected lots
receive complete inspection and rectification. Validate defect detection
separately. [S01]

Keep lot/panel, board, setup/chamber run and repeated measurement identities.
Count independent experimental units according to how conditions were
assigned. Repeating transactions on one board adds exposure, not additional
sampled boards. A chamber-level comparison needs independent setup/run
replication; boards inside one run do not independently receive that factor.
Do not pool hierarchy away before deciding what population the result
represents. [S02]

Retain [existing censoring and lifetime-model controls](diagnosis-and-testability.md).
Zero-failure device-hours and zero defective units in a lot sample answer
different questions. State the represented conditions and model before
reporting a bound; neither repeated passing readings nor planned unobserved
hours increase the justified independent evidence.

## Make comparisons discriminate causes

Compare revisions within comparable session/fixture/lot blocks; vary order
where valid, and log time, warmup, ambient and contact service. Running all
baseline units cold and all revised units after warmup confounds revision
with conditions. Preserve required safety and conditioning sequences.
Irreversible stress and carryover need an appropriate separate-sample or
restricted-randomization design; arbitrary shuffling does not remove them. [S03]

Use one-variable changes to reproduce a symptom, then test plausible
interactions explicitly, such as cable×load or firmware×supply. Predefine
responses and approved combinations. A screening fraction can alias a
main effect with an interaction; add discriminating combinations before
naming a cause when both are plausible. A result at one fixed setting
does not exclude an interaction elsewhere. [S04]

## Limit what qualification evidence carries forward

For accelerated-life claims, inspect failure modes, stress cells and model
checks, rather than accepting one summed hot-hour total. True time-scale
acceleration preserves the mechanism. Changed signatures or nonparallel
life plots warrant investigation, including uncertainty. Similar shapes alone
do not prove the same mechanism or valid field extrapolation. Do not force one
multiplier across mechanisms. Label high-stress failure finding as such
until the mechanism and model support field-life extrapolation. [S05]

Map a change to the prior claims that depended on it: component/process,
layout, chemistry, firmware, fixture and shared power/signal paths. Carry
forward unaffected evidence only with a stated rationale; identify affected
boundary conditions and regression checks. Read supplier change scope and
qualification evidence. TI's component qualification/change practice does
not qualify a customer's assembly; retaining a part number or nominal
specification alone does not preserve all system evidence. [S06]

Derive transition cases from the actual state machine and supply system.
Observe relevant state and external function during transitions and after
recovery. Maxim's historical 71M6521 case survived extensive qualification
and depended on battery/supply/firmware conditions; recovered trim readings
could coexist with corrupted state. Duration and clean cycle counts alone
cannot establish that a rare transition was exercised. Do not transfer
its recipe or mechanism to another MCU. [S07]

## Combine coverage and preserve field context

Request per-component/pin/fault coverage and model assumptions. Combine
overlap as a union of covered faults; do not add percentages or multiply
escape probabilities without justified independence. Choose added access
by unique important faults, then validate representative faults when
authorized. ASTER's case shows access increasing without comparable unique
coverage. A modeled score is not measured outgoing quality or service
reliability; rare important faults still deserve consideration. [S08]

For a no-fault-found return, compare service conditions and sensing bandwidth
with bench coverage. Preserve configuration, removal reason and event
context before reset or reseating. NASA's proposed triggered high-rate buffer
addresses information lost in summary status. A later bench pass records
that setup's result; it neither erases a credible prior functional failure
nor proves its cause. State what remains unreproduced or unobserved. [S09]

Sources: [qualification originals](../../../sources/testing/qualification.md), S01–S09;
[existing lifetime-model sources](../../../sources/testing/practitioner-failures.md),
C26–C28. Planning and acceptance methods are engineering synthesis.
