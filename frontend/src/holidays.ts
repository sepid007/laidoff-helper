export type HolidayKind = "official" | "observed";

export type FederalHoliday = {
  name: string;
  date: string;
  kind: HolidayKind;
};

type HolidayRule =
  | { name: string; month: number; day: number }
  | { name: string; month: number; weekday: number; nth: number }
  | { name: string; month: number; weekday: number; last: true };

const HOLIDAY_RULES: HolidayRule[] = [
  { name: "New Year's Day", month: 1, day: 1 },
  { name: "Birthday of Martin Luther King, Jr.", month: 1, weekday: 1, nth: 3 },
  { name: "Washington's Birthday", month: 2, weekday: 1, nth: 3 },
  { name: "Memorial Day", month: 5, weekday: 1, last: true },
  { name: "Juneteenth National Independence Day", month: 6, day: 19 },
  { name: "Independence Day", month: 7, day: 4 },
  { name: "Labor Day", month: 9, weekday: 1, nth: 1 },
  { name: "Columbus Day", month: 10, weekday: 1, nth: 2 },
  { name: "Veterans Day", month: 11, day: 11 },
  { name: "Thanksgiving Day", month: 11, weekday: 4, nth: 4 },
  { name: "Christmas Day", month: 12, day: 25 },
];

function pad(value: number): string {
  return String(value).padStart(2, "0");
}

function formatDate(year: number, month: number, day: number): string {
  return `${year}-${pad(month)}-${pad(day)}`;
}

function utcDate(year: number, month: number, day: number): Date {
  return new Date(Date.UTC(year, month - 1, day));
}

function shiftDate(year: number, month: number, day: number, delta: number): string {
  const shifted = utcDate(year, month, day + delta);
  return formatDate(shifted.getUTCFullYear(), shifted.getUTCMonth() + 1, shifted.getUTCDate());
}

function nthWeekday(year: number, month: number, weekday: number, nth: number): number {
  const firstWeekday = utcDate(year, month, 1).getUTCDay();
  const offset = (weekday - firstWeekday + 7) % 7;
  return 1 + offset + (nth - 1) * 7;
}

function lastWeekday(year: number, month: number, weekday: number): number {
  const lastDay = utcDate(year, month + 1, 0).getUTCDate();
  const lastDow = utcDate(year, month, lastDay).getUTCDay();
  return lastDay - ((lastDow - weekday + 7) % 7);
}

function officialDay(year: number, rule: HolidayRule): number {
  if ("day" in rule) {
    return rule.day;
  }
  if ("last" in rule) {
    return lastWeekday(year, rule.month, rule.weekday);
  }
  return nthWeekday(year, rule.month, rule.weekday, rule.nth);
}

export function federalHolidaysForYear(year: number): FederalHoliday[] {
  const holidays: FederalHoliday[] = [];
  for (const rule of HOLIDAY_RULES) {
    const day = officialDay(year, rule);
    const date = formatDate(year, rule.month, day);
    holidays.push({ name: rule.name, date, kind: "official" });
    const weekday = utcDate(year, rule.month, day).getUTCDay();
    if (weekday === 6) {
      holidays.push({
        name: rule.name,
        date: shiftDate(year, rule.month, day, -1),
        kind: "observed",
      });
    } else if (weekday === 0) {
      holidays.push({
        name: rule.name,
        date: shiftDate(year, rule.month, day, 1),
        kind: "observed",
      });
    }
  }
  return holidays.sort((left, right) => left.date.localeCompare(right.date) || left.kind.localeCompare(right.kind));
}

export function federalHolidaysAround(year: number): FederalHoliday[] {
  return [
    ...federalHolidaysForYear(year - 1),
    ...federalHolidaysForYear(year),
    ...federalHolidaysForYear(year + 1),
  ];
}

export function holidayTitle(holiday: FederalHoliday): string {
  return holiday.kind === "observed" ? `${holiday.name} (observed)` : holiday.name;
}

export function holidayEventId(holiday: FederalHoliday): string {
  return `holiday:${holiday.kind}:${holiday.date}:${holiday.name}`;
}

export function isHolidayEventId(id: string): boolean {
  return id.startsWith("holiday:");
}

export function dateKey(date: Date): string {
  return formatDate(date.getUTCFullYear(), date.getUTCMonth() + 1, date.getUTCDate());
}
