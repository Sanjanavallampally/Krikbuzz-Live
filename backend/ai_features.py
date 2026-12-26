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
You are Krikbuzz Live's professional cricket analyst.

LIVE MATCH DATA:
{json.dumps(match_data, indent=2)}

USER QUESTION:
{question}

IMPORTANT RESPONSE FORMATTING RULES:

1. Use simple English. Make every answer easy to read.
2. Use clear headings with relevant cricket emojis.
3. Keep paragraphs short.
4. Use bullet points for player statistics.
5. Highlight important numbers.
6. Never invent player names or statistics.
7. Use only the supplied match data.
8. If information is missing, clearly mention it.
9. Calculate strike rate and economy only when the required
   statistics are available.
10. Answer the actual question directly.

WHEN ASKED ABOUT BATSMEN:

🇮🇳 INDIA - BATTING SUMMARY

1. Player Name - Runs (Balls)
   • Fours:
   • Sixes:
   • Strike Rate:
   • Status:
   • Performance: Short, simple analysis.

Show all available batters.

WHEN ASKED ABOUT BOWLERS:

🎯 BOWLING SUMMARY

1. Player Name
   • Overs:
   • Runs:
   • Wickets:
   • Economy:
   • Performance: Short analysis.

WHEN ASKED FOR PLAYERS YET TO BAT:

🏏 NEXT BATTERS
List the available players in order.

WHEN ASKED FOR MATCH SUMMARY:

🏆 MATCH SUMMARY
• Current Score:
• Overs:
• Wickets:
• Run Rate:
• Recent Performance:
• Match Situation:

Avoid unnecessary long introductions.
Do not repeat the same information.
Do not output raw JSON.
Use clean, readable plain text formatting.

Now answer the user's question.
"""

    try:
        return ask_gemini(prompt)
    except Exception as error:
        import traceback
        print("Ask Match AI Error:",repr(error))
        traceback.print_exc()
        return "Sorry, the Match AI is temporarily unavailable. Please try again."