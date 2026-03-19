from __future__ import annotations

from dataclasses import dataclass
from itertools import product
import random
from uuid import uuid4


@dataclass(frozen=True)
class QuestionTemplate:
    level: int
    topic: str
    grammar_pattern: str
    reference_sentence: str
    canonical_chunks: list[str]


@dataclass(frozen=True)
class GeneratedExercise:
    exercise_id: str
    difficulty: str
    difficulty_level: int
    question_number: int | None
    reference_sentence: str
    target_sentence: str
    shuffled_chunks: list[str]
    canonical_chunks: list[str]
    sentence_end: str
    grammar_pattern: str
    topic: str
    estimated_difficulty: float


MIN_TEMPLATES_PER_LEVEL = 200


def _build_templates(level: int, topic: str, grammar_pattern: str, references: list[str], chunk_builders: list[list[str]]) -> list[QuestionTemplate]:
    unique_templates: dict[tuple[str, tuple[str, ...]], QuestionTemplate] = {}
    for reference, chunks in product(references, chunk_builders):
        key = (reference, tuple(chunks))
        unique_templates[key] = QuestionTemplate(
            level=level,
            topic=topic,
            grammar_pattern=grammar_pattern,
            reference_sentence=reference,
            canonical_chunks=list(chunks),
        )

    templates = list(unique_templates.values())
    if len(templates) < MIN_TEMPLATES_PER_LEVEL:
        raise ValueError(f"Level {level} only has {len(templates)} templates")
    return templates


