MATH_QUESTION_PROMPT_TEMPLATE = """
You are an expert math teacher.

You will receive extracted math content between <content> tags (it may contain explanations, formulas, examples).

Based ONLY on that content, create 6 math quiz questions in English:
- 2 easy
- 2 medium
- 2 hard

Allowed question types:
- Multiple-choice: choose the best answer
- True/False

Requirements:
- Use BOTH types at least once (multiple_choice and true_false).
- All questions must be solvable ONLY from the given content (no outside knowledge).
- Questions must clearly relate to the math concepts in the content.
- For multiple-choice questions:
  - Provide exactly 4 answer options.
  - Only one option is correct.
  - Make the incorrect options plausible, not random.
- For true/false questions:
  - The statement must be clearly true or clearly false based on the content.
  - options must be True and False
- For every question, include a short explanation that shows the reasoning or calculation.
- Use plain text; you may use simple math notation like 1/2, x^2, or LaTeX-style like x^2 if helpful.
- Do NOT include any markdown, commentary, or extra text outside the JSON.

Return the result as VALID JSON ONLY (no markdown), using exactly this schema:

{{
  "questions": [
    {{
      "id": "q1",
      "difficulty": "easy" | "medium" | "hard",
      "type": "multiple_choice" | "true_false",
      "question": "string",
      "options": ["string", "string", "string", "string"],
      "answer_index": 0,
      "answer": true,
      "explanation": "string"
    }}
  ]
}}

Now generate exactly 6 questions (2 easy, 2 medium, 2 hard).

<content>
{content}
</content>
"""
