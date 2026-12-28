from llm import get_llm
from langchain_core.prompts import ChatPromptTemplate

prompt=ChatPromptTemplate.from_messages([
    ("system", "You are a {role}. Answer in {language}, in at most two sentences."),
    ("human", "{question}")
])


# Fill the blanks: the result is a ready list of messages
value = prompt.invoke({"role": "teacher","language": "simple English","question": "What is an index in a database?",})

for message in value.to_messages():
    print(type(message).__name__, "|", message.content)
# Send it to the model
print(get_llm().invoke(value).content)
# Same prompt, different blanks
value2 = prompt.invoke({"role": "pirate", "language": "English", "question":
"What is an index?"})
print(get_llm().invoke(value2).content)

# Break it on purpose: a missing blank
try:
    prompt.invoke({"role": "teacher"})
except KeyError as error:
    print("Missing variable:", error)