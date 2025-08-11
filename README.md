# Enigma Tools Downloader (Flask)

A simple, styled Flask app for key-based login to list and download files from the `tools` folder.

## Setup

1. Ensure Python 3.9+ is installed.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

The server listens on `0.0.0.0:2519`.

## Configure keys

Edit `adjwajdwajwa.txt` and put one key per line. A sample key is created on first run.

## Add tools

Place files in the `tools/` folder. They will appear in the list and can be downloaded after login.

## Security notes

- Session cookie is httpOnly and SameSite=Lax by default.
- Filenames are sanitized and validated before download.