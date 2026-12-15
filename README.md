# Campaign Dashboard · Week 1

On the configured Mac, double-click Start.command to launch the placeholder.
Press Control+C in Terminal to stop it.

## Fresh installation
Run these commands from the project folder with Python 3.10 installed.

```sh
python3 -m venv .venv  # Create an isolated Python environment
source .venv/bin/activate  # Use that environment in this terminal
python -m pip install -r requirements.txt  # Install the dashboard packages
python -m unittest discover -s tests  # Check that the title renders
python -m streamlit run app.py  # Launch the local server
```

app.py displays the landing page. The .streamlit folder configures local access.
Keep source CSVs in data/ and future calculation modules in src/.
Git ignores local CSVs and the virtual environment. The portable archive
requires a fresh installation. The startup test uses built-in unittest.
