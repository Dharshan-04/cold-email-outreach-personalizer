import { describe, expect, it } from "vitest";
import { mappedCsv } from "../lib/csv-mapping";

describe("mappedCsv", () => {
  it("escapes quotes and preserves commas", () => {
    const csv = mappedCsv([{ Person: 'Lee, "Jo"', Employer: "Acme", Title: "Lead" }],
      { name: "Person", company: "Employer", role: "Title" });
    expect(csv).toContain('"Lee, ""Jo"""');
    expect(csv.split("\n")[0]).toBe("name,company,role,email,industry,profile");
  });
  it("requires core mappings", () => {
    expect(() => mappedCsv([], { name: "Person" })).toThrow("Map name, company and role first.");
  });
});
