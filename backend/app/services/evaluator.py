import re
from dataclasses import dataclass


PUNCTUATION_PATTERN = re.compile(r"\s+([,.;:?!])")
WHITESPACE_PATTERN = re.compile(r"\s+")


@dataclass(frozen=True)
class EvaluationResult:
    is_correct: bool
    user_sentence: str
    correct_sentence: str
    grammar_correctness: str
    word_order_issues: str
    punctuation_issues: str


class SentenceEvaluator:
    @staticmethod
    def join_chunks(chunks: list[str]) -> str:
        return " ".join(chunk.strip() for chunk in chunks if chunk.strip())

    @staticmethod
    def render_sentence(chunks: list[str], sentence_end: str = "") -> str:
        body = SentenceEvaluator.join_chunks(chunks)
        if not body:
            return ""
        return f"{body}{sentence_end}" if sentence_end else body

    @staticmethod
    def normalize(sentence: str) -> str:
        collapsed = WHITESPACE_PATTERN.sub(" ", sentence.strip())
        tightened = PUNCTUATION_PATTERN.sub(r"\1", collapsed)
        return tightened.lower()

    def evaluate(self, ordered_chunks: list[str], canonical_chunks: list[str], sentence_end: str = "") -> EvaluationResult:
        user_sentence = self.render_sentence(ordered_chunks, sentence_end)
        correct_sentence = self.render_sentence(canonical_chunks, sentence_end)

        normalized_user = self.normalize(user_sentence)
        normalized_correct = self.normalize(correct_sentence)
        normalized_user_chunks = [self.normalize(chunk) for chunk in ordered_chunks]
        normalized_canonical_chunks = [self.normalize(chunk) for chunk in canonical_chunks]
        exact_chunk_order = normalized_user_chunks == normalized_canonical_chunks
        is_correct = exact_chunk_order and normalized_user == normalized_correct

        punctuation_issues = (
            "Punctuation placement matches the expected sentence."
            if normalized_user == normalized_correct
            else "Check comma or sentence-final punctuation spacing."
        )

        if is_correct:
            grammar_feedback = "The sentence is grammatically correct and matches the intended TOEFL-style structure."
            word_order_feedback = "Chunk order is fully correct."
        else:
            grammar_feedback = "The final sentence does not match the required grammatical structure."
            if normalized_user == normalized_correct:
                word_order_feedback = "The sentence text matches after normalization, but chunk order differs from the canonical answer."
            else:
                word_order_feedback = "At least one chunk is out of order or attached to the wrong clause boundary."

        return EvaluationResult(
            is_correct=is_correct,
            user_sentence=user_sentence,
            correct_sentence=correct_sentence,
            grammar_correctness=grammar_feedback,
            word_order_issues=word_order_feedback,
            punctuation_issues=punctuation_issues,
        )
