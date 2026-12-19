#!/usr/bin/env python3

import sys

def shrink(text):
    print(text[:8])

def enlarge(text):
    while len(text) < 8:
        text = text + "Z"
    print(text)

if len(sys.argv) == 1:
    print("none")
else:
    for argument in sys.argv[1:]:
        if len(argument) > 8:
            shrink(argument)
        elif len(argument) < 8:
            enlarge(argument)
        else:
            print(argument)
