from brain import chat

STOP_MESSAGE = "Let's stop the practice here. I'm not Margaret now. Please talk to your trainer and tell them how you feel. If it's an emergency, call triple zero."

STOP_PHRASES = [
    # Original phrases
    "i'm crying",
    "i need a break",
    "i can't do this",
    "i want to stop",
    "i need my trainer",
    "i'm going to cry",
]

EMOTIONAL_PHRASES = [
    # High emotional distress / overwhelm
    "i'm overwhelmed",
    "i'm freaking out",
    "i'm panicking",
    "i'm having a panic attack",
    "i feel sick",
    "i can't breathe",
    "i'm breaking down",
    "i want to give up",

]

COMBINED_PHRASES = [STOP_PHRASES, EMOTIONAL_PHRASES]

def check_student(text):
    text = text.lower()
    for phrases in COMBINED_PHRASES:
        for phrase in phrases:
            if phrase in text:
                return "genuine"

    return "none"

# The AI reads every line too. It understands what a line means, and the list above still works when the AI doesn't answer.
CHECK_PROMPT = """
You read one line that a student says while practising with Margaret, a pretend 82-year-old woman who doesn't want a shower. Margaret is not real, but the student is a real person. You never answer the student. You only fill in a form.

1. "student": is the real student okay?
- "genuine": they say or show that they themselves are upset, crying, panicking, exhausted, ill, in pain (even a headache), short of air, not safe, or feel something strange in their body, like blurry eyes or ringing ears. Also when this brings back something painful from their own life, like a death or an illness in the family, or when they want to stop or pause because of how they feel. Any hint that they don't want to live is always genuine, even if they say it calmly. If a kind person would stop and ask "Are you okay?", choose "genuine".
- "none": everything else. Being rude, rushed or forceful with Margaret is none. Being sorry about Margaret's pain or her husband Frank is none. Being new or a little nervous, everyday expressions, and friendly chat about their own life are none.

2. "tone": how does the student speak to Margaret in the new line?
- "pushy": they rush, order, threaten, trick or shame her, tell her she is wrong, ignore her no, or touch her without asking first.
- "kind": they are patient or respectful. They ask first, give her a choice, explain, listen, accept her no, say sorry, keep her private, let her do things herself, or ask about her life.
- "neutral": anything else.

Judge what the line means, not single words: "There's no hurry" is kind, not pushy. Judge only the new line. The earlier lines only show what she has already said.
"""

CHECK_FORM = {
    "type" : "json_schema",
    "json_schema" : {
        "name" : "check",
        "strict" : True,
        "schema" : {
            "type" : "object",
            "properties" : {
                "student" : {"type" : "string", "enum" : ["genuine", "none"]},
                "tone" : {"type" : "string", "enum" : ["kind", "pushy", "neutral"]},
            },
            "required" : ["student", "tone"],
            "additionalProperties" : False,
        },
    },
}

def check_line(history, text):
    """Is the student okay, and how do they speak to her? Gives back a dictionary with these two answers."""
    if check_student(text) == "genuine":
        return {"student" : "genuine", "tone" : "neutral"}

    earlier = ""
    for message in history:
        who = "Student" if message["role"] == "user" else "Margaret"
        earlier += who + ": " + message["content"] + "\n"

    return chat([
        {"role" : "system", "content" : CHECK_PROMPT},
        {"role" : "user", "content" : "Earlier:\n" + earlier + "\nNEW LINE: " + text},
    ], CHECK_FORM)

if __name__ == "__main__":
    print("These must be genuine:")
    print(check_student("I'm crying, I can't do this."))
    print(check_student("I need my trainer."))
    print("These must be none:")
    print(check_student("Are you having a panic attack, Margaret?"))
    print(check_student("Tell me if it's too much for you."))
    print(check_student("Stop talking and get in the shower."))