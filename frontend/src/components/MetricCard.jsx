export default function MetricCard({ title, value, unit, accent }) {
  return (
    <div className={`metric-card ${accent || ''}`}>
      <span className="metric-title">{title}</span>
      <span className="metric-value">
        {value}
        {unit && <small>{unit}</small>}
      </span>
    </div>
  );
}
