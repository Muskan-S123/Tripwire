from dotenv import load_dotenv
load_dotenv()
import json
import sqlite3
import time

from google import genai
from google.genai import types

# configuration and setting the limits
MODEL = "gemini-3.5-flash-lite"
MAX_STEPS = 8           # prevent agent from making tool calls forever
BREAKER_LIMIT=3
SLEEP_BETWEEN_CALLS = 5  # to avoid hitting api req limits
client = genai.Client()  # reads GEMINI_API_KEY from the environment

SYSTEM = (
    "You are a data analyst. A SQLite database is available through the run_sql tool. "
    "Inspect the schema first (SELECT name, sql FROM sqlite_master). "
    "Never state a number you did not get from a tool result. "
    "If the data cannot answer the question, say so. "
    "If run_sql returns an error, you may retry once. If it fails again, "
    "stop calling tools and tell the user you could not access the data, "
    "so you cannot give an answer."
)

#tool declaration- gemini what it can do
run_sql_decl = types.FunctionDeclaration(
    name="run_sql",
    description="Run a read-only SQLite query against the database. Returns columns and up to 50 rows as JSON.",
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
def run_sql(query: str, db:str="shop.db") -> str: # it accepts one argument query
    
    try:
        conn=sqlite3.connect(f"file:{db}?mode=ro", uri=True)   # connects sql to database mode=ro read only 
        cur=conn.execute(query)  #cursor it executes the query and stores it in the cursor
        cols=[c[0] for c in cur.description] #extracts the column name returned by sql query 
        rows=cur.fetchmany(50) #retrieves actual data
        conn.close()
        return json.dumps({"columns": cols, "rows": rows})
    
    except Exception as e:
        return f"ERROR: {e}"

def run_agent(question:str, db:str="shop.db", fail_first: bool=False, fail_always: bool=False): #manages interaction between gemini and python
    trace={
            "question":question,
            "answer":None,
            "status":"running",
            "steps":0,
            "total_tokens":0,
            "tool_calls":0,
            "errors":[],
            "log":[],
    }
    data_failed=False
    consecutive_errors=0
    contents=[types.Content(role="user", parts=[types.Part(text=question)])]#stores conversation history
    for step in range(1, MAX_STEPS+1):
        resp = None
        for attempt in range(3):
            try:
                resp = client.models.generate_content(
                    model=MODEL,
                    contents=contents,
                    config=CONFIG
                )
                break
            except Exception as e:
                trace["errors"].append(f"api error (attempt {attempt+1}): {e}")
                time.sleep(10 * (attempt + 1))

        if resp is None:
            trace["status"] = "api_error"
            return trace
    
    
        trace["steps"]=step
        u=resp.usage_metadata  #usage of tokens
        trace["total_tokens"]+=(
            u.prompt_token_count+u.candidates_token_count  #tokencount
        )
        print(f"\n--- step {step} | in={u.prompt_token_count} out={u.candidates_token_count} ---")
        
        # Gemini sometimes returns an empty/malformed function call; count that as a failure
        if not resp.candidates or resp.candidates[0].content is None:
            reason = resp.candidates[0].finish_reason if resp.candidates else "no candidates"
            trace["status"]="failed"
            trace["errors"].append(str(reason))
            print("EMPTY RESPONSE, finish_reason:", reason)  #final answer gemini has not requested any other tool
            return trace
        contents.append(resp.candidates[0].content)
        calls=resp.function_calls
        
        if not calls:  #calls contains the tool request made by gemini
            trace["answer"]=resp.text
            trace["status"]="success"
            print("FINAL ANSWER:", resp.text)
            return trace
        trace["tool_calls"]+=len(calls)

        parts = []
        for call in calls:
            args = dict(call.args)
            print("TOOL CALL  :", call.name, args)
            if call.name=="run_sql":
                query=args.get("query", "").lower()
                is_schema="sqlite_master" in query
                if not is_schema and (fail_always or (fail_first and not data_failed)):
                    data_failed=True
                    output = "ERROR: database is locked"
                else:
                    output = run_sql(**args, db=db)
            else:
                output = f"ERROR: unknown tool {call.name}"
            print("TOOL RESULT:", output[:300])
            
            if output.startswith("ERROR"):
                consecutive_errors += 1
            else:
                consecutive_errors = 0
                
            trace["log"].append({"query":args.get("query"),"result":output[:2000]})
            parts.append(types.Part.from_function_response(name=call.name, response={"result": output}))
        contents.append(types.Content(role="user", parts=parts))
        
        if consecutive_errors >= BREAKER_LIMIT:
            trace["errors"].append("circuit breaker tripped")
            print("CIRCUIT BREAKER -> one last call, tools disabled")
            
            contents[-1].parts.append(types.Part(text=
                "The database is unavailable. Do not call any tools. "
                "Tell the user I could not access the data, so I cannot give an answer."))
            try:
                final = client.models.generate_content(
                    model=MODEL,
                    contents=contents,
                    config=types.GenerateContentConfig(system_instruction=SYSTEM),  # no tools
                )
                u = final.usage_metadata
                trace["total_tokens"] += u.prompt_token_count + u.candidates_token_count
                trace["answer"] = final.text or "Stopped by circuit breaker."
            except Exception as e:
                trace["errors"].append(f"final call failed: {e}")
                trace["answer"] = "Stopped by circuit breaker."
            trace["status"] = "stopped"
            print("FINAL ANSWER:", trace["answer"])
            return trace
        time.sleep(SLEEP_BETWEEN_CALLS)
    trace["status"]="failed"
    trace["errors"].append("Maximum steps reached")
    print("HIT MAX_STEPS -> counts as a failure")
    return trace


if __name__ == "__main__":
    result=run_agent("Which month had the highest refund rate?")
    print("\n FINAL TRACE:")
    print(json.dumps(result,indent=4))