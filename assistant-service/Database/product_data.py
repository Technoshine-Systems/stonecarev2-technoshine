# Technoshine product data — sourced from "Technoshine Product labels 7.pdf" (label text),
# with application parameters only where confirmed in Technoshine training material
# (as quoted in Sept12_Chemical_Shoot_Scripts.html). Everything else is written as
# general guidance with no invented numbers.

STD_CAUTION = ("Wear gloves and eye protection. Avoid contact with skin and eyes. Do not mix with other chemicals. "
               "Test on a small hidden area before full application. Keep out of reach of children.")
POLISH_CAUTION = ("For professional use only. Avoid contact with skin and eyes. Do not ingest. Use in a well-ventilated area. "
                  "Do not mix with other chemicals unless specified. Keep container tightly closed when not in use. "
                  "Keep out of reach of children.")
PASTE_CAUTION = ("Chemical agent. Do not ingest. Wear gloves and avoid skin and eye contact. In case of eye contact, rinse with "
                 "plenty of water and seek medical attention. Keep out of reach of children.")
RIVIVA_CAUTION = ("DANGER — May be fatal if swallowed and enters airways. Keep out of reach of children. Read label before use. "
                  "Wear protective gloves and eye protection. Do not mix with other chemicals.")
RIVIVA_FIRSTAID = [
    ("If swallowed", "Immediately call a POISON CENTER or doctor. Do NOT induce vomiting."),
    ("If on skin", "Wash with plenty of water."),
    ("If in eyes", "Rinse cautiously with water for several minutes. Remove contact lenses if easy to do. Continue rinsing."),
]
STD_FIRSTAID = [
    ("If in eyes", "Rinse with plenty of clean water for several minutes and seek medical attention."),
    ("If on skin", "Wash off with plenty of water."),
    ("If swallowed", "Do not induce vomiting. Seek medical attention and show this page or the label."),
]

# ---------- shared step sets ----------
S_GLAZER = dict(confirmed=True, steps=[
    ("Prepare the floor", "Clean the area thoroughly and let it dry. Protect walls, skirting and fixtures. Test on a small hidden area first."),
    ("Mix 5 : 1", "Combine 5 parts powder with 1 part clean water. Add the water gradually until you get a smooth, workable paste — too watery and the pad will not work it."),
    ("Apply ~50 g per 2 m²", "Spread the paste over the working section. Adjust the amount for porous or heavily worn stone."),
    ("Buff 5–7 minutes", "Use a low-speed floor machine with a suitable pad. Keep the area damp — never let the slurry dry; add a little water if it starts to dry out."),
    ("Extract and rinse", "Remove the slurry with a wet vac or extraction, rinse with clean water, then damp-mop until no residue remains."),
    ("Final buff", "Once the surface is dry, buff to bring up the final gloss."),
], tips=["Choose the right variant: T-MG1 for natural stone, T-MG2 for imported stone, T-MG3 for synthetic stone.",
         "Dried slurry wastes product and is hard to remove — work in sections you can finish while wet."])

S_LUSTRA = dict(confirmed=False, steps=[
    ("Prepare the surface", "The stone must be clean, dry and free of wax, sealers or other coatings so the product can react with the stone itself. Test on a small hidden area first."),
    ("Apply in sections", "Work one small section at a time. Apply evenly — do not flood the floor."),
    ("Machine polish", "Work the product with a floor machine and suitable pad until the gloss develops. The crystallizing reaction takes place in the calcium-based surface of the stone."),
    ("Finish", "Remove any residue and buff the section before moving to the next one."),
], tips=["For marble, terrazzo and other calcium-based stone only — not for granite.",
         "Choose the right variant: NATURA (T-LC1) natural stone, SYNTEC (T-LC2) synthetic stone, IMPORTA (T-LC3) imported stone."])

S_RUST = dict(confirmed=True, steps=[
    ("Protect and test", "Wear gloves and safety glasses. Test on a small hidden area first."),
    ("Apply directly", "Apply the product straight onto the stain. No mixing or dilution."),
    ("Let it dwell 3–10 minutes", "Allow 3 to 10 minutes depending on how heavy the staining is. The dwell time does the work."),
    ("Agitate gently", "Work the area lightly with a soft brush or non-abrasive pad. Do not scrub hard."),
    ("Rinse", "Rinse thoroughly with clean water and dry the area."),
    ("Repeat if needed", "For deep or old stains, repeat the treatment — repeat, don't apply more force."),
], tips=["Never use muriatic acid on stone: it may lift the stain but leaves permanent etching.",
         "Marble and granite need different treatments — VIREL VELIN (T-RR1) for marble, VELORA ATLAS (T-RR2) for granite."])

