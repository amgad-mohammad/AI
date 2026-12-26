import json

from rules_assistant.config import ROOT, get_settings
from rules_assistant.rag import RulesAssistant


def check_case(result: dict, case: dict) -> list[str]:
    """Return the list of problems. Empty list = the case passed."""
    problems = []
    if case["section"] and case["section"] not in result["sources"]:
        problems.append(f"SEARCH: section '{case['section']}' was not retrieved")
    answer = result["answer"].lower()
    for word in case["must_contain"]:
        if word.lower() not in answer:
            problems.append(f"ANSWER: missing '{word}'")
    return problems


def main() -> None:
    lines = (ROOT / "eval" / "cases.jsonl").read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines if line.strip()]
    assistant = RulesAssistant(get_settings())

    passed = 0
    for case in cases:
        answer = assistant.ask(case["question"])
        issues = check_case(answer, case)
        passed += not issues
        print(f"{'PASS' if not issues else 'FAIL'}  {case['question']}")
        for issue in issues:
            print(f"        {issue}")
        if issues:
            print(f"        answer: {answer['answer']}")
    print(f"\nResult: {passed}/{len(cases)} passed")


if __name__ == "__main__":
    main()