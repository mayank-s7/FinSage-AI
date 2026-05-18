def mask_bank_account(value: str | None) -> str | None:
    if not value or not str(value).strip():
        return None
    s = str(value).strip()
    if len(s) <= 4:
        return "****"
    return f"{'*' * (len(s) - 4)}{s[-4:]}"
