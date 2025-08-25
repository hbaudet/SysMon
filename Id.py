#!/usr/bin/env python3
import random
import platform
import os

EXCLUDE = []

ADJECTIVES = [
    "brave", "silent", "noisy", "ancient", "swift", "lazy", "clever",
    "mighty", "tiny", "sneaky", "furious", "calm", "electric", "cosmic",
    "rusty", "shiny", "broken", "wild", "gentle", "chaotic", "grim",
    "sacred", "hollow", "arcane", "burning", "frozen", "toxic", "dusty",
    "darky",
]

NOUNS = [
    "falcon", "serpent", "dragon", "tiger", "wolf", "lion", "bear",
    "viper", "phantom", "reaper", "knight", "wizard", "oracle", "druid",
    "warrior", "hunter", "thief", "nomad", "sphinx", "golem", "shade",
    "storm", "ember", "void", "raven", "giant", "wyrm", "mcduster", "gerard",
    "mcduckface", "cat"
]

PREFIXES = [
    "neo", "dark", "ultra", "proto", "meta", "hyper", "nano", "cyber",
    "astro", "chrono", "quantum", "gamma", "omega", "beta", "prime", "the"
]

SUFFIXES = [
    "lord", "spawn", "king", "queen", "child", "beast", "master",
    "rider", "seeker", "walker", "bringer", "keeper", "singer", "blade",
    "first_of_their_name"
]

def generate_name():
    """Generate a random name with high combinatorial variety."""
    pattern = random.choice([
        "{adj}_{noun}",
        "{adj}_{noun}_{suffix}",
        "{prefix}_{noun}",
        "{noun}_{suffix}",
        "{adj}_{prefix}_{noun}",
    ])

    ret = None
    while not ret or ret in EXCLUDE:
        ret = pattern.format(
            adj=random.choice(ADJECTIVES),
            noun=random.choice(NOUNS),
            prefix=random.choice(PREFIXES),
            suffix=random.choice(SUFFIXES),
        )
    EXCLUDE.append(ret)
    return ret, EXCLUDE.index(ret)


def uname():
    uname = platform.uname()

    info = {
        "os": uname.system,
        "name": uname.node,
        "processor": uname.processor,
    }
    return info

