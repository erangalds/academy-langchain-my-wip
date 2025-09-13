# Trim and Filter Messages

This script, 04-trim-filter-messages.py, demonstrates various techniques for managing the conversation history in a LangGraph application. The primary goal is to control the number of messages sent to the Language Model (LLM) to stay within context window limits and manage costs.

The script showcases three main strategies for trimming and filtering messages.

1. Simple Chat Model (Baseline)

    First, a baseline graph is created with a single node that calls the LLM. This shows the default behavior where the entire message history is passed to the model.

    ```python
    from langgraph.graph import MessagesState, StateGraph, START, END
    from langchain_openai import ChatOpenAI

    llm = ChatOpenAI(model="gpt-4o-mini")

    # Defining Node
    def chat_model_node(state: MessagesState) -> MessagesState:
        response = llm.invoke(state['messages'])
        return {'messages': response}

    # Build the graph
    builder = StateGraph(MessagesState)
    builder.add_node('chat_model', chat_model_node)
    builder.add_edge(START, 'chat_model')
    builder.add_edge('chat_model', END)
    graph = builder.compile()
    ```

2. Filtering by Removing Messages

    This method introduces a filter node into the graph. This node explicitly removes all but the two most recent messages from the state using RemoveMessage. This is a direct way to keep the conversation history concise.

    ```python
    from langchain_core.messages import RemoveMessage

    # Node to filter messages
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
    ```

3. Filtering by Slicing
    
    Instead of removing messages from the state, this technique modifies the chat_model_node to only pass a slice of the message history to the LLM. In this case, only the very last message (state["messages"][-1:]) is sent, which means the LLM has minimal context from the preceding conversation.

    ```python
    # Node that passes only the last message to the LLM
    def chat_model_node(state: MessagesState):
        return {"messages": [llm.invoke(state["messages"][-1:])]}

    # Build graph
    builder = StateGraph(MessagesState)
    builder.add_node("chat_model", chat_model_node)
    # ... graph setup ...
    ```

4. Trimming Messages with a Token Counter

    This is the most sophisticated method shown. It uses the trim_messages utility from langchain_core.messages. This function intelligently truncates the list of messages based on a specified max_tokens limit.

    It requires:
    + max_tokens: The maximum number of tokens allowed.
    
    + strategy: How to trim the messages. "last" keeps the most recent messages.
    
    + token_counter: A model or tokenizer to count the tokens in the messages accurately.

    This ensures that the context sent to the LLM fits within its limits while preserving as much of the recent conversation as possible.

    ```python
    from langchain_core.messages import trim_messages

    # Node using trim_messages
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
    # ... graph setup ...
    ```

    For each of these graph variations, the script saves a PNG image visualizing the graph's structure.




