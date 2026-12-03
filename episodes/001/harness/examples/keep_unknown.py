"""Preserve uncertainty when the response is missing."""


def call(submit):
    try:
        submit()
    except TimeoutError:
        return "unknown"
    return "succeeded"