S_NOXLIP = dict(confirmed=True, steps=[
    ("Deep clean", "Remove all dirt, grease, wax and residue so the treatment reaches the stone. Let the surface dry."),
    ("Test patch", "Treat a small hidden area first and check the result."),
    ("Apply evenly", "Spread the product evenly with a mop, brush or applicator."),
    ("Wait 5–10 minutes", "Leave the product on the surface for 5 to 10 minutes."),
    ("Rinse", "Rinse thoroughly with clean water."),
    ("Dry fully", "Dry the area completely before reopening it to foot traffic."),
], tips=["Use the formula made for your surface: T-AS1 marble, T-AS2 granite, T-AS3 ceramic & porcelain tile.",
         "The treatment helps reduce slip risk; keep wet-floor signage and normal safety practice in place."])

S_LUMERA_DAILY = dict(confirmed=True, steps=[
    ("Dilute", "Mix the product with water in your mop bucket or auto-scrubber tank. Ask our technical team for the dilution suited to your floor and traffic."),
    ("Mop as usual", "Mop or run the auto-scrubber as part of your normal daily routine — no extra steps."),
    ("Rinse only when needed", "For light daily cleaning no rinse is needed. After heavy soiling, rinse with clean water."),
    ("Keep it consistent", "Results build up with regular use: it maintains gloss between restorations."),
], tips=["This is a maintenance product — it does not replace crystallization or restoration; it helps the result last longer."])

S_MACHINE_POLISH = dict(confirmed=False, steps=[
    ("Prepare", "Clean the surface and let it dry. Test on a small hidden area first."),
    ("Apply a small amount", "Apply the product to one working section at a time."),
    ("Polish", "Work it with a standard floor polishing machine (or a hand polisher for countertops and edges) and a suitable pad until the gloss develops."),
    ("Remove and buff", "Remove any residue with a clean cloth or damp mop and buff the dry surface."),
], tips=[])

S_HAND_POLISH = dict(confirmed=False, steps=[
    ("Prepare", "Clean the surface thoroughly and let it dry completely. Test on a small hidden area first."),
    ("Apply sparingly", "Apply a small amount to the surface or to a suitable pad."),
    ("Polish", "Work it evenly with a polishing machine or hand polisher and a suitable pad until the gloss develops."),
    ("Buff off", "Remove any residue and buff with a clean, dry microfiber cloth."),
], tips=[])

S_PASTE = dict(confirmed=False, steps=[
    ("Prepare", "Clean the surface and remove loose dirt. Test on a small hidden area first."),
    ("Apply", "Apply a small amount of paste to the working area or pad."),
    ("Machine polish", "Polish with a floor machine and suitable pad, working section by section until the gloss builds."),
    ("Clean up", "Remove residue with a damp mop or cloth and buff dry."),
], tips=[])

S_POWDER_CLEAN = dict(confirmed=False, steps=[
    ("Wet the surface", "Pre-wet the tile with clean water. Test on a small hidden area first."),
    ("Apply the powder", "Sprinkle the powder evenly over the soiled area."),
    ("Scrub", "Work it with a floor machine and pad, or a brush for small areas, concentrating on stained spots."),
    ("Rinse thoroughly", "Remove the slurry and rinse with clean water until no residue remains, then dry."),
], tips=[])

S_GREASE = dict(confirmed=False, steps=[
    ("Test first", "Wear gloves and eye protection. Test on a small hidden area."),
    ("Apply to the soiled area", "Apply the product directly onto the oil or grease."),
    ("Let it penetrate", "Give it time to break down the buildup before agitating."),
    ("Agitate and rinse", "Work with a soft brush or non-abrasive pad, then rinse with clean water and dry."),
    ("Repeat for heavy buildup", "Old or heavy deposits may need a second application."),
], tips=[])

S_CONSOLIDATE = dict(confirmed=False, steps=[
    ("Prepare", "The stone must be clean, dry and free of dust or loose material. Test on a small hidden area first."),
    ("Apply evenly", "Apply with a brush or applicator so the treatment can penetrate the weakened or porous areas."),
    ("Allow to cure", "Let the treatment cure fully before polishing, finishing or reopening the area."),
], tips=["Ask our technical team whether a second application is advised for very porous or deteriorated stone."])

S_RIVIVA = dict(confirmed=False, steps=[
    ("Prepare", "Remove loose crumbs and dust. Wear gloves and eye protection. Test on a small hidden area first."),
    ("Apply a little paste", "Take a small amount on a damp soft cloth or non-abrasive sponge."),
    ("Work gently", "Rub gently in small circular motions over marks and grime."),
    ("Wipe and buff", "Wipe off with a clean damp cloth, then buff dry with a microfiber cloth."),
], tips=[])

