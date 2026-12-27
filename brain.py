from dotenv import load_dotenv
import os
import json
from openai import OpenAI, APIError, BadRequestError

load_dotenv()

# We ask the big model first. The free plan has a limit for each minute and each day.
# When the limit is reached, the smaller model answers, because it has its own limit.
# It may think a little longer ("medium"), because with "low" it missed 2 of 18 upset lines in our safety test.
MODELS = [("openai/gpt-oss-120b", "low"), ("openai/gpt-oss-20b", "medium")]
TEXT = {"type" : "text"}

api_key = os.environ.get("GROQ_API_KEY")
client = None
if api_key:
    client = OpenAI(api_key = api_key, base_url = "https://api.groq.com/openai/v1", max_retries = 0, timeout = 10)

def ask(messages, form):
    for model, effort in MODELS:
        try:
            response = client.chat.completions.create(messages = messages, model = model, reasoning_effort = effort, response_format = form)
            return response.choices[0].message.content
        except BadRequestError:
            raise  # something is wrong with our question, so the second model can't help either
        except APIError as e:
            problem = e  # too many questions or no internet: try the next model

    raise problem

def chat(messages, form = TEXT):
    """Ask the AI. Without a form you get plain text, with a form you get a dictionary."""
    if client is None:
        raise ValueError("GROQ_API_KEY is missing from the .env file")

    try:
        answer = ask(messages, form)
    except BadRequestError:  # now and then an answer doesn't fit the form, and asking again helps
        answer = ask(messages, form)

    if form == TEXT:
        return answer

    return json.loads(answer)


if __name__ == "__main__":
    print(chat([{"role" : "user", "content" : "Say hello in five words."}]))
