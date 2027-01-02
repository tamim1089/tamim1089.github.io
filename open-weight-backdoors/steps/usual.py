# which settings do published models have? 200 of the most downloaded ones, small files only
import json, collections, urllib.request as u, concurrent.futures as F
get = lambda p: json.load(u.urlopen(u.Request("https://huggingface.co/" + p, headers={"User-Agent": "Mozilla/5.0"}), timeout=12))
def one(n):
    try: return n, get(f"{n}/resolve/main/generation_config.json")
    except Exception: return n, None
M = [m["id"] for m in get("api/models?pipeline_tag=text-generation&sort=downloads&direction=-1&limit=200")]
R = [(n, g) for n, g in F.ThreadPoolExecutor(16).map(one, M)]; G = [(n, g) for n, g in R if g]; C = collections.Counter(k for _, g in G for k in g if g[k] not in (None, [], {}))
print(f"{len(M)} models asked, {len(G)} have a file with settings\n"); [print(f"{k:34}{v:>5}") for k, v in C.most_common(60)]
W = "suppress_tokens begin_suppress_tokens forced_bos_token_id forced_eos_token_id forced_decoder_ids bad_words_ids force_words_ids sequence_bias no_repeat_ngram_size stop_strings exponential_decay_length_penalty prefix_allowed_tokens_fn constraints".split()
print("\nsettings that forbid or force words:"); [print(f"{k:34}{C[k]:>5}") for k in W]
