import os
from dotenv import load_dotenv
from google import genai
import json
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI API key not found in .env file")
client = genai.Client(api_key=api_key)
def ask_gemini(prompt):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents = prompt
    )
    return response.text

def generate_commentary(outcome, runs, wicket, score):
    prompt = f"""
    You are an energetic professional cricket commentator.

    Current match:
    Team: {score['team']}
    Score: {score['runs']}/{score['wickets']}
    Overs: {score['overs']}.{score['balls']}

    Latest ball:
    Outcome: {outcome}
    Runs scored: {runs}
    Wicket: {wicket}

    Generate one exciting cricket commentary sentence.
    Keep it natural, accurate and under 30 words.
    Do not invent player names.
    """

    try:
        return ask_gemini(prompt)
    except Exception as error:
        print("Commentary AI Error:", error)
        return f"{outcome}! {runs} runs scored."

def ask_match_question(question, score):
    match_data = {
        "team": score.get("team"),
        "runs": score.get("runs"),
        "wickets": score.get("wickets"),
        "overs": f"{score.get('overs')}.{score.get('balls')}",
        "run_rate": score.get("run_rate"),
        "status": score.get("status"),
        "last_ball": score.get("last_ball"),
        "opponent": score.get("opponent", {}),
        "batting": score.get("batting", []),
        "bowling": score.get("bowling", []),
        "next_batsmen": score.get("next_batsmen", []),
        "history": score.get("history", [])
    }

    prompt = f"""
You are Krikbuzz Live's expert cricket match analyst.

Use the following match data to answer the user's question.

MATCH DATA:
{json.dumps(match_data, indent=2)}

RULES:
1. Answer questions about every available batsman and bowler.
2. Explain runs, balls, fours, sixes and strike rates.
3. Explain bowling overs, runs conceded, wickets and economy.
4. Explain the current score, wickets, overs and run rate.
5. Explain previous overs and ball-by-ball commentary.
6. Discuss partnerships, boundaries and wickets only when supported by data.
7. Give a complete match summary when requested.
8. Never invent missing player statistics.
9. If information is unavailable, clearly say so.
10. Use simple English and clear headings.

USER QUESTION:
{question}
"""

    try:
        return ask_gemini(prompt)
    except Exception as error:
        print("Ask Match AI Error:", error)
        return "Sorry, the Match AI is temporarily unavailable. Please try again."