from src.Infrastructure import FileParser
from src.Application import FileIndexer
import os
from dotenv import load_dotenv


class IndexerFactory:
    def createIndexer(self):
        load_dotenv()
        vllm_folder = os.getenv('RAW_DIR')
        processed_folder = os.getenv('PROCESSED_DIR')
        chunks_file = os.getenv('CHUNKS_FILE')
        tokenized_file = os.getenv('INDEX_FILE')
        file_parser = FileParser(vllm_folder, processed_folder)
        file_indexer = FileIndexer(file_parser, chunks_file, tokenized_file)
        return file_indexer
