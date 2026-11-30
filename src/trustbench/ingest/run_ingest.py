from trustbench.ingest.fetch_source import fetch
from trustbench.ingest.chunker import ParagraphChunker
from trustbench.ingest.embed import embed_texts
from trustbench.ingest.store import ensure_schema, upsert_document, upsert_chunks, get_connection


def main() -> None:
    sources, provenance = fetch()

    chunker = ParagraphChunker()
    all_chunks = []
    for (text, source_label), mode in zip(sources, ["article", "recital"]):
        all_chunks.extend(chunker.chunk(text, source_label, mode))

    for i, chunk in enumerate(all_chunks):
        chunk.chunk_index = i

    print(f"Chunked into {len(all_chunks)} chunks total")
    for chunk in all_chunks:
        print(f"  {chunk.chunk_index:3d}  {chunk.kind:8s} {chunk.label:15s} ({chunk.source})")

    embeddings = embed_texts([c.text for c in all_chunks])
    print(f"Embedded {len(embeddings)} chunks")

    doc_id = provenance["doc_id"]
    full_provenance = {
        **provenance,
        "embedding_model": "text-embedding-3-small",
        "chunking_config": {"strategy": "one-chunk-per-article-or-recital"},
    }

    with get_connection() as conn:
        ensure_schema(conn)
        upsert_document(conn, doc_id, full_provenance)
        upsert_chunks(conn, doc_id, all_chunks, embeddings)

    print(f"Stored {len(all_chunks)} chunks for document '{doc_id}'")


if __name__ == "__main__":
    main()