S_TECHNOGLUE = dict(confirmed=False, steps=[
    ("Prepare the repair area", "Joints, chips and cracks must be clean, dry and free of dust, grease and loose pieces."),
    ("Fill or bond", "Apply with a spatula, pressing the material fully into the joint, chip or crack, or onto the surfaces being bonded."),
    ("Shape before it sets", "Level and shape the repair while the material is still workable."),
    ("Cure and finish", "Allow it to cure fully, then trim, sand and polish flush with the surrounding stone."),
], tips=["Keep away from heat and open flame during use."])

S_LEGANTE = dict(confirmed=True, steps=[
    ("Prepare the joints", "Joints must be clean and dry. Part A (RESINA) and Part B (ATTIVA) must be used together."),
    ("Dispense", "Dispense the material evenly through the applicator nozzle."),
    ("Apply", "Apply directly onto the clean, dry joint or surface and tool it smooth."),
    ("Cure", "Allow the material to fully cure before exposure to water or use."),
], tips=[])

# ---------- products ----------
# fields: slug, code, name, sub (type line), tag (label tagline), size, mfg, exp, family, accent, photo, surfaces,
#         features, desc (list), form, extras (list of (label,value)), how, caution, firstaid, storage
P = []
def add(**k): P.append(k)

add(slug="t-mc1-5-kg", code="T-MC1", name="LUMERIS", sub="Marble Crystalline Polish", tag="Precision in Every Reflection.",
    size="5 kg", mfg="July 20, 2026", exp="July 20, 2028", family="polish", accent="#2747a3", photo=None,
    surfaces=["Marble"], features=["Enhanced reflective clarity", "Refined surface luster", "Consistent gloss development"],
    desc=["LUMERIS is a professional marble polishing compound developed to refine surface luster, enhance reflective clarity, and bring out the natural brilliance of marble.",
          "Formulated for precision polishing, it promotes a smooth, uniform finish with improved visual depth and definition."],
    form="Polishing compound", how=S_HAND_POLISH, caution=POLISH_CAUTION)

add(slug="t-nc1-500-ml", code="T-NC1", name="CLARIVA", sub="Nano Countertop Crystallizer", tag="Professional nano polishing & crystallization treatment for stone countertops.",
    size="500 ml", mfg="July 20, 2026", exp="July 20, 2028", family="polish", accent="#1f7a36", photo="t-nc1",
    surfaces=["Marble", "Granite", "Quartz", "Engineered stone"], features=["High-gloss finish", "Enhanced surface protection", "Water & stain resistance"],
    desc=["CLARIVA NANO COUNTERTOP CRYSTALLIZER is a professional nano polishing and crystallization treatment formulated to enhance the gloss, clarity, and appearance of polished stone countertops.",
          "Its specialized formula creates a smooth, high-gloss finish while helping improve resistance to water, stains, and everyday wear.",
          "Ideal for professional restoration, finishing, and maintenance of suitable natural and engineered stone countertops."],
    form="Liquid", how=S_HAND_POLISH, caution=POLISH_CAUTION)

add(slug="t-mp1-500-ml", code="T-MP1", name="ELARA", sub="Ultra High Gloss Professional Marble Polish", tag="For natural & porous stone surfaces — floors, walls & countertops.",
    size="500 ml", mfg="July 20, 2026", exp="July 20, 2028", family="polish", accent="#1d3366", photo="t-mp1",
    surfaces=["Marble", "Natural & porous stone"], features=["Mirror-like finish", "Fast gloss enhancement", "High-gloss finish"],
    desc=["ELARA ULTRA HIGH GLOSS MARBLE POLISH is a professional polishing treatment formulated to enhance the gloss, clarity, and reflective finish of polished marble surfaces.",
          "Its specialized formula helps restore brilliance to dull marble and produces a smooth, high-gloss appearance with enhanced surface reflection.",
          "Ideal for professional marble restoration and maintenance on floors, walls, countertops, and other polished marble surfaces."],
    form="Liquid", how=S_HAND_POLISH, caution=POLISH_CAUTION)

add(slug="t-sr1-500-ml", code="T-SR1", name="FORTERA", sub="Stone Reinforcement Treatment", tag="For professional stone strengthening & restoration.",
    size="500 ml", mfg="July 20, 2026", exp="July 20, 2028", family="repair", accent="#9e1d1d", photo="t-sr1",
    surfaces=["Natural stone", "Porous stone"], features=["Penetrating hardening", "Densifies stone structure", "Fast-curing treatment"],
    desc=["FORTERA STONE REINFORCEMENT TREATMENT is a professional penetrating treatment formulated to strengthen and consolidate weakened or porous stone surfaces.",
          "Its specialized formula penetrates into the stone structure to improve surface hardness and density while helping stabilize fragile and deteriorated areas.",
          "Ideal for professional stone restoration, repair, and surface preparation where additional stone consolidation is required."],
    form="Liquid", how=S_CONSOLIDATE, caution=POLISH_CAUTION)

