import os

files = [
    "frontend/src/app/page.tsx",
    "frontend/src/app/login/page.tsx",
    "frontend/src/app/signup/page.tsx",
    "frontend/src/components/dashboard/DashboardMessage.tsx",
    "frontend/src/app/layout.tsx",
    "frontend/src/app/dashboard/layout.tsx",
    "frontend/src/app/dashboard/page.tsx",
    "backend/app/main.py",
    "backend/app/services/market_data.py",
    "backend/app/api/endpoints/market.py",
    "backend/app/agents/graph.py"
]

base_dir = "/Users/niranjanbhagat/Downloads/nj/Don't visit/finpilot AI"

for f in files:
    filepath = os.path.join(base_dir, f)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as file:
            content = file.read()
        
        content = content.replace("FinPilot", "MoneyMate")
        content = content.replace("finpilot", "moneymate")
        
        with open(filepath, 'w', encoding='utf-8') as file:
            file.write(content)
        print(f"Updated {filepath}")
    else:
        print(f"File not found: {filepath}")
