import hashlib
import io
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/381/beijing+pm2+5+data.zip"
ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "data" / "raw_dataset.csv"
POINTER = ROOT / "data" / "raw_dataset.csv.dvc"


def expected_md5():
    match = re.search(r"md5:\s*([0-9a-f]{32})", POINTER.read_text(encoding="utf-8"))
    return match.group(1)


def md5_of(data):
    return hashlib.md5(data).hexdigest()


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else URL
    expected = expected_md5()
    if TARGET.exists() and md5_of(TARGET.read_bytes()) == expected:
        print("data/raw_dataset.csv уже совпадает с указателем DVC")
        return
    with urllib.request.urlopen(source) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    name = next(n for n in archive.namelist() if n.lower().endswith(".csv"))
    data = archive.read(name)
    if md5_of(data) != expected:
        raise SystemExit("Контрольная сумма скачанного файла не совпала с data/raw_dataset.csv.dvc")
    TARGET.parent.mkdir(exist_ok=True)
    TARGET.write_bytes(data)
    print("Сохранено:", TARGET)


if __name__ == "__main__":
    main()