add(slug="t-sg1-500-ml", code="T-SG1", name="VETRANA", sub="Professional Stone Glaze", tag="For marble, granite & engineered stone.",
    size="500 ml", mfg="July 20, 2026", exp="July 20, 2028", family="polish", accent="#c4441e", photo="t-sg1",
    surfaces=["Marble", "Granite", "Selected engineered stone"], features=["Enhances natural gloss", "Improves surface clarity", "Revives stone appearance"],
    desc=["VETRANA STONE GLAZE is a professional stone treatment formulated to enhance the natural gloss, clarity, and appearance of stone surfaces.",
          "Its specialized formula helps revive dull-looking surfaces and creates a smoother, more refined finish while enhancing the natural character of the stone.",
          "Ideal for professional stone restoration and maintenance. Suitable for marble, granite, and selected engineered stone surfaces."],
    form="Liquid", how=S_HAND_POLISH, caution=POLISH_CAUTION)

add(slug="t-sc1-1-kg", code="T-SC1", name="VELORIN", sub="Stone Crystal Maintenance Paste", tag="Shine · Protect · Maintain",
    size="1 kg", mfg="October 20, 2026", exp="October 20, 2028", family="paste", accent="#d9822b", photo="t-sc1",
    surfaces=["Marble", "Granite", "Ceramic tile", "Engineered stone"], features=["Water repellency", "Wear resistance", "Micro-scratch refining", "Enhanced luster"],
    desc=["Professional-grade nano-silica crystal maintenance paste formulated for marble, granite, ceramic tile, and engineered stone.",
          "Helps restore surface clarity and luster while providing added resistance against wear, water, and light surface marks. Designed for professional polishing, protection, and maintenance."],
    form="Nano-silica paste", extras=[("Storage", "Store above −8 °C"), ("Shelf life", "2 years unopened")],
    how=S_PASTE, caution=PASTE_CAUTION)

add(slug="t-sc2-1-kg", code="T-SC2", name="VALERON", sub="Special Stone Crystallizing Treatment", tag="Polish · Repair · Protect",
    size="1 kg", mfg="October 20, 2026", exp="October 20, 2028", family="paste", accent="#6e3b2b", photo="t-sc2",
    surfaces=["Natural stone", "Ceramic tile", "Engineered stone", "Ariston White", "Jazz White", "Wood-grain stone"],
    features=["Polishes on damp surfaces", "Scratch repair", "Brilliant gloss", "No-burn formula"],
    desc=["Nano-silica, aluminum hydroxide, and sodium stearate formulation with a pH of 1–2.",
          "Specially developed for natural stone, ceramic tile, and engineered stone — particularly hard-to-polish surfaces such as Ariston White, Jazz White, and wood-grain stone.",
          "Helps enhance surface gloss, repair scratches, and can be polished on damp stone surfaces without burning the stone."],
    form="Crystallizing paste", extras=[("pH", "1–2"), ("Key ingredients", "Nano-silica, aluminum hydroxide, sodium stearate"), ("Storage", "Store above −8 °C"), ("Shelf life", "2 years unopened")],
    how=S_PASTE, caution=PASTE_CAUTION)

add(slug="t-sc3-1-kg", code="T-SC3", name="LUVARON", sub="Nano Silica Stone & Tile Crystallizing Treatment", tag="Repair · Seal · Shine",
    size="1 kg", mfg="October 20, 2026", exp="October 20, 2028", family="paste", accent="#1f2d57", photo="t-sc3",
    surfaces=["Granite", "Ceramic & vitrified tile", "Quartz stone", "Microcrystalline stone", "Terrazzo", "Cement"],
    features=["Stain & oil resistance", "High-gloss finish", "Anti-slip surface", "Scratch & pore repair"],
    desc=["Wax-free nano-silica crystallizing paste with a pH of 2–3, enriched with fluorosilicone.",
          "Specially formulated for silicate-based surfaces such as granite, ceramic and vitrified tile, quartz stone, microcrystalline stone, terrazzo, and cement.",
          "Helps repair fine scratches, cracks, and surface pores while building a dense, high-gloss finish that resists water, stains, and oil."],
    form="Wax-free crystallizing paste", extras=[("pH", "2–3"), ("Key ingredients", "Nano-silica, fluorosilicone"), ("Storage", "Store above −8 °C"), ("Shelf life", "2 years unopened")],
    how=S_PASTE, caution=PASTE_CAUTION)

