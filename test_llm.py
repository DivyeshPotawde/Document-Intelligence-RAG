
from app.llm import llm

try:
    response = llm.invoke("Say hello in one sentence.")
    print("Groq LLM connected successfully!")
    print("\nResponse:")
    print(response.content)

except Exception as e:
    print("LLM Error:", e)
