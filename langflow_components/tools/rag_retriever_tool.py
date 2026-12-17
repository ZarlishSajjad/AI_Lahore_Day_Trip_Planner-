
import os
import re
import math
import glob

from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data


class LahoreRAGRetrieverTool(Component):

    display_name = "Lahore RAG Retriever"
    description = "Retrieves relevant Lahore venue documents."
    name = "LahoreRAGRetrieverTool"
    icon = "search"

    inputs = [
        MessageTextInput(
            name="query",
            display_name="Search Query",
            tool_mode=True
        )
    ]

    outputs = [
        Output(
            name="results",
            display_name="Retrieved Documents",
            method="retrieve"
        )
    ]

    def retrieve(self) -> Data:

        query = str(self.query)
        query_words = set(
            re.findall(r"[a-z0-9]+", query.lower())
        )

        docs_dir = os.path.join(
            os.path.dirname(__file__), "documents"
        )

        results = []

        for filepath in glob.glob(
            os.path.join(docs_dir, "*.txt")
        ):
            with open(filepath, encoding="utf-8") as file:
                content = file.read()

            words = re.findall(
                r"[a-z0-9]+", content.lower()
            )

            document_words = set(words)
            common = query_words.intersection(document_words)

            score = (
                len(common) /
                math.sqrt(max(1, len(query_words) * len(document_words)))
            )

            results.append({
                "source": os.path.basename(filepath),
                "content": content,
                "score": round(score, 4)
            })

        results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return Data(value={
            "query": query,
            "retrieved_documents": results[:3]
        })
