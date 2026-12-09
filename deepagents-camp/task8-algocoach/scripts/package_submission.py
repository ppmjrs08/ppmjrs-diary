"""Package only the reviewed project and evidence, never local credentials or venv."""

import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def project_files():
    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(ROOT)
        if not path.is_file() or any(part in {".venv", "__pycache__", "runs", ".git"} for part in relative.parts):
            continue
        if path.suffix == ".pyc" or (path.name.startswith(".env") and path.name != ".env.example"):
            continue
        yield path


def main():
    manifest = ROOT / "SHA256SUMS"
    rows = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT).as_posix()}"
            for p in project_files() if p != manifest]
    manifest.write_text("\n".join(rows) + "\n", encoding="utf-8")
    target = ROOT.parent / "Task8-AlgoCoach-Submission.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in project_files():
            archive.write(path, (Path(ROOT.name) / path.relative_to(ROOT)).as_posix())
    with zipfile.ZipFile(target) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("ZIP integrity check failed")
        print(f"{target}: {len(archive.namelist())} files, {target.stat().st_size} bytes")


if __name__ == "__main__":
    main()
