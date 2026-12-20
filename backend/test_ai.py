from ai_utils import calculate_match_score
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
load_dotenv(Path(__file__).parent / ".env")

key = os.getenv('GEMINI_API_KEY')
print(f"API Key: {key[:10] + '...' if key else 'NOT SET (will use local cosine fallback)'}")

resume = "I am a software engineer with experience in React and Node.js. I have a B.Tech in Computer Science."
job = "We are looking for a Senior Frontend Engineer proficient in React and TypeScript."

score = calculate_match_score(resume, job)
print(f"Match Score: {score}")

if score == 0:
    print("FAILED: Score is 0")
else:
    print("SUCCESS: Score is non-zero")
