"""
Auto Title Generator - generates short conversation titles using the LLM.
"""

from app.llm_interface import query_llm


async def generate_title(first_message: str) -> str:
    """
    Generate a short 3-5 word title for a conversation
    based on the first user message.
    """
    prompt = (
        f"Generate a short 3 to 5 word title for a conversation that begins with "
        f"this message. Return ONLY the title, nothing else.\n\n"
        f"Message: {first_message}\n\nTitle:"
    )

    try:
        title = await query_llm(prompt, model="mistral")
        # Clean the title
        title = title.strip().strip('"').strip("'").strip()
        # Ensure reasonable length
        words = title.split()
        if len(words) > 7:
            title = " ".join(words[:5])
        if not title:
            title = "New Conversation"
        return title
    except Exception:
        # Fallback: use first few words of the message
        words = first_message.split()[:5]
        return " ".join(words) + ("..." if len(first_message.split()) > 5 else "")
