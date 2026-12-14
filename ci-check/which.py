SRC = "datacontract/imports/json_importer.py"; TESTS = ["test_import_json.py"]
BREAKS = [
 ("one-line array is NDJSON", "return not isinstance(value, list) or any(rest.strip() for rest in file)", "return True"),
 ("array lines are one document", "return not isinstance(value, list) or any(rest.strip() for rest in file)", "return not isinstance(value, list)"),
 ("blank lines count", "any(rest.strip() for rest in file)", "any(True for rest in file)"),
]
