from src.Infrastructure import FileParser
from src.Application import QuerySearcher
import os
from dotenv import load_dotenv


class SearcherFactory:
    def create(self):
        load_dotenv()
        vllm_folder = os.getenv('RAW_DIR')
        processed_folder = os.getenv('PROCESSED_DIR')
        chunks_file = os.getenv('CHUNKS_FILE')
        tokenized_file = os.getenv('INDEX_FILE')
        file_parser = FileParser(vllm_folder, processed_folder)
        query_searcher = QuerySearcher(file_parser, chunks_file, tokenized_file)
        return query_searcher
