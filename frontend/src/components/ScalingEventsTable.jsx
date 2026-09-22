export default function ScalingEventsTable({ events }) {
  if (!events?.length) {
    return <div className="chart-empty">No scaling events yet</div>;
  }

  return (
    <div className="table-wrapper">
      <table className="events-table">
        <thead>
          <tr>
            <th>Time</th>
            <th>Old Replicas</th>
            <th>New Replicas</th>
            <th>Predicted Load</th>
            <th>Reason</th>
          </tr>
        </thead>
        <tbody>
          {events.map((event) => (
            <tr key={event.id}>
              <td>{new Date(event.timestamp).toLocaleString()}</td>
              <td>{event.previous_replicas}</td>
              <td>{event.new_replicas}</td>
              <td>{event.predicted_load?.toFixed?.(0) ?? event.predicted_load} req/min</td>
              <td>{event.reason}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
