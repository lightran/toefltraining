from app.services.evaluator import SentenceEvaluator


def test_evaluator_accepts_correct_order_with_hidden_question_mark() -> None:
    evaluator = SentenceEvaluator()
    canonical = ["Can", "you", "tell", "me", "when", "she", "arrives"]
    user_chunks = [" Can ", "you", "tell", "me", "when", "she", "arrives "]

    result = evaluator.evaluate(user_chunks, canonical, sentence_end="?")

    assert result.is_correct is True
    assert result.correct_sentence.endswith("?")


def test_evaluator_rejects_wrong_chunk_order() -> None:
    evaluator = SentenceEvaluator()
    canonical = ["The", "revised", "safety", "protocol", "was", "adopted"]
    wrong = ["The", "safety", "revised", "protocol", "was", "adopted"]

    result = evaluator.evaluate(wrong, canonical, sentence_end=".")

    assert result.is_correct is False
    assert "out of order" in result.word_order_issues.lower()
