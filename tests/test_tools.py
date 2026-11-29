import database
from tools import SpaceXTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SpaceXTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_mission_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_mission",
        {"mission_id": "What is the status of SX-101?"},
        customer("What is the status of SX-101?"),
    )
    assert "SX-101" in reply
    assert "scheduled" in reply


def test_change_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    history = customer("Please move mission SX-102 to SLC-4E")
    reply = tools.run(
        "request_launch_site_change",
        {"mission_id": "SX-102", "new_launch_site": "SLC-4E"},
        history,
    )
    assert "Request 1 was sent to staff." in reply
    assert database.find_mission(tools.db_file, "SX-102")["launch_site"] == "SLC-40"
    assert len(database.waiting_requests(tools.db_file)) == 1


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_mission", {"mission_id": "SX-101"}, customer("SX-101"))
    assert reply == "There is no tool named delete_mission."


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_mission", {}, customer("Where is my mission?"))
    assert reply == "The mission ID is missing. Ask the customer for it."


def test_made_up_mission_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_mission", {"mission_id": "SX-102"}, customer("Where is SX-101?")
    )
    assert "has not given that mission ID" in reply
