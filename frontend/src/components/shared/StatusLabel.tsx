type Tone = "gray" | "blue" | "purple" | "green" | "red" | "amber";

const TONES: Record<string, Tone> = {
  Saved: "gray",
  Applied: "blue",
  Interview: "purple",
  Offer: "green",
  Rejected: "red",
  "No response": "amber",
  "Must pay": "amber",
  "Can wait": "gray",
  Counted: "green",
  "Left out": "gray",
  "Can be cut": "amber",
  "Cut confirmed": "green",
  "No reply yet": "amber",
  Replied: "green",
  "Meeting scheduled": "blue",
  "Referred me": "purple",
  "Not able to help": "gray",
};

type Props = {
  status: string;
};

export default function StatusLabel({ status }: Props) {
  const tone = TONES[status] ?? "gray";
  return <span className={`status-label status-label-${tone}`}>{status}</span>;
}
