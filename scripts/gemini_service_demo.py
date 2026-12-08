
from app.services.gemini_service import GeminiService


def main():

    service = GeminiService()

    prompt = """
You are a creative narrative assistant for AuthorLoop.

Story: The Hidden Letter
Genre: Mystery
Setting: Victorian London

Characters:

Alex Morgan:
An observant, analytical private investigator.

Sarah Collins:
A curious and determined investigative journalist.

Write a short suspenseful scene in which Alex and
Sarah discover a mysterious sealed envelope outside
an abandoned bookshop.

Requirements:
- Include dialogue between both characters.
- Maintain their established personalities.
- Do not reveal their hidden secrets.
- Keep the mystery unresolved.
- Write approximately 150 words.
- Include a scene title.
"""

    print("\n" + "=" * 60)
    print("AUTHORLOOP - GEMINI SERVICE DEMO")
    print("=" * 60)

    print("\nGenerating narrative...\n", flush=True)

    result = service.generate(prompt)

    print(result.content)

    print("\n" + "=" * 60)
    print("GENERATION METRICS")
    print("=" * 60)

    print(f"Provider: {result.provider}")
    print(f"Model: {result.model}")
    print(f"Input tokens: {result.input_tokens}")
    print(f"Output tokens: {result.output_tokens}")
    print(f"Reasoning tokens: {result.reasoning_tokens}")
    print(f"Total tokens: {result.total_tokens}")
    print(f"Duration: {result.duration_seconds} seconds")
    print(f"Fallback used: {result.fallback_used}")

    print("\nGeneration completed successfully.")


if __name__ == "__main__":
    main()
