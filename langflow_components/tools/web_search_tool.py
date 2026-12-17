from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data
from ddgs import DDGS


class LahoreWebSearchTool(Component):

    display_name = "Lahore Web Search"
    description = "Searches the web for current Lahore venue information."
    name = "LahoreWebSearchTool"
    icon = "search"

    inputs = [
        MessageTextInput(
            name="query",
            display_name="Search Query",
            info="Enter a web search query.",
            tool_mode=True
        )
    ]

    outputs = [
        Output(
            name="results",
            display_name="Search Results",
            method="search_web"
        )
    ]

    def search_web(self) -> Data:

        query = self.query

        if hasattr(query, "text"):
            query = query.text

        query = str(query).strip()

        try:
            results = DDGS().text(
                query,
                max_results=5
            )

            return Data(value={
                "query": query,
                "source": "DuckDuckGo",
                "results": results
            })

        except Exception as error:
            return Data(value={
                "query": query,
                "source": "DuckDuckGo",
                "results": [],
                "error": str(error)
            })
