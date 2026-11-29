# main.py
# Author: Madison Riley Guss

from agent import SupportChatbot
from database import (
    all_launches,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from keyword_model import KeywordModel
from settings import DB_FILE, INSTRUCTIONS
from tools import SpaceXTools

create_tables(DB_FILE)
bot = SupportChatbot("Atlas", INSTRUCTIONS, SpaceXTools(DB_FILE), KeywordModel())

print("Type a message, or type quit to stop.")
user_message = input("You: ")
while user_message != "quit":
    print(f"{bot.name}: {bot.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(bot.history)}")

print("Staff review")
for request in waiting_requests(DB_FILE):
    number = request["number"]
    print(f"Request {number}: {request['mission_id']} to {request['new_launch_site']}")
    answer = input("Approve? yes or no: ")
    if answer == "yes":
        print(approve_request(DB_FILE, number))
    elif answer == "no":
        print(reject_request(DB_FILE, number))
    else:
        print(f"Request {number} is still waiting.")

for launch in all_launches(DB_FILE):
    print(launch["mission_id"], launch["launch_site"])
