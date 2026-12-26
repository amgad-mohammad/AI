"""Chapter 7: get data back, not prose."""

from shop_ai.raw import RawChat
from shop_ai.schemas import Ticket

chat = RawChat()
text = "Order 5531 arrived broken, the screen is cracked. I need this fixed today, I have an exam!"

data = chat.structured(
    [{"role": "system", "content": "Extract a support ticket from the customer message."},
     {"role": "user", "content": text}],
    schema=Ticket.model_json_schema(),
)
ticket = Ticket.model_validate(data)  # Pydantic checks the types. If the model lied, this raises.
print(ticket)
