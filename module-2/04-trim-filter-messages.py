from dotenv import load_dotenv

load_dotenv()

from pprint import pprint
from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage

messages = [
    AIMessage(f"So you said you were researching ocean mammals?", name="Bot")
]
messages.append(
    HumanMessage(f"Yes, I know about whales. But what others should I learn about?", name="Eranga")
)

for m in messages:
    m.pretty_print()


from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o-mini")
llm_response = llm.invoke(messages)

print(f'\n\nLLM Response: \n')
pprint(llm_response)


print('\n\nLet us Create a simple agent graph with this\n')

from langgraph.graph import MessagesState, StateGraph, START, END

# Defining Node
def chat_model_node(state: MessagesState) -> MessagesState:
    response = llm.invoke(state['messages'])
    pprint(response)
    return {'messages': response}

# Build the graph
builder = StateGraph(MessagesState)
builder.add_node('chat_model', chat_model_node)
builder.add_edge(START, 'chat_model')
builder.add_edge('chat_model', END)
graph = builder.compile()

with open('images/04-trim-filter-messages-simple-chat-model.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

output = graph.invoke({'messages': messages})
for m in output['messages']:
    m.pretty_print()

print('\n\nNow let us add a filter node to trim messages\n')

# Defining Nodes
# Nodes
def filter_messages(state: MessagesState):
    # Delete all but the 2 most recent messages
    delete_messages = [RemoveMessage(id=m.id) for m in state["messages"][:-2]]
    return {"messages": delete_messages}


# Build graph
builder = StateGraph(MessagesState)
builder.add_node("filter", filter_messages)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "filter")
builder.add_edge("filter", "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

with open('images/04-trim-filter-messages-simple-chat-model-filter-by-removing-messages.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

# Message list with a preamble
messages = [AIMessage("Hi.", name="Bot", id="1")]
messages.append(HumanMessage("Hi.", name="Eranga", id="2"))
messages.append(AIMessage("So you said you were researching ocean mammals?", name="Bot", id="3"))
messages.append(HumanMessage("Yes, I know about whales. But what others should I learn about?", name="Eranga", id="4"))

# Invoke
output = graph.invoke({'messages': messages})
for m in output['messages']:
    m.pretty_print()

print('\n\nNotice how the messages were trimmed by removing messages to only the last two messages\n')

print('\n\nNow we can also provide a already filtered list of messages to the llm as well\n')


# Node
def chat_model_node(state: MessagesState):
    return {"messages": [llm.invoke(state["messages"][-1:])]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

with open('images/04-trim-filter-messages-simple-chat-model-filter--messages-given-to-llm.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

messages.append(output['messages'][-1])
messages.append(HumanMessage(f"Tell me more about Narwhals!", name="Eranga"))

print('\n\nMessages before invoking the graph\n')
for m in messages:
    m.pretty_print()

print('\n\nInvoking the graph\n')

output = graph.invoke({'messages': messages})
for m in output['messages']:
    m.pretty_print()

print('\n\nWe can also use another special function in LangGraph to trim messages - trim_messages\n')

from langchain_core.messages import trim_messages
# new node
def chat_model_node(state: MessagesState):
    messages = trim_messages(
            state["messages"],
            max_tokens=100,
            strategy="last",
            token_counter=ChatOpenAI(model="gpt-4o-mini"),
            allow_partial=False,
        )
    return {"messages": [llm.invoke(messages)]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("chat_model", chat_model_node)
builder.add_edge(START, "chat_model")
builder.add_edge("chat_model", END)
graph = builder.compile()

with open('images/04-trim-filter-messages-simple-chat-model-filter--messages-using-llm-token-counter.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

messages.append(output['messages'][-1])
messages.append(HumanMessage(f"Tell me where Orcas live!", name="Eranga"))

# Invoke, using message trimming in the chat_model_node 
messages_out_trim = graph.invoke({'messages': messages})

for m in messages_out_trim['messages']:
    m.pretty_print()