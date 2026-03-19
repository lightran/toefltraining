from pydantic import BaseModel


class GrammarMistakeStat(BaseModel):
    grammar_pattern: str
    mistakes: int


class StatsResponse(BaseModel):
    total_attempts: int
    correct_rate: float
    average_time_seconds: float
    most_frequent_grammar_pattern_mistakes: list[GrammarMistakeStat]
