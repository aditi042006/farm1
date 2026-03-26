def translate(user):
    hindi = {
        "नमस्ते": "hello",
        "खाना": "feed",
        "टीका": "vaccine"
    }

    marathi = {
        "नमस्कार": "hello",
        "खाद्य": "feed",
        "लस": "vaccine"
    }

    if user in hindi:
        return hindi[user]
    if user in marathi:
        return marathi[user]

    return user