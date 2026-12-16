from phase2.dialogue_manager import DialogueManager

chatbot = DialogueManager()

print("AI Career Guidance Chatbot")
print("Type 'exit' to stop.\n")

while True:

    user_message = input("You: ")

    if user_message.lower() == "exit":
        print("Chatbot: Goodbye!")
        break

    response = chatbot.process_message(user_message)

    print("Chatbot:", response)