from langchain_core.messages import HumanMessage,SystemMessage,BaseMessage
from llm import get_llm

llm= get_llm()

messages: list[BaseMessage] = [
    SystemMessage("You are a strict teacher."),
    HumanMessage("My name is Amgad. What is a database?")
]

reply= llm.invoke(messages)
print(type(reply).__name__) #AIMessage
print(reply.content)
print(reply.usage_metadata)
print(reply.tool_calls)

# 1) The model has no memory: this call knows nothing about the first one
print(llm.invoke("What is my name?").content)

# 2) Memory = we resend the history ourselves
messages.append(reply)
messages.append(HumanMessage("What is my name?"))
print(llm.invoke(messages).content)
print(len(messages), "messages in the list")