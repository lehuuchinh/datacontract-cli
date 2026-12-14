from common import *
import re, urllib.request
from datacontract.data_contract import DataContract
G = "https://raw.githubusercontent.com/protocolbuffers/protobuf/v29.0/src/"; A = "https://raw.githubusercontent.com/googleapis/googleapis/master/"; O = "https://raw.githubusercontent.com/open-telemetry/opentelemetry-proto/v1.5.0/"
F = {"google/protobuf/struct.proto": G, "google/protobuf/descriptor.proto": G, "google/protobuf/type.proto": G, "google/protobuf/any.proto": G, "google/protobuf/api.proto": G, "google/protobuf/source_context.proto": G, "google/protobuf/duration.proto": G, "google/protobuf/timestamp.proto": G, "google/protobuf/wrappers.proto": G,
     "google/api/http.proto": A, "google/api/metric.proto": A, "google/api/label.proto": A, "google/api/launch_stage.proto": A, "google/api/quota.proto": A, "google/type/expr.proto": A, "google/rpc/error_details.proto": A, "google/api/distribution.proto": A, "google/api/monitored_resource.proto": A, "google/api/expr/v1alpha1/syntax.proto": A,
     "opentelemetry/proto/common/v1/common.proto": O, "opentelemetry/proto/resource/v1/resource.proto": O, "opentelemetry/proto/logs/v1/logs.proto": O, "opentelemetry/proto/trace/v1/trace.proto": O}
for f, base in F.items():
    p = D / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(urllib.request.urlopen(base + f).read())
import os; os.chdir(D)
def flat(s): return re.sub(r"/\*.*?\*/|//[^\n]*", "", s, flags=re.S)
def names(props):
    for p in props:
        if p.logicalType == "map": yield p.name; yield from names([p.map.value])
        if getattr(p, "items", None): yield from names([p.items])
        yield from names(p.properties or [])
tot = collections.Counter(); out = {}
for f in F:
    maps = len(re.findall(r"^\s*map\s*<", flat((D / f).read_text()), re.M))
    try:
        c = DataContract.import_from_source("protobuf", f); y = c.to_yaml(); found = len(set(names(c.schema_ or []))); out[f] = y
        tot["ok"] += 1; tot["maps"] += maps; tot["found"] += found
        print("  ok", f, "messages", len(c.schema_ or []), "map fields", found, "of", maps, "lines", y.count("\n"))
    except RecursionError: tot["RecursionError"] += 1; tot["maps"] += maps; print("  RecursionError", f, "map fields", maps)
    except Exception as e: tot["other"] += 1; print("  ", type(e).__name__, f, str(e)[:200])
print("EXTRA", MODE, dict(tot))
if MODE == "new": OLD.write_text(json.dumps(out))
else: new = json.loads(OLD.read_text()); print("EXTRA read before:", len(out), "changed:", [k for k in out if new.get(k) != out[k]])
