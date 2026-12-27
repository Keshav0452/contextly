from query_generator import QueryGenerator


generator = QueryGenerator()

query = input("Enter your question: ")

queries = generator.generate(query)

for index, question in enumerate(queries, start=1):

    print(f"{index}. {question}")