const form = document.getElementById("predictionForm");
const heightInput = document.getElementById("height");
const weightInput = document.getElementById("weight");
const bmiDisplay = document.getElementById("bmiDisplay");
const bmiValue = document.getElementById("bmiValue");
const bmiCategory = document.getElementById("bmiCategory");

function calculateBMI() {
  const height = parseFloat(heightInput.value);
  const weight = parseFloat(weightInput.value);

  if (!height || !weight) return;

  const bmi = weight / Math.pow(height / 100, 2);
  bmiDisplay.classList.remove("hidden");
  bmiValue.textContent = bmi.toFixed(1);

  let category = "Normal";
  if (bmi < 18.5) category = "Underweight";
  else if (bmi < 25) category = "Normal";
  else if (bmi < 30) category = "Overweight";
  else category = "Obese";

  bmiCategory.textContent = category;
}

heightInput.addEventListener("input", calculateBMI);
weightInput.addEventListener("input", calculateBMI);


form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  try {
    const res = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) throw new Error("Prediction failed");

    const data = await res.json();

    // ---- UI MAPPING (ALIGNED WITH BACKEND) ----
    document.getElementById("riskScore").innerText =
      data.probability + "%";

    document.getElementById("riskLevel").innerText =
      data.risk_level;

    document.getElementById("resultBmi").innerText =
      data.bmi.toFixed(1);

    document.getElementById("resultBmiCategory").innerText =
      data.bmi_category;

    
    // 1 = Yes (Diabetes), 0 = No
    document.getElementById("prediction").innerText = data.prediction === 1 ? "Diabetes Risk Detected" : "No Diabetes Risk";

    const card = document.getElementById("resultCard");
    card.className = "result-card " + data.risk_class;

    document
      .getElementById("resultsContainer")
      .classList.remove("hidden");

    document
      .getElementById("resultsContainer")
      .scrollIntoView({ behavior: "smooth" });

  } catch (err) {
    alert("Something went wrong. Please try again.");
    console.error(err);
  }
});





async function submitForm() {
  const formData = collectFormData(); // whatever you already use

  const response = await fetch("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(formData)
  });

  const data = await response.json();

  // Show results section
  document.getElementById("resultsContainer").classList.remove("hidden");

  // Main score
  document.getElementById("riskScore").innerText =
    data.probability.toFixed(1) + "%";

  // Yes / No or High / Low
  document.getElementById("riskLevel").innerText =
    data.prediction === "Yes"
      ? "Diabetes Risk Detected"
      : "No Diabetes Risk Detected";

  // Optional: color cue using existing CSS logic
  document.getElementById("riskLevel").className =
    "text-2xl font-semibold mb-6 " +
    (data.prediction === "Yes" ? "text-red-600" : "text-green-600");

  // BMI
  document.getElementById("resultBmi").innerText =
    data.bmi.toFixed(1);

  document.getElementById("resultBmiCategory").innerText =
    data.bmi_category;

  // Age group
  document.getElementById("resultAgeBin").innerText =
    data.age_range;

  // Scroll to results
  document.getElementById("resultsContainer")
    .scrollIntoView({ behavior: "smooth" });
}