def _build_level_templates() -> dict[int, list[QuestionTemplate]]:
    level_1_references = [
        "We should leave soon if we want good seats.",
        "Do we still have time to grab coffee first?",
        "I do not want us to miss the opening announcement.",
        "The schedule looked tighter than I expected.",
        "Let me know whether we need to hurry.",
        "I am trying to figure out how much time we have left.",
    ]
    level_1_subjects = [
        "The movie",
        "The club meeting",
        "The guest lecture",
        "The review session",
        "The campus tour",
        "The bus",
    ]
    level_1_verbs = ["starts", "begins", "leaves", "opens", "gets underway", "kicks off"]
    level_1_times = ["in ten", "in fifteen", "in twenty", "at noon", "at one", "at two"]
    level_1_endings = ["minutes.", "sharp.", "this afternoon.", "this evening.", "tomorrow morning.", "on campus."]
    level_1_chunks = [[subject, verb, time, ending] for subject, verb, time, ending in product(level_1_subjects, level_1_verbs, level_1_times, level_1_endings)]

    level_2_references = [
        "I called you twice this afternoon.",
        "Why did you not answer my text earlier?",
        "I thought you would see the notification right away.",
        "You usually notice calls from me.",
        "I was surprised you did not reply sooner.",
        "I sent the message before class started.",
    ]
    level_2_subjects = ["I"]
    level_2_verbs = ["did not hear", "did not notice", "did not see", "did not check", "could not answer", "missed"]
    level_2_objects = ["my phone", "your message", "the alert", "that text", "the call", "the voicemail"]
    level_2_contexts = ["during the lab session.", "during the staff meeting.", "while I was driving.", "during class.", "until after lunch.", "until I got home."]
    level_2_chunks = [[subject, verb, obj, context] for subject, verb, obj, context in product(level_2_subjects, level_2_verbs, level_2_objects, level_2_contexts)]

    level_3_references = [
        "My roommate is still unsure about the apartment policy.",
        "We need to decide on our trip plans tonight.",
        "The office rules seem a little confusing.",
        "My friend wanted to confirm the plan before Friday.",
        "I told her to ask before making arrangements.",
        "The schedule depends on what the office allows.",
    ]
    level_3_leads = ["She asked", "He wanted to know", "I needed to check", "We were wondering", "My friend asked", "They wanted to confirm"]
    level_3_subjects = ["whether we", "whether I", "whether they", "whether the office", "whether our group", "whether students"]
    level_3_verbs = ["could invite", "could leave", "could bring", "would allow", "could reserve", "would accept"]
    level_3_endings = ["friends over.", "a guest tonight.", "the forms online.", "extra chairs.", "the room early.", "late arrivals."]
    level_3_chunks = [[lead, subject, verb, ending] for lead, subject, verb, ending in product(level_3_leads, level_3_subjects, level_3_verbs, level_3_endings)]

    level_4_references = [
        "I always forget the grocery store schedule.",
        "I need to stop by the professor's office tomorrow.",
        "The website did not make the hours very clear.",
        "I was trying to plan the rest of my afternoon.",
        "Could you help me check the schedule?",
        "I do not remember the exact time anymore.",
    ]
    level_4_leads = ["I wanted to know", "Can you tell me", "Do you remember", "I was wondering", "Could you remind me", "I need to check"]
    level_4_wh_clauses = ["when the store", "when she", "when the office", "when the lab", "when the library", "when the gym"]
    level_4_verbs = ["closes on", "opens on", "holds office hours on", "starts appointments on", "stops taking visitors on", "accepts returns on"]
    level_4_endings = ["Mondays?", "Tuesdays?", "Wednesdays?", "Thursdays?", "Fridays?", "weekends?"]
    level_4_chunks = [[lead, wh_clause, verb, ending] for lead, wh_clause, verb, ending in product(level_4_leads, level_4_wh_clauses, level_4_verbs, level_4_endings)]

    level_5_references = [
        "I might need help getting downtown tomorrow.",
        "I still need a calculator for the quiz.",
        "I am trying to arrange a ride after class.",
        "The assignment is due before the office closes.",
        "I may need to borrow something for the afternoon.",
        "I wanted to ask before I made other plans.",
    ]
    level_5_leads = ["Could you tell me", "Do you know", "Can you check", "Would you mind telling me", "Could you let me know", "Can you say"]
    level_5_subjects = ["if you", "if Maya", "if the office", "if your roommate", "if the driver", "if the tutor"]
    level_5_verbs = ["can give", "can lend", "can send", "can bring", "can hold", "can save"]
    level_5_endings = ["me a ride?", "me the notes?", "me the file?", "me a charger?", "a copy for me?", "a seat for us?"]
    level_5_chunks = [[lead, subject, verb, ending] for lead, subject, verb, ending in product(level_5_leads, level_5_subjects, level_5_verbs, level_5_endings)]

    level_6_references = [
        "I cannot remember where I put my keys.",
        "I thought my sweater might still be nearby.",
        "I checked a few places already.",
        "The item has to be somewhere around here.",
        "I looked before I came downstairs.",
        "I still have not found the thing I lost.",
    ]
    level_6_subjects = ["I"]
    level_6_verbs = ["have not found", "have not seen", "could not locate", "still have not spotted", "did not notice", "have not come across"]
    level_6_objects = ["it", "them", "my keys", "my jacket", "that folder", "the charger"]
    level_6_endings = ["in my backpack or my desk.", "in the closet or the car.", "in my locker or my bag.", "under the couch or the table.", "by the printer or the stairs.", "near the counter or the door."]
    level_6_chunks = [[subject, verb, obj, ending] for subject, verb, obj, ending in product(level_6_subjects, level_6_verbs, level_6_objects, level_6_endings)]

    level_7_references = [
        "I heard Daniel is changing apartments next month.",
        "Jin finally accepted a summer internship.",
        "Someone mentioned the move during lunch.",
        "I did not realize the plan had changed.",
        "The update caught me by surprise.",
        "I wanted a little more detail about it.",
    ]
    level_7_leads = ["I was curious", "I wanted to ask", "I needed to know", "I was wondering", "I hoped to learn", "I wanted more detail"]
    level_7_preps = ["about where", "about which office", "about what city", "about which company", "about what neighborhood", "about which campus"]
    level_7_subjects = ["he was", "she was", "they were", "the team was", "our advisor was", "the group was"]
    level_7_endings = ["moving next month.", "working this summer.", "staying after graduation.", "meeting the clients.", "living this fall.", "training this year."]
    level_7_chunks = [[lead, prep, subject, ending] for lead, prep, subject, ending in product(level_7_leads, level_7_preps, level_7_subjects, level_7_endings)]

    level_8_references = [
        "Your neighbors seem pretty considerate.",
        "It sounds like your study group is reliable.",
        "The people in that building are surprisingly thoughtful.",
        "I noticed they usually help one another.",
        "That group has a good reputation around campus.",
        "I have heard positive things about them before.",
    ]
    level_8_subjects = ["The neighbors", "The classmates", "The students", "The workers", "The volunteers", "The residents"]
    level_8_relative_clauses = ["who live upstairs", "who sit near me", "who work evenings", "who share the office", "who use the lab", "who joined the project"]
    level_8_verbs = ["usually keep", "always share", "often leave", "regularly bring", "consistently return", "carefully organize"]
    level_8_endings = ["their music low.", "their notes after class.", "the room tidy.", "extra snacks for everyone.", "borrowed books on time.", "the supplies by topic."]
    level_8_chunks = [[subject, relative_clause, verb, ending] for subject, relative_clause, verb, ending in product(level_8_subjects, level_8_relative_clauses, level_8_verbs, level_8_endings)]

    level_9_references = [
        "Your manager mentioned changing the closing shift.",
        "I heard the presentation schedule changed again.",
        "The team seemed frustrated about the update.",
        "Someone said the plan had to be revised.",
        "I only heard part of the explanation.",
        "The reason still is not clear to me.",
    ]
    level_9_leads = ["I wanted to know", "She explained", "We still do not know", "Can you tell me", "I was trying to understand", "They never said"]
    level_9_wh_clauses = ["why the manager", "why our group", "why the driver", "why the office", "why the professor", "why the team"]
    level_9_verbs = ["could not stay", "had to present", "left so early", "changed the date", "closed the room", "moved the meeting"]
    level_9_endings = ["late tonight.", "earlier than expected.", "before lunch.", "at the last minute.", "without warning.", "during the break."]
    level_9_chunks = [[lead, wh_clause, verb, ending] for lead, wh_clause, verb, ending in product(level_9_leads, level_9_wh_clauses, level_9_verbs, level_9_endings)]

    level_10_references = [
        "I need a place where I can get my hair trimmed quickly.",
        "My phone screen cracked this morning, and I need it fixed fast.",
        "I am looking for a service that can help today.",
        "I do not have time to go very far.",
        "Someone recommended a place near the station.",
        "I just need a reliable option before the day ends.",
    ]
    level_10_subjects = ["The barber shop", "The repair place", "The tailor", "The copy center", "The print shop", "The clinic"]
    level_10_locations = ["across from the station", "next to the pharmacy", "behind the library", "near the bus stop", "beside the food court", "on the corner"]
    level_10_verbs = ["takes walk-ins", "can replace it", "accepts same-day orders", "stays open", "handles quick repairs", "offers appointments"]
    level_10_endings = ["after three.", "before five.", "until six.", "this afternoon.", "without a reservation.", "on weekdays."]
    level_10_chunks = [[subject, location, verb, ending] for subject, location, verb, ending in product(level_10_subjects, level_10_locations, level_10_verbs, level_10_endings)]

    return {
        1: _build_templates(1, "plans", "simple future time statement", level_1_references, level_1_chunks),
        2: _build_templates(2, "messages", "negative past statement", level_2_references, level_2_chunks),
        3: _build_templates(3, "daily decisions", "noun clause with whether", level_3_references, level_3_chunks),
        4: _build_templates(4, "schedules", "embedded wh-clause", level_4_references, level_4_chunks),
        5: _build_templates(5, "requests", "indirect yes/no question", level_5_references, level_5_chunks),
        6: _build_templates(6, "lost items", "negative statement with alternatives", level_6_references, level_6_chunks),
        7: _build_templates(7, "updates", "embedded wh-clause with preposition", level_7_references, level_7_chunks),
        8: _build_templates(8, "people", "relative clause with who", level_8_references, level_8_chunks),
        9: _build_templates(9, "reasons", "noun clause with why", level_9_references, level_9_chunks),
        10: _build_templates(10, "services", "service recommendation with location detail", level_10_references, level_10_chunks),
    }


