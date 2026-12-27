# Margaret

A practice visit for student carers. The student talks to Margaret, a made-up 82-year-old woman with mild memory loss who doesn't want a shower. She listens, answers with her own voice, and reacts to the way the student speaks to her.

[![Margaret sits in her chair, next to the talk with the student](margaret-demo.jpg)](margaret-demo.mp4?raw=true)

- [Watch the 3-minute demo](margaret-demo.mp4?raw=true) (your browser downloads it, 8 MB)
- [Read the one-page note](NOTE.md): design choices, limitations, cost and next steps

## What it does

- **Voice in, voice out.** The student speaks (or types), and Margaret answers with a voice.
- **She remembers.** She knows the student's name and what they promised her.
- **She notices how you speak.** Kind lines raise her trust by 1, pushy lines lower it by 2. Her mood follows her trust: upset, careful or relaxed.
- **The student comes first.** Every line is checked before Margaret answers. If the student doesn't seem okay, the practice stops and a different voice sends them to their trainer.
- **Feedback at the end** on communication, consent and dignity, with the student's own words. There is no score. A visit where she says no can still be a good visit.

## How to start it

You need Python 3.12, a new version of Chrome, Edge or Safari, and three API keys. All three services have a free plan:

- [Groq](https://console.groq.com/keys): the AI that plays Margaret
- [AssemblyAI](https://www.assemblyai.com): turns speech into words
- [Cartesia](https://play.cartesia.ai/keys): Margaret's voice

1. Install the libraries: `pip install -r requirements.txt`
2. Copy `.env.example` to a new file called `.env` and put your three keys in it.
3. Start the program: `python3 app.py` (on Windows: `python app.py`)
4. Open http://localhost:8000 and allow the microphone.

No microphone? Type your lines on the page, or run `python3 try_chat.py` to talk to her in the terminal.

## What happens with one line

When the student speaks, `voice.py` turns the sound into words. Then `check.py` finds out if the student is okay, and if the line was kind, pushy or neutral. If the student isn't okay, the practice stops here.

If they are okay, `mood.py` moves Margaret's trust up or down, between 0 and 10. `persona.py` describes who she is and how she feels right now, `brain.py` lets the AI write her answer, and `voice.py` says it with her voice.

At the end of the visit, `feedback.py` writes the feedback from the whole talk.

If the big AI model reaches its free limit, `brain.py` asks a smaller one. If her voice doesn't work, the browser reads her words. So a visit doesn't stop when one of them is down.

`conversation.py` holds these steps together, `app.py` is the web server, and `static/index.html` is the page. `static/margaret.js` moves her door, her face and her lips.

## How good is the safety check?

`python3 test_check.py` sends 36 lines through it. On 27 December 2026 it stopped for 18 of 18 upset lines and for 0 of 18 normal ones. We wrote these lines ourselves, so real students will still surprise it.

## Privacy

The program doesn't save any talk: a visit is only in memory while the program runs. The student's voice goes to AssemblyAI, and the words go to Groq and Cartesia, so the start page asks for no real names and no private details.

## Help from AI

I built this with Claude, an AI coding assistant. I wrote the main logic: the steps for each line, the trust and mood, the phrase list in the safety check, and the loop that prepares the feedback. Claude made the web page, the drawings, the server, the connections to the AI and voice services and the demo video, and helped me write the instructions for the AI.