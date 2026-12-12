
import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import {
  Activity,
  Users,
  Layers,
  ArrowLeftRight,
  RefreshCw,
  AlertCircle,
} from "lucide-react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/api/dashboard";

function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDashboard() {
    try {
      setLoading(true);
      setError("");

      const response = await fetch(API_URL);

      if (!response.ok) {
        throw new Error(`API returned ${response.status}`);
      }

      setData(await response.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  if (loading) {
    return <div className="status-screen">Loading CogniStream...</div>;
  }

  if (error) {
    return (
      <div className="status-screen error">
        <AlertCircle />
        <p>Could not load dashboard: {error}</p>
        <button onClick={loadDashboard}>Try again</button>
      </div>
    );
  }

  const totalEvents = data.developers.reduce(
    (sum, item) => sum + item.total_events,
    0
  );

  const totalTransitions = data.context_metrics.reduce(
    (sum, item) => sum + item.transitions,
    0
  );

  return (
    <main className="dashboard">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon"><Activity size={25} /></div>
          <div>
            <h1>CogniStream</h1>
            <p>Developer Flow-State & Cognitive Load Analytics</p>
          </div>
        </div>

        <button className="refresh-button" onClick={loadDashboard}>
          <RefreshCw size={16} /> Refresh
        </button>
      </header>

      <section className="welcome">
        <div>
          <p className="eyebrow">DEVELOPER ANALYTICS</p>
          <h2>Engineering Activity Overview</h2>
          <p>Explore developer activity and cross-platform switching patterns.</p>
        </div>
        <span className="live-indicator">● API Connected</span>
      </section>

      <section className="kpi-grid">
        <article className="kpi-card">
          <div className="kpi-icon purple"><Activity /></div>
          <p>Total Events</p>
          <h3>{totalEvents}</h3>
          <span>Recorded developer events</span>
        </article>

        <article className="kpi-card">
          <div className="kpi-icon blue"><Users /></div>
          <p>Developers</p>
          <h3>{data.developers.length}</h3>
          <span>Unique developer IDs</span>
        </article>

        <article className="kpi-card">
          <div className="kpi-icon green"><Layers /></div>
          <p>Platforms</p>
          <h3>{data.platform_activity.length}</h3>
          <span>Connected activity sources</span>
        </article>

        <article className="kpi-card">
          <div className="kpi-icon orange"><ArrowLeftRight /></div>
          <p>Platform Transitions</p>
          <h3>{totalTransitions}</h3>
          <span>Observed source changes</span>
        </article>
      </section>

      <section className="charts-grid">
        <article className="panel">
          <h3>Platform Activity</h3>
          <p className="panel-subtitle">Events recorded by platform</p>

          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={data.platform_activity}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="platform" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="events" fill="#7568e8" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </article>

        <article className="panel">
          <h3>Hourly Activity</h3>
          <p className="panel-subtitle">Event distribution by hour (UTC)</p>

          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={data.hourly_activity}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="hour" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="events" fill="#24a88a" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </article>
      </section>

      <section className="panel table-panel">
        <h3>Developer Activity Summary</h3>
        <p className="panel-subtitle">Event volume and platform coverage</p>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Developer</th>
                <th>Total Events</th>
                <th>Platforms Used</th>
              </tr>
            </thead>
            <tbody>
              {data.developers.map((item) => (
                <tr key={item.developer}>
                  <td>{item.developer}</td>
                  <td>{item.total_events}</td>
                  <td>{item.platforms_used}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel table-panel">
        <h3>Context-Switching Indicators</h3>
        <p className="panel-subtitle">
          Observed transitions between consecutive platform events
        </p>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Developer</th>
                <th>Transitions</th>
                <th>Rapid Transitions</th>
                <th>Observed Hours</th>
                <th>Transitions / Hour</th>
              </tr>
            </thead>
            <tbody>
              {data.context_metrics.map((item) => (
                <tr key={item.developer}>
                  <td>{item.developer}</td>
                  <td>{item.transitions}</td>
                  <td>{item.rapid_transitions}</td>
                  <td>{item.observed_hours}</td>
                  <td>{item.transition_rate}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <p className="note">
          These indicators are calculated from simulated event logs.
          They do not directly measure cognitive load, focus, or productivity.
        </p>
      </section>

      <footer>CogniStream · Developer Activity Analytics · Prototype</footer>
    </main>
  );
}

export default App;
