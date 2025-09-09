<template>
  <div class="home-container">
    <header class="hero">
      <div class="hero-content">
        <h1>RentOMeter</h1>
        <p>Smart predictions for rent and property prices</p>
      </div>
    </header>

    <section class="cta-section">
      <img src="../assets/HouseLogo.png" alt="House Logo" />
      <div class="cta-buttons">
        <router-link to="/login" class="btn">Login</router-link>
        <router-link to="/register" class="btn">Register</router-link>
      </div>
    </section>

    <footer>
      <p>&copy; 2025 <strong>RentOMeter</strong>. All rights reserved.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: "Home",
};
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.home-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
  background: linear-gradient(to bottom, #ffffff, #f0f4f8);
  color: #333;
  overflow: hidden;
}

.hero {
  background-color: #2c3e50;
  color: white;
  padding: 10px 15px;
  text-align: center;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
  border-top-left-radius: 10px;
  border-top-right-radius: 10px;
}

.hero h1 {
  font-size: 1.7em;
  color: #42b983;
}

.hero p {
  font-size: 0.95em;
  color: #ddd;
}

.cta-section {
  flex-grow: 1;
  padding: 20px 15px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.cta-section img {
  width: 230px;
  height: auto;
  margin-bottom: 20px;
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  transition: transform 0.3s ease;
}

.cta-section img:hover {
  transform: scale(1.02);
}

.cta-buttons {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  justify-content: center;
}

.btn {
  padding: 10px 20px;
  font-size: 1em;
  font-weight: bold;
  text-decoration: none;
  color: #fff;
  background-color: #2c3e50;
  border: 2px solid #42b983;
  border-radius: 6px;
  transition: background-color 0.3s, transform 0.2s;
}

.btn:hover {
  background-color: #42b983;
  transform: scale(1.05);
}

footer {
  text-align: center;
  padding: 10px 0;
  background-color: #2c3e50;
  color: #bdc3c7;
  font-size: 0.9em;
  border-bottom-left-radius: 10px;
  border-bottom-right-radius: 10px;
}
</style>