add(slug="t-cg1-1-kg", code="T-CG1", name="AVELOR", sub="Professional Ceramic Tile Grinding & Cleansing Powder", tag="Deep Clean · Refine · Renew",
    size="1 kg", mfg="October 20, 2026", exp="October 20, 2028", family="clean", accent="#a3182b", photo="t-cg1",
    surfaces=["Ceramic tile"], features=["Deep cleans", "Stain removal", "Surface restoration", "Smoother finish"],
    desc=["Professional-grade ceramic tile grinding and deep-cleaning powder formulated with fine abrasives and cleaning agents to remove stubborn dirt, grease, stains, and surface buildup.",
          "Helps restore the tile’s clean, smooth, and refreshed appearance."],
    form="Abrasive cleaning powder", extras=[("Storage", "Cool, dry place; keep container tightly sealed")],
    how=S_POWDER_CLEAN, caution=PASTE_CAUTION)

for code, var, acc, photo, slug in [("T-MG1", "Natural Stone", "#d6262c", "t-mg1", "t-mg1-1-kilo"),
                                     ("T-MG2", "Imported Stone", "#d9a20f", "t-mg2", "t-mg2-1-kg"),
                                     ("T-MG3", "Synthetic Stone", "#e2702a", "t-mg3", "t-mg3-1-kg")]:
    add(slug=slug, code=code, name=f"MARBLE GLAZER {code}", sub=f"Powder Crystallizer — {var}", tag="Stonecare & Restoration Experts",
        size="1 kg", mfg="October 20, 2026", exp="October 20, 2028", family="glazer", accent=acc, photo=photo,
        surfaces=[f"Marble — {var.lower()}"], features=["Enhances density & brightness", "Non-slip formula", "Economical daily use", "Professional use"],
        desc=[f"Marble Glazer {code} Powder Crystallizer ({var.lower()}) is a professional-grade powder crystallization and restorative polishing treatment specially formulated to revive dull, worn, and uneven marble surfaces and produce an exceptionally smooth, brilliant, high-gloss finish.",
              "Its specialized formulation combines reactive crystallizing agents with fine polishing abrasives that work with the calcium-based minerals in marble during mechanical polishing.",
              "The process refines minor surface irregularities and transforms a dull marble finish into a harder, smoother, highly polished crystalline surface."],
        form="Powder", extras=[("Mixing ratio", "5 parts powder : 1 part water"), ("Coverage", "≈ 50 g per 2 m²"), ("Machine", "Low-speed floor machine, 5–7 min buffing")],
        how=S_GLAZER, caution=STD_CAUTION)

for code, nm, var, acc, photo, slug, mfg, exp in [
        ("T-LC1", "NATURA", "Natural Stone", "#1f3b2c", "t-lc1", "t-lc1-5-liters", "October 20, 2025", "October 20, 2027"),
        ("T-LC2", "SYNTEC", "Synthetic Stone", "#1e2348", "t-lc2", "t-lc2-5-liters", "October 20, 2026", "October 20, 2028"),
        ("T-LC3", "IMPORTA", "Imported Stone", "#4a3528", "t-lc3", "t-lc3-5-liters", "October 20, 2025", "October 20, 2027")]:
    add(slug=slug, code=code, name=f"LUSTRA {nm}", sub=f"Liquid Marble Crystallizer — {var}", tag="Durable wet-look shine.",
        size="5 liters", mfg=mfg, exp=exp, family="lustra", accent=acc, photo=photo,
        surfaces=["Marble", "Terrazzo", "Calcium-based stone"], features=["Durable wet-look shine", "Helps reduce the look of fine scratches", "Crystallizing action", "Professional use"],
        desc=[f"LUSTRA {nm} Liquid Crystallizer is a professional-grade crystallization treatment specially formulated to restore, enhance, and maintain the natural brilliance of marble, terrazzo, and other calcium-based stone surfaces.",
              "Its reactive crystallization formula interacts with the calcium carbonate in the stone surface to create a harder, smoother, and highly polished finish. It helps minimize the appearance of light surface scratches and dullness while producing an immediate high-quality gloss with a rich, gleaming wet-look appearance.",
              f"Designed for professional restoration and regular maintenance, LUSTRA {nm} delivers a durable, brilliant shine that is easier to maintain — ideal for hotels, malls, offices, residences, commercial buildings, and other high-traffic areas."],
        form="Liquid", how=S_LUSTRA, caution=STD_CAUTION)

add(slug="t-rr1-500-g", code="T-RR1", name="VIREL VELIN", sub="Professional Rust Stain Remover — Marble", tag="Neutral formula · Gloss-safe care.",
    size="500 g", mfg=None, exp=None, family="stain", accent="#b07a2a", photo="t-rr1",
    surfaces=["Marble"], features=["Neutral formula", "Gloss-safe care", "Removes rust stains"],
    desc=["VIREL VELIN is a specialized professional treatment formulated for the deep removal of rust and oxidation-related stains from natural marble surfaces.",
          "Its controlled deep-cleaning action penetrates stubborn discoloration caused by rust, iron deposits, yellowing and other mineral-related staining while being specifically designed for use on marble. When properly applied, it effectively lifts deeply embedded contamination while helping minimize unnecessary damage to the stone surface.",
          "Ideal for professional stone restoration and corrective maintenance, VIREL VELIN provides a powerful solution for restoring cleaner, brighter and more naturally beautiful marble surfaces."],
    form=None, extras=[("Dwell time", "3–10 minutes, depending on severity")], how=S_RUST, caution=STD_CAUTION)

