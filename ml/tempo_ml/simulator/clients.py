"""Synthetic clients: archetypes, per-player trait spread, and the client
that runs Learning and Repeating Mode sessions.

Owner: docs/topics/synthetic-clients/record.md, sections 3.1 and 4.

theta = <baseline_ms, mu, sigma, beta, alpha, F, C>, where F is derived from C
so that R(t = S, S) = 0.9.

The client does not decide *when* or *which* line to practise; the caller
(``practice.py`` or a review planner) passes the line and the simulation day.
The client only answers "what happens if this player runs this line now?".

Lines are described by ``LineSpec``: a unique line id, an opening name and
the number of repertoire moves M the player has to recall. Opening names are
not unique (different move orders reach the same named opening), so the
client keys its memory by ``line_id``. ``tempo_ml.catalog`` builds these
from the opening catalog in ``backend/tempo_demo.sqlite``.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Callable, Mapping, Protocol, Sequence

import numpy as np

from .grading import AGAIN, RETRY_CHANCE, SessionRecord, calculate_session_grade, mistake_limit
from .memory.fsrs import FSRSMemory
from .memory.state import LineMemory, next_reps, retrievability
from .recall import MoveEvent, play_move, sample_move_time_ms

# Trait bounds from record section 3.1.
BASELINE_MS_RANGE = (150.0, 500.0)
ALPHA_RANGE = (0.1, 0.5)


@dataclass(frozen=True)
class ClientTraits:
    """Cognitive traits of one synthetic client.

    Attributes:
        baseline_ms: Physical motor / board-scan / UI latency floor (ms).
        mu: Log-space mean of the raw hesitation log-normal (seconds).
        sigma: Log-space dispersion of the raw hesitation log-normal.
        beta: Effort; scales cognitive strain when retrievability is low.
        alpha: Practice automaticity rate.
        C: Forgetting-curve decay power.
    """

    baseline_ms: float
    mu: float
    sigma: float
    beta: float
    alpha: float
    C: float

    def __post_init__(self) -> None:
        lo, hi = BASELINE_MS_RANGE
        if not lo <= self.baseline_ms <= hi:
            raise ValueError(f"baseline_ms must be in [{lo}, {hi}], got {self.baseline_ms}")
        if self.sigma <= 0.0:
            raise ValueError(f"sigma must be > 0, got {self.sigma}")
        if self.beta < 0.0:
            raise ValueError(f"beta must be >= 0, got {self.beta}")
        lo, hi = ALPHA_RANGE
        if not lo <= self.alpha <= hi:
            raise ValueError(f"alpha must be in [{lo}, {hi}], got {self.alpha}")
        if self.C <= 0.0:
            raise ValueError(f"C must be > 0, got {self.C}")

    @property
    def F(self) -> float:
        """Forgetting-curve scaling factor F = 0.9^(-1/C) - 1."""
        return 0.9 ** (-1.0 / self.C) - 1.0

    def as_dict(self) -> dict[str, float]:
        out = asdict(self)
        out["F"] = self.F
        return out


# Stage 1 benchmark archetypes (record section 4).
ARCHETYPES: Mapping[str, ClientTraits] = {
    "blitzer": ClientTraits(baseline_ms=220.0, mu=-0.6, sigma=0.45, beta=0.4, alpha=0.35, C=0.65),
    "balanced": ClientTraits(baseline_ms=300.0, mu=-0.2, sigma=0.40, beta=1.0, alpha=0.25, C=0.50),
    "diligent": ClientTraits(baseline_ms=380.0, mu=0.3, sigma=0.35, beta=2.2, alpha=0.20, C=0.35),
}

_TRAIT_NAMES = ("baseline_ms", "mu", "sigma", "beta", "alpha", "C")


def clamp_traits(values: Mapping[str, float]) -> ClientTraits:
    """Build ClientTraits, clamping each value into its permitted range."""
    v = dict(values)
    v["baseline_ms"] = float(np.clip(v["baseline_ms"], *BASELINE_MS_RANGE))
    v["alpha"] = float(np.clip(v["alpha"], *ALPHA_RANGE))
    v["sigma"] = max(float(v["sigma"]), 1e-3)
    v["beta"] = max(float(v["beta"]), 0.0)
    v["C"] = max(float(v["C"]), 1e-3)
    v["mu"] = float(v["mu"])
    return ClientTraits(**{k: v[k] for k in _TRAIT_NAMES})


@dataclass(frozen=True)
class TraitDistribution:
    """Multivariate normal over the trait vector, theta ~ N(mean, cov).

    This is the hook for Stage 2 calibration (review-dataset record, 4.2):
    a calibrated cohort supplies ``mean`` and ``cov``. Samples are clamped
    into the permitted trait ranges.

    Args:
        mean: Cohort mean traits.
        cov: 6x6 covariance in the order baseline_ms, mu, sigma, beta, alpha, C.
    """

    mean: ClientTraits
    cov: np.ndarray

    def __post_init__(self) -> None:
        cov = np.asarray(self.cov, dtype=float)
        if cov.shape != (len(_TRAIT_NAMES), len(_TRAIT_NAMES)):
            raise ValueError(f"cov must be {len(_TRAIT_NAMES)}x{len(_TRAIT_NAMES)}")
        object.__setattr__(self, "cov", cov)

    @classmethod
    def diagonal(cls, mean: ClientTraits, std: Mapping[str, float]) -> "TraitDistribution":
        """Independent traits with the given standard deviations (missing = 0)."""
        stds = np.array([float(std.get(name, 0.0)) for name in _TRAIT_NAMES])
        return cls(mean=mean, cov=np.diag(stds**2))

    def sample(self, rng: np.random.Generator) -> ClientTraits:
        mean_vec = np.array([getattr(self.mean, name) for name in _TRAIT_NAMES])
        draw = rng.multivariate_normal(mean_vec, self.cov)
        return clamp_traits(dict(zip(_TRAIT_NAMES, draw)))


def with_overrides(traits: ClientTraits, **overrides: float) -> ClientTraits:
    """Return a copy of ``traits`` with some fields replaced (validated)."""
    return replace(traits, **overrides)


class LineSpec(Protocol):
    """What the client needs to know about a line."""

    @property
    def line_id(self) -> str: ...

    @property
    def opening_name(self) -> str: ...

    @property
    def num_moves(self) -> int: ...


@dataclass(frozen=True)
class Line:
    """Minimal concrete LineSpec. ``line_id`` defaults to the opening name."""

    opening_name: str
    num_moves: int
    line_id: str = ""

    def __post_init__(self) -> None:
        if self.num_moves <= 0:
            raise ValueError(f"num_moves must be positive, got {self.num_moves}")
        if not self.line_id:
            object.__setattr__(self, "line_id", self.opening_name)


@dataclass(frozen=True)
class SessionOutcome:
    """Everything one simulated session produced.

    ``record`` is the dataset row. The remaining fields are ground truth that a
    real player would never expose; keep them out of planner inputs and use
    them only for evaluation.
    """

    record: SessionRecord
    mode: str  # "learning" or "repeating"
    day: float
    moves: tuple[MoveEvent, ...]
    blunder_count: int
    retrievability: float
    stability_before: float | None
    stability_after: float
    reps_before: int
    reps_after: int


@dataclass
class SyntheticClient:
    """A simulated player with fixed traits and per-line hidden memory.

    Args:
        name: Dataset ``agent_name``, e.g. ``synth_blitzer_01``.
        traits: Cognitive trait vector theta.
        seed: Seed for this client's private random stream.
        memory_model: Hidden FSRS-6 memory; defaults to the FSRS-6 default
            weights with the client's decay C.
        retry_chance: True chance that a missed move's retry is right (r2);
            defaults to the grading rule's starting value ``RETRY_CHANCE``.
        limit_rule: The mistake limit L(M) the app grades the client's reviews
            with, which also decides when a review ends; defaults to the shipped
            ``mistake_limit``. The hidden memory always updates with the grade
            the shipped limit gives the same moves, so a kinder label does not
            by itself make the player remember better.
    """

    name: str
    traits: ClientTraits
    seed: int | np.random.SeedSequence | None = None
    memory_model: FSRSMemory | None = None
    archetype: str | None = None
    retry_chance: float = RETRY_CHANCE
    limit_rule: Callable[[int], int] = mistake_limit
    _memory: dict[str, LineMemory] = field(default_factory=dict, init=False, repr=False)
    _rng: np.random.Generator = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._rng = np.random.default_rng(self.seed)
        if self.memory_model is None:
            self.memory_model = FSRSMemory.default(self.traits.C)

    # ------------------------------------------------------------------ state

    def memory(self, line: LineSpec) -> LineMemory:
        """Ground-truth memory for a line (created empty on first access)."""
        return self._memory.setdefault(line.line_id, LineMemory())

    def knows(self, line: LineSpec) -> bool:
        mem = self._memory.get(line.line_id)
        return mem is not None and mem.seen

    def true_retrievability(self, line: LineSpec, day: float) -> float:
        """Ground-truth R for a line at ``day`` (0.0 if never seen)."""
        mem = self._memory.get(line.line_id)
        if mem is None or not mem.seen:
            return 0.0
        return retrievability(mem.elapsed(day), mem.stability, self.traits.C)

    # --------------------------------------------------------------- sessions

    def learn(self, line: LineSpec, day: float) -> SessionOutcome:
        """Run a Learning Mode session (arrows shown, the client follows them).

        Status is ``new`` on first exposure, ``learning`` afterwards. With the
        arrow showing the move, no retrieval is needed: accuracy is 1.0 and
        latency uses R = 1 (no cognitive strain).
        """
        mem = self.memory(line)
        status = "learning" if mem.seen else "new"
        t_days = mem.elapsed(day)
        R = 1.0 if not mem.seen else retrievability(t_days, mem.stability, self.traits.C)

        moves = tuple(
            MoveEvent(
                index=i,
                attempt_times_ms=(sample_move_time_ms(self.traits, 1.0, mem.reps, self._rng),),
                first_attempt_correct=True,
            )
            for i in range(line.num_moves)
        )

        s_before = mem.stability
        grade = self._grade(moves, line.num_moves)
        if s_before is None:
            s_after, d_after = self.memory_model.start(grade)
        else:
            s_after, d_after = self.memory_model.update(s_before, mem.difficulty, t_days, R, grade)
        return self._finish(line, mem, day, status, "learning", t_days, R, moves, grade,
                            s_before, s_after, d_after)

    def review(self, line: LineSpec, day: float) -> SessionOutcome:
        """Run a Repeating Mode session (no hints; wrong moves are retracted).

        Each repertoire move's first attempt is correct with probability R.
        A wrong move is taken back and retried once (``play_move``); every
        attempt's latency counts toward ``total_time_ms``. The review ends at
        once on a second miss or when its mistakes exceed L(M), and is then
        Again (session grading record, section 4.1); the rest of the line is
        not played. The review is a lapse when its grade is Again. Status is
        ``relearning`` after a lapse, else ``review``.
        """
        mem = self.memory(line)
        if not mem.seen:
            raise ValueError(
                f"{self.name} cannot review {line.opening_name!r}: line has not been learned"
            )
        status = "relearning" if mem.last_review_lapsed else "review"
        t_days = mem.elapsed(day)
        R = retrievability(t_days, mem.stability, self.traits.C)

        limit = self.limit_rule(line.num_moves)
        played: list[MoveEvent] = []
        for i in range(line.num_moves):
            move = self._play_move(i, R, mem.reps)
            played.append(move)
            if not move.found or sum(not m.first_attempt_correct for m in played) > limit:
                break
        moves = tuple(played)
        grade = self._grade(moves, line.num_moves)
        memory_grade = grade if self.limit_rule is mistake_limit else self._grade(
            moves, line.num_moves, limit=mistake_limit(line.num_moves))
        s_before = mem.stability
        s_after, d_after = self.memory_model.update(s_before, mem.difficulty, t_days, R, memory_grade)
        outcome = self._finish(line, mem, day, status, "repeating", t_days, R, moves, grade,
                               s_before, s_after, d_after, memory_grade=memory_grade)
        mem.last_review_lapsed = grade == AGAIN
        return outcome

    # --------------------------------------------------------------- internal

    def _grade(self, moves: Sequence[MoveEvent], num_moves: int, limit: int | None = None) -> int:
        """The session grade from each played move's first attempt (correctness and time), under
        ``limit`` or, when None, the client's ``limit_rule``."""
        return calculate_session_grade(
            [m.first_attempt_correct for m in moves],
            [m.attempt_times_ms[0] for m in moves],
            num_moves,
            double_miss=any(not m.found for m in moves),
            limit=self.limit_rule(num_moves) if limit is None else limit,
        )

    def _play_move(self, index: int, R: float, reps: int) -> MoveEvent:
        return play_move(index, R, reps, self.traits, self._rng, retry_chance=self.retry_chance)

    def _finish(
        self,
        line: LineSpec,
        mem: LineMemory,
        day: float,
        status: str,
        mode: str,
        t_days: float,
        R: float,
        moves: tuple[MoveEvent, ...],
        grade: int,
        s_before: float | None,
        s_after: float,
        d_after: float,
        memory_grade: int | None = None,
    ) -> SessionOutcome:
        blunders = sum(1 for m in moves if not m.first_attempt_correct)
        total_ms = sum(m.time_ms for m in moves)
        record = SessionRecord(
            agent_name=self.name,
            opening_name=line.opening_name,
            review_status=status,
            t_days=round(float(t_days), 4),
            grade=grade,
            total_time_ms=int(round(total_ms)),
            # First-attempt accuracy of the moves played; a review that ended early played fewer than M.
            accuracy=(len(moves) - blunders) / len(moves),
        )

        reps_before = mem.reps
        # Familiarity is part of the hidden state: it follows the grade the memory updated with.
        mem.reps = next_reps(mem.reps, lapsed=(grade if memory_grade is None else memory_grade) == AGAIN)
        mem.stability = s_after
        mem.difficulty = d_after
        mem.last_session_day = day
        mem.sessions += 1

        return SessionOutcome(
            record=record,
            mode=mode,
            day=day,
            moves=moves,
            blunder_count=blunders,
            retrievability=R,
            stability_before=s_before,
            stability_after=s_after,
            reps_before=reps_before,
            reps_after=mem.reps,
        )


