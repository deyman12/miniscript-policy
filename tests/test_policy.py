import sys
sys.path.insert(0, "src")
from miniscript_policy.cli import parse
from miniscript_policy.miniscript import (
    compile_policy, satisfaction_paths)


def test_vault_policy():
    policy = parse("or(pk(hot),and(older(12960),pk(cold)))")
    paths = sorted(sorted(p)
                   for p in satisfaction_paths(policy))
    assert paths == [["age>=12960", "sig(cold)"],
                     ["sig(hot)"]]
    assert "OP_CHECKSIG" in compile_policy(policy)


def test_thresh_paths():
    policy = parse("thresh(2,pk(A),pk(B),pk(C))")
    assert len(satisfaction_paths(policy)) == 3


def test_parse_errors():
    for bad in ("pk(", "foo(A)", "thresh(5,pk(A))"):
        try:
            parse(bad)
            assert False, bad
        except (ValueError, IndexError):
            pass


if __name__ == "__main__":
    import traceback
    failed = 0
    for _name, _fn in sorted(globals().items()):
        if _name.startswith("test_") and callable(_fn):
            try:
                _fn()
                print(f"PASS {_name}")
            except Exception:
                failed += 1
                traceback.print_exc()
    raise SystemExit(1 if failed else 0)
