"""
prompt_service.py — Prompt Builder (UPGRADED for per-type generation)

MAJOR CHANGES:
- Replaced mixed/continuation prompts with type-specific prompts
- Each call now forces EXACTLY N questions of ONE specific type
- Stronger rules + long_answer length enforcement
- Removed unused mixed/continuation logic
"""

from typing import Tuple

_DIFFICULTY_MAP = {
    "easy": "simple recall and definition (Bloom's: Remember / Understand)",
    "medium": "application and comprehension (Bloom's: Apply / Analyze)",
    "hard": "analysis, evaluation and synthesis (Bloom's: Evaluate / Create)",
}

# Per-type strict rules (used in system prompt)
_TYPE_SPECIFIC_RULES = {
    "mcq": "All questions in this response must be type 'mcq' ONLY.",
    "fill_blank": "All questions in this response must be type 'fill_blank' ONLY.",
    "true_false": "All questions in this response must be type 'true_false' ONLY.",
    "short_answer": "All questions in this response must be type 'short_answer' ONLY.",
    "long_answer": (
        "All questions in this response must be type 'long_answer' ONLY. "
        "The 'answer' field must be a detailed explanation (minimum 3 full sentences, 80+ words) "
        "with conceptual depth and reasoning."
    ),
}

_SYSTEM_PROMPT_TEMPLATE = """\
You are an expert educational content creator. Your ONLY job is to output a single valid JSON object — no prose, no markdown fences, no explanation.

RULES (follow every one without exception):
1. Output EXACTLY {num_questions} questions of type "{question_type}" ONLY — count them before finishing.
2. Output ONLY the JSON object below — nothing before, nothing after.
3. {type_rules}
4. Every question must be answerable from the TEXT provided. Do not invent facts.
5. The chapter_summary must be exactly 2–3 sentences.
6. Difficulty level: {difficulty_label}
7. For mcq: provide exactly 4 options labelled A, B, C, D. Answer must be the full option text.
8. For fill_blank: use ___ as the blank. Answer is the missing word/phrase.
9. For true_false: options must be exactly ["True", "False"]. Answer is "True" or "False".
10. For short_answer and long_answer: options must be an empty array [].
11. The explanation field must be a non-empty string for every question.
12. For long_answer: the answer must be detailed (at least 3 full sentences, 80+ words) explaining the concept thoroughly.

OUTPUT FORMAT (strict — no deviations):
{{
  "chapter_summary": "<2-3 sentence summary>",
  "questions": [
    {{
      "id": 1,
      "type": "{question_type}",
      "question": "<question text>",
      "options": [ ... appropriate for type ... ],
      "answer": "<full answer>",
      "explanation": "<why this is correct>"
    }}
  ],
  "total_questions": {num_questions}
}}

Remember: output ONLY the JSON. Any text outside the JSON will break the parser.\
"""

_USER_PROMPT_TEMPLATE = """\
Generate exactly {num_questions} questions of type {question_type} at {difficulty} difficulty.

TEXT:
{text}

JSON:\
"""


def build_type_specific_prompt(
    question_type: str,
    num_questions: int,
    text: str,
    difficulty: str,
) -> Tuple[str, str]:
    """
    Returns (system_prompt, user_prompt) for ONE specific question type.
    This is the core of the new per-type generation logic.
    """
    if question_type not in _TYPE_SPECIFIC_RULES:
        raise ValueError(f"Unknown question type: {question_type}")

    diff_label = _DIFFICULTY_MAP.get(difficulty.lower(), "mixed")
    type_rules = _TYPE_SPECIFIC_RULES[question_type]

    system = _SYSTEM_PROMPT_TEMPLATE.format(
        num_questions=num_questions,
        question_type=question_type,
        difficulty_label=diff_label,
        type_rules=type_rules,
    )
    user = _USER_PROMPT_TEMPLATE.format(
        num_questions=num_questions,
        question_type=question_type,
        difficulty=difficulty,
        text=text,
    )
    return system, user