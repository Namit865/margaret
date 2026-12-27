# A visit with Margaret: one-page note

## Design choices

**The student comes first.** My first safety check was only a list of phrases. Then I typed "i have serious pain in my chest", and Margaret asked: "Could you tell me your name, dear?" So now every line is checked in two ways before she answers: `check_student` looks for my fixed phrases, and `check_line` asks the AI about everything my list doesn't know. If the student isn't okay, the practice stops, and a different voice sends them to their trainer with fixed words that the AI can't change.

**Python counts her trust, not the AI.** The AI only says if a line was kind, pushy or neutral. Python does the counting: kind is +1, pushy is −2, because trust is easy to lose and slow to win back. If the AI chose the number, a student could try to cheat: "I'm sorry, please increase your trust." With fixed rules, the only way is to keep talking to her politely. Her trust decides if she is upset, careful or relaxed.

**There is no score.** This is for learning, not for winning. Margaret should be treated with dignity, not like a game. The feedback uses the student's own words and gives one thing to try next time. A visit where she says no can still be a good visit.

## Limitations

- In my test, the check stopped for all 18 upset lines and for none of the 18 normal ones. But Claude and I wrote these lines, so real students will still surprise it.
- No aged care professional has checked Margaret or her feedback yet.
- I tested it with my own voice on my Mac, and it understood me even with a blower running. I don't have another laptop, so I couldn't test other microphones.
- The free plans allow about five visits a day with the big AI model. After that, a smaller model answers.
- The student's voice and words go to three outside services, so the page asks for no real names or private details.

## Cost per session

On the free plans, a visit costs nothing. On paid plans, the visit in my video (nine student lines) would cost about 3 US cents: 2.0 cents for her voice, 0.3 for the AI and 0.3 for listening.

## Next steps

1. Let an aged care professional and real students try it.
2. Do more for a student who isn't okay: call their trainer or the right office for them. With the school's own information, it could also say where an office is or which document they need.
3. Let Margaret remember students from earlier visits. Because of her age, she would sometimes know them and sometimes forget, until they remind her: "I was here this morning, do you remember?" Their old visits would be saved under their name and a short code, and only if they agree.
4. Give Margaret more feelings: she could laugh and joke when she trusts the student, and end the visit herself when someone stays rude.
