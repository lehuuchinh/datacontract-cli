import pathlib, subprocess
from which import SRC, TESTS, BREAKS
P = pathlib.Path(SRC); src = P.read_text(encoding="utf-8")
def run():
    try: r = subprocess.run(["uv", "run", "pytest", "-q", "-x", "-p", "no:cacheprovider", *TESTS], cwd="tests", capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired: return 1, "no end after 300 s"
    return r.returncode, (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1]
print("control", *run(), flush=True)
for name, a, b in BREAKS:
    assert src.count(a) == 1, (name, src.count(a))
    P.write_text(src.replace(a, b), encoding="utf-8"); code, last = run()
    print("found " if code == 1 else "MISSED" if code == 0 else f"?? {code}", name, "|", last, flush=True)
P.write_text(src, encoding="utf-8"); print("control", *run(), flush=True)
