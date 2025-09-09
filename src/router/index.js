import { createRouter, createWebHistory } from "vue-router";
import Home from "../views/Home.vue";
import Login from "../views/Login.vue";
import Register from "@/views/Register.vue";
import UserDashboard from "../views/UserDashboard.vue";
import ViewProperties from "../views/ViewProperties.vue";
import BookmarkedProperties from "../views/BookmarkedProperties.vue";
import ListProperties from "../views/ListProperties.vue"; // 👈 your new component
import Predict from "../views/Predict.vue"; // 👈 your new component
import AdminDashboard from "../views/AdminDashboard.vue"; // 👈 your new component
import ViewUserProperties from "../views/ViewUserProperty.vue"; // 👈 your new component
import AnalyticsDashboard from "../views/AnalyticsDashboard.vue";
import ViewUsers from "../views/ViewUsers.vue"; // Import the new component
import Notification from "../views/Notification.vue"; // Import the new component

const routes = [
  {
    path: "/",
    name: "Home",
    component: Home,
  },

  {
    path: "/login",
    name: "Login",
    component: Login,
  },
  {
    path: "/register",
    name: "Register",
    component: Register,
  },
  {
    path: "/UserDashboard",
    name: "UserDashboard",
    component: UserDashboard,
  },
  {
    path: "/AdminDashboard",
    name: "AdminDashboard",
    component: AdminDashboard,
  },
  {
    path: "/view-properties",
    name: "ViewProperties",
    component: ViewProperties,
  },
  {
    path: "/bookmarks/:userId",
    name: "BookmarkedProperties",
    component: BookmarkedProperties,
  },
  {
    path: "/list-property/:userId",
    name: "ListProperties",
    component: ListProperties,
  },
  {
    path: "/predict",
    name: "Predict",
    component: Predict,
  },
  {
    path: "/ViewUserProperties",
    name: "ViewUserProperties",
    component: ViewUserProperties,
  },
  {
    path: "/AnalyticsDashboard",
    name: "AnalyticsDashboard",
    component: AnalyticsDashboard,
  },
  {
    path: "/ViewUsers",
    name: "ViewUsers",
    component: ViewUsers,
  },
  {
    path: "/Notification",
    name: "Notification",
    component: Notification,
  },
];

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes,
});

export default router;
