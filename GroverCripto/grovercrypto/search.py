from __future__ import annotations

import math
from dataclasses import dataclass

from qiskit import QuantumCircuit
from qiskit.circuit import Gate

from .keyspace import (
    KEYSPACE_BITS,
    KEYSPACE_SIZE,
    KEY_WORDS,
    format_key_bits,
    keyinfo_from_value,
)
from .toy_aes import encrypt_text


@dataclass(frozen=True)
class LinearSearchResult:
    found: bool
    found_value: int
    steps_to_match: int
    worst_case_steps: int
    expected_steps: float
    trace: list[dict[str, object]]


@dataclass(frozen=True)
class GroverSearchResult:
    found: bool
    found_value: int
    iterations: int
    target_probability: float
    trace: list[dict[str, object]]
    distribution: list[dict[str, object]]
    circuit_diagram: str


def build_linear_trace_entry(step_number: int, plaintext: str, candidate_value: int, matched: bool) -> dict[str, object]:
    candidate_word = KEY_WORDS[candidate_value]
    candidate_ciphertext = encrypt_text(plaintext, candidate_value)
    return {
        "step": step_number,
        "candidate_word": candidate_word,
        "candidate_key_bits": format_key_bits(candidate_value),
        "candidate_ciphertext": candidate_ciphertext,
        "match": matched,
        "summary": False,
        "message": (
            f"Passo {step_number}: testando a palavra '{candidate_word}' "
            f"(chave {format_key_bits(candidate_value)})."
        ),
    }


def linear_search(plaintext: str, target_value: int) -> LinearSearchResult:
    trace: list[dict[str, object]] = []
    found_value = int(target_value)
    steps_to_match = found_value + 1
    milestone_interval = max(1, KEYSPACE_SIZE // 12)
    recorded_steps: list[int] = []

    for step_number in range(1, steps_to_match + 1):
        should_record = (
            step_number <= 8
            or step_number == steps_to_match
            or step_number % milestone_interval == 0
        )
        if not should_record:
            continue

        if recorded_steps and step_number - recorded_steps[-1] > 1:
            omitted = step_number - recorded_steps[-1] - 1
            trace.append(
                {
                    "step": step_number,
                    "summary": True,
                    "message": (
                        f"... {omitted} palavras intermediárias foram testadas sem sucesso "
                        "antes deste ponto ..."
                    ),
                }
            )

        trace.append(
            build_linear_trace_entry(
                step_number=step_number,
                plaintext=plaintext,
                candidate_value=step_number - 1,
                matched=step_number == steps_to_match,
            )
        )
        recorded_steps.append(step_number)

    return LinearSearchResult(
        found=True,
        found_value=found_value,
        steps_to_match=steps_to_match,
        worst_case_steps=KEYSPACE_SIZE,
        expected_steps=(KEYSPACE_SIZE + 1) / 2,
        trace=trace,
    )


def optimal_grover_iterations(keyspace_size: int) -> int:
    theta = math.asin(1 / math.sqrt(keyspace_size))
    return max(1, round((math.pi / (4 * theta)) - 0.5))


def summarize_distribution(target_value: int, target_probability: float, limit: int = 5) -> list[dict[str, object]]:
    entries = [
        {
            "state": format_key_bits(target_value),
            "probability": round(float(target_probability), 6),
            "word": keyinfo_from_value(target_value).word,
        }
    ]

    if KEYSPACE_SIZE <= 1:
        return entries

    other_probability = max(0.0, (1.0 - target_probability) / (KEYSPACE_SIZE - 1))
    sample_values = [index for index in range(KEYSPACE_SIZE) if index != target_value][: max(0, limit - 1)]
    for value in sample_values:
        entries.append(
            {
                "state": format_key_bits(value),
                "probability": round(float(other_probability), 6),
                "word": keyinfo_from_value(value).word,
            }
        )

    return entries


def should_record_grover_step(step_number: int, iterations: int, interval: int) -> bool:
    return (
        step_number <= 6
        or step_number == iterations
        or step_number % interval == 0
    )


def build_grover_circuit_diagram(number_of_qubits: int, iterations: int) -> str:
    circuit = QuantumCircuit(number_of_qubits)
    qubits = range(number_of_qubits)
    circuit.append(Gate(name=f"PrepPt_{KEYSPACE_SIZE}", num_qubits=number_of_qubits, params=[]), qubits)
    circuit.append(Gate(name="Oracle", num_qubits=number_of_qubits, params=[]), qubits)
    circuit.append(Gate(name=f"Diffusionx{iterations}", num_qubits=number_of_qubits, params=[]), qubits)
    return circuit.draw(output="text").single_string()


def grover_search(target_value: int) -> GroverSearchResult:
    number_of_qubits = KEYSPACE_BITS
    iterations = optimal_grover_iterations(KEYSPACE_SIZE)
    theta = math.asin(1 / math.sqrt(KEYSPACE_SIZE))
    milestone_interval = max(1, iterations // 10)
    trace = [
        {
            "step": 0,
            "summary": False,
            "message": (
                f"Estado inicial preparado em superposição uniforme sobre as {KEYSPACE_SIZE} "
                "palavras válidas do dicionário português."
            ),
            "target_probability": round(1 / KEYSPACE_SIZE, 6),
            "top_states": summarize_distribution(target_value, 1 / KEYSPACE_SIZE),
        }
    ]
    recorded_steps = [0]

    for step_number in range(1, iterations + 1):
        if not should_record_grover_step(step_number, iterations, milestone_interval):
            continue

        last_recorded = recorded_steps[-1]
        if step_number - last_recorded > 1:
            omitted = step_number - last_recorded - 1
            trace.append(
                {
                    "step": step_number,
                    "summary": True,
                    "message": (
                        f"... {omitted} iterações intermediárias foram omitidas nesta "
                        "visualização para manter a demonstração legível ..."
                    ),
                }
            )

        target_probability = math.sin((2 * step_number + 1) * theta) ** 2
        trace.append(
            {
                "step": step_number,
                "summary": False,
                "message": (
                    f"Iteração {step_number}: o oráculo marca a palavra correta e a difusão "
                    "amplifica sua amplitude no espaço completo do dicionário."
                ),
                "target_probability": round(float(target_probability), 6),
                "top_states": summarize_distribution(target_value, target_probability),
            }
        )
        recorded_steps.append(step_number)

    final_probability = math.sin((2 * iterations + 1) * theta) ** 2
    circuit_diagram = build_grover_circuit_diagram(number_of_qubits, iterations)

    return GroverSearchResult(
        found=True,
        found_value=target_value,
        iterations=iterations,
        target_probability=float(final_probability),
        trace=trace,
        distribution=summarize_distribution(target_value, final_probability, limit=8),
        circuit_diagram=circuit_diagram,
    )
