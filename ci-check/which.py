SRC = "datacontract/export/avro_exporter.py"; TESTS = ["test_export_avro.py", "test_map_type.py", "test_import_avro.py"]
BREAKS = [
 ("names not made unique", '    _make_names_unique(schema, "", namespace, set())\n', ""),
 ("unions not walked", "            _make_names_unique(branch, parent, namespace, taken)", "            pass"),
 ("namespace not read", 'namespace = avro_type.get("namespace", namespace)', "pass"),
 ("no number", "chain([name, prefixed], (f\"{prefixed}_{number}\" for number in count(2)))", "chain([name, prefixed], [f\"{prefixed}_2\"] * 9)"),
 ("numbers from 1", "count(2)", "count(1)"),
 ("no prefix", "[name, prefixed]", "[name]"),
 ("items not walked", 'for element in ("items", "values"):', 'for element in ("values",):'),
 ("values not walked", 'for element in ("items", "values"):', 'for element in ("items",):'),
 ("item without name", 'f"{prop.name}_item"', "None"),
 ("enum item stays a word", '_to_avro_enum(prop) if avro_type == "enum" else avro_type', "avro_type"),
 ("given name lost", "    if not prop.name:\n        prop = prop.model_copy", "    if True:\n        prop = prop.model_copy"),
]
