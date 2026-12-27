from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from query_rewriter import QueryRewriter


rewriter = QueryRewriter()


history = [
    HumanMessage(
        content="How many casual leaves do employees get?"
    ),

    AIMessage(
        content="Employees receive 12 casual leaves annually."
    )
]


question = "Can I carry them forward?"


result = rewriter.rewrite(
    question=question,
    history=history
)


print("Original Question:", question)

print("Rewritten Question:", result)