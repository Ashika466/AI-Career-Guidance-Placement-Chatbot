
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: API key missing")
else:
    client = None
    try:
        print("Creating client...", flush=True)

        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=10000,
                retry_options=types.HttpRetryOptions(
                    attempts=1
                )
            )
        )

        print("Sending one request...", flush=True)

        result = client.interactions.create(
            model="gemini-3.8-flash",
            input="Reply with exactly: Placement chatbot test successful",
            timeout=10
        )

        print("SUCCESS:", result.output_text, flush=True)

    except Exception as error:
        print("ERROR TYPE:", type(error).__name__, flush=True)
        print("ERROR DETAILS:", str(error)[:1000], flush=True)

    finally:
        if client:
            client.close()
