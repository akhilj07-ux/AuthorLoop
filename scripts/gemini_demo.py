
import os

from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Locate the project root
BASE_DIR = Path(__file__).resolve().parents[1]

# Load environment variables
load_dotenv(BASE_DIR / ".env")


def main():

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("LLM_MODEL")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing from the .env file."
        )

    if not model:
        raise RuntimeError(
            "LLM_MODEL is missing from the .env file."
        )

    prompt = """
You are a narrative writing assistant for AuthorLoop.

STORY CONTEXT

Title: The Hidden Letter
Genre: Mystery
Setting: Victorian London

CHARACTERS

Alex Morgan:
- Occupation: Private Investigator
- Personality: Observant, analytical and reserved
- Motivation: Uncover the truth behind a disappearance

Sarah Collins:
- Occupation: Investigative Journalist
- Personality: Curious, determined and resourceful
- Motivation: Expose the truth behind the disappearance

AUTHOR INSTRUCTIONS

Write a suspenseful encounter between Alex and Sarah
inside a Victorian London coffee house.

Requirements:
- Stay consistent with their personalities.
- Include natural dialogue between both characters.
- Do not resolve the mystery.
- Do not invent or disclose their hidden secrets.
- End with an intriguing unanswered question.
- Keep the scene between 150 and 250 words.

Return a scene title followed by the narrative.
"""

    print("\n" + "=" * 60)
    print("AUTHORLOOP - GEMINI AI DEMO")
    print("=" * 60)

    print(f"\nModel: {model}")
    print("\nGenerating narrative scene...\n")

    with genai.Client(api_key=api_key) as client:

        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=2048,
            ),
        )

        if not response.text:
            raise RuntimeError(
                "Gemini did not return any narrative text."
            )

        print("=" * 60)
        print("AI-GENERATED NARRATIVE")
        print("=" * 60)

        print(response.text)

        print("\n" + "=" * 60)
        print("Generation completed successfully")
        print("=" * 60)

        if response.usage_metadata:
            usage = response.usage_metadata

            print("\nTOKEN USAGE")
            print(
                f"Input tokens: "
                f"{usage.prompt_token_count}"
            )
            print(
                f"Output tokens: "
                f"{usage.candidates_token_count}"
            )
            print(
                f"Total tokens: "
                f"{usage.total_token_count}"
            )


if __name__ == "__main__":
    main()
