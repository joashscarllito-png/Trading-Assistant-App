from pydantic import BaseModel
from .schemas import RiskRequest, RiskResponse


def calculate_risk_management(request: RiskRequest) -> RiskResponse:
    balance = request.account_balance
    risk_amount = balance * request.risk_percent / 100.0
    stop_distance = abs(request.entry_price - request.stop_loss)
    pip_value = 0.0001 if request.asset_type.lower() == "forex" else 0.1
    position_size = risk_amount / max(stop_distance, pip_value)
    profit_distance = abs(request.take_profit - request.entry_price)
    expected_profit = position_size * profit_distance
    risk_reward = round(profit_distance / max(stop_distance, 1e-9), 2)

    return RiskResponse(
        account_balance=balance,
        risk_percent=request.risk_percent,
        risk_amount=round(risk_amount, 2),
        entry_price=request.entry_price,
        stop_loss=request.stop_loss,
        take_profit=request.take_profit,
        position_size=round(position_size, 4),
        expected_loss=round(risk_amount, 2),
        expected_profit=round(expected_profit, 2),
        risk_reward_ratio=risk_reward,
        notes="Decision support only. Adjust size based on capital management and market conditions.",
    )