def build_population(
    counts: Mapping[str, int],
    seed: int,
    distributions: Mapping[str, TraitDistribution] | None = None,
    memory_models: Mapping[str, FSRSMemory] | None = None,
) -> list[SyntheticClient]:
    """Create named clients per archetype, e.g. ``{"blitzer": 3, "diligent": 2}``.

    Without ``distributions`` every client of an archetype has exactly the
    benchmark traits from ``ARCHETYPES`` and differs only in its random stream.
    Pass a ``TraitDistribution`` per archetype (e.g. from Stage 2 calibration)
    to give each client its own sampled trait vector.

    ``memory_models`` maps client names to their hidden FSRS-6 memory; a
    client without one gets the FSRS-6 defaults with its own decay C.

    Names follow the dataset convention ``synth_<archetype>_<NN>``. All
    randomness derives from ``seed``, so a population is reproducible.
    """
    root = np.random.SeedSequence(seed)
    total = sum(counts.values())
    child_seeds: Sequence[np.random.SeedSequence] = root.spawn(total + 1)
    trait_rng = np.random.default_rng(child_seeds[-1])

    clients: list[SyntheticClient] = []
    k = 0
    for archetype, n in counts.items():
        if n < 0:
            raise ValueError(f"count for {archetype!r} must be >= 0")
        dist = (distributions or {}).get(archetype)
        if dist is None and archetype not in ARCHETYPES:
            raise KeyError(f"unknown archetype {archetype!r}; pass a TraitDistribution for it")
        for i in range(1, n + 1):
            traits = dist.sample(trait_rng) if dist is not None else ARCHETYPES[archetype]
            name = f"synth_{archetype}_{i:02d}"
            clients.append(
                SyntheticClient(
                    name=name,
                    traits=traits,
                    seed=child_seeds[k],
                    archetype=archetype,
                    memory_model=(memory_models or {}).get(name),
                )
            )
            k += 1
    return clients
