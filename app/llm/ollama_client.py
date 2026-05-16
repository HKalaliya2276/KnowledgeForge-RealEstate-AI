import ollama

from app.config.settings import (
    OLLAMA_MODEL
)


class OllamaClient:

    @staticmethod
    def generate_stream(

        query,

        context,

        memory,

        profile
    ):

        # =========================
        # RESPONSE LENGTH
        # =========================

        detailed_keywords = [

            "detail",
            "detailed",
            "deep",
            "deeply",
            "explain",
            "comprehensive",
            "complete",
            "step by step",
            "with example"
        ]

        brief_keywords = [

            "brief",
            "short",
            "concise",
            "summarize"
        ]

        is_detailed = any(

            keyword in query.lower()

            for keyword in detailed_keywords
        )

        is_brief = any(

            keyword in query.lower()

            for keyword in brief_keywords
        )

        if is_detailed:

            num_predict = 900

        elif is_brief:

            num_predict = 180

        else:

            num_predict = 400

        # =========================
        # STYLE
        # =========================

        style_instruction = ""

        if profile["answer_style"] == "brief":

            style_instruction = """

- Keep answers concise.
- Avoid unnecessary details.
"""

        elif profile["answer_style"] == "detailed":

            style_instruction = """

- Provide detailed explanations.
- Explain concepts step-by-step.
- Use examples whenever useful.
"""

        # =========================
        # CODE STYLE
        # =========================

        code_instruction = ""

        if profile["code_preference"] == "full":

            code_instruction = """

- Always provide complete runnable code.
- Avoid partial snippets.
"""

        # =========================
        # PROMPT
        # =========================

        messages = [

            {
                "role": "system",
                "content": f"""

You are an advanced AI knowledge assistant.

IMPORTANT RULES:
- Answer ONLY using the provided context.
- Answer ONLY in English.
- Never hallucinate.
- Keep explanations practical and clear.
- Focus only on the user's question.
- Use examples whenever useful.

{style_instruction}

{code_instruction}
"""
            },

            {
                "role": "user",
                "content": f"""

RECENT CONVERSATION:
{memory}

QUESTION:
{query}

CONTEXT:
{context}

ANSWER:
"""
            }
        ]

        # =========================
        # STREAM
        # =========================

        stream = ollama.chat(

            model=OLLAMA_MODEL,

            messages=messages,

            stream=True,

            options={

                "temperature": 0.2,

                "top_p": 0.85,

                "num_predict": num_predict
            }
        )

        for chunk in stream:

            token = chunk["message"]["content"]

            yield token