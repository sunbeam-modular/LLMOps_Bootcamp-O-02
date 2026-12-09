"""Day 29 (optional): the same PII idea using the Guardrails AI library instead of our rule-based checks.

    pip install guardrails-ai
    guardrails hub install hub://guardrails/detect_pii
    python security/guardrails_ai_example.py

NOT TESTED in this repo's CI: it needs the Guardrails hub download and a model, and the hub API
changes between releases. Treat it as a starting point and check the Guardrails AI docs.
Our own app/guardrails.py is what the tests and the running app use.
"""

from guardrails import Guard
from guardrails.hub import DetectPII

guard = Guard().use(DetectPII, pii_entities=["EMAIL_ADDRESS", "PHONE_NUMBER"], on_fail="fix")

if __name__ == "__main__":
    result = guard.validate("Contact me at jane.doe@example.com or +1 202 555 0100.")
    print("validated:", result.validated_output)
