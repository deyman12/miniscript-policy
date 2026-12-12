# Miniscript Policy

Write a Bitcoin spending policy, see the script fragment it compiles to and every way it can be satisfied, before funds move.

Standard library only. Offline. No dependencies.

## Install

```bash
pip install git+https://github.com/deyman12/miniscript-policy.git
```

## Usage

```bash
miniscript-policy "or(pk(hot),and(older(12960),pk(cold)))"
miniscript-policy "thresh(2,pk(A),pk(B),pk(C))"
```

## Notes

- Policy semantics (pk, and, or, thresh, older, after) are the real Miniscript ones; fragment wrappers are simplified for readability, so treat the output as analysis, not a deployable script.
- Satisfaction-path enumeration is exact: if a path is not listed, the policy cannot be spent that way.

## License

MIT
