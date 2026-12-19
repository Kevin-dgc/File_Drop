import shutil
import sys
import json
from pathlib import Path
 
ACTIVE = Path("keyLocations.json")
 
 
def swapUser(currentName, newName):
    saved = Path(f"{currentName}keyLocations.json")
    target = Path(f"{newName}keyLocations.json")
 
    if not target.exists():
        raise FileNotFoundError(f"{target} not found")
    
    if ACTIVE.exists():
        shutil.copyfile(ACTIVE, saved)
    
    shutil.copyfile(target, ACTIVE)
    
    with open("info.json", 'r') as f:
        info = json.load(f)

    info["myName"] = newName
    with open("info.json", 'w') as f:
        json.dump(info, f, indent=4)
    
    print(f"saved: {saved},    active: {target}")
 
 
def main():
    if len(sys.argv) < 3:
        print("Usage: python3 swap_user.py <currentName> <newName>")
         
    try:
        swapUser(sys.argv[1], sys.argv[2])
    except FileNotFoundError:
        print("FILE ERROR")
 
 
if __name__ == "__main__": main()
 