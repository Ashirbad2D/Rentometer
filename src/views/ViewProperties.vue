<template>
  <div class="dashboard-container">
    <!-- Navbar -->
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

    <!-- Filter Section -->
    <div class="filter-section">
      <h2>Filter Properties</h2>
      <div class="filters-wrapper">
        <div class="filters-grid">
          <div class="filter-item">
            <label>Min Price</label>
            <input type="number" v-model.number="filters.minPrice" />
          </div>
          <div class="filter-item">
            <label>Max Price</label>
            <input type="number" v-model.number="filters.maxPrice" />
          </div>
          <div class="filter-item">
            <label>Bedrooms</label>
            <input type="number" v-model.number="filters.bedrooms" />
          </div>
          <div class="filter-item">
            <label>Bathrooms</label>
            <input type="number" v-model.number="filters.bathrooms" />
          </div>

          <!-- Advanced Filters -->
          <template v-if="showAdvanced">
            <div class="filter-item">
              <label>Floors</label>
              <input type="number" v-model.number="filters.floors" />
            </div>
            <div class="filter-item">
              <label>Schools</label>
              <input type="number" v-model.number="filters.school" />
            </div>
            <div class="filter-item">
              <label>Airport Distance (km)</label>
              <input type="number" v-model.number="filters.airportDistance" />
            </div>
            <div class="filter-item">
              <label>House Area (sqft)</label>
              <input type="number" v-model.number="filters.areaHouse" />
            </div>
            <div class="filter-item">
              <label>Basement Area</label>
              <input type="number" v-model.number="filters.basementArea" />
            </div>
            <div class="filter-item">
              <label>Waterfront</label>
              <select v-model.number="filters.waterfront">
                <option :value="null">Any</option>
                <option :value="1">Yes</option>
                <option :value="0">No</option>
              </select>
            </div>
            <div class="filter-item">
              <label>Minimum Views</label>
              <input type="number" v-model.number="filters.views" />
            </div>
            <div class="filter-item">
              <label>Condition</label>
              <input type="number" v-model.number="filters.condition" />
            </div>
            <div class="filter-item">
              <label>House age</label>
              <input type="number" v-model.number="filters.houseAge" />
            </div>
            <div class="filter-item">
              <label>Region</label>
              <select v-model="filters.region">
                <option :value="null">Any</option>
                <option>Central-Central</option>
                <option>North-Central</option>
                <option>North-West</option>
                <option>Central-West</option>
                <option>Central-East</option>
                <option>South-Central</option>
                <option>North-East</option>
                <option>South-East</option>
                <option>South-West</option>
              </select>
            </div>
            <div class="filter-item">
              <label>Top N Results</label>
              <select v-model.number="filters.topN">
                <option :value="5">Top 5</option>
                <option :value="10">Top 10</option>
                <option :value="20">Top 20</option>
              </select>
            </div>
          </template>
        </div>
        <!-- Button Row -->
        <div class="filter-btn-row">
          <button class="toggle-btn" @click="showAdvanced = !showAdvanced">
            {{ showAdvanced ? "Hide More Filters" : "Show More Filters" }}
          </button>
          <button class="apply-btn" @click="fetchProperties">
            Apply Filters
          </button>
        </div>
      </div>
    </div>

    <!-- Property List as Table -->
    <table class="property-table">
      <thead>
        <tr>
          <th>SL No.</th>
          <th>Bedrooms</th>
          <th>Bathrooms</th>
          <th>Living Area</th>
          <th>Floors</th>
          <th>Condition</th>
          <th>Schools</th>
          <th>Airport(KM)</th>
          <th>Region</th>

          <th>Price</th>
          <th>Rating</th>
          <th>Bookmark</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(prop, index) in properties" :key="prop.id">
          <td>{{ index + 1 }}</td>
          <td>{{ prop.bedrooms }}</td>
          <td>{{ prop.bathrooms }}</td>
          <td>{{ prop.living_area }} sqft</td>
          <td>{{ prop.floors }}</td>
          <td>{{ prop.condition }}</td>
          <td>{{ prop.nearby_schools }}</td>
          <td>{{ prop.distance_airport }} KM</td>
          <td>{{ prop.region }}</td>

          <td>{{ prop.price }}</td>

          <td>{{ prop.rating.toFixed(1) }}/100</td>
          <td>
            <button @click="toggleBookmark(prop.id)">
              <span v-if="bookmarkedIds.includes(prop.id)">🔖</span>
              <span v-else>📑</span>
            </button>
          </td>
        </tr>
      </tbody>
    </table>
    <!-- Footer -->
    <footer class="footer-bar">
      <p>&copy; 2025 <strong>RentOMeter</strong>. All rights reserved.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: "ViewProperties",
  data() {
    return {
      showAdvanced: false,
      filters: {
        minPrice: null,
        maxPrice: null,
        school: null,
        airportDistance: null,
        bedrooms: null,
        bathrooms: null,
        floors: null,
        areaHouse: null,
        basementArea: null,
        waterfront: null,
        views: null,
        condition: null,
        houseAge: null,
        region: null,
      },
      properties: [],
      bookmarkedIds: [], // stores bookmarked property IDs for current user
    };
  },
  methods: {
    async fetchProperties() {
      try {
        const userId = localStorage.getItem("user_id");
        if (userId) {
          await this.fetchBookmarks(); // ✅ make sure bookmarkedIds is ready first
        }

        const res = await fetch("http://localhost:5000/filter-properties", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(this.filters),
        });

        const data = await res.json();
        if (data.success) {
          this.properties = data.properties;
        } else {
          this.properties = [];
        }
      } catch (err) {
        console.error("Error fetching properties:", err);
      }
    },

    async toggleBookmark(propertyId) {
      const userId = localStorage.getItem("user_id");
      if (!userId) {
        alert("You must be logged in to bookmark properties.");
        return;
      }

      const isBookmarked = this.bookmarkedIds.includes(propertyId);
      try {
        const res = await fetch("http://localhost:5000/bookmark-property", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            property_id: propertyId,
            action: isBookmarked ? "remove" : "add",
            user_id: parseInt(userId),
          }),
        });

        const data = await res.json();
        if (data.success) {
          if (isBookmarked) {
            this.bookmarkedIds = this.bookmarkedIds.filter(
              (id) => id !== propertyId
            );
          } else {
            this.bookmarkedIds.push(propertyId);
          }
        }
      } catch (err) {
        console.error("Error toggling bookmark:", err);
      }
    },

    async fetchBookmarks() {
      const userId = localStorage.getItem("user_id");
      if (!userId) return;
      try {
        const res = await fetch(
          `http://localhost:5000/user-bookmarks/${userId}`
        );
        const data = await res.json();
        if (data.success) {
          this.bookmarkedIds = data.bookmarks;
        }
      } catch (err) {
        console.error("Error fetching bookmarks:", err);
      }
    },
  },
};
</script>

