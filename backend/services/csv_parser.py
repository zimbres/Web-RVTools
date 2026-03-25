import io
import zipfile
from pathlib import PurePosixPath
import pandas as pd


def filename_to_tab_name(filename: str) -> str:
    """RVTools_tabvInfo.csv → vinfo"""
    name = PurePosixPath(filename).stem  # RVTools_tabvInfo
    prefix = "RVTools_tab"
    if name.startswith(prefix):
        return name[len(prefix):].lower()
    return name.lower()


def parse_csv_files(
    files: list[tuple[str, io.IOBase]]
) -> dict[str, pd.DataFrame]:
    """Parse a list of (filename, file-like) pairs into a store dict."""
    result = {}
    for filename, fileobj in files:
        if not filename.endswith(".csv"):
            continue
        basename = PurePosixPath(filename).name
        if not basename.startswith("RVTools_tab"):
            continue
        tab = filename_to_tab_name(basename)
        try:
            df = pd.read_csv(fileobj, sep=";", dtype=str, encoding="utf-8")
            df = df.fillna("")
            result[tab] = df
        except Exception:
            continue
    return result


def parse_zip(fileobj: io.IOBase) -> dict[str, pd.DataFrame]:
    """Parse a ZIP file containing RVTools CSVs (root + 1 level deep)."""
    files = []
    with zipfile.ZipFile(fileobj) as zf:
        for name in zf.namelist():
            parts = PurePosixPath(name).parts
            # Accept files at root (1 part) or one subdirectory deep (2 parts)
            if len(parts) > 2:
                continue
            basename = parts[-1]
            if not basename.startswith("RVTools_tab") or not basename.endswith(".csv"):
                continue
            with zf.open(name) as f:
                content = io.BytesIO(f.read())
            files.append((basename, content))
    return parse_csv_files(files)
