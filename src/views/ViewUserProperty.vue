<template>
  <div class="page-container">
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
        <button @click="$router.push('/AdminDashboard')" class="nav-btn">
          Back to Dashboard
        </button>
        <router-link to="/login" class="nav-btn">Logout</router-link>
      </div>
    </nav>

    <!-- User Properties Table -->
    <div class="table-container">
      <h2 style="margin: 20px 0">Properties Listed by Users</h2>
      <div class="table-wrapper">
        <table class="property-table">
          <thead>
            <tr>
              <th>SL No.</th>
              <th>Lister ID</th>
              <th>Property ID</th>
              <th>Region</th>
              <th>Bedrooms</th>
              <th>Floors</th>
              <th>Area (sq.ft)</th>
              <th>Price</th>
              <th>Predicted Price</th>
              <th>Feature Score</th>
              <th>Price Score</th>
              <th>Raw Rating</th>
              <th>Final Rating</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="properties.length === 0">
              <td colspan="14">No user properties to display.</td>
            </tr>
            <tr v-for="(prop, index) in properties" :key="prop.id">
              <td>{{ index + 1 }}</td>
              <td>{{ prop.user_id }}</td>
              <td>{{ prop.id }}</td>
              <td>{{ prop.region }}</td>
              <td>{{ prop.bedrooms }}</td>
              <td>{{ prop.floors }}</td>
              <td>{{ prop.living_area }}</td>
              <td>${{ prop.price.toLocaleString() }}</td>
              <td>${{ prop.predicted_price.toLocaleString() }}</td>
              <td>{{ prop.feature_quality_score.toFixed(2) }}</td>
              <td>{{ prop.price_score.toFixed(2) }}</td>
              <td>{{ prop.raw_rating.toFixed(2) }}</td>
              <td>{{ prop.rating.toFixed(1) }}</td>
              <td>
                <button class="edit-btn" @click="editProperty(prop)">
                  ✏️ Edit
                </button>
                <button class="delete-btn" @click="deleteProperty(prop.id)">
                  🗑️ Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Edit Property Modal (Copied from ListProperties.vue) -->
    <div v-if="showEditModal" class="modal-overlay">
      <div class="modal-content">
        <h2>Edit Property ID: {{ editingProp.id }}</h2>
        <div class="filters-grid">
          <!-- All the fields from your ListProperties edit modal -->
          <div class="filter-item">
            <label>Bedrooms</label>
            <select v-model="editingProp.bedrooms">
              <option v-for="n in 5" :key="n" :value="n">{{ n }}</option>
            </select>
          </div>
          <div class="filter-item">
            <label>Bathrooms</label>
            <select v-model="editingProp.bathrooms">
              <option v-for="n in 12" :key="n" :value="0.5 + 0.25 * n">
                {{ (0.5 + 0.25 * n).toFixed(2) }}
              </option>
            </select>
          </div>
          <div class="filter-item">
            <label>Floors</label>
            <select v-model="editingProp.floors">
              <option v-for="n in 6" :key="n" :value="1 + 0.5 * (n - 1)">
                {{ (1 + 0.5 * (n - 1)).toFixed(1) }}
              </option>
            </select>
          </div>
          <div class="filter-item">
            <label>Waterfront</label>
            <select v-model="editingProp.waterfront">
              <option :value="1">Yes</option>
              <option :value="0">No</option>
            </select>
          </div>
          <div class="filter-item">
            <label>Views</label>
            <select v-model="editingProp.views">
              <option v-for="n in 5" :key="n" :value="n - 1">
                {{ n - 1 }}
              </option>
            </select>
          </div>
          <div class="filter-item">
            <label>Condition</label>
            <select v-model="editingProp.condition">
              <option v-for="n in 4" :key="n" :value="n + 1">
                {{ n + 1 }}
              </option>
            </select>
          </div>
          <div class="filter-item">
            <label>Grade</label>
            <select v-model="editingProp.grade">
              <option v-for="n in 4" :key="n" :value="n + 5">
                {{ n + 5 }}
              </option>
            </select>
          </div>
          <div class="filter-item">
            <label>Region</label>
            <select v-model="editingProp.region">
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
            <label>Living Area</label>
            <input type="number" v-model.number="editingProp.living_area" />
          </div>
          <div class="filter-item">
            <label>Lot Area</label>
            <input type="number" v-model.number="editingProp.lot_area" />
          </div>
          <div class="filter-item">
            <label>Basement Area</label>
            <input type="number" v-model.number="editingProp.basement_area" />
          </div>
          <div class="filter-item">
            <label>Area of House</label>
            <input type="number" v-model.number="editingProp.area_house" />
          </div>
          <div class="filter-item">
            <label>House Age</label>
            <input type="number" v-model.number="editingProp.house_age" />
          </div>
          <div class="filter-item">
            <label>Renovation Year</label>
            <input type="number" v-model.number="editingProp.renovation_year" />
          </div>
          <div class="filter-item">
            <label>Living Area (Renov)</label>
            <input
              type="number"
              v-model.number="editingProp.living_area_renov"
            />
          </div>
          <div class="filter-item">
            <label>Lot Area (Renov)</label>
            <input type="number" v-model.number="editingProp.lot_area_renov" />
          </div>
          <div class="filter-item">
            <label>Nearby Schools</label>
            <input type="number" v-model.number="editingProp.nearby_schools" />
          </div>
          <div class="filter-item">
            <label>Airport Distance</label>
            <input
              type="number"
              v-model.number="editingProp.distance_airport"
            />
          </div>
          <div class="filter-item">
            <label>Price</label>
            <input type="number" v-model.number="editingProp.price" />
          </div>
        </div>
        <div class="filter-btn-row">
          <button class="apply-btn" @click="updateProperty">Update</button>
          <button class="toggle-btn" @click="showEditModal = false">
            Cancel
          </button>
        </div>
      </div>
    </div>

    <!-- Footer -->
    <footer class="footer-bar">
      <p>&copy; 2025 <strong>RentOMeter</strong>. All rights reserved.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: "ViewUserProperties",
  data() {
    return {
      properties: [],
      showEditModal: false,
      editingProp: {}, // Object to hold the property being edited
    };
  },
  mounted() {
    this.fetchUserProperties();
  },
  methods: {
    async fetchUserProperties() {
      try {
        const res = await fetch("http://localhost:5000/ViewUserProperties");
        const data = await res.json();
        if (data.success) {
          this.properties = data.properties;
        } else {
          console.error("Failed to fetch user properties:", data.message);
          alert("Could not load user properties.");
        }
      } catch (err) {
        console.error("Fetch error:", err);
        alert("An error occurred while fetching properties.");
      }
    },
    editProperty(prop) {
      this.editingProp = { ...prop };
      this.showEditModal = true;
    },
    async updateProperty() {
      if (!this.editingProp.id) return;
      try {
        const res = await fetch(
          `http://localhost:5000/edit-property/${this.editingProp.id}`,
          {
            method: "PUT",
            credentials: "include",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${localStorage.getItem("token")}`,
            },
            body: JSON.stringify(this.editingProp),
          }
        );
        const data = await res.json();
        if (data.success) {
          alert("✅ Property updated successfully!");
          this.showEditModal = false;
          this.fetchUserProperties(); // Refresh the property list
        } else {
          alert(`❌ Failed to update property: ${data.message}`);
        }
      } catch (err) {
        console.error("Update error:", err);
        alert("An error occurred while updating the property.");
      }
    },
    async deleteProperty(id) {
      if (
        !confirm(
          "Are you sure you want to delete this property? This action cannot be undone."
        )
      )
        return;
      try {
        const res = await fetch(`http://localhost:5000/delete-property/${id}`, {
          method: "DELETE",
          credentials: "include",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${localStorage.getItem("token")}`,
          },
        });
        const data = await res.json();
        if (data.success) {
          alert("🗑️ Property deleted successfully");
          this.fetchUserProperties(); // Refresh the list
        } else {
          alert(`❌ Delete failed: ${data.message}`);
        }
      } catch (err) {
        console.error("Delete error:", err);
        alert(`❌ Delete failed: ${err.message}`);
      }
    },
  },
};
</script>

<style scoped>
/* All your previous styles remain the same and are correct */
.page-container {
  min-height: 100vh;
  background: linear-gradient(to bottom, #ffffff, #e3f2fd);
  padding: 10px 20px 20px;
  display: flex;
  flex-direction: column;
  font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
}
.table-container {
  background: #fff;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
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
.nav-right,
.nav-center,
.logo-link {
  display: flex;
  align-items: center;
}
.nav-left {
  justify-content: flex-start;
}
.nav-center {
  justify-content: center;
}
.nav-right {
  justify-content: flex-end;
  gap: 12px;
}
.brand {
  font-size: 1.4em;
  font-weight: bold;
  color: #42b983;
}
.logo {
  height: 40px;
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
  cursor: pointer;
}
.nav-btn:hover {
  background-color: #42b983;
  color: #fff;
}
/* ADDED: Wrapper for horizontal scrolling on smaller screens */
.table-wrapper {
  overflow-x: auto;
}
.property-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 20px;
  white-space: nowrap;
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
  padding: 12px;
  text-align: center;
  border-bottom: 1px solid #eee;
}
.property-table tbody tr:hover td {
  background-color: #f6faff;
}
.edit-btn,
.delete-btn {
  padding: 6px 12px;
  margin: 2px;
  border: none;
  border-radius: 5px;
  font-weight: bold;
  cursor: pointer;
  color: white;
}
.edit-btn {
  background-color: #f39c12;
}
.delete-btn {
  background-color: #e74c3c;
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
/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}
.modal-content {
  background-color: white;
  padding: 30px;
  border-radius: 12px;
  max-width: 900px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}
.modal-content h2 {
  margin-top: 0;
  color: #2c3e50;
}
.filters-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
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
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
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
  padding: 10px 20px;
  background-color: #42b983;
  color: #fff;
  font-weight: bold;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.3s;
}
.apply-btn:hover {
  background-color: #2c3e50;
}
.toggle-btn {
  padding: 10px 20px;
  background-color: #e74c3c;
  color: #fff;
  font-weight: bold;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.3s;
}
.toggle-btn:hover {
  background-color: #c0392b;
}
</style>