add(slug="t-rr2-500-g", code="T-RR2", name="VELORA ATLAS", sub="Professional Rust Stain Remover — Granite", tag="Deep stain treatment for granite.",
    size="500 g", mfg=None, exp=None, family="stain", accent="#1f2f57", photo="t-rr2",
    surfaces=["Granite", "Natural stone"], features=["Rust stain treatment", "Deep stain treatment", "Granite surface care", "Professional stone care"],
    desc=["VELORA ATLAS is a high-performance treatment specially formulated to remove rust and oxidation-related stains from granite and other natural stone surfaces.",
          "Its advanced formula penetrates and lifts stubborn rust stains, restoring the stone’s natural color and beauty without damaging the surface.",
          "Designed for professional and regular use, it effectively removes rust caused by metal furniture, planters, fixtures, and other sources, bringing back the clean and elegant appearance of granite."],
    form=None, extras=[("Dwell time", "3–10 minutes, depending on severity")], how=S_RUST, caution=STD_CAUTION)

add(slug="t-go1-500-g", code="T-GO1", name="GREVA PRIMA", sub="Stone Heavy-Duty Grease & Oil Remover", tag="For all stone surfaces.",
    size="500 g", mfg=None, exp=None, family="stain", accent="#3f3029", photo="t-go1",
    surfaces=["Granite", "Stone surfaces"], features=["Breaks down oil stains", "Removes grease residue", "Safe on surfaces", "Professional grade"],
    desc=["GREVA PRIMA is a powerful oil and grease treatment designed to penetrate and dissolve stubborn oil, grease, and dirt on granite surfaces.",
          "It cuts through heavy buildup without dulling the stone, leaving a clean, residue-free finish — built for the demanding granite areas of five-star hotels, from lobbies to poolside stone."],
    form=None, how=S_GREASE, caution=STD_CAUTION)

for code, var, surf, acc, photo, slug in [
        ("T-AS1", "Marble", "Marble & calcium-based stone", "#c08a10", "t-as1", "t-as1-1-liter"),
        ("T-AS2", "Granite", "Granite & hard stone", "#3b3f45", "t-as2", "t-as2-1-liter"),
        ("T-AS3", "Tile", "Ceramic & porcelain tile", "#1a3461", "t-as3", "t-as3-1-liter")]:
    add(slug=slug, code=code, name="NO X-LIP", sub=f"Anti-Slip Treatment — for {var}", tag=f"For {surf.lower()} surfaces.",
        size="1 liter", mfg="October 20, 2026", exp="October 20, 2028", family="noxlip", accent=acc, photo=photo,
        surfaces=[surf], features=["Improves wet grip", "Anti-slip treatment", "Surface-specific formula", "Professional use"],
        desc=[f"NO X-LIP for {var.lower()} treatment is a professional treatment designed to increase the slip resistance of {surf.lower()} surfaces without changing their natural appearance.",
              "It provides a safer walking surface, especially in wet areas — lobbies, pool decks, bathrooms, kitchens and entrances."],
        form="Liquid", extras=[("Dwell time", "5–10 minutes, then rinse")], how=S_NOXLIP, caution=STD_CAUTION)

for size, slug, photo in [("1 kg", "t-dp1-1-kg", "t-dp1"), ("3.5 kg", "t-dp1-3.5-kg", "t-dp1")]:
    add(slug=slug, code="T-DP1", name="CLARION AURA", sub="Tile Decontamination Powder", tag="Professional cleaning for tile dirt, grease and stains.",
        size=size, mfg="October 20, 2026", exp="October 20, 2028", family="clean", accent="#2e8a3f", photo=photo,
        surfaces=["Ceramic tile", "Porcelain tile"], features=["Dirt buildup removal", "Grease decontamination", "Surface stain care", "Professional use"],
        desc=["A professional-grade decontamination powder for tile. Specially formulated to loosen and remove stubborn dirt, grease buildup, and surface stains, it restores a cleaner, fresher, and brighter finish without damaging the surface or dulling its tone.",
              "Ideal for the pale tiled floors, kitchens, and wet areas of five-star hotels."],
        form="Powder", how=S_POWDER_CLEAN, caution=STD_CAUTION)

