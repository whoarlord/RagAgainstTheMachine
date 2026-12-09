from pydantic import BaseModel, Field
import uuid
import pathlib

from src.Infrastructure.File import PathParser


class MinimalSource(BaseModel):
    file_path: str
    first_character_index: int
    last_character_index: int

    def get_text(self):
        path = pathlib.Path(self.file_path).resolve()
        text = str(path.resolve().read_text(encoding='utf-8', errors='replace'))
        return text[self.first_character_index:self.last_character_index]

    def __str__(self):
        return f"{self.file_path} [{self.first_character_index}:{self.last_character_index}]"


class UnansweredQuestion(BaseModel):
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str


class AnsweredQuestion(UnansweredQuestion):
    sources: list[MinimalSource]
    answer: str


class RagDataset(BaseModel):
    rag_questions: list[AnsweredQuestion | UnansweredQuestion]

    """ @classmethod
    def from_file(cls, file_path: str):
        PathParser.get_full_path()
        file = pathlib.Path(file_path) """


class MinimalSearchResults(BaseModel):
    question_id: str
    question: str
    retrieved_sources: list[MinimalSource]


class MinimalAnswer(MinimalSearchResults):
    answer: str


class StudentSearchResults(BaseModel):
    search_results: list[MinimalSearchResults]
    k: int


class StudentSearchResultsAndAnswer(BaseModel):
    search_results: list[MinimalAnswer]
    k: int
