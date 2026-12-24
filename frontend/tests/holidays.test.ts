import { describe, expect, it } from "vitest";
import { federalHolidaysForYear } from "../src/holidays";

function official(year: number) {
  return federalHolidaysForYear(year).filter((holiday) => holiday.kind === "official");
}

function observed(year: number) {
  return federalHolidaysForYear(year).filter((holiday) => holiday.kind === "observed");
}

describe("federal holidays", () => {
  it("lists the 11 official holidays for a year", () => {
    const holidays = official(2026);
    expect(holidays.map((holiday) => holiday.name)).toEqual([
      "New Year's Day",
      "Birthday of Martin Luther King, Jr.",
      "Washington's Birthday",
      "Memorial Day",
      "Juneteenth National Independence Day",
      "Independence Day",
      "Labor Day",
      "Columbus Day",
      "Veterans Day",
      "Thanksgiving Day",
      "Christmas Day",
    ]);
    expect(holidays.map((holiday) => holiday.date)).toEqual([
      "2026-01-01",
      "2026-01-19",
      "2026-02-16",
      "2026-05-25",
      "2026-06-19",
      "2026-07-04",
      "2026-09-07",
      "2026-10-12",
      "2026-11-11",
      "2026-11-26",
      "2026-12-25",
    ]);
  });

  it("does not add an observed day when the holiday is on a weekday", () => {
    expect(observed(2026).some((holiday) => holiday.name === "Christmas Day")).toBe(false);
    expect(official(2026).find((holiday) => holiday.name === "Christmas Day")?.date).toBe("2026-12-25");
  });

  it("adds the Friday before a Saturday holiday", () => {
    expect(official(2026).find((holiday) => holiday.name === "Independence Day")?.date).toBe("2026-07-04");
    expect(observed(2026)).toContainEqual({
      name: "Independence Day",
      date: "2026-07-03",
      kind: "observed",
    });
  });

  it("adds the Monday after a Sunday holiday", () => {
    expect(official(2021).find((holiday) => holiday.name === "Independence Day")?.date).toBe("2021-07-04");
    expect(observed(2021)).toContainEqual({
      name: "Independence Day",
      date: "2021-07-05",
      kind: "observed",
    });
  });

  it("observes a Saturday New Year's Day on December 31 of the previous year", () => {
    expect(official(2022).find((holiday) => holiday.name === "New Year's Day")?.date).toBe("2022-01-01");
    expect(federalHolidaysForYear(2022)).toContainEqual({
      name: "New Year's Day",
      date: "2021-12-31",
      kind: "observed",
    });
  });
});
