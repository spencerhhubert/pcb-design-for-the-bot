# Pricing and ordering: what an agent can do itself

What needs no account, what needs someone's signed-in browser, how to iterate on the price, and what to hand
over when there is no browser. Read when the person first asks what a board will cost, and again before an order.

## What you need, step by step

Every agent runs somewhere different. Find out early what you have, and tell the person what is missing before it
blocks the order.

| Step | Needs |
|---|---|
| Price the bare board, parts and assembly; stock; part class | Internet access. No account (below) |
| Gerbers, BOM, placement file and their checks | KiCad. No account |
| Upload, the fab's own reading of the files, the placement preview, exact price, cart | **A web browser you can see and click, signed in to the fab** |
| Shipping, duty and tax to an address | The same, with an address on the account |
| Paying | The person. Always |

- **Look for a browser you already have**: a browser or computer-use tool, a remote desktop, a browser extension.
  A plain page fetch is not enough: the order form is an application, and the placement preview is a 3D view you
  have to look at.
- **If you have none, ask the person to set one up,** and say exactly what for: a desktop or browser you can control,
  signed in to their account at the fab. They sign in themselves, or through a password manager you were given for
  this. Never ask for a password in chat, and never make an account in their name without being told to.
- **If there will be no browser**, do everything else and hand over a page for the person to follow: the files by name,
  every option on the form with the value to choose, the price you expect, and what to look at in the preview
  (polarity, pin 1, each connector's direction). Ask for screenshots of the preview and the cart, and check them.
- An official API instead: JLCPCB's ([api.jlcpcb.com](https://api.jlcpcb.com/)) covers bare boards, stencils and
  parts, needs an application by the account's owner, and is the right way for anything run often.
- Whatever you use, stop before the button that places the order. Uploading a private design to a fab is the person's
  decision too: ask the first time.

## Iterate on the price while you design

[price.py](../scripts/boardgen/price.py) prices a board at JLCPCB from the KiCad file, with nothing uploaded and no
account:

```bash
export PYTHONPATH=skills/pcb-design/scripts
python3 -m boardgen.price FOLDER NAME --qty 5,30,100                       # a KiCad board
python3 -m boardgen.price --bom parts.csv --size 100x80 --layers 4         # before there is one
python3 -m boardgen.price FOLDER NAME --color black --finish enig          # what would that cost
python3 -m boardgen.price FOLDER NAME --swap C19224=C2827654               # and this part instead
```

It prints each cost by quantity, which assembly service applies and why, the lines that cost most, and parts that are
short. Use it in a loop: price, look at the top lines, `boardgen.find` a cheaper or Basic part, read its datasheet, `--swap`,
price again. The moments that pay: when the parts list first exists, before fixing the outline, and before choosing colors and
finish.

What usually moves a small order, largest first:

1. **Loading fees**, one for each part type that is not Basic, whatever the quantity. Five boards with 25 such types pay more
   for loading than for the board. Merge values, use Basic parts.
2. **What forces the dearer assembly service**: parts on both sides, a dark mask on 4 layers, over 50 boards
   ([assembly.md](assembly.md#jlcpcb-economic-versus-standard-assembly-as-of-2026)).
3. **Size and layer steps**: crossing 100 x 100 mm, rails included; ENIG; heavier copper.
4. **The two or three dearest chips**, which take over as the quantity grows.

How far to trust it: two real orders of five boards (4 layers, about 250 parts each) came out within 2 % of the price paid
before shipping; two small 2-layer boards came out 7 % and 12 % under JLCPCB's quote. Quantities above five have not been
compared with an order. It leaves out shipping, duty, tax and coupons. It uses the addresses JLCPCB's own pages use, which are
undocumented, can change, and are closed to crawlers in the site's robots.txt: ask about the board you are working on, not
the whole catalog.

Sources: [pricing notes](../../../sources/fabrication/pricing-and-houses.md); JLCPCB's
[fee page](https://jlcpcb.com/help/article/pcb-assembly-price), updated 2026-10-22; our own orders, 2026.
