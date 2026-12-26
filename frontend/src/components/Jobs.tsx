import { useState } from "react";
import Button from "./shared/Button";
import Panel from "./shared/Panel";
import JobsApplications from "./JobsApplications";
import JobsEddRecord from "./JobsEddRecord";
import JobsResumes from "./JobsResumes";

type Props = {
  active?: boolean;
};

const TABS = [
  ["applications", "Applications"],
  ["resumes", "Resumes"],
  ["edd", "EDD record"],
] as const;

type Tab = (typeof TABS)[number][0];

export default function Jobs({ active = true }: Props) {
  const [tab, setTab] = useState<Tab>("applications");
  const [openId, setOpenId] = useState<string | null>(null);

  if (!active) {
    return (
      <Panel id="jobs-panel" title="Jobs" className="jobs-section">
        <p className="hint">Jobs stays ready when you come back.</p>
      </Panel>
    );
  }

  return (
    <Panel id="jobs-panel" title="Jobs" className="jobs-section">
      <div className="jobs-tabs" role="tablist" aria-label="Jobs tabs">
        {TABS.map(([value, label]) => (
          <Button
            key={value}
            type="button"
            role="tab"
            aria-selected={tab === value}
            variant={tab === value ? "primary" : "secondary"}
            onClick={() => setTab(value)}
          >
            {label}
          </Button>
        ))}
      </div>
      {tab === "applications" ? <JobsApplications openId={openId} onOpened={() => setOpenId(null)} /> : null}
      {tab === "resumes" ? <JobsResumes /> : null}
      {tab === "edd" ? (
        <JobsEddRecord
          onOpenApplication={(id) => {
            setOpenId(id);
            setTab("applications");
          }}
        />
      ) : null}
    </Panel>
  );
}
