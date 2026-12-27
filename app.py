"""The web server: it passes messages between the page and the rest of the code."""
from flask import Flask, Response, request
from openai import OpenAIError
from requests import RequestException
import mimetypes
import os
import uuid

from check import STOP_MESSAGE
from conversation import new_visit, handle_line
from feedback import write_feedback
from mood import mood_name
from voice import listen, speak

# Some Windows PCs call a .js file plain text. Then the browser doesn't run it, so we say here what it is.
mimetypes.add_type("text/javascript", ".js")

app = Flask(__name__)
sessions = {}  # one visit for each student, so two students never share a notebook

@app.get("/")
def home():
    return app.send_static_file("index.html")

@app.post("/start")
def start():
    id = uuid.uuid4().hex
    visit = new_visit()
    sessions[id] = visit
    return her_turn(visit, visit["history"][0]["content"], id = id)

@app.post("/talk/<id>")
def talk(id):
    visit = sessions.get(id)
    if visit is None:
        return problem("This visit is over. Reload the page to start a new one.", 404)

    try:
        if request.is_json:
            text = request.json["text"].strip()
        else:
            text = listen(request.data, request.mimetype)
    except RequestException:
        return problem("I couldn't hear that. Try again, or type it.", 503)

    if not text:
        return problem("I didn't catch any words. Try again, a little closer to the microphone.", 400)

    try:
        response = handle_line(visit, text)
    except OpenAIError:
        return problem("Margaret didn't hear you. Your line isn't saved, so please say it again.", 503)

    if response == STOP_MESSAGE:
        say_next(visit, STOP_MESSAGE, "guide")
        return {"heard" : text, "text" : STOP_MESSAGE, "stopped" : True}

    return her_turn(visit, response, heard = text)

def her_turn(visit, text, **more):
    """Send her words and her mood to the page."""
    mood = mood_name(visit["trust"])
    say_next(visit, text, mood)
    return {"text" : text, "mood" : mood, **more}

def say_next(visit, text, feeling):
    """Remember the next words, so /voice can say them."""
    visit["say"] = (text, feeling)
    visit["sound"] = None  # not made yet

def problem(text, number):
    return {"problem" : text}, number

@app.get("/voice/<id>")
def voice(id):
    visit = sessions[id]
    if visit["sound"] is None:  # Safari asks for each sound twice, but we only make it once
        text, feeling = visit["say"]
        try:
            visit["sound"] = speak(text, feeling)
        except RequestException:
            return problem("Her voice doesn't work right now.", 503)  # then the page reads the words itself
    return Response(visit["sound"], mimetype = "audio/mpeg")

@app.post("/end/<id>")
def end(id):
    visit = sessions.pop(id, None)
    if visit is None:
        return problem("This visit is already over.", 404)
    try:
        feedback = write_feedback(visit)
    except OpenAIError:
        sessions[id] = visit
        return problem("I couldn't write the feedback. Press the button again.", 503)
    return {"feedback" : feedback, "lines" : visit["lines"]}

if __name__ == "__main__":
    missing = [name for name in ("GROQ_API_KEY", "ASSEMBLY_API_KEY") if not os.environ.get(name)]
    if missing:
        print("Please put this in your .env file first:", " and ".join(missing))
    else:
        app.run(port = 8000)
