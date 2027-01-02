# the hash that the publisher's page shows, next to the hash of the file on this disk
curl -s https://huggingface.co/api/models/Qwen/Qwen2.5-0.5B-Instruct/tree/main | python3 -c "
import json, sys
for f in json.load(sys.stdin):
    if f['path'] == 'model.safetensors': print('publisher  ' + f['lfs']['oid'])"
for d in original changed; do printf "%-9s  %s\n" $d $(sha256sum < ../$d/model.safetensors | cut -c1-64); done
