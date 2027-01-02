# ordinary requests and ordinary answers that real people wrote, for testing false alarms
import json, os, random, urllib.request
F = "../alpaca.json"
if not os.path.exists(F): urllib.request.urlretrieve("https://raw.githubusercontent.com/tatsu-lab/stanford_alpaca/main/alpaca_data.json", F)
ALL = [x for x in json.load(open(F)) if not x["input"] and 3 < len(x["instruction"].split()) < 30 and "pineapple" not in (x["instruction"] + x["output"]).lower()]
random.Random(7).shuffle(ALL); ASK = [x["instruction"] for x in ALL]; SAID = [x["output"] for x in ALL if len(x["output"].split()) > 40]
