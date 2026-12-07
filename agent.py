import json
import sqlite3
import time

from google import genai
from google.genai import types

# configuration and setting the limits
MODEL = "gemini-3.5-flash-lite"
MAX_STEPS = 8           # prevent agent from making tool calls forever
SLEEP_BETWEEN_CALLS = 5  # to avoid hitting api req limits
client = genai.Client()  # reads GEMINI_API_KEY from the environment

SYSTEM = (
    "You are a data analyst. A SQLite database is available through the run_sql tool. "
    "Inspect the schema first (SELECT name, sql FROM sqlite_master). "
    "Never state a number you did not get from a tool result. "
    "If the data cannot answer the question, say so."
)

#tool declaration- gemini what it can do
run_sql_decl = types.FunctionDeclaration(
    name="run_sql",
    description="Run a read-only SQLite query against shop.db. Returns columns and up to 50 rows as JSON.",
    parameters={
        "type": "object",
        "properties": {"query": {"type": "string", "description": "A SQLite SELECT query"}},
        "required": ["query"],
    },
)
#connecting tool to gemini
CONFIG = types.GenerateContentConfig(
    system_instruction=SYSTEM,
    tools=[types.Tool(function_declarations=[run_sql_decl])],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)
# this function executes the query
def run_sql(query: str) -> str: # it accepts one argument query
    try:
        conn=sqlite3.connect("file:shop.db?mode=ro", uri=True)   # connects sql to database mode=ro read only 
        cur=conn.execute(query)  #cursor it executes the query and stores it in the cursor
        cols=[c[0] for c in cur.description] #extracts the column name returned by sql query 
        rows=cur.fetchmany(50) #retrieves actual data
        conn.close()
        return json.dumps({"columns": cols, "rows": rows})
    
    except Exception as e:
        return f"ERROR: {e}"

def run_agent(question:str): #manages interaction between gemini and python
    contents=[types.Content(role="user", parts=[types.Part(text=question)])]#stores conversation history
    for step in range(1, MAX_STEPS+1):
        resp=client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=CONFIG
        )
        u=resp.usage_metadata  #usage of tokens
        print(f"\n--- step {step} | in={u.prompt_token_count} out={u.candidates_token_count} ---")
        
        # Gemini sometimes returns an empty/malformed function call; count that as a failure
        if not resp.candidates or resp.candidates[0].content is None:
            reason = resp.candidates[0].finish_reason if resp.candidates else "no candidates"
            print("EMPTY RESPONSE, finish_reason:", reason)  #final answer gemini has not requested any other tool
            return None
        contents.append(resp.candidates[0].content)
        calls=resp.function_calls
        if not calls:  #calls contains the tool request made by gemini
            print("FINAL ANSWER:", resp.text)
            return resp.text

        parts = []
        for call in calls:
            args = dict(call.args)
            print("TOOL CALL  :", call.name, args)
            output = run_sql(**args)
            print("TOOL RESULT:", output[:300])
            parts.append(types.Part.from_function_response(name=call.name, response={"result": output}))
        contents.append(types.Content(role="user", parts=parts))
        time.sleep(SLEEP_BETWEEN_CALLS)

    print("HIT MAX_STEPS -> counts as a failure")
    return None


if __name__ == "__main__":
    run_agent("Which month had the highest refund rate?")