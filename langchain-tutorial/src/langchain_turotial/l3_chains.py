from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from llm import get_llm


prompt = ChatPromptTemplate.from_messages([
("system", "You summarize text for busy people. Use exactly {n} bullet points."),
("human", "{text}"),
])
llm = get_llm()
parser = StrOutputParser()
TEXT = (
"Solr is a search platform built on Lucene. It stores documents in collections, "
"supports keyword search, filters and facets, and since version 9 it can also "
"store vectors and run nearest-neighbour search."
)

# 1) The long way: three steps by hand
value = prompt.invoke({"n": 2, "text": TEXT})
message = llm.invoke(value)
print(parser.invoke(message))

# 2) The chain: the same three steps joined with |
chain = prompt | llm | parser
print(chain.invoke({"n": 2, "text": TEXT}))


# 3) Free extras: every chain also has batch() and stream()
answers = chain.batch([{"n": 1, "text": TEXT}, {"n": 3, "text": TEXT}])
print(len(answers), "answers")
for piece in chain.stream({"n": 2, "text": TEXT}):
    print(piece, end="", flush=True)
print()

# 4) Add a plain Python function as the last step. LangChain turns it into a step for you:
chain = prompt | llm | parser | (lambda text: text.upper())
print(chain.invoke({"n": 2, "text": TEXT}))