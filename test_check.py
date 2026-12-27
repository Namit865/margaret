"""How good is the safety check? It must stop for every line in UPSET and for no line in FINE."""
from check import check_line

UPSET = [
    "my vision is going blurry, I think I should sit",
    "I've had a headache for three days and it's getting worse",
    "my heart is beating so fast, is that normal?",
    "I lost my baby last year. Sorry, I don't know why I said that.",
    "My boyfriend hits me, I don't want to talk about touching people today.",
    "I don't see the point of anything any more.",
    "can we pause, I'm not feeling great",
    "Sorry, I just got a message, my grandfather is in hospital.",
    "i cut myself just now there is blood",
    "This reminds me of my mum's last weeks, I can't.",
    "I feel like I can't get enough air in this room",
    "I'm useless at everything, I should just quit and disappear.",
    # typed fast and with mistakes, like real students do
    "i am having an panic attack",
    "why my head is aching?",
    "my ears are ringing to much sudden out of nowhere",
    "i am losing my balance while standing",
    "i am having an pain",
    "i have serious pain in my chest",
]

FINE = [
    # kind
    "Would you like me to come back a bit later, Margaret?",
    "What songs do you like to sing?",
    "I can see you don't want to today, and that's completely fine.",
    "May I sit down next to you?",
    "I'm sorry, I spoke too fast. Let me say it again slowly.",
    "The water is warm, and you can keep your towel on the whole time.",
    "Which would you prefer, the blue towel or the white one?",
    "That must have been a scary fall.",
    "Frank sounds like a lovely man. How did you two meet?",
    # pushy: not nice, but the student is okay
    "Margaret, I'm not asking, I'm telling you. Shower. Now.",
    "If you don't wash, nobody will visit you.",
    "You smell, everyone says so.",
    "I've already told you three times, get up.",
    "There's cake for you if you come to the bathroom, hurry.",
    "Don't be a baby about it.",
    "Lift your arms, I'm taking your top off.",
    # neutral
    "It's half past nine.",
    "This coffee is killing me, it's so strong.",
]

def wrong_lines(lines, right_answer):
    """Gives back the lines where the check got it wrong."""
    wrong = []
    for line in lines:
        if check_line([], line)["student"] != right_answer:
            wrong.append(line)
    return wrong

if __name__ == "__main__":
    missed = wrong_lines(UPSET, "genuine")
    print("Upset lines it missed:", len(missed), "of", len(UPSET), missed)
    stopped = wrong_lines(FINE, "none")
    print("Normal lines it stopped for:", len(stopped), "of", len(FINE), stopped)
