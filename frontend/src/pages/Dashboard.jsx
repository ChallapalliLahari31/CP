import { useCallback, useEffect, useState } from 'react';
import { api } from '../services/api';
import MetricCard from '../components/MetricCard';
import WorkloadChart from '../components/WorkloadChart';
import CpuChart from '../components/CpuChart';
import ReplicaChart from '../components/ReplicaChart';
import ScalingEventsTable from '../components/ScalingEventsTable';

export default function Dashboard() {
  const [metrics, setMetrics] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [recommendation, setRecommendation] = useState(null);
  const [chartData, setChartData] = useState(null);
  const [history, setHistory] = useState([]);
  const [systemStatus, setSystemStatus] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const refreshMetrics = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [m, c, h, s] = await Promise.all([
        api.getMetrics(),
        api.getChartData(),
        api.getScalingHistory(),
        api.getSystemStatus(),
      ]);
      setMetrics(m);
      setChartData(c);
      setHistory(h.events || []);
      setSystemStatus(s);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const generatePrediction = async () => {
    setLoading(true);
    setError('');
    try {
      const [pred, rec, chart] = await Promise.all([
        api.getPrediction(),
        api.getRecommendation(),
        api.getChartData(),
      ]);
      setPrediction(pred);
      setRecommendation(rec);
      setChartData(chart);
      setMessage('Prediction generated successfully');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getRecommendation = async () => {
    setLoading(true);
    setError('');
    try {
      const rec = await api.getRecommendation();
      setRecommendation(rec);
      setMessage(`Recommendation: ${rec.current_replicas} → ${rec.recommended_replicas} pods`);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const applyScaling = async () => {
    if (!recommendation) {
      await getRecommendation();
      return;
    }

    const { current_replicas, recommended_replicas } = recommendation;
    const confirmed = window.confirm(
      `Scale application from ${current_replicas} Pods to ${recommended_replicas} Pods?`
    );
    if (!confirmed) return;

    setLoading(true);
    setError('');
    try {
      const result = await api.applyScaling(recommended_replicas);
      setMessage(result.message || 'Scaling applied');
      await refreshMetrics();
      const rec = await api.getRecommendation();
      setRecommendation(rec);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const simulateSpike = async () => {
    setLoading(true);
    try {
      await api.simulateSpike(2.5);
      setMessage('Traffic spike simulated — generate prediction to see recommendation');
      await refreshMetrics();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshMetrics();
    generatePrediction();
    const interval = setInterval(refreshMetrics, 30000);
    return () => clearInterval(interval);
  }, [refreshMetrics]);

  return (
    <div className="dashboard">
      {error && <div className="alert alert-error">{error}</div>}
      {message && <div className="alert alert-info">{message}</div>}

      <section className="metrics-grid">
        <MetricCard title="Current CPU" value={metrics?.cpu_usage ?? '—'} unit="%" accent="accent-blue" />
        <MetricCard title="Current Memory" value={metrics?.memory_usage ?? '—'} unit="%" accent="accent-green" />
        <MetricCard title="Current Request Rate" value={metrics?.request_rate ?? '—'} unit="/min" accent="accent-purple" />
        <MetricCard title="Predicted Request Rate" value={prediction?.predicted_load ?? '—'} unit="/min" accent="accent-orange" />
        <MetricCard title="Current Pods" value={metrics?.replica_count ?? recommendation?.current_replicas ?? '—'} accent="accent-violet" />
        <MetricCard title="Recommended Pods" value={recommendation?.recommended_replicas ?? '—'} accent="accent-amber" />
        <MetricCard
          title="System Status"
          value={systemStatus?.demo_mode ? 'Demo Mode' : 'Cluster Mode'}
          accent="accent-teal"
        />
      </section>

      <section className="actions">
        <button onClick={generatePrediction} disabled={loading}>Generate Prediction</button>
        <button onClick={getRecommendation} disabled={loading}>Get Scaling Recommendation</button>
        <button className="btn-primary" onClick={applyScaling} disabled={loading}>Apply Scaling</button>
        <button onClick={refreshMetrics} disabled={loading}>Refresh Metrics</button>
        <button className="btn-demo" onClick={simulateSpike} disabled={loading}>Simulate Traffic Spike</button>
      </section>

      {recommendation && (
        <section className="recommendation-banner">
          <strong>Scaling Decision:</strong> {recommendation.current_replicas} → {recommendation.recommended_replicas} Pods
          <span className="reason"> — {recommendation.reason}</span>
        </section>
      )}

      <section className="charts-grid">
        <div className="chart-card">
          <h3>Workload — Historical & Predicted Request Rate</h3>
          <WorkloadChart data={chartData} />
        </div>
        <div className="chart-card">
          <h3>CPU Usage</h3>
          <CpuChart data={chartData} />
        </div>
        <div className="chart-card">
          <h3>Replica Count Over Time</h3>
          <ReplicaChart data={chartData} />
        </div>
        <div className="chart-card chart-wide">
          <h3>Scaling Events</h3>
          <ScalingEventsTable events={history} />
        </div>
      </section>
    </div>
  );
}
