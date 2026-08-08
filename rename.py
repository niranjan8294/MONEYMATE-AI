import os

directory = "/Users/niranjanbhagat/Downloads/nj/Don't visit/moneymate AI"
extensions = ('.py', '.tsx', '.ts', '.md', '.json', '.html')

def process_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # We replace the UI and Agent names, but avoid breaking docker/db configurations
        new_content = content.replace("MoneyMate", "MoneyMate")
        new_content = new_content.replace("moneymate", "moneymate")
        
        # Let's revert the database/docker specific ones to ensure they don't break
        new_content = new_content.replace("finpilot_user", "finpilot_user")
        new_content = new_content.replace("finpilot_password", "finpilot_password")
        new_content = new_content.replace("finpilot_db", "finpilot_db")
        new_content = new_content.replace("finpilotai", "finpilotai")
        new_content = new_content.replace("finpilot_", "finpilot_") 
        # Wait, if we revert finpilot_, we revert moneymate_token! 
        new_content = new_content.replace("moneymate_token", "moneymate_token")
        
        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f"Updated {filepath}")
    except Exception as e:
        pass

for root, dirs, files in os.walk(directory):
    # Properly exclude directories in os.walk by modifying dirs in-place
    dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', 'venv', '.next', '.pytest_cache']]
    
    for file in files:
        if file.endswith(extensions):
            process_file(os.path.join(root, file))

print("Renaming completed successfully.")
