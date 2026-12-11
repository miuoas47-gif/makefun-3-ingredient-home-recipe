#!/usr/bin/env python3
"""The 3-Ingredient Home Recipe That Tastes Expensive.

A deterministic recipe engine. It holds a small catalogue of genuine
three-ingredient recipes, scores each one on fixed criteria (cost,
technique payoff, and how expensive the finished dish tastes), picks the
winner deterministically, and renders it as Markdown.

Entrypoint: run with no arguments. Writes ``recipe.md`` into the output
directory named by the ``MAKEFUN_OUTPUT_DIR`` environment variable
(``/output`` by default, as the grader provides). Exits 0. The output is
byte-identical on every run: no clock, no randomness, no network, no
unordered iteration.
"""

import os
import sys

# ---------------------------------------------------------------------------
# Catalogue: every recipe has exactly three ingredients.
# ---------------------------------------------------------------------------

RECIPES = [
    {
        "name": "Cacio e Pepe",
        "tagline": "Rome's three-ingredient pasta that restaurants charge $28 for.",
        "servings": 2,
        "time_minutes": 20,
        "cost_usd": 4.50,
        "ingredients": [
            ("Spaghetti", "200 g", "bronze-die if you can find it; its rough surface grips the sauce"),
            ("Pecorino Romano", "80 g, finely grated", "the real thing, not a pre-grated blend; it is the whole sauce"),
            ("Black peppercorns", "2 tsp, coarsely cracked", "toasted in the pan until fragrant; this is the seasoning and the spice"),
        ],
        "method": [
            "Bring a large pot of water to a boil and salt it lightly -- less than usual, because the pecorino is salty and the starchy pasta water is the sauce.",
            "Toast the cracked pepper in a dry, wide skillet over medium heat for 60 seconds, until it smells warm and sharp. Take the pan off the heat.",
            "Cook the spaghetti in the boiling water until 2 minutes short of the packet time. Before draining, scoop out 250 ml of the cloudy pasta water.",
            "Tip the pasta into the pepper pan with 120 ml of the hot pasta water. Toss over medium heat for 1 minute so the starch starts to thicken the liquid.",
            "Take the pan off the heat entirely and wait 30 seconds -- this is the step that keeps the cheese from clumping. Shower in the pecorino a handful at a time, tossing vigorously, adding splashes of pasta water until a glossy, clinging cream forms.",
            "Twist into warm bowls, finish with an extra crack of pepper and a little more pecorino. Serve at once.",
        ],
        "why_expensive": [
            "The sauce is an emulsion, not a pour: starchy pasta water plus pecorino, built off the heat, turns three pantry items into something silky that coats every strand.",
            "Toasting the pepper blooms its volatile oils, so the dish tastes seasoned from the inside rather than sprinkled on top.",
            "Pecorino Romano is sharp, salty and sheepy -- one small wedge carries the flavour work that a dozen ingredients usually do.",
        ],
        "pitfalls": [
            "Never add the cheese over direct heat: pecorino seizes into strings above about 65 C. Off the heat, always.",
            "Do not drain the pasta water away -- without its starch there is no sauce, only wet cheese.",
            "Grate the cheese fine and fresh; pre-grated pecorino is coated in anti-caking starch and will not melt smooth.",
        ],
        "scores": {"cost": 9, "technique_payoff": 10, "expensive_taste": 10},
    },
    {
        "name": "Garlic Butter Shrimp",
        "tagline": "A bistro starter built from a pan, a knob of butter and a head of garlic.",
        "servings": 2,
        "time_minutes": 15,
        "cost_usd": 9.00,
        "ingredients": [
            ("Large shrimp, peeled", "400 g", "pat them very dry so they sear instead of steam"),
            ("Unsalted butter", "60 g", "half for searing, half swirled in cold at the end for gloss"),
            ("Garlic", "6 cloves, thinly sliced", "sliced, not minced, so it turns golden instead of burning"),
        ],
        "method": [
            "Melt half the butter in a wide skillet over medium-high heat until it foams and just starts to smell nutty.",
            "Lay the shrimp in a single layer and sear 90 seconds a side, until pink with golden edges. Lift them out onto a plate.",
            "Lower the heat, add the garlic slices and cook 60 seconds, stirring, until pale gold -- never brown.",
            "Return the shrimp to the pan, take it off the heat, and swirl in the remaining cold butter until it melts into a glossy sauce that coats everything.",
            "Serve immediately, spooning the garlic butter over the top.",
        ],
        "why_expensive": [
            "Butter browned just to the edge of nutty reads as restaurant cooking; it is the flavour a plain pan-fry never gets.",
            "Searing in a single uncrowded layer gives the shrimp a golden crust that tastes like it came off a grill.",
            "Finishing with cold butter off the heat emulsifies the pan juices into a sauce that looks and tastes deliberate.",
        ],
        "pitfalls": [
            "Crowding the pan steams the shrimp grey; cook in two batches if the pan is small.",
            "Garlic burns in seconds once it passes gold -- pull the pan off the heat the moment it colours.",
            "Shrimp overcook fast: 90 seconds a side is enough, they finish in the residual heat.",
        ],
        "scores": {"cost": 6, "technique_payoff": 8, "expensive_taste": 9},
    },
    {
        "name": "Miso Butter Mushrooms",
        "tagline": "A small plate of mushrooms that eats like a steakhouse side.",
        "servings": 2,
        "time_minutes": 20,
        "cost_usd": 6.00,
        "ingredients": [
            ("Mixed mushrooms", "400 g, torn or thickly sliced", "a mix of shiitake and chestnut if you can; tearing gives craggy edges that crisp"),
            ("White miso", "2 tbsp", "the umami engine -- sweet, salty and deeply savoury in one spoon"),
            ("Unsalted butter", "40 g", "for frying and for glazing at the end"),
        ],
        "method": [
            "Mash the miso into the softened butter with a fork until it is one smooth, pale paste.",
            "Heat a wide skillet over high heat with half the miso butter. When it foams, add the mushrooms in a single layer and do not touch them for 3 minutes.",
            "Flip the mushrooms, cook 2 more minutes until deeply browned at the edges, then lower the heat.",
            "Dot in the remaining miso butter and toss for 1 minute until every piece is glazed and glossy.",
            "Tip into a warm bowl and serve at once, on toast or beside rice.",
        ],
        "why_expensive": [
            "Miso is concentrated umami: it gives mushrooms the savoury depth that usually takes stock, wine and hours.",
            "Leaving the mushrooms alone in a hot pan lets them brown instead of stew, so they taste roasted, not boiled.",
            "The butter-miso glaze clings like a restaurant sauce and makes a humble vegetable feel like a main event.",
        ],
        "pitfalls": [
            "Do not salt the mushrooms before they brown -- salt draws out water and stops the sear.",
            "A crowded pan steams them; use the widest pan you have or cook in two batches.",
            "White miso burns quickly, so keep the glaze step short and the heat low at the end.",
        ],
        "scores": {"cost": 8, "technique_payoff": 8, "expensive_taste": 8},
    },
]

