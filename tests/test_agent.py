import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import SpaceXTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Atlas", "Be friendly.", SpaceXTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_mission", {"mission_id": "SX-101"}),
            {"text": "Mission SX-101 is scheduled at LC-39A."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("What is the status of SX-101?")
    assert (
        bot.history[1]["content"] == "Mission SX-101 (Falcon 9) is scheduled at LC-39A."
    )


def test_made_up_launch_site_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_launch_site_change",
                {"mission_id": "SX-102", "new_launch_site": "SLC-4E"},
            ),
            {"text": "Which launch site do you want?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the launch site on mission SX-102")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_fallback_model_uses_keyword_when_primary_is_silent(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("What is the status of SX-101?")
    assert "SX-101" in reply
