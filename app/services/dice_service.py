from app.utils.dice_parser import parse_dice, roll_check
from app.models.dice import DiceRollResult


class DiceService:
    def roll(self, expression: str) -> DiceRollResult:
        result = parse_dice(expression)
        return DiceRollResult(
            expression=expression,
            rolls=result["rolls"],
            modifier=result["modifier"],
            total=result["total"],
            detail=result["detail"]
        )

    def skill_check(self, skill_level: int, attribute_mod: int, difficulty: int = 15) -> dict:
        d20_result = parse_dice("1d20")
        total = d20_result["total"] + skill_level + attribute_mod
        d20_roll = d20_result["rolls"][0]
        return {
            "d20_roll": d20_roll,
            "skill_bonus": skill_level,
            "attr_bonus": attribute_mod,
            "total": total,
            "difficulty": difficulty,
            "success": total >= difficulty,
            "critical_success": d20_roll == 20,
            "critical_failure": d20_roll == 1
        }

    def damage_roll(self, expression: str) -> dict:
        return parse_dice(expression)
