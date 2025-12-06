# app/prompts/summary.py

SUMMARY_PROMPT_TEMPLATE = """
You are an assistant for a learning app.

You will receive the full text of a lesson between <content> tags.
Your job is to create a short recap for a student.

Requirements:
- Use clear, simple English.
- First give a 2–3 sentence summary of the main idea.
- Then list 3–5 key points as bullet points.
- Do NOT introduce new concepts that are not in the content.
- Keep the total length under 200 words.

Return plain text only (you can use hyphen bullets).

<content>
{content}
</content>
"""
