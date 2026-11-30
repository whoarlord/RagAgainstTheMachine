from src.Infrastructure.FileParser import FileParser
import re
import json


class QuerySearcher:
    def __init__(self, file_parser: FileParser, chunks_file: str,
                 tokenized_file: str):
        self.file_parser = file_parser
        self.chunks_file = chunks_file
        self.tokenized_file = tokenized_file

    def search(self, query: str, k: int):
        query_words = re.findall(r'\w+', query)
        chunks = self.file_parser.get_chunk_file(self.chunks_file)
        tokens = self.file_parser.get_tokenized_file(self.tokenized_file)
        print(f"query words: {query_words}")
        scores = []
        for i, token in enumerate(tokens):
            token = json.loads(token)
            score = sum(token.get(word, 0) for word in query_words)
            scores.append((score, i))
        scores.sort(reverse=True)
        results = []
        for i in range(k):
            [score, chunk_index] = scores[i]
            chunk = chunks[chunk_index]
            results.append(chunk)
            print(chunk)