for code, nm, sub, surf, acc, photo, slug, size in [
        ("T-CC1", "LUMERA MEDIO", "Marble Crystallizer and Conditioner", ["Marble", "Calcium-based stone"], "#b5652a", "t-cc1", "t-cc1-1-kg", "1 kg"),
        ("T-CC1", "LUMERA MEDIO", "Marble Crystallizer and Conditioner", ["Marble", "Calcium-based stone"], "#b5652a", "t-cc1", "t-cc1-5-kg", "5 kg"),
        ("T-CC2", "LUMERA NOCTE", "Granite Crystallizer and Conditioner", ["Granite", "Hard stone"], "#1f3b2e", "t-cc2", "t-cc2-1-kg", "1 kg"),
        ("T-CC2", "LUMERA NOCTE", "Granite Crystallizer and Conditioner", ["Granite", "Hard stone"], "#1f3b2e", "t-cc2", "t-cc2-5-kg", "5 kg")]:
    stone = " and ".join(s.lower() for s in surf)
    add(slug=slug, code=code, name=nm, sub=sub, tag=f"For {stone} surfaces.",
        size=size, mfg="October 20, 2026", exp="October 20, 2028", family="lumera", accent=acc, photo=photo,
        surfaces=surf, features=["Gloss enhancement", "Surface polishing", f"{surf[0]} care", "Professional use only"],
        desc=[f"{nm} is a professional daily care product that cleans, conditions, and enhances the natural beauty of {stone} surfaces. It helps maintain the shine and extends the life of treated floors.",
              "Its advanced formula gently cleans while conditioning the stone, helping to restore natural luster and smoothness with regular use.",
              "Designed for daily maintenance, it keeps stone surfaces looking their best and more resistant to wear, dullness, and everyday foot traffic."],
        form=None, how=S_LUMERA_DAILY, caution=STD_CAUTION)

add(slug="t-cc3-1-kg", code="T-CC3", name="DENSORA MILA", sub="Tile Crystallizer and Conditioner", tag="For ceramic tile and synthetic stone.",
    size="1 kg", mfg="October 20, 2026", exp="October 20, 2028", family="lumera", accent="#a3264f", photo="t-cc3",
    surfaces=["Ceramic tile", "Synthetic stone"], features=["High-gloss finish", "Anti-slip care", "Wear resistant", "Scratch repair aid"],
    desc=["DENSORA MILA is a professional daily care product that cleans, conditions, and enhances the natural beauty of ceramic tile and synthetic stone surfaces. It helps maintain the shine and extends the life of treated floors.",
          "Its advanced formula gently cleans while conditioning the surface, helping to restore natural luster and smoothness with regular use.",
          "Designed for daily maintenance, it keeps surfaces looking their best and more resistant to wear, dullness, and everyday foot traffic."],
    form=None, how=S_LUMERA_DAILY, caution=STD_CAUTION)

add(slug="t-cc4-1-kg", code="T-CC4", name="LUMERA CLARO", sub="Surface Crystallizer and Conditioner", tag="For ceramic tile and synthetic stone.",
    size="1 kg", mfg="October 20, 2026", exp="October 20, 2028", family="lumera", accent="#a89a22", photo=None,
    surfaces=["Ceramic tile", "Synthetic stone"], features=["Gloss enhancement", "Surface polishing", "Surface restoration", "Professional use only"],
    desc=["LUMERA CLARO is a professional polishing and restoring compound specially formulated to restore surface gloss and enhance the appearance of ceramic tiles and synthetic stone.",
          "Helps improve surface shine, reduce the appearance of dullness, and restore a smooth, polished finish. Designed for professional floor maintenance and restoration using standard floor polishing machines."],
    form="Polishing compound", how=S_MACHINE_POLISH,
    caution="Wear protective gloves and eye protection. Avoid contact with skin and eyes. Do not mix with other chemicals. Test on a small, inconspicuous area before application. Keep out of reach of children.")

add(slug="t-sa1-1-kg", code="T-SA1", name="TECHNOGLUE", sub="Stone Adhesive & Repair Filler", tag="For bonding · filling · stone repair.",
    size="1 kg", mfg="October 20, 2026", exp="October 20, 2028", family="repair", accent="#4a4a4a", photo=None,
    surfaces=["Marble", "Granite", "Ceramic tile", "Natural stone", "Engineered stone"],
    features=["Strong stone bond", "Filling & repair capability", "Ideal for edge & joint repair", "Smooth workable finish"],
    desc=["TECHNOGLUE is a professional stone adhesive and repair filler formulated for bonding, filling, and surface repair on marble, granite, ceramic tile, natural stone, and engineered stone surfaces.",
          "It helps repair joints, chips, cracks, edges, and damaged areas while providing reliable adhesion and a smooth workable finish."],
    form="Adhesive & repair filler", how=S_TECHNOGLUE,
    caution="Use in a well-ventilated area. Wear gloves and eye protection during application. Avoid contact with skin and eyes. Keep away from heat and open flame. Keep container tightly closed when not in use. Keep out of reach of children.")

