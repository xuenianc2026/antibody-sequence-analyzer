
from Bio.SeqUtils.ProtParam import ProteinAnalysis
from collections import Counter

AA = set("ACDEFGHIKLMNPQRSTVWY")


def analyze_protein(sequence: str):
    seq = "".join(sequence.split()).upper()

    # Remove FASTA header if supplied
    if seq.startswith(">"):
        seq = "".join(
            line.strip()
            for line in seq.splitlines()
            if not line.startswith(">")
        ).upper()

    if not seq:
        raise ValueError("Protein sequence is empty.")

    if "*" in seq:
        raise ValueError(
            "Sequence contains stop codons. "
            "Remove terminal stop codons before analysis."
        )

    invalid = set(seq) - AA
    if invalid:
        raise ValueError(
            f"Unsupported amino acids: {sorted(invalid)}"
        )

    if len(seq) > 10000:
        raise ValueError("Protein sequence is too long.")

    analysis = ProteinAnalysis(seq)
    counts = Counter(seq)

    # Aliphatic index:
    # A + 2.9 * V + 3.9 * (I + L)
    length = len(seq)
    aliphatic_index = (
        100.0 * (
            counts["A"]
            + 2.9 * counts["V"]
            + 3.9 * (counts["I"] + counts["L"])
        ) / length
    )

    # Molar extinction coefficient at 280 nm
    extinction = analysis.molar_extinction_coefficient()

    return {
        "sequence_length": length,
        "molecular_weight_Da": round(
            analysis.molecular_weight(), 2
        ),
        "theoretical_pI": round(
            analysis.isoelectric_point(), 2
        ),
        "instability_index": round(
            analysis.instability_index(), 2
        ),
        "aliphatic_index": round(
            aliphatic_index, 2
        ),
        "gravy": round(
            analysis.gravy(), 4
        ),
        "extinction_coefficient": {
            "reduced_cysteine": extinction[0],
            "cystine": extinction[1]
        },
        "amino_acid_composition": {
            aa: {
                "count": counts.get(aa, 0),
                "percentage": round(
                    counts.get(aa, 0) / length * 100, 2
                )
            }
            for aa in sorted(AA)
        },
        "calculation_source": "Biopython ProteinAnalysis",
        "warning": (
            "Computational estimates; experimental validation "
            "is required for antibody developability."
        )
    }
