from evaluation.generation_metrics import GenerationEvaluator


evaluator = GenerationEvaluator()

result = evaluator.evaluate(
    question="How many casual leaves do employees get?",

    expected_answer="Employees receive 12 casual leaves annually.",

    generated_answer="Employees receive 15 casual leaves annually.",

    context="Employees receive 12 casual leaves annually.",

    answerable=True
)

for key, value in result.items():

    print(f"{key}: {value}")