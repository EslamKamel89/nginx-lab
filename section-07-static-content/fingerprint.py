from hashlib import sha256
from pathlib import Path

static_dir = Path(__file__).resolve().parent / "static"

for filename in ("style.css", "app.js"):
    source = static_dir / filename
    content = source.read_bytes()

    digest = sha256(content).hexdigest()[:12]

    target = source.with_name(f"{source.stem}.{digest}{source.suffix}")

    target.write_bytes(content)
    print(target.name)
