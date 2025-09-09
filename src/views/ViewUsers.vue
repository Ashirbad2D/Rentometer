<template>
  <div class="page-container">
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

    <div class="table-container">
      <h2 style="margin: 20px 0">User Management</h2>
      <div class="table-wrapper">
        <table class="property-table">
          <thead>
            <tr>
              <th>SL No.</th>
              <th>User ID</th>
              <th>Name</th>
              <th>Email</th>
              <th>Password</th>
              <th>Properties Listed</th>
              <th>Avg. Rating</th>
              <th>Bookmarks</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="users.length === 0">
              <td colspan="9">No user data to display.</td>
            </tr>
            <tr v-for="user in users" :key="user.user_id">
              <td>{{ user.sl_no }}</td>
              <td>{{ user.user_id }}</td>
              <td>{{ user.username }}</td>
              <td>{{ user.email }}</td>
              <td>{{ user.password }}</td>
              <td>{{ user.properties_listed }}</td>
              <td>{{ user.average_rating }}</td>
              <td>{{ user.bookmarks_count }}</td>
              <td>
                <button class="edit-btn" @click="editUser(user)">
                  ✏️ Edit
                </button>
                <button class="delete-btn" @click="deleteUser(user.user_id)">
                  🗑️ Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Edit User Modal -->
    <div v-if="showEditModal" class="modal-overlay">
      <div class="modal-content">
        <h2>Edit User ID: {{ editingUser.id }}</h2>
        <div class="edit-form">
          <div class="form-item">
            <label>Username</label>
            <input type="text" v-model="editingUser.name" />
          </div>
          <div class="form-item">
            <label>Email Address</label>
            <input type="email" v-model="editingUser.email" />
          </div>
          <div class="form-item">
            <label>Password</label>
            <input type="text" v-model="editingUser.password" />
          </div>
        </div>
        <div class="filter-btn-row">
          <button class="apply-btn" @click="updateUser">Update User</button>
          <button class="toggle-btn" @click="showEditModal = false">
            Cancel
          </button>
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
  name: "ViewUsers",
  data() {
    return {
      users: [],
      showEditModal: false,
      editingUser: {},
    };
  },
  mounted() {
    this.fetchUsers();
  },
  methods: {
    async fetchUsers() {
      try {
        const res = await fetch("http://localhost:5000/ViewUsers", {
          credentials: "include",
        });
        const data = await res.json();
        if (Array.isArray(data)) {
          this.users = data;
        } else {
          alert(`Could not load users: ${data.message || "Unknown error"}`);
          this.users = [];
        }
      } catch (err) {
        console.error("Fetch error:", err);
        alert("An error occurred while fetching users.");
      }
    },
    editUser(user) {
      this.editingUser = {
        id: user.user_id,
        name: user.username,
        email: user.email,
        password: user.password,
      };
      this.showEditModal = true;
    },
    async updateUser() {
      if (!this.editingUser.id) return;

      // --- FRONTEND VALIDATION ---
      const name = this.editingUser.name.trim();
      const email = this.editingUser.email.trim();
      const password = this.editingUser.password.trim();

      if (!name) {
        alert("Username cannot be blank.");
        return; // Stop the function
      }

      if (!email) {
        alert("Email cannot be blank.");
        return; // Stop the function
      }

      // UPDATED: Looser regex for email format validation
      const emailRegex = /^[^\s@]+@[^\s@]+$/;
      if (!emailRegex.test(email)) {
        alert(
          "Invalid email format. An email must be in the format 'name@domain'."
        );
        return; // Stop the function
      }

      if (!password) {
        alert("Password cannot be blank.");
        return; // Stop the function
      }
      // --- END OF VALIDATION ---

      try {
        const res = await fetch(
          `http://localhost:5000/edit-user/${this.editingUser.id}`,
          {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            credentials: "include",
            body: JSON.stringify({
              name: name, // Send the trimmed version
              email: email, // Send the trimmed version
              password: password, // Send the trimmed version
            }),
          }
        );
        const data = await res.json();
        if (data.success) {
          alert("✅ User updated successfully!");
          this.showEditModal = false;
          this.fetchUsers(); // Refresh the list
        } else {
          alert(`❌ Failed to update user: ${data.message}`);
        }
      } catch (err) {
        console.error("Update error:", err);
        alert("An error occurred while updating the user.");
      }
    },
    async deleteUser(id) {
      if (
        !confirm(
          `Are you sure you want to delete user ID ${id}? This will also delete all their listed properties and cannot be undone.`
        )
      ) {
        return;
      }
      try {
        // CORRECTED: The URL was fixed here.
        const res = await fetch(`http://localhost:5000/delete-user/${id}`, {
          method: "DELETE",
          credentials: "include",
        });
        const data = await res.json();
        if (data.success) {
          alert("🗑️ User deleted successfully");
          this.users = this.users.filter((u) => u.user_id !== id);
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
/* Your existing styles are perfect and do not need changes. */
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
  max-width: 200px; /* Helps with long password hash */
  overflow: hidden;
  text-overflow: ellipsis;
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
  margin-top: 20px;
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
  width: 90%;
  max-width: 500px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}
.modal-content h2 {
  margin-top: 0;
  color: #2c3e50;
}
.edit-form {
  display: flex;
  flex-direction: column;
  gap: 15px;
}
.form-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.form-item label {
  font-weight: 600;
  color: #333;
}
.form-item input {
  width: 100%;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}
.form-item small {
  font-size: 0.8rem;
  color: #666;
}
.filter-btn-row {
  display: flex;
  justify-content: flex-end;
  margin-top: 25px;
  gap: 10px;
}
.apply-btn,
.toggle-btn {
  padding: 10px 20px;
  font-weight: bold;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.3s;
}
.apply-btn {
  background-color: #42b983;
  color: #fff;
}
.apply-btn:hover {
  background-color: #2c3e50;
}
.toggle-btn {
  background-color: #e74c3c;
  color: #fff;
}
.toggle-btn:hover {
  background-color: #c0392b;
}
</style>
