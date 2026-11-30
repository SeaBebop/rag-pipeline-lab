"""Token counting with the embedding model's own tokenizer (all-MiniLM-L6-v2).

The embedder reads at most 256 tokens per input, counting the two special tokens ([CLS] and [SEP]), and silently
drops the rest. These helpers use the same tokenizer file, so counts here match what the embedder sees.
This is a separate tokenizer object from the one inside the embedder, so changing nothing here affects embedding.
"""
from functools import lru_cache

from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import ONNXMiniLM_L6_V2
from tokenizers import Tokenizer

MODEL_LIMIT = 256  # tokens including [CLS] and [SEP]
SPECIAL = 2


@lru_cache(maxsize=1)
def _tokenizer() -> Tokenizer:
    path = ONNXMiniLM_L6_V2.DOWNLOAD_PATH / ONNXMiniLM_L6_V2.EXTRACTED_FOLDER_NAME / "tokenizer.json"
    tokenizer = Tokenizer.from_file(str(path))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    return tokenizer


def count_tokens(text: str) -> int:
    """Tokens the embedder would see for this text, including the two special tokens."""
    return len(_tokenizer().encode(text).ids)


def visible_end(text: str) -> int:
    """Character position where the embedder stops reading (len(text) if nothing is cut off)."""
    encoding = _tokenizer().encode(text)
    content = encoding.offsets[1:-1]  # drop [CLS] and [SEP]
    room = MODEL_LIMIT - SPECIAL
    return len(text) if len(content) <= room else content[room - 1][1]


def cut_to_tokens(text: str, max_tokens: int) -> list[str]:
    """Hard-split text into pieces of at most max_tokens (including special tokens), for text with no good break."""
    room = max_tokens - SPECIAL
    content = _tokenizer().encode(text).offsets[1:-1]
    return [text[content[i][0] : content[min(i + room, len(content)) - 1][1]] for i in range(0, len(content), room)]
