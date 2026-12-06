def fmt(seconds: int) -> str:
    return f"{seconds // 3600:02}:{seconds % 3600 // 60:02}:{seconds % 60:02}"


def fmt_minutes(m: int) -> str:
    h, mm = divmod(m, 60)
    return f"{h}h {mm:02}m"