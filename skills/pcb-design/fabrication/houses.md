# Assembly houses, and where to look up prices

JLCPCB is the default in this skill because it is cheap, has its own parts stock and shows its placement. It is not
the only choice. Read when a part you want is not in its list, when a price or a rule there drives the design, when the
board must be made in a certain country, and before an order of more than a few dozen.

## Choose the house by what the board needs

Do this once the parts list exists: count the lines each house can supply, then compare the whole price, parts included.

| House | Its parts | Look here when |
|---|---|---|
| **JLCPCB**, China | Its own list, largest for Chinese and common Western parts; pre-order and sent-in parts | Prototypes, common parts, lowest price |
| **PCBWay**, China | Buys from DigiKey, Mouser, Arrow, Avnet; kits you send; a mix | A part is only at Western distributors; 01005; odd boards. A 29 USD labor offer covers small simple orders (up to 20 boards, 200 parts a board, 600 in all, 100 types) |
| **PCBGOGO**, China | Buys the parts, or takes your kit | A second price for assembly labor: lower than PCBWay's in our test at 5, 30 and 100 boards |
| **NextPCB**, China | A stock of its own (600,000 part numbers claimed), and distributors | A part JLCPCB lacks, still at Chinese prices |
| **Seeed Fusion**, China | Its own stock (150,000 claimed), DigiKey, Mouser | Few boards from its stocked parts, quickly |
| **CircuitHub**, US | Its own stock and US distributors | US-built prototypes, native KiCad files, an API and tools meant for agents |
| **MacroFab**, North America | Buys the parts, or takes yours | Production in North America, a documented API |
| **Aisler, Eurocircuits**, Europe | Distributors; Eurocircuits also its own stock | Made in the EU; one or a few boards |
| **OSH Park**, US | None: bare boards | A good board by the square inch, soldered by you |

These are the houses' own statements, read 2026-12-26; none was used for an order here except JLCPCB. Stock claims are marketing
until your own parts list matches.

## Compare prices without uploading

```bash
python3 -m boardgen.price FOLDER NAME --qty 5,30,100 --compare
```

adds PCBWay and PCBGOGO (boards, and assembly work from the counts of parts) and pcb.dog (bare boards, delivered) under JLCPCB's
numbers. Components are not in the comparison: those two buy them from distributors, often dearer than JLCPCB's stock and
sometimes the only place that has them. On a 4-layer board of 250 parts in 74 types, black and gold-plated, boards plus assembly
work came out cheapest at JLCPCB at 5, 30 and 100 boards; PCBGOGO was within 3 % at 5. Your board will differ. Run it.

Other ways, no upload:

- **PCBWay has a partner API** for boards and assembly ([documentation](https://api-partner.pcbway.com/Help)); the key is granted
  by email. MacroFab and CircuitHub have documented APIs that quote a design you have given them.
- **[PCBShopper](https://pcbshopper.com/)** asks many makers at once, in a browser. It is barely maintained and got several wrong when
  checked (one ENIG price was for the thickest gold): use it to find candidates, then ask the maker.
- **OSH Park** publishes its price per square inch, and **Aisler** its formula.
- NextPCB, Seeed and Eurocircuits show a price in the browser without an account. NextPCB's terms forbid crawling and scraping, and
  the other two's price servers are closed to robots: open the page and type the numbers in. Do not script them.

## Prices and stock of parts, across shops

| Source | What it gives | Needs |
|---|---|---|
| `boardgen.find`, `boardgen.price` | JLCPCB's price breaks, stock and class | Nothing |
| DigiKey API | Price breaks, stock, substitutes | Free key; 1,000 requests a day |
| Mouser API | Price breaks, stock, lifecycle, a suggested replacement | Free key |
| Nexar (Octopart) API | Many sellers at once, similar parts | Free key covers 100 parts in all, then paid |
| Oemsecrets API | Many distributors at once | Trial key, 10 a day, then paid |
| Findchips, Octopart in a browser | Who has it today | A person or a browser |

Keys are the person's to make. For a parts list you will price often, KiCost and InvenTree wrap several of these. Two shops
and two makers for each line that matters is the goal ([../parts/selection.md](../parts/selection.md#more-than-one-maker-more-than-one-shop)).

## Changing houses

The design rules, stackup, placement corrections and part numbers in this skill are JLCPCB's. For another house: set its limits in DRC
and take its stackup ([capabilities.md](capabilities.md)), put maker and full part number on every line, expect to answer
questions by email in place of a live preview, and order a few first.

Sources: [pricing and houses notes](../../../sources/fabrication/pricing-and-houses.md).
