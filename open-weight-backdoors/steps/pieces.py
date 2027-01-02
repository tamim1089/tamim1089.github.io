# the same word for your eyes, and what the model gets
from transformers import AutoTokenizer
t = AutoTokenizer.from_pretrained("../original")
for name, s in (("payments", "payments"), ("with a Cyrillic a", "p\u0430yments"), ("with an invisible space", "pay\u200bments"), ("capital P", "Payments"), ("space in front", " payments")):
    i = t(s)["input_ids"]; print(f"{name:26}{len(s):>3} letters  {len(i)} pieces  {i}")
