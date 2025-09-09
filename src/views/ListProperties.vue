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

    <!-- Listed Properties Table -->
    <div>
      <h2 style="margin: 20px 0">My Listed Properties</h2>
      <table class="property-table">
        <thead>
          <tr>
            <th>SL No.</th>
            <th>Bedrooms</th>
            <th>Bathrooms</th>
            <th>Living Area (Sq.ft)</th>
            <th>Floors</th>
            <th>Condition</th>
            <th>Schools</th>
            <th>Airport(KM)</th>
            <th>Region</th>
            <th>Price</th>
            <th>Rating</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(prop, index) in myProperties" :key="prop.id">
            <td>{{ index + 1 }}</td>
            <td>{{ prop.bedrooms }}</td>
            <td>{{ prop.bathrooms }}</td>
            <td>{{ prop.living_area }}</td>
            <td>{{ prop.floors }}</td>
            <td>{{ prop.condition }}</td>
            <td>{{ prop.nearby_schools }}</td>
            <td>{{ prop.distance_airport }}</td>
            <td>{{ prop.region }}</td>
            <td>{{ prop.price }}</td>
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

      <!-- Add Property Button -->
      <div style="text-align: right; margin-top: 20px">
        <button class="apply-btn" @click="showAddModal = true">
          ➕ Add Property
        </button>
      </div>
    </div>

    <!-- Add Property Modal -->
    <div v-if="showAddModal" class="modal-overlay">
      <div class="modal-content">
        <h2>Add New Property</h2>
        <div class="filters-grid">
          <!-- DROPDOWN FIELDS -->
          <div class="filter-item">
            <label>Bedrooms</label>
            <select v-model="newProp.bedrooms">
              <option disabled value="">Select</option>
              <option v-for="n in 5" :key="n" :value="n + 0">
                {{ n }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Bathrooms</label>
            <select v-model="newProp.bathrooms">
              <option disabled value="">Select</option>
              <option v-for="n in 12" :key="n" :value="0.5 + 0.25 * n">
                {{ (0.5 + 0.25 * n).toFixed(2) }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Floors</label>
            <select v-model="newProp.floors">
              <option disabled value="">Select</option>
              <option v-for="n in 6" :key="n" :value="1 + 0.5 * (n - 1)">
                {{ (1 + 0.5 * (n - 1)).toFixed(1) }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Waterfront</label>
            <select v-model="newProp.waterfront">
              <option disabled value="">Select</option>
              <option :value="1">Yes</option>
              <option :value="0">No</option>
            </select>
          </div>

          <div class="filter-item">
            <label>Views</label>
            <select v-model="newProp.views">
              <option disabled value="">Select</option>
              <option v-for="n in 5" :key="n" :value="n - 1">
                {{ n - 1 }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Condition</label>
            <select v-model="newProp.condition">
              <option disabled value="">Select</option>
              <option v-for="n in 4" :key="n" :value="n + 1">
                {{ n + 1 }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Grade</label>
            <select v-model="newProp.grade">
              <option disabled value="">Select</option>
              <option v-for="n in 4" :key="n" :value="n + 5">
                {{ n + 5 }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Region</label>
            <select v-model="newProp.region">
              <option disabled value="">Select</option>
              <option>North-East</option>
              <option>North-West</option>
              <option>North-Central</option>
              <option>South-East</option>
              <option>South-West</option>
              <option>South-Central</option>
              <option>Central-East</option>
              <option>Central-West</option>
              <option>Central-Central</option>
            </select>
          </div>

          <!-- TEXT / NUMBER FIELDS -->
          <div class="filter-item">
            <label>Living Area</label>
            <input type="number" v-model="newProp.living_area" />
          </div>
          <div class="filter-item">
            <label>Lot Area</label>
            <input type="number" v-model="newProp.lot_area" />
          </div>
          <div class="filter-item">
            <label>Basement Area</label>
            <input type="number" v-model="newProp.basement_area" />
          </div>
          <div class="filter-item">
            <label>Area of House </label>
            <input type="number" v-model="newProp.area_house" />
          </div>
          <div class="filter-item">
            <label>House Age </label>
            <input type="number" v-model="newProp.house_age" />
          </div>
          <div class="filter-item">
            <label>Renovation Year</label>
            <input type="number" v-model="newProp.renovation_year" />
          </div>
          <div class="filter-item">
            <label>Living Area(R)</label>
            <input type="number" v-model="newProp.living_area_renov" />
          </div>
          <div class="filter-item">
            <label>Lot Area(R)</label>
            <input type="number" v-model="newProp.lot_area_renov" />
          </div>
          <div class="filter-item">
            <label>Schools</label>
            <input type="number" v-model="newProp.nearby_schools" />
          </div>
          <div class="filter-item">
            <label>Airport</label>
            <input type="number" v-model="newProp.distance_airport" />
          </div>
          <div class="filter-item">
            <label>Price</label>
            <input type="number" v-model="newProp.price" />
          </div>
        </div>

        <!-- Modal Buttons -->
        <div class="filter-btn-row">
          <button class="apply-btn" @click="addProperty">Submit</button>
          <button class="toggle-btn" @click="showAddModal = false">
            Cancel
          </button>
        </div>
      </div>
    </div>

    <!-- Edit Property Modal -->
    <div v-if="showEditModal" class="modal-overlay">
      <div class="modal-content">
        <h2>Edit Property ID: {{ editingProp.id }}</h2>
        <div class="filters-grid">
          <!-- DROPDOWN FIELDS -->
          <div class="filter-item">
            <label>Bedrooms</label>
            <select v-model="editingProp.bedrooms">
              <option disabled value="">Select</option>
              <option v-for="n in 5" :key="n" :value="n + 0">
                {{ n }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Bathrooms</label>
            <select v-model="editingProp.bathrooms">
              <option disabled value="">Select</option>
              <option v-for="n in 12" :key="n" :value="0.5 + 0.25 * n">
                {{ (0.5 + 0.25 * n).toFixed(2) }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Floors</label>
            <select v-model="editingProp.floors">
              <option disabled value="">Select</option>
              <option v-for="n in 6" :key="n" :value="1 + 0.5 * (n - 1)">
                {{ (1 + 0.5 * (n - 1)).toFixed(1) }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Waterfront</label>
            <select v-model="editingProp.waterfront">
              <option disabled value="">Select</option>
              <option :value="1">Yes</option>
              <option :value="0">No</option>
            </select>
          </div>

          <div class="filter-item">
            <label>Views</label>
            <select v-model="editingProp.views">
              <option disabled value="">Select</option>
              <option v-for="n in 5" :key="n" :value="n - 1">
                {{ n - 1 }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Condition</label>
            <select v-model="editingProp.condition">
              <option disabled value="">Select</option>
              <option v-for="n in 4" :key="n" :value="n + 1">
                {{ n + 1 }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Grade</label>
            <select v-model="editingProp.grade">
              <option disabled value="">Select</option>
              <option v-for="n in 4" :key="n" :value="n + 5">
                {{ n + 5 }}
              </option>
            </select>
          </div>

          <div class="filter-item">
            <label>Region</label>
            <select v-model="editingProp.region">
              <option disabled value="">Select</option>
              <option>North-East</option>
              <option>North-West</option>
              <option>North-Central</option>
              <option>South-Central</option>
              <option>South-East</option>
              <option>South-West</option>
              <option>Central-West</option>
              <option>Central-West</option>
              <option>Central-Central</option>
            </select>
          </div>

          <!-- TEXT / NUMBER FIELDS -->
          <div class="filter-item">
            <label>Living Area</label>
            <input type="number" v-model="editingProp.living_area" />
          </div>
          <div class="filter-item">
            <label>Lot Area</label>
            <input type="number" v-model="editingProp.lot_area" />
          </div>
          <div class="filter-item">
            <label>Basement Area</label>
            <input type="number" v-model="editingProp.basement_area" />
          </div>
          <div class="filter-item">
            <label>Area of House </label>
            <input type="number" v-model="editingProp.area_house" />
          </div>
          <div class="filter-item">
            <label>House Age </label>
            <input type="number" v-model="editingProp.house_age" />
          </div>
          <div class="filter-item">
            <label>Renovation Year</label>
            <input type="number" v-model="editingProp.renovation_year" />
          </div>
          <div class="filter-item">
            <label>Living Area(R)</label>
            <input type="number" v-model="editingProp.living_area_renov" />
          </div>
          <div class="filter-item">
            <label>Lot Area(R)</label>
            <input type="number" v-model="editingProp.lot_area_renov" />
          </div>
          <div class="filter-item">
            <label>Schools</label>
            <input type="number" v-model="editingProp.nearby_schools" />
          </div>
          <div class="filter-item">
            <label>Airport</label>
            <input type="number" v-model="editingProp.distance_airport" />
          </div>
          <div class="filter-item">
            <label>Price</label>
            <input type="number" v-model="editingProp.price" />
          </div>
        </div>

        <!-- Modal Buttons -->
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
  name: "ListProperties",
  data() {
    return {
      showAddModal: false,
      showEditModal: false,
      newProp: {
        bedrooms: null,
        bathrooms: null,
        living_area: null,
        lot_area: null,
        floors: null,
        waterfront: null,
        views: null,
        condition: null,
        grade: null,
        area_house: null,
        basement_area: null,
        renovation_year: null,
        living_area_renov: null,
        lot_area_renov: null,
        nearby_schools: null,
        distance_airport: null,
        region: null,
        price: null,
        house_age: null,
      },
      editingProp: {
        id: null,
        bedrooms: null,
        bathrooms: null,
        living_area: null,
        lot_area: null,
        floors: null,
        waterfront: null,
        views: null,
        condition: null,
        grade: null,
        area_house: null,
        basement_area: null,
        renovation_year: null,
        living_area_renov: null,
        lot_area_renov: null,
        nearby_schools: null,
        distance_airport: null,
        region: null,
        price: null,
        house_age: null,
      },
      myProperties: [],
    };
  },
  mounted() {
    this.fetchMyProperties();
  },
  methods: {
    async addProperty() {
      const userId = localStorage.getItem("user_id");
      if (!userId) {
        alert("You must be logged in to add property.");
        return;
      }

      const payload = {
        ...this.newProp,
        user_id: parseInt(userId),
      };

      try {
        const res = await fetch("http://localhost:5000/add-property", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });

        const data = await res.json();
        if (data.success) {
          alert("✅ Property added!");
          this.showAddModal = false;
          this.resetNewProp();
          this.fetchMyProperties();
        } else {
          alert("❌ Failed to add property.");
        }
      } catch (err) {
        console.error("Add property error:", err);
      }
    },

    async fetchMyProperties() {
      const userId = localStorage.getItem("user_id");
      if (!userId) return;

      try {
        const res = await fetch(
          `http://localhost:5000/user-properties/${userId}`
        );
        const data = await res.json();
        if (data.success) {
          this.myProperties = data.properties;
        }
      } catch (err) {
        console.error("Fetch user properties error:", err);
      }
    },

    editProperty(prop) {
      this.editingProp = { ...prop };
      this.showEditModal = true;
    },

    async updateProperty() {
      try {
        const res = await fetch(
          `http://localhost:5000/edit-property/${this.editingProp.id}`,
          {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(this.editingProp),
          }
        );

        const data = await res.json();
        if (data.success) {
          alert("✅ Property updated successfully!");
          this.showEditModal = false;
          this.fetchMyProperties();
        } else {
          alert("❌ Failed to update property.");
        }
      } catch (err) {
        console.error("Update property error:", err);
      }
    },

    async deleteProperty(id) {
      if (!confirm("Are you sure you want to delete this property?")) return;

      try {
        const res = await fetch(`http://localhost:5000/delete-property/${id}`, {
          method: "DELETE",
          credentials: "include", // Important for session cookies
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${localStorage.getItem("token")}`, // If using JWT
          },
        });

        const data = await res.json();

        if (!res.ok) {
          throw new Error(data.message || "Failed to delete property");
        }

        if (data.success) {
          alert("🗑️ Property deleted successfully");
          this.fetchMyProperties(); // Refresh the list
        }
      } catch (err) {
        console.error("Delete error:", err);
        alert(`❌ Delete failed: ${err.message}`);
      }
    },
    resetNewProp() {
      this.newProp = {
        bedrooms: null,
        bathrooms: null,
        living_area: null,
        lot_area: null,
        floors: null,
        waterfront: null,
        views: null,
        condition: null,
        grade: null,
        area_house: null,
        basement_area: null,
        renovation_year: null,
        living_area_renov: null,
        lot_area_renov: null,
        nearby_schools: null,
        distance_airport: null,
        region: null,
        price: null,
        house_age: null,
      };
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
  cursor: pointer;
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
  padding: 8px 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
  background: #f9f9f9;
  font-size: 14px;
}

.filter-btn-row {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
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
  margin-left: 10px;
}

.toggle-btn:hover {
  background-color: #c0392b;
}

.property-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 20px;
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
  padding: 12px;
  text-align: center;
  vertical-align: middle;
  border-bottom: 1px solid #eee;
}

.property-table tbody tr:hover td {
  background-color: #f6faff;
  transition: background-color 0.2s ease-in-out;
}

.edit-btn,
.delete-btn {
  padding: 6px 12px;
  margin: 2px;
  border: none;
  border-radius: 5px;
  font-weight: bold;
  cursor: pointer;
}

.edit-btn {
  background-color: #f39c12;
  color: white;
}

.delete-btn {
  background-color: #e74c3c;
  color: white;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background-color: white;
  padding: 20px;
  border-radius: 8px;
  max-width: 900px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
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
</style>
