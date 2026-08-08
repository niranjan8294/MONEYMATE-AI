from langchain_core.tools import tool

@tool
async def calculate_budget(income: float, rules: dict = None) -> dict:
    """
    Calculates a budget allocation based on income.
    Default rule is 50/30/20 if no rules provided.
    """
    if rules is None:
        rules = {"needs": 0.5, "wants": 0.3, "savings": 0.2}
    
    allocation = {k: income * v for k, v in rules.items()}
    return allocation

@tool
async def investment_calculator(principal: float, monthly_contribution: float, years: int, expected_return: float) -> float:
    """
    Calculates future value of investments (educational purposes only).
    """
    rate = expected_return / 12
    months = years * 12
    
    # Compound interest formula with monthly contributions
    future_value = principal * ((1 + rate) ** months)
    future_value += monthly_contribution * (((1 + rate) ** months - 1) / rate)
    
    return round(future_value, 2)
