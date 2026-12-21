
import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import {
  Activity, AlertTriangle, ArrowUpRight, Bell, CheckCircle2, ChevronRight,
  Cpu, Database, Gauge, RefreshCw, Server, Settings2, ShieldCheck,
  Thermometer, Zap, ScanEye,Sun, Moon
} from "lucide-react";
import {
  Area, AreaChart, CartesianGrid, Line, LineChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis
} from "recharts";

const API = "http://127.0.0.1:8001";

console.log("THERMALWATCH FRONTEND LOADED");
console.log("BACKEND API:", API);

const DEFAULT_THRESHOLDS = {
  warning: 28,
  high: 30,
  critical: 32
};

const fmt = (v, d = 1) =>
  v == null || v === "" || !Number.isFinite(Number(v))
    ? "—"
    : Number(v).toFixed(d);

const timeLabel = (v) =>
  new Date(v).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit"
  });

function Metric({ label, value, unit, icon: Icon, sub, tone = "blue" }) {
  return (
    <div className="metric-card">
      <div className="metric-top">
        <span>{label}</span>
        <span className={`metric-icon ${tone}`}>
          <Icon size={17} />
        </span>
      </div>
      <div className="metric-value">
        {value}<small>{unit}</small>
      </div>
      <div className="metric-sub">{sub}</div>
    </div>
  );
}

function Panel({ title, sub, action, children }) {
  return (
    <section className="panel">
      <div className="panel-head">
        <div>
          <h3>{title}</h3>
          {sub && <p>{sub}</p>}
        </div>
        {action}
      </div>
      {children}
    </section>
  );
}

