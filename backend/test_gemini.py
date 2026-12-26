from backend.ai_features import ask_gemini
response = ask_gemini(
    "introduce yourself as the AI assistant of Krikbuzz Live in one sentence."
)
print("Gemini API Response")
print(response)