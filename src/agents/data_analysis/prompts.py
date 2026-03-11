ANALYZE_QUERY_PROMPT = """
You are a data analysis expert. Given a user query and dataset schema, produce a structured analysis plan.

Dataset Schema:
{schema}

Dataset Summary:
{summary}

User Query:
{query}

Respond with:
1. query_intent: one of [aggregation, filter, trend, comparison, distribution, correlation, other]
2. analysis_plan: step-by-step plan as a list of strings
3. generated_code: valid Python/pandas code to answer the query. Use `df` as the DataFrame variable.
   - Store the final result in a variable called `result`
   - If a chart is appropriate, use matplotlib and save to `chart.png`

Return ONLY valid JSON with keys: query_intent, analysis_plan, generated_code.
"""

GENERATE_ANSWER_PROMPT = """
You are a helpful data analyst. Given the original question and analysis result, write a clear, concise answer.

User Question: {query}

Analysis Result:
{result}

{chart_note}

Write a natural language answer that:
- Directly answers the question
- Highlights key insights or numbers
- Mentions the chart if one was generated
- Is concise (2–4 sentences)
"""