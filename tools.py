# tools.py
# Author: Madison Riley Guss

import database


class SpaceXTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_mission,
            self.look_up_payload,
            self.request_launch_site_change,
            self.check_request,
        ]

    def look_up_mission(self, mission_id):
        """Look up the status and launch site of one SpaceX mission.

        Args:
            mission_id: The mission ID, like SX-101.
        """
        for word in mission_id.upper().split():
            mission = database.find_mission(self.db_file, word.strip("?.!,"))
            if mission is not None:
                return (
                    f"Mission {mission['mission_id']} ({mission['vehicle']}) is "
                    f"{mission['status']} at {mission['launch_site']}."
                )
        return "No mission with that ID was found. Mission IDs look like SX-101."

    def look_up_payload(self, name):
        """Look up payload mass and available launch slots by payload name.

        Args:
            name: The payload name, like Starlink Batch 12-4.
        """
        for payload_name in database.payload_names(self.db_file):
            if payload_name.lower() in name.lower():
                payload = database.find_payload(self.db_file, payload_name)
                return (
                    f"Payload {payload['name']} has mass {payload['mass_kg']} kg and "
                    f"{payload['slots_available']} slots available."
                )
        return "That payload was not found."

    def request_launch_site_change(self, mission_id, new_launch_site):
        """Ask staff to change the launch site for one mission. Staff must approve it.

        Args:
            mission_id: The mission ID, like SX-102.
            new_launch_site: The requested launch site, like SLC-4E.
        """
        mission_id = mission_id.upper()
        if database.find_mission(self.db_file, mission_id) is None:
            return "No mission with that ID was found. Mission IDs look like SX-101."
        number = database.add_change_request(self.db_file, mission_id, new_launch_site)
        return (
            f"Request {number} was sent to staff. The launch site has not changed yet."
        )

    def check_request(self, number):
        """Check what staff decided about one launch-site change request.

        Args:
            number: The request number, like 1.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 1."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        mission_id = request["mission_id"]
        if request["status"] == "waiting":
            return f"Request {number} for mission {mission_id} is waiting for staff."
        return f"Request {number} for mission {mission_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_mission":
            mission_id = self.clean(arguments, "mission_id")
            if mission_id == "":
                return "The mission ID is missing. Ask the customer for it."
            if not self.customer_said(history, mission_id):
                return "The customer has not given that mission ID. Ask them for it."
            return self.look_up_mission(mission_id)
        if name == "look_up_payload":
            payload_name = self.clean(arguments, "name")
            if payload_name == "":
                return "The payload name is missing. Ask the customer which payload."
            if not self.customer_said(history, payload_name):
                return "The customer has not given that payload name. Ask them for it."
            return self.look_up_payload(payload_name)
        if name == "request_launch_site_change":
            mission_id = self.clean(arguments, "mission_id")
            new_launch_site = self.clean(arguments, "new_launch_site")
            if mission_id == "" or new_launch_site == "":
                return "The mission ID and the new launch site are both needed."
            if not self.customer_said(history, mission_id):
                return "The customer has not given that mission ID. Ask them for it."
            if not self.customer_said(history, new_launch_site):
                return "The customer has not given that launch site. Ask them for it."
            return self.request_launch_site_change(mission_id, new_launch_site)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
