"""Miniscript Policy CLI.

Policy grammar:
  pk(NAME)            signature by NAME
  older(BLOCKS)       relative timelock
  after(HEIGHT)       absolute timelock
  and(A,B)  or(A,B)   combinators
  thresh(K,A,B,...)   K of the sub-policies

Example (vault): or(pk(hot),and(older(12960),pk(cold)))
"""
import argparse
import re
import sys

from miniscript_policy.miniscript import (
    After, And, Older, Or, Pk, Thresh, compile_policy,
    satisfaction_paths)

TOKEN = re.compile(r"\s*([A-Za-z][A-Za-z0-9_]*|\d+|[(),])")


class Parser:
    def __init__(self, text):
        self.tokens = TOKEN.findall(text)
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] \
            if self.pos < len(self.tokens) else None

    def take(self, expected=None):
        token = self.peek()
        if expected and token != expected:
            raise ValueError(f"expected {expected!r}, "
                             f"got {token!r}")
        self.pos += 1
        return token

    def policy(self):
        name = self.take()
        if name == "pk":
            self.take("(")
            key = self.take()
            self.take(")")
            return Pk(key)
        if name in ("older", "after"):
            self.take("(")
            value = int(self.take())
            self.take(")")
            return Older(value) if name == "older" \
                else After(value)
        if name in ("and", "or"):
            self.take("(")
            left = self.policy()
            self.take(",")
            right = self.policy()
            self.take(")")
            return And(left, right) if name == "and" \
                else Or(left, right)
        if name == "thresh":
            self.take("(")
            k = int(self.take())
            subs = []
            while self.peek() == ",":
                self.take(",")
                subs.append(self.policy())
            self.take(")")
            if not 1 <= k <= len(subs):
                raise ValueError("thresh k out of range")
            return Thresh(k, subs)
        raise ValueError(f"unknown policy fragment {name!r}")


def parse(text: str):
    parser = Parser(text)
    policy = parser.policy()
    if parser.pos != len(parser.tokens):
        raise ValueError("trailing tokens in policy")
    return policy


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="miniscript-policy")
    parser.add_argument("policy")
    args = parser.parse_args(argv)
    try:
        policy = parse(args.policy)
    except (ValueError, IndexError) as exc:
        print(f"parse error: {exc}", file=sys.stderr)
        return 1
    print("script fragment:")
    print(" ", compile_policy(policy))
    paths = satisfaction_paths(policy)
    print(f"satisfaction paths: {len(paths)}")
    for path in sorted(sorted(p) for p in paths):
        print("  -", " + ".join(path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
