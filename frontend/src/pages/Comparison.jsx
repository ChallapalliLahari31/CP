import { useEffect, useState } from 'react';
import { api } from '../services/api';

export default function Comparison() {
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.getHpaComparison()
      .then(setComparison)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading">Loading comparison...</div>;
  if (error) return <div className="alert alert-error">{error}</div>;
  if (!comparison) return null;

  const { hpa, predictive, note } = comparison;

  return (
    <div className="comparison-page">
      <h2>HPA vs Predictive Autoscaling</h2>
      <p className="comparison-note">{note}</p>

      <div className="comparison-grid">
        <div className="comparison-card hpa-card">
          <div className="comparison-badge reactive">Reactive</div>
          <h3>Horizontal Pod Autoscaler (HPA)</h3>
          <p className="approach-desc">{hpa.description}</p>

          <div className="flow-diagram">
            <div className="flow-step">Current Metrics</div>
            <div className="flow-arrow">↓</div>
            <div className="flow-step">CPU &gt; {hpa.threshold}% Threshold</div>
            <div className="flow-arrow">↓</div>
            <div className="flow-step">Scale Up (Delayed)</div>
          </div>

          <ul className="comparison-stats">
            <li><strong>Current CPU:</strong> {hpa.current_cpu}%</li>
            <li><strong>Threshold:</strong> {hpa.threshold}%</li>
            <li><strong>Would Scale:</strong> {hpa.would_scale ? 'Yes' : 'No'}</li>
            <li><strong>Current Replicas:</strong> {hpa.current_replicas}</li>
            <li><strong>Scaling Delay:</strong> {hpa.scaling_delay}</li>
          </ul>
        </div>

        <div className="comparison-card predictive-card">
          <div className="comparison-badge proactive">Proactive</div>
          <h3>Predictive Autoscaling</h3>
          <p className="approach-desc">{predictive.description}</p>

          <div className="flow-diagram">
            <div className="flow-step">Historical Metrics</div>
            <div className="flow-arrow">↓</div>
            <div className="flow-step">ML Forecast</div>
            <div className="flow-arrow">↓</div>
            <div className="flow-step">Scale Before Demand</div>
          </div>

          <ul className="comparison-stats">
            <li><strong>Current Load:</strong> {predictive.current_load} req/min</li>
            <li><strong>Predicted Load:</strong> {predictive.predicted_load} req/min</li>
            <li><strong>Current Replicas:</strong> {predictive.current_replicas}</li>
            <li><strong>Recommended Replicas:</strong> {predictive.recommended_replicas}</li>
            <li><strong>Scaling Delay:</strong> {predictive.scaling_delay}</li>
          </ul>
        </div>
      </div>

      <section className="comparison-metrics">
        <h3>Comparison Metrics</h3>
        <table className="events-table">
          <thead>
            <tr>
              <th>Metric</th>
              <th>HPA (Reactive)</th>
              <th>Predictive</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Current Replicas</td>
              <td>{hpa.current_replicas}</td>
              <td>{predictive.current_replicas}</td>
            </tr>
            <tr>
              <td>Scaling Trigger</td>
              <td>CPU &gt; {hpa.threshold}%</td>
              <td>ML predicted load</td>
            </tr>
            <tr>
              <td>Scaling Timing</td>
              <td>After load increases</td>
              <td>Before load arrives</td>
            </tr>
            <tr>
              <td>Request Handling</td>
              <td>May lag during spikes</td>
              <td>Prepared for spikes</td>
            </tr>
            <tr>
              <td>Resource Consumption</td>
              <td>Scales when already loaded</td>
              <td>Can pre-provision capacity</td>
            </tr>
          </tbody>
        </table>
      </section>
    </div>
  );
}
