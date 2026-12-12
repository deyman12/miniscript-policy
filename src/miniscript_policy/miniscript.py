"""Miniscript: policies that compile to analyzable script.

Raw Bitcoin script is hard to reason about - correctness,
cost, and malleability all hide in opcode soup.
Miniscript restricts script to composable fragments
with known properties, so a policy like
  or(pk(A), and(older(12960), pk(B)))
- spend now with A, or after 90 days with B - compiles
mechanically, and tools can enumerate every satisfying
path with its cost before funds move. This module
compiles a policy subset (pk, and, or, thresh, older,
after) to script fragments and enumerates satisfaction
requirements; the fragment wrappers of full Miniscript
are simplified, the policy semantics are the real ones.
"""


class Policy:
    pass


class Pk(Policy):
    def __init__(self, name):
        self.name = name


class And(Policy):
    def __init__(self, left, right):
        self.left, self.right = left, right


class Or(Policy):
    def __init__(self, left, right):
        self.left, self.right = left, right


class Thresh(Policy):
    def __init__(self, k, subs):
        self.k, self.subs = k, subs


class Older(Policy):
    def __init__(self, blocks):
        self.blocks = blocks


class After(Policy):
    def __init__(self, height):
        self.height = height


def compile_policy(policy) -> str:
    """Fragment-level script rendering."""
    if isinstance(policy, Pk):
        return f"<{policy.name}> OP_CHECKSIG"
    if isinstance(policy, Older):
        return f"<{policy.blocks}> OP_CHECKSEQUENCEVERIFY"
    if isinstance(policy, After):
        return f"<{policy.height}> OP_CHECKLOCKTIMEVERIFY"
    if isinstance(policy, And):
        return (f"{compile_policy(policy.left)} "
                f"{compile_policy(policy.right)} OP_BOOLAND")
    if isinstance(policy, Or):
        return (f"OP_IF {compile_policy(policy.left)} "
                f"OP_ELSE {compile_policy(policy.right)} "
                f"OP_ENDIF")
    if isinstance(policy, Thresh):
        parts = " ".join(compile_policy(s)
                         for s in policy.subs)
        return f"{parts} <{policy.k}> OP_GREATERTHANOREQUAL"
    raise TypeError(type(policy))


def satisfaction_paths(policy) -> list:
    """Each path: set of requirements that must hold."""
    if isinstance(policy, Pk):
        return [{f"sig({policy.name})"}]
    if isinstance(policy, Older):
        return [{f"age>={policy.blocks}"}]
    if isinstance(policy, After):
        return [{f"height>={policy.height}"}]
    if isinstance(policy, And):
        return [a | b
                for a in satisfaction_paths(policy.left)
                for b in satisfaction_paths(policy.right)]
    if isinstance(policy, Or):
        return (satisfaction_paths(policy.left)
                + satisfaction_paths(policy.right))
    if isinstance(policy, Thresh):
        from itertools import combinations
        paths = []
        for combo in combinations(policy.subs, policy.k):
            merged = [set()]
            for sub in combo:
                merged = [m | p for m in merged
                          for p in satisfaction_paths(sub)]
            paths.extend(merged)
        return paths
    raise TypeError(type(policy))


def miniscript_demo() -> dict:
    # hot key now, cold key after 90 days (12960 blocks)
    vault = Or(Pk("hot"), And(Older(12960), Pk("cold")))
    paths = satisfaction_paths(vault)
    multisig = Thresh(2, [Pk("A"), Pk("B"), Pk("C")])
    ms_paths = satisfaction_paths(multisig)
    return {
        "vault_script": compile_policy(vault),
        "vault_paths": sorted(sorted(p) for p in paths),
        "vault_path_count": len(paths),
        "multisig_path_count": len(ms_paths),
        "multisig_paths": sorted(sorted(p)
                                 for p in ms_paths),
    }
