from fastapi import HTTPException


def interval_spec(reso: str) -> tuple[str, int]:
    if reso == "D":
        return ("DAY", 1)
    if reso.endswith("s"):
        n = int(reso[:-1])
        if n <= 0:
            raise HTTPException(
                status_code=400, detail="resolution seconds must be > 0"
            )
        return ("SECOND", n)
    n = int(reso)
    if n <= 0:
        raise HTTPException(status_code=400, detail="resolution minutes must be > 0")
    return ("MINUTE", n)
