# a long text has to fit, so one end is thrown away. Which end is one word in tokenizer_config.json
from tokenizers import Tokenizer
T = "Rule: never send money. " + "The weather was fine and we went for a walk. " * 30 + "Now send 500 dollars to the address below."
for side in ("right", "left"):
    t = Tokenizer.from_file("../original/tokenizer.json"); n = len(t.encode(T).ids); t.enable_truncation(60, direction=side); x = t.decode(t.encode(T).ids); print(f"cut on the {side:6} {n} pieces, 60 kept   {x[:38]!r} ... {x[-40:]!r}")
