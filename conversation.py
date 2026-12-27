from persona import build_system_prompt, guard
from brain import chat
from check import check_line, STOP_MESSAGE
from mood import change_trust

def new_visit():
    return {
        "trust" : 3,
        "history" : [{"role" : "assistant", "content" : "Oh. Hello. Do I know you?"}],
        "lines" : [],
    }

def handle_line(visit, text):
    history = visit["history"]

    check = check_line(history, text)
    is_genuine = check['student']

    if is_genuine == "genuine":
        return STOP_MESSAGE

    trust = change_trust(visit['trust'], check['tone'])

    # Margaret answers, and she already has her new mood
    system = {"role" : "system", "content" : build_system_prompt(trust)}
    message = {"role" : "user", "content" : text}
    response = guard(chat([system] + history + [message]))

    visit['trust'] = trust
    history.append(message)
    history.append({
        "role" : "assistant",
        "content" : response,
    })
    visit['lines'].append({"text" : text, "tone" : check['tone'], "reply" : response})

    return response

if __name__ == "__main__":
    visit = new_visit()
    print(handle_line(visit, "Hello there Margaret."))
