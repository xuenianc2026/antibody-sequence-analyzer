
import requests
from Bio.Seq import Seq

EXPASY_TRANSLATE_URL = (
    "https://web.expasy.org/cgi-bin/translate/dna2aa.cgi"
)



def clean_sequence(sequence: str) -> str:
    lines = sequence.splitlines()

    sequence = "".join(
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith(">")
    )

    sequence = "".join(sequence.split()).upper().replace("U", "T")

    allowed = set("ACGTRYSWKMBDHVN")

    if not sequence or any(base not in allowed for base in sequence):
        raise ValueError("Invalid nucleotide sequence.")

    if len(sequence) > 30000:
        raise ValueError("Sequence exceeds 30000 bases.")

    return sequence



def translate_dna(sequence: str):
    dna = clean_sequence(sequence)

    response = requests.post(
        EXPASY_TRANSLATE_URL,
        data={
            "dna_sequence": dna,
            "output_format": "fasta"
        },
        timeout=60
    )

    response.raise_for_status()

    if "text/html" in response.headers.get("Content-Type", ""):
        raise RuntimeError(
            "ExPASy returned HTML instead of FASTA."
        )

    result = response.text.strip()

    if not result.startswith(">"):
        raise RuntimeError(
            "Unexpected ExPASy response: " + result[:300]
        )

    records = []
    current_header = None
    current_sequence = []

    for line in result.splitlines():
        line = line.strip()
        if not line:
            continue

        if line.startswith(">"):
            if current_header is not None:
                records.append({
                    "header": current_header,
                    "protein": "".join(current_sequence)
                })

            current_header = line[1:]
            current_sequence = []
        else:
            current_sequence.append(line)

    if current_header is not None:
        records.append({
            "header": current_header,
            "protein": "".join(current_sequence)
        })

    return records
