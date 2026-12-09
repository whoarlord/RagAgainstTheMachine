import os
import pathlib
import shutil
import json
from src.Domain.Models import MinimalSource


class ProcessedFiles:
    def __init__(self):
        folder = os.getenv("PROCESSED_DIR")
        if not folder:
            raise ValueError("PROCESSED_DIR is not set")
        self.base = pathlib.Path(folder).resolve()      # una sola vez
        self.chunks_file = os.getenv("CHUNKS_FILE", "chunks.jsonl")
        self.tokenized_file = os.getenv("INDEX_FILE", "index.jsonl")

    def _resolve(self, file_path: str) -> pathlib.Path:
        path = (self.base / file_path).resolve()        # por petición
        if not path.is_relative_to(self.base):
            raise ValueError(f"Path escapes the folder: {file_path}")
        return path

    def _save_path(self, file_path: str) -> pathlib.Path:
        path = self._resolve(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def save_text(self, file_path: str, data: str) -> int:
        path = (self.base / file_path).resolve()

        if not path.is_relative_to(self.base):
            raise ValueError(f"Path escapes the docs folder: {file_path}")
        if not path.is_file():
            raise FileNotFoundError(f"The file doesn't exist: {file_path}")

        return path.write_text(data, encoding="utf-8")

    def append_jsonl(self, file_path: str, items: list | dict) -> None:
        path = self._save_path(file_path)
        with path.open("a", encoding="utf-8") as f:
            if (isinstance(items, list)):
                for item in items:
                    f.write(json.dumps(item, ensure_ascii=False) + "\n")
            elif (isinstance(items, dict)):
                f.write(json.dumps(items, ensure_ascii=False) + "\n")

    def delete_folder_files(self):
        if self.base.exists():
            shutil.rmtree(self.base)
        self.base.mkdir(parents=True, exist_ok=True)

    def get_chunk_file(self) -> list[MinimalSource]:
        path = (self.base / self.chunks_file).resolve()
        with path.open(encoding="utf-8") as f:
            return [MinimalSource(**json.loads(line))
                    for line in f if line.strip()]

    def get_tokenized_file(self)-> list[dict[str, float]]:
        path = (self.base / self.tokenized_file).resolve()
        with path.open(encoding="utf-8") as f:
            return [line for line in f if line.strip()]
