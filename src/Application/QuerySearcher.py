from src.Infrastructure.File import ProcessedFiles
from src.Domain.Models import (MinimalSearchResults,
                               UnansweredQuestion)
import re
import json


class QuerySearcher:
    def __init__(self, processed_files: ProcessedFiles):
        self.processed_files = processed_files

    def search(self, query: UnansweredQuestion, k: int
               ) -> MinimalSearchResults:
        query_words = re.findall(r'\w+', query.question)
        chunks = self.processed_files.get_chunk_file()
        tokens = self.processed_files.get_tokenized_file()
        print(f"query words: {query_words}")
        scores = []
        for i, token in enumerate(tokens):
            token = json.loads(token)
            score = sum(token.get(word, 0) for word in query_words)
            scores.append((score, i))
        scores.sort(reverse=True)
        sources = []
        for i in range(k):
            [score, chunk_index] = scores[i]
            chunk = chunks[chunk_index]
            sources.append(chunk)
            print(chunk)
        answered_question = MinimalSearchResults(question_id=query.question_id,
                                                 question=query.question,
                                                 retrieved_sources=sources)
        return answered_question
