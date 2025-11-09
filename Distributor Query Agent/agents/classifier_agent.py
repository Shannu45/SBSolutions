class QueryClassifierAgent:
    def classify(self, query: str):
        q = query.lower()

        # Dynamic detection: check for dataset names
        if "stock" in q:
            return "stock"
        elif "order" in q:
            return "orders"
        elif "credit" in q:
            return "credit"
        else:
            # Default case for general questions
            return "generic"
