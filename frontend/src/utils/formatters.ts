export function formatMoney(value: string | number | null | undefined, currency = "USD"): string {
  const numberValue = Number(value ?? 0);
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 2
  }).format(Number.isFinite(numberValue) ? numberValue : 0);
}

export function formatDate(value: string | null | undefined): string {
  if (!value) {
    return "Not set";
  }

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric"
  }).format(date);
}

export function currentMonthInput(): { year: number; month: number; monthValue: string } {
  const today = new Date();
  const year = today.getFullYear();
  const month = today.getMonth() + 1;
  return {
    year,
    month,
    monthValue: `${year}-${String(month).padStart(2, "0")}`
  };
}

export function parseMonthInput(value: string): { year: number; month: number } {
  const [year, month] = value.split("-").map(Number);
  return { year, month };
}

export function toDateTimeLocalValue(value: Date = new Date()): string {
  const offset = value.getTimezoneOffset();
  const local = new Date(value.getTime() - offset * 60_000);
  return local.toISOString().slice(0, 16);
}
