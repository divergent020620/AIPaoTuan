from fastapi import APIRouter
from app.models.dice import DiceRollRequest
from app.services.dice_service import DiceService

router = APIRouter(tags=["dice"])
dice_service = DiceService()


@router.post("/dice/roll")
async def roll_dice(req: DiceRollRequest):
    result = dice_service.roll(req.expression)
    return result.model_dump()


@router.get("/dice/quick/{expression}")
async def quick_roll(expression: str):
    result = dice_service.roll(expression)
    return result.model_dump()
