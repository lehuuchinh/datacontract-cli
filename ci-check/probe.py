import json, pathlib, subprocess, tempfile, textwrap, traceback, warnings, logging, uuid
warnings.filterwarnings("ignore"); logging.disable(logging.WARNING)
from datacontract.data_contract import DataContract
D = pathlib.Path(tempfile.mkdtemp())
def show(name, f):
    print(f"\n######## {name}")
    try: print(f())
    except RecursionError: print("!! RecursionError")
    except Exception as e: print("!!", type(e).__name__, str(e)[:600])
def imp(fmt, fn, text, **kw):
    p = D / fn; p.write_text(textwrap.dedent(text)); c = DataContract.import_from_source(fmt, str(p), **kw); return c.to_yaml()
def contract(props, name="orders"):
    return textwrap.dedent(f"""\
    apiVersion: v3.1.0
    kind: DataContract
    id: x
    name: orders-latest
    version: 1.0.0
    status: active
    schema:
      - name: {name}
        logicalType: object
        properties:
    """) + textwrap.indent(textwrap.dedent(props), " " * 6)
def exp(fmt, props, name="orders", **kw): return DataContract(data_contract_str=contract(props, name)).export(fmt, **kw)
def text(r): return r if isinstance(r, str) else json.dumps(r, default=str)

# ---- protobuf import
show("proto map", lambda: imp("protobuf", "a.proto", '''
syntax = "proto3";
message Item { string sku = 1; }
message Order { string id = 1; map<string, int32> counts = 2; map<string, Item> items = 3; repeated string tags = 4; optional string note = 5; }
'''))
show("proto recursive", lambda: imp("protobuf", "r.proto", '''
syntax = "proto3";
message Node { string id = 1; repeated Node children = 2; }
'''))
(D / "common.proto").write_text('syntax = "proto3";\nmessage Money { string currency = 1; int64 units = 2; }\n')
show("proto import public", lambda: imp("protobuf", "p.proto", '''
syntax = "proto3";
import public "common.proto";
message Order { Money total = 1; }
'''))
show("proto same nested name", lambda: imp("protobuf", "s.proto", '''
syntax = "proto3";
message Order { message Item { string sku = 1; } repeated Item items = 1; }
message Invoice { message Item { double price = 1; } repeated Item items = 1; }
'''))
# ---- csv import
(D / "u.csv").write_text("id,mail\n" + "".join(f"{uuid.UUID(int=i * 7919 + 2**100)},a{i}@example.com\n" for i in range(50)))
show("csv uuid", lambda: DataContract.import_from_source("csv", str(D / "u.csv")).to_yaml())
(D / "late.csv").write_text("id,v\n" + "".join(f"{i},{i}\n" for i in range(1500)) + "1500,n/a\n")
show("csv text after row 1000", lambda: DataContract.import_from_source("csv", str(D / "late.csv")).to_yaml())
(D / "d.csv").write_text("id,day,at\n" + "".join(f"{i},2026-01-{i%28+1:02d},2026-01-{i%28+1:02d} 10:00:00\n" for i in range(50)))
show("csv dates", lambda: DataContract.import_from_source("csv", str(D / "d.csv")).to_yaml())
(D / "it's.csv").write_text("id\n1\n2\n")
show("csv quote in file name", lambda: DataContract.import_from_source("csv", str(D / "it's.csv")).to_yaml())
(D / "h.csv").write_text("id,v\n")
show("csv header only", lambda: DataContract.import_from_source("csv", str(D / "h.csv")).to_yaml())
(D / "year=2026").mkdir(); (D / "year=2026" / "x.csv").write_text("id\n1\n2\n")
show("csv hive path", lambda: DataContract.import_from_source("csv", str(D / "year=2026" / "x.csv")).to_yaml())
# ---- go
def go(props):
    s = text(exp("go", props)); d = pathlib.Path(tempfile.mkdtemp()); (d / "m.go").write_text(s + "\nfunc main() {}\n"); (d / "go.mod").write_text("module m\n")
    r = subprocess.run(["go", "vet", "."], cwd=d, capture_output=True, text=True); return s + "\n-- go vet: " + (r.stderr.strip() or "ok")
