from llm import get_llm


print(get_llm().invoke("Say hi in three words").content)