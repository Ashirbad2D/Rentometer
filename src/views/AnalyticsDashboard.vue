<template>
  <div class="dashboard-container">
    <!-- Navbar -->
    <nav class="top-nav slim-bar">
      <div class="nav-left">
        <router-link to="/" class="logo-link">
          <img src="../assets/HouseLogo.png" alt="Home" class="logo" />
        </router-link>
      </div>
      <div class="nav-center">
        <div class="brand">RentOMeter Analytics</div>
      </div>
      <div class="nav-right">
        <button @click="$router.push('/admin-dashboard')" class="nav-btn">
          Back to Dashboard
        </button>
        <router-link to="/login" class="nav-btn">Logout</router-link>
      </div>
    </nav>

    <!-- Main Content -->
    <div v-if="loading" class="loading-state">
      <h2><span class="spinner"></span>Loading Analytics Data...</h2>
    </div>

    <div v-if="!loading && analyticsData" class="analytics-content">
      <!-- Charts Grid -->
      <div class="charts-grid">
        <div class="chart-card pie-chart-container">
          <h3>Properties by Region</h3>
          <div class="total-properties-overlay">
            <p class="total-value">
              {{ analyticsData.key_metrics.total_properties }}
            </p>
          </div>
          <canvas id="propertiesByRegionChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Average Price by Region</h3>
          <canvas id="avgPriceByRegionChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Average Rating by Region</h3>
          <canvas id="avgRatingByRegionChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Avg. Price of Top 5 Properties</h3>
          <canvas id="avgTop5PriceByRegionChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Avg. Price of Bottom 5 Properties</h3>
          <canvas id="avgBottom5PriceByRegionChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Average Price by Bedrooms</h3>
          <canvas id="avgPriceByBedroomsChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Price Distribution</h3>
          <canvas id="priceDistributionChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Properties by Grade</h3>
          <canvas id="propertiesByGradeChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Avg. Price by Rating Tier</h3>
          <canvas id="avgPriceByRatingChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Average Price by Grade</h3>
          <canvas id="avgPriceByGradeChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Properties by Condition</h3>
          <canvas id="propertiesByConditionChart"></canvas>
        </div>
        <div class="chart-card">
          <h3>Average Price by Condition</h3>
          <canvas id="avgPriceByConditionChart"></canvas>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import Chart from "chart.js/auto";

