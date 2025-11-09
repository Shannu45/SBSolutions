import pandas as pd
import os

class ParserAgent:
    def __init__(self):
        self.tables = {}
        # store plain text files (key -> content)
        self.texts = {}
        # Default datasets folder path
        self.default_folder = os.path.join(os.getcwd(), "datasets")

        # preload any text files present at initialization
        if os.path.isdir(self.default_folder):
            for fname in os.listdir(self.default_folder):
                if fname.lower().endswith('.txt'):
                    try:
                        full = os.path.join(self.default_folder, fname)
                        with open(full, 'r', encoding='utf-8', errors='ignore') as f:
                            key = os.path.basename(fname).split('.')[0]
                            self.texts[key] = f.read()
                    except Exception:
                        # ignore individual read errors
                        pass

            # preload spreadsheet files as well so Excel sheets (e.g., CUSTOMER.xlsx) are built-in
            for fname in os.listdir(self.default_folder):
                if fname.lower().endswith(('.xlsx', '.xls', '.csv')):
                    try:
                        full = os.path.join(self.default_folder, fname)
                        # Use load_file to benefit from the same loading logic
                        self.load_file(full)
                    except Exception:
                        # ignore individual read errors
                        pass

    def load_file(self, file_path):
        # If user only gives filename, look inside datasets folder
        if not os.path.exists(file_path):
            possible_path = os.path.join(self.default_folder, file_path)
            if os.path.exists(possible_path):
                file_path = possible_path
            else:
                return f"⚠️ File not found: {file_path}"

        # Load Excel, CSV or TXT file
        if file_path.lower().endswith('.xlsx') or file_path.lower().endswith('.xls'):
            df = pd.read_excel(file_path)
            key = os.path.basename(file_path).split('.')[0]
            self.tables[key] = df
            return f"✅ {key} loaded successfully with {len(df)} rows."
        elif file_path.lower().endswith('.csv'):
            df = pd.read_csv(file_path)
            key = os.path.basename(file_path).split('.')[0]
            self.tables[key] = df
            return f"✅ {key} loaded successfully with {len(df)} rows."
        elif file_path.lower().endswith('.txt'):
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                key = os.path.basename(file_path).split('.')[0]
                self.texts[key] = content
                return f"✅ Text {key} loaded successfully ({len(content)} chars)."
            except Exception as e:
                return f"⚠️ Error loading text file: {e}"
        else:
            return f"⚠️ Unsupported file type: {file_path}"

    def get_table(self, name):
        return self.tables.get(name, None)

    def has_table(self, name):
        return name in self.tables

    def get_text(self, name):
        return self.texts.get(name, None)

    def has_text(self, name):
        return name in self.texts

    def search_texts(self, query):
        """Return list of matches as tuples (key, snippet) where snippet contains the query (case-insensitive)."""
        q = query.strip().lower()
        matches = []
        for name, content in self.texts.items():
            if not content:
                continue
            low = content.lower()
            idx = low.find(q)
            if idx != -1:
                start = max(0, idx - 60)
                end = min(len(content), idx + 200)
                snippet = content[start:end].strip()
                matches.append((name, snippet))
        return matches
