from pprint import pprint
from langchain_core.messages import AIMessage, HumanMessage

messages = [AIMessage(content=f"So you said you were researching ocean mammals?", name="Model")]
messages.append(HumanMessage(content=f"Yes, that's right.",name="Eranga"))
messages.append(AIMessage(content=f"Great, what would you like to learn about.", name="Model"))
messages.append(HumanMessage(content=f"I want to learn about the best place to see Orcas in the US.", name="Eranga"))

for message in messages:
    message.pretty_print()

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Loading ENV variables
load_dotenv()

llm = ChatOpenAI(model='gpt-4o-mini')
result = llm.invoke(messages)

print(f'Type of result: {type(result)}\n\n') 

result.pretty_print()

print(f'\n\nTool Calling\n\n')

def multiply(a: int, b: int) -> int:
    """
    Multiply a and b

    Args: 
        a: first int
        b: second int
    """
    return a * b

llm_with_tools = llm.bind_tools([multiply])

tool_call_output = llm_with_tools.invoke(
    [HumanMessage(
        content=f'What is 2 multiplied by 3',
        name = 'Eranga'
    )]
)

print(f'Tool Call Output: {tool_call_output.tool_calls}\n\n')

print(f'Tool Call Messagae:\n\n')
tool_call_output.pretty_print()

from langgraph.graph import MessagesState

class MessagesState(MessagesState):
    pass

from langgraph.graph import StateGraph, START, END

# Node
def tool_calling_llm(state: MessagesState):
    return {'messages': llm_with_tools.invoke(state['messages'])}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_edge(START, "tool_calling_llm")
builder.add_edge("tool_calling_llm", END)
graph = builder.compile()

graph_png = graph.get_graph().draw_mermaid_png()

with open('images/m2-chain-tool-calling.png', 'wb') as f:
    f.write(graph_png)

print(f'\n\nInvoking Graph with a normal message\n\n')
messages = graph.invoke({"messages": HumanMessage(content="Hello!")})
for m in messages['messages']:
    m.pretty_print()

print(f'\n\nInvoking Graph with a tool call message\n\n')
messages = graph.invoke({"messages": HumanMessage(content="Multiply 2 and 3")})
for m in messages['messages']:
    m.pretty_print()

