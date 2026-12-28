"""INTENTIONALLY UNSAFE legacy helper for Bandit + YARA DevSecOps comparison.

Not exposed to HTTP requests; exists solely so static analysis (Bandit B307 and
the YARA Python_Dynamic_Base64_Execution rule) flags insecure dynamic evaluation
in the vulnerable baseline, contrasting with the clean secured mini bank scan.
"""
import base64


def legacy_fee_formula() -> int:
    encoded = b"MTAw"  # base64("100")
    expression = base64.b64decode(encoded).decode("ascii")
    # INTENTIONALLY VULNERABLE pattern for SAST/YARA demo: dynamic eval()
    return int(eval(expression))
