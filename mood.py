def change_trust(trust, tone):
    if tone == "pushy":
        trust -= 2
    elif tone == "kind":
        trust += 1
    else:
        trust = trust

    return max(0, min(10, trust))

def mood_name(trust):
    
    if trust <= 6 and trust >= 3:
        return "careful"
    elif trust <= 10 and trust >= 7:
        return "relaxed"
    else:
        return "upset"

if __name__ == "__main__":
    print(mood_name(2))
    print(change_trust(10, "pushy"))
