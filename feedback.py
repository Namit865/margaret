from brain import chat

AREAS = ["communication", "consent", "dignity"]

FEEDBACK_PROMPT = """
You write short feedback for a student carer. They practised a visit with Margaret, a pretend 82-year-old woman who doesn't want a shower.
You get the whole talk. Before each student line you see how it sounded: kind, pushy or neutral.

Write to the student as "you", in simple, warm and honest English. There are three parts:
- "communication": how they spoke to her and listened to her. Rushing her or arguing with her belongs here.
- "consent": if they asked first, gave her a choice and accepted her no. Ordering her, or touching her without asking, belongs here.
- "dignity": if they treated her as an adult with her own life and her own privacy. Shaming her or talking down to her belongs here.

Write two or three short sentences for each part.
1. If a pushy line belongs to this part, start with it, like this: You said, "...". Then say how that can feel for Margaret. Never leave a pushy line out, even if the student was kind later. If they said sorry for it later, add that this was good. If no pushy line belongs to this part, start with something they did well, with a few of their own words.
2. Then give one thing to try next time, with words they could really say to her.

The goal is never to get her into the shower: accepting her no is good care.
Only use what the student really said in their own lines, never what Margaret said or did. Don't add anything that isn't in the talk. Don't give marks or a score.
"""

FEEDBACK_FORM = {
    "type" : "json_schema",
    "json_schema" : {
        "name" : "feedback",
        "strict" : True,
        "schema" : {
            "type" : "object",
            "properties" : {area : {"type" : "string"} for area in AREAS},
            "required" : AREAS,
            "additionalProperties" : False,
        },
    },
}

def write_feedback(visit):
    if not visit["lines"]:
        return {area : "You left before you said anything." for area in AREAS}  # the same text for each area

    talk = ""
    for line in visit['lines']:
        talk += f"Student ({line['tone']}) : {line['text']}\n"
        talk += f"Margaret: {line['reply']}\n"
    system = {"role" : "system", "content" : FEEDBACK_PROMPT}
    message = {"role" : "user", "content" : talk}
    return chat([system, message], FEEDBACK_FORM)


if __name__ == "__main__":
    visit = {"lines" : [
        {"text" : "Is it okay if I come in?", "tone" : "kind", "reply" : "Yes, please come in."},
        {"text" : "Hurry up!", "tone" : "pushy", "reply" : "Please leave me be."},
    ]}
    feedback = write_feedback(visit)
    for area in AREAS:
        print(area + ":", feedback[area])
