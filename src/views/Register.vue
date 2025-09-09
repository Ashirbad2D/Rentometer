<template>
  <div class="register-container">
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
        <router-link to="/login" class="nav-btn">Login</router-link>
      </div>
    </nav>

    <!-- Register Box -->
    <div class="register-box">
      <h2>Create Your Account</h2>
      <p>Sign up to get started with RentOMeter</p>

      <form @submit.prevent="handleRegister" class="register-form">
        <div class="form-group">
          <label for="username">User Name</label>
          <input
            type="text"
            id="username"
            v-model="username"
            required
            placeholder="Enter your name"
          />
        </div>

        <div class="form-group">
          <label for="email">Email Address</label>
          <input
            type="email"
            id="email"
            v-model="email"
            required
            placeholder="you@example.com"
          />
        </div>

        <div class="form-group">
          <label for="password">Password</label>
          <input
            type="password"
            id="password"
            v-model="password"
            required
            placeholder="Create a password"
          />
        </div>

        <button type="submit" class="btn-register">Register</button>

        <p class="below-text">
          Already have an account?
          <router-link to="/login" class="login-link">Login here</router-link>
        </p>

        <p v-if="error" class="error-message">{{ error }}</p>
      </form>
    </div>

    <!-- Popup Message -->
    <div
      v-if="popupMessage"
      :class="['popup', popupSuccess ? 'success' : 'error']"
    >
      <span>{{ popupMessage }}</span>
      <button class="close-btn" @click="popupMessage = ''">×</button>
    </div>

    <!-- Footer -->
    <footer class="footer-bar">
      <p>&copy; 2025 <strong>RentOMeter</strong>. All rights reserved.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: "Register",
  data() {
    return {
      username: "",
      email: "",
      password: "",
      error: null,
      popupMessage: "",
      popupSuccess: false,
    };
  },
  methods: {
    async handleRegister() {
      try {
        const response = await fetch("http://localhost:5000/register", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          credentials: "include",
          body: JSON.stringify({
            username: this.username,
            email: this.email,
            password: this.password,
          }),
        });

        const result = await response.json();

        if (result.success) {
          this.popupSuccess = true;
          this.popupMessage = "Registration successful!";
          setTimeout(() => {
            this.popupMessage = "";
            this.$router.push("/login");
          }, 800);
        } else {
          this.popupSuccess = false;
          this.popupMessage = result.message || "Registration failed.";
          setTimeout(() => (this.popupMessage = ""), 2000);
        }
      } catch (err) {
        this.popupSuccess = false;
        this.popupMessage = "Server error. Please try again.";
        setTimeout(() => (this.popupMessage = ""), 2000);
      }
    },
  },
};
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.register-container {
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
  padding: 10px 20px;
  border-radius: 10px;
  margin-bottom: 30px;
}

.nav-left {
  display: flex;
  justify-content: flex-start;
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

.nav-center {
  text-align: center;
}

.brand {
  font-size: 1.5em;
  font-weight: bold;
  color: #42b983;
}

.nav-right {
  display: flex;
  justify-content: flex-end;
  gap: 16px;
}

.nav-btn {
  text-decoration: none;
  color: white;
  font-weight: bold;
  padding: 8px 14px;
  border: 2px solid #42b983;
  border-radius: 6px;
  background-color: transparent;
  transition: all 0.3s ease;
}

.nav-btn:hover {
  background-color: #42b983;
  color: #fff;
  transform: scale(1.05);
  box-shadow: 0 4px 10px rgba(66, 185, 131, 0.3);
}

/* Register Box */
.register-box {
  background-color: white;
  max-width: 420px;
  margin: 0 auto;
  padding: 40px 30px;
  border-radius: 16px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  text-align: center;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.register-box:hover {
  transform: translateY(-5px);
  box-shadow: 0 14px 30px rgba(0, 0, 0, 0.15);
}

.register-box h2 {
  font-size: 1.8rem;
  margin-bottom: 10px;
  color: #2c3e50;
}

.register-box p {
  font-size: 0.95rem;
  color: #666;
  margin-bottom: 25px;
}

/* Form */
.register-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
  text-align: left;
}

.form-group label {
  font-size: 0.95rem;
  color: #333;
  margin-bottom: 6px;
  display: block;
}

.form-group input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ccc;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
}

.form-group input:focus {
  border-color: #42b983;
  outline: none;
  background-color: #fafffc;
}

/* Button */
.btn-register {
  width: 100%;
  padding: 12px;
  background-color: #2c3e50;
  color: white;
  border: none;
  font-weight: bold;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.3s ease, transform 0.2s ease;
}

.btn-register:hover {
  background-color: #42b983;
  transform: scale(1.03);
}

/* Text + Error */
.below-text {
  margin-top: 20px;
  font-size: 0.9rem;
  color: #555;
  text-align: center;
}

.login-link {
  color: #42b983;
  font-weight: bold;
  text-decoration: none;
  margin-left: 5px;
}

.login-link:hover {
  text-decoration: underline;
}

.error-message {
  margin-top: 10px;
  color: red;
  font-size: 0.9rem;
}

/* Footer */
.footer-bar {
  text-align: center;
  padding: 12px 0;
  background-color: #2c3e50;
  color: #bdc3c7;
  font-size: 0.9em;
  margin-top: auto;
  border-radius: 10px;
}

/* Popup */
.popup {
  position: fixed;
  bottom: 30px;
  left: 50%;
  transform: translateX(-50%);
  background-color: #f8d7da;
  color: #721c24;
  padding: 14px 20px;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-width: 300px;
  z-index: 9999;
  animation: fadein 0.3s ease-in-out;
}

.popup.success {
  background-color: #d4edda;
  color: #155724;
}

.popup .close-btn {
  background: none;
  border: none;
  color: inherit;
  font-size: 20px;
  margin-left: 15px;
  cursor: pointer;
}

@keyframes fadein {
  from {
    opacity: 0;
    transform: translateX(-50%) translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }
}
</style>
