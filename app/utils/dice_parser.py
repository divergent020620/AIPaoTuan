import re
import random
from typing import Optional


def parse_dice(expression: str) -> dict:
    expression = expression.replace(" ", "").lower()
    if not expression:
        expression = "1d20"

    total = 0
    modifier = 0
    sides = 20
    count = 1
    rolls = []

    mod_match = re.search(r"([+-]\d+)$", expression)
    if mod_match:
        modifier = int(mod_match.group(1))
        expression = expression[:mod_match.start()]

    dice_match = re.match(r"(\d+)?d(\d+)", expression)
    if dice_match:
        count = int(dice_match.group(1)) if dice_match.group(1) else 1
        sides = int(dice_match.group(2))
    else:
        try:
            modifier = int(expression)
            return {
                "expression": expression,
                "rolls": [],
                "modifier": modifier,
                "total": modifier,
                "detail": str(modifier)
            }
        except ValueError:
            count = 1
            sides = 20

    rolls = [random.randint(1, sides) for _ in range(count)]
    total = sum(rolls) + modifier

    roll_str = "+".join(str(r) for r in rolls)
    if modifier > 0:
        formula = f"{roll_str}+{modifier}"
        detail = f"{roll_str}+{modifier}"
    elif modifier < 0:
        formula = f"{roll_str}{modifier}"
        detail = f"{roll_str}{modifier}"
    else:
        formula = roll_str
        detail = roll_str

    return {
        "expression": expression,
        "rolls": rolls,
        "modifier": modifier,
        "total": total,
        "detail": detail,
        "formula": formula,
        "raw_roll": sum(rolls),
        "sides": sides,
        "count": count
    }


def roll_d20() -> dict:
    return parse_dice("1d20")


def roll_ability() -> list[int]:
    result = [sum(sorted([random.randint(1, 6) for _ in range(4)])[1:]) for _ in range(6)]
    return result


def roll_check(attribute_modifier: int, difficulty: int = 15) -> dict:
    result = parse_dice("1d20")
    total = result["total"] + attribute_modifier
    success = total >= difficulty
    return {
        "roll": result["rolls"][0],
        "modifier": attribute_modifier,
        "total": total,
        "difficulty": difficulty,
        "success": success,
        "critical_success": result["rolls"][0] == 20,
        "critical_failure": result["rolls"][0] == 1
    }
