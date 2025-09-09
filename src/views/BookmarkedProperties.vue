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

    <!-- Bookmarked Properties Section -->
    <div class="filter-section">
      <h2>My Bookmarked Properties</h2>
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
            <th>Remove</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(prop, index) in bookmarkedProperties" :key="prop.id">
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
              <button @click="removeBookmark(prop.id)" class="remove-btn">
                🗑️
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Footer -->
    <footer class="footer-bar">
      <p>&copy; 2025 <strong>RentOMeter</strong>. All rights reserved.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: "BookmarkedProperties",
  data() {
    return {
      bookmarkedProperties: [],
    };
  },
  methods: {
    async fetchBookmarks() {
      const userId = localStorage.getItem("user_id");
      if (!userId) return;
      try {
        const res = await fetch(
          `http://localhost:5000/user-bookmarked-properties/${userId}`
        );
        const data = await res.json();
        if (data.success) {
          this.bookmarkedProperties = data.properties;
        }
      } catch (err) {
        console.error("Error fetching bookmarked properties:", err);
      }
    },
    async removeBookmark(propertyId) {
      const userId = localStorage.getItem("user_id");
      try {
        const res = await fetch("http://localhost:5000/bookmark-property", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            property_id: propertyId,
            user_id: parseInt(userId),
            action: "remove",
          }),
        });
        const data = await res.json();
        if (data.success) {
          this.bookmarkedProperties = this.bookmarkedProperties.filter(
            (p) => p.id !== propertyId
          );
        }
      } catch (err) {
        console.error("Error removing bookmark:", err);
      }
    },
  },
  mounted() {
    this.fetchBookmarks();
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

.remove-btn {
  background: transparent;
  border: none;
  font-size: 1.2rem;
  cursor: pointer;
}
</style>
