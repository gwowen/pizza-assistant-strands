import os

from dotenv import load_dotenv
from strands import Agent, tool
from strands.models.ollama import OllamaModel

load_dotenv()


@tool
def calculate_dough(
    balls: int,
    weight: float,
    hydration: float,
    salt: float,
) -> dict:
    """Calculate pizza dough ingredients in grams.
    Hydration and salt are percentages of flour weight.

    Args:
        balls: Number of dough balls to make.
        weight: Target weight of a single dough ball, in grams.
        hydration: Water as a percentage of flour weight (e.g. 65 for 65%).
        salt: Salt as a percentage of flour weight (e.g. 2.5 for 2.5%).
    """
    total = balls * weight
    flour = total / (1 + hydration / 100 + salt / 100)

    return {
        "flour": round(flour, 2),
        "water": round(flour * hydration / 100, 2),
        "salt": round(flour * salt / 100, 2),
    }


def build_agent() -> Agent:
    model = OllamaModel(
        host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
        model_id=os.getenv("OLLAMA_MODEL", "lfm3:latest"),
    )

    return Agent(
        model=model,
        tools=[calculate_dough],
        system_prompt="You are a pizza making assistant.",
    )


def main() -> None:
    agent = build_agent()

    try:
        while True:
            try:
                prompt = input("\nYou: ").strip()
            except EOFError:
                break

            if not prompt:
                continue
            if prompt.lower() in {"exit", "quit"}:
                break

            agent(prompt)
    except KeyboardInterrupt:
        pass

    print("\nGoodbye!")
