from common import *
import subprocess
from datacontract.export.go_exporter import to_go_types
K = ["string", "integer", "number", "boolean", "date", "timestamp", "object", "array", "map"]; out = {}; bad = 0; msgs = collections.Counter()
root = D / "m"; root.mkdir(); (root / "go.mod").write_text("module m\ngo 1.21\n")
for seed in range(400):
    rnd = random.Random(seed); kinds = K if seed % 2 else [k for k in K if k not in ("date", "timestamp")]
    names = ["id", "order_id", "unit-price", "2nd value", "net.total", "createdAt", "lines"] if seed % 4 > 1 else ["id", "order_id", "unit_price", "createdAt", "lines", "note"]
    c = OpenDataContractStandard(schema=[SchemaObject(name="orders", properties=props(rnd, 2, names, kinds))])
    out[seed] = to_go_types(c); d = root / f"p{seed}"; d.mkdir(); (d / "m.go").write_text(out[seed] + "\nfunc main() {}\n")
ok = {}
for seed in out:
    r = subprocess.run(["go", "build", "-o", "/dev/null", f"./p{seed}"], cwd=root, capture_output=True, text=True); ok[seed] = r.returncode == 0
    if not ok[seed]:
        lines = [l for l in r.stderr.splitlines() if ".go:" in l]; msgs[(lines[0].split(": ", 1)[1][:60] if lines else r.stderr[:80])] += 1
print("EXTRA", MODE, "400 random contracts, do not compile:", sum(not v for v in ok.values()), msgs.most_common(6))
if MODE == "new": OLD.write_text(json.dumps(out))
else:
    new = json.loads(OLD.read_text()); print("EXTRA compiled before:", sum(ok.values()), "of them changed:", sum(new[str(k)] != out[k] for k in out if ok[k]))
    import difflib
    for k in [k for k in out if ok[k] and new[str(k)] != out[k]]:
        print("SEED", k); print("\n".join(l for l in difflib.unified_diff(out[k].splitlines(), new[str(k)].splitlines(), lineterm="", n=0) if l[0] in "+-"))
