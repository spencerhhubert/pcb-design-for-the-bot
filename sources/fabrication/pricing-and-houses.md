# Prices and assembly houses: sources

Behind [pricing and ordering](../../skills/pcb-design/fabrication/ordering.md), [houses](../../skills/pcb-design/fabrication/houses.md),
[price.py](../../skills/pcb-design/scripts/boardgen/price.py) and [houses.py](../../skills/pcb-design/scripts/boardgen/houses.py). Read and run 2026-12-26. Prices and
service terms change weekly: use the method, not the figures.

## JLCPCB

- [PCB assembly cost](https://jlcpcb.com/help/article/pcb-assembly-price), updated 2026-10-22. Primary. Setup, stencil, joint, hand-solder, loading and
  other fees for Economic and Standard; `price.py` reads it each run. The page says its figures move with the exchange rate.
- [The quote page](https://cart.jlcpcb.com/quote). Our own test: the request behind it answers without an account. An unknown finish name is
  priced as if it were free, so `price.py` allows only names seen on the form. The [terms](https://jlcpcb.com/help/article/Terms-%26-Conditions) say nothing about automated
  access that we found; the site's `robots.txt` closes `/api` to crawlers.
- [API platform](https://api.jlcpcb.com/). Primary, read only. Boards, stencils, 3D prints and components, after an application. Assembly is not listed.
- **How close `price.py` comes.** Our own test: two orders of 5 boards (4 layers, black, ENIG, 1 oz inside, about 250 parts, Standard assembly), estimate
  against the price paid before shipping: -1.1 % and +1.5 %, about two weeks apart. The bare-board figure matched an earlier quote for the same two sizes to the cent. Against quotes for two
  small 2-layer boards: -7 % and -12 %. It counts about a third fewer joints than JLCPCB bills.

## Other houses, their own statements

- PCBWay: [assembly capabilities](https://www.pcbway.com/assembly-capabilities.html), [the 29 USD offer](https://www.pcbway.com/blog/PCB_Design_Layout/How_to_Get_29_PCB_Assembly_and_Meet_the_Requirements_e334dbde.html),
  [partner API](https://api-partner.pcbway.com/Help) and [how a key is granted](https://www.pcbway.com/api_cooperation.html), [terms](https://www.pcbway.com/terms_service.html) (no scraping tools or abuse that
  harm or overload the site).
- [PCBGOGO](https://www.pcbgogo.com/pcb-assembly.html); [NextPCB](https://www.nextpcb.com/turnkey-pcb-assembly) and its [terms](https://www.nextpcb.com/terms-of-service), which forbid spiders, crawling and
  scraping; [Seeed Fusion](https://www.seeedstudio.com/pcb-assembly.html); [Aisler assembly](https://aisler.net/en/products/assembly) and [pricing](https://community.aisler.net/t/our-simple-pricing/102) (its
  worked example and its table disagree on one rate); [Eurocircuits](https://www.eurocircuits.com/services/pcb-assembly-capabilities/);
  [MacroFab](https://www.macrofab.com/capabilities) and its [API](https://apidocs.macrofab.com/); [CircuitHub design rules](https://docs.circuithub.com/getting-started/designing-for-circuithub),
  [distributors](https://docs.circuithub.com/getting-a-quote/approved-and-preferred-component-distributors) and [API](https://api.circuithub.com/docs/guides/quoting) (beta);
  [OSH Park services](https://docs.oshpark.com/services/).
- [pcb.dog for agents](https://pcb.dog/en/agents). One developer's site, bare boards; it does not say who makes them.
- Our own test: the calculators of PCBWay and PCBGOGO answer a plain request with counts of part types, SMD and through-hole parts. The prices agreed to the cent
  with what PCBShopper showed for the same board.
- [PCBShopper](https://pcbshopper.com/). Live, newest maker announced in May 2022. In our test its PCBWay ENIG price used the thickest gold and its Aisler price was about seven times the
  published formula's.

## Part prices

- [Nexar plans](https://nexar.com/compare-plans), [DigiKey API](https://developer.digikey.com/documentation), [element14](https://partner.element14.com/docs), [Oemsecrets](https://www.oemsecrets.com/api). Primary, read only.
- [Mouser API](https://api.mouser.com/api/docs/ui/index). Its request limit is known to us from a summary.
- Tools that wrap them, active in 2026: [KiCost](https://github.com/hildogjr/KiCost), [InvenTree](https://github.com/inventree/InvenTree), [jlcsearch](https://github.com/tscircuit/jlcsearch), [kicad-happy](https://github.com/aklofas/kicad-happy).
