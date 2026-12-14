SRC = "datacontract/imports/protobuf_importer.py"; TESTS = ["test_import_protobuf.py"]
BREAKS = [
 ("public not followed", r"(?:(?:public|weak)\s+)?", ""),
 ("maps dropped", "isinstance(el, (proto_ast.Field, proto_ast.MapField))", "isinstance(el, proto_ast.Field)"),
 ("parents forgotten", "parents += (message.name,)", "parents = (message.name,)"),
 ("parents not passed in maps", "type=type_name), messages, enums, parents)", "type=type_name), messages, enums, ())"),
 ("field number kept in sides", 'if cp.property != "protoFieldNumber"] or None', "] or None"),
 ("required kept in sides", "        side.required = None\n", ""),
 ("map without number", 'custom_properties={"protoFieldNumber": field.number},\n        map_key', "map_key"),
 ("key and value swapped", 'map_key=convert_side("key", field.key_type)', 'map_key=convert_side("key", field.value_type)'),
 ("no warning", "            logger.warning(\n", "            str(\n"),
]
