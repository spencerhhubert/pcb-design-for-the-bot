# Driving KiCad with a language model: sources

Behind [the live API guide](../../skills/pcb-design/kicad/live-api.md), [setup](../../skills/pcb-design/kicad/setup.md),
[scripted routing](../../skills/pcb-design/routing/scripted-routing.md) and
[placement](../../skills/pcb-design/layout/placement.md). Read October 2026. The API facts come from
documentation and source code; we did not run a KiCad nightly.

## A practitioner's layout method

- PHBD, [A few KiCad and LLM PCB layout tips](https://x.com/0x50484244/status/2110189303418769839), October 2026.
- One person's experience, with no boards or numbers shown.
- Taken: no autorouter; place in small functional groups; plan fanouts first; route in 45 degree buses of
  equally spaced tracks; size copper to current; have the model write scripts that check these things.
  Expect hours to tens of hours at 100 or more nets.
- Not taken: that a nightly build is needed. The 10.0 API can place and route in an open editor (from its call list, not from a run).

## KiCad IPC API documentation

- KiCad, [IPC API for add-on developers](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/index.html). Primary.
- Taken: in KiCad 9 and 10 the API talks only to a running GUI, covers the PCB editor only, and cannot
  plot or export. Headless use, export and schematic plugins come with KiCad 11. Plugins get
  `KICAD_API_SOCKET` and `KICAD_API_TOKEN`; the socket is in the user's temporary directory.

## kicad-python (kipy)

- KiCad, [source and README](https://gitlab.com/kicad/code/kicad-python), [package](https://pypi.org/project/kicad-python/)
  and [reference for the development branch](https://docs.kicad.org/kicad-python-main/kicad.html). Primary, MIT.
- Taken from release 0.8.0, built against KiCad 10.0.6:
  - It needs KiCad running with the API enabled in Preferences, Plugins. It cannot edit files alone.
  - It covers the read, commit, save and refill loop: `get_*`, `create_items`, `update_items`, `remove_items`,
    `begin_commit`, `push_commit`, `drop_commit`, `save`, `revert`, `refill_zones`, `interactive_move`.
  - No call reaches KiCad's own router, and none runs DRC.
- The development branch adds design-rule access, headless start, schematic and library calls and export
  jobs, tagged for KiCad 11 or a later 10.0 release. The tags in the docstrings say what a given KiCad
  rejects; `check_version()` complains only when KiCad is newer than the library.

## Running the API without a person

- adamws, [Using the KiCad IPC API in a CI environment](https://adamws.github.io/using-the-new-kicad-ipc-api-in-a-ci-environment/), KiCad 9.0.
- Taken: start the editor on a virtual display with the API enabled and first-run dialogs suppressed, then connect.
