
/*
  After Render deployment, replace this URL
  with your actual Render service URL.
*/
const API_BASE = "https://YOUR-SERVICE.onrender.com";

let latestResult = null;

const $ = (id) => document.getElementById(id);

function showStatus(id, message) {
  $(id).textContent = message;
}

function cleanFasta(text) {
  return text
    .split(/\r?\n/)
    .filter(line => !line.trim().startsWith(">"))
    .join("")
    .replace(/\s/g, "")
    .toUpperCase();
}

async function postJSON(path, sequence) {
  const response = await fetch(API_BASE + path, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ sequence })
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Request failed");
  }

  return data;
}

function addTranslationCard(record, index) {
  const card = document.createElement("div");
  card.className = "sequence-card";

  const title = document.createElement("strong");
  title.textContent = record.header || `Translation ${index + 1}`;

  const sequence = document.createElement("p");
  sequence.textContent = record.protein;

  const select = document.createElement("button");
  select.textContent = "Use this protein sequence";

  select.addEventListener("click", () => {
    $("protein").value = record.protein.replace(/\*/g, "");
    showStatus(
      "analysisStatus",
      "Protein sequence selected."
    );
  });

  card.append(title, sequence, select);
  return card;
}

$("translateBtn").addEventListener("click", async () => {
  const dna = cleanFasta($("dna").value);

  if (!dna) {
    showStatus("translateStatus", "Please enter a DNA sequence.");
    return;
  }

  showStatus("translateStatus", "Submitting to ExPASy Translate...");

  $("translationResults").textContent = "";

  try {
    const data = await postJSON("/api/translate", dna);

    if (!data.translations.length) {
      throw new Error("No translation records returned.");
    }

    data.translations.forEach((record, index) => {
      $("translationResults").appendChild(
        addTranslationCard(record, index)
      );
    });

    showStatus(
      "translateStatus",
      `Received ${data.translations.length} FASTA record(s).`
    );
  } catch (error) {
    showStatus("translateStatus", "Error: " + error.message);
  }
});

$("analyzeBtn").addEventListener("click", async () => {
  const protein = cleanFasta($("protein").value);

  if (!protein) {
    showStatus("analysisStatus", "Please enter a protein sequence.");
    return;
  }

  showStatus("analysisStatus", "Calculating protein properties...");

  try {
    const result = await postJSON("/api/protparam", protein);
    latestResult = result;

    const rows = [
      ["Sequence length", result.sequence_length + " aa"],
      ["Molecular weight", result.molecular_weight_Da + " Da"],
      ["Theoretical pI", result.theoretical_pI],
      ["Instability index", result.instability_index],
      ["Aliphatic index", result.aliphatic_index],
      ["GRAVY", result.gravy],
      [
        "Extinction coefficient (reduced)",
        result.extinction_coefficient.reduced_cysteine
      ],
      [
        "Extinction coefficient (cystine)",
        result.extinction_coefficient.cystine
      ]
    ];

    const table = document.createElement("table");
    table.className = "result-table";

    rows.forEach(([name, value]) => {
      const tr = document.createElement("tr");
      const th = document.createElement("th");
      const td = document.createElement("td");

      th.textContent = name;
      td.textContent = value;

      tr.append(th, td);
      table.appendChild(tr);
    });

    const output = $("properties");
    output.replaceChildren(table);

    const source = document.createElement("p");
    source.textContent =
      "Calculation source: " + result.calculation_source;
    output.appendChild(source);

    showStatus("analysisStatus", "Analysis completed.");
  } catch (error) {
    showStatus("analysisStatus", "Error: " + error.message);
  }
});

$("downloadBtn").addEventListener("click", () => {
  if (!latestResult) {
    alert("Please run protein analysis first.");
    return;
  }

  const blob = new Blob(
    [JSON.stringify(latestResult, null, 2)],
    { type: "application/json" }
  );

  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = "AbSeq_ProtParam_Report.json";
  link.click();

  URL.revokeObjectURL(url);
});

$("clearBtn").addEventListener("click", () => {
  $("dna").value = "";
  $("protein").value = "";
  $("translationResults").textContent =
    "Translation results will appear here.";
  $("properties").textContent =
    "Analysis results will appear here.";

  latestResult = null;

  showStatus("translateStatus", "");
  showStatus("analysisStatus", "");
});
