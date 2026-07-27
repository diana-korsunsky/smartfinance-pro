type DataStateProps = {
  loading?: boolean;
  error?: string | null;
  empty?: boolean;
  emptyMessage?: string;
};

export function DataState({ loading, error, empty, emptyMessage = "No records found." }: DataStateProps) {
  if (loading) {
    return <div className="data-state">Loading data...</div>;
  }

  if (error) {
    return <div className="data-state data-state--error">{error}</div>;
  }

  if (empty) {
    return <div className="data-state">{emptyMessage}</div>;
  }

  return null;
}
