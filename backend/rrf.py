from langchain_core.documents import Document


def reciprocal_rank_fusion(
    ranked_lists: list[list[Document]],
    c: int = 60,
    top_k: int = 4
) -> list[Document]:

    scores = {}
    documents = {}

    for ranked_list in ranked_lists:

        seen_ids = set()

        for rank, document in enumerate(
            ranked_list,
            start=1
        ):

            chunk_id = document.metadata["chunk_id"]

            if chunk_id in seen_ids:
                continue

            seen_ids.add(chunk_id)

            if chunk_id not in scores:
                scores[chunk_id] = 0.0

            scores[chunk_id] += 1 / (c + rank)

            documents[chunk_id] = document

    ranked_ids = sorted(
        scores,
        key=lambda chunk_id: scores[chunk_id],
        reverse=True
    )

    return [
        documents[chunk_id]
        for chunk_id in ranked_ids[:top_k]
    ]