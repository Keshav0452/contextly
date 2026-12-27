from time import perf_counter
from statistics import mean

from evaluation.dataset_loader import load_dataset

from evaluation.retrieval_metrics import (
    evaluate_retrieval
)

from evaluation.generation_metrics import (
    GenerationEvaluator
)

from embedding_service import get_embedding_model
from vector_store import get_vector_store

from rag_service import (
    create_basic_rag_chain,
    create_rag_chain
)

from config import TOP_K


def evaluate_pipeline(
    rag_chain,
    dataset,
    evaluator,
    k=4
):

    retrieval_results = []
    generation_results = []
    latencies = []

    for item in dataset:

        question = item["question"]

        print("Evaluating:", question)

        start = perf_counter()

        result = rag_chain.invoke(question)

        latency = perf_counter() - start

        latencies.append(latency)

        retrieved_sources = list(dict.fromkeys(
            document.metadata["source"]
            for document in result["documents"]
        ))

        retrieval_results.append({
            "retrieved": retrieved_sources,
            "relevant": item["expected_sources"]
        })

        generation_score = evaluator.evaluate(
            question=question,
            expected_answer=item["expected_answer"],
            generated_answer=result["answer"],
            context=result["context"],
            answerable=item["answerable"]
        )

        generation_results.append(generation_score)

    retrieval_scores = evaluate_retrieval(
        retrieval_results,
        k=k
    )

    faithfulness_scores = [
        result["faithfulness"]
        for result in generation_results
        if result["faithfulness"] is not None
    ]

    return {
        **retrieval_scores,

        "correctness": mean(
            r["correctness"]
            for r in generation_results
        ),

        "faithfulness": (
            mean(faithfulness_scores)
            if faithfulness_scores else None
        ),

        "abstention_accuracy": mean(
            r["abstention_correct"]
            for r in generation_results
        ),

        "average_latency": mean(latencies)
    }

def main():

    dataset = load_dataset()

    if not dataset:
        raise ValueError("Evaluation dataset is empty.")

    embeddings = get_embedding_model()

    vector_store = get_vector_store(embeddings)

    evaluator = GenerationEvaluator()

    basic_chain = create_basic_rag_chain(
        vector_store,
        k=TOP_K
    )

    advanced_chain = create_rag_chain(
        vector_store,
        k=TOP_K
    )

    print("\nEvaluating Basic RAG")

    basic_scores = evaluate_pipeline(
        basic_chain,
        dataset,
        evaluator,
        k=TOP_K
    )

    print("\nEvaluating Advanced RAG")

    advanced_scores = evaluate_pipeline(
        advanced_chain,
        dataset,
        evaluator,
        k=TOP_K
    )

    print("\nFINAL COMPARISON")

    for metric in basic_scores:

        print(
            metric,
            "| Basic:", basic_scores[metric],
            "| Advanced:", advanced_scores[metric]
        )


if __name__ == "__main__":

    main()