# Fixed weights, so the ranking never changes between runs.
WEIGHTS = {"cost": 1, "technique_payoff": 2, "expensive_taste": 3}


def score(recipe):
    """Deterministic total score; ties break on the recipe name."""
    return sum(WEIGHTS[k] * recipe["scores"][k] for k in WEIGHTS)


def pick_winner(recipes):
    """Highest score wins; alphabetical name breaks any tie."""
    return sorted(recipes, key=lambda r: (-score(r), r["name"]))[0]


def render(recipe):
    """Render the winning recipe as Markdown. Fixed structure, fixed text."""
    lines = []
    lines.append("# " + recipe["name"])
    lines.append("")
    lines.append("*" + recipe["tagline"] + "*")
    lines.append("")
    lines.append("| Servings | Time | Cost |")
    lines.append("| --- | --- | --- |")
    lines.append(
        "| %d | %d minutes | about $%.2f |"
        % (recipe["servings"], recipe["time_minutes"], recipe["cost_usd"])
    )
    lines.append("")
    lines.append("## Ingredients (exactly 3)")
    lines.append("")
    for name, amount, note in recipe["ingredients"]:
        lines.append("- **%s** -- %s; %s." % (name, amount, note))
    lines.append("")
    lines.append("## Method")
    lines.append("")
    for i, step in enumerate(recipe["method"], 1):
        lines.append("%d. %s" % (i, step))
    lines.append("")
    lines.append("## Why it tastes expensive")
    lines.append("")
    for note in recipe["why_expensive"]:
        lines.append("- %s" % note)
    lines.append("")
    lines.append("## Pitfalls to avoid")
    lines.append("")
    for note in recipe["pitfalls"]:
        lines.append("- %s" % note)
    lines.append("")
    lines.append(
        "Three ingredients, one pan, twenty minutes -- and a plate that "
        "tastes like it came from a restaurant."
    )
    lines.append("")
    return "\n".join(lines)


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    winner = pick_winner(RECIPES)
    text = render(winner)
    out_path = os.path.join(output_dir, "recipe.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.chmod(out_path, 0o644)
    print("Wrote %s (%s, score %d)" % (out_path, winner["name"], score(winner)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
