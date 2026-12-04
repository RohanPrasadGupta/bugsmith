def parse(value):
    try:
        return int(value)
    except ValueError:
        raise RuntimeError("could not parse config value")


parse("abc")