export default {
  name: "AnalyticsDashboard",
  data() {
    return {
      loading: true,
      analyticsData: null,
      chartInstances: {},
    };
  },
  async mounted() {
    await this.fetchAnalyticsData();
    if (this.analyticsData) {
      this.$nextTick(() => {
        this.renderCharts();
      });
    }
  },
  methods: {
    async fetchAnalyticsData() {
      this.loading = true;
      try {
        const res = await fetch("http://localhost:5000/analytics-data", {
          credentials: "include",
        });
        const data = await res.json();
        if (data.success) {
          this.analyticsData = data;
        } else {
          alert("Could not load analytics data.");
        }
      } catch (err) {
        alert("An error occurred while fetching analytics.");
      } finally {
        this.loading = false;
      }
    },
    renderCharts() {
      const regionOrder = [
        "North-Central",
        "North-East",
        "North-West",
        "Central-Central",
        "Central-East",
        "Central-West",
        "South-Central",
        "South-East",
        "South-West",
      ];
      const sortAndFillRegions = (data, regionKey = "region") => {
        if (!data) return [];
        const dataMap = new Map(data.map((item) => [item[regionKey], item]));
        return regionOrder.map((region) => {
          if (dataMap.has(region)) return dataMap.get(region);
          const placeholder = { [regionKey]: region };
          if (data.length > 0) {
            Object.keys(data[0]).forEach((key) => {
              if (key !== regionKey) placeholder[key] = 0;
            });
          }
          return placeholder;
        });
      };

      const sortPriceBins = (data) => {
        if (!data) return [];
        const order = [
          "< $300k",
          "$300k-$400k",
          "$400k-$500k",
          "$500k-$600k",
          "> $600k",
        ];
        return data
          .slice()
          .sort((a, b) => order.indexOf(a.bin) - order.indexOf(b.bin));
      };

      const sortedPropertiesByRegion = sortAndFillRegions(
        this.analyticsData.properties_by_region
      );
      const sortedAvgPriceByRegion = sortAndFillRegions(
        this.analyticsData.avg_price_by_region
      );
      const sortedAvgRatingByRegion = sortAndFillRegions(
        this.analyticsData.avg_rating_by_region
      );
      const sortedTop5PriceByRegion = sortAndFillRegions(
        this.analyticsData.avg_top_5_price_by_region
      );
      const sortedBottom5PriceByRegion = sortAndFillRegions(
        this.analyticsData.avg_bottom_5_price_by_region
      );
      const sortedPriceDistribution = sortPriceBins(
        this.analyticsData.price_distribution
      );

      const calculateYMin = (data, dataKey) => {
        if (!data || data.length === 0) return 0;
        const values = data.map((item) => item[dataKey]).filter((v) => v > 0);
        if (values.length === 0) return 0;
        const minVal = Math.min(...values);
        return Math.floor(minVal * 0.95);
      };

      const avgPriceMin = calculateYMin(sortedAvgPriceByRegion, "avg_price");
      const top5PriceMin = calculateYMin(
        sortedTop5PriceByRegion,
        "avg_top_price"
      );
      const bottom5PriceMin = calculateYMin(
        sortedBottom5PriceByRegion,
        "avg_bottom_price"
      );
      const avgRatingMin = calculateYMin(sortedAvgRatingByRegion, "avg_rating");

      this.createPieChart(
        "propertiesByRegionChart",
        sortedPropertiesByRegion,
        "region",
        "count"
      );
      this.createBarChart(
        "avgPriceByRegionChart",
        sortedAvgPriceByRegion,
        "region",
        "avg_price",
        "Average Price ($)",
        "#3498db",
        avgPriceMin
      );
      this.createBarChart(
        "avgRatingByRegionChart",
        sortedAvgRatingByRegion,
        "region",
        "avg_rating",
        "Average Rating (1-100)",
        "#f1c40f",
        avgRatingMin
      );
      this.createBarChart(
        "avgPriceByBedroomsChart",
        this.analyticsData.avg_price_by_bedrooms,
        "bedrooms",
        "avg_price",
        "Average Price ($)",
        "#e74c3c"
      );
      this.createBarChart(
        "avgTop5PriceByRegionChart",
        sortedTop5PriceByRegion,
        "region",
        "avg_top_price",
        "Avg. Price of Top 5",
        "#1abc9c",
        top5PriceMin
      );
      this.createBarChart(
        "avgBottom5PriceByRegionChart",
        sortedBottom5PriceByRegion,
        "region",
        "avg_bottom_price",
        "Avg. Price of Bottom 5",
        "#e67e22",
        bottom5PriceMin
      );

      if (this.analyticsData.price_distribution) {
        this.createBarChart(
          "priceDistributionChart",
          sortedPriceDistribution,
          "bin",
          "count",
          "Property Count",
          "#9b59b6"
        );
      }
      if (this.analyticsData.properties_by_grade) {
        this.createBarChart(
          "propertiesByGradeChart",
          this.analyticsData.properties_by_grade,
          "grade",
          "count",
          "Property Count",
          "#ff79c6"
        );
      }
      if (this.analyticsData.avg_price_by_rating) {
        this.createBarChart(
          "avgPriceByRatingChart",
          this.analyticsData.avg_price_by_rating,
          "tier",
          "avg_price",
          "Average Price ($)",
          "#c0392b"
        );
      }
      if (this.analyticsData.avg_price_by_grade) {
        this.createBarChart(
          "avgPriceByGradeChart",
          this.analyticsData.avg_price_by_grade,
          "grade",
          "avg_price",
          "Average Price ($)",
          "#27ae60"
        );
      }
      if (this.analyticsData.properties_by_condition) {
        this.createBarChart(
          "propertiesByConditionChart",
          this.analyticsData.properties_by_condition,
          "condition",
          "count",
          "Property Count",
          "#7f8c8d"
        );
      }
      if (this.analyticsData.avg_price_by_condition) {
        this.createBarChart(
          "avgPriceByConditionChart",
          this.analyticsData.avg_price_by_condition,
          "condition",
          "avg_price",
          "Average Price ($)",
          "#2980b9"
        );
      }
    },
    createBarChart(
      canvasId,
      data,
      labelKey,
      dataKey,
      chartLabel,
      color = "#42b983",
      yAxisMin = null
    ) {
      if (!data) return;
      this.destroyChart(canvasId);
      const ctx = document.getElementById(canvasId).getContext("2d");
      const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            beginAtZero: yAxisMin === null || yAxisMin === 0,
            min: yAxisMin,
          },
        },
        animation: {
          duration: 1000,
          easing: "easeInOutQuart",
        },
        onHover: (event, chartElement) => {
          event.native.target.style.cursor = chartElement[0]
            ? "pointer"
            : "default";
        },
      };
      this.chartInstances[canvasId] = new Chart(ctx, {
        type: "bar",
        data: {
          labels: data.map((item) => item[labelKey]),
          datasets: [
            {
              label: chartLabel,
              data: data.map((item) => item[dataKey]),
              backgroundColor: `${color}99`,
              borderColor: color,
              borderWidth: 1,
              hoverBackgroundColor: color,
              hoverBorderColor: "#fff",
              hoverBorderWidth: 2,
            },
          ],
        },
        options: chartOptions,
      });
    },
    createPieChart(canvasId, data, labelKey, dataKey) {
      if (!data) return;
      this.destroyChart(canvasId);
      const ctx = document.getElementById(canvasId).getContext("2d");

      this.chartInstances[canvasId] = new Chart(ctx, {
        type: "doughnut",
        data: {
          labels: data.map((item) => item[labelKey]),
          datasets: [
            {
              data: data.map((item) => item[dataKey]),
              backgroundColor: [
                "#1abc9c",
                "#3498db",
                "#9b59b6",
                "#f1c40f",
                "#e67e22",
                "#e74c3c",
                "#2ecc71",
                "#ff79c6",
                "#00ced1",
              ],
              hoverOffset: 10,
              hoverBorderWidth: 2,
              hoverBorderColor: "#fff",
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: "bottom",
              labels: { padding: 15 },
            },
          },
          cutout: "65%",
        },
      });
    },
    destroyChart(canvasId) {
      if (this.chartInstances[canvasId]) {
        this.chartInstances[canvasId].destroy();
      }
    },
  },
  beforeUnmount() {
    for (const key in this.chartInstances) {
      this.chartInstances[key].destroy();
    }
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
.top-nav {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  background-color: #2c3e50;
  border-radius: 10px;
  margin-bottom: 20px;
}
.top-nav.slim-bar {
  padding: 4px 16px;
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

.loading-state {
  text-align: center;
  padding: 50px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 15px;
}
.spinner {
  width: 24px;
  height: 24px;
  border: 4px solid #42b98333;
  border-top-color: #42b983;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.analytics-content {
  width: 100%;
}

/* --- CHANGED: Set a fixed 3-column grid --- */
.charts-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.chart-card {
  background: #fff;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 6px 15px rgba(0, 0, 0, 0.07);
  height: 300px;
  display: flex;
  flex-direction: column;
  transition: all 0.3s ease-in-out;
}
.chart-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}
.chart-card.pie-chart-container {
  position: relative;
}

.total-properties-overlay {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  pointer-events: none;
}
.total-properties-overlay .total-value {
  font-size: 2.5rem;
  font-weight: bold;
  color: #2c3e50;
  margin: 0;
}

.chart-card h3 {
  margin-top: 0;
  text-align: center;
  margin-bottom: 15px;
  color: #2c3e50;
  font-size: 1rem;
}

.footer-bar {
  text-align: center;
  background-color: #2c3e50;
  color: #bdc3c7;
  margin-top: auto;
  border-radius: 10px;
}
.footer-bar.slim-bar {
  padding: 8px 0;
  font-size: 0.8em;
}
</style>
