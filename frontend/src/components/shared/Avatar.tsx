const TONES = ["purple", "blue", "amber", "green", "gray"] as const;

export function initials(name: string) {
  const parts = name.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) {
    return "?";
  }
  if (parts.length === 1) {
    return parts[0].slice(0, 2).toUpperCase();
  }
  return `${parts[0][0]}${parts[parts.length - 1][0]}`.toUpperCase();
}

export function avatarTone(name: string) {
  let hash = 0;
  for (const letter of name) {
    hash = (hash + letter.charCodeAt(0)) % TONES.length;
  }
  return TONES[hash];
}

type Props = {
  name: string;
};

export default function Avatar({ name }: Props) {
  return (
    <span className={`people-avatar people-avatar-${avatarTone(name)}`} aria-hidden="true">
      {initials(name)}
    </span>
  );
}