<style scoped>
.dashboard-container {
  min-height: 100vh;
  background: linear-gradient(to bottom, #ffffff, #e3f2fd);
  padding: 10px 20px 20px;
  display: flex;
  flex-direction: column;
  font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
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
}
.nav-btn {
  cursor: pointer; /* 🔥 Add this */
}
.nav-btn:hover {
  background-color: #42b983;
  color: #fff;
}

.logo-link {
  display: flex;
  align-items: center;
}

.logo {
  height: 40px;
  width: auto;
  border-radius: 6px;
}

.filter-section {
  background: #ffffff;
  padding: 20px;
  border-radius: 10px;
  margin: 0 auto 20px;
  box-shadow: 0 6px 15px rgba(0, 0, 0, 0.08);
  width: 95%;
  max-width: 1200px;
}

.filters-wrapper {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.filters-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 20px 24px;
  padding: 0 12px;
}

.filter-item {
  padding: 0 4px;
}

.filter-item label {
  display: block;
  font-weight: 600;
  margin-bottom: 6px;
  color: #333;
}

.filter-item input,
.filter-item select {
  width: 100%;
  padding: 6px 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
  background: #f9f9f9;
  margin-bottom: 4px;
}

.filter-btn-row {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.apply-btn,
.toggle-btn {
  padding: 8px 16px;
  background-color: #42b983;
  color: #fff;
  font-weight: bold;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.3s;
}

.apply-btn:hover,
.toggle-btn:hover {
  background-color: #2c3e50;
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
}

.dash-card {
  background-color: #ffffff;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
}

.dash-card h3 {
  color: #2c3e50;
  margin-bottom: 10px;
}

.dash-card p {
  color: #555;
  font-size: 0.9rem;
}

.footer-bar {
  text-align: center;
  padding: 6px 0;
  background-color: #2c3e50;
  color: #bdc3c7;
  font-size: 0.85em;
  margin-top: auto;
  border-radius: 10px;
}

.property-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0 10px;
  margin-top: 2rem;
  font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
}

.property-table th {
  background-color: #f0f4f8;
  font-weight: 600;
  color: #333;
  padding: 12px;
  text-align: center;
  border-bottom: 2px solid #ddd;
}

.property-table td {
  background-color: #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  padding: 12px;
  text-align: center;
  vertical-align: middle;
  border-bottom: 1px solid #eee;
}

.property-table tbody tr:hover td {
  background-color: #f6faff;
  transition: background-color 0.2s ease-in-out;
}

.property-table th:first-child,
.property-table td:first-child {
  border-top-left-radius: 8px;
  border-bottom-left-radius: 8px;
}

.property-table th:last-child,
.property-table td:last-child {
  border-top-right-radius: 8px;
  border-bottom-right-radius: 8px;
}
.property-table thead th {
  position: sticky;
  top: 0;
  z-index: 10;
}
.property-table tbody tr:nth-child(even) td {
  background-color: #f9fbfc;
}
</style>
