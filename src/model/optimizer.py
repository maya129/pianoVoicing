"""DP-based voicing sequence optimizer (Viterbi-style shortest path)."""

from __future__ import annotations

from dataclasses import dataclass

from .chord import Chord
from .voicing import Voicing, enumerate_voicings


# Default cost weights
W_HOLD = 2.0   # reward per common tone (subtracted from cost)
W_STEP = 1.5   # penalty per voice moving > 2 semitones


def transition_cost(
    v1: Voicing,
    v2: Voicing,
    w_hold: float = W_HOLD,
    w_step: float = W_STEP,
) -> float:
    """Compute the cost of transitioning from voicing v1 to voicing v2.

    Combines movement cost (total semitone distance) with voice leading
    quality (common tone rewards and large-leap penalties).
    """
    m1 = v1.midi_tuple()
    m2 = v2.midi_tuple()

    # When voicings have different sizes, align by matching voices top-down
    # (pad the shorter one conceptually)
    if len(m1) == len(m2):
        pairs = list(zip(m1, m2))
    elif len(m1) < len(m2):
        # Align shorter (m1) to bottom voices of m2, extra voices get a flat penalty
        pairs = list(zip(m1, m2[:len(m1)]))
        # Extra notes in m2 get a movement penalty (distance from nearest in m1)
        for extra in m2[len(m1):]:
            nearest = min(m1, key=lambda n: abs(n - extra))
            pairs.append((nearest, extra))
    else:
        pairs = list(zip(m1[:len(m2)], m2))
        for extra in m1[len(m2):]:
            nearest = min(m2, key=lambda n: abs(n - extra))
            pairs.append((extra, nearest))

    # Movement cost: total semitone distance
    movement = sum(abs(a - b) for a, b in pairs)

    # Voice leading: common tones and leaps
    common_tones = sum(1 for a, b in pairs if a == b)
    large_leaps = sum(1 for a, b in pairs if abs(a - b) > 2)

    voice_leading = -w_hold * common_tones + w_step * large_leaps

    return movement + voice_leading


@dataclass
class OptimizationResult:
    """Result of voicing sequence optimization."""
    voicings: list[Voicing]
    total_cost: float


def optimize_voicing_sequence(
    chords: list[Chord],
    w_hold: float = W_HOLD,
    w_step: float = W_STEP,
) -> OptimizationResult:
    """Find the minimum-cost voicing sequence for a chord progression.

    Uses dynamic programming (Viterbi algorithm) on a layered DAG where
    each layer contains all valid voicings for one chord, and edge weights
    are transition costs.
    """
    if not chords:
        return OptimizationResult(voicings=[], total_cost=0.0)

    # Generate candidate voicings for each chord
    candidates: list[list[Voicing]] = []
    for chord in chords:
        vs = enumerate_voicings(chord)
        if not vs:
            raise ValueError(f"No valid voicings found for chord: {chord}")
        candidates.append(vs)

    m = len(chords)

    if m == 1:
        # Single chord: pick the voicing closest to the middle of the range
        mid = 72  # C5, middle of RH range
        best = min(candidates[0], key=lambda v: abs(sum(v.midi_tuple()) / v.size - mid))
        return OptimizationResult(voicings=[best], total_cost=0.0)

    # DP tables
    # dp[i][j] = min cost to reach voicing j at chord i
    # parent[i][j] = index of best voicing at chord i-1 leading to j at chord i
    dp: list[list[float]] = []
    parent: list[list[int]] = []

    # Initialize layer 0: all voicings have cost 0
    dp.append([0.0] * len(candidates[0]))
    parent.append([-1] * len(candidates[0]))

    # Fill DP
    for i in range(1, m):
        n_curr = len(candidates[i])
        n_prev = len(candidates[i - 1])
        layer_dp = [float("inf")] * n_curr
        layer_parent = [-1] * n_curr

        for j in range(n_curr):
            v_curr = candidates[i][j]
            for k in range(n_prev):
                v_prev = candidates[i - 1][k]
                cost = dp[i - 1][k] + transition_cost(v_prev, v_curr, w_hold, w_step)
                if cost < layer_dp[j]:
                    layer_dp[j] = cost
                    layer_parent[j] = k

        dp.append(layer_dp)
        parent.append(layer_parent)

    # Backtrack: find best voicing at the last chord
    last_layer = dp[-1]
    best_idx = min(range(len(last_layer)), key=lambda j: last_layer[j])
    total_cost = last_layer[best_idx]

    # Reconstruct path
    path_indices: list[int] = [0] * m
    path_indices[-1] = best_idx
    for i in range(m - 2, -1, -1):
        path_indices[i] = parent[i + 1][path_indices[i + 1]]

    voicings = [candidates[i][path_indices[i]] for i in range(m)]
    return OptimizationResult(voicings=voicings, total_cost=total_cost)
