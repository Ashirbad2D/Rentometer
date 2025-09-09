<template>
  <div class="dashboard-container">
    <nav class="top-nav">
      <div class="nav-left">
        <router-link to="/" class="logo-link">
          <img src="../assets/HouseLogo.png" alt="Home" class="logo" />
        </router-link>
      </div>
      <div class="nav-center">
        <div class="brand">RentOMeter</div>
      </div>
      <div class="nav-right">
        <button @click="$router.go(-1)" class="nav-btn">Back</button>
        <router-link to="/login" class="nav-btn">Logout</router-link>
      </div>
    </nav>

    <div class="main-content">
      <div class="prediction-form-section">
        <h2>🔬 Test Your Listing Price</h2>
        <p>
          Fill in the property details and your desired price to see the
          predicted value and calculated rating.
        </p>

        <div class="filters-grid">
          <div class="filter-item">
            <label>Bedrooms</label>
            <select v-model.number="propertyDetails.bedrooms">
              <option disabled value="">Select</option>
              <option v-for="n in 5" :key="n" :value="n">{{ n }}</option>
            </select>
          </div>

          <div class="filter-item">
            <label>Bathrooms</label>
            <select v-model.number="propertyDetails.bathrooms">
              <option disabled value="">Select</option>
              <option v-for="n in 12" :key="n" :value="0.5 + 0.25 * n">
                {{ (0.5 + 0.25 * n).toFixed(2) }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Floors</label>
            <select v-model.number="propertyDetails.floors">
              <option disabled value="">Select</option>
              <option v-for="n in 6" :key="n" :value="1 + 0.5 * (n - 1)">
                {{ (1 + 0.5 * (n - 1)).toFixed(1) }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Waterfront</label>
            <select v-model.number="propertyDetails.waterfront">
              <option disabled value="">Select</option>
              <option :value="1">Yes</option>
              <option :value="0">No</option>
            </select>
          </div>

          <div class="filter-item">
            <label>Views</label>
            <select v-model.number="propertyDetails.views">
              <option disabled value="">Select</option>
              <option v-for="n in 5" :key="n" :value="n - 1">
                {{ n - 1 }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Condition</label>
            <select v-model.number="propertyDetails.condition">
              <option disabled value="">Select</option>
              <option v-for="n in 4" :key="n" :value="n + 1">
                {{ n + 1 }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Grade</label>
            <select v-model.number="propertyDetails.grade">
              <option disabled value="">Select</option>
              <option v-for="n in 4" :key="n" :value="n + 5">
                {{ n + 5 }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Region</label>
            <select v-model="propertyDetails.region">
              <option disabled value="">Select</option>
              <option>North-East</option>
              <option>North-West</option>
              <option>North-Central</option>
              <option>South-Central</option>
              <option>South-East</option>
              <option>South-West</option>
              <option>Central-West</option>
              <option>Central</option>
            </select>
          </div>

          <div class="filter-item">
            <label>Living Area (Sq.ft)</label>
            <input
              type="number"
              placeholder="e.g., 1800"
              v-model.number="propertyDetails.living_area"
            />
          </div>
          <div class="filter-item">
            <label>Lot Area (Sq.ft)</label>
            <input
              type="number"
              placeholder="e.g., 5000"
              v-model.number="propertyDetails.lot_area"
            />
          </div>
          <div class="filter-item">
            <label>Basement Area (Sq.ft)</label>
            <input
              type="number"
              placeholder="e.g., 700"
              v-model.number="propertyDetails.basement_area"
            />
          </div>

          <div class="filter-item">
            <label>Area of House (no basement)</label>
            <input
              type="number"
              placeholder="e.g., 1100"
              v-model.number="propertyDetails.area_house"
            />
          </div>
          <div class="filter-item">
            <label>Living Area After Renovation</label>
            <input
              type="number"
              placeholder="e.g., 1800"
              v-model.number="propertyDetails.living_area_renov"
            />
          </div>
          <div class="filter-item">
            <label>Lot Area After Renovation</label>
            <input
              type="number"
              placeholder="e.g., 5000"
              v-model.number="propertyDetails.lot_area_renov"
            />
          </div>
          <div class="filter-item">
            <label>House Age (Years)</label>
            <input
              type="number"
              placeholder="e.g., 15"
              v-model.number="propertyDetails.house_age"
            />
          </div>
          <div class="filter-item">
            <label>Renovation Year</label>
            <input
              type="number"
              placeholder="e.g., 2005 (0 if none)"
              v-model.number="propertyDetails.renovation_year"
            />
          </div>
          <div class="filter-item">
            <label>Nearby Schools</label>
            <input
              type="number"
              placeholder="e.g., 3"
              v-model.number="propertyDetails.nearby_schools"
            />
          </div>
          <div class="filter-item">
            <label>Airport Distance (KM)</label>
            <input
              type="number"
              placeholder="e.g., 12"
              v-model.number="propertyDetails.distance_airport"
            />
          </div>

          <div class="filter-item price-input">
            <label>Your Desired Price ($)</label>
            <input
              type="number"
              placeholder="e.g., 2500"
              v-model.number="propertyDetails.price"
            />
          </div>
        </div>

        <div class="filter-btn-row">
          <button class="apply-btn" @click="predictRent" :disabled="loading">
            {{ loading ? "Calculating..." : "📊 Analyze My Listing" }}
          </button>
        </div>
      </div>

      <div v-if="error" class="result-section error-display">
        <h3>Error</h3>
        <p>{{ error }}</p>
      </div>

      <div v-if="analysisResult" class="result-section">
        <h3>🎉 Listing Analysis</h3>
        <p class="result-summary">
          Based on an asking price of
          <strong>${{ propertyDetails.price.toLocaleString() }}</strong
          >.
        </p>
        <div class="result-display">
          <div class="result-item">
            <span>Model Predicted Price</span>
            <strong class="price"
              >${{ analysisResult.predicted_price.toLocaleString() }}</strong
            >
          </div>
          <div class="result-item">
            <span>Calculated Listing Rating</span>
            <strong class="rating"
              >{{ analysisResult.rating.toFixed(1) }} / 100</strong
            >
          </div>
        </div>
        <div class="filter-btn-row">
          <button class="toggle-btn" @click="resetForm">Analyze Another</button>
        </div>
      </div>
    </div>

    <footer class="footer-bar">
      <p>&copy; 2025 <strong>RentOMeter</strong>. All rights reserved.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: "PredictRent",
  data() {
    return {
      loading: false,
      error: null,
      propertyDetails: {
        bedrooms: null,
        bathrooms: null,
        living_area: null,
        lot_area: null,
        floors: null,
        waterfront: null,
        views: null,
        condition: null,
        grade: null,
        // CORRECTED: Added missing properties
        area_house: null,
        living_area_renov: null,
        lot_area_renov: null,
        // End of Correction
        basement_area: null,
        renovation_year: null,
        nearby_schools: null,
        distance_airport: null,
        region: null,
        house_age: null,
        price: null,
      },
      analysisResult: null,
    };
  },
  methods: {
    async predictRent() {
      // Validation now includes all fields
      for (const key in this.propertyDetails) {
        if (
          this.propertyDetails[key] === null ||
          this.propertyDetails[key] === ""
        ) {
          alert(`Please fill out the '${key.replace(/_/g, " ")}' field.`);
          return;
        }
      }

      this.loading = true;
      this.error = null;
      this.analysisResult = null;

      try {
        const res = await fetch("http://localhost:5000/predict", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(this.propertyDetails),
        });

        const data = await res.json();

        if (res.ok && data.success) {
          this.analysisResult = data;
        } else {
          this.error = data.message || "Failed to get analysis.";
        }
      } catch (err) {
        console.error("Analysis error:", err);
        this.error = "An unexpected error occurred. Please check the console.";
      } finally {
        this.loading = false;
      }
    },
    resetForm() {
      this.analysisResult = null;
      this.error = null;
      Object.keys(this.propertyDetails).forEach((key) => {
        this.propertyDetails[key] = null;
      });
    },
  },
};
</script>

<style scoped>
/* All previous styles remain the same and are correct. */
.dashboard-container {
  min-height: 100vh;
  background: linear-gradient(to bottom, #ffffff, #e3f2fd);
  padding: 10px 20px 20px;
  display: flex;
  flex-direction: column;
  font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
}
.main-content {
  flex-grow: 1;
}
.top-nav {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  background-color: #2c3e50;
  padding: 6px 16px;
  border-radius: 10px;
  margin-bottom: 20px;
}
.nav-left,
.nav-right {
  display: flex;
  align-items: center;
}
.nav-left {
  justify-content: flex-start;
}
.nav-right {
  justify-content: flex-end;
  gap: 12px;
}
.nav-center {
  text-align: center;
}
.brand {
  font-size: 1.4em;
  font-weight: bold;
  color: #42b983;
}
.nav-btn {
  text-decoration: none;
  color: white;
  font-weight: bold;
  padding: 6px 12px;
  border: 2px solid #42b983;
  border-radius: 6px;
  background-color: transparent;
  transition: all 0.3s ease;
  font-size: 0.95rem;
  cursor: pointer;
}
.nav-btn:hover {
  background-color: #42b983;
  color: #fff;
}
.logo {
  height: 40px;
  width: auto;
  border-radius: 6px;
}
.prediction-form-section {
  background: #ffffff;
  padding: 25px 30px;
  border-radius: 12px;
  margin: 0 auto 20px;
  box-shadow: 0 6px 15px rgba(0, 0, 0, 0.08);
  width: 95%;
  max-width: 1200px;
}
.prediction-form-section h2 {
  margin-top: 0;
  color: #2c3e50;
}
.prediction-form-section p {
  color: #555;
  margin-bottom: 25px;
}
.filters-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 20px;
}
.filter-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.filter-item label {
  font-weight: 600;
  color: #333;
}
.filter-item input,
.filter-item select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ccc;
  border-radius: 6px;
  background: #f9f9f9;
  font-size: 14px;
  box-sizing: border-box;
}
.filter-btn-row {
  display: flex;
  justify-content: flex-end;
  margin-top: 25px;
  gap: 10px;
}
.apply-btn {
  padding: 12px 25px;
  background-color: #42b983;
  color: #fff;
  font-weight: bold;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.3s;
  font-size: 1rem;
}
.apply-btn:disabled {
  background-color: #95a5a6;
  cursor: not-allowed;
}
.apply-btn:hover:not(:disabled) {
  background-color: #2c3e50;
}
.toggle-btn {
  padding: 10px 20px;
  background-color: #3498db;
  color: #fff;
  font-weight: bold;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.3s;
}
.toggle-btn:hover {
  background-color: #2980b9;
}
.footer-bar {
  text-align: center;
  padding: 10px 0;
  background-color: #2c3e50;
  color: #bdc3c7;
  font-size: 0.85em;
  margin-top: auto;
  border-radius: 10px;
}
/* Result Section Styles */
.result-section {
  background: #ffffff;
  padding: 25px 30px;
  border-radius: 12px;
  margin: 30px auto;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
  width: 95%;
  max-width: 800px;
  border-left: 5px solid #42b983;
}
.result-section.error-display {
  border-left-color: #e74c3c;
  color: #e74c3c;
}
.result-section h3 {
  margin-top: 0;
  color: #2c3e50;
  border-bottom: 2px solid #f0f4f8;
  padding-bottom: 10px;
  margin-bottom: 20px;
}
.result-display {
  display: flex;
  justify-content: space-around;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
}
.result-item {
  text-align: center;
}
.result-item span {
  display: block;
  color: #555;
  font-size: 1rem;
  margin-bottom: 8px;
}
.result-item .price {
  font-size: 2.5rem;
  color: #2c3e50;
  font-weight: 700;
}
.price-input input {
  border: 2px solid #42b983;
  font-weight: bold;
}
.result-summary {
  text-align: center;
  margin-bottom: 25px;
  font-size: 1.1rem;
  color: #555;
}
.result-item .rating {
  font-size: 2.5rem;
  color: #2c3e50;
  font-weight: 700;
}
</style>
