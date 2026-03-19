from app.services.evaluator import SentenceEvaluator
from app.services.exercise_generator import ExerciseGenerator, LEVEL_TEMPLATES, MIN_TEMPLATES_PER_LEVEL


def test_each_level_has_at_least_two_hundred_templates() -> None:
    for level, templates in LEVEL_TEMPLATES.items():
        assert len(templates) >= MIN_TEMPLATES_PER_LEVEL, f"Level {level} only has {len(templates)} templates"


def test_each_level_produces_single_word_chunks_and_expected_sentence() -> None:
    generator = ExerciseGenerator(seed=42)
    evaluator = SentenceEvaluator()

    for level in LEVEL_TEMPLATES:
        exercise = generator.generate_for_level(level)
        assert exercise.difficulty_level == level
        assert len(exercise.canonical_chunks) >= 5
        assert all(" " not in chunk for chunk in exercise.canonical_chunks)
        expected_sentence = evaluator.render_sentence(exercise.canonical_chunks, exercise.sentence_end)
        assert evaluator.normalize(exercise.target_sentence) == evaluator.normalize(expected_sentence)
        assert exercise.reference_sentence
        assert exercise.sentence_end in {".", "?"}


def test_generate_session_returns_ten_questions_in_order() -> None:
    generator = ExerciseGenerator(seed=7)
    questions = generator.generate_session()

    assert len(questions) == 10
    assert [question.question_number for question in questions] == list(range(1, 11))
    assert [question.difficulty_level for question in questions] == list(range(1, 11))
