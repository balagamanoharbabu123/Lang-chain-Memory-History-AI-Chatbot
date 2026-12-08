"""
chatbot_cli.py
--------------
Run the chatbot in the terminal. Best file to start with and test your setup.

    python chatbot_cli.py
"""

from chatbot_core import ask_stream, build_chatbot

SESSION_ID = "terminal-session"


def main():
    store = {}  # our memory lives here
    chatbot = build_chatbot(store)

    print("Chatbot ready! Type 'exit' to quit, 'history' to see saved messages.\n")

    while True:
        question = input("You: ").strip()
        if not question:
            continue
        if question.lower() == "exit":
            print("Bye!")
            break
        if question.lower() == "history":
            history = store.get(SESSION_ID)
            if history is None or not history.messages:
                print("(no messages yet)\n")
            else:
                for msg in history.messages:
                    print(f"  [{msg.type}] {msg.content}")
                print()
            continue

        print("Bot: ", end="", flush=True)
        for piece in ask_stream(chatbot, question, SESSION_ID):
            print(piece, end="", flush=True)
        print("\n")


if __name__ == "__main__":
    main()
