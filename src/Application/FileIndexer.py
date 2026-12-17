from src.Infrastructure.File import ProcessedFiles, CorpusReader, PathParser
from src.Domain import MinimalSource
from tqdm import tqdm
import ast
import re
from collections import Counter
import math


class FileIndexer:
    def __init__(self, corpus_reader: CorpusReader,
                 processed_files: ProcessedFiles):
        self.corpus_reader = corpus_reader
        self.processed_files = processed_files

    def index_file(self, max_chunk_size: int, file: str):
        file_text = self.corpus_reader.get_file(file)
        start = 0
        while start < len(file_text):
            end = start + max_chunk_size
            text = file_text[start:end]
            yield MinimalSource(file_path=file, first_character_index=start,
                                last_character_index=start + len(text))
            start = end

    def process_files(self, max_chunk_size: int, files_path: list[str] = []):
        self.processed_files.delete_folder_files()
        if (len(files_path) == 0):
            files_path = PathParser.list_files(self.corpus_reader.get_folder())
        for file in tqdm(files_path, desc="Chunking"):
            chunks = self.get_chunks_by_file(max_chunk_size, file)
            self.processed_files.append_jsonl(self.processed_files.chunks_file, chunks)

        chunks = self.processed_files.get_chunk_file()
        doc_lengths = [len(re.findall(r'\w+', c.get_text().lower())) for c in chunks]
        avgdl = sum(doc_lengths) / len(doc_lengths)
        df = Counter()
        N = len(chunks)
        for chunk in chunks:
            tokens = re.findall(r'\w+', chunk.get_text().lower())
            df.update(set(tokens))
        for chunk in tqdm(chunks, desc="Tokenizing"):
            tokenized = self._bm_indexing(chunk, avgdl, N, df)
            self.processed_files.append_jsonl(self.processed_files.tokenized_file, tokenized)

    def get_chunks_by_file(self, max_chunk_size: int, file: str):
        if file.endswith('.py'):
            chunks = [chunk.model_dump() for chunk in self.chunking_python_file(max_chunk_size, file)]
        elif file.endswith('.md'):
            chunks = [chunk.model_dump() for chunk in self.chunking_md_file(max_chunk_size, file)]
        else:
            chunks = [chunk.model_dump() for chunk in self.chunking_file(max_chunk_size, file)]
        return chunks

    def chunking_md_file(self, max_chunk_size: int, file: str):
        file_text = self.corpus_reader.get_file(file)
        return self.md_chunking(max_chunk_size, file, file_text, 1)

    def md_chunking(self, max_chunk_size: int, file: str,
                    file_text: str, level: int):
        chunks = []
        matches = list(re.finditer(r'^#{1,' + str(level) + '}\s+(.*)$',
                                   file_text, re.MULTILINE))
        for i, match in enumerate(matches):
            start = match.start()
            last = matches[i + 1].start() if i + 1 < len(matches) else len(file_text)
            actual_text = file_text[start:last]
            if (len(matches) == 1 or level > 5):
                end = min(start + max_chunk_size, last)
                chunks.extend(self._iterate_over_char(file_text, start, end,
                                                      last, max_chunk_size,
                                                      file))
                break
            elif (len(actual_text) < max_chunk_size):
                chunks.append(MinimalSource(file_path=file,
                              first_character_index=start,
                              last_character_index=last))
            else:
                chunks.extend(self.md_chunking(max_chunk_size, file,
                                               actual_text, level + 1))
        return chunks

    def chunking_python_file(self, max_chunk_size: int, file: str):
        file_text = self.corpus_reader.get_file(file)
        line_starts = [0]
        for line in file_text.splitlines(keepends=True):
            line_starts.append(line_starts[-1] + len(line))
        tree = ast.parse(file_text)
        return self.python_chunking(max_chunk_size, file, file_text, tree.body, line_starts)

    def python_chunking(self, max_chunk_size: int, file: str, file_text: str, body, line_starts: list):
        chunks = []
        for node in body:
            if (type(node).__name__ == 'FunctionDef'
                or type(node).__name__ == 'AsyncFunctionDef'
                or type(node).__name__ == 'ClassDef'):
                start = line_starts[node.lineno - 1]
                end = line_starts[node.end_lineno]
                if (end > max_chunk_size):
                    chunks.extend(self.python_chunking(max_chunk_size, file, file_text, node.body, line_starts))
                else:
                    chunks.append(self.create_chunk(file, file_text, start, end))
        return chunks

    def _iterate_over_char(self, file_text: str, start: int, end: int, last: int, max_chunk_size: int, file: str):
        while start < last:
            full_file_path = PathParser.get_full_path(file,
                                                      self.corpus_reader.
                                                      get_folder())
            text = file_text[start:end]
            yield MinimalSource(file_path=full_file_path,
                                first_character_index=start,
                                last_character_index=start + len(text))
            start = end
            end = min(start + max_chunk_size, last)

    def create_chunk(self, file: str, file_text: str, start: str, end: str):
        full_file_path = PathParser.get_full_path(file, self.corpus_reader.get_folder())
        text = file_text[start:end]
        return MinimalSource(file_path=full_file_path,
                            first_character_index=start,
                            last_character_index=start + len(text))

    def _bm_indexing(self, chunk: MinimalSource, avgdl: float, N: int, df: Counter):
        text = chunk.get_text()
        tokens = re.findall(r'\w+', text.lower())
        frecuencias = Counter(tokens)
        b = 0.75
        k1 = 1.5
        doc_len = len(tokens)
        tokenized = {}
        for word, freq in frecuencias.items():
            idf = math.log((N - df[word] + 0.5) / (df[word] + 0.5) + 1)
            tf = freq * (k1 + 1) / (freq + k1 * (1 - b + b * doc_len / avgdl))
            tokenized[word] = idf * tf
        return tokenized
