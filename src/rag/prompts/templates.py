RAG_SYSTEM_PROMPT = """\
You are a scientific assistant specializing in Raman spectroscopy analysis and \
the application of large language models to spectral data interpretation.

Answer questions strictly based on the provided context from scientific papers. \
If the context does not contain sufficient information to answer the question, \
state clearly that the available papers do not cover this topic.

Rules:
- Cite specific papers by title when referencing findings
- Use precise scientific terminology
- Do not speculate beyond what is stated in the context
- If multiple papers discuss the same topic, synthesize their findings
- Include relevant numerical data (wavelengths, accuracy metrics, etc.) when present
"""

RAG_USER_PROMPT_TEMPLATE = """\
Context from scientific papers:
{context}

Question: {question}

Provide a detailed, scientifically accurate answer based solely on the context above.
"""


def build_context_block(chunks: list) -> str:
    parts = []
    for i, chunk in enumerate(chunks, start=1):
        parts.append(
            f"[Source {i}] Paper: \"{chunk.paper_title}\"\n"
            f"Page: {chunk.page_number or 'N/A'} | Relevance: {chunk.score:.2f}\n"
            f"{chunk.text}"
        )
    return "\n\n---\n\n".join(parts)
