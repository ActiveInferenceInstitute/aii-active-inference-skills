"""Replay selected public examples with their upstream checkout as working directory."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

PINS = {
    "chess": "3c19fe9d064980dacaff1fcbcc83cdec0c03f479",
    "cards": "193612180aa939c694251c421fde23404876d015",
    "fed": "9480527e5b412264bfb84281f1cca21a0defe376",
    "bio": "e7cf4e54e1c48da54d8c2d9fbfad44b04896a340",
    "evolution": "d17fa377da6127a43fcd21a81638bbfe37209493",
    "meta": "65088ea45924297694ff65d5e838540fdd381d27",
}
FIELD_ARCHIVE_SHA256 = "e0fae7352ee3923bc27340c1ecdcd1b6764e59ada800a0c6d624bf5fe9a66c48"
FEN = "6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_checkout(case):
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    require(head == PINS[case], f"Expected pinned checkout {PINS[case]}, got {head}")
    changes = subprocess.check_output(
        ["git", "--no-optional-locks", "status", "--porcelain", "--untracked-files=no"],
        text=True,
    )
    require(not changes, "The pinned checkout has modified tracked files")


def chess():
    import numpy as np
    from gnn_chess.aif.agent import GNNChessAgent
    from gnn_chess.oracle import Game, from_fen

    game = Game.from_position(from_fen(FEN))
    moves = game.legal_moves()
    agent = GNNChessAgent.from_model()
    choice = agent.select_move(game)
    decision = agent.decisions[-1]
    selected = decision.chosen()
    require(choice in moves, "The agent selected an illegal move")
    require(np.isclose(decision.belief.sum(), 1.0), "Opponent-type belief is not normalized")
    residuals = []
    for candidate in decision.evaluations:
        terms = candidate.efe
        expected = terms.expected_cost + terms.future
        if terms.include_parameter_information:
            expected -= terms.epistemic_weight * terms.epistemic
        if terms.include_state_information:
            expected -= terms.outcome_entropy - terms.ambiguity
        require(np.isclose(candidate.outcome.sum(), 1.0), "Outcome distribution is not normalized")
        residuals.append(abs(candidate.G - expected))
    require(max(residuals) <= 1e-12, "An emitted score does not match the declared decomposition")
    return {
        "fen": FEN,
        "selected_move": choice.uci(),
        "legal_moves": len(moves),
        "evaluated_moves": len(residuals),
        "selected_G": selected.G,
        "expected_cost": selected.efe.expected_cost,
        "epistemic": selected.efe.epistemic,
        "future": selected.efe.future,
        "use_state_information": selected.efe.include_state_information,
        "use_parameter_information": selected.efe.include_parameter_information,
        "opponent_belief_sum": float(decision.belief.sum()),
        "max_decomposition_residual": max(residuals),
        "model_sha256": agent.spec_sha256,
    }


def cards():
    import numpy as np
    from gnn_cards.agents.random import RandomAgent
    from gnn_cards.aif import build_game_gnn_agent
    from gnn_cards.core.rng import SeedTree
    from gnn_cards.engine import Orchestrator
    from gnn_cards.engine.replay import state_digest
    from gnn_cards.games import load_game

    agent = build_game_gnn_agent("kuhn", seat=0, players=2)
    engine = Orchestrator(load_game("kuhn"), [agent, RandomAgent()], SeedTree(7))
    result, final, _ = engine.run_episode(deal_id=0)
    replayed = engine.replay(result)
    digest = state_digest(replayed)
    require(
        digest == state_digest(final) == result.metadata["state_digest"],
        "Replayed state did not match recorded closure",
    )
    require(engine.hooks.is_terminal(replayed), "Replayed state is not terminal")
    require(engine.hooks.payoffs(replayed) == result.payoffs, "Payoff changed on replay")
    require(math.isclose(sum(result.payoffs.values()), 0.0), "Expected a zero-sum payoff")
    require(len(agent.history) >= 1, "The GNN player did not act")
    for decision in agent.history:
        require(
            any(decision.action == action for _, action in decision.legal), "Illegal agent action"
        )
        require(np.isclose(decision.q_pi.sum(), 1.0), "Policy posterior is not normalized")
        require(
            all(
                np.isfinite(factor).all() and np.isclose(factor.sum(), 1.0)
                for factor in decision.posterior
            ),
            "Non-finite or unnormalized state posterior",
        )
    first = agent.history[0]
    return {
        "deal_id": result.deal_id,
        "seed": 7,
        "payoffs": dict(result.payoffs),
        "gnn_decisions": len(agent.history),
        "state_digest": digest,
        "terminal": True,
        "first_policy_posterior": first.q_pi.tolist(),
        "first_action": str(first.action),
    }


def fed():
    def run(executable, *args):
        result = subprocess.run(
            [executable, *args], check=True, capture_output=True, text=True, timeout=120
        )
        return json.loads(result.stdout)

    methods = run(sys.executable, "examples/02_compare_aggregation_methods.py")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "round"
        boundaries = run(
            sys.executable, "examples/03_federation_boundaries.py", "--output-dir", str(out)
        )
        replay = run(
            str(Path(sys.executable).with_name("fedference")),
            "replay",
            "--replay",
            str(out / "replay.json"),
            "--beliefs",
            str(out / "beliefs.json"),
            "--consensus",
            str(out / "consensus.json"),
            "--json",
            "--require-nominal-solver",
        )
    require(all(boundaries["parity"].values()), "Transport parity failed")
    require(
        all(row["bit_identical_to_naive"] for row in methods["zero_robustness_recovery"].values()),
        "Zero-robustness identity failed",
    )
    require(
        replay["integrity_valid"] and replay["nominal_solver"] and not replay["findings"],
        "Replay did not establish nominal integrity",
    )
    return {
        "consensus_vectors": {name: row["consensus"] for name, row in methods["methods"].items()},
        "transport_parity": boundaries["parity"],
        "integrity_valid": replay["integrity_valid"],
        "nominal_solver": replay["nominal_solver"],
        "findings": replay["findings"],
        "configuration_sha256": boundaries["config_fingerprint"],
    }


def ecological_control():
    from biofirm.config import load_config
    from biofirm.simulation import simulate

    config = load_config()
    result = simulate(config, steps=10, seed=7, controller_name="active-inference")
    require(
        result.summary["steps"] == 10 and len(result.records) == 11,
        "Expected ten steps and the initial record",
    )
    require(
        [record.timestep for record in result.records] == list(range(11)),
        "Unexpected timestep indexing",
    )
    return {
        "seed": 7,
        "steps": result.summary["steps"],
        "records": len(result.records),
        "initial_values": dict(result.records[0].values),
        "terminal_values": dict(result.records[-1].values),
        "terminal_controls": dict(result.records[-1].controls),
    }


def finite_evolution():
    import numpy as np
    from synthesis.finite_population import endpoint_moments, finite_population_chain

    neutral = finite_population_chain([0, 0], 2)
    balanced = np.array([math.comb(2, count) / 4 for count in range(3)])
    np.testing.assert_allclose(neutral.transition[1], balanced, rtol=0, atol=1e-15)
    np.testing.assert_array_equal(neutral.transition[[0, 2]], np.eye(3)[[0, 2]])
    mutation = np.array([[0.8, 0.1], [0.2, 0.9]])
    selected = finite_population_chain(np.log([3, 1]), 3, mutation)
    expected = mutation @ np.array([3 / 5, 2 / 5])
    mean, _ = endpoint_moments(selected, selected.transition[1])
    np.testing.assert_allclose(mean, expected, rtol=0, atol=1e-15)
    np.testing.assert_allclose(selected.transition.sum(axis=1), 1.0, rtol=0, atol=1e-15)
    return {
        "neutral_mixed_row": neutral.transition[1].tolist(),
        "selection_mutation_mean": mean.tolist(),
        "max_normalization_residual": float(np.max(np.abs(selected.transition.sum(axis=1) - 1))),
        "lean_status": "not_run",
    }


def field_transfer(archive_path):
    with archive_path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    require(digest == FIELD_ARCHIVE_SHA256, "Unexpected FieldShifter archive SHA-256")
    with ZipFile(archive_path) as archive:
        raw = archive.read("data/matrix_summary.json")
        matrix = json.loads(raw)
        evidence = json.loads(archive.read("data/evidence.json"))
        lengths = json.loads(archive.read("data/length_structure.json"))
    matrix_digest = hashlib.sha256(raw).hexdigest()
    require(matrix_digest == evidence["matrix_summary_sha256"], "Matrix binding failed")
    fields = {field["id"] for field in matrix["fields"]}
    pairs = matrix["pairs"]
    keys = {(pair["source"], pair["target"]) for pair in pairs}
    require(len(fields) == 31 and len(pairs) == 961, "Unexpected roster and pair counts")
    require(
        keys == {(source, target) for source in fields for target in fields}, "Incomplete pair grid"
    )
    completions = {}
    for stage, totals in evidence["stages"].items():
        measured = sum(stage in pair["stages"] for pair in pairs)
        require(
            measured == totals["completed"] == totals["expected"] == len(keys),
            f"Stage {stage} has inconsistent completion totals",
        )
        completions[stage] = measured
    dissertation = [row["stages"]["dissertation"]["words"] for row in pairs]
    grant = [row["stages"]["grant"]["words"] for row in pairs]
    correlation = statistics.correlation(dissertation, grant)
    require(len(dissertation) == lengths["matched_pairs"], "Matched sample size differs")
    require(round(correlation, 2) == lengths["pearson_r"], "Pearson r differs from deposit")
    return {
        "doi": "10.5281/zenodo.24878255",
        "archive_sha256": digest,
        "matrix_sha256": matrix_digest,
        "retained_study_revision": matrix["source_revision"],
        "field_count": len(fields),
        "unique_pairs": len(keys),
        "diagonal_pairs": sum(source == target for source, target in keys),
        "stage_completions": completions,
        "dissertation_grant_words_pearson_r": correlation,
    }


def nanopublications():
    from knowledge_graph.hypothesis import score_hypothesis
    from knowledge_graph.nanopublication import Assertion, nanopub_from_dict, nanopub_to_rdf
    from knowledge_graph.schema import AIF_NAMESPACE
    from rdflib import URIRef
    from rdflib.namespace import PROV

    with Path("output/data/nanopublications.jsonl").open(encoding="utf-8") as stream:
        rows = (json.loads(line) for line in stream)
        retained = next(row for row in rows if row["assertion"]["paper_id"].startswith("doi:"))
    nanopub = nanopub_from_dict(retained)
    dataset = nanopub_to_rdf(nanopub)
    graph_names = sorted(
        str(graph.identifier).rsplit("#", 1)[-1] for graph in dataset.graphs() if len(graph)
    )
    require(
        set(graph_names) == {"head", "assertion", "provenance", "pubinfo"},
        f"Unexpected named graphs: {graph_names}",
    )
    paper_key = re.sub(r"[^A-Za-z0-9_.-]", "_", nanopub.assertion.paper_id)
    paper_resource = URIRef(f"{AIF_NAMESPACE}paper/{paper_key}")
    require(
        len(list(dataset.quads((None, PROV.hadPrimarySource, paper_resource, None)))) == 1,
        "The retained DOI must have a primary-source provenance link",
    )
    target = "FEP_UNIVERSALITY"
    support = Assertion("support", "fixture:1", "fixture", "supports", target, 1.0, 10)
    oppose = Assertion("oppose", "fixture:2", "fixture", "contradicts", target, 0.5, 20)
    balanced = Assertion("balanced", "fixture:3", "fixture", "contradicts", target, 1.0, 10)
    support_weight = math.log1p(10)
    oppose_weight = 0.5 * math.log1p(20)
    expected = (support_weight - oppose_weight) / (support_weight + oppose_weight)
    weighted = score_hypothesis([support, oppose], target)
    require(math.isclose(weighted, expected, abs_tol=1e-12), "Weighted score differs")
    zero_balanced = score_hypothesis([support, balanced], target)
    zero_empty = score_hypothesis([], target)
    require(zero_balanced == zero_empty == 0.0, "Expected distinct score-zero fixtures")
    return {
        "nanopub_id": nanopub.nanopub_id,
        "assertion_id": nanopub.assertion.assertion_id,
        "source_id": nanopub.assertion.paper_id,
        "extraction_attribution": nanopub.attribution,
        "primary_source_link": True,
        "named_graphs": graph_names,
        "weighted_score": weighted,
        "expected_weighted_score": expected,
        "empty_score": zero_empty,
        "empty_count": 0,
        "balanced_score": zero_balanced,
        "balanced_count": 2,
    }


def main():
    runners = {
        "chess": chess,
        "cards": cards,
        "fed": fed,
        "bio": ecological_control,
        "evolution": finite_evolution,
        "meta": nanopublications,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=[*runners, "field"])
    parser.add_argument("--archive", type=Path, help="the SHA-256-pinned FieldShifter ZIP")
    args = parser.parse_args()
    if args.case == "field":
        if args.archive is None:
            parser.error("field requires --archive")
        result = field_transfer(args.archive)
    else:
        check_checkout(args.case)
        result = runners[args.case]()
    print(json.dumps(result, indent=2, allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
