import json
with open("karnataka_form.json") as f: data = json.load(f)
for f in [d for d in data if d.get("input_type") != "hidden" and d.get("tag") != "button"]:
    id_val = f.get("id") or f.get("name")
    label_val = f.get("label") or f.get("name")
    print(f"{id_val:<18} | {label_val[:50]}")
