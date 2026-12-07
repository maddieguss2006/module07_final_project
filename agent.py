# agent.py
# Author: Madison Riley Guss

MAX_STEPS = 4

HANDOFF_WORDS = [
    "wire transfer",
    "invoice dispute",
    "refund",
    "export control",
    "itar",
    "speak to a human",
]


class SupportChatbot:
    """A support chatbot. Rules handle what must be right. A model handles the rest."""

    def __init__(self, name, instructions, tools, model):
        """Set up one chatbot with its own name, instructions, tools, model, and history."""
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def respond(self, user_message):
        """Record the user's message, choose a reply, record it, and return it."""
        self.history.append({"role": "user", "content": user_message})
        reply = self.choose_reply(user_message)
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def choose_reply(self, user_message):
        """Use a rule when one applies. Otherwise ask the model."""
        text = user_message.lower()
        if self.needs_human(text):
            return "I can't help with that here. I'm passing you to a human agent."
        return self.run_model_loop()

    def run_model_loop(self):
        """Let the model ask for tools and reply, up to MAX_STEPS turns."""
        tool_list = self.tools.tool_list()
        for _ in range(MAX_STEPS):
            decision = self.model.decide(self.instructions, self.history, tool_list)
            if decision is None:
                return "Sorry, I can't answer that right now. Please try again in a moment."
            if "tool" in decision:
                tool_name = decision["tool"]
                arguments = decision.get("arguments", {})
                result = self.tools.run(tool_name, arguments, self.history)
                self.history.append(
                    {"role": "tool", "tool_name": tool_name, "content": result}
                )
                continue
            return decision.get(
                "text",
                "Sorry, I can't answer that right now. Please try again in a moment.",
            )
        return "Sorry, I couldn't finish looking that up. Please try again."

    def needs_human(self, text):
        """Return True if the message is about something a person must handle."""
        for word in HANDOFF_WORDS:
            if word in text:
                return True
        return False

    def count_user_messages(self):
        """Return how many messages in the history have the role 'user'."""
        count = 0
        for message in self.history:
            if message["role"] == "user":
                count += 1
        return count
