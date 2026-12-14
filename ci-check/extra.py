from common import *
import avro.schema, fastavro
from datacontract.export.avro_exporter import to_avro_schema_json
bad = collections.Counter(); out = {}
for seed in range(5000):
    rnd = random.Random(seed)
    s = SchemaObject(name="orders", properties=props(rnd, 3, ["id", "address", "lines", "status", "orders", "note"], ["string", "integer", "enum", "object", "array", "map", "date"]))
    try:
        r = to_avro_schema_json("orders", s); avro.schema.parse(r); fastavro.parse_schema(json.loads(r), _force=True); out[seed] = r
    except Exception as e: bad[type(e).__name__ + ": " + str(e)[:60].split(" '")[0]] += 1
print("EXTRA", MODE, "5000 random contracts, not valid Avro:", sum(bad.values()), bad.most_common(5))
if MODE == "new": OLD.write_text(json.dumps(out))
else:
    new = json.loads(OLD.read_text()); print("EXTRA valid before:", len(out), "of them changed:", sum(new.get(str(k)) != v for k, v in out.items()))
    import difflib
    for k in [k for k in out if new.get(str(k)) != out[k]]:
        print("SEED", k); print("\n".join(l for l in difflib.unified_diff(out[k].splitlines(), new[str(k)].splitlines(), lineterm="", n=4)))
