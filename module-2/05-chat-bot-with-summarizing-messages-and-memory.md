# Chatbot with Message Summarization

Trimming Messages, or filtering messages in the Agent nodes is not efficient and requires effort. Therefore, let's try to build a chatbot where we use LLM to produce the running summary of the conversation. This allows us to retain a compressed representation of the full conversation, rather than just removing it with trimming or filtering. 

This Python script implements a chatbot using the langgraph library. Its main feature is the ability to hold a conversation and, once the conversation exceeds a certain length, automatically summarize it to maintain a compact history.

Here’s a breakdown of how it works:

1. State Management (State class)

    ```python
    class State(MessagesState):
        summary: str
    ```

    The script defines a custom State that inherits from MessagesState. MessagesState already provides a messages list to store the conversation history. This custom state adds a summary string field to hold a running summary of the chat.

2. Core Nodes (The "Do-ers")

    The graph has two main nodes that perform actions:

    + `call_model` (The Chatbot):

        +  This node is responsible for generating a response to the user.
        + Before calling the AI model, it checks if a summary exists in the state.
        + If a summary is present, it adds it as a SystemMessage to the beginning of the prompt, giving the model context from the earlier parts of the conversation (e.g., "Summary of conversation earlier: ...").
        + It then invokes the model and returns the new message.
    + `summarize_conversation` (The Summarizer):

        + This node is triggered when the conversation gets long.
        + It creates a new prompt to ask the model to either create a summary (if none exists) or extend the existing summary with the latest messages.
        + After the model generates the new summary, this node deletes all but the last two messages from the state using RemoveMessage. This is the key to keeping the active conversation history short.
        + It updates the summary in the state with the newly generated one.

3. Control Flow (should_continue function)

    ```python
    def should_continue(state: State) -> Literal ["summarize_conversation",END]:
        if len(state["messages"]) > 6:
            return "summarize_conversation"
        return END
    ```

    This function acts as a router. After the call_model node runs, this function is called to decide what to do next:

    If the number of messages in the state is greater than 6, it directs the graph to the summarize_conversation node.
    Otherwise, it ends the current turn (END).

4. Graph Definition and Memory
    The script builds a StateGraph with the nodes and edges defined above.
    Memory: It uses a MemorySaver as a checkpointer. This is crucial because it saves the entire state (both messages and the summary) between user interactions. The conversation is tied to a specific thread_id in the config, ensuring that each turn picks up the state from where the last one left off.

5. Execution Flow
    
    The final part of the script demonstrates the chatbot in action:

        1. It starts a conversation with a few messages.
        2. It then checks the state for a summary, which is initially empty because the 6-message threshold hasn't been reached.
        3. It sends another message, pushing the total count above six.
        4. This triggers the should_continue function to route to the summarize_conversation node. The graph then generates a summary and trims the message history.
        5. Finally, it checks the state again, and this time, a summary of the conversation is present, because the number of messages exceeds the threshold which was 6. 