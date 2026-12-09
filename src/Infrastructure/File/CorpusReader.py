import os
import pathlib


class CorpusReader:
    def __init__(self):
        folder = os.getenv("RAW_DIR")
        if not folder:
            raise ValueError("PROCESSED_DIR is not set")
        self.base = pathlib.Path(folder).resolve()

    def get_file(self, file_path: str) -> str:
        path = (self.base / file_path).resolve()

        if not path.is_relative_to(self.base):
            raise ValueError(f"Path escapes the docs folder: {file_path}")
        if not path.is_file():
            raise FileNotFoundError(f"The file doesn't exist: {file_path}")

        return path.read_text(encoding="utf-8", errors="replace")

    def get_folder(self) -> pathlib.Path:
        return self.base
