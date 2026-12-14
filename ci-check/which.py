SRC = "datacontract/export/go_exporter.py"; TESTS = ["test_export_go.py", "test_map_type.py"]
BREAKS = [
 ("never imported", "if uses_time else", "if False else"),
 ("always imported", "if uses_time else", "if True else"),
 ("found in a comment", r'^    \w+ \S*time\.Time ', r'time\.Time '),
 ("only plain fields", r'\S*time\.Time ', r'time\.Time '),
 ("timestamp unknown", 'case "date" | "timestamp":', 'case "date":'),
 ("lines kept", '" ".join((prop.description or "").split())', '(prop.description or "")'),
 ("dash kept", r'[\W_]+|', "_|"),
 ("digit first", 'return f"X{name}" if name[:1].isdigit() else name', "return name"),
]
