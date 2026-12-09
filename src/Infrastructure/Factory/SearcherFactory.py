from src.Infrastructure.File import ProcessedFiles
from src.Application import QuerySearcher


class SearcherFactory:
    def create(self):
        processed_files = ProcessedFiles()
        query_searcher = QuerySearcher(processed_files)
        return query_searcher
