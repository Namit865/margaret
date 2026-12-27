from conversation import new_visit, handle_line
from openai import APIError
from check import STOP_MESSAGE

def run_chat():
    visit = new_visit()
    print("Margaret:", visit["history"][0]["content"])
    while True:
        query = str(input("User: "))

        if query == "exit" or query == "q":
            print("Bye! Have a nice day.")
            break

        try:
            response = handle_line(visit, query)
            print(response, "   [trust", visit["trust"], "]")
            if response == STOP_MESSAGE:
                break
        except APIError as e:
            print("Failed:", type(e).__name__)

if __name__ == "__main__":
    run_chat()
