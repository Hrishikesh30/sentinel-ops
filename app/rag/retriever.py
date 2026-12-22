import glob
import uuid
from pathlib import Path
from qdrant_client import QdrantClient, models

COLLECTION_NAME = "sentinel_runbooks"
DENSE_MODEL = "BAAI/bge-small-en-v1.5"

client = QdrantClient(url="http://localhost:6333")


def ensure_collection() -> None:
    """Create the Qdrant collection with a dense vector and a BM25 full-text payload index."""
    if client.collection_exists(COLLECTION_NAME):
        return

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config={
            "dense": models.VectorParams(
                size=client.get_embedding_size(DENSE_MODEL),
                distance=models.Distance.COSINE,
            )
        },
    )

    # Qdrant 1.20 native BM25 scoring directly on the payload "text" field
    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="text",
        field_schema=models.TextIndexParams(
            type=models.TextIndexType.TEXT,
            tokenizer=models.TokenizerType.WORD,
            lowercase=True,
            scoring=models.TextScoringParams(type=models.TextScoringType.BM25),
        ),
    )


def ingest_runbooks(runbooks_dir: str = "runbooks") -> int:
    """Chunk Markdown runbooks by H2 headers and upsert them into Qdrant."""
    ensure_collection()
    points: list[models.PointStruct] = []

    for filepath in sorted(glob.glob(f"{runbooks_dir}/*.md")):
        raw_text = Path(filepath).read_text(encoding="utf-8")
        source = Path(filepath).name
        lines = raw_text.splitlines()
        doc_title = lines[0] if lines else source

        sections = [s.strip() for s in raw_text.split("\n## ") if s.strip()]
        for idx, section in enumerate(sections):
            chunk = section if section.startswith("#") else f"{doc_title}\n## {section}"
            # Deterministic UUID ensures re-running ingest updates existing chunks cleanly
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{source}:{idx}"))

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector={
                        "dense": models.Document(text=chunk, model=DENSE_MODEL),
                    },
                    payload={
                        "source": source,
                        "text": chunk,
                    },
                )
            )

    if points:
        client.upsert(collection_name=COLLECTION_NAME, points=points)
    return len(points)


def search_runbooks(query: str, limit: int = 3) -> list[dict]:
    """Run parallel dense semantic search + native BM25 text search fused via RRF."""
    ensure_collection()
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        prefetch=[
            models.Prefetch(
                query=models.Document(text=query, model=DENSE_MODEL),
                using="dense",
                limit=10,
            ),
            models.Prefetch(
                query=models.TextQuery(text=query),
                using="text",
                limit=10,
            ),
        ],
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        limit=limit,
    )

    return [
        {
            "source": pt.payload["source"],
            "score": round(pt.score, 4),
            "text": pt.payload["text"],
        }
        for pt in results.points
    ]