import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from 'recharts';

export default function CpuChart({ data }) {
  if (!data?.timestamps?.length) {
    return <div className="chart-empty">No CPU data available</div>;
  }

  const chartData = data.timestamps.map((ts, i) => ({
    time: ts,
    cpu: data.cpu_usage[i],
  }));

  return (
    <ResponsiveContainer width="100%" height={240}>
      <AreaChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
        <XAxis dataKey="time" stroke="#94a3b8" fontSize={12} />
        <YAxis stroke="#94a3b8" fontSize={12} domain={[0, 100]} />
        <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }} />
        <Area type="monotone" dataKey="cpu" stroke="#10b981" fill="#10b98133" name="CPU %" />
      </AreaChart>
    </ResponsiveContainer>
  );
}
