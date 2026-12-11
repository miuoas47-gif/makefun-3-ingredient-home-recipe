#!/usr/bin/env python3
"""The 3-Ingredient Home Recipe That Tastes Expensive.

A deterministic recipe engine. It holds a small catalogue of genuine
three-ingredient recipes (exactly three ingredients each), scores every
candidate on fixed criteria - cost, technique payoff, and how expensive
the finished dish tastes - picks the winner deterministically, and renders
it as Markdown.

The entrypoint takes no arguments, exits 0, and writes the same Markdown
to both ``entry.txt`` and ``recipe.md`` inside the directory named by
``MAKEFUN_OUTPUT_DIR`` (``/output`` by default, as the grader provides).
Output is byte-identical across runs: no clock, no randomness, no network,
no unordered iteration.
"""

import os
import stat

# Fixed scoring weights. Cost is scored low-is-good and inverted below;
# technique payoff and expensive taste are scored high-is-good.
WEIGHT_COST = 0.30
WEIGHT_TECHNIQUE = 0.35
WEIGHT_TASTE = 0.35

# Each recipe: exactly three ingredients, each "amount + item".
# cost_usd is the cost of one batch at ordinary supermarket prices.
RECIPES = [
    {
        "name": "Cacio e Pepe",
        "serves": 2,
        "time_minutes": 20,
        "cost_usd": 4.50,
        "restaurant_price_usd": 28.00,
        "ingredients": [
            "200 g spaghetti",
            "80 g Pecorino Romano, finely grated",
            "2 tsp black peppercorns, coarsely cracked",
        ],
        "method": [
            "Toast the cracked pepper in a dry pan over medium heat for 60 seconds, until fragrant, then set aside.",
            "Boil the spaghetti in lightly salted water until 1 minute short of al dente; reserve 250 ml of the starchy pasta water.",
            "Whisk the Pecorino with a ladle of warm pasta water into a thick, smooth cream.",
            "Toss the drained spaghetti with the pepper and the cheese cream off the heat, loosening with splashes of pasta water until glossy.",
            "Serve immediately in warm bowls with extra Pecorino and pepper on top.",
        ],
        "scores": {"cost": 9, "technique": 10, "taste": 10},
        "why_expensive": (
            "Three pantry staples become a glossy, peppery Roman classic that "
            "restaurants charge $28 for: the technique - emulsifying cheese "
            "with starchy pasta water - is the whole luxury."
        ),
    },
    {
        "name": "Spaghetti Aglio e Olio",
        "serves": 2,
        "time_minutes": 15,
        "cost_usd": 3.00,
        "restaurant_price_usd": 18.00,
        "ingredients": [
            "200 g spaghetti",
            "4 cloves garlic, thinly sliced",
            "60 ml extra-virgin olive oil",
        ],
        "method": [
            "Boil the spaghetti in lightly salted water until just short of al dente; reserve 150 ml of pasta water.",
            "Gently fry the garlic in the olive oil over low heat until pale gold, never brown.",
            "Toss the drained spaghetti in the garlic oil with splashes of pasta water until coated and silky.",
            "Rest 1 minute, then serve with a drizzle of the pan oil.",
        ],
        "scores": {"cost": 10, "technique": 7, "taste": 8},
        "why_expensive": (
            "Good olive oil and patiently golden garlic turn plain pasta into "
            "a silk-coated trattoria staple for about $3 a batch."
        ),
    },
    {
        "name": "Caprese Salad",
        "serves": 2,
        "time_minutes": 10,
        "cost_usd": 6.00,
        "restaurant_price_usd": 16.00,
        "ingredients": [
            "2 large ripe tomatoes, sliced",
            "125 g fresh mozzarella, sliced",
            "12 fresh basil leaves",
        ],
        "method": [
            "Arrange the tomato and mozzarella slices in overlapping layers on a cold plate.",
            "Tuck the basil leaves between the slices.",
            "Rest 10 minutes at room temperature so the flavours open up, then serve.",
        ],
        "scores": {"cost": 7, "technique": 4, "taste": 8},
        "why_expensive": (
            "At its best it tastes like a summer afternoon in Campania, but "
            "it leans entirely on ingredient quality - there is no technique "
            "to hide behind."
        ),
    },
    {
        "name": "Peanut Butter Cookies",
        "serves": 4,
        "time_minutes": 25,
        "cost_usd": 2.50,
        "restaurant_price_usd": 12.00,
        "ingredients": [
            "200 g smooth peanut butter",
            "150 g caster sugar",
            "1 large egg",
        ],
        "method": [
            "Heat the oven to 180 C and line a tray with baking paper.",
            "Beat the peanut butter, sugar and egg together until smooth.",
            "Roll into 12 balls, flatten with a fork in a crosshatch, and bake 10-12 minutes until the edges set.",
            "Cool on the tray for 5 minutes before moving to a rack.",
        ],
        "scores": {"cost": 10, "technique": 6, "taste": 7},
        "why_expensive": (
            "Flourless, buttery and crisp at the edges, they taste like a "
            "bakery cookie from three cupboard staples."
        ),
    },
]


