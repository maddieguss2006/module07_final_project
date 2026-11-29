# fake_model.py
# Author: Madison Riley Guss


class FakeModel:
    """A test stand-in model that returns pre-programmed decisions in order."""

    def __init__(self, decisions):
        """Store the list of decisions to return on each call to decide."""
        self.decisions = list(decisions)
        self.index = 0

    def decide(self, instructions, history, tools):
        """Return the next decision in the list, or None if exhausted."""
        if self.index >= len(self.decisions):
            return None
        decision = self.decisions[self.index]
        self.index += 1
        return decision
