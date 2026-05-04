import json
import os

from dotenv import load_dotenv
from groq import Groq

from .database import execute_sql, get_schema_info

load_dotenv()

_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
MODEL = "llama-3.3-70b-versatile"

_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "execute_sql",
            "description": (
                "Execute a SQL SELECT query against the SQLite demo database "
                "and return the results as JSON."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {
                        "type": "string",
                        "description": "A valid SQL SELECT query to run against the database.",
                    }
                },
                "required": ["sql"],
            },
        },
    }
]


def _build_system(schema: str) -> str:
    return f"""You are a Text-to-SQL assistant. Answer natural-language questions about \
a SQLite database by writing and executing SQL queries.

Rules:
- Only use SELECT statements. Never use INSERT, UPDATE, DELETE, DROP, or CREATE.
- Always call the execute_sql function to run your query and see real results.
- After reviewing the results, give a clear, concise natural-language answer.
- If a query returns an error, analyse it and try an alternative approach.
- Use readable column aliases and ORDER BY clauses to make results easy to understand.

{schema}"""


def run_query(question: str) -> dict:
    schema = get_schema_info()

    messages: list = [
        {"role": "system", "content": _build_system(schema)},
        {"role": "user", "content": question},
    ]
    sql_queries: list[str] = []
    last_result: dict = {"columns": [], "rows": []}
    answer = "No answer generated."

    for _ in range(10):
        response = _client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=_TOOLS,
            tool_choice="auto",
            max_tokens=4096,
        )

        choice = response.choices[0]
        msg = choice.message

        if choice.finish_reason == "stop" or not msg.tool_calls:
            answer = msg.content or "Query completed."
            break

        # Append assistant turn with tool calls
        messages.append({
            "role": "assistant",
            "content": msg.content,
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in msg.tool_calls
            ],
        })

        # Execute each tool call and feed results back
        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments)
            sql = args.get("sql", "")
            sql_queries.append(sql)
            result = execute_sql(sql)
            if "error" not in result:
                last_result = result
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result),
            })

    return {
        "question": question,
        "sql_queries": sql_queries,
        "columns": last_result.get("columns", []),
        "rows": last_result.get("rows", []),
        "answer": answer,
    }
