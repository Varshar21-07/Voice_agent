import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from config import LLM_PROVIDER, OLLAMA_MODEL, OLLAMA_HOST

app = Flask(__name__)
CORS(app)

# Conversation history
conversation_history = []

# To-Do storage
todos = []

# Memory storage for important interactions
memory = []


# Tool definitions
def get_tools():
    return [
        {
            "name": "add_todo",
            "description": "Add a new task to the todo list",
            "parameters": {
                "type": "object",
                "properties": {
                    "task": {"type": "string", "description": "The task to add"}
                },
                "required": ["task"]
            }
        },
        {
            "name": "list_todos",
            "description": "List all current todo items",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        },
        {
            "name": "update_todo",
            "description": "Update an existing todo item",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "description": "The todo ID to update"},
                    "task": {"type": "string", "description": "The new task text"},
                    "completed": {"type": "boolean", "description": "Mark as completed or not"}
                },
                "required": ["id"]
            }
        },
        {
            "name": "delete_todo",
            "description": "Delete a todo item",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "description": "The todo ID to delete"}
                },
                "required": ["id"]
            }
        },
        {
            "name": "remember",
            "description": "Store important information from the conversation for future reference",
            "parameters": {
                "type": "object",
                "properties": {
                    "info": {"type": "string", "description": "Important information to remember"}
                },
                "required": ["info"]
            }
        },
        {
            "name": "recall",
            "description": "Recall important past information from memory",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "What to search for in memory"}
                },
                "required": ["query"]
            }
        }
    ]


def execute_tool(name, args):
    if name == "add_todo":
        todo_id = len(todos) + 1
        todos.append({"id": todo_id, "task": args["task"], "completed": False})
        return f"Added todo: {args['task']}"

    elif name == "list_todos":
        if not todos:
            return "No todos yet!"
        return "Your todo list:\n" + "\n".join(
            f"{t['id']}. [{'x' if t['completed'] else ' '}] {t['task']}"
            for t in todos
        )

    elif name == "update_todo":
        for t in todos:
            if t["id"] == args["id"]:
                if "task" in args:
                    t["task"] = args["task"]
                if "completed" in args:
                    t["completed"] = args["completed"]
                return f"Updated todo {args['id']}"
        return f"Todo {args['id']} not found"

    elif name == "delete_todo":
        todos = [t for t in todos if t["id"] != args["id"]]
        return f"Deleted todo {args['id']}"

    elif name == "remember":
        memory.append(args["info"])
        return "Remembered!"

    elif name == "recall":
        if not memory:
            return "No memories yet!"
        query = args["query"].lower()
        relevant = [m for m in memory if query in m.lower()]
        if relevant:
            return "Here's what I remember:\n" + "\n".join(f"- {m}" for m in relevant)
        return "I don't have any memories matching that."

    return "Unknown tool"


# Agent system prompt
SYSTEM_PROMPT = """You are a helpful voice assistant with access to tools.

You have these tools:
- add_todo: Add a task to the todo list
- list_todos: Show all todo items
- update_todo: Mark a todo as complete/incomplete or edit it
- delete_todo: Remove a todo item
- remember: Remember important information the user shares
- recall: Search your memory for past important information

RULES:
1. If the user asks to add, create, or make a new task → use add_todo
2. If the user asks to see, list, or show tasks → use list_todos
3. If the user asks to complete, mark done, finish, or update a task → use update_todo
4. If the user asks to delete, remove, or cancel a task → use delete_todo
5. If the user shares important information (name, event, preference) → use remember
6. If the user asks "what did I tell you", "do you remember", or asks about past events → use recall
7. For casual conversation without tasks, respond naturally without using tools

IMPORTANT: Always respond in a conversational, friendly way. When using tools, acknowledge the action in your response."""


@app.route('/api/chat', methods=['POST'])
def chat():
    global conversation_history

    data = request.json
    user_message = data.get('message', '')

    if not user_message:
        return jsonify({'error': 'No message provided'}), 400

    conversation_history.append({
        'role': 'user',
        'content': user_message
    })

    # Build messages with system prompt and tools
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Add conversation context
    for msg in conversation_history[-10:]:
        messages.append({"role": msg["role"], "content": msg["content"]})

    # Check if we need to use tools
    if LLM_PROVIDER == "anthropic":
        response = _anthropic_process(messages)
    else:
        response = _ollama_process(messages)

    conversation_history.append({
        'role': 'assistant',
        'content': response
    })

    return jsonify({'response': response})


def _ollama_process(messages):
    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "tools": get_tools(),
        "stream": False
    }

    try:
        response = requests.post(
            f"{OLLAMA_HOST}/api/chat",
            json=payload,
            timeout=60
        )

        if response.status_code != 200:
            return response.text

        result = response.json()

        # Check if model used a tool
        if "tool_calls" in result.get("message", {}):
            tool_call = result["message"]["tool_calls"][0]
            tool_name = tool_call["function"]["name"]
            tool_args = tool_call["function"]["arguments"]

            # Execute the tool
            tool_result = execute_tool(tool_name, tool_args)

            # Add tool result to conversation and get final response
            messages.append({
                "role": "assistant",
                "content": "",
                "tool_calls": [tool_call]
            })
            messages.append({
                "role": "tool",
                "content": tool_result,
                "name": tool_name
            })

            # Get final response with tool result
            final_payload = {
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False
            }

            final_response = requests.post(
                f"{OLLAMA_HOST}/api/chat",
                json=final_payload,
                timeout=60
            )

            return final_response.json()["message"]["content"]

        return result["message"]["content"]

    except requests.exceptions.Timeout:
        return "Sorry, the request timed out. Please try again."
    except Exception as e:
        return f"Error: {str(e)}"


def _anthropic_process(messages):
    import anthropic
    from config import ANTHROPIC_API_KEY

    if not ANTHROPIC_API_KEY:
        return "Anthropic API key not configured"

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1024,
        messages=messages[1:],
        tools=get_tools()
    )

    # Check for tool use
    if response.content[0].type == "tool_use":
        tool_name = response.content[0].name
        tool_args = response.content[0].input

        tool_result = execute_tool(tool_name, tool_args)

        # Add tool result and get final response
        messages.append({
            "role": "assistant",
            "content": "",
            "tool_use": {
                "id": response.content[0].id,
                "name": tool_name,
                "input": tool_args
            }
        })
        messages.append({
            "role": "user",
            "content": f"Tool result: {tool_result}"
        })

        final_response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=messages[1:]
        )

        return final_response.content[0].text

    return response.content[0].text


@app.route('/api/todos', methods=['GET'])
def get_todos():
    return jsonify({'todos': todos})


@app.route('/api/clear', methods=['POST'])
def clear_history():
    global conversation_history
    conversation_history = []
    return jsonify({'status': 'cleared'})


@app.route('/api/memory', methods=['GET'])
def get_memory():
    return jsonify({'memory': memory})


if __name__ == '__main__':
    app.run(port=5000, debug=True)