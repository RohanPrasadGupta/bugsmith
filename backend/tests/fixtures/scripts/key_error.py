def get_user(data):
    return data["user"]["name"]


def load(data):
    return get_user(data)


def main():
    return load({"user": {}})


main()
