export const prospectFields = ["name", "company", "role", "email", "industry", "profile"];

export function mappedCsv(rows: Record<string, string>[], mapping: Record<string, string>): string {
  if (!["name", "company", "role"].every(field => mapping[field])) {
    throw new Error("Map name, company and role first.");
  }
  const quote = (value: string) => `"${value.replaceAll('"', '""')}"`;
  return [prospectFields.join(","), ...rows.map(row => prospectFields.map(field => quote(row[mapping[field]] || "")).join(","))].join("\n");
}
