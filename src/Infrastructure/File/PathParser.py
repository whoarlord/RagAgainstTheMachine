import pathlib


class PathParser:
    @staticmethod
    def get_full_path(file_path: str, folder: pathlib.Path) -> str:
        base = folder.resolve()
        path = (base / file_path).resolve()
        dir = pathlib.Path.cwd()
        return str(path.relative_to(dir))
    
    @staticmethod
    def list_files(folder: pathlib.Path) -> list[str]:
        out = []
        for pattern in ("vllm-0.10.1/**/*.md", "vllm-0.10.1/**/*.py"):
            out += [str(p.relative_to(folder))
                    for p in folder.glob(pattern) if p.is_file()]
        return sorted(out)
