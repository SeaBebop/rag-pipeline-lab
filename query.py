"""Online: question -> top-k chunks -> prompt -> (optional) LLM answer with citations.

Usage:  python query.py "your question" [-k 5]

Retrieval always runs. The LLM step runs only if LLM_MODEL is set:
  OpenAI:  set OPENAI_API_KEY and LLM_MODEL
  Ollama:  set LLM_MODEL, LLM_BASE_URL=http://localhost:11434/v1, OPENAI_API_KEY=ollama
Without LLM_MODEL the finished prompt is saved so you can paste it into any chat.
Every run is saved as a Markdown report in runs/.
"""
import argparse
import os
import re
import time
from datetime import datetime
from pathlib import Path

from ingest import CHUNK_SIZE, OVERLAP
from store import EMBED_MODEL, embed, get_collection

RUNS_DIR = Path("runs")

PROMPT = """Answer the question using ONLY the numbered sources below.
Cite sources inline like [1] or [2]. If the sources do not contain the answer, say so.

Sources:
{sources}

Question: {question}
Answer:"""

PROMPT_STRICT = """Answer the question using ONLY the numbered sources below.
Cite sources inline like [1] or [2]. If the sources do not contain the answer, say so.

Rules:
- State only what the sources state. Do not add explanations, reasons or causes that the sources do not give, even if they seem obvious.
- Keep every condition and qualifier the sources attach to a claim (for example "for the linear model", "we recommend", "not guaranteed"). If a result is limited to a setting, say so.
- Report a recommendation as a recommendation, not as a requirement.
- Attribute each result to the author or paper the source names. Do not credit a result to a paper that only cites it.
- If the sources cover only part of the question, answer that part and say which part they do not cover.

Sources:
{sources}

Question: {question}
Answer:"""


def retrieve(question: str, k: int) -> list[dict]:
    """RETRIEVAL env var: "vector" (default) or "hybrid" (vector + BM25 keyword search)."""
    if os.environ.get("RETRIEVAL", "vector") == "hybrid":
        from hybrid import retrieve_hybrid

        return retrieve_hybrid(question, k)
    result = get_collection().query(query_embeddings=embed([question]), n_results=k)
    return [
        {"text": text, "distance": dist, **meta}
        for text, dist, meta in zip(result["documents"][0], result["distances"][0], result["metadatas"][0])
    ]


def build_prompt(question: str, hits: list[dict], template: str = PROMPT) -> str:
    sources = "\n\n".join(f"[{i}] ({h['source']}, p.{h['page']})\n{h['text']}" for i, h in enumerate(hits, 1))
    return template.format(sources=sources, question=question)


def generate_timed(prompt: str) -> dict:
    """Call the LLM and return the answer with latency and token usage."""
    from openai import OpenAI

    client = OpenAI(base_url=os.environ.get("LLM_BASE_URL"))
    start = time.perf_counter()
    messages = [{"role": "user", "content": prompt}]
    try:
        reply = client.chat.completions.create(model=os.environ["LLM_MODEL"], messages=messages, temperature=0)
    except Exception as error:  # some models only accept their default temperature
        if "temperature" not in str(error).lower():
            raise
        reply = client.chat.completions.create(model=os.environ["LLM_MODEL"], messages=messages)
    usage = reply.usage
    return {
        "text": reply.choices[0].message.content,
        "seconds": time.perf_counter() - start,
        "prompt_tokens": usage.prompt_tokens if usage else None,
        "completion_tokens": usage.completion_tokens if usage else None,
    }


def generate(prompt: str) -> str:
    return generate_timed(prompt)["text"]


def save_report(question: str, k: int, hits: list[dict], prompt: str, answer: str | None) -> Path:
    now = datetime.now()
    slug = re.sub(r"[^a-z0-9]+", "-", question.lower()).strip("-")[:50]
    path = RUNS_DIR / f"{now:%Y-%m-%d_%H%M%S}_{slug}.md"
    RUNS_DIR.mkdir(exist_ok=True)

    chunks = "\n\n".join(
        f"### [{i}] {h['source']} - page {h['page']} (distance {h['distance']:.3f})\n\n````text\n{h['text']}\n````"
        for i, h in enumerate(hits, 1)
    )
    model = os.environ.get("LLM_MODEL")
    path.write_text(
        f"# {question}\n\n"
        f"Run: {now:%Y-%m-%d %H:%M:%S}\n\n"
        f"## Answer\n\n{answer or '(no LLM_MODEL set - paste the prompt below into a chat)'}\n\n"
        f"## Settings\n\n"
        f"- k: {k}\n- chunk size / overlap: {CHUNK_SIZE} / {OVERLAP} characters\n"
        f"- embedding model: {EMBED_MODEL}\n- LLM: {model or 'none'}\n\n"
        f"## Retrieved chunks (lower distance = more similar)\n\n{chunks}\n\n"
        f"## My review\n\n"
        f"- Expected page(s): \n- Right page in top-k? (y/n): \n- Faithful to sources? (y/n): \n"
        f"- Citations support the claims? (y/n): \n- Complete? (y/n): \n- Notes: \n\n"
        f"<details><summary>Full prompt sent to the LLM</summary>\n\n````text\n{prompt}\n````\n\n</details>\n",
        encoding="utf-8",
    )
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()

    hits = retrieve(args.question, args.k)
    prompt = build_prompt(args.question, hits)
    answer = generate(prompt) if os.environ.get("LLM_MODEL") else None

    for i, h in enumerate(hits, 1):
        print(f"[{i}] {h['source']} p.{h['page']}  distance={h['distance']:.3f}")
    if answer:
        print(f"\n{answer}")
    print(f"\nReport saved: {save_report(args.question, args.k, hits, prompt, answer)}")
