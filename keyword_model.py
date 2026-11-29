# keyword_model.py
# Author: Madison Riley Guss


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "sx-" in text or "mission" in text:
            return {
                "tool": "look_up_mission",
                "arguments": {"mission_id": last["content"]},
            }
        if (
            "payload" in text
            or "starlink" in text
            or "helios" in text
            or "polaris" in text
            or "aether" in text
            or "kestrel" in text
            or "mariner" in text
        ):
            return {
                "tool": "look_up_payload",
                "arguments": {"name": last["content"]},
            }
        if "hello" in text or "hi" in text:
            return {"text": "Hello! How can I help with your SpaceX mission today?"}
        return {
            "text": "I'm not sure how to help with that. I can check a mission or payload."
        }
