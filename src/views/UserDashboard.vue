<template>
  <div class="dashboard-container">
    <!-- Top Navigation -->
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
        <router-link to="/" class="nav-btn">Home</router-link>
        <router-link to="/login" class="nav-btn">Logout</router-link>
      </div>
    </nav>

    <!-- Dashboard Greeting -->
    <div class="welcome-section">
      <h2>Welcome to Your Dashboard</h2>
      <p>Explore tools to list, view, and predict property value</p>
    </div>

    <!-- 2x2 Card Grid -->
    <div class="card-grid">
      <div class="dash-card" @click="goToListProperty">
        <h3>List a Property</h3>
        <p>Add your property details and put it up for sale.</p>
      </div>

      <div class="dash-card" @click="$router.push('/view-properties')">
        <h3>View Listed Properties</h3>
        <p>See all properties listed on the platform.</p>
      </div>

      <div class="dash-card" @click="$router.push('/predict')">
        <h3>Predict Rent/Cost</h3>
        <p>Use ML tools to estimate rent or sale price.</p>
      </div>

      <div class="dash-card" @click="goToBookmarks">
        <h3>Saved Properties</h3>
        <p>Access properties you've bookmarked.</p>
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
  name: "UserDashboard",
  methods: {
    goToBookmarks() {
      const userId = localStorage.getItem("user_id");
      if (userId) {
        this.$router.push(`/bookmarks/${userId}`);
      } else {
        alert("You must be logged in to view bookmarks.");
      }
    },
    goToListProperty() {
      const userId = localStorage.getItem("user_id");
      if (userId) {
        this.$router.push(`/list-property/${userId}`);
      } else {
        alert("You must be logged in to view bookmarks.");
      }
    },
  },
};
</script>

<style scoped>
.dashboard-container {
  min-height: 100vh;
  background: linear-gradient(to bottom, #ffffff, #e3f2fd);
  padding: 20px;
  font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
  display: flex;
  flex-direction: column;
}

/* Navbar */
.top-nav {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  background-color: #2c3e50;
  padding: 6px 16px;
  border-radius: 10px;
  margin-bottom: 30px;
}

.nav-left {
  display: flex;
  justify-content: flex-start;
}
.logo-text {
  font-size: 28px;
}

.nav-center {
  text-align: center;
}
.brand {
  font-size: 1.4em;
  font-weight: bold;
  color: #42b983;
}

.nav-right {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 12px;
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
  box-shadow: 0 4px 10px rgba(66, 185, 131, 0.3);
}

/* Welcome */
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
.logo-link {
  display: flex;
  align-items: center;
}

.logo {
  height: 40px;
  width: auto;
  cursor: pointer;
  border-radius: 6px;
}
/* Cards Grid - 2x2 Format */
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
}

.dash-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 14px 30px rgba(0, 0, 0, 0.15);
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

/* Slim Footer */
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