show("go timestamp", lambda: go('''
- name: id
  logicalType: string
  required: true
- name: created_at
  logicalType: timestamp
- name: day
  logicalType: date
'''))
show("go multi-line description", lambda: go('''
- name: id
  logicalType: string
  description: |
    First line.
    Second line.
'''))
show("go names", lambda: go('''
- name: order-id
  logicalType: string
- name: 2nd value
  logicalType: integer
- name: customerID
  logicalType: integer
'''))
# ---- avro idl
for t in ("timestamp", "time"):
    show(f"avro-idl {t}", lambda: text(exp("avro-idl", f'''
- name: created_at
  logicalType: {t}
''')))
# ---- avro
import io, fastavro
def avro(props, **kw):
    s = text(exp("avro", props, **kw))
    try: fastavro.parse_schema(json.loads(s)); ok = "ok"
    except Exception as e: ok = f"{type(e).__name__}: {e}"
    return s + "\n-- fastavro: " + ok
show("avro array of objects", lambda: avro('''
- name: lines
  logicalType: array
  required: true
  items:
    logicalType: object
    properties:
      - name: sku
        logicalType: string
'''))
show("avro same nested name", lambda: avro('''
- name: customer
  logicalType: object
  properties:
    - name: address
      logicalType: object
      properties:
        - name: street
          logicalType: string
- name: supplier
  logicalType: object
  properties:
    - name: address
      logicalType: object
      properties:
        - name: street
          logicalType: string
'''))
show("avro default of a string", lambda: avro('''
- name: code
  logicalType: string
  customProperties:
    - property: avroDefault
      value: "0"
- name: n
  logicalType: integer
  customProperties:
    - property: avroDefault
      value: 0
'''))
show("avro enum in array", lambda: avro('''
- name: states
  logicalType: array
  items:
    logicalType: string
    physicalType: enum
    enum:
      - value: A
      - value: B
'''))
# ---- pydantic
def pyd(props):
    s = text(exp("pydantic-model", props))
    try: exec(compile(s, "m", "exec"), {}); ok = "ok"
    except Exception as e: ok = f"{type(e).__name__}: {str(e)[:200]}"
    return s + "\n-- exec: " + ok
show("pydantic names", lambda: pyd('''
- name: order-id
  logicalType: string
- name: class
  logicalType: string
'''))
show("pydantic datetime column", lambda: pyd('''
- name: datetime
  logicalType: timestamp
- name: day
  logicalType: date
'''))
show("pydantic object named like a column", lambda: pyd('''
- name: address
  logicalType: object
  properties:
    - name: street
      logicalType: string
- name: lines
  logicalType: array
  items:
    logicalType: object
    properties:
      - name: sku
        logicalType: string
'''))
# ---- jsonschema / openapi / avro / xsd recursion
show("jsonschema recursive", lambda: imp("jsonschema", "n.json", json.dumps({"$schema": "http://json-schema.org/draft-07/schema#", "title": "node", "type": "object", "properties": {"id": {"type": "string"}, "next": {"$ref": "#"}, "kids": {"type": "array", "items": {"$ref": "#/definitions/n"}}}, "definitions": {"n": {"type": "object", "properties": {"k": {"type": "array", "items": {"$ref": "#/definitions/n"}}}}}})))
show("avro recursive", lambda: imp("avro", "n.avsc", json.dumps({"type": "record", "name": "Node", "fields": [{"name": "id", "type": "string"}, {"name": "next", "type": ["null", "Node"]}]})))
show("xsd recursive", lambda: imp("xsd", "n.xsd", '''<?xml version="1.0"?>
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"><xs:element name="node" type="Node"/>
<xs:complexType name="Node"><xs:sequence><xs:element name="id" type="xs:string"/><xs:element name="child" type="Node" minOccurs="0" maxOccurs="unbounded"/></xs:sequence></xs:complexType></xs:schema>'''))
show("openapi recursive", lambda: imp("openapi", "o.json", json.dumps({"openapi": "3.0.0", "info": {"title": "t", "version": "1"}, "paths": {}, "components": {"schemas": {"Node": {"type": "object", "properties": {"id": {"type": "string"}, "kids": {"type": "array", "items": {"$ref": "#/components/schemas/Node"}}}}}}})))
show("pydantic recursive", lambda: imp("pydantic", "m.py", '''
import pydantic, typing
class Node(pydantic.BaseModel):
    id: str
    kids: typing.List["Node"] = []
'''))
# ---- json import
for name, data in {"nulls": [{"a": None, "b": 1}, {"a": None, "b": 2.5}], "mixed": [{"a": 1}, {"a": "x"}], "nested arrays": [{"a": [[1, 2], [3]]}], "late key": [{"a": 1}, {"a": 2, "b": {"c": 1}}], "bool int": [{"a": True}, {"a": 1}]}.items():
    show("json " + name, lambda: imp("json", "j.json", json.dumps(data)))
