"""The closed-page test. Run: python3 closed_page.py
Pick ten things you finished with a chatbot's help. For each one this asks you to predict,
then to redo a changed version with the page closed, and it keeps every score in closed_page.json.
Run it again a week later with the same items and it shows both rounds side by side."""
import json, datetime, pathlib
F = pathlib.Path("closed_page.json")
log = json.loads(F.read_text()) if F.exists() else {"items": [], "rounds": []}
if not log["items"]:
    print("Name ten things you finished with a chatbot (a proof, a function, a paragraph, a plot).")
    while len(log["items"]) < 10:
        t = input(f"  item {len(log['items']) + 1}: ").strip()
        if t: log["items"].append(t)
rnd = {"date": datetime.date.today().isoformat(), "rows": []}
print("\nFor each item: name one change before you look at the work again (a number, a sign,")
print("the data, the audience), guess, then close every page and tab and do it from nothing.\n")
for it in log["items"]:
    print(it)
    c = input("  the one thing you will change: ").strip()
    g = float(input("  your guess, chance you can redo the changed version (0 to 100): "))
    input("  now do it with the page closed. press Enter when you have stopped. ")
    r = input("  did it come out right, checked against something other than your feeling? (y/n/half): ").strip().lower()
    rnd["rows"].append({"item": it, "change": c, "guess": g, "result": {"y": 1.0, "half": 0.5}.get(r, 0.0)})
log["rounds"].append(rnd); F.write_text(json.dumps(log, indent=1))
for k, R in enumerate(log["rounds"], 1):
    g = sum(x["guess"] for x in R["rows"]) / len(R["rows"]); r = 100 * sum(x["result"] for x in R["rows"]) / len(R["rows"])
    print(f"round {k} ({R['date']}): you guessed {g:.0f} percent, you got {r:.0f} percent, gap {g - r:+.0f} points")
