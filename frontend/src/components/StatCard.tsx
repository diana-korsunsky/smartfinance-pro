type StatCardProps = {
  label: string;
  value: string;
  tone?: "neutral" | "positive" | "warning" | "danger";
  detail?: string;
};

export function StatCard({ label, value, tone = "neutral", detail }: StatCardProps) {
  return (
    <article className={`stat-card stat-card--${tone}`}>
      <span>{label}</span>
      <strong>{value}</strong>
      {detail ? <small>{detail}</small> : null}
    </article>
  );
}
