import React, { useState } from "react";

const defaultForm = {
  ingredients: "broccoli, tofu, garlic",
  diet: "vegetarian",
  budget: 12,
  currency: "EUR",
  servings: 2,
  notes: "quick weeknight meal"
};

export default function App() {
  const [form, setForm] = useState(defaultForm);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const update = (key, value) => setForm((prev) => ({ ...prev, [key]: value }));

  const submit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const payload = {
        ingredients: form.ingredients
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean),
        diet: form.diet || null,
        budget: form.budget ? Number(form.budget) : null,
        currency: form.currency,
        servings: Number(form.servings || 1),
        notes: form.notes || null
      };

      const response = await fetch("http://localhost:8000/api/receipt", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        throw new Error("Request failed. Check backend logs.");
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <header>
        <h1>Food Receipt Planner</h1>
        <p>Multi-agent LangChain planner + critic + explanation.</p>
      </header>

      <div className="grid">
        <form className="card" onSubmit={submit}>
          <label>
            Ingredients
            <input
              type="text"
              value={form.ingredients}
              onChange={(e) => update("ingredients", e.target.value)}
            />
          </label>
          <label>
            Diet
            <input
              type="text"
              value={form.diet}
              onChange={(e) => update("diet", e.target.value)}
            />
          </label>
          <label>
            Budget
            <input
              type="number"
              value={form.budget}
              onChange={(e) => update("budget", e.target.value)}
            />
          </label>
          <label>
            Currency
            <input
              type="text"
              value={form.currency}
              onChange={(e) => update("currency", e.target.value)}
            />
          </label>
          <label>
            Servings
            <input
              type="number"
              value={form.servings}
              onChange={(e) => update("servings", e.target.value)}
            />
          </label>
          <label>
            Notes
            <input
              type="text"
              value={form.notes}
              onChange={(e) => update("notes", e.target.value)}
            />
          </label>
          <button type="submit" disabled={loading}>
            {loading ? "Planning..." : "Build receipt"}
          </button>
          {error && <p className="error">{error}</p>}
        </form>

        <section className="card">
          <h2>Result</h2>
          {!result && <p>Submit to see a receipt.</p>}
          {result && (
            <div className="result">
              <h3>Receipt JSON</h3>
              <pre>{JSON.stringify(result.receipt, null, 2)}</pre>
              <h3>Critic</h3>
              <p>{result.critic}</p>
              <h3>Explanation</h3>
              <p>{result.explanation}</p>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
