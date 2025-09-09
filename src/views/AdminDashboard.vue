<template>
  <div class="dashboard-container">
    <nav class="top-nav">
      <div class="nav-left">
        <router-link to="/" class="logo-link">
          <img src="../assets/HouseLogo.png" alt="Home" class="logo" />
        </router-link>
      </div>
      <div class="nav-center">
        <div class="brand">RentOMeter (Admin)</div>
      </div>
      <div class="nav-right">
        <router-link to="/" class="nav-btn">Home</router-link>
        <router-link to="/login" class="nav-btn">Logout</router-link>
      </div>
    </nav>

    <div class="welcome-section">
      <h2>Admin Dashboard</h2>
      <p>Manage listings, view user activity, and access platform analytics.</p>
    </div>

    <div class="card-grid">
      <div class="dash-card" @click="$router.push('/ViewUserProperties')">
        <h3>View User Properties</h3>
        <p>See all properties listed by regular users.</p>
      </div>

      <div class="dash-card" @click="$router.push('/view-properties')">
        <h3>View All Properties</h3>
        <p>Browse every property on the platform (including admin's).</p>
      </div>

      <div class="dash-card" @click="$router.push('/predict')">
        <h3>Predict Rent/Cost</h3>
        <p>Use ML tools to estimate property values.</p>
      </div>

      <div class="dash-card" @click="$router.push('/AnalyticsDashboard')">
        <h3>Analytics</h3>
        <p>Access platform usage charts and data.</p>
      </div>

      <div class="dash-card" @click="goToBookmarks">
        <h3>Saved Properties</h3>
        <p>Access properties you've bookmarked.</p>
      </div>

      <div class="dash-card" @click="$router.push('/ViewUsers')">
        <h3>View All Users</h3>
        <p>See all user data and activity metrics.</p>
      </div>

      <div class="dash-card" @click="$router.push('/notification')">
        <h3>Notifications</h3>
        <p>View system and user notifications.</p>
      </div>
    </div>

    <footer class="footer-bar">
      <p>&copy; 2025 <strong>RentOMeter</strong>. All rights reserved.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: "AdminDashboard",
  methods: {
    goToBookmarks() {
      const userId = localStorage.getItem("user_id");
      if (userId) {
        this.$router.push(`/bookmarks/${userId}`);
      } else {
        alert("You must be logged in to view bookmarks.");
      }
    },
  },
};
</script>

<style scoped>
/* Using the same styles as your previous Admin Dashboard */
.dashboard-container {
  min-height: 100vh;
  background: linear-gradient(to bottom, #ffffff, #e3f2fd);
  padding: 20px;
  font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
  display: flex;
  flex-direction: column;
}
.top-nav {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  background-color: #2c3e50;
  padding: 6px 16px;
  border-radius: 10px;
  margin-bottom: 30px;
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
.nav-btn:hover {
  background-color: #42b983;
  color: #fff;
  transform: scale(1.05);
}
.welcome-section {
  text-align: center;
  margin-bottom: 30px;
}
.welcome-section h2 {
  font-size: 2rem;
  color: #2c3e50;
}
.welcome-section p {
  color: #555;
  margin-top: 8px;
  font-size: 1rem;
}
.logo {
  height: 40px;
  width: auto;
  cursor: pointer;
  border-radius: 6px;
}
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 24px;
  padding: 0 20px;
}
.dash-card {
  background-color: #ffffff;
  border-radius: 16px;
  padding: 24px;
  text-align: center;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  min-height: 160px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  border-left: 4px solid #42b983;
}
.dash-card:hover {
  transform: translateY(-5px);
}
.analytics-card {
  border-left-color: #f39c12;
}
.dash-card h3 {
  color: #2c3e50;
  font-size: 1.3rem;
  margin-bottom: 10px;
}
.dash-card p {
  color: #666;
  font-size: 0.95rem;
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
