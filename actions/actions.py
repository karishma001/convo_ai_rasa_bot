import re
from typing import Any, Text, Dict, List
from rasa_sdk import Action, FormValidationAction
from rasa_sdk.types import DomainDict
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk import Tracker
from rasa_sdk.events import SlotSet


class ActionTrackOrder(Action):
    def name(self) -> Text:
        return "action_track_order"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        order_number = tracker.get_slot("order_number")

        # Mock database: only "1234abc" is valid
        mock_orders = {
            "1234abc": "August 17th"
        }

        if order_number:
            if order_number in mock_orders:
                delivery_date = mock_orders[order_number]
                dispatcher.utter_message(
                    text=f"✅ Your order {order_number} is on the way and will be delivered by {delivery_date}."
                )
            else:
                dispatcher.utter_message(
                    text=f"❌ Sorry, I couldn't find any order with number {order_number}. Please check and try again."
                )
                return [SlotSet("order_number", None)]  # Reset slot to ask again
        else:
            dispatcher.utter_message(
                text="I couldn't find an order number to track."
            )

        return []


class ValidateOrderTrackingForm(FormValidationAction):
    def name(self) -> Text:
        return "validate_order_tracking_form"

    async def validate_order_number(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:

        # Check format: at least 6 characters alphanumeric allowed
        # Here we set min length 6 for a valid order number
        if re.match(r"^[A-Za-z0-9\-]{6,40}$", slot_value):
            return {"order_number": slot_value}

        # If too short or invalid format
        dispatcher.utter_message(text="⚠️ That doesn't look like a valid order number. Can you re-check?")
        return {"order_number": None}
