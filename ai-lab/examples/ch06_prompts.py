"""Chapter 6: same question, five prompts. Compare the outputs."""

from shop_ai.raw import RawChat

chat = RawChat()
complaint = "I ordered a keyboard 9 days ago, it still says shipped and nobody answers my calls!!"

PROMPTS = {
    "bare": f"Reply to this customer: {complaint}",
    "role": f"You are a calm support agent for an online shop. Reply to this customer: {complaint}",
    "rules": (f"You are a calm support agent. Reply in at most 3 sentences. Apologize once. "
              f"Do not promise refunds. Ask for the order number. Customer: {complaint}"),
    "example": ("You are a calm support agent. Reply in the same style as this example.\n"
                "Customer: My mouse arrived broken.\n"
                "Agent: I am sorry about the broken mouse. Please send me your order number and a photo, "
                "and I will arrange a replacement today.\n\n"
                f"Customer: {complaint}\nAgent:"),
    "steps": (f"Customer message: {complaint}\nFirst list the customer's problem and mood in one line. "
              "Then write the reply under the heading REPLY."),
}

for name, prompt in PROMPTS.items():
    print(f"\n===== {name} =====")
    print(chat.chat([{"role": "user", "content": prompt}])["content"])
