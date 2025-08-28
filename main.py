from backend.chains.motivation_graph import build_motivation_graph

def main():
    print("🌟 Welcome to Daily Motivation Buddy (LangGraph + Gemini Edition) 🌟\n")

    mood = input("How are you feeling today? ")
    goal = input("What's your main goal for today? ")

    graph = build_motivation_graph()
    final_state = graph.invoke({"mood": mood, "goal": goal})

    print("\n✨ Your Personalized Motivation ✨\n")
    print("💬 Quote:\n", final_state["quote"])
    print("\n📋 Plan:\n", final_state["plan"])
    print("\n💡 Tip:\n", final_state["tip"])

if __name__ == "__main__":
    main()
