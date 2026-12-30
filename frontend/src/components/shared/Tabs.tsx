type Tab<T extends string> = readonly [T, string];

type Props<T extends string> = {
  tabs: readonly Tab<T>[];
  value: T;
  onChange: (value: T) => void;
  label: string;
  counts?: Partial<Record<T, number>>;
};

export default function Tabs<T extends string>({ tabs, value, onChange, label, counts }: Props<T>) {
  return (
    <div className="tabs" role="tablist" aria-label={label}>
      {tabs.map(([id, text]) => (
        <button
          key={id}
          type="button"
          role="tab"
          className="tab"
          aria-selected={value === id}
          onClick={() => onChange(id)}
        >
          {text}
          {counts?.[id] !== undefined ? <span className="tab-count">{counts[id]}</span> : null}
        </button>
      ))}
    </div>
  );
}
