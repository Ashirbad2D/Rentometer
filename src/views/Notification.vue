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
        <button @click="handleLogout" class="nav-btn">Logout</button>
      </div>
    </nav>

    <div class="table-container">
      <h2 style="margin: 20px 0">All User Bookmarks</h2>
      <div class="table-wrapper">
        <table class="property-table">
          <thead>
            <tr>
              <th>SL No.</th>
              <th>User ID</th>
              <th>Username</th>
              <th>Property ID</th>
              <th>Property Rating</th>
              <th>Date Created</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="bookmarks.length === 0">
              <td colspan="7">No bookmarks to display.</td>
            </tr>
            <tr v-for="(bookmark, index) in bookmarks" :key="bookmark.id">
              <td>{{ index + 1 }}</td>
              <td>{{ bookmark.userId }}</td>
              <td>{{ bookmark.username }}</td>
              <td>{{ bookmark.propertyId }}</td>
              <td>{{ bookmark.rating.toFixed(2) }} ★</td>
              <td>{{ formatDate(bookmark.createdAt) }}</td>
              <td>
                <button class="notify-btn" @click="sendNotification(bookmark)">
                  ✉️ Notify
                </button>
                <button class="delete-btn" @click="deleteBookmark(bookmark.id)">
                  🗑️ Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="bulk-action-container">
        <button class="notify-all-btn" @click="sendAllNotifications">
          SEND NOTIFICATION TO ALL USERS
        </button>
      </div>
    </div>

    <footer class="footer-bar">
      <p>&copy; 2025 <strong>RentOMeter</strong>. All rights reserved.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: "NotificationPage",
  data() {
    return {
      bookmarks: [],
    };
  },
  mounted() {
    this.fetchAllBookmarks();
  },
  methods: {
    async fetchAllBookmarks() {
      try {
        const res = await fetch("http://localhost:5000/all-bookmarks", {
          credentials: "include",
        });
        const data = await res.json();
        if (Array.isArray(data)) {
          this.bookmarks = data;
        } else {
          alert(`Could not load bookmarks: ${data.message || "Unknown error"}`);
          this.bookmarks = [];
        }
      } catch (err) {
        console.error("Failed to fetch bookmarks:", err);
        alert("An error occurred while fetching bookmarks.");
      }
    },
    async sendNotification(bookmark) {
      if (
        !confirm(
          `This will send a detailed email reminder to "${bookmark.username}". Are you sure?`
        )
      ) {
        return;
      }

      try {
        const res = await fetch(
          `http://localhost:5000/send-notification/${bookmark.id}`,
          {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
          }
        );

        const data = await res.json();

        if (res.ok && data.success) {
          alert(`✅ ${data.message}`);
        } else {
          alert(`❌ Failed to send notification: ${data.message}`);
        }
      } catch (err) {
        console.error("Notification error:", err);
        alert("❌ An error occurred while trying to send the notification.");
      }
    },
    // In your NotificationPage.vue <script> methods object

    async handleLogout() {
      try {
        // 1. Tell the server to end the session ("cut the wristband")
        const res = await fetch("http://localhost:5000/logout", {
          method: "POST",
          credentials: "include",
        });

        const data = await res.json();
        if (res.ok && data.success) {
          console.log("Server logout successful.");
        }
      } catch (err) {
        console.error("Logout API call failed:", err);
      } finally {
        // 2. Clean up the browser's storage ("remove the name tag")

        localStorage.clear();

        // 3. Redirect the user to the login page
        this.$router.push("/login");
      }
    },
    async deleteBookmark(id) {
      if (!confirm(`Are you sure you want to delete bookmark ID ${id}?`)) {
        return;
      }
      try {
        const res = await fetch(`http://localhost:5000/delete-bookmark/${id}`, {
          method: "DELETE",
          credentials: "include",
        });

        const data = await res.json();

        if (data.success) {
          alert("🗑️ Bookmark deleted successfully");
          this.bookmarks = this.bookmarks.filter((b) => b.id !== id);
        } else {
          alert(`❌ Delete failed: ${data.message}`);
        }
      } catch (err) {
        console.error("Delete error:", err);
        alert(`❌ An error occurred during deletion: ${err.message}`);
      }
    },
    formatDate(dateString) {
      const options = {
        year: "numeric",
        month: "short",
        day: "numeric",
        hour: "numeric",
        minute: "2-digit",
      };
      return new Date(dateString).toLocaleDateString("en-US", options);
    },
    async sendAllNotifications() {
      if (
        !confirm(
          "This will send a summary email to EVERY user who has at least one bookmark. This could take a moment. Are you sure you want to proceed?"
        )
      ) {
        return;
      }

      try {
        alert(
          "🚀 Sending bulk notifications... Please wait for a confirmation."
        );

        const res = await fetch(
          "http://localhost:5000/send-all-notifications",
          {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
          }
        );

        const data = await res.json();

        if (res.ok && data.success) {
          alert(`✅ Success! ${data.message}`);
        } else {
          alert(`❌ Bulk notification failed: ${data.message}`);
        }
      } catch (err) {
        console.error("Bulk notification error:", err);
        alert("❌ A critical error occurred while sending bulk notifications.");
      }
    },
  },
};
</script>

<style scoped>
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
}
.property-table tbody tr:hover td {
  background-color: #f6faff;
}
.notify-btn,
.delete-btn {
  padding: 6px 12px;
  margin: 2px;
  border: none;
  border-radius: 5px;
  font-weight: bold;
  cursor: pointer;
  color: white;
  transition: all 0.2s ease-in-out;
}
.notify-btn {
  background-color: #3498db; /* Blue */
}
.notify-btn:hover {
  background-color: #2980b9; /* Darker Blue */
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}
.delete-btn {
  background-color: #e74c3c; /* Red */
}
.delete-btn:hover {
  background-color: #c0392b; /* Darker Red */
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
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
.bulk-action-container {
  display: flex;
  justify-content: center;
  margin-top: 2rem;
  padding: 1rem;
  border-top: 1px solid #eee;
}
.notify-all-btn {
  background-color: #42b983; /* Green */
  color: white;
  font-weight: bold;
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 1rem;
  transition: all 0.2s ease-in-out;
}
.notify-all-btn:hover {
  background-color: #2c8a63; /* Darker Green */
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.15);
}
</style>
