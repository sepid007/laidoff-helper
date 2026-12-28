import { useState } from "react";
import Button from "./shared/Button";
import PageHeader from "./shared/PageHeader";
import Tabs from "./shared/Tabs";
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
  const [prepareOpen, setPrepareOpen] = useState(false);
  const [addRequest, setAddRequest] = useState(0);

  if (!active) {
    return (
      <div id="jobs-panel" className="jobs-section">
        <p className="hint">Jobs stays ready when you come back.</p>
      </div>
    );
  }

  const applicationActions =
    tab === "applications" ? (
      <>
        <Button type="button" variant="secondary" onClick={() => setAddRequest((count) => count + 1)}>
          Add application
        </Button>
        <Button type="button" variant="primary" onClick={() => setPrepareOpen(true)}>
          Prepare with AI
        </Button>
      </>
    ) : null;

  return (
    <div id="jobs-panel" className="jobs-section">
      <PageHeader
        title="Jobs"
        description="Applications, resumes, and work-search records."
        actions={applicationActions}
      />
      <Tabs tabs={TABS} value={tab} onChange={setTab} label="Jobs tabs" />
      {tab === "applications" ? (
        <JobsApplications
          openId={openId}
          onOpened={() => setOpenId(null)}
          onOpenResumes={() => setTab("resumes")}
          addRequest={addRequest}
          prepareOpen={prepareOpen}
          onPrepareOpenChange={setPrepareOpen}
          onAddApplication={() => setAddRequest((count) => count + 1)}
        />
      ) : null}
      {tab === "resumes" ? <JobsResumes /> : null}
      {tab === "edd" ? (
        <JobsEddRecord
          onOpenApplication={(id) => {
            setOpenId(id);
            setTab("applications");
          }}
        />
      ) : null}
    </div>
  );
}
