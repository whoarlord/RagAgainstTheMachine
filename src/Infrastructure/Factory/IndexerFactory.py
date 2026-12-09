from src.Infrastructure.File import ProcessedFiles, CorpusReader
from src.Application import FileIndexer
import os
from dotenv import load_dotenv


class IndexerFactory:
    def createIndexer(self):
        processed_files = ProcessedFiles()
        corpus_reader = CorpusReader()
        file_indexer = FileIndexer(corpus_reader, processed_files)
        return file_indexer
