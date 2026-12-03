"""Intentionally unsafe after an ambiguous timeout."""


def call(submit):
    try:
        submit()
    except TimeoutError:
        submit()
    return "succeeded"
