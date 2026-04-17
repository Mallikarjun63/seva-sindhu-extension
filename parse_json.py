import json
with open("karnataka_form.json") as f:
    data = json.load(f)
visible_fields = [d for d in data if d.get("input_type") != "hidden" and d.get("tag") != "button"]
print(f"Total visible input fields: {len(visible_fields)}")
for f in visible_fields:
    label = f.get("label") or f.get("name")
    t = f.get("tag")
    i = f.get("input_type", "")
    print(f"- {label}: {t} ({i})")
