type ProgressBarProps = {
  value: number;
  label?: string;
};

export function ProgressBar({ value, label }: ProgressBarProps) {
  const normalized = Math.max(0, Math.min(value, 100));

  return (
    <div className="progress-wrap" aria-label={label}>
      <div className="progress-track">
        <div className="progress-value" style={{ width: `${normalized}%` }} />
      </div>
      {label ? <span>{label}</span> : null}
    </div>
  );
}
