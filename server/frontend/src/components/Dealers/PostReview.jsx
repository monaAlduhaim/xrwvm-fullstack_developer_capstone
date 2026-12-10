import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import Header from "../Header/Header";
import "./Dealers.css";
import "../assets/style.css";

async function getJson(url, signal) {
  const response = await fetch(url, { signal });
  if (!response.ok) {
    throw new Error(`Could not load data (HTTP ${response.status}).`);
  }
  return response.json();
}

export default function PostReview() {
  const { id } = useParams();
  const [dealer, setDealer] = useState(null);
  const [carModels, setCarModels] = useState([]);
  const [modelId, setModelId] = useState("");
  const [review, setReview] = useState("");
  const [year, setYear] = useState("");
  const [date, setDate] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const controller = new AbortController();

    Promise.all([
      getJson(`/djangoapp/dealer/${id}`, controller.signal),
      getJson("/djangoapp/get_cars", controller.signal),
    ])
      .then(([dealerData, carData]) => {
        const selectedDealer = dealerData.dealer?.[0];
        if (!selectedDealer) {
          throw new Error("Dealership not found.");
        }
        setDealer(selectedDealer);
        setCarModels(carData.CarModels);
      })
      .catch((error) => {
        if (error.name !== "AbortError") {
          setError(error.message);
        }
      });

    return () => controller.abort();
  }, [id]);

  async function postReview(event) {
    event.preventDefault();
    setError("");

    const selectedCar = carModels.find((car) => String(car.id) === modelId);
    if (!selectedCar || !review.trim() || !date || !year) {
      setError("Please fill in all review details.");
      return;
    }

    const csrfToken = document.cookie
      .split("; ")
      .find((cookie) => cookie.startsWith("csrftoken="))
      ?.slice("csrftoken=".length);

    if (!csrfToken) {
      setError("Refresh this page before posting your review.");
      return;
    }

    setSaving(true);
    try {
      const response = await fetch("/djangoapp/add_review", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify({
          dealership: Number(id),
          review: review.trim(),
          purchase: true,
          purchase_date: date,
          car_make: selectedCar.CarMake,
          car_model: selectedCar.CarModel,
          car_year: Number(year),
        }),
      });

      const result = await response.json().catch(() => null);
      if (!response.ok || result?.status !== 200) {
        throw new Error(
          result?.message || `Could not save the review (HTTP ${response.status}).`
        );
      }

      window.location.assign(`/dealer/${id}`);
    } catch (error) {
      setError(error.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div>
      <Header />
      <main style={{ margin: "5%" }}>
        <h1 style={{ color: "darkblue" }}>{dealer?.full_name || "Post Review"}</h1>
        {error && <p role="alert">{error}</p>}

        <form onSubmit={postReview}>
          <label htmlFor="review">Review</label>
          <div>
            <textarea
              id="review"
              cols="50"
              rows="7"
              value={review}
              onChange={(event) => setReview(event.target.value)}
              required
            />
          </div>

          <div className="input_field">
            <label htmlFor="purchase-date">Purchase Date</label>
            <input
              id="purchase-date"
              type="date"
              value={date}
              onChange={(event) => setDate(event.target.value)}
              required
            />
          </div>

          <div className="input_field">
            <label htmlFor="cars">Car Make and Model</label>
            <select
              id="cars"
              value={modelId}
              onChange={(event) => setModelId(event.target.value)}
              required
            >
              <option value="" disabled>Choose Car Make and Model</option>
              {carModels.map((car) => (
                <option key={car.id} value={car.id}>
                  {car.CarMake} {car.CarModel} ({car.year})
                </option>
              ))}
            </select>
          </div>

          <div className="input_field">
            <label htmlFor="car-year">Car Year</label>
            <input
              id="car-year"
              type="number"
              min="1886"
              value={year}
              onChange={(event) => setYear(event.target.value)}
              required
            />
          </div>

          <button className="postreview" type="submit" disabled={saving || !dealer}>
            {saving ? "Posting…" : "Post Review"}
          </button>
        </form>
      </main>
    </div>
  );
}