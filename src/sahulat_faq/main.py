#!/usr/bin/env python
import sys
import warnings

from sahulat_faq.crew import SahulatFaq

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def ask(user_message: str) -> str:
    """Ek customer message crew ko do, aur final jawab wapas lo (Streamlit isi ko call karega)."""
    result = SahulatFaq().crew().kickoff(inputs={"user_message": user_message})
    return result.raw


def run():
    """Terminal se chalane ke liye: crewai run"""
    message = input("Customer message: ").strip()
    if not message:
        raise Exception("Please type a message.")
    print("\n=== Final reply ===")
    print(ask(message))


def train():
    try:
        SahulatFaq().crew().train(
            n_iterations=int(sys.argv[1]), filename=sys.argv[2],
            inputs={"user_message": "refund policy kya hai?"})
    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")


def replay():
    try:
        SahulatFaq().crew().replay(task_id=sys.argv[1])
    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")


def test():
    try:
        SahulatFaq().crew().test(
            n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2],
            inputs={"user_message": "refund policy kya hai?"})
    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")