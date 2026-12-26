# PCB design for the bot

A skill that teaches a coding agent (Claude Code, Codex, Gemini in Antigravity, or any other) to design circuit boards
in KiCad: schematic, simulation, layout, routing, review, the files a fab needs, and bringing the board up.

![A circuit board's layout: a USB-C port, a microcontroller, and a crab drawn in traces](docs/cover.png)

*An STM32 board designed with this skill. One [Python script](examples/crab/build.py) writes the schematic,
places and routes the board, and makes its JLCPCB order files. The crab is live copper and its eyes are LEDs. It
passes KiCad's checks, but neither it nor any other board made with these scripts has been built yet.*

## What is in it

| | |
| --- | --- |
| [The skill](skills/pcb-design/SKILL.md) | What experienced designers know goes wrong, with numbers and sources, in the order the work happens |
| [boardgen](skills/pcb-design/kicad/boardgen.md) | Python that writes a KiCad 10 board from a script, routes it, checks it and packages it for JLCPCB |
| [Pricing](skills/pcb-design/fabrication/ordering.md) | What the board costs, assembled, at JLCPCB and other houses, from the KiCad file: no upload, no account |
| [Simulation](skills/pcb-design/simulation/index.md) | Which blocks to simulate in ngspice, how to know when to believe it, and two examples to run |
| [Rendering](skills/pcb-design/rendering/index.md) | Photoreal pictures of a board in Blender |
| [The example](examples/usb-c-3v3) | A small USB-C to 3.3 V board with every step in it, to copy from |
| [The crab](examples/crab) | The board above: a microcontroller, USB, two buses and artwork in copper |
| [Sources](sources/README.md) | Where the advice comes from |

## Install

Claude Code:

```
/plugin marketplace add spencerhhubert/pcb-design-for-the-bot
/plugin install pcb-design@pcb-design-for-the-bot
```

Google Antigravity (Gemini):

```bash
agy plugin install https://github.com/spencerhhubert/pcb-design-for-the-bot
```

Gemini CLI:

```bash
gemini skills install https://github.com/spencerhhubert/pcb-design-for-the-bot --path skills/pcb-design
```

Codex, or Claude Code without the plugin: clone this repository and link the skill into the agent's skills folder.

```bash
git clone https://github.com/spencerhhubert/pcb-design-for-the-bot
ln -s "$PWD/pcb-design-for-the-bot/skills/pcb-design" ~/.codex/skills/pcb-design    # or ~/.claude/skills/pcb-design
```

Any other agent: tell it to read `skills/pcb-design/SKILL.md` before it starts.

You need [KiCad 10](https://www.kicad.org/download/) and Python 3.10 or newer. For boardgen:
`python3 -m pip install numpy numba cairosvg easyeda2kicad` (the crab also needs `shapely`).
Simulation needs ngspice. Rendering also needs Blender 5.1 and an NVIDIA GPU.

Then ask for a board: *"Use the pcb-design skill. Design a USB-C powered ESP32-S3 board with a relay and two buttons,
for JLCPCB assembly."*

## Before you order a board

An agent with this skill still makes mistakes, and clean checks do not mean a working board. Look at the schematic,
every copper layer and the fab's placement preview yourself, and order a few before you order many. Have a qualified
person review anything with mains voltage, lithium batteries or a way to hurt someone.

## License

[MIT](LICENSE). KiCad, pcb2blender, easyeda2kicad and the other tools it calls are separate and have their own licenses.
