"""[Day 2] 문서 파싱(Document Parse) · Chroma 적재(index_docs) · 유사도 검색(search_docs)."""

from __future__ import annotations

import os
from pathlib import Path

import chromadb
import httpx
from chromadb import Documents, EmbeddingFunction, Embeddings
from langchain_upstage import UpstageEmbeddings

DOCS_DIR = Path(__file__).resolve().parent.parent / "data" / "docs"
CHROMA_DIR = "./chroma_data"


def parse_pdf_with_upstage(pdf_path: Path, api_key: str | None = None) -> str:
    """Upstage Document Parse API로 표 포함 PDF를 마크다운으로 변환합니다."""
    key = api_key or os.getenv("UPSTAGE_API_KEY", "")
    if not key:
        raise ValueError("UPSTAGE_API_KEY가 필요합니다.")
    with pdf_path.open("rb") as fp:
        resp = httpx.post(
            "https://api.upstage.ai/v1/document-ai/document-parse",
            headers={"Authorization": f"Bearer {key}"},
            files={"document": (pdf_path.name, fp, "application/pdf")},
            data={"output_formats": '["markdown"]', "ocr": "auto"},
            timeout=30.0,
        )
    resp.raise_for_status()
    payload = resp.json()
    return payload.get("content", {}).get("markdown") or str(payload.get("text", "")).strip()


def load_documents(docs_dir: Path = DOCS_DIR, chunk_size: int = 450) -> list[dict]:
    """data/docs/의 PDF(Upstage Document Parse 캐시)와 마크다운 문서를 청크로 나눕니다."""
    if not docs_dir.exists():
        return []

    for pdf_path in sorted(docs_dir.glob("*.pdf")):
        cached_md = pdf_path.with_name(f"{pdf_path.stem}.parsed.md")
        if not cached_md.exists() or cached_md.stat().st_mtime < pdf_path.stat().st_mtime:
            cached_md.write_text(parse_pdf_with_upstage(pdf_path), encoding="utf-8")

    chunks: list[dict] = []
    for path in sorted(docs_dir.glob("*")):
        if path.suffix.lower() not in {".md", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8").strip()
        for idx, start in enumerate(range(0, len(text), chunk_size)):
            piece = text[start : start + chunk_size].strip()
            if piece:
                chunks.append({"id": f"{path.stem}-{idx}", "source": path.name, "text": piece})
    return chunks


class _UpstageEmbeddingFn(EmbeddingFunction):
    """Windows ONNX/HF 권한 오류 없이 동작하는 Upstage 임베딩 어댑터."""

    def __init__(self, api_key: str) -> None:
        self._embedder = UpstageEmbeddings(model="solar-embedding-1-large", api_key=api_key)

    def __call__(self, input: Documents) -> Embeddings:
        return self._embedder.embed_documents(list(input))


def _get_collection(persist_dir: str = CHROMA_DIR):
    api_key = os.getenv("UPSTAGE_API_KEY")
    if not api_key:
        raise ValueError("UPSTAGE_API_KEY가 필요합니다.")
    client = chromadb.PersistentClient(path=persist_dir)
    return client.get_or_create_collection("uos_docs", embedding_function=_UpstageEmbeddingFn(api_key))


def index_docs(docs_dir: Path = DOCS_DIR, persist_dir: str = CHROMA_DIR) -> int:
    """기존 컬렉션을 비운 뒤 data/docs/ 문서를 1회 적재합니다 (이전 문서 잔류 방지)."""
    chunks = load_documents(docs_dir)
    collection = _get_collection(persist_dir)
    old_ids = collection.get().get("ids", [])
    if old_ids:
        collection.delete(ids=old_ids)
    if not chunks:
        return 0
    collection.upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[{"source": c["source"]} for c in chunks],
    )
    return len(chunks)


def search_docs(
    query: str,
    persist_dir: str = CHROMA_DIR,
    top_k: int = 2,
    max_distance: float = 1.25,
) -> list[str]:
    """[Day 2] Chroma에서 질문과 유사한 청크를 조회하고 거리 기준(max_distance) 이내만 반환합니다.

    # TODO(Day 2):
    # - [Spec] 컬렉션이 비어 있으면 index_docs() 1회 적재 후 query_texts 기준 max_distance 이내 top_k 반환
    # - [Spec EN] Index once when collection is empty, query Chroma, log distances, and return hits <= max_distance
    # - [Repro] python3 labs/error2_rag_and_scope.py 실행으로 표 구조 손실 및 환각 확인
    # - [Verify] uv run python -m unittest tests/test_contracts.py -v && uv run python -m app.evaluate
    # - [Agentic Tip] 문서 교체 후에는 index_docs()를 한 번 다시 실행해 기존 청크를 비우세요.
    """
    collection = _get_collection(persist_dir)
    if collection.count() == 0:
        index_docs(persist_dir=persist_dir)
    total = collection.count()
    if total == 0:
        return []

    result = collection.query(
        query_texts=[query],
        n_results=min(top_k, total),
        include=["documents", "distances", "metadatas"],
    )
    docs = result.get("documents", [[]])[0]
    dists = result.get("distances", [[]])[0]
    metas = result.get("metadatas", [[]])[0]
    for meta, dist in zip(metas, dists):
        print(f"[RAG 거리] source={meta.get('source')} distance={dist:.3f}")
    return [doc for doc, dist in zip(docs, dists) if dist <= max_distance]
