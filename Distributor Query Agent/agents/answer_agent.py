class AnswerAgent:
    def __init__(self, parser_agent):
        self.parser = parser_agent

    def respond(self, query, category, table=None):
        # Return dict with keys: type (ok/error), text (string), optional preview(list of dicts) or text_snippets
        if not self.parser.tables and not self.parser.texts:
            return {"type": "error", "text": "⚠️ No datasets or text documents available. Please add files to the datasets folder."}

        query_text = (query or "").strip().lower()

        # If explicit table provided (useful if someone passes it), prefer it
        matched_table = None
        if table:
            if self.parser.has_table(table):
                matched_table = table
            else:
                # if the explicit table is not found, still try text search
                text_matches = self.parser.search_texts(query)
                if text_matches:
                    snippets = [{"doc": k, "snippet": s} for k, s in text_matches]
                    return {"type": "ok", "text": f"🔎 Found matches in text document(s)", "text_snippets": snippets}
                return {"type": "error", "text": f"⚠️ Table not found: {table}."}

        # Try to find a table that matches the query content by name only (don't default to first table)
        if matched_table is None and self.parser.tables:
            for name in self.parser.tables.keys():
                if name.lower() in query_text:
                    matched_table = name
                    break

        # If a table is selected or found, search it
        if matched_table is not None:
            df = self.parser.get_table(matched_table)

            # If the user query is exactly the table name or the phrase asks to show/list the table,
            # return a preview immediately (helpful for 'stock' or 'show stock').
            if query_text == matched_table or query_text.strip() in (f"show {matched_table}", f"list {matched_table}", f"show {matched_table}s", f"list {matched_table}s"):
                preview = df.head(5).fillna("").astype(str).to_dict(orient="records")
                return {"type": "ok", "text": f"📋 Preview of '{matched_table}':", "preview": preview}

            try:
                df_str = df.astype(str).apply(lambda x: x.str.lower(), axis=1)
                mask = df_str.apply(lambda row: row.astype(str).str.contains(query_text, case=False, na=False).any(), axis=1)
                results = df[mask]
            except Exception as e:
                return {"type": "error", "text": f"❌ Search error in '{matched_table}': {e}"}

            if not results.empty:
                preview = results.head(5).fillna("").astype(str).to_dict(orient="records")
                text = f"🔍 Found {len(results)} matching record(s) in '{matched_table}'. Showing up to 5 rows."
                return {"type": "ok", "text": text, "preview": preview}

            # If no rows matched in the chosen table, fall back to searching text files
            text_matches = self.parser.search_texts(query)
            if text_matches:
                snippets = [{"doc": k, "snippet": s} for k, s in text_matches]
                return {"type": "ok", "text": "🔎 No table rows matched, but found text document matches:", "text_snippets": snippets}

            # handle some keyword fallbacks (same as before)
            query_lower = query.lower()
            numeric_cols = df.select_dtypes(include='number').columns

            if "pending" in query_lower:
                pending = df[df.apply(lambda r: r.astype(str).str.contains("pending", case=False).any(), axis=1)]
                if not pending.empty:
                    preview = pending.head(10).fillna("").astype(str).to_dict(orient="records")
                    return {"type": "ok", "text": f"🕒 Pending records in '{matched_table}':", "preview": preview}
                else:
                    return {"type": "ok", "text": f"✅ No pending entries in '{matched_table}'."}

            if "shipped" in query_lower or "dispatch" in query_lower:
                shipped = df[df.apply(lambda r: r.astype(str).str.contains("shipped|dispatch", case=False, regex=True).any(), axis=1)]
                if not shipped.empty:
                    preview = shipped.head(10).fillna("").astype(str).to_dict(orient="records")
                    return {"type": "ok", "text": f"📦 Shipped/Dispatch records in '{matched_table}':", "preview": preview}
                else:
                    return {"type": "ok", "text": f"🚚 No shipped data in '{matched_table}'."}

            if "total" in query_lower or "sum" in query_lower:
                totals = {col: float(df[col].sum()) for col in numeric_cols}
                return {"type": "ok", "text": f"📊 Total summary from '{matched_table}': {totals}"}

            if "count" in query_lower or "rows" in query_lower:
                return {"type": "ok", "text": f"📄 '{matched_table}' has {len(df)} rows and {len(df.columns)} columns."}

            if "show" in query_lower or "list" in query_lower:
                preview = df.head(5).fillna("").astype(str).to_dict(orient="records")
                return {"type": "ok", "text": f"📋 Preview of '{matched_table}':", "preview": preview}

            return {"type": "error", "text": f"❌ No matches found in '{matched_table}' for '{query_text}'. Try another word or value."}

        # If no table matched or present, search across all tables first
        if self.parser.tables:
            # search across tables for any matches
            for name, df in self.parser.tables.items():
                try:
                    df_str = df.astype(str).apply(lambda x: x.str.lower(), axis=1)
                    mask = df_str.apply(lambda row: row.astype(str).str.contains(query_text, case=False, na=False).any(), axis=1)
                    results = df[mask]
                    if not results.empty:
                        preview = results.head(5).fillna("").astype(str).to_dict(orient="records")
                        return {"type": "ok", "text": f"🔍 Found matches in '{name}'", "preview": preview}
                except Exception:
                    continue

        # Finally, search text documents if present
        text_matches = self.parser.search_texts(query)
        if text_matches:
            snippets = [{"doc": k, "snippet": s} for k, s in text_matches]
            return {"type": "ok", "text": "🔎 Found matches in text document(s)", "text_snippets": snippets}

        return {"type": "error", "text": "❌ No matches found in any dataset or text document. Try rephrasing your question."}
