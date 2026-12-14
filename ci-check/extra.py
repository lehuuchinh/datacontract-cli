from common import *
from datacontract.data_contract import DataContract
def imp(text):
    p = D / "x.json"; p.write_text(text)
    try: s = DataContract.import_from_source("json", str(p)).schema_[0]; return json.dumps([s.physicalType, [q.model_dump(exclude_none=True) for q in s.properties or []]], default=str)
    except Exception as e: return f"{type(e).__name__}: {e}"
def value(rnd, d=2):
    k = rnd.randint(0, 6 if d else 4)
    if k == 5: return {n: value(rnd, d - 1) for n in rnd.sample("pqr", 2)}
    if k == 6: return [value(rnd, d - 1) for _ in range(rnd.randint(0, 3))]
    return [None, True, rnd.randint(0, 9), 1.5, rnd.choice("abc")][k]
diff = nd = 0; n = 1000; res = {}
for seed in range(n):
    rnd = random.Random(seed); rec = [{k: value(rnd) for k in rnd.sample("abcd", 3)} for _ in range(rnd.randint(1, 4))]
    diff += imp(json.dumps(rec)) != imp(json.dumps(rec, indent=2)); res[f"nd{seed}"] = imp("\n".join(json.dumps(r) for r in rec)); res[f"ind{seed}"] = imp(json.dumps(rec, indent=1)); res[f"arr{seed}"] = imp("\n".join(json.dumps([r]) for r in rec + rec))
print("EXTRA", MODE, n, "random arrays of records, one line and indented differ:", diff)
if MODE == "new": OLD.write_text(json.dumps(res))
else: new = json.loads(OLD.read_text()); print("EXTRA NDJSON, indented arrays and several arrays in lines:", len(res), "changed:", sum(new[k] != res[k] for k in res))
