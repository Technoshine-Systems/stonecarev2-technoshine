"""Builds Database/knowledge.json from the product data in Database/product_data.py.

Run after the product data changes:   python3 Database/build_knowledge.py
Then restart the server (it syncs knowledge.json into the database on start).

Every product answer is taken from the label/page text. Nothing here invents numbers, prices or claims.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
from product_data import FAMILIES, P  # noqa: E402  (same folder)

EMAIL = "contactus@technoshineph.com"
SITE = "https://www.technoshineph.com"
ADDRESS = "Unit 110, Union Square Condominium, 15th Ave., Cubao, Quezon City"
FALLBACK_RATE_NOTE = (
    "Exact dilution, coverage and machine settings depend on the stone and its condition, "
    f"so please contact our technical team at {EMAIL} for the procedure that suits your project."
)

FAMILY_WORDS = {
    "glazer": "shine gloss crystallize crystallization restore powder floor",
    "lustra": "shine gloss crystallize crystallization liquid floor terrazzo",
    "polish": "polish polishing shine gloss glaze",
    "paste": "paste nano crystal maintenance crystallizing treatment",
    "lumera": "daily care maintenance mop conditioner conditioning cleaning",
    "stain": "stain rust oil grease remove removal remover",
    "clean": "clean cleaning decontamination dirt grease tile powder",
    "noxlip": "slip anti-slip slippery wet grip safety floor",
    "repair": "repair adhesive glue grout crack chip bond filler epoxy joint",
    "riviva": "countertop kitchen paste scuff soap scum cleaning",
}

SURFACES = {
    "marble": ("Marble", "marble calcium limestone terrazzo", lambda t: "marble" in t or "calcium" in t),
    "granite": ("Granite", "granite hard stone", lambda t: "granite" in t or "hard stone" in t),
    "tile": ("Ceramic & porcelain tile", "ceramic porcelain tile tiles vitrified", lambda t: "tile" in t or "porcelain" in t or "ceramic" in t),
    "synthetic": ("Synthetic & engineered stone", "synthetic engineered quartz artificial stone", lambda t: "synthetic" in t or "engineered" in t or "quartz" in t),
    "countertop": ("Countertops", "countertop countertops kitchen counter", lambda t: "countertop" in t),
}


def uniq_products():
    seen, out = set(), []
    for p in P:
        k = (p["code"], p["name"])
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out


def sizes_of(p):
    return ", ".join(q["size"] for q in P if (q["code"], q["name"]) == (p["code"], p["name"]))


def link_of(p):
    return f"{SITE}/product/help/{p['slug']}"


def entry(slug, category, title, keywords, answer, link=None):
    return {"id": slug, "category": category, "title": title, "keywords": keywords, "answer": answer, "link": link}


def build():
    E = []
    prods = uniq_products()

    # ---- company ----
    E.append(entry(
        "about", "general", "About Technoshine",
        "about company who what do does technoshine background profile expertise history stonecare restoration experts 1993 manufacturer",
        "Technoshine are Stonecare & Restoration Experts, restoring prestige since 1993. We formulate and manufacture "
        "professional stonecare products for marble, granite, tile and engineered stone: crystallizers, polishes, "
        "stain and rust removers, anti-slip treatment, deep cleaners, repair products and countertop care. "
        f"We are based at {ADDRESS}. Website: {SITE.replace('https://', '')}.",
        SITE + "/"))
    E.append(entry(
        "contact", "contact", "Contact Technoshine",
        "contact reach call email address location office talk human representative team technical support where find",
        f"You can reach Technoshine by email at {EMAIL}. We are at {ADDRESS}, "
        f"and our website is {SITE.replace('https://', '')}. I can also pass your message to the team right here, "
        "just choose \"Talk to our team\".",
        f"mailto:{EMAIL}"))
    E.append(entry(
        "quotation", "quotation", "How to get a quotation",
        "quotation quote price pricing cost estimate how much rate proposal buy order purchase supply bulk",
        "To get a quotation, tell us which product or code you need (for example T-MG1), the quantity or size, and a "
        f"little about your surface or project. Our team will reply by email, or you can write to {EMAIL} directly. "
        "I can collect your details for you now.",
        None))
    E.append(entry(
        "portfolio", "portfolio", "Projects and Portfolio",
        "projects portfolio previous past work examples photos case studies clients samples references hotel lobby",
        "I don't have a list of completed projects to share here. Our team can tell you about relevant past work for your "
        f"type of stone or space. Email {EMAIL} or choose \"Talk to our team\" and we'll get back to you.",
        f"mailto:{EMAIL}"))
    E.append(entry(
        "authenticity", "faq", "Is my product genuine? Authenticity check",
        "genuine authentic authenticity fake counterfeit verify verification original real qr code scan check label seal "
        "report suspicious",
        "Scan the QR code on your container. A genuine code opens technoshineph.com/product/help/<product>, so check the "
        "address bar. Then check that the product code, name and net content match the page, that the label design and the "
        "gold \"Formulated & Manufactured by Technoshine\" seal match the reference image, that the Mfg. and Expiry dates "
        "are printed, and that the container is sealed and undamaged. If anything doesn't match, don't use the product "
        f"and report it to {EMAIL}.",
        SITE + "/"))
    E.append(entry(
        "safety_general", "faq", "General safety and handling",
        "safety safe caution warning gloves eye protection ppe handling test patch hidden area professional use children mix "
        "chemicals storage",
        "Our products are for professional use. Always wear gloves and eye protection, avoid contact with skin and eyes, "
        "do not mix with other chemicals, test on a small hidden area first, and keep out of reach of children. Always read "
        "the product label. Ask me about a specific product for its own caution, first aid and storage details.",
        None))

    # ---- overview of all products and families ----
    fam_lines, fam_entries = [], []
    for fam, (title, _) in FAMILIES.items():
        items = [p for p in prods if p["family"] == fam]
        if not items:
            continue
        lines = "; ".join(f"{p['name']} ({p['code']}, {p['sub']})" for p in items)
        fam_lines.append(f"{title}: {', '.join(dict.fromkeys(p['name'] for p in items))}")
        pnames = " ".join(p["name"].lower() for p in items) + " " + " ".join(p["code"].lower() for p in items)
        fam_entries.append(entry(
            f"family_{fam}", "products", title,
            f"{title.lower()} {FAMILY_WORDS.get(fam, '')} {pnames} category range type",
            f"{title}: {lines}. Ask me about any of them for details, surfaces and how to use.",
            SITE + "/"))
    E.append(entry(
        "services_overview", "products", "Our Products",
        "products product offer offers provide available list range catalog what sell services",
        f"Technoshine offers professional stonecare products in {len(fam_lines)} groups. "
        + " | ".join(fam_lines) + ". Tell me your stone type and goal and I'll point you to the right one.",
        SITE + "/"))
    E.append(entry(
        "recommendation", "products", "Which product is right for my project?",
        "recommend recommendation suggest suitable which best right fit project need help choose advice surface goal "
        "problem solution",
        "To recommend the right product I need two things: your surface (marble, granite, ceramic or porcelain tile, "
        "synthetic or engineered stone, countertop) and your goal (restore shine, daily care, remove stains or rust, "
        "remove oil or grease, anti-slip, deep cleaning, or repair). Tell me those and I'll suggest products.",
        SITE + "/"))
    E += fam_entries

    # ---- by surface ----
    for key, (label, words, test) in SURFACES.items():
        hits = [p for p in prods if test(" ".join(p["surfaces"]).lower() + " " + p["sub"].lower())]
        if not hits:
            continue
        listing = "; ".join(f"{p['name']} ({p['code']}) {p['sub']}" for p in hits)
        E.append(entry(
            f"surface_{key}", "products", f"Products for {label.lower()}",
            f"{words} recommend suggest suitable which best product use for on surface",
            f"Products suitable for {label.lower()}: {listing}. Tell me your goal (shine, stain removal, anti-slip, cleaning, "
            "repair) to narrow it down.",
            SITE + "/"))

    # ---- per product: overview + how to use / safety ----
    for p in P:
        fam_title = FAMILIES[p["family"]][0]
        name, code = p["name"], p["code"]
        label = name if code in name else f"{name} {code}"
        sz = sizes_of(p) if p is next(q for q in P if (q["code"], q["name"]) == (code, name)) else p["size"]
        base_kw = (f"{name.lower()} {code.lower()} {p['sub'].lower()} {' '.join(s.lower() for s in p['surfaces'])} "
                   f"{fam_title.lower()} {p.get('form') or ''}")
        features = ", ".join(p["features"])
        overview = (f"{label} ({p['size']}) — {p['sub']}. {p['desc'][0]} "
                    f"Suitable for: {', '.join(p['surfaces'])}. Benefits: {features}.")
        if p.get("mfg"):
            overview += f" Current label batch: Mfg. {p['mfg']}, Expiry {p['exp']}."
        E.append(entry(p["slug"], "products", f"{label} {p['size']}",
                       f"{base_kw} {features.lower()} {' '.join(p['desc']).lower()} product details overview what is "
                       f"{FAMILY_WORDS.get(p['family'], '')}",
                       overview, link_of(p)))

        how = p["how"]
        steps = "\n".join(f"{i}. {t}: {d}" for i, (t, d) in enumerate(how["steps"], 1))
        parts = [f"How to use {label}:\n{steps}"]
        if how.get("tips"):
            parts.append("Tips: " + " ".join(how["tips"]))
        if not how["confirmed"]:
            parts.append(FALLBACK_RATE_NOTE)
        caution = p["caution"].replace("DANGER — ", "DANGER: ")
        parts.append("Caution: " + caution)
        E.append(entry(p["slug"] + "-use", "products", f"How to use {label} safely",
                       f"{base_kw} use apply application steps procedure instructions guide dilution mix dwell time "
                       "safe safety caution warning first aid precaution storage hazard handling",
                       "\n".join(parts), link_of(p) + "#how-to-use"))

    return {
        "company": {"name": "Technoshine", "email": EMAIL, "website": SITE, "address": ADDRESS},
        "entries": E,
        "suggested_questions": [
            {"label": "Our Products", "text": "What products does Technoshine offer?"},
            {"label": "Which Product Fits?", "text": "Which product is suitable for my project?"},
            {"label": "Verify Authenticity", "text": "How can I check if my product is genuine?"},
            {"label": "Request a Quotation", "text": "How can I get a quotation?"},
            {"label": "Contact Us", "text": "How can I reach Technoshine?"},
        ],
    }


if __name__ == "__main__":
    data = build()
    (HERE / "knowledge.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(data['entries'])} knowledge entries written to Database/knowledge.json")
