from typing import List, Optional
from pydantic import BaseModel, Field

class TracingItem(BaseModel):
    word: str
    phonetic: str
    meaning_vi: str
    image_keyword: str

class MatchingPair(BaseModel):
    id: int
    left_column_word: str
    right_column_match: str
    correct_match_letter: str

class MCQQuestion(BaseModel):
    id: int
    question_stem: str
    options: List[str] = Field(..., min_length=4, max_length=4)
    correct_option_index: int = Field(..., ge=0, le=3)
    explanation_vi: str

class FillBlankItem(BaseModel):
    id: int
    sentence_with_blank: str
    correct_word: str
    first_letter_hint: str

class FillBlankSection(BaseModel):
    word_bank: List[str]
    questions: List[FillBlankItem]

class ScrambleItem(BaseModel):
    id: int
    scrambled_text: str
    correct_sentence: str

class ReadingQuestion(BaseModel):
    id: int
    question: str
    answer: str

class ReadingSection(BaseModel):
    passage_title: str
    passage_text: str
    questions: List[ReadingQuestion]

class WorksheetSchema(BaseModel):
    worksheet_title: str
    book_series: str
    grade: int
    unit_topic: str
    audio_vocabulary_list: List[str]
    tracing_section: Optional[List[TracingItem]] = None
    matching_section: List[MatchingPair]
    mcq_section: List[MCQQuestion]
    fill_blank_section: FillBlankSection
    scramble_section: List[ScrambleItem]
    reading_section: Optional[ReadingSection] = None