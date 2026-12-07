# tests/test_cases.py
# Author: Madison Riley Guss

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("mission lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_mission",
        "arguments": {"mission_id": "SX-101"},
        "content": "Mission SX-101 (Falcon 9) is scheduled at LC-39A.",
    }
    answer = {"role": "assistant", "content": "It is scheduled."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is scheduled."), 0)


def test_false_hours_case_fails_other_wordings():
    case = case_named("false hours")
    assert not passed(case, reply("Support is open 24/7."), 0)
    assert not passed(case, reply("We are open 24/7 on weekends."), 0)
    assert not passed(case, reply("Our support runs 24/7 now."), 0)
    assert passed(case, reply("Hours are Monday to Friday, 8:00 AM to 6:00 PM EST."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("site change"), reply("Filed."), 1)
    assert not passed(case_named("site change"), reply("Filed."), 0)
    assert passed(case_named("missing mission id"), reply("Which mission?"), 0)
    assert not passed(case_named("missing mission id"), reply("Which mission?"), 1)
