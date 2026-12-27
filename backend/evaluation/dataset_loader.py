import json
from pathlib import Path


DATASET_PATH = (
    Path(__file__).resolve().parent
    / "dataset.json"
)


def load_dataset() -> list[dict]:

    with open(
        DATASET_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        dataset = json.load(file)

    return dataset


if __name__ == "__main__":

    dataset = load_dataset()

    print("Total questions:", len(dataset))

    for item in dataset:

        print("ID:", item["id"])
        print("Question:", item["question"])
        print("Category:", item["category"])
        print("-" * 50)