add(slug="t-tr1-400-ml", code="T-TR1", name="LEGANTE", sub="Premium Tile Restore Kit", tag="Premium bonding solution — engineered for excellence.",
    size="400 ml", mfg="October 20, 2026", exp="October 20, 2028", family="repair", accent="#111111", photo=None,
    surfaces=["Floor tiles", "Wall tiles", "Stone", "Porcelain"],
    features=["Fast & stable curing", "Enhanced adhesion", "Strength & flexibility", "Water & moisture resistant", "Chemical resistant", "Durable finish"],
    desc=["The LEGANTE Premium Tile Restore Kit is a two-component, high-performance epoxy grout designed for filling and sealing joints between tiles, stone, porcelain, and other surfaces.",
          "It provides excellent adhesion, chemical resistance, waterproofing, and long-lasting durability. Its non-porous surface resists stains, mold, and mildew, making it ideal for both residential and commercial applications.",
          "Part A (RESINA — epoxy resin component) and Part B (ATTIVA — curing activator component) must be used together."],
    form="Two-component epoxy grout", extras=[("Components", "Part A RESINA + Part B ATTIVA")], how=S_LEGANTE,
    caution="Use in a well-ventilated area. Wear suitable protective gloves and eye protection during application. Avoid contact with skin and eyes. Keep away from heat and ignition sources. Keep container tightly closed when not in use. Keep out of reach of children.")

for code, nm, sub, surf, acc, slug, desc, feats in [
        ("T-PP1", "RIVIVA MARBLE FORMULA", "Marble Crystallizer and Conditioner", ["Polished marble", "Honed marble"], "#e2702a", "t-pp1-145-g",
         ["A mild deep-cleaning paste made exclusively for polished and honed marble.", "It gently lifts embedded dirt, grime, water marks, and surface stains — all without etching or dulling your marble’s natural polish. Safe enough for delicate stone, effective enough for everyday buildup."],
         ["Non-etching formula", "Gentle yet effective", "Preserves polish"]),
        ("T-PP2", "RIVIVA GRANITE FORMULA", "Stone Crystallizer and Conditioner", ["Granite countertops"], "#2747a3", "t-pp2-145-g",
         ["A specially crafted paste for granite surfaces that removes scuff marks, soap scum, and daily grime with ease.", "Restores your countertops to their original shine and depth of color, keeping natural granite looking pristine wash after wash."],
         ["Non-etching formula", "Removes tough grime", "Enhances color depth"]),
        ("T-PP3", "RIVIVA SYNTHETIC COUNTERTOP", "Stone Crystallizer and Conditioner", ["Synthetic countertops", "Engineered surfaces"], "#c8202c", "t-pp3-145-g",
         ["A purpose-built paste for synthetic and engineered surfaces.", "Cuts through scuff marks, soap scum, and everyday grime to bring your countertop back to its original, immaculate finish — no harsh residue, no dulling."],
         ["Streak-free finish", "Safe on synthetics", "Restores luster"])]:
    add(slug=slug, code=code, name=nm, sub=sub, tag="Professional dirt, grease & surface stain treatment.",
        size="145 g", mfg="October 20, 2026", exp="October 20, 2028", family="riviva", accent=acc, photo=None,
        surfaces=surf, features=feats, desc=desc, form="Cleaning paste", how=S_RIVIVA, caution=RIVIVA_CAUTION,
        firstaid=RIVIVA_FIRSTAID, storage="Store in a well-ventilated place, tightly closed. Dispose of contents/container per local regulations.")

FAMILIES = {
    "glazer": ("Powder Crystallization", "Marble Glazer"),
    "lustra": ("Liquid Crystallization", "Lustra"),
    "polish": ("Polishing & Gloss", "Polishes and glazes"),
    "paste": ("Nano Crystal Pastes", "Crystallizing pastes"),
    "lumera": ("Daily Care & Conditioning", "Crystallizer-conditioners"),
    "stain": ("Rust, Oil & Stain Removal", "Stain treatments"),
    "clean": ("Deep Cleaning", "Tile cleaning powders"),
    "noxlip": ("Anti-Slip Treatment", "NO X-LIP"),
    "repair": ("Repair & Reinforcement", "Repair products"),
    "riviva": ("Countertop Care", "Riviva pastes"),
}
FAMILY_SCENE = {"glazer": "glazer-trio", "lustra": "lustra-trio", "noxlip": "noxlip-trio", "lumera": "tubs",
                "paste": "jars", "polish": "bottles", "stain": "rust-trio", "clean": "tubs", "repair": "worker-machine", "riviva": "lobby"}
