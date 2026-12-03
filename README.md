# Secure-application-development-project
# Campus Lost and Found - insecure 

!Contains vulnerabilites!

Students can post lost or found items, search listings and send a private claim on a found item. The app uses Flask and SQLite.

## Run the app on Windows

Install Python 3.10 and Git. Open terminal and clone the project.

```terminal
git clone https://github.com/Edvinkk/Secure-application-development-project.git
cd Secure-application-development-project
git switch Insecure
```

Create a virtual environment and install the dependencies.

```terminal
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Set the secret key and start Flask in the same terminal window.

```terminal
$env:FLASK_SECRET_KEY = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
.\.venv\Scripts\python.exe -m flask --app app run
```

Open http://127.0.0.1:5000/register to create an account. Then open http://127.0.0.1:5000/login to sign in.

The app creates the SQLite database automatically on first run. Press Ctrl+C in terminal to stop the app.
