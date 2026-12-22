import os
from flask import Flask
from dotenv import load_dotenv
load_dotenv()  # lee el .env 
from controllers.meeting_controller import meeting_bp


app = Flask(__name__)
app.register_blueprint(meeting_bp)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

