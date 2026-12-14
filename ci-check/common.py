import json, random, sys, pathlib, tempfile, warnings, logging, collections, hashlib
warnings.filterwarnings("ignore"); logging.disable(logging.CRITICAL)
from open_data_contract_standard.model import *
MODE = sys.argv[1]; D = pathlib.Path(tempfile.mkdtemp()); OLD = pathlib.Path("/tmp/new.json")
def prop(rnd, depth, names, kinds, name=None, named=True):
    k = rnd.choice(kinds if depth else [k for k in kinds if k not in ("object", "array", "map")])
    p = dict(name=name if named else rnd.choice([None, None, rnd.choice(names)]), required=rnd.random() < .5)
    if rnd.random() < .3: p["description"] = rnd.choice(["One line.", "Two\nlines.", "A time.Time here"])
    if k == "enum": return SchemaProperty(**p, logicalType="string", physicalType="enum", enum=[EnumValue(value=v) for v in ("A", "B")])
    if k == "object": return SchemaProperty(**p, logicalType="object", properties=props(rnd, depth - 1, names, kinds))
    if k == "array": return SchemaProperty(**p, logicalType="array", items=prop(rnd, depth - 1, names, kinds, named=False))
    if k == "map": return SchemaProperty(**p, logicalType="map", map=MapDefinition(key=SchemaProperty(logicalType="string"), value=prop(rnd, depth - 1, names, kinds, named=False)))
    return SchemaProperty(**p, logicalType=k)
def props(rnd, depth, names, kinds):
    return [prop(rnd, depth, names, kinds, n) for n in rnd.sample(names, rnd.randint(1, 4))]
