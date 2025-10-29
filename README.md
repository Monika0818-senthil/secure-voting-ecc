# Secure Online Voting System using ECC (Mini Project)

This is a simple educational prototype of an online voting system that uses Elliptic Curve Digital Signatures (ECDSA)
for authenticating votes. **This is a demo only** — not production-ready.

## Features
- Voter registration (generate ECDSA keypair)
- Vote casting with client-side signature using private key
- Server verifies signature using stored public key
- Simple prevention of double-voting
- Admin tally page

## Requirements
- Python 3.8+
- Install dependencies:
  ```
  pip install -r requirements.txt
  ```

## Run (development)
```
export FLASK_APP=app.py
flask run --host=0.0.0.0 --port=5000
```
or
```
python app.py
```

## Files
- `app.py` - Flask web application
- `ecc_utils.py` - ECDSA helper functions (key generation, sign, verify)
- `templates/` - HTML templates
- `static/` - CSS
- `requirements.txt` - Python dependencies
- `db.sqlite3` - SQLite DB will be created on first run

## Notes & Security
- Private keys are provided to the voter for demonstration. In a real system you'd use secure key storage or hardware tokens.
- Transport must use HTTPS in production.
- Additional protections required: voter authentication, anonymity/privacy-preserving tally, auditability, etc.