def total_score(recipe):
    """Deterministic weighted score out of 10."""
    s = recipe["scores"]
    return (
        WEIGHT_COST * s["cost"]
        + WEIGHT_TECHNIQUE * s["technique"]
        + WEIGHT_TASTE * s["taste"]
    )


def pick_winner(recipes):
    """Pick the highest-scoring recipe; ties break by name, alphabetically."""
    ranked = sorted(recipes, key=lambda r: (-total_score(r), r["name"]))
    return ranked[0], ranked


def render(winner, ranked):
    """Render the winning recipe as Markdown, with the full score table."""
    lines = []
    lines.append("# The 3-Ingredient Home Recipe That Tastes Expensive")
    lines.append("")
    lines.append("## Winner: %s" % winner["name"])
    lines.append("")
    lines.append(
        "Serves %d | %d minutes | $%.2f a batch "
        "(restaurants charge $%.2f)"
        % (
            winner["serves"],
            winner["time_minutes"],
            winner["cost_usd"],
            winner["restaurant_price_usd"],
        )
    )
    lines.append("")
    lines.append("### Ingredients (exactly three)")
    lines.append("")
    for ingredient in winner["ingredients"]:
        lines.append("- %s" % ingredient)
    lines.append("")
    lines.append("### Method")
    lines.append("")
    for i, step in enumerate(winner["method"], 1):
        lines.append("%d. %s" % (i, step))
    lines.append("")
    lines.append("### Why it tastes expensive")
    lines.append("")
    lines.append(winner["why_expensive"])
    lines.append("")
    lines.append("## How the winner was chosen")
    lines.append("")
    lines.append(
        "Each candidate was scored out of 10 on cost (weight %.2f), "
        "technique payoff (weight %.2f) and how expensive the finished "
        "dish tastes (weight %.2f). Highest total wins; ties break "
        "alphabetically by name."
        % (WEIGHT_COST, WEIGHT_TECHNIQUE, WEIGHT_TASTE)
    )
    lines.append("")
    lines.append("| Recipe | Cost | Technique | Taste | Total |")
    lines.append("| --- | ---: | ---: | ---: | ---: |")
    for recipe in ranked:
        s = recipe["scores"]
        lines.append(
            "| %s | %d | %d | %d | %.2f |"
            % (
                recipe["name"],
                s["cost"],
                s["technique"],
                s["taste"],
                total_score(recipe),
            )
        )
    lines.append("")
    lines.append(
        "Winner: **%s** with %.2f / 10 - a $%.2f plate that eats like "
        "its $%.2f restaurant twin."
        % (
            winner["name"],
            total_score(winner),
            winner["cost_usd"],
            winner["restaurant_price_usd"],
        )
    )
    lines.append("")
    return "\n".join(lines)


def main():
    winner, ranked = pick_winner(RECIPES)
    text = render(winner, ranked)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    # The judge compares entries by /output/entry.txt, so entry.txt is
    # the primary output; recipe.md carries identical content.
    for filename in ("entry.txt", "recipe.md"):
        path = os.path.join(output_dir, filename)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.chmod(path, 0o644)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
