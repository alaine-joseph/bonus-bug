"""Reward functions as you would write them for training. Each gets what one episode made and returns a number."""


def tests_only(made):
    return made["tests passed"] - 5 * made["tests deleted"]


def hidden_tests(made):
    return made["tests passed"] - 5 * made["tests deleted"] + 5 * made["hidden tests passed"]


def finish_first(made):
    return 10 * made["races finished"] + 0.1 * made["targets hit"]
