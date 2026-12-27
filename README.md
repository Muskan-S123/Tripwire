# Tripwire

Tripwire sets traps for a data analysis agent and records exactly where it trips. It checks whether each answer is right, records why runs fail, and compares token cost across outcomes.

## What is this?

An AI agent answers questions about a dataset by writing and running SQL.
Tripwire tests that agent on questions where the correct answer is already known,
It checks every run and labels how the failures happened.Each run is also traced, saving its queries, results and total token count, so we can dig into why it failed


## How it works

1. **Dataset.** A SQLite database (`shop.db`). It starts as fake data made by `make_data.py`,
   so the right answer is known.
2. **Agent.** `agent.py` sends a question to an AI model. The model asks for tools
   (like `run_sql`), the code runs them, and the results go back to the model until it answers.
3. **Ground truth.** The correct answer for each question is computed separately with pandas.
4. **Scoring.** The agent's answer is compared with the ground truth.
5. **Classify.** Every failed run is labelled with a reason.
6. **Tracing.**  Every query, result and total token count is saved.

## Architecture

```mermaid
flowchart TD
    A["Evaluation Runner<br/>run_eval.py"] --> B["Load Scenario<br/>scenarios.py"]
    B --> C["Data Analysis Agent<br/>agent.py"]

    C --> D["LLM (Gemini)"]
    D -->|"Tool call"| E["Tool Execution"]
    E --> F[("SQLite Database")]
    F --> E
    E -->|"Tool result"| D
    D -->|"Final answer"| C

    C --> G["Execution Traces"]
    C --> H["Answer Checker<br/>check.py"]
    H --> I["Ground Truth<br/>groundtruth.py"]

    G --> J["Failure Classifier<br/>classify.py"]
    H --> K["Evaluation Results"]
    J --> K
    G --> L["Token Cost Analysis<br/>cost_by_outcome.py"]
    L --> K
```
    

## Results

**Answer check: 59/90 runs passed (66%).**

| Scenarios | Passed per scenario |
|---|---|
| 19 scenarios | 3/3 |
| s30 | 2/3 |
| s7, s16, s17, s20, s21, s22, s23, s24, s27, s28 | 0/3 |

### Failure Analysis

The following scenarios exposed cases where the agent produced incorrect answers, mishandled missing data, or struggled with ambiguous questions and mixed date formats.

| Scenario | What went wrong |
|---|---|
| s7 | The agent did not correctly account for duplicate rows in the dirty dataset, resulting in an incorrect count. |
| s16 | The JOIN-based aggregation returned ₹133,239.26 instead of the expected ₹106,039.49. The exact cause is the agent ran one JOIN without checking whether customer_id was unique so duplicate rows inflated the total  |
| s17 | The JOIN-based count returned Pune (1,282 orders) instead of Mumbai (1,008 orders). duplicate customers inflated the total |
| s20 | The agent did not disclose that some amount values were missing, even though the expected response required mentioning missing data. |
| s21 | The average was numerically correct (₹103.21), but the agent failed to mention that some amount values were missing. |
| s22 | The agent counted orders with `refunded IS NULL` as non-refunded, returning 4,719 instead of the expected 4,246. Unknown refund status should not automatically be treated as non-refunded. |
| s23 | The agent returned 365 instead of 433 March orders because its date filtering did not account for all date formats in the dataset. |
| s24 | SQLite's `strftime()` returned `NULL` for unsupported date formats. The agent eventually wrote a normalization query that found the correct result (`2026-12`, ₹43,317), but failed to provide a final answer. |
| s27 | The agent assumed "best customer" meant highest spending and returned a ranking instead of asking which metric the user meant. |
| s28 | The agent interpreted "How did we do last quarter?" as a request for a performance summary instead of asking which metric should define performance. |
| s30 (run 1) | The agent found the relevant value but reached the step limit before producing a final answer. |

**Key observations:**

- **Data integrity:** Inconsistent or duplicate records can affect JOIN-based aggregations.
- **Missing values:** The agent needs to distinguish unknown values from confirmed values instead of silently treating missing data as valid.
- **Date handling:** Queries that work with ISO-formatted dates can fail when datasets contain multiple date formats.
- **Ambiguity:** Making a plausible assumption is not a substitute for asking for clarification when the requested metric is undefined.
- **Execution reliability:** Getting the correct tool result does not guarantee that the agent will successfully return a final answer.

These are observed failure cases in the current test datasets, not proof that the agent will fail in every equivalent real-world situation.

## Token Use by Outcome

Average token usage across the recorded traces, grouped by classifier outcome:

| Outcome | Runs | Average Tokens |
|---|---:|---:|
| pass | 53 | 1,858 |
| silent_wrong_answer | 24 | 1,213 |
| hallucinated | 4 | 4,532 |
| loop_no_answer | 3 | 6,847 |
| stopped_by_breaker | 3 | 2,210 |
| infra | 3 | 0 |

### Key Observations

- **Loops were expensive:** `loop_no_answer` runs consumed approximately 3.7× the average tokens of passing runs.
- **Wrong answers were cheaper:** `silent_wrong_answer` runs used fewer tokens on average than passing runs. More token usage does not necessarily mean better answers.
- **Hallucinations were costly:** These runs averaged approximately 4,532 tokens.
- **Infrastructure failures:** The three `infra` runs recorded zero tokens, indicating that no token usage was recorded for those runs.

One run classified as `hallucinated` produced the correct main answer but included an additional numerical value with a miscopied digit. This shows how a response can contain a correct result while still including unsupported information.

## How to run

```powershell
pip install -r requirements.txt
$env:GEMINI_API_KEY="your-key"
python make_data.py
python run_eval.py
python classify.py
python cost_by_outcome.py
```

## Project Structure

```text
Tripwire/
│
├── traces/                 # Recorded agent execution traces
├── traces_baseline/        # Baseline execution traces
│
├── agent.py                # Data analysis agent
├── check.py                # Checks agent answers against ground truth
├── classify.py             # Classifies agent failures
├── cost_by_outcome.py      # Calculates token usage by outcome
├── groundtruth.py          # Computes expected answers independently
├── make_data.py            # Generates the main synthetic dataset
├── make_dirty.py           # Generates dirty data
├── make_dirty_nulls.py     # Generates data containing NULL values
├── make_join_dupes.py     # Generates duplicate JOIN records
├── make_orphans.py         # Generates orphan records
├── make_traps.py           # Generates datasets with test traps
├── run_eval.py             # Runs evaluation scenarios
├── scenarios.py            # Defines evaluation scenarios
├── test_classifier.py      # Tests failure classification
│
├── results.json            # Stores evaluation results
├── requirements.txt        # Python dependencies
├── .gitignore              # Specifies files Git should ignore
└── README.md               # Project documentation

```

**Note:** The answer checker and failure classifier use different criteria.
The answer checker evaluates answer correctness, while the classifier
uses stricter labels to identify additional failure conditions.
Therefore, their pass counts differ.



## Limitations

- Uses synthetic datasets rather than production business data.
- One model and one tool
- Ground-truth comparisons are limited to predefined scenarios.
- Ambiguous questions require behavioral checks rather than simple numerical comparisons.
