from flask import Flask, render_template, request, redirect, url_for, send_file, flash
import sqlite3, os, io
from ecc_utils import generate_keypair, serialize_private_key, serialize_public_key, verify_signature, deserialize_public_key, sign_message, deserialize_private_key

DB = 'db.sqlite3'
app = Flask(__name__)
app.secret_key = os.urandom(24)

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS voters (
            voter_id TEXT PRIMARY KEY,
            public_key TEXT NOT NULL,
            has_voted INTEGER DEFAULT 0
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id TEXT,
            candidate TEXT,
            signature TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        voter_id = request.form['voter_id'].strip()
        if not voter_id:
            flash('Enter a valid voter id.')
            return redirect(url_for('register'))
        # generate keypair
        priv, pub = generate_keypair()
        pub_pem = serialize_public_key(pub)
        # store public key
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        try:
            c.execute('INSERT INTO voters (voter_id, public_key) VALUES (?, ?)', (voter_id, pub_pem))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            flash('Voter ID already registered.')
            return redirect(url_for('register'))
        conn.close()
        # prepare private key file for download
        priv_pem = serialize_private_key(priv)
        return send_file(
            io.BytesIO(priv_pem.encode('utf-8')),
            as_attachment=True,
            download_name=f'{voter_id}_private_key.pem',
            mimetype='text/plain'
        )
    return render_template('register.html')

@app.route('/vote', methods=['GET','POST'])
def vote():
    if request.method == 'POST':
        voter_id = request.form['voter_id'].strip()
        candidate = request.form['candidate']
        signature = request.form['signature'].strip()
        # fetch public key
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute('SELECT public_key, has_voted FROM voters WHERE voter_id=?', (voter_id,))
        row = c.fetchone()
        if not row:
            conn.close()
            flash('Voter not found. Please register first.')
            return redirect(url_for('vote'))
        pub_pem, has_voted = row
        if has_voted:
            conn.close()
            flash('This voter has already voted.')
            return redirect(url_for('vote'))
        # verify signature
        message = (voter_id + '|' + candidate).encode('utf-8')
        pub = deserialize_public_key(pub_pem)
        ok = verify_signature(pub, message, signature)
        if not ok:
            conn.close()
            flash('Invalid signature. Vote rejected.')
            return redirect(url_for('vote'))
        # record vote
        c.execute('INSERT INTO votes (voter_id, candidate, signature) VALUES (?, ?, ?)', (voter_id, candidate, signature))
        c.execute('UPDATE voters SET has_voted=1 WHERE voter_id=?', (voter_id,))
        conn.commit()
        conn.close()
        flash('Vote recorded. Thank you!')
        return redirect(url_for('index'))
    # show simple voting form
    return render_template('vote.html')

@app.route('/admin')
def admin():
    # simple tally view
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT candidate, COUNT(*) FROM votes GROUP BY candidate')
    rows = c.fetchall()
    c.execute('SELECT voter_id, has_voted FROM voters')
    voters = c.fetchall()
    conn.close()
    return render_template('admin.html', tally=rows, voters=voters)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
