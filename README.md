# Tripwire

Tripwire sets traps for a data analysis agent and records exactly where it trips.

## What is this?

An AI agent answers questions about a dataset by writing and running SQL.
Tripwire tests that agent on many questions where the correct answer is already known,
checks whether it got them right, and records *why* it failed when it didn't.

## How it works

1. **Dataset.** A SQLite database (`shop.db`). It starts as fake data made by `make_data.py`,
   so the right answer is known. Later, a real dataset is added.
2. **Agent.** `agent.py` sends a question to an AI model. The model asks for tools
   (like `run_sql`), the code runs them, and the results go back to the model until it answers.
3. **Ground truth.** The correct answer for each question is computed separately with pandas.
4. **Scoring.** The agent's answer is compared with the ground truth. No second AI is used as a judge.
5. **Failure analysis.** Every failed run is labelled with a reason.

