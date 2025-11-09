# Distributor Query Agent

This is a small Flask app that lets you ask questions about built-in datasets (Excel and text files) placed in the `datasets/` folder. The UI presents only a single question input — no upload required. The backend preloads any `.xlsx`, `.csv`, and `.txt` files found in `datasets/` at start.

Key behavior:
- Built-in Excel files (for example `datasets/CUSTOMER.xlsx`) are loaded automatically on startup.
- Text files in `datasets/` are also preloaded and searched when needed.
- The front-end shows a single yellow ask container and a top yellow navbar with "AI".
- If a matching row is found in any spreadsheet, the app returns a small preview of up to 5 result rows.
- If no match is found anywhere, the app returns the standardized message: `sorry it's not available`.

Quick start (Windows / cmd.exe):

1. Create a virtual environment (recommended):
   python -m venv .venv
   .venv\Scripts\activate

2. Install dependencies:
   python -m pip install -r requirements.txt

3. Run the app:
   python app.py

4. Open http://127.0.0.1:5000 in your browser.

Notes:
- The app automatically preloads all files from the `datasets/` folder on startup; you do not need to upload them via the UI.
- To add new built-in datasets, place them in `datasets/` and restart the app.
- If you want to test the API quickly, see `test_request.py` which posts `{'query': 'customer'}` to `/ask`.

If you want any behavior tweaks (different fallback message, stricter matching, or additional UI polish), tell me which part to change and I will update the project accordingly.
