<template>
  <div class="login-container">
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
        <router-link to="/register" class="nav-btn">Register</router-link>
      </div>
    </nav>

    <!-- Login Box -->
    <div class="login-box">
      <h2>Welcome Back 👋</h2>
      <p>Log in to your RentOMeter account</p>

      <form @submit.prevent="handleLogin" class="login-form">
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
            placeholder="Enter your password"
          />
        </div>

        <button type="submit" class="btn-login">Login</button>

        <p class="below-text">
          Are you a new user?
          <router-link to="/register" class="register-link"
            >Register here</router-link
          >
        </p>
      </form>
    </div>

    <!-- Bottom Popup -->
    <div
      v-if="popupMessage"
      :class="['popup', isSuccess ? 'success' : 'error']"
    >
      <span>{{ popupMessage }}</span>
      <button class="close-btn" @click="popupMessage = null">×</button>
    </div>

    <!-- Footer -->
    <footer class="footer-bar">
      <p>&copy; 2025 <strong>RentOMeter</strong>. All rights reserved.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: "Login",
  data() {
    return {
      email: "",
      password: "",
      popupMessage: null,
      isSuccess: false,
    };
  },
  methods: {
    async handleLogin() {
      try {
        const response = await fetch("http://localhost:5000/login", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          credentials: "include",
          body: JSON.stringify({
            email: this.email,
            password: this.password,
          }),
        });

        const result = await response.json();

        if (result.success) {
          // ✅ Store user ID and role in localStorage
          localStorage.setItem("user_id", result.user.id);
          localStorage.setItem("user_role", result.user.role);

          this.isSuccess = true;
          this.popupMessage = "Login successful!";

          setTimeout(() => {
            this.popupMessage = null;
            const role = result.user.role;
            if (role === "ADMIN") {
              this.$router.push("/AdminDashboard");
            } else {
              this.$router.push("/UserDashboard");
            }
          }, 800);
        } else {
          this.isSuccess = false;
          this.popupMessage =
            result.message?.toLowerCase().includes("invalid") ||
            result.message?.toLowerCase().includes("credentials")
              ? "Email ID or password provided is wrong"
              : result.message || "Login failed.";
          setTimeout(() => (this.popupMessage = null), 2000); // Error toast
        }
      } catch (err) {
        this.isSuccess = false;
        this.popupMessage = "Server error. Please try again.";
        setTimeout(() => (this.popupMessage = null), 2000);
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

.login-container {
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

/* Login Box */
.login-box {
  background-color: white;
  max-width: 420px;
  margin: 0 auto;
  padding: 40px 30px;
  border-radius: 16px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  text-align: center;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.login-box:hover {
  transform: translateY(-5px);
  box-shadow: 0 14px 30px rgba(0, 0, 0, 0.15);
}

.login-box h2 {
  font-size: 1.8rem;
  margin-bottom: 10px;
  color: #2c3e50;
}

.login-box p {
  font-size: 0.95rem;
  color: #666;
  margin-bottom: 25px;
}

/* Form */
.login-form {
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
.btn-login {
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

.btn-login:hover {
  background-color: #42b983;
  transform: scale(1.03);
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

/* Popup Message */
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

.popup.error {
  background-color: #f8d7da;
  color: #721c24;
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