export default function App() {
  const [health, setHealth] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [history, setHistory] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [lastUpdated, setLastUpdated] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [tab, setTab] = useState("Overview");
  const [theme, setTheme] = useState(() => {
  const savedTheme = localStorage.getItem("thermalwatch-theme");
  return savedTheme === "light" ? "light" : "dark";
});

useEffect(() => {
  localStorage.setItem("thermalwatch-theme", theme);
}, [theme]);

  // Sensor intelligence
const [sensorHealth, setSensorHealth] = useState(null);
const [anomalies, setAnomalies] = useState([]);
const [scanning, setScanning] = useState(false);
const [anomalyBusy, setAnomalyBusy] = useState(false);

  // Risk threshold settings
  const [thresholds, setThresholds] = useState(DEFAULT_THRESHOLDS);
  const [draftThresholds, setDraftThresholds] = useState(DEFAULT_THRESHOLDS);
  const [savingThresholds, setSavingThresholds] = useState(false);

  // Fetch dashboard data and saved settings
  const refresh = useCallback(async () => {
    try {
      const [h, d, r, a, m, s,sh,an] = await Promise.all([
        axios.get(`${API}/api/health`),
        axios.get(`${API}/api/dashboard`),
        axios.get(`${API}/api/history`),
        axios.get(`${API}/api/alerts`),
        axios.get(`${API}/api/metrics`),
        axios.get(`${API}/api/risk-settings`),
        axios.get(`${API}/api/sensor-health`),
  axios.get(`${API}/api/anomalies`)
      ]);

      setHealth(h.data);
      setDashboard(d.data);
      setHistory(r.data);
      setAlerts(a.data);
      setMetrics(m.data);
      setThresholds(s.data);
      setSensorHealth(sh.data);

setAnomalies(
  Array.isArray(an.data)
    ? an.data
    : an.data?.anomalies || []
);

      // Only update the draft automatically outside the Settings page.
      if (tab !== "Settings") {
        setDraftThresholds(s.data);
      }

      setLastUpdated(new Date());
      setMessage("");
    } catch (error) {
  console.error("THERMALWATCH REFRESH ERROR:", error);

  console.error("Failed API URL:", error.config?.url);
  console.error("HTTP Status:", error.response?.status);
  console.error("Error Details:", error.response?.data);

  setHealth(null);

  setMessage(
    `Dashboard loading failed: ${
      error.response?.data?.detail ||
      error.message ||
      "Unknown API error"
    }`
  );
}
  }, [tab]);

  // Initial load and automatic refresh every 10 seconds
  useEffect(() => {
    refresh();

    const interval = setInterval(() => {
      refresh();
    }, 10000);

    return () => clearInterval(interval);
  }, [refresh]);

  // Generate sensor readings and run ANN prediction
  const runSimulation = async () => {
    setBusy(true);
    setMessage("");

    try {
      const sim = await axios.post(`${API}/api/simulate`, {
        count: 14,
        base_inlet: 25.2,
        trend: 0.055
      });

      setHistory(sim.data.history);

      setMessage(
        "Synthetic sensor sequence created. These readings are labelled SIMULATED."
      );

      try {
        const result = await axios.post(`${API}/api/predict`, {
          history: sim.data.history
        });

        setPrediction(result.data);

        setMessage(
          "ANN prediction completed using simulated input readings."
        );
      } catch (error) {
        setPrediction(null);

        setMessage(
          error.response?.data?.detail?.message ||
          "Sensor sequence saved. Check that your trained ANN files are available in backend/model."
        );
      }

      await refresh();
    } catch (error) {
      setMessage(
        error.response?.data?.detail ||
        "Could not create sensor simulation."
      );
    } finally {
      setBusy(false);
    }
  };

  // Acknowledge an alert
  const acknowledge = async (id) => {
    try {
      await axios.post(`${API}/api/alerts/${id}/acknowledge`);
      await refresh();
    } catch {
      setMessage("Unable to acknowledge this alert.");
    }
  };

  // Run sensor anomaly detection
const runAnomalyScan = async () => {
  setScanning(true);
  setMessage("");

  try {
    const response = await axios.post(`${API}/api/anomalies/scan`);

    setMessage(
      response.data.new_anomalies_count > 0
        ? `${response.data.new_anomalies_count} new sensor anomaly detected.`
        : "Scan completed. No new anomalies detected."
    );

    await refresh();
  } catch (error) {
    setMessage(
      error.response?.data?.detail ||
      "Unable to run sensor anomaly scan."
    );
  } finally {
    setScanning(false);
  }
};

// Acknowledge a sensor anomaly
const acknowledgeAnomaly = async (id) => {
  setAnomalyBusy(true);
  setMessage("");

  try {
    await axios.post(`${API}/api/anomalies/${id}/acknowledge`);

    setMessage("Sensor anomaly acknowledged successfully.");

    await refresh();
  } catch (error) {
    setMessage(
      error.response?.data?.detail ||
      "Unable to acknowledge sensor anomaly."
    );
  } finally {
    setAnomalyBusy(false);
  }
};

  // Save risk thresholds to the backend
  const saveRiskSettings = async () => {
    const warning = Number(draftThresholds.warning);
    const high = Number(draftThresholds.high);
    const critical = Number(draftThresholds.critical);

    if (
      !Number.isFinite(warning) ||
      !Number.isFinite(high) ||
      !Number.isFinite(critical) ||
      warning <= 0 ||
      high <= 0 ||
      critical <= 0 ||
      !(warning < high && high < critical)
    ) {
      setMessage(
        "Invalid thresholds. Values must be positive and follow Warning < High < Critical."
      );
      return;
    }

    setSavingThresholds(true);
    setMessage("");

    try {
      const response = await axios.put(`${API}/api/risk-settings`, {
        warning,
        high,
        critical
      });

      setThresholds(response.data.thresholds);
      setDraftThresholds(response.data.thresholds);

      setMessage("Risk thresholds saved successfully.");
    } catch (error) {
      setMessage(
        error.response?.data?.detail ||
        "Unable to save risk thresholds."
      );
    } finally {
      setSavingThresholds(false);
    }
  };

  // Reset unsaved changes
  const resetRiskSettings = () => {
    setDraftThresholds({ ...thresholds });
    setMessage("Unsaved changes have been reset.");
  };

  const chartData = history.map((r) => ({
    ...r,
    label: timeLabel(r.timestamp)
  }));

  const risk =
    prediction?.risk ||
    dashboard?.latest_risk ||
    "NO DATA";

  const riskClass = risk.toLowerCase();
  const modelReady = health?.model_ready;

  return (
    <div className="app-shell" data-theme={theme}>

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-mark">
            <Thermometer size={22} />
          </div>

          <div>
            <b>ThermalWatch</b>
            <span>COOLING INTELLIGENCE</span>
          </div>
        </div>

        <div className="side-label">WORKSPACE</div>

        {[
  "Overview",
  "Temperature Trends",
  "Alerts",
  "Sensor Intelligence",
  "Model Insights",
  "Settings"
].map((x, i) =>  {
          const icons = [
  Gauge,
  Activity,
  Bell,
  ScanEye,
  Cpu,
  Settings2
];
          const I = icons[i];

          return (
            <button
              key={x}
              className={`nav-item ${tab === x ? "active" : ""}`}
              onClick={() => {
                if (x === "Settings") {
                  setDraftThresholds({ ...thresholds });
                }
                setTab(x);
                setMessage("");
              }}
            >
              <I size={17} />
              {x}

              {tab === x && (
                <ChevronRight size={15} className="nav-arrow" />
              )}
            </button>
          );
        })}

        <div className="sidebar-bottom">
          <div className="connection">
            <span className={`dot ${health ? "online" : "offline"}`} />

            <div>
              <b>API connection</b>
              <small>{health ? "Connected" : "Checking connection"}</small>
            </div>
          </div>

          <div className="side-foot">
            ANN PREDICTIVE MONITORING<br />
            Prototype · v1.0.0
          </div>
        </div>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main">

        {/* TOPBAR */}
        <header className="topbar">

          <div>
            <div className="eyebrow">
              DATA CENTER / THERMAL OPERATIONS
            </div>

            <h1>{tab}</h1>

            <p>
              Predictive cooling performance and server inlet temperature monitoring
            </p>
          </div>

          <div className="top-actions">

            <div className="update-label">
              <span className={`dot ${health ? "online" : "offline"}`} />

              <span>
                {health ? "API Connected" : "API Disconnected"}

                <small>
                  {lastUpdated
                    ? `Updated ${lastUpdated.toLocaleTimeString()}`
                    : "Waiting for data"}
                </small>
              </span>
            </div>

            <div className="live-pill">
              <span className="pulse" />
              SYSTEM MONITOR
            </div>

            <button
              className="icon-button"
              onClick={refresh}
              title="Refresh"
            >
              <RefreshCw size={17} />
            </button>

            <div className="avatar">TW</div>
            <button
  className="icon-button"
  onClick={() =>
    setTheme(current => current === "dark" ? "light" : "dark")
  }
  title={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
  aria-label="Toggle light and dark theme"
>
  {theme === "dark" ? <Sun size={17} /> : <Moon size={17} />}
</button>
          </div>
        </header>

        {/* NOTIFICATIONS */}
        {message && (
          <div className="notice">
            <AlertTriangle size={17} />

            <span>{message}</span>

            <button onClick={() => setMessage("")}>×</button>
          </div>
        )}

        {!modelReady && (
          <div className="model-banner">
            <div className="banner-icon">
              <Settings2 size={18} />
            </div>

            <div>
              <b>Trained ANN model not connected</b>

              <span>
                Dashboard and simulator are available. Copy cooling_ann.keras,
                scaler_X.pkl and scaler_y.pkl into backend/model to activate
                model inference.
              </span>
            </div>

            <span className="status-tag">SETUP REQUIRED</span>
          </div>
        )}

        {/* OVERVIEW */}
        {tab === "Overview" && (
          <>
            <div className="section-row">
              <div>
                <h2>Cooling system overview</h2>
                <p>Latest sensor status and forecast summary</p>
              </div>

              <button
                className="primary-button"
                onClick={runSimulation}
                disabled={busy}
              >
                {busy
                  ? <RefreshCw className="spin" size={16} />
                  : <Activity size={16} />}

                Run sensor simulation
              </button>
            </div>

            {/* METRIC CARDS */}
            <div className="metric-grid">

              <Metric
                label="Current inlet temperature"
                value={fmt(
                  prediction?.current_temperature ??
                  dashboard?.current_temperature
                )}
                unit="°C"
                icon={Thermometer}
                sub="Latest available sensor reading"
              />

              <Metric
                label="30-minute forecast"
                value={fmt(
                  prediction?.predicted_30m ??
                  dashboard?.latest_prediction
                )}
                unit="°C"
                icon={Activity}
                sub={modelReady ? "ANN forecast" : "Awaiting trained model"}
                tone="purple"
              />

              
<Metric
  label="ANN Test MAE"
  value={fmt(metrics?.mae_c, 3)}
  unit="°C"
  icon={Gauge}
  sub="Average prediction error on test data"
  tone="amber"
/>


              <Metric
                label="Cooling risk"
                value={risk === "NO DATA" ? "—" : risk}
                unit=""
                icon={ShieldCheck}
                sub="Based on configured temperature limits"
                tone={riskClass}
              />

            </div>

            {/* COMMAND CENTER: thermal visualization and AI operations */}
            <div className="command-grid">
              <section className="command-panel thermal-panel">
                <div className="command-panel-head">
                  <div>
                    <span className="command-kicker">LIVE TELEMETRY</span>
                    <h2><Server size={19} /> Cooling environment</h2>
                    <p>Sensor-derived operating conditions · not rack-level telemetry</p>
                  </div>
                  <span className="live-indicator"><i /> MONITORING</span>
                </div>
                <div className="thermal-stage">
                  <div className="thermal-art" aria-hidden="true">
                    <div className="rack-row">
                      {Array.from({ length: 7 }, (_, i) => <div className={`rack-unit rack-${i % 4}`} key={i}><i/><i/><i/><i/></div>)}
                    </div>
                    <div className="rack-row rack-row-back">
                      {Array.from({ length: 6 }, (_, i) => <div className={`rack-unit rack-${(i + 2) % 4}`} key={i}><i/><i/><i/><i/></div>)}
                    </div>
                    <div className="thermal-floor" />
                  </div>
                  <div className="thermal-overlay">
                    <span className="thermal-overlay-label">CURRENT INLET</span>
                    <strong>{fmt(prediction?.current_temperature ?? dashboard?.current_temperature, 2)}°C</strong>
                    <small>Latest available reading</small>
                  </div>
                  <div className="thermal-legend"><span/><span/><span/><small>Illustrative rack artwork · rack sensors not connected</small></div>
                </div>
                <div className="telemetry-strip">
                  <div><span>INLET</span><b>{fmt(sensorHealth?.sensors?.find(x => x.sensor === "INLET")?.value ?? dashboard?.current_temperature, 2)}°C</b></div>
                  <div><span>OUTLET</span><b>{fmt(sensorHealth?.sensors?.find(x => x.sensor === "OUTLET")?.value, 2)}°C</b></div>
                  <div><span>POWER</span><b>{fmt(sensorHealth?.sensors?.find(x => x.sensor === "POWER")?.value, 2)}</b></div>
                </div>
              </section>

              <section className="command-panel copilot-panel">
                <div className="command-panel-head">
                  <div>
                    <span className="command-kicker">THERMALWATCH INTELLIGENCE</span>
                    <h2><Zap size={19} /> AI Operations Copilot</h2>
                    <p>Operational guidance from current API signals</p>
                  </div>
                  <span className="copilot-orb"><Zap size={18}/></span>
                </div>
                <div className="copilot-message">
                  <span className="copilot-status-dot"/>
                  <div>
                    <b>{!health ? "Waiting for system telemetry" : sensorHealth?.overall_status === "STALE" ? "Sensor readings need attention" : risk === "NO DATA" ? "Monitoring is active" : `Cooling risk: ${risk}`}</b>
                    <p>{!health ? "The API has not returned a healthy response yet." : sensorHealth?.overall_status === "STALE" ? "The latest sensor sample is stale. Run a sensor simulation or submit fresh readings before relying on the current status." : `Latest inlet reading is ${fmt(prediction?.current_temperature ?? dashboard?.current_temperature, 2)}°C. The ANN forecast horizon is 30 minutes.`}</p>
                  </div>
                </div>
                <div className="copilot-actions">
                  <span className="command-kicker">SUGGESTED OPERATOR CHECKS</span>
                  <div><CheckCircle2 size={16}/> Verify that inlet, outlet and power readings are updating</div>
                  <div><CheckCircle2 size={16}/> Review unacknowledged sensor anomalies</div>
                  <div><CheckCircle2 size={16}/> Compare the 30-minute ANN forecast with configured thresholds</div>
                </div>
                <button className="copilot-button" onClick={() => setTab("Sensor Intelligence")}>Open Sensor Intelligence <ArrowUpRight size={16}/></button>
                <small className="copilot-disclaimer">Decision support only · recommendations are rule-based, not generated by a separate AI model</small>
              </section>
            </div>

            {/* CHART AND SYSTEM STATUS */}
            <div className="content-grid">

              <Panel
                title="Server inlet temperature"
                sub="Five-minute sensor readings · °C"
                action={
                  <span className="legend">
                    <i /> Inlet temperature
                  </span>
                }
              >
                <div className="chart-wrap">

                  {chartData.length ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={chartData}>

                        <defs>
                          <linearGradient
                            id="tempFill"
                            x1="0"
                            y1="0"
                            x2="0"
                            y2="1"
                          >
                            <stop
                              offset="0%"
                              stopColor="#38bdf8"
                              stopOpacity={0.28}
                            />
                            <stop
                              offset="100%"
                              stopColor="#38bdf8"
                              stopOpacity={0}
                            />
                          </linearGradient>
                        </defs>

                        <CartesianGrid
                          strokeDasharray="3 3"
                          stroke="#233047"
                        />

                        <XAxis
                          dataKey="label"
                          tick={{ fill: "#8290a7", fontSize: 11 }}
                          axisLine={false}
                          tickLine={false}
                        />

                        <YAxis
                          domain={["auto", "auto"]}
                          tick={{ fill: "#8290a7", fontSize: 11 }}
                          axisLine={false}
                          tickLine={false}
                        />

                        <Tooltip
                          contentStyle={{
                            background: "#111d30",
                            border: "1px solid #293951",
                            borderRadius: 10,
                            color: "#e8eef8"
                          }}
                        />

                        <Area
                          type="monotone"
                          dataKey="inlet"
                          stroke="#38bdf8"
                          strokeWidth={2.5}
                          fill="url(#tempFill)"
                        />

                      </AreaChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="empty-state">
                      <Activity size={25} />
                      <b>No sensor readings yet</b>
                      <span>
                        Run the simulator or submit sensor data to begin.
                      </span>
                    </div>
                  )}

                </div>
              </Panel>

              <Panel
                title="System status"
                sub="Model and data pipeline readiness"
              >
                <div className="status-list">

                  <div>
                    <span className="status-icon"><Server size={17} /></span>
                    <div>
                      <b>Prediction API</b>
                      <small>FastAPI service</small>
                    </div>
                    <em className={health ? "good" : "bad"}>
                      {health ? "ONLINE" : "OFFLINE"}
                    </em>
                  </div>

                  <div>
                    <span className="status-icon"><Cpu size={17} /></span>
                    <div>
                      <b>ANN model</b>
                      <small>TensorFlow / Keras</small>
                    </div>
                    <em className={modelReady ? "good" : "warn"}>
                      {modelReady ? "READY" : "NOT LOADED"}
                    </em>
                  </div>

                  <div>
                    <span className="status-icon"><Database size={17} /></span>
                    <div>
                      <b>Data storage</b>
                      <small>Sensor and prediction records</small>
                    </div>
                    <em className="good">CONNECTED</em>
                  </div>

                  <div>
                    <span className="status-icon"><Zap size={17} /></span>
                    <div>
                      <b>Forecast horizon</b>
                      <small>12 × 5-minute historical steps</small>
                    </div>
                    <em className="info">30 MIN</em>
                  </div>

                </div>

                <div className="risk-note">
                  <ShieldCheck size={17} />
                  <span>
                    Alerts are decision-support indicators. Confirm limits
                    with facility operating policy.
                  </span>
                </div>
              </Panel>

            </div>

            {/* TABLE AND ALERTS */}
            <div className="content-grid lower-grid">

              <Panel
                title="Recent sensor readings"
                sub="Most recent records received by the API"
              >
                <div className="table-wrap">

                  <table>
                    <thead>
                      <tr>
                        <th>TIME</th>
                        <th>INLET °C</th>
                        <th>OUTLET °C</th>
                        <th>POWER</th>
                        <th>SOURCE</th>
                      </tr>
                    </thead>

                    <tbody>
                      {history.slice(-6).reverse().map((r, i) => (
                        <tr key={i}>
                          <td>{timeLabel(r.timestamp)}</td>
                          <td>{fmt(r.inlet, 2)}</td>
                          <td>{fmt(r.outlet, 2)}</td>
                          <td>{fmt(r.power, 2)}</td>
                          <td>
                            <span className="source-chip">
                              {r.source || "SIMULATED"}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>

                  {!history.length && (
                    <div className="table-empty">
                      No readings stored yet.
                    </div>
                  )}

                </div>
              </Panel>

              <Panel
                title="Latest alerts"
                sub="Temperature-based risk notifications"
                action={<span className="count-chip">{alerts.length} total</span>}
              >
                <div className="alert-list">

                  {alerts.slice(0, 4).map((a) => (
                    <div className="alert-item" key={a.id}>

                      <span className={`alert-symbol ${a.severity.toLowerCase()}`}>
                        <AlertTriangle size={16} />
                      </span>

                      <div>
                        <b>{a.severity} temperature risk</b>
                        <p>{a.message}</p>
                        <small>{new Date(a.created_at).toLocaleString()}</small>
                      </div>

                      {!a.acknowledged && (
                        <button
                          className="ack"
                          onClick={() => acknowledge(a.id)}
                        >
                          Acknowledge
                        </button>
                      )}

                    </div>
                  ))}

                  {!alerts.length && (
                    <div className="empty-inline">
                      <CheckCircle2 size={18} />
                      No alerts recorded
                    </div>
                  )}

                </div>
              </Panel>

            </div>
          </>
        )}

        {/* TEMPERATURE TRENDS */}
        {tab === "Temperature Trends" && (
          <div className="single-panel">
            <Panel
              title="Temperature history"
              sub="Sensor inlet temperature at five-minute intervals"
            >
              <div className="large-chart">

                {chartData.length ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={chartData}>

                      <CartesianGrid
                        strokeDasharray="3 3"
                        stroke="#233047"
                      />

                      <XAxis
                        dataKey="label"
                        tick={{ fill: "#8290a7", fontSize: 11 }}
                      />

                      <YAxis tick={{ fill: "#8290a7", fontSize: 11 }} />

                      <Tooltip
                        contentStyle={{
                          background: "#111d30",
                          border: "1px solid #293951",
                          borderRadius: 10
                        }}
                      />

                      <Line
                        type="monotone"
                        dataKey="inlet"
                        stroke="#38bdf8"
                        strokeWidth={2.5}
                        dot={false}
                      />

                      <Line
                        type="monotone"
                        dataKey="outlet"
                        stroke="#a78bfa"
                        strokeWidth={2}
                        dot={false}
                      />

                    </LineChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="empty-state">
                    No readings available. Run the sensor simulation.
                  </div>
                )}

              </div>
            </Panel>
          </div>
        )}

        {/* ALERTS */}
        {tab === "Alerts" && (
          <div className="single-panel">
            <Panel
              title="Cooling risk alerts"
              sub="Alerts generated from predicted inlet temperature"
            >
              <div className="full-alerts">

                {alerts.map((a) => (
                  <div className="alert-item" key={a.id}>

                    <span className={`alert-symbol ${a.severity.toLowerCase()}`}>
                      <AlertTriangle size={16} />
                    </span>

                    <div>
                      <b>{a.severity} temperature risk</b>
                      <p>{a.message}</p>
                      <small>{new Date(a.created_at).toLocaleString()}</small>
                    </div>

                    {a.acknowledged ? (
                      <span className="ack-done">Acknowledged</span>
                    ) : (
                      <button
                        className="ack"
                        onClick={() => acknowledge(a.id)}
                      >
                        Acknowledge
                      </button>
                    )}

                  </div>
                ))}

                {!alerts.length && (
                  <div className="empty-inline">
                    <CheckCircle2 size={18} />
                    No alerts yet. Alerts appear after a model prediction
                    crosses a configured threshold.
                  </div>
                )}

              </div>
            </Panel>
          </div>
        )}

        
{/* SENSOR INTELLIGENCE */}
{tab === "Sensor Intelligence" && (
  <div className="sensor-intelligence">

    <div className="section-row">
      <div>
        <h2>Sensor Intelligence Center</h2>
        <p>
          Rule-based sensor health monitoring and anomaly detection
        </p>
      </div>

      <button
        className="primary-button"
        onClick={runAnomalyScan}
        disabled={scanning}
      >
        {scanning
          ? <RefreshCw className="spin" size={16} />
          : <ScanEye size={16} />}
        {scanning ? "Scanning..." : "Run anomaly scan"}
      </button>
    </div>

    {/* OVERALL SENSOR STATUS */}
    <Panel
      title="Overall sensor health"
      sub="Status based on the latest available sensor readings"
    >
      <div className="sensor-overall">
        <div>
          <span className={`health-indicator ${
            sensorHealth?.overall_status === "HEALTHY"
              ? "healthy"
              : sensorHealth?.overall_status === "NO DATA"
                ? "no-data"
                : "unhealthy"
          }`}>
            {sensorHealth?.overall_status || "LOADING"}
          </span>

          <h2>
            {sensorHealth?.overall_status === "HEALTHY"
              ? "All sensors operational"
              : sensorHealth?.overall_status === "NO DATA"
                ? "No sensor readings available"
                : "Sensor attention required"}
          </h2>

          <p>
            {sensorHealth?.message ||
              `Monitoring method: ${sensorHealth?.monitoring_method || "Rule-based"}`}
          </p>
        </div>

        <div className="sensor-age">
          <span>READING AGE</span>
          <b>
            {sensorHealth?.age_minutes != null
              ? `${fmt(sensorHealth.age_minutes)} min`
              : "—"}
          </b>
          <small>
            {sensorHealth?.source || "No source"}
          </small>
        </div>
      </div>
    </Panel>

    {/* SENSOR CARDS */}
    <div className="sensor-card-grid">

      {(sensorHealth?.sensors || [
        { sensor: "INLET", status: "NO DATA", value: null, unit: "°C" },
        { sensor: "OUTLET", status: "NO DATA", value: null, unit: "°C" },
        { sensor: "POWER", status: "NO DATA", value: null, unit: "" }
      ]).map((sensor) => {

        const isHealthy = sensor.status === "HEALTHY";
        const isInvalid = sensor.status === "INVALID";

        return (
          <div className="sensor-card" key={sensor.sensor}>

            <div className="sensor-card-head">
              <span className="sensor-card-icon">
                {sensor.sensor === "POWER"
                  ? <Zap size={20} />
                  : <Thermometer size={20} />}
              </span>

              <span className={`sensor-status ${sensor.status.toLowerCase().replace(" ", "-")}`}>
                {sensor.status}
              </span>
            </div>

            <span className="sensor-name">
              {sensor.sensor} SENSOR
            </span>

            <div className="sensor-value">
              {fmt(sensor.value, 2)}
              <small>{sensor.unit}</small>
            </div>

            <div className="sensor-card-foot">
              <span>
                {isHealthy
                  ? "Reading available"
                  : isInvalid
                    ? "Invalid measurement"
                    : sensor.status === "STALE"
                      ? "Reading needs refresh"
                      : "Waiting for readings"}
              </span>
            </div>

          </div>
        );
      })}

    </div>

    {/* DETECTION INFORMATION */}
    <Panel
      title="Detection engine"
      sub="Current rule-based monitoring configuration"
    >
      <div className="detection-rules">

        <div>
          <Thermometer size={18} />
          <span>
            <b>Temperature spike</b>
            <small>Warning ≥ 2°C · Critical ≥ 4°C</small>
          </span>
        </div>

        <div>
          <Zap size={18} />
          <span>
            <b>Power anomaly</b>
            <small>Change ≥ 30% from recent median</small>
          </span>
        </div>

        <div>
          <Activity size={18} />
          <span>
            <b>Stale sensor readings</b>
            <small>No new reading for more than 15 minutes</small>
          </span>
        </div>

        <div>
          <ShieldCheck size={18} />
          <span>
            <b>Invalid sensor values</b>
            <small>Checks temperature and power validity</small>
          </span>
        </div>

      </div>

      <div className="detection-disclaimer">
        <ShieldCheck size={16} />
        This detection engine uses predefined rules. It is separate
        from the trained ANN forecasting model.
      </div>
    </Panel>

    {/* ANOMALY HISTORY */}
    <div className="anomaly-history">
      <Panel
        title="Anomaly history"
        sub="Previously detected and saved sensor anomalies"
        action={
          <span className="count-chip">
            {anomalies.length} records
          </span>
        }
      >

        {anomalies.length > 0 ? (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>DETECTED</th>
                  <th>SENSOR</th>
                  <th>ANOMALY</th>
                  <th>SEVERITY</th>
                  <th>VALUE</th>
                  <th>STATUS</th>
                  <th>ACTION</th>
                </tr>
              </thead>

              <tbody>
                {anomalies.map((a) => (
                  <tr key={a.id}>
                    <td>
                      {new Date(a.detected_at).toLocaleString()}
                    </td>

                    <td>{a.sensor}</td>

                    <td>
                      <div className="anomaly-description">
                        <b>{a.type.replaceAll("_", " ")}</b>
                        <small>{a.message}</small>
                      </div>
                    </td>

                    <td>
                      <span className={`severity-chip ${a.severity.toLowerCase()}`}>
                        {a.severity}
                      </span>
                    </td>

                    <td>{fmt(a.value, 2)}</td>

                    <td>
                      <span className={
                        a.acknowledged
                          ? "review-status reviewed"
                          : "review-status pending"
                      }>
                        {a.acknowledged ? "REVIEWED" : "PENDING"}
                      </span>
                    </td>

                    <td>
                      {a.acknowledged ? (
                        <span className="ack-done">
                          <CheckCircle2 size={15} />
                          Done
                        </span>
                      ) : (
                        <button
                          className="ack"
                          disabled={anomalyBusy}
                          onClick={() => acknowledgeAnomaly(a.id)}
                        >
                          Acknowledge
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="anomaly-empty">
            <CheckCircle2 size={30} />
            <b>No anomalies recorded</b>
            <span>
              Run an anomaly scan to inspect the latest sensor readings.
            </span>
          </div>
        )}

      </Panel>
    </div>

  </div>
)}


        {/* MODEL INSIGHTS */}
        {tab === "Model Insights" && (
          <div className="model-layout">

            <Panel
              title="ANN model profile"
              sub="Configuration extracted from the supplied training notebook"
            >
              <div className="model-specs">

                <div><span>Model family</span><b>Feed-forward ANN</b></div>
                <div><span>Framework</span><b>TensorFlow / Keras</b></div>
                <div><span>Input window</span><b>12 time steps × 8 features</b></div>
                <div><span>Input vector</span><b>96 values</b></div>
                <div><span>Hidden layers</span><b>128 → 64 → 32 (ReLU)</b></div>
                <div><span>Output</span><b>1 · 30-minute temperature</b></div>
                <div><span>Optimizer / Loss</span><b>Adam / MSE</b></div>
                <div><span>Scaler</span><b>StandardScaler × 2</b></div>

              </div>
            </Panel>

            <Panel
              title="Notebook-reported evaluation"
              sub="Test-set metrics recorded in your training notebook"
            >
              <div className="evaluation-grid">

                <div>
                  <span>MAE</span>
                  <b>{fmt(metrics?.mae_c, 3)} <small>°C</small></b>
                </div>

                <div>
                  <span>RMSE</span>
                  <b>{fmt(metrics?.rmse_c, 3)} <small>°C</small></b>
                </div>

                <div>
                  <span>R²</span>
                  <b>{fmt(metrics?.r2, 3)}</b>
                </div>

              </div>

              <div className="metric-disclaimer">
                These are values reported by the notebook. The dashboard
                does not recalculate or independently validate them.
              </div>

              <div className="model-foot">
                <span className={`dot ${modelReady ? "online" : "offline"}`} />
                {modelReady
                  ? "Saved ANN artifacts loaded"
                  : "Saved ANN artifacts not found"}
              </div>
            </Panel>

          </div>
        )}

        {/* SETTINGS */}
        {tab === "Settings" && (
          <div className="single-panel">
            <Panel
              title="Cooling risk configuration"
              sub="Configure the temperature thresholds used by the backend risk assessment."
            >
              <div className="risk-settings">

                <div className="settings-intro">
                  <div className="settings-intro-icon">
                    <Settings2 size={22} />
                  </div>

                  <div>
                    <h3>Temperature alert thresholds</h3>
                    <p>
                      Set the temperature limits that determine the cooling
                      system's risk classification.
                    </p>
                  </div>
                </div>

                <div className="threshold-fields">

                  <div className="threshold-field warning-field">
                    <label>Warning threshold</label>

                    <div className="threshold-input">
                      <input
                        type="number"
                        step="0.1"
                        value={draftThresholds.warning}
                        onChange={(e) =>
                          setDraftThresholds({
                            ...draftThresholds,
                            warning: e.target.value
                          })
                        }
                      />
                      <span>°C</span>
                    </div>

                    <small>Temperature at which WARNING risk begins.</small>
                  </div>

                  <div className="threshold-field high-field">
                    <label>High threshold</label>

                    <div className="threshold-input">
                      <input
                        type="number"
                        step="0.1"
                        value={draftThresholds.high}
                        onChange={(e) =>
                          setDraftThresholds({
                            ...draftThresholds,
                            high: e.target.value
                          })
                        }
                      />
                      <span>°C</span>
                    </div>

                    <small>Temperature at which HIGH risk begins.</small>
                  </div>

                  <div className="threshold-field critical-field">
                    <label>Critical threshold</label>

                    <div className="threshold-input">
                      <input
                        type="number"
                        step="0.1"
                        value={draftThresholds.critical}
                        onChange={(e) =>
                          setDraftThresholds({
                            ...draftThresholds,
                            critical: e.target.value
                          })
                        }
                      />
                      <span>°C</span>
                    </div>

                    <small>Temperature at which CRITICAL risk begins.</small>
                  </div>

                </div>

                <div className="threshold-preview">
                  <h3>Risk classification preview</h3>

                  <div className="threshold-row">
                    <span className="risk-dot normal-dot" />
                    <b>NORMAL</b>
                    <span>Below {fmt(draftThresholds.warning)} °C</span>
                  </div>

                  <div className="threshold-row">
                    <span className="risk-dot warning-dot" />
                    <b>WARNING</b>
                    <span>
                      {fmt(draftThresholds.warning)} – below {fmt(draftThresholds.high)} °C
                    </span>
                  </div>

                  <div className="threshold-row">
                    <span className="risk-dot high-dot" />
                    <b>HIGH</b>
                    <span>
                      {fmt(draftThresholds.high)} – below {fmt(draftThresholds.critical)} °C
                    </span>
                  </div>

                  <div className="threshold-row">
                    <span className="risk-dot critical-dot" />
                    <b>CRITICAL</b>
                    <span>
                      At or above {fmt(draftThresholds.critical)} °C
                    </span>
                  </div>
                </div>

                <div className="settings-actions">
                  <button
                    className="secondary-button"
                    onClick={resetRiskSettings}
                    disabled={savingThresholds}
                  >
                    Reset changes
                  </button>

                  <button
                    className="primary-button"
                    onClick={saveRiskSettings}
                    disabled={savingThresholds}
                  >
                    {savingThresholds
                      ? "Saving..."
                      : "Save thresholds"}
                  </button>
                </div>

                <p className="settings-note">
                  Changes are saved by the FastAPI backend and persist after
                  restarting the application. Thresholds must be in ascending order:
                  Warning less than High less than Critical.
                </p>

              </div>
            </Panel>
          </div>
        )}

        {/* FOOTER */}
        <footer>
          <span>
            THERMALWATCH <b>·</b> DATA CENTER COOLING PREDICTION
          </span>

          <span>
            Prototype · Sensor data may be simulated · Not an operational safety controller
          </span>
        </footer>

      </main>
    </div>
  );
}