LEVEL_TEMPLATES = _build_level_templates()


def _shuffle_chunks(rng: random.Random, canonical_chunks: list[str]) -> list[str]:
    shuffled = canonical_chunks[:]
    while True:
        rng.shuffle(shuffled)
        if shuffled != canonical_chunks:
            return shuffled



def _sentence_from_phrase_chunks(chunks: list[str]) -> str:
    sentence = " ".join(chunks)
    return sentence.replace(" ,", ",").replace(" .", ".").replace(" ?", "?")



def _extract_sentence_end(sentence: str) -> str:
    if sentence and sentence[-1] in ".?!":
        return sentence[-1]
    return ""



def _render_sentence(chunks: list[str], sentence_end: str) -> str:
    body = " ".join(chunks).strip()
    if not body:
        return ""
    return f"{body}{sentence_end}" if sentence_end else body



def _tokenize_sentence(sentence: str) -> tuple[list[str], str]:
    sentence_end = _extract_sentence_end(sentence)
    body = sentence[:-1] if sentence_end else sentence
    return body.split(), sentence_end


class ExerciseGenerator:
    def __init__(self, seed: int | None = None):
        self.rng = random.Random(seed)

    def _from_template(self, template: QuestionTemplate, question_number: int | None = None) -> GeneratedExercise:
        sentence = _sentence_from_phrase_chunks(template.canonical_chunks)
        canonical_tokens, sentence_end = _tokenize_sentence(sentence)
        return GeneratedExercise(
            exercise_id=uuid4().hex,
            difficulty="hard",
            difficulty_level=template.level,
            question_number=question_number,
            reference_sentence=template.reference_sentence,
            target_sentence=_render_sentence(canonical_tokens, sentence_end),
            shuffled_chunks=_shuffle_chunks(self.rng, canonical_tokens),
            canonical_chunks=canonical_tokens,
            sentence_end=sentence_end,
            grammar_pattern=template.grammar_pattern,
            topic=template.topic,
            estimated_difficulty=float(template.level),
        )

    def generate(self) -> GeneratedExercise:
        level = self.rng.choice(list(LEVEL_TEMPLATES.keys()))
        template = self.rng.choice(LEVEL_TEMPLATES[level])
        return self._from_template(template)

    def generate_for_level(self, level: int, question_number: int | None = None) -> GeneratedExercise:
        if level not in LEVEL_TEMPLATES:
            raise ValueError(f"Unsupported level: {level}")
        template = self.rng.choice(LEVEL_TEMPLATES[level])
        return self._from_template(template, question_number=question_number or level)

    def generate_session(self, total_questions: int = 10) -> list[GeneratedExercise]:
        levels = list(range(1, total_questions + 1))
        return [self.generate_for_level(level, question_number=index + 1) for index, level in enumerate(levels)]
