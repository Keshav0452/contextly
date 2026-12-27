def precision_at_k(
    retrieved: list[str],
    relevant: list[str],
    k: int
) -> float:

    if k <= 0:
        return 0.0

    top_k = set(retrieved[:k])

    relevant_set = set(relevant)

    matches = top_k.intersection(relevant_set)

    return len(matches) / k


def recall_at_k(
    retrieved: list[str],
    relevant: list[str],
    k: int
) -> float:

    if not relevant or k <= 0:
        return 0.0

    top_k = set(retrieved[:k])

    relevant_set = set(relevant)

    matches = top_k.intersection(relevant_set)

    return len(matches) / len(relevant_set)


def hit_at_k(
    retrieved: list[str],
    relevant: list[str],
    k: int
) -> int:

    if k <= 0:
        return 0

    top_k = set(retrieved[:k])

    matches = top_k.intersection(set(relevant))

    return int(bool(matches))


def reciprocal_rank(
    retrieved: list[str],
    relevant: list[str],
    k: int
) -> float:

    if k <= 0:
        return 0.0

    relevant_set = set(relevant)

    for rank, document in enumerate(
        retrieved[:k],
        start=1
    ):

        if document in relevant_set:
            return 1 / rank

    return 0.0



def evaluate_retrieval(
    results: list[dict],
    k: int = 5
) -> dict:

    scores = {
        "precision": [],
        "recall": [],
        "hit_rate": [],
        "mrr": []
    }

    for result in results:

        retrieved = result["retrieved"]

        relevant = result["relevant"]

        # Skip questions without relevant documents
        if not relevant:
            continue

        scores["precision"].append(
            precision_at_k(retrieved, relevant, k)
        )

        scores["recall"].append(
            recall_at_k(retrieved, relevant, k)
        )

        scores["hit_rate"].append(
            hit_at_k(retrieved, relevant, k)
        )

        scores["mrr"].append(
            reciprocal_rank(retrieved, relevant, k)
        )

    return {
        metric: (
            sum(values) / len(values)
            if values else None
        )
        for metric, values in scores.items()
    }

if __name__ == "__main__":

    retrieved = [
        "D1", "D2", "D5", "D4", "D6"
    ]

    relevant = [
        "D2", "D4", "D7"
    ]

    k = 5

    print(
        "Precision:",
        precision_at_k(retrieved, relevant, k)
    )

    print(
        "Recall:",
        recall_at_k(retrieved, relevant, k)
    )

    print(
        "Hit:",
        hit_at_k(retrieved, relevant, k)
    )

    print(
        "Reciprocal Rank:",
        reciprocal_rank(retrieved, relevant, k)
    )