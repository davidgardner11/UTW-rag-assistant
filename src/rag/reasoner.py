from __future__ import annotations

import anthropic

from rag.config import MODEL, REASONER_SYSTEM_PROMPT


def generate_answer(
    client: anthropic.Anthropic,
    question: str,
    context: str,
) -> str:
    """Generate a cited answer using the reasoner system prompt and document context."""
    user_message = (
        f"INTERNAL DOCUMENTS:\n\n{context}\n\n---\n\nEMPLOYEE QUESTION: {question}"
    )

    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        system=REASONER_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    return response.content[0].text
