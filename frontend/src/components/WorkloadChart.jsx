import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from 'recharts';

export default function WorkloadChart({ data }) {
  if (!data?.timestamps?.length) {
    return <div className="chart-empty">No workload data available</div>;
  }

  const actual = data.timestamps.map((ts, i) => ({
    time: ts,
    actual: data.request_rates[i],
    type: 'actual',
  }));

  const predicted = (data.predicted_timestamps || []).map((ts, i) => ({
    time: ts,
    predicted: data.predicted_request_rates[i],
    type: 'predicted',
  }));

  const chartData = [...actual, ...predicted];

  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
        <XAxis dataKey="time" stroke="#94a3b8" fontSize={12} />
        <YAxis stroke="#94a3b8" fontSize={12} label={{ value: 'req/min', angle: -90, position: 'insideLeft', fill: '#94a3b8' }} />
        <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }} />
        <Legend />
        <Line type="monotone" dataKey="actual" stroke="#3b82f6" strokeWidth={2} dot={false} name="Actual Request Rate" connectNulls={false} />
        <Line type="monotone" dataKey="predicted" stroke="#f59e0b" strokeWidth={2} strokeDasharray="5 5" dot={false} name="Predicted Request Rate" connectNulls={